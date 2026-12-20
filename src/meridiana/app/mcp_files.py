# SPDX-License-Identifier: GPL-3.0-or-later
"""Files the operator granted: inputs by number, new outputs in a granted folder, an allow list.

The client never sends a path. It names an input by its number and a new file by a plain name;
a new file never replaces an existing one."""
from __future__ import annotations

import hashlib
import json
import ntpath
import os
import re
import secrets
import stat
import threading
from collections import OrderedDict
from collections.abc import Callable
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path, PureWindowsPath
from tempfile import TemporaryDirectory
from typing import Any

from .mcp_contracts import AccessError

FILE_LIMIT = 64 * 1024 * 1024
LIST_LIMIT = 64 * 1024
HANDLE = re.compile(r"[A-Za-z0-9_-]{22,128}")


class Inputs:
    """Files chosen by the operator for this session, addressed by number."""

    def __init__(self, paths=()):
        self.paths = tuple(Path(path).resolve(strict=True) for path in paths)

    def __len__(self):
        return len(self.paths)

    def path(self, number):
        if type(number) is not int or not 0 <= number < len(self.paths):
            raise AccessError("unknown_input")
        return self.paths[number]


def reserved(name):
    """A reserved Windows name (CON, NUL.txt, COM1...), checked on every system."""
    check = getattr(ntpath, "isreserved", None)   # Python 3.13; PurePath.is_reserved goes in 3.15
    return check(name) if check else PureWindowsPath(name).is_reserved()


def plain_name(name, suffix):
    """A new file's name: one part, no reserved Windows name, no control or separator characters."""
    return not (not name or Path(name).name != name or name.startswith(".") or name.endswith((" ", "."))
                or PureWindowsPath(name).name != name or reserved(name)
                or any(ord(c) < 32 or c in '<>:"/\\|?*' for c in name)
                or Path(name).suffix.lower() != suffix.lower())


class OutputFolder:
    """A granted folder for new files, or one exact new path chosen by the operator."""

    def __init__(self, folder=None, *, exact=None):
        if (folder is None) == (exact is None):
            raise ValueError("Grant a folder or an exact path")
        if folder is not None:
            self.folder = Path(folder).resolve(strict=True)
            if not self.folder.is_dir():
                raise ValueError("An output folder is required")
            self.exact = None
        else:
            exact = Path(exact).absolute()
            self.folder = exact.parent.resolve(strict=True)
            self.exact = self.folder / exact.name

    def target(self, name, suffix):
        if not plain_name(name, suffix) or (self.exact is not None and name != self.exact.name):
            raise AccessError("invalid_destination")
        target = self.folder / name
        if os.path.lexists(target):
            raise AccessError("destination_exists")
        return target


def publish(target: Path, writer: Callable[[Path], None]) -> None:
    """Write privately next to the target, then claim exactly that name in one operation.

    An existing file is never replaced: os.rename on Windows and os.link on POSIX both fail."""
    with TemporaryDirectory(dir=target.parent, prefix=".mcp-") as directory:
        staged = Path(directory) / target.name
        writer(staged)
        if os.name == "nt":
            os.rename(staged, target)
        else:
            os.link(staged, target)


def sweep(folder, older=3600):
    """Remove what a write stopped halfway left in a granted folder: the .mcp- staging folders older than
    `older` seconds (review C8). Nothing else is touched."""
    import shutil
    import time

    limit = time.time() - older
    for path in Path(folder).glob(".mcp-*"):
        try:
            if path.is_dir() and not path.is_symlink() and path.stat().st_mtime < limit:
                shutil.rmtree(path)
        except OSError:
            continue


def private_file(path):
    """Fail closed when ownership and read ACLs cannot be established (pywin32 on Windows)."""
    path = Path(path)
    if os.name == "nt":
        try:
            import pywintypes
            import win32api
            import win32con
            import win32security
        except ImportError as error:
            raise AccessError("private_allowlist_required") from error
        try:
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
        except (OSError, ValueError, pywintypes.error) as error:
            raise AccessError("private_allowlist_required") from error
    else:
        info = path.stat()
        if info.st_uid != os.getuid() or stat.S_IMODE(info.st_mode) & 0o077:
            raise AccessError("private_allowlist_required")


