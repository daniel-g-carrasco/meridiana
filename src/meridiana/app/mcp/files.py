"""Explicit capabilities and immutable bounded copies. No backups, cache or asset extraction."""
from __future__ import annotations

import hashlib
import json
import os
import re
import secrets
import stat
import sys
import threading
from collections import OrderedDict
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path

from meridiana.core.model.model import Project
from meridiana.data import project_archive

from meridiana.app.mcp_runtime import deny_network as deny_network

from .contracts import AccessError

FILE_LIMIT = 64 * 1024 * 1024
LIST_LIMIT = 64 * 1024


def restrict_writes(audit_path):
    """Only an explicitly chosen technical audit file may be opened for writing."""
    destination = os.path.normcase(str(Path(audit_path).absolute()))
    def audit(event, args):
        if event == "open":
            path, mode, flags = args
            writes = (isinstance(mode, str) and any(letter in mode for letter in "wax+")) or (
                isinstance(flags, int) and flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC | os.O_APPEND))
            if writes:
                if type(path) is int:
                    try:
                        descriptor_info = os.fstat(path)
                        audit_info = os.stat(destination)
                        if (descriptor_info.st_dev, descriptor_info.st_ino) == (audit_info.st_dev, audit_info.st_ino):
                            return
                    except OSError:
                        raise PermissionError("Read-only MCP worker") from None
                    raise PermissionError("Read-only MCP worker")
                if not isinstance(path, (str, bytes, os.PathLike)):
                    raise PermissionError("Read-only MCP worker")
                target = Path(os.fsdecode(path))
                if os.path.normcase(str(target.absolute())) != destination or target.is_symlink():
                    raise PermissionError("Read-only MCP worker")
        elif event in ("os.remove", "os.rename", "os.rmdir", "os.mkdir", "os.link", "os.symlink",
                       "os.chmod", "os.truncate", "subprocess.Popen", "winreg.SetValue", "winreg.DeleteValue"):
            raise PermissionError("Read-only MCP worker")
    sys.dont_write_bytecode = True
    sys.addaudithook(audit)


def private_file(path):
    """Fail closed when ownership and read ACLs cannot be established."""
    path = Path(path)
    if os.name == "nt":
        import pywintypes
        try:
            import win32api
            import win32con
            import win32security
            token = win32security.OpenProcessToken(win32api.GetCurrentProcess(), win32con.TOKEN_QUERY)
            try:
                user = win32security.GetTokenInformation(token, win32security.TokenUser)[0]
            finally:
                token.Close()
            sd = win32security.GetFileSecurity(str(path), win32security.OWNER_SECURITY_INFORMATION |
                                               win32security.DACL_SECURITY_INFORMATION)
            if sd.GetSecurityDescriptorOwner() != user:
                raise ValueError("owner")
            dacl = sd.GetSecurityDescriptorDacl()
            if dacl is None:
                raise ValueError("null ACL")
            allowed = {win32security.ConvertSidToStringSid(user), "S-1-5-18", "S-1-5-32-544"}
            for n in range(dacl.GetAceCount()):
                ace = dacl.GetAce(n)
                if ace[0][0] not in (0, 1):
                    raise ValueError("unsupported ACL entry")
                if ace[0][0] == 0 and ace[1] and win32security.ConvertSidToStringSid(ace[2]) not in allowed:
                    raise ValueError("shared ACL")
        except (ImportError, OSError, ValueError, pywintypes.error) as error:
            raise AccessError("private_allowlist_required") from error
    else:
        info = path.stat()
        if info.st_uid != os.getuid() or stat.S_IMODE(info.st_mode) & 0o077:
            raise AccessError("private_allowlist_required")


@contextmanager
def _reader(path):
    if os.name == "nt":
        # Deny writes and replacement while copying, using the same kernel file identity as GUI writers.
        import msvcrt
        import win32con
        import win32file
        handle = win32file.CreateFile(str(path), win32con.GENERIC_READ, win32con.FILE_SHARE_READ, None,
                                     win32con.OPEN_EXISTING, win32con.FILE_ATTRIBUTE_NORMAL, None)
        descriptor = msvcrt.open_osfhandle(handle.Detach(), os.O_RDONLY | os.O_BINARY)
        with os.fdopen(descriptor, "rb") as source:
            yield source
    else:
        with path.open("rb") as source:
            yield source


def _identity(info):
    # CPython 3.12 Windows fstat reports change time where stat reports birth time.
    return (info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns,
            info.st_ctime_ns if os.name != "nt" else 0)


