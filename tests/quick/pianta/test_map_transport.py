"""Map transport follows project consent and preferences before rendering."""
import tempfile
import unittest
from pathlib import Path
from threading import Event
from types import SimpleNamespace
from unittest.mock import patch

from PySide6.QtCore import QObject, Signal
from PySide6.QtGui import QImage
from PySide6.QtNetwork import QNetworkReply
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication

from meridiana.app.maps import tiles
from meridiana.app.platform.config import Config
from meridiana.app.session import ProjectSession
from meridiana.core.model.model import Project, Site
from meridiana.gui.backend import plan_decode, plan_offline, plan_part, plan_sources, plan_tiles
from meridiana.gui.backend.plan import PlanController
from meridiana.gui.backend.properties import PropertiesBackend
from meridiana.gui.backend.settings import SettingsBackend


class Reply(QObject):
    finished = Signal()
    readyRead = Signal()

    def __init__(self):
        super().__init__()
        self.aborted = False

    def readAll(self):
        return b''

    def header(self, name):
        return 'text/xml'

    def error(self):
        return QNetworkReply.NetworkError.ContentNotFoundError

    def errorString(self):
        return 'unavailable'

    def isOpen(self):
        return True

    def abort(self):
        self.aborted = True


class Workbench(QObject):
    phaseChanged = Signal()
    fileOpenChanged = Signal()
    planStatusChanged = Signal()

    planStatus = ''

    def set_notice_text(self, text):
        pass

    def register_command(self, name, handler):
        pass


class TransportTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        directory = self.enterContext(tempfile.TemporaryDirectory())
        self.root = Workbench()
        self.requests = []

        def get(request):
            reply = Reply()
            self.requests.append((request.url().toString(), reply))
            return reply

        for module in (plan_tiles, plan_offline, plan_sources):
            self.enterContext(patch.object(module, 'QNetworkAccessManager',
                                           return_value=SimpleNamespace(get=get)))
        self.cache = Path(directory)
        self.cfg = Config(background='osm')

    def start(self, consent, before=None):
        project = Project(site=Site(lat=45, lon=9), reserved=True, network_consent=consent)
        self.session = ProjectSession(project)
        if before is not None:
            self.session.subscribe(before, at_once=True)
        self.properties = PropertiesBackend(self.session)
        self.settings = SettingsBackend(self.cfg)
        self.plan = PlanController(self.session, cache=self.cache, manage_layout=False)
        self.addCleanup(self.plan.close)
        self.maps = self.plan.maps
        self.view()
        self.assertFalse(self.requests, 'tiles were sent before the preferences were installed')
        window = SimpleNamespace(plan=self.plan, shell=self.root, cfg=self.cfg,
                                 parts=SimpleNamespace(controllers={'settings': self.settings}))
        plan_part.install(None, self.session, self.cache, window).bind(self.root)

    def view(self):
        self.plan.viewSettled(-100, -100, 100, 100, 2, 1)

    def test_replacing_a_source_address_invalidates_inflight_tiles_and_memory(self):
        def source(host):
            return dict(key='user-test', kind='xyz', name='Test', attribution='Test',
                        url='https://' + host + '.invalid/{z}/{x}/{y}.png')
        self.cfg.map_sources = [source('first')]
        self.cfg.background = 'user-test'
        self.start({'tiles': '2026-12-22'})
        loader = self.maps.loader
        old = dict(loader.in_flight)
        tile = next(t for t in old.values() if t in self.maps.state.wanted)
        self.maps.provider.put('old', tile, QImage(16, 16, QImage.Format_RGB32))
        self.maps.configure(custom_sources=[source('second')])
        self.assertTrue(all(reply.aborted for reply in old))
        for reply in old:
            reply.finished.emit()
        self.assertNotIn(tile, self.maps.provider)
        self.assertNotIn(tile, self.maps.state.loaded)
        self.assertTrue(loader.in_flight)

    def test_failed_area_can_be_restarted_explicitly_and_empty_files_are_missing(self):
        self.enterContext(patch.object(plan_offline, 'area_tiles', return_value=[(3, 5, 2)]))
        self.enterContext(patch.object(plan_offline, 'START_DELAY', 60))
        self.enterContext(patch.object(plan_offline, 'RETRIES', ()))
        self.cfg.background = 'pcn'
        self.start({'tiles': '2026-12-22'})
        area = self.maps.area
        area.start()
        next(iter(area.in_flight)).finished.emit()
        self.assertTrue(area.finished and area.failed)
        self.assertEqual(self.maps.notice['kind'], 'area')
        self.assertEqual(self.maps.notice['action'], 'retry')
        path = plan_decode.tile_path(self.cache, area.source, 3, 5, 2)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.touch()
        self.maps.retryBackground()
        self.assertIsNot(self.maps.area, area)
        self.assertNotEqual(self.maps.notice['kind'], 'area')
        self.assertEqual(self.maps.area.todo, [(3, 5, 2)])

    def test_cache_error_log_excludes_local_paths_and_tile_coordinates(self):
        with patch.object(plan_decode.tempfile, 'mkstemp', side_effect=OSError(28, 'Full', 'private/19/5/2')), \
                patch.object(plan_decode.log, '_write') as logged:
            self.assertTrue(plan_decode.store_and_decode(self.cache / 'tile', b'data', Event()).isNull())
        logged.assert_called_once()
        self.assertNotIn('private', str(logged.call_args))
        self.assertIn('28', str(logged.call_args))

    def test_reserved_with_existing_consent_starts_online(self):
        self.start({'tiles': '2026-12-22'})
        self.assertTrue(self.requests, 'reserved project with tile consent sent no requests')

    def test_revocation_aborts_active_requests_before_returning(self):
        self.start({})
        self.assertFalse(self.requests)
        self.assertTrue(self.properties.commit('consent.tiles', True))
        self.assertTrue(self.requests, 'granting tile consent sent no requests')
        active = [reply for _, reply in self.requests]
        self.assertTrue(self.properties.commit('consent.tiles', False))
        self.assertTrue(all(reply.aborted for reply in active))
        self.view()
        self.assertEqual(len(self.requests), len(active))

    def test_leaving_and_reentering_reserved_is_immediate_without_creating_consent(self):
        self.start({})
        self.assertTrue(self.properties.commit('reserved', False))
        self.assertTrue(self.requests)
        active = [reply for _, reply in self.requests]
        self.assertTrue(self.properties.commit('reserved', True))
        self.assertTrue(all(reply.aborted for reply in active))
        self.assertEqual(self.session.project.network_consent, {})
        self.assertEqual(self.maps.blocked_by, 'project')
        self.view()
        self.assertEqual(len(self.requests), len(active))
        self.session.undo.undo()
        self.assertGreater(len(self.requests), len(active))
        self.session.undo.redo()
        self.assertTrue(self.maps.loader.offline)

    def test_project_and_settings_listeners_see_the_live_permission_before_refresh(self):
        seen = []

        def observe(topics):
            if topics & {'file', 'project:privacy'}:
                self.view()
                seen.append(self.maps.blocked_by)

        self.start({'tiles': '2026-12-22'}, observe)
        self.settings.stateChanged.connect(lambda: (self.view(), seen.append(self.maps.blocked_by)))
        active = [reply for _, reply in self.requests]
        self.assertTrue(self.properties.commit('consent.pvgis', True))
        self.assertEqual(len(self.requests), len(active))
        self.assertFalse(any(reply.aborted for reply in active))
        self.properties.commit('consent.tiles', False)
        self.assertEqual(seen[-1], 'project')
        self.assertTrue(all(reply.aborted for reply in active))
        self.session.undo.undo()
        self.assertEqual(seen[-1], '')
        self.assertGreater(len(self.requests), len(active))
        self.session.undo.redo()
        self.assertEqual(seen[-1], 'project')
        self.settings.setValue('network_tiles', False)
        self.assertEqual(seen[-1], 'settings')
        self.session.undo.undo()
        self.assertEqual(seen[-1], 'settings')
        self.settings.setValue('network_tiles', True)
        self.assertEqual(seen[-1], '')

    def test_switching_files_never_sends_tiles_from_the_previous_site(self):
        self.start({})
        self.maps.setSource('osm')
        old_urls = {tiles.SOURCES['osm'].tile_url(z, x, y)
                    for _, z, x, y in self.maps.state.wanted | self.maps.state.backdrop}
        self.session.take(Project(site=Site(lat=-33, lon=151)), None, saved=True)
        self.assertTrue(self.requests)
        self.assertTrue(old_urls.isdisjoint(url for url, _ in self.requests))
        active = [reply for _, reply in self.requests]
        self.session.take(Project(site=Site(lat=45, lon=9), reserved=True), None, saved=True)
        self.assertTrue(all(reply.aborted for reply in active))
        self.assertEqual(len(self.requests), len(active))

    def test_world_source_and_zoom_never_bypass_project_privacy(self):
        self.start({})
        self.plan.viewSettled(-1e7, -1e7, 1e7, 1e7, 2000, 1)
        self.assertTrue(self.maps.equalEarth)
        self.assertFalse(self.requests)
        self.properties.commit('consent.tiles', True)
        self.assertFalse(self.requests)
        self.view()
        self.assertTrue(self.requests)
        count = len(self.requests)
        self.properties.commit('consent.tiles', False)
        self.settings.setValue('background', 'pcn')
        self.plan.viewSettled(-50, -50, 50, 50, .5, 2)
        self.maps._ask_ahead()
        self.assertEqual(len(self.requests), count)
        self.properties.commit('consent.tiles', True)
        self.assertGreater(len(self.requests), count)
        self.assertEqual(self.maps.sourceKey, 'pcn')

    def test_area_capabilities_and_retries_are_cancelled_and_late_results_ignored(self):
        self.enterContext(patch.object(plan_offline, 'area_tiles', return_value=[(3, 5, 2)]))
        self.enterContext(patch.object(plan_offline, 'START_DELAY', 60))
        self.enterContext(patch.object(plan_tiles, 'RETRIES', (.05,)))
        self.cfg.background = 'pcn'
        self.start({'tiles': '2026-12-22'})
        area = self.maps.area
        self.assertIsNotNone(area)
        area.start()
        self.assertTrue(area.in_flight)
        editor = self.plan.sourceEditor
        late = []
        for kind in ('wms', 'wmts'):
            editor.load_preferences('pcn', [dict(key='user-test', kind=kind, name='test',
                                               url='https://example.invalid/ogc', attribution='test')])
            editor.readCapabilities()
            late.append(editor._reply)
            self.assertIsNotNone(late[-1])
        self.assertTrue(late[0].aborted)
        loader = self.maps.loader
        reply = next(iter(loader.in_flight))
        tile = loader.in_flight[reply]
        reply.finished.emit()
        self.assertIn(tile, loader.retrying)
        self.assertTrue(self.maps._ahead.isActive())
        number = loader.number
        area_replies = list(area.in_flight)
        self.properties.commit('consent.tiles', False)
        self.assertFalse(loader.queue or loader.retrying or loader.in_flight)
        self.assertFalse(self.maps._ahead.isActive())
        self.assertIsNone(self.maps.area)
        self.assertTrue(area.stopped)
        self.assertTrue(all(reply.aborted for reply in area_replies))
        self.assertTrue(late[1].aborted)
        self.properties.commit('consent.tiles', True)
        self.assertIsNot(self.maps.area, area)
        self.assertNotEqual(self.maps.notice['kind'], 'area')
        self.assertEqual(self.maps.area.area, area.area)
        sent = len(self.requests)
        for reply in late + area_replies:
            reply.finished.emit()
        self.assertFalse(editor._jobs)
        # A decoder completing from the old generation cannot touch a new request for the same tile.
        loader.arriving[tile] = 'new request'
        plan_decode._HUB._deliver_arrived(number, tile, QImage())
        self.assertEqual(loader.arriving[tile], 'new request')
        QTest.qWait(70)  # wait: observe the full 50 ms retry interval after consent is revoked
        self.assertEqual(len(self.requests), sent)
