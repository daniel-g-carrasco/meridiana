import _setup  # noqa: F401  isolate test profiles
import importlib.util
import json
import os
import tempfile
import unittest
import subprocess
import sys
import struct
from types import SimpleNamespace
from pathlib import Path
from unittest.mock import patch

from nucleo.mcp_fixtures import fixture
from meridiana.app.mcp.contracts import AccessError


@unittest.skipUnless(importlib.util.find_spec("mcp"), "MCP optional dependency is not installed")
class FileTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.path, self.profile, self.allowed, self.handle = fixture(self.root)

    def store(self):
        from meridiana.app.mcp.files import FileStore
        store = FileStore(self.allowed)
        self.addCleanup(store.close)
        return store

    def test_explicit_allowlist_required(self):
        from meridiana.app.mcp.files import FileStore
        for value in (Path("relative.json"), self.root / "missing.json"):
            with self.assertRaises(AccessError):
                FileStore(value)

    def test_unknown_handle(self):
        from meridiana.app.mcp.contracts import AccessError
        with self.assertRaises(AccessError) as caught:
            self.store().open("unknown")
        self.assertNotIn(str(self.path), str(caught.exception))

    def test_atomic_replace_invalidates(self):
        store = self.store()
        snap = store.open(self.handle)
        replacement = self.root / "new.mer"
        replacement.write_bytes(self.path.read_bytes())
        os.replace(replacement, self.path)
        with self.assertRaisesRegex(AccessError, "unavailable"):
            store.validate(snap)

    def test_concurrent_write_rejected(self):
        store = self.store()
        snap = store.open(self.handle)
        self.path.write_bytes(b"broken")
        with self.assertRaises(AccessError):
            store.validate(snap)

    def test_symlink_and_hardlink_identity(self):
        alias = self.root / "alias.mer"
        os.link(self.path, alias)
        store = self.store()
        snap = store.open(self.handle)
        alias.write_bytes(b"broken")
        with self.assertRaises(AccessError):
            store.validate(snap)

    def test_readonly_filesystem(self):
        store = self.store()
        before = {p.name: p.read_bytes() for p in self.root.iterdir() if p.is_file()}
        with patch("meridiana.core.model.model.Project.load", side_effect=AssertionError("unsafe load")):
            snap = store.open(self.handle)
            store.validate(snap)
        self.assertEqual(snap.project.name, "MCP esempio")
        self.assertEqual(before, {p.name: p.read_bytes() for p in self.root.iterdir() if p.is_file()})

    def test_no_backup_fallback_or_assets(self):
        self.path.with_suffix(".mer.bak").write_bytes(self.path.read_bytes())
        self.path.write_bytes(b"bad")
        with self.assertRaises(AccessError):
            self.store().open(self.handle)

    def test_historical_json(self):
        path, _, allowed, handle = fixture(self.root / "historical", archive=False)
        from meridiana.app.mcp.files import FileStore
        with FileStore(allowed) as store:
            self.assertEqual(store.open(handle).project.name, "MCP esempio")
        self.assertTrue(path.exists())

    def test_revocation_and_closed_schema(self):
        store = self.store()
        snap = store.open(self.handle)
        self.allowed.write_text(json.dumps({"version": 1, "projects": []}))
        with self.assertRaises(AccessError):
            store.validate(snap)

    def test_paths_are_not_tool_arguments(self):
        from meridiana.app.mcp.contracts import REGISTRY
        self.assertNotIn("path", str([s.schema for s in REGISTRY.values()]))

    def test_no_config_repair(self):
        self.assertEqual(self.store().open(self.handle).project.name, "MCP esempio")

    def test_real_session_writer(self):
        store = self.store()
        snap = store.open(self.handle)
        result = subprocess.run([sys.executable, "-c", '''
import sys
from pathlib import Path
from meridiana.app.session import ProjectSession
from meridiana.core.model.model import Project
s = ProjectSession(Project(name="MCP replaced"))
s.save(Path(sys.argv[1]))
''', str(self.path)], capture_output=True, timeout=20)
        self.assertEqual(result.returncode, 0, result.stderr.decode())
        with self.assertRaises(AccessError):
            store.validate(snap)
        self.assertEqual(store.open(self.handle).project.name, "MCP replaced")

    @unittest.skipUnless(os.name == "nt", "Windows kernel sharing contract")
    def test_kernel_reader_excludes_writer(self):
        from meridiana.app.mcp.files import _reader
        with _reader(self.path):
            result = subprocess.run([sys.executable, "-c", '''
import sys
from pathlib import Path
try:
    Path(sys.argv[1]).write_bytes(b"bad")
except PermissionError:
    sys.exit(0)
sys.exit(1)
''', str(self.path)], capture_output=True, timeout=10)
        self.assertEqual(result.returncode, 0, result.stderr.decode())

    @unittest.skipUnless(os.name == "nt", "Windows sharing with the real session writer")
    def test_kernel_reader_excludes_real_gui_save(self):
        from meridiana.app.mcp.files import _reader
        before = self.path.read_bytes()
        with _reader(self.path):
            result = subprocess.run([sys.executable, "-c", '''
import sys
from pathlib import Path
from meridiana.app.session import ProjectSession
from meridiana.core.model.model import Project
try:
    ProjectSession(Project(name="MCP concurrent")).save(Path(sys.argv[1]))
except PermissionError:
    sys.exit(0)
sys.exit(1)
''', str(self.path)], capture_output=True, timeout=20)
        self.assertEqual(result.returncode, 0, result.stderr.decode())
        self.assertEqual(self.path.read_bytes(), before)

    def test_shared_allowlist_rejected(self):
        if os.name == "nt":
            import win32security
            acl = win32security.ACL()
            acl.AddAccessAllowedAce(win32security.ACL_REVISION, 0x1F01FF,
                                    win32security.ConvertStringSidToSid("S-1-1-0"))
            win32security.SetNamedSecurityInfo(str(self.allowed), win32security.SE_FILE_OBJECT,
                win32security.DACL_SECURITY_INFORMATION, None, None, acl, None)
        else:
            self.allowed.chmod(0o644)
        with self.assertRaises(AccessError):
            self.store()

    def test_byte_reader_bounds_directory_before_zip_allocation(self):
        from meridiana.data import project_archive
        raw = bytearray(self.path.read_bytes())
        end = raw.rfind(b"PK\x05\x06")
        struct.pack_into("<HH", raw, end + 8, project_archive.ENTRY_LIMIT + 1, project_archive.ENTRY_LIMIT + 1)
        with self.assertRaises(ValueError):
            project_archive.read_document_bytes(bytes(raw), include_assets=False)

    @unittest.skipUnless(os.name == "nt", "Windows ACL validation")
    def test_unverifiable_acl_entry_fails_closed(self):
        import win32security
        original = win32security.GetFileSecurity(str(self.allowed), win32security.OWNER_SECURITY_INFORMATION)
        acl = SimpleNamespace(GetAceCount=lambda: 1, GetAce=lambda index: ((5, 0), 1, "opaque"))
        descriptor = SimpleNamespace(GetSecurityDescriptorOwner=original.GetSecurityDescriptorOwner,
                                     GetSecurityDescriptorDacl=lambda: acl)
        with patch.object(win32security, "GetFileSecurity", return_value=descriptor):
            with self.assertRaises(AccessError):
                self.store()
