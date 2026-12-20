# SPDX-License-Identifier: GPL-3.0-or-later
"""Inputs, new files that never replace, and the private allow list."""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import _mcp_client
import _setup

contracts = _setup.shared("app.mcp_contracts")
files = _setup.shared("app.mcp_files")
WINDOWS = os.name == "nt"


def refused(test, code, function, *args):
    with test.assertRaises(contracts.AccessError) as error:
        function(*args)
    test.assertEqual(error.exception.code, code)


class Folders(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.folder = Path(self.temporary.name)
        self.addCleanup(self.temporary.cleanup)

    def test_inputs_are_named_by_number(self):
        paths = [self.folder / "a.txt", self.folder / "b.txt"]
        for path in paths:
            path.write_text("x", encoding="utf-8")
        inputs = files.Inputs(paths)
        self.assertEqual((len(inputs), inputs.path(1)), (2, paths[1].resolve()))
        for number in (2, -1, "0", True, 1.0):
            with self.subTest(number=number):
                refused(self, "unknown_input", inputs.path, number)
        with self.assertRaises(OSError):
            files.Inputs([self.folder / "missing.txt"])

    def test_a_new_name_is_plain_and_new(self):
        outputs = files.OutputFolder(self.folder)
        self.assertEqual(outputs.target("Report.CSV", ".csv"), self.folder.resolve() / "Report.CSV")
        for name in ("../x.csv", "a/b.csv", "a\\b.csv", "CON.csv", "nul.csv", ".hidden.csv", "x.txt", "",
                     "a:b.csv", "tab\t.csv", "dot.csv.", "space.csv "):
            with self.subTest(name=name):
                refused(self, "invalid_destination", outputs.target, name, ".csv")
        (self.folder / "taken.csv").write_text("old", encoding="utf-8")
        refused(self, "destination_exists", outputs.target, "taken.csv", ".csv")

    def test_reserved_windows_names_are_known_on_every_system(self):
        for name in ("CON", "nul.txt", "com1.csv", "LPT9", "aux .txt"):
            with self.subTest(name=name):
                self.assertTrue(files.reserved(name))
        for name in ("console.txt", "nullable.csv", "report.txt"):
            with self.subTest(name=name):
                self.assertFalse(files.reserved(name))

    def test_an_exact_path_allows_only_its_name(self):
        outputs = files.OutputFolder(exact=self.folder / "copy.xml")
        self.assertEqual(outputs.target("copy.xml", ".xml").name, "copy.xml")
        refused(self, "invalid_destination", outputs.target, "other.xml", ".xml")
        with self.assertRaises(ValueError):
            files.OutputFolder(self.folder, exact=self.folder / "copy.xml")

    def test_publish_claims_the_name_once_and_never_replaces(self):
        target = self.folder / "new.txt"
        files.publish(target, lambda path: path.write_text("first", encoding="utf-8"))
        self.assertEqual(target.read_text(encoding="utf-8"), "first")
        with self.assertRaises(FileExistsError):
            files.publish(target, lambda path: path.write_text("second", encoding="utf-8"))
        self.assertEqual(target.read_text(encoding="utf-8"), "first")
        self.assertEqual(sorted(path.name for path in self.folder.iterdir()), ["new.txt"])

    def test_stable_bytes_reads_a_whole_regular_file_within_its_limit(self):
        path = self.folder / "doc.json"
        path.write_bytes(b"0123456789")
        raw, fingerprint = files.stable_bytes(path, 10)
        self.assertEqual(raw, b"0123456789")
        self.assertEqual(files.stable_bytes(path, 10)[1], fingerprint)
        refused(self, "invalid_file", files.stable_bytes, path, 9)
        refused(self, "file_unavailable", files.stable_bytes, self.folder, 10)
        refused(self, "file_unavailable", files.stable_bytes, self.folder / "missing", 10)

    def private(self, name, text):
        """A file only its owner may read: on Windows a protected ACL with the user alone."""
        path = self.folder / name
        path.write_text(text, encoding="utf-8")
        if not WINDOWS:
            path.chmod(0o600)
        elif _mcp_client.PYWIN32:
            import ntsecuritycon
            import win32api
            import win32con
            import win32security

            token = win32security.OpenProcessToken(win32api.GetCurrentProcess(), win32con.TOKEN_QUERY)
            user = win32security.GetTokenInformation(token, win32security.TokenUser)[0]
            token.Close()
            dacl = win32security.ACL()
            dacl.AddAccessAllowedAce(win32security.ACL_REVISION, ntsecuritycon.FILE_ALL_ACCESS, user)
            # An elevated runner may create files owned by its group. The fixture
            # requires both the current user as owner and a private read ACL.
            win32security.SetNamedSecurityInfo(str(path), win32security.SE_FILE_OBJECT,
                win32security.OWNER_SECURITY_INFORMATION | win32security.DACL_SECURITY_INFORMATION |
                win32security.PROTECTED_DACL_SECURITY_INFORMATION, user, None, dacl, None)
        return path

    @unittest.skipIf(WINDOWS and not _mcp_client.PYWIN32, "the ACL check needs pywin32 on Windows")
    def test_the_allow_list_is_private_and_names_documents_by_handle(self):
        document = self.private("doc.txt", "one")
        handle = "h" * 22
        listing = self.private("list.json", json.dumps({"version": 1, "documents": [
            {"handle": handle, "path": str(document)}]}))
        allow = files.AllowList(listing)
        snapshot = allow.open(handle, lambda raw: raw.decode("utf-8"))
        self.assertEqual(snapshot.value, "one")
        self.assertIs(allow.open(handle, bytes.decode), snapshot)
        refused(self, "unknown_handle", allow.open, "x" * 22, bytes.decode)
        refused(self, "audit_directory_not_separate", allow.validate_audit_directory, self.folder)
        document.write_text("changed", encoding="utf-8")
        refused(self, "stale_context", allow.validate, snapshot)
        self.assertNotEqual(allow.open(handle, bytes.decode).revision, snapshot.revision)
        for content in ({"version": 2, "documents": []}, {"version": 1, "projects": []},
                        {"version": 1, "documents": [{"handle": "short", "path": str(document)}]},
                        {"version": 1, "documents": [{"handle": handle, "path": "relative.txt"}]}):
            with self.subTest(content=content):
                listing.write_text(json.dumps(content), encoding="utf-8")
                refused(self, "invalid_allowlist", allow.entries)
        refused(self, "explicit_allowlist_required", files.AllowList, "list.json")
        projects = self.private("projects.json", json.dumps({"version": 1, "projects": [
            {"handle": handle, "path": str(document)}]}))
        self.assertEqual(list(files.AllowList(projects, key="projects").entries()[0]), [handle])

    @unittest.skipUnless(WINDOWS, "the Windows ACL check")
    def test_without_pywin32_the_allow_list_is_refused_on_windows(self):
        listing = self.private("list.json", "{}")
        with mock.patch.dict(sys.modules, {"win32security": None}):
            refused(self, "private_allowlist_required", files.private_file, listing)

class Sweep(unittest.TestCase):
    def test_c8_old_staging_folders_go_and_nothing_else(self):
        import os
        import tempfile
        import time

        files = _setup.shared("app.mcp_files")
        with tempfile.TemporaryDirectory() as folder:
            folder = Path(folder)
            for name in (".mcp-old", ".mcp-young", "kept-old"):
                (folder / name).mkdir()
                (folder / name / "half.txt").write_text("x", encoding="utf-8")
            (folder / ".mcp-file").write_text("x", encoding="utf-8")
            past = time.time() - 7200
            for name in (".mcp-old", "kept-old", ".mcp-file"):
                os.utime(folder / name, (past, past))
            files.sweep(folder)
            self.assertEqual(sorted(path.name for path in folder.iterdir()), [".mcp-file", ".mcp-young", "kept-old"])


if __name__ == "__main__":
    unittest.main()
