import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock, patch

import _setup
from meridiana.app.platform.config import Config
from meridiana.app.platform.paths import Paths
from meridiana.app.session import ProjectSession
from meridiana.gui.backend.dialogs import DialogsBackend
from meridiana.gui.backend.dialogs_map import point
from meridiana.gui.backend.files import FilesBackend
from meridiana.gui.backend.properties import PropertiesBackend
from meridiana.gui.backend.settings import SettingsBackend

from meridiana.core.model.model import Project


class ConsentJourneys(unittest.TestCase):
    def setUp(self):
        self.app = _setup.qt_or_skip()
        self.session = ProjectSession()
        self.cfg = Config(network_tiles=True, network_pvgis=True, network_geocoding=True)
        self.folder = self.enterContext(TemporaryDirectory())
        self.path = Path(self.folder)
        self.loader = self.enterContext(
            patch("meridiana.gui.backend.plan_tiles.TileLoader")
        ).return_value
        self.paths = Paths(*(self.path / name for name in ("config", "state", "data", "cache")))
        self.dialog = DialogsBackend(self.session, self.cfg, self.paths)
        self.addCleanup(self.dialog.close)

    def test_new_preview_starts_at_selected_coordinates_and_stops_on_revocation(self):
        self.dialog.open("new")
        self.dialog.setValue("reserved", True)
        preview = self.dialog.mapBackend
        self.dialog.setValue("maps_consent", True)
        self.loader.request.assert_not_called()
        first = 45.1, 9.2
        self.dialog.pickLocation(*first)
        self.assertTrue(preview.allowed)
        x, y = point(first[1], first[0])
        for call in self.loader.request.call_args_list:
            _source, zoom, column, row = call.args
            self.assertLess(abs(column - x * 2**zoom), 2)
            self.assertLess(abs(row - y * 2**zoom), 2)
        self.assertTrue(self.loader.request.called)
        self.dialog.setValue("maps_consent", False)
        self.assertFalse(preview.allowed)
        self.assertTrue(self.loader.offline)
        self.loader.keep_only.assert_called_with(set())
        self.loader.request.reset_mock()
        preview.viewport(x, y, 14, 640, 480)
        self.loader.request.assert_not_called()

    def test_find_site_waits_for_interaction_and_previous_preview_is_dropped(self):
        self.session.project.network_consent = self.session.project.consent_for("tiles", True)
        self.dialog.open("site")
        preview = self.dialog.mapBackend
        preview.viewport(*preview.center, preview.zoom, 640, 480)
        self.loader.request.assert_not_called()
        self.dialog.browsePreview()
        self.assertTrue(preview.allowed)
        self.assertTrue(self.loader.request.called)
        self.cfg.network_tiles = False
        self.dialog.refresh_privacy()
        self.assertTrue(self.loader.offline)
        self.cfg.network_tiles = True
        self.dialog.refresh_privacy()
        self.assertTrue(preview.allowed)
        self.session.new()
        self.assertFalse(preview.allowed)
        self.assertFalse(preview.tiles)

    def test_station_fallback_is_opt_in_even_for_an_ordinary_project(self):
        files = FilesBackend(self.session, self.cfg, self.paths)
        self.addCleanup(files.close)
        self.dialog.created.connect(files.createProject)
        self.dialog.open("new")
        self.dialog.pickLocation(43, 12)
        self.assertFalse(self.session.project.online_allowed("epw", True))
        self.dialog.setValue("epw_consent", True)
        self.assertTrue(self.dialog.accept())
        project = self.session.project
        self.assertTrue(project.online_allowed("epw", True))
        self.assertFalse(project.online_allowed("epw", False))
        old = Project.from_json(dict(project.to_json(), version=37))
        self.assertFalse(old.online_allowed("epw", True))
        path = self.path / "station.mer"
        project.save(path)
        loaded, _ = Project.load(path)
        self.session.take(loaded, path, saved=True)
        self.assertTrue(loaded.online_allowed("epw", True))
        properties = PropertiesBackend(self.session)
        self.addCleanup(properties.close)
        self.assertTrue(properties.commit("reserved", True))
        self.assertFalse(self.session.project.online_allowed("epw", True))
        self.assertTrue(properties.commit("consent.pvgis", True))
        self.assertTrue(self.session.project.online_allowed("epw", True))
        self.assertTrue(properties.commit("consent.epw", False))
        self.assertFalse(self.session.project.online_allowed("epw", True))
        self.assertTrue(self.session.project.online_allowed("pvgis", True))

    def test_new_consent_persists_and_properties_revoke_it_independently(self):
        files = FilesBackend(self.session, self.cfg, self.paths)
        self.addCleanup(files.close)
        self.dialog.created.connect(files.createProject)
        self.dialog.open("new")
        self.dialog.setValue("reserved", True)
        self.dialog.pickLocation(43, 12)
        self.dialog.setValue("pvgis_consent", True)
        self.assertTrue(self.dialog.accept())
        project = self.session.project
        self.assertTrue(project.online_allowed("pvgis", True))
        self.assertFalse(project.online_allowed("tiles", True))
        path = self.path / "synthetic.mer"
        project.save(path)
        loaded, _ = Project.load(path)
        self.session.take(loaded, path, saved=True)
        properties = PropertiesBackend(self.session)
        self.addCleanup(properties.close)
        self.assertTrue(properties.commit("consent.tiles", True))
        self.assertTrue(properties.commit("consent.pvgis", False))
        self.assertEqual(set(loaded.network_consent), {"tiles"})

    def test_wms_and_wmts_follow_consent_and_abort_on_revocation_or_switch(self):
        self.session.project.reserved = True
        self.cfg.map_sources = [
            {"key": kind, "kind": kind, "url": "https://example.invalid/maps"}
            for kind in ("wms", "wmts")
        ]
        settings = SettingsBackend(self.cfg, session=self.session)
        self.addCleanup(settings.close)
        service = settings.services
        service.net = Mock()
        for index in range(2):
            with self.subTest(kind=index):
                self.assertFalse(service.readCapabilities(index))
                self.session.edit("Grant", lambda p: setattr(p, "network_consent", p.consent_for("tiles", True)))
                reply = service.net.get.return_value = Mock()
                self.assertTrue(service.readCapabilities(index))
                if index == 0:
                    self.session.edit("Revoke", lambda p: setattr(p, "network_consent", p.consent_for("tiles", False)))
                else:
                    self.session.new()
                reply.abort.assert_called_once()
                self.assertFalse(service.mapBusy)
