"""Dialog journeys: cancellation, privacy and the original core decisions."""

import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import Mock, patch
import _setup
from meridiana.core.model import canopies
from meridiana.app.maps import places
from meridiana.app.platform import config
from meridiana.app.interface import shortcuts
from meridiana.core.geometry import templates
from meridiana.data.registry import Registry
from meridiana.app.session import ProjectSession
from meridiana.gui.backend.dialogs import DialogsBackend

from quick.gestures import wait_for

setUpModule = _setup.keep_global_state


class DialogsTest(unittest.TestCase):
    def setUp(self):
        self.app = _setup.qt_or_skip()
        self.session = ProjectSession()
        self.cfg = config.Config(network_geocoding=False, network_tiles=False)
        self.backend = DialogsBackend(self.session, self.cfg)

    def tearDown(self):
        self.backend.cancel()
        self.backend.deleteLater()

    def test_new_coordinates_and_cancel_leave_project_unchanged(self):
        before = self.session.snapshot()
        self.backend.open("new")
        self.backend.setValue("query", "45.5226, 9.0300")
        self.assertTrue(self.backend.state["valid"])
        self.assertTrue(self.backend.mapBackend.marker)
        self.backend.cancel()
        self.assertEqual(before, self.session.snapshot())
        self.backend.open("new")
        self.assertFalse(self.backend.mapBackend.marker)
        self.assertFalse(self.backend.state["valid"])
        self.assertEqual("", self.backend.state["latitude"])

    def test_new_emits_complete_network_without_replacing_session(self):
        out = []
        self.backend.created.connect(out.append)
        self.backend.open("new")
        for key, value in {
            "query": "45.5226, 9.0300",
            "name": "Rho",
            "voltage_v": 400,
            "phases": "3",
            "pod": "IT001",
            "reserved": True,
            "maps_consent": True,
        }.items():
            self.backend.setValue(key, value)
        self.assertTrue(self.backend.accept())
        self.assertEqual(out[0]["site"].lat, 45.5226)
        self.assertEqual(out[0]["network"].voltage_v, 400)
        self.assertEqual(out[0]["network"].pod, "IT001")
        self.assertIn("tiles", out[0]["network_consent"])
        self.assertNotEqual(self.session.project.name, "Rho")

    def test_invalid_coordinates_never_create(self):
        self.backend.open("new")
        self.backend.setValue("query", "95, 190")
        self.assertFalse(self.backend.accept())
        self.assertFalse(self.backend.state["valid"])

    def test_site_is_one_undoable_edit(self):
        before = self.session.project.site.lat
        self.backend.open("site")
        self.backend.setValue("query", "42.1, 12.5")
        self.assertTrue(self.backend.accept())
        self.assertEqual(self.session.project.site.lat, 42.1)
        self.session.undo.undo()
        self.assertEqual(self.session.project.site.lat, before)

    def test_reserved_blocks_geocoding_even_with_global_permission(self):
        self.cfg.network_geocoding = True
        self.backend.open("new")
        self.backend.setValue("reserved", True)
        self.backend.setValue("query", "Roma")
        with patch.object(self.backend.net, "get") as get:
            self.backend.search()
            get.assert_not_called()
        self.assertTrue(self.backend.status)

    def test_search_discards_a_superseded_worker_and_finds_a_registered_site(self):
        started, released, finished = threading.Event(), threading.Event(), threading.Event()
        self.addCleanup(released.set)
        original_search = places.search

        def search(text, choices, **options):
            if text == "Roma":
                started.set()
                released.wait(5)
                finished.set()
                return [places.PlaceSuggestion("Roma", "", "", 42, 13)]
            return original_search(text, choices, **options)

        with tempfile.TemporaryDirectory() as folder:
            registry = Registry(Path(folder) / "registry.sqlite3")
            try:
                registry.replace_index([dict(path="example.mer", name="Example", address="Tiglio Nord",
                                             client_name="Cliente Nord", job_name="Commessa Nord",
                                             job_code="88101", lat=45.19, lon=9.1)])
                self.backend.set_registry(registry)
                with patch.object(places, "search", side_effect=search):
                    self.backend.editQuery("Roma")
                    wait_for(started.is_set)
                    self.backend.editQuery("Tiglo Nord")
                    wait_for(lambda: bool(self.backend.state["localPlaces"]))
                    released.set()
                    wait_for(finished.is_set)
                    wait_for(lambda: not self.backend._jobs)
                self.assertEqual(self.backend.state["localPlaces"][0]["label"], "Tiglio Nord, 88101")
                self.backend.choosePlace(0, False)
                self.assertEqual(self.backend.state["latitude"], 45.19)
            finally:
                released.set()
                registry.close()

    def test_edit_aborts_online_reply_and_ignores_a_late_answer(self):
        self.cfg.network_geocoding = True
        self.backend.editQuery("Roma")
        reply = Mock()
        with patch.object(self.backend.net, "get", return_value=reply):
            self.backend.search()
        finished = reply.finished.connect.call_args.args[0]
        self.backend.editQuery("Napoli")
        reply.abort.assert_called_once()
        finished()
        reply.readAll.assert_not_called()
        self.assertEqual(self.backend.state["onlinePlaces"], [])
        self.assertEqual(self.backend.state["query"], "Napoli")

    def test_online_result_select_and_error(self):
        self.backend.open("new")
        self.backend.show_answer(b'[{"display_name":"Roma","lat":"41.9","lon":"12.5"}]')
        self.backend.choosePlace(0, True)
        self.assertEqual(self.backend.state["latitude"], 41.9)
        self.backend.show_answer(b"broken")
        self.assertTrue(self.backend.status)

    def test_canopy_parity_and_cancel(self):
        self.backend.open("canopy")
        self.backend.setValue("rows", 2)
        spec = self.backend.canopy_spec()
        self.assertEqual(spec, canopies.Spec(rows=2))
        self.assertEqual(self.backend.state["ring"], canopies.footprint(spec, (0, 0)))
        self.backend.cancel()
        self.assertFalse(self.session.project.buildings)

    def test_template_each_shape_matches_core_and_invalid_rejected(self):
        self.backend.open("template")
        for shape in templates.KINDS:
            self.backend.setValue("shape", shape)
            self.assertEqual(self.backend.state["ring"], templates.footprint(shape))
        self.backend.setValue("shape", "L")
        self.backend.setValue("arm_south", 100)
        self.assertFalse(self.backend.accept())

    def test_shortcut_conflict_moves_key_and_cancel_preserves_config(self):
        before = dict(self.cfg.shortcuts)
        self.backend.open("shortcuts")
        ids = list(shortcuts.bindings({}))
        self.backend.assignShortcut(ids[0], "Ctrl+Shift+9")
        self.backend.assignShortcut(ids[1], "Ctrl+Shift+9")
        self.assertEqual(self.backend.bindings[ids[0]], [])
        self.backend.cancel()
        self.assertEqual(self.cfg.shortcuts, before)

    def test_registry_edit_search_series_and_guarded_removal(self):
        from contextlib import closing

        with tempfile.TemporaryDirectory() as folder, closing(Registry(Path(folder) / "registry.db")) as db:
            self.backend.set_registry(db)
            self.backend.open("registry")
            page = self.backend.registryPage
            self.assertTrue(page.saveClient("", "", "Fictional Blue"))
            client, = page.state["clients"]
            cid = client["id"]
            self.assertTrue(page.saveClient(cid, client["updated"], "Fictional Amber"))
            self.assertFalse(page.saveClient(cid, client["updated"], "Stale"))
            self.assertTrue(page.status)
            self.assertTrue(page.saveJob("", "", "00127", "Moon", cid, False))
            self.assertFalse(page.saveJob("", "", "00127", "Duplicate", cid, False))
            self.assertTrue(page.status)
            job, = page.state["jobs"]
            jid = job["id"]
            self.assertTrue(page.saveJob(jid, job["updated"], "00128", "Comet", cid, False))
            page.refreshRegistry("amber 128")
            self.assertEqual([row["name"] for row in page.state["jobs"]], ["Comet"])
            page.selectJob(jid)
            self.assertTrue(page.linkFolder(Path(folder).as_uri()))
            fid = page.state["folders"][0]["id"]
            self.assertTrue(page.manifestConsent(fid, True))
            file = Path(folder) / "Comet.mer"
            self.session.project.save(file)
            self.assertTrue(page.linkProject(file.as_uri()))
            series, = page.state["projects"]
            self.assertFalse(page.remove("client", cid, db.client(cid)["updated"]))
            self.assertFalse(page.remove("job", jid, db.job(jid)["updated"]))
            self.assertTrue(page.remove("project", series["id"], ""))
            self.assertTrue(file.is_file())
            self.assertTrue(page.remove("folder", fid, ""))
            self.assertIsNone(db.manifest_at(Path(folder)))
            self.assertTrue(page.remove("job", jid, db.job(jid)["updated"]))
            self.assertTrue(page.remove("client", cid, db.client(cid)["updated"]))
            self.assertEqual(db.list_clients(), [])
            self.backend.set_registry(None)

    def test_registry_validation_reserved_job_and_import_preview(self):
        with tempfile.TemporaryDirectory() as folder:
            registry = Registry(Path(folder) / "registry.sqlite")
            self.backend.set_registry(registry)
            self.backend.open("registry")
            self.assertFalse(self.backend.registryPage.saveClient("", "", ""))
            self.assertTrue(self.backend.registryPage.saveClient("", "", "Client"))
            cid = registry.list_clients()[0]["id"]
            self.assertFalse(self.backend.registryPage.saveJob("", "", "abc", "Job", cid, False))
            self.assertTrue(self.backend.registryPage.saveJob("", "", "00001", "Job", cid, True))
            self.backend.open("new")
            self.backend.setValue("job_id", registry.list_jobs()[0]["id"])
            self.backend.setValue("reserved", False)
            self.assertTrue(self.backend.state["reserved"])
            registry.close()
            self.backend.set_registry(None)

    def test_side_measures_formulas_and_invalid_keep_previous_geometry(self):
        self.backend.open("template")
        self.assertTrue(self.backend.editMeasure("1", "12 m + 30 cm"))
        self.assertAlmostEqual(self.backend.state["width"], 12.3)
        before = self.backend.state["ring"]
        self.assertFalse(self.backend.editMeasure("1", "-5 m"))
        self.assertEqual(self.backend.state["ring"], before)
        self.backend.open("canopy")
        self.assertTrue(self.backend.editMeasure("1", "12 m"))
        self.assertEqual(self.backend.state["bay_width"], 3)
        self.assertFalse(self.backend.editMeasure("tilt", "80"))
        self.assertEqual(self.backend.state["tilt"], 8)

    def test_map_privacy_requires_project_and_global_permission(self):
        self.backend.open("new")
        preview = self.backend.mapBackend
        self.backend.setValue("query", "45.52, 9.03")
        self.assertFalse(preview.allowed)
        self.cfg.network_tiles = True
        self.backend.setValue("reserved", True)
        self.assertFalse(preview.allowed)
        self.backend.setValue("maps_consent", True)
        self.assertTrue(preview.allowed)
        self.backend.setValue("query", "invalid")
        self.assertFalse(preview.allowed)
        self.assertEqual(preview.marker, [])

    def test_invalid_coordinate_search_never_goes_online(self):
        self.cfg.network_geocoding = True
        self.backend.open("new")
        self.backend.setValue("query", "95, 190")
        with patch.object(self.backend.net, "get") as get:
            self.backend.search()
            get.assert_not_called()
        self.assertTrue(self.backend.status)

    def test_pasted_coordinate_pair_and_invalid_network_numbers(self):
        self.backend.open("new")
        self.backend.setValue("latitude", "45.52")
        self.assertFalse(self.backend.state["valid"])
        self.backend.setValue("longitude", "9.03")
        self.assertTrue(self.backend.state["valid"])
        self.assertTrue(self.backend.mapBackend.marker)
        self.backend.setValue("longitude", "")
        self.assertFalse(self.backend.state["valid"])
        self.assertFalse(self.backend.mapBackend.marker)
        self.backend.setValue("latitude", "45,52;9,03")
        self.assertTrue(self.backend.state["valid"])
        self.assertAlmostEqual(self.backend.state["longitude"], 9.03)
        self.backend.setValue("voltage_v", float("nan"))
        self.assertEqual(self.backend.state["voltage_v"], 0)

    def test_site_cannot_move_after_drawing(self):
        self.session.edit("canopy", lambda p: canopies.add(p, canopies.Spec(), (0, 0)))
        before = self.session.snapshot()
        self.backend.open("site")
        self.backend.setValue("query", "42.1, 12.5")
        self.assertFalse(self.backend.accept())
        self.assertEqual(before, self.session.snapshot())

    def test_shortcuts_atomic_save_failure_keeps_config(self):
        from types import SimpleNamespace

        with tempfile.TemporaryDirectory() as folder:
            self.backend.paths = SimpleNamespace(
                config_file=Path(folder) / "config.json"
            )
            self.backend.open("shortcuts")
            cid = next(iter(self.backend.bindings))
            self.backend.assignShortcut(cid, "Ctrl+Shift+9")
            old = dict(self.cfg.shortcuts)
            with patch("meridiana.app.platform.config.save", side_effect=OSError("disk full")):
                self.assertFalse(self.backend.accept())
            self.assertEqual(self.cfg.shortcuts, old)
            self.assertTrue(self.backend.accept())
            self.assertEqual(
                config.load(self.backend.paths.config_file).shortcuts,
                self.cfg.shortcuts,
            )


if __name__ == "__main__":
    unittest.main()