def stable_bytes(path, limit):
    """GUI saves replace whole files atomically; a stable descriptor pins the old whole file."""
    windows_error = OSError
    if os.name == "nt":
        import pywintypes
        windows_error = pywintypes.error
    try:
        with _reader(Path(path)) as source:
            before = os.fstat(source.fileno())
            if not stat.S_ISREG(before.st_mode) or before.st_size > limit:
                raise AccessError("invalid_file")
            raw = source.read(limit + 1)
            after = os.fstat(source.fileno())
            current = Path(path).stat()
            if len(raw) > limit or _identity(before) != _identity(after) or _identity(after) != _identity(current):
                raise AccessError("stale_context")
            return raw, (_identity(after), hashlib.sha256(raw).digest())
    except (OSError, ValueError, windows_error) as error:
        raise AccessError("file_unavailable") from error


@dataclass
class Snapshot:
    handle: str
    revision: str
    project: Project
    path: Path
    fingerprint: tuple
    authorization: tuple
    provenance: str = "saved_document_only"

    @property
    def context(self):
        return {"project_handle": self.handle, "revision": self.revision}


class FileStore:
    def __init__(self, allowlist):
        self.allowlist = Path(allowlist)
        if not self.allowlist.is_absolute():
            raise AccessError("explicit_allowlist_required")
        self.snapshots = OrderedDict()
        self.lock = threading.RLock()
        self.generation = 0
        self._load_list()

    def validate_audit_directory(self, directory):
        profile = Path(directory).resolve()
        projects, _ = self._load_list()
        if any(profile.is_relative_to(path.resolve().parent) for path in projects.values()):
            raise AccessError("audit_directory_not_separate")

    def _load_list(self):
        try:
            private_file(self.allowlist)
            raw, fingerprint = stable_bytes(self.allowlist, LIST_LIMIT)
            data = json.loads(raw)
            if not isinstance(data, dict) or set(data) != {"version", "projects"} or type(data["version"]) is not int or data["version"] != 1:
                raise ValueError("schema")
            if not isinstance(data["projects"], list) or len(data["projects"]) > 256:
                raise ValueError("projects")
            projects = {}
            for row in data["projects"]:
                if not isinstance(row, dict) or set(row) != {"handle", "path"}:
                    raise ValueError("row")
                handle, path = row["handle"], row["path"]
                if not isinstance(handle, str) or not re.fullmatch(r"[A-Za-z0-9_-]{22,128}", handle) or handle in projects:
                    raise ValueError("handle")
                if not isinstance(path, str) or not Path(path).is_absolute() or not Path(path).is_file():
                    raise ValueError("path")
                projects[handle] = Path(path)
            return projects, fingerprint
        except (OSError, ValueError, TypeError, KeyError) as error:
            raise AccessError("invalid_allowlist") from error

    def open(self, project_handle):
        with self.lock:
            generation = self.generation
        projects, authorization = self._load_list()
        if project_handle not in projects:
            raise AccessError("unknown_handle")
        if project_handle in self.snapshots:
            snap = self.snapshots[project_handle]
            self.validate(snap)
            return snap
        path = projects[project_handle]
        raw, fingerprint = stable_bytes(path, FILE_LIMIT)
        try:
            project = Project.from_json(project_archive.read_document_bytes(raw, include_assets=False), check=True)
        except (ValueError, TypeError, KeyError, OverflowError) as error:
            raise AccessError("invalid_project") from error
        snap = Snapshot(project_handle, secrets.token_hex(16), project, path, fingerprint, authorization)
        self.validate(snap)
        with self.lock:
            if self.generation != generation:
                raise AccessError("stale_context")
            self.snapshots[project_handle] = snap
            while len(self.snapshots) > 32:
                self.snapshots.popitem(last=False)
        return snap

    def authorized_path(self, handle):
        projects, authorization = self._load_list()
        if handle not in projects:
            raise AccessError("unknown_handle")
        return projects[handle].resolve(), authorization

    def validate(self, snapshot):
        try:
            projects, authorization = self._load_list()
            if authorization != snapshot.authorization or projects.get(snapshot.handle) != snapshot.path:
                raise AccessError("stale_context")
            _, fingerprint = stable_bytes(snapshot.path, FILE_LIMIT)
            if fingerprint != snapshot.fingerprint:
                raise AccessError("stale_context")
        except AccessError as error:
            self.snapshots.pop(snapshot.handle, None)
            raise AccessError("stale_context") from error

    def close(self):
        with self.lock:
            self.generation += 1
            self.snapshots.clear()

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.close()
