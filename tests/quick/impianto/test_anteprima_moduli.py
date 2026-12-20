"""The typical layout at the head of the Plant's «Modules» (piano dei ritocchi 10/12/2026, point 6, variant A): always
there for one sub-field and for the defaults, its measures written in their pills as in the dialogs' previews, and a
value written there is the same change as the same value written in its field below."""
import copy
import math
from dataclasses import replace
import os
import tempfile
import unittest
from functools import partial
from pathlib import Path

import _setup
from _fixtures import capannone
from PySide6.QtCore import QPointF, Qt
from PySide6.QtTest import QTest
from meridiana import i18n
from meridiana.gui.application import QuickWindow, create_app
from quick.gestures import item, pump, wait_for

setUpModule = _setup.keep_global_state

if os.environ.get('QT_QPA_PLATFORM') == 'offscreen':
    os.environ.setdefault('QSG_RENDER_LOOP', 'basic')


def within(root, name):
    stack = [root]
    while stack:
        node = stack.pop()
        if node.objectName() == name and node.isVisible():
            return node
        stack.extend(node.childItems())
    return None


class TypicalPreview(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(i18n.setup, i18n.language())
        cls.app = _setup.qt_or_skip()
        create_app()
        i18n.setup('it')
        cls.folder = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        cls.host = QuickWindow(capannone(), Path(cls.folder.name), real_views=True,
                               theme={'theme': 'light', 'accent': 'indigo', 'backgrounds': 'grey'})
        cls.win = cls.host.window
        cls.win.resize(1600, 960)
        cls.win.show()
        cls.session = cls.host.bridge.session
        cls.panels = cls.host.parts.controllers['plantPanels']
        cls.actions = cls.host.parts.controllers['plantActions']
        cls.host.shell.trigger('phase_plant')
        pump(500)

    @classmethod
    def tearDownClass(cls):
        cls.host.close()
        cls.folder.cleanup()

    def setUp(self):
        self.sf = self.session.project.subfields[0]
        self.session.select('subfield', self.sf.id)
        self.actions.openSection('panels')
        pump(300)
        wait_for(lambda: not self.session.telling() and self.panels.kind == 'subfield', 10)
        self.side = item(self.win, 'plant-inspector')
        wait_for(lambda: within(self.side, 'typical-preview') is not None, 10)

    def settle(self):
        pump(100)
        wait_for(lambda: not self.session.telling(), 10)

    def preview(self):
        return within(self.side, 'typical-preview')

    def pill(self, key):
        wait_for(lambda: within(self.preview(), 'typicalPill_' + key) is not None, 10)
        return within(self.preview(), 'typicalPill_' + key)

    def click(self, target):
        centre = target.mapToScene(QPointF(target.width() / 2, target.height() / 2)).toPoint()
        QTest.mouseClick(self.win, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, centre)
        pump(50)

    def write_in_pill(self, key, text):
        self.click(self.pill(key))
        field = within(self.preview(), 'typical_measure')
        self.assertIsNotNone(field, key)
        editor = within(field, 'overlayFieldInput')
        self.assertTrue(editor.hasActiveFocus())
        QTest.keyClick(self.win, Qt.Key.Key_A, Qt.KeyboardModifier.ControlModifier)
        for char in text:
            QTest.keyClick(self.win, char)
        QTest.keyClick(self.win, Qt.Key.Key_Return)
        self.settle()

    def test_it_is_there_for_a_sub_field_and_for_the_defaults(self):
        preview = self.preview()
        self.assertGreater(preview.height(), preview.width() * .6)
        drawing = preview.property('drawing')
        self.assertEqual(len(drawing['plan']['modules']), 8)
        self.session.select('site', '')
        wait_for(lambda: not self.session.telling() and self.panels.kind == 'defaults', 10)
        pump(200)
        self.assertIsNotNone(self.preview())

    def test_as_the_surface_uses_the_same_mounting_as_a_new_subfield(self):
        project = self.session.project
        building, = project.buildings
        roof, defaults = building.roof, project.layout_defaults.copy()

        def configure(project, tilt, portrait):
            project.buildings[0].roof = replace(roof, type='mono', tilt=tilt) if tilt else roof
            project.layout_defaults = {**defaults, 'portrait': portrait}

        def restore(project):
            project.buildings[0].roof = roof
            project.layout_defaults = defaults

        try:
            for tilt, mounting in ((32., 'coplanar'), (0., 'tilted_anchored'), (8., 'coplanar')):
                for portrait in (True, False):
                    with self.subTest(tilt=tilt, portrait=portrait):
                        self.session.edit('Test roof', partial(configure, tilt=tilt, portrait=portrait))
                        self.session.select('pitch', building.id + ':0')
                        self.settle()
                        self.assertEqual(self.panels.kind, 'defaults')
                        self.assertEqual(self.panels.field('params.mounting').data['value'], '')
                        pitch = building.pitch_ref(0)
                        sample = project.new_subfield('sample', 'Sample', building.footprint, building.id, pitch)
                        self.assertEqual(sample.params['mounting'], mounting)
                        result = project.fill(sample)
                        self.assertGreater(result.count, 0)
                        side = self.panels.typical(446.)['section']
                        (x0, y0), (x1, y1) = side['tables'][0]
                        slope = math.degrees(math.atan2(y0 - y1, x1 - x0))
                        self.assertAlmostEqual(slope, result.modules[0].tilt)
                        if mounting == 'coplanar':
                            self.assertEqual(side['posts'], [])
                            self.assertIsNone(side['sun'])
                        else:
                            self.assertTrue(side['posts'])
        finally:
            self.session.edit('Restore roof', restore)
            self.session.select('subfield', self.sf.id)
            self.settle()

    def test_a_value_written_in_a_pill_is_the_change_of_its_field(self):
        before = copy.deepcopy(self.sf.params)
        self.write_in_pill('params.gap', '0,05')
        by_pill = copy.deepcopy(self.session.project.subfields[0].params)
        self.assertEqual(by_pill['gap'], 0.05)
        self.assertIsNone(within(self.preview(), 'typical_measure'))       # the field closed, the pill back
        self.assertEqual(self.pill('params.gap').property('value'), '0,05')
        self.assertEqual(self.panels.field('params.gap').data['value'], 0.05)
        # one step of Undo takes it back, as for the field
        self.session.undo.undo()
        self.settle()
        self.assertEqual(self.session.project.subfields[0].params, before)
        # the same text in the field: the same parameters
        self.assertTrue(self.panels.commit('params.gap', '0,05'))
        self.settle()
        self.assertEqual(self.session.project.subfields[0].params, by_pill)
        self.session.undo.undo()
        self.settle()

    def test_hover_includes_results_and_edit_keeps_the_span_lit(self):
        self.pill('params.gap')
        art = within(self.preview(), 'typical-dimensions')
        self.assertIsNotNone(art)
        for key in ('clearance', 'params.azimuth', 'params.gap'):
            pill = self.pill(key)
            pos = pill.mapToScene(QPointF(pill.width()/2, pill.height()/2)).toPoint()
            QTest.mouseMove(self.win, pos)
            wait_for(lambda k=key: art.property('lit') == k, 2)
        self.click(pill)
        try:
            QTest.mouseMove(self.win, self.preview().mapToScene(QPointF(5, 5)).toPoint())
            pump(40)
            self.assertEqual(art.property('lit'), 'params.gap')
        finally:
            QTest.keyClick(self.win, Qt.Key.Key_Escape)
            pump(50)
        self.assertEqual(art.property('lit'), '')

    def test_edit_stays_centred(self):
        def centre(o):
            return o.mapToScene(QPointF(o.width() / 2, o.height() / 2))
        for key in ('params.gap', 'params.tilt', 'params.edge'):
            pill, neighbour = self.pill(key), self.pill('params.azimuth')
            anchor, height, other = centre(pill), pill.height(), centre(neighbour)
            self.click(pill)
            try:
                field = within(self.preview(), 'typical_measure')
                self.assertIsNotNone(field)
                editor = within(field, 'overlayFieldInput')
                unit = next(c for c in field.childItems() if c.property('text') == field.property('unit'))
                for text in ('', '1', '123456789'):
                    for char in text:
                        QTest.keyClick(self.win, char)
                    pump(30)
                    self.assertEqual(centre(neighbour), other)
                    self.assertEqual(centre(field), anchor, key)
                    self.assertEqual(field.height(), height)
                    self.assertAlmostEqual(editor.x(), field.width() - unit.x() - unit.width(), delta=.5)
                    self.assertLessEqual(editor.x() + editor.width(), unit.x())
            finally:
                QTest.keyClick(self.win, Qt.Key.Key_Escape)
                pump(50)

    def test_the_tilt_written_turns_the_section(self):
        self.write_in_pill('params.tilt', '25')
        self.assertEqual(self.session.project.subfields[0].params['tilt'], 25.)
        arc = self.preview().property('drawing')['section']['arc']
        self.assertAlmostEqual(arc['angle'], 25.)
        self.session.undo.undo()
        self.settle()

    def test_a_value_refused_keeps_the_field_open_and_changes_nothing(self):
        before = copy.deepcopy(self.sf.params)
        self.write_in_pill('params.gap', '9')        # «Between modules» goes up to 1 m
        self.assertIsNotNone(within(self.preview(), 'typical_measure'))
        self.assertEqual(self.session.project.subfields[0].params, before)
        self.assertNotEqual(self.panels.error, '')
        QTest.keyClick(self.win, Qt.Key.Key_Escape)
        pump(50)
        self.assertIsNone(within(self.preview(), 'typical_measure'))

    def test_a_result_and_the_automatic_azimuth_open_no_field(self):
        self.assertIsNone(self.sf.params.get('azimuth'))              # automatic
        for key in ('params.azimuth', 'clearance'):
            self.click(self.pill(key))
            self.assertIsNone(within(self.preview(), 'typical_measure'), key)


if __name__ == '__main__':
    unittest.main()
