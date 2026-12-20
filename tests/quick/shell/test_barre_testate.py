"""Every bar of every card, in every phase (Daniel 18/12/2026, from the comparison page of the views: the head of
«Relazione tecnica» in Export, with «Pagina 1 di 30» and the zoom, pressed against the top border: the margin above
different from the one under and at the sides), then «le barre del titolo, qualsiasi elemento contengano, ... devono
avere le stesse dimensioni, e da tutti gli elementi ci devono essere gli stessi spazi». The kit's rule (app-template
#80, ControlMetrics.headBar): every bar of a card, a group's tabs and the bar of the results' tabs one height, every
thing in it a control high, headInset from the sides and headGap between two (tests/quick/aiuti/testate.py).

Before (db7a34ce): CardLayout raised the head's row by half the difference between its tools and the title (the
report's head 5 px from the border, 13 under it), and the bar of the results' tabs had 8 px above and under its tabs.
Before (5fe34865): the bars 50 high (54 with a field) at 13 from the border, the «?» and the cross 24 or 20 high, the
results' tabs as wide as their words, far from the switch."""
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from PySide6.QtCore import QMetaObject

import _setup
from meridiana.gui.style.design import Size
from quick.aiuti.testate import head_records, visible
from quick.gestures import item, pump, wait_for

if os.environ.get('QT_QPA_PLATFORM') == 'offscreen':
    os.environ.setdefault('QSG_RENDER_LOOP', 'basic')

setUpModule = _setup.keep_global_state

PHASES = ('model', 'plant', 'production', 'consumption', 'economics', 'report')
# the cards a person sees in each phase, which must be measured there (their names in head_records)
EXPECTED = {
    'model': {'leftPanel', 'rightPanel'},
    'plant': {'leftPanel'},
    'production': {'result-head'},
    'consumption': {'result-head'},
    'economics': {'result-head'},
    'report': {'phasePageLoader-report', 'contentsPanel', 'rightPanel'},
}


class HeadBars(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = _setup.qt_or_skip()
        os.environ['MERIDIANA_WORKERS'] = '1'
        from _fixtures import mixed
        from meridiana.app import jobs, pipeline
        from meridiana.gui.application import QuickWindow, create_app
        from meridiana.gui.sample import recorded_weather
        create_app()
        cls.offline = patch('requests.sessions.Session.request', side_effect=AssertionError('network forbidden'))
        cls.offline.start()
        cls.folder = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        cache = Path(cls.folder.name)
        project = mixed()
        # a small plant: the bars are measured, not the computation
        for sf in project.subfields:
            x, y = sf.ring[0]
            sf.ring = [[x, y], [x + 10, y], [x + 10, y + 8], [x, y + 8]]
            sf.params['stack'] = 1
        assert recorded_weather(project, cache), 'recorded weather available'
        cls.host = QuickWindow(project, cache, real_views=True, theme={'theme': 'light', 'reducedMotion': True})
        cls.host.bridge.configure_background(enabled=False)
        cls.host.cfg.network_tiles = cls.host.cfg.network_geocoding = cls.host.cfg.network_pvgis = False
        cls.host.plan.configureMaps({'offline': True})
        cls.win = cls.host.window
        _setup.show_fixture(cls.win, (1440, 840))
        session = cls.host.bridge.session
        results, keys, _ = jobs.layout_of(session.project)
        cls.host.bridge.accept_layout(session.generation, results, keys)
        wait_for(lambda: not session.telling() and not cls.host.parts.controllers['plant'].busy, 60)
        energy = pipeline.compute(session.project, results, cache, fetch=False).as_dict()
        session.take_year(results, keys, energy)
        wait_for(lambda: not session.telling() and not cls.host.parts.controllers['results'].busy, 60)
        pump(300)

    @classmethod
    def tearDownClass(cls):
        cls.host.close()
        cls.offline.stop()
        cls.folder.cleanup()

    def phase(self, key):
        self.win.showPhase(key)
        controllers = self.host.parts.controllers
        wait_for(lambda: self.win.property('phase') == key and not self.host.bridge.session.telling()
                 and all(not controllers[k].property('busy') for k in ('checks', 'plant', 'results', 'report')
                         if k in controllers), 120)
        if key == 'report':
            report = controllers['report']
            wait_for(lambda: not report.busy and report.pages and report.outline, 180)
        pump(900)

    def check(self, key, expected=None):
        records = head_records(self.win)
        names = {r['name'] for r in records}
        expected = EXPECTED[key] if expected is None else expected
        self.assertTrue(expected <= names, f'{key}: not measured {expected - names} (measured {names})')
        bad = [r for r in records if not r['ok']]
        self.assertEqual(bad, [], f'{key}: {bad}')
        return records

    def test_every_bar_of_every_phase(self):
        for key in PHASES:
            with self.subTest(phase=key):
                self.phase(key)
                self.check(key)

    def test_a_group_of_tabs(self):
        # Checks put with Project, as tabs, on the left (as test_aggancio does)
        self.phase('model')
        checks = item(self.win, 'checksPanel')
        zone, opened = checks.property('zone'), checks.property('opened')
        workspace = item(self.win, 'workspace')
        self.addCleanup(lambda: (checks.setProperty('zone', zone), checks.setProperty('opened', opened),
                                 QMetaObject.invokeMethod(workspace, 'arrangementChanged'), pump(600)))
        checks.setProperty('opened', True)
        checks.setProperty('zone', 'left')
        QMetaObject.invokeMethod(workspace, 'arrangementChanged')
        pump(900)
        records = self.check('model', {'leftPanel'})
        self.assertIn('bar-thing', {r['kind'] for r in records if r['name'] == 'leftPanel'})
        # the group's tabs are a thing of the bar, a control high (its box measured with the others by head_records)
        tabs = [i for i in visible(self.win.contentItem()) if i.objectName().endswith('GroupTabs') and i.width() > 0
                and i.opacity() > 0]
        self.assertTrue(tabs)
        self.assertEqual({group.height() for group in tabs}, {Size.CONTROL})


if __name__ == '__main__':
    unittest.main()