@contextmanager
def _reader(path):
    if os.name == "nt":
        # Deny writes and replacement while copying: share reading only.
        import _winapi
        import msvcrt
        handle = _winapi.CreateFile(str(path), _winapi.GENERIC_READ, 1, _winapi.NULL, _winapi.OPEN_EXISTING,
                                    0x80, _winapi.NULL)
        descriptor = msvcrt.open_osfhandle(handle, os.O_RDONLY | os.O_BINARY)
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
    """A whole file read once, with its identity and digest; a file replaced meanwhile is refused."""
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
    except (OSError, ValueError) as error:
        raise AccessError("file_unavailable") from error


@dataclass
class Snapshot:
    handle: str
    revision: str
    value: Any
    path: Path
    fingerprint: tuple
    authorization: tuple


class AllowList:
    """A private list of saved documents, each with a handle: {"version": 1, "<key>": [{"handle", "path"}]}.

    open() reads a document once and keeps the snapshot until the list or the file changes."""

    def __init__(self, path, *, key="documents", capacity=32):
        self.path = Path(path)
        if not self.path.is_absolute():
            raise AccessError("explicit_allowlist_required")
        self.key = key
        self.capacity = capacity
        self.snapshots = OrderedDict()
        self.lock = threading.RLock()
        self.generation = 0
        self.entries()

    def entries(self):
        """The handles and paths, with the list's own fingerprint."""
        try:
            private_file(self.path)
            raw, fingerprint = stable_bytes(self.path, LIST_LIMIT)
            data = json.loads(raw)
            if (not isinstance(data, dict) or set(data) != {"version", self.key} or type(data["version"]) is not int
                    or data["version"] != 1):
                raise ValueError("schema")
            if not isinstance(data[self.key], list) or len(data[self.key]) > 256:
                raise ValueError("documents")
            documents = {}
            for row in data[self.key]:
                if not isinstance(row, dict) or set(row) != {"handle", "path"}:
                    raise ValueError("row")
                handle, path = row["handle"], row["path"]
                if not isinstance(handle, str) or not HANDLE.fullmatch(handle) or handle in documents:
                    raise ValueError("handle")
                if not isinstance(path, str) or not Path(path).is_absolute() or not Path(path).is_file():
                    raise ValueError("path")
                documents[handle] = Path(path)
            return documents, fingerprint
        except (OSError, ValueError, TypeError, KeyError) as error:
            raise AccessError("invalid_allowlist") from error

    def validate_audit_directory(self, directory):
        """The audit must not sit beside a listed document."""
        folder = Path(directory).resolve()
        documents, _ = self.entries()
        if any(folder.is_relative_to(path.resolve().parent) for path in documents.values()):
            raise AccessError("audit_directory_not_separate")

    def authorized_path(self, handle):
        documents, authorization = self.entries()
        if handle not in documents:
            raise AccessError("unknown_handle")
        return documents[handle].resolve(), authorization

    def open(self, handle, parse, *, limit=FILE_LIMIT):
        """The snapshot of one listed document; parse(bytes) gives its value."""
        with self.lock:
            generation = self.generation
        documents, authorization = self.entries()
        if handle not in documents:
            raise AccessError("unknown_handle")
        if handle in self.snapshots:
            snapshot = self.snapshots[handle]
            self.validate(snapshot, limit=limit)
            return snapshot
        path = documents[handle]
        raw, fingerprint = stable_bytes(path, limit)
        try:
            value = parse(raw)
        except (ValueError, TypeError, KeyError, OverflowError) as error:
            raise AccessError("invalid_document") from error
        snapshot = Snapshot(handle, secrets.token_hex(16), value, path, fingerprint, authorization)
        self.validate(snapshot, limit=limit)
        with self.lock:
            if self.generation != generation:
                raise AccessError("stale_context")
            self.snapshots[handle] = snapshot
            while len(self.snapshots) > self.capacity:
                self.snapshots.popitem(last=False)
        return snapshot

    def validate(self, snapshot, *, limit=FILE_LIMIT):
        try:
            documents, authorization = self.entries()
            if authorization != snapshot.authorization or documents.get(snapshot.handle) != snapshot.path:
                raise AccessError("stale_context")
            _, fingerprint = stable_bytes(snapshot.path, limit)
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
