"""What the plan offers while the chosen background cannot be drawn."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import _setup
from PySide6.QtCore import QByteArray, QBuffer, QIODevice, QPointF, QTimer
from PySide6.QtGui import QImage
from PySide6.QtNetwork import QNetworkAccessManager, QNetworkReply, QNetworkRequest

from meridiana.app.maps import tiles
from meridiana.core.model import model
from meridiana.gui.backend import plan_tiles
from quick.gestures import click, item, pump, wait_for, wait_for_layout


def setUpModule():
    _setup.keep_global_state()


class Reply(QNetworkReply):
    """Qt delivers both finished and abort in the same way as for a real connection."""

    def __init__(self, request, outcome):
        super().__init__()
        self.setRequest(request)
        self.setUrl(request.url())
        self.setHeader(QNetworkRequest.ContentTypeHeader, 'image/png')
        self.payload = QByteArray()
        if outcome == 'image':
            image = QImage(256, 256, QImage.Format_RGB32)
            image.fill(0xff709b87)
            buf = QBuffer(self.payload)
            buf.open(QIODevice.WriteOnly)
            image.save(buf, 'PNG')
        elif outcome == 'invalid':
            self.payload = QByteArray(b'bad image')
        else:
            self.setError(outcome, 'https://private.invalid/?key=secret')
        QTimer.singleShot(0, self, self.finish)

    def readAll(self):
        return self.payload

    def abort(self):
        self.setError(QNetworkReply.OperationCanceledError, 'cancelled')
        self.finish()

    def finish(self):
        if not self.isFinished():
            self.setFinished(True)
            self.finished.emit()


class Background(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = _setup.qt_or_skip()

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.cache = Path(temp.name)
        self.calls = []
        self.outcome = 'image'

        def get(request):
            reply = Reply(request, self.outcome)
            self.calls.append(reply)
            return reply

        self.enterContext(patch.object(QNetworkAccessManager, 'get', side_effect=get))
        self.enterContext(patch.object(plan_tiles, 'RETRIES', ()))

    def test_errors_are_safe_retryable_and_do_not_loop_on_the_same_tiles(self):
        for outcome, why in [(QNetworkReply.NetworkSessionFailedError, 'connection'),
                             (QNetworkReply.ServiceUnavailableError, 'service'), ('invalid', 'invalid')]:
            with self.subTest(outcome=outcome):
                self.outcome = outcome
                maps = plan_tiles.MapController(self.cache, sources={'osm': tiles.SOURCES['osm']})
                self.addCleanup(maps.close)
                maps.setSource('osm')
                self.assertEqual(maps.notice['kind'], 'loading')
                wait_for(lambda m=maps, k=why: m.notice['kind'] == k, seconds=3)
                self.assertNotIn('secret', maps.notice['text'])
                self.assertEqual(maps.notice['action'], 'retry')
                pump(100)
                count = len(self.calls)
                pump(100)
                self.assertEqual(len(self.calls), count)
                maps.close()

    def test_an_exhausted_fallback_still_offers_an_image_and_never_says_it_is_using_none(self):
        maps = plan_tiles.MapController(self.cache, sources={'osm': tiles.SOURCES['osm']})
        self.addCleanup(maps.close)
        state = maps.state
        state.choice = 'osm'
        state.fallback_from = 'osm'
        state.source = tiles.NONE
        notice = state.notice('', 'service')
        self.assertEqual(notice['action'], 'retry')
        self.assertNotEqual(notice['text'], state.fallback_message)
        self.assertFalse(notice.get('replaced'))

    def test_coverage_and_no_background_are_different(self):
        maps = plan_tiles.MapController(self.cache, offline=True)
        self.addCleanup(maps.close)
        other = next(s for s in maps.state.sources.values() if not s.covers(9.19, 45.4642))
        maps.setSource(other.key)
        self.assertEqual(maps.notice['kind'], 'coverage')
        maps.setSource('osm')
        self.assertEqual(maps.notice['kind'], 'offline')
        maps.setSource('pcn')
        maps.updateView(500000, 500000, 500100, 500100, 1)
        self.assertEqual(maps.notice['kind'], 'coverage')
        maps.setSource('none')
        self.assertFalse(maps.notice['text'])
        self.assertFalse(self.calls)

    def test_reserved_plan_actions_cache_and_permissions_in_the_workbench(self):
        from meridiana.gui.application import QuickWindow, create_app
        create_app()
        host = QuickWindow(model.Project(reserved=True), self.cache, real_views=True)
        self.addCleanup(host.close)
        win, maps, session = host.window, host.plan.maps, host.bridge.session
        _setup.show_fixture(win, (1600, 960))
        host.shell.trigger('phase_model')
        host.shell.trigger('view_plan')
        host.plan.chooseMapOptions({'source': 'osm'})
        pump(350)
        self.assertEqual(self.calls, [])
        self.assertEqual(maps.notice['kind'], 'project')
        self.assertTrue(item(win, 'mapNotice').isVisible())
        button = item(win, 'mapNoticeClose')
        click(self.app, win, button.mapToScene(button.boundingRect().center()))
        self.assertFalse(item(win, 'mapNotice').isVisible())
        session.take(model.Project(reserved=True), None, saved=True)
        wait_for(lambda: item(win, 'mapNotice').isVisible(), seconds=2)
        self.assertFalse(self.calls)
        settings = host.parts.controllers['settings']
        settings.setValue('network_tiles', False)
        self.assertEqual(maps.notice['kind'], 'settings')
        button = item(win, 'mapNoticeSettings')
        click(self.app, win, button.mapToScene(button.boundingRect().center()))
        wait_for(lambda: win.property('fileOpen'))
        self.assertEqual(host.parts.controllers['files'].section, 'preferences:privacy')
        host.shell.fileOpenRequested.emit(False)
        wait_for(lambda: not win.property('fileOpen'))
        settings.setValue('network_tiles', True)
        wait_for_layout(win)
        button = item(win, 'mapNoticeAllow')
        click(self.app, win, button.mapToScene(QPointF(button.width()/2, button.height()/2)))
        self.assertTrue(session.project.reserved)
        self.assertEqual(set(session.project.network_consent), {'tiles'})
        wait_for(lambda: bool(maps.tileParts) and not maps.notice['text'])
        session.undo.undo()
        self.assertFalse(session.project.network_consent)
        count = len(self.calls)
        self.assertTrue(maps.tileParts)
        maps.updateView(8000, 8000, 8200, 8200, 1)
        pump(350)
        self.assertEqual(len(self.calls), count)
        self.assertEqual(maps.notice['kind'], 'project')
        maps.setSource('none')
        self.assertFalse(item(win, 'mapNotice').isVisible())
