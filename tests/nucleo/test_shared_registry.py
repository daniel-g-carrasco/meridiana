# SPDX-License-Identifier: GPL-3.0-or-later
import sqlite3
import tempfile
import threading
import unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

import _setup

registry = _setup.shared("data.registry")


class SharedRegistryTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.path = self.root / "shared.db"
        self.db = registry.Registry(self.path)
        self.addCleanup(self.db.close)
        self.cid = self.db.create_client("Fictional Blue")["id"]
        self.jid = self.db.create_job("00193", "Lunar", self.cid)["id"]

    def test_conflict_retry_and_delete(self):
        with closing(registry.Registry(self.path)) as second:
            old = second.client(self.cid)
            self.db.update_client(self.cid, name="New")
            with self.assertRaises(registry.RegistryError):
                second.update_client(self.cid, expected=old["updated"], name="Old")
            lock = sqlite3.connect(self.path, check_same_thread=False)
            try:
                lock.execute("BEGIN IMMEDIATE")
                release = threading.Timer(0.25, lock.rollback)
                release.start()
                second.update_client(self.cid, notes="Notes")
                release.join()
            finally:
                lock.close()
            self.assertEqual(self.db.list_clients("new notes")[0]["id"], self.cid)
            self.db.update_job(self.jid, name="Blue Sun")
            self.assertEqual(second.list_jobs("sun 00193")[0]["id"], self.jid)
            second.delete_job(self.jid)
            second.delete_client(self.cid)
            self.assertFalse(self.db.list_clients())

    def test_relocation_and_recovery(self):
        folder = self.root / "before"
        folder.mkdir()
        fid = self.db.link_folder(self.jid, folder)["id"]
        self.db.set_manifest_consent(fid, True)
        series = self.db.link_project(self.jid, folder / "test_R01.example", "First")
        self.db.link_project(self.jid, folder / "test_R02.example", "Second", series["id"])
        new = folder.rename(self.root / "after")
        self.db.update_job(self.jid, name="Moon")
        self.assertFalse(folder.exists())
        self.assertIn(fid, self.db.manifest_errors)
        self.db.relocate(fid, new)
        self.assertEqual(self.db.project_at(new / "test_R02.example")["id"], series["id"])
        self.assertEqual(self.db.manifest_at(new)["job"]["name"], "Moon")
        self.assertFalse(self.db.manifest_errors)
        with self.assertRaises(registry.RegistryError):
            self.db.delete_job(self.jid)

    def test_import_legacy_once_even_if_another_app_started_first(self):
        old = self.root / "before.db"
        with closing(registry.Registry(old)) as source:
            client = source.create_client("Fictional Green")
            job = source.create_job("00194", "Green", client["id"])
            source.create_task("Check", job_id=job["id"])
            source.replace_index([{"path": "example"}])
            source.link_project(job["id"], self.root / "line", "Line")
            source.connection.executescript("DROP TABLE imports; DROP TABLE pending; PRAGMA user_version=3;")
        original = old.read_bytes()
        self.db.migrate_from(old)
        self.db.update_client(client["id"], name="Changed")
        self.db.migrate_from(old)
        self.assertEqual(old.read_bytes(), original)
        self.assertEqual(self.db.client(client["id"])["name"], "Changed")
        self.assertEqual(len(self.db.list_clients()), 2)
        self.assertEqual(self.db.list_tasks()[0]["text"], "Check")
        self.assertEqual(self.db.list_index(), [{"path": "example"}])
        self.assertEqual(self.db.list_projects()[0]["title"], "Line")
        with closing(sqlite3.connect(next(self.root.glob("before-*.sqlite3")))) as saved:
            self.assertEqual(saved.execute("SELECT name FROM clients").fetchone()[0], "Fictional Green")

    def test_slow_disk_does_not_hold_the_database(self):
        started, release = threading.Event(), threading.Event()

        def wait(*args, **kwargs):
            started.set()
            release.wait(5)
            raise OSError("offline")

        fid = self.db.link_folder(self.jid, self.root)["id"]
        with closing(registry.Registry(self.path, background=True)) as app:
            with patch.object(registry.atomic, "write_json", side_effect=wait):
                app.set_manifest_consent(fid, True)
                try:
                    self.assertTrue(started.wait(2))
                    app.update_client(self.cid, notes="Still responsive")
                    self.assertFalse(release.is_set())
                finally:
                    release.set()
                    if app._worker:
                        app._worker.join(5)
            self.assertIn(fid, app.manifest_errors)
        self.db.flush()
        self.assertEqual(self.db.manifest_at(self.root)["job"]["id"], self.jid)

    def test_conflicting_import_preserves_both_databases_and_can_be_retried(self):
        old = self.root / "previous.db"
        with closing(registry.Registry(old)) as source:
            other = source.create_client("Fictional Orange")
            job = source.create_job("00193", "Amber", other["id"])
        original = old.read_bytes()
        with patch.object(registry, "shared_path", return_value=self.path):
            with closing(registry.Registry.open_shared("example", old)) as app:
                self.assertIn("jobs.code", app.migration_error)
                self.assertIsNone(app.client(other["id"]))
                self.assertEqual(app.job(self.jid)["name"], "Lunar")
                app.update_job(self.jid, code="00194")
                self.assertTrue(app.migration_error)
            with closing(registry.Registry.open_shared("example", old)) as app:
                self.assertFalse(app.migration_error)
                self.assertEqual(app.job(job["id"])["name"], "Amber")
                self.assertEqual(len(app.list_clients()), 2)
        self.assertEqual(old.read_bytes(), original)

    def test_offline_revocation_survives_restart(self):
        folder = self.root / "remote"
        folder.mkdir()
        fid = self.db.link_folder(self.jid, folder)["id"]
        self.db.set_manifest_consent(fid, True)
        offline = folder.rename(self.root / "disconnected")
        self.db.update_job(self.jid, reserved=True)
        self.assertIn(fid, self.db.manifest_errors)
        self.assertFalse(folder.exists())
        self.db.close()
        offline.rename(folder)
        with closing(registry.Registry(self.path)) as app:
            app.flush()
            self.assertIsNone(app.manifest_at(folder))
            self.assertFalse(app.list_folders()[0]["manifest_consent"])

    def test_no_overwrite_or_removal_of_an_unrelated_manifest(self):
        path = self.root / registry.MANIFEST_NAME
        fid = self.db.link_folder(self.jid, self.root)["id"]
        for original in ('{"format":"job-manifest","version":1,"job":{"id":"foreign",'
                         '"code":"00456","name":"Other"},"projects":[]}', 'broken'):
            with self.subTest(original=original):
                path.write_text(original, encoding="utf-8")
                self.db.set_manifest_consent(fid, True)
                self.assertIn(fid, self.db.manifest_errors)
                self.db.set_manifest_consent(fid, False)
                self.assertEqual(path.read_text(encoding="utf-8"), original)

    def test_legacy_manifest_migration_and_later_withdrawal(self):
        with closing(registry.Registry(self.path, legacy_prefix="example")) as app:
            old = self.root / ".example-commessa.json"
            old.write_text('{"format":"example-job-manifest","version":1,"job":{"id":"' + self.jid +
                           '","code":"00193","name":"Lunar"},"projects":[]}', encoding="utf-8")
            fid = app.link_folder(self.jid, self.root)["id"]
            app.request_manifest(self.root, self.jid)
            target = self.root / registry.MANIFEST_NAME
            self.assertFalse(target.exists())
            self.assertEqual(app.manifest_at(self.root)["job"]["id"], self.jid)
            app.set_manifest_consent(fid, True)
            self.assertEqual(registry.folder_manifest(self.root)["client"], "Fictional Blue")
            self.assertTrue(old.exists())
            app.set_manifest_consent(fid, False)
            self.assertFalse(old.exists())
            self.assertFalse(target.exists())
