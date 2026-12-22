"""R377/R389: the complete inspectors in the actual workbench and C3 groups."""
import tempfile
import unittest
import os
from pathlib import Path
from unittest.mock import Mock, call, patch

import _setup
from _fixtures import capannone
from PySide6.QtCore import QObject, QPointF, QCoreApplication, QEvent
from PySide6.QtQml import QQmlApplicationEngine
from PySide6.QtTest import QTest

from meridiana.gui.backend.controls import install_controls
from quick.gestures import click, item, point, pump, wait_for
from quick.aiuti.caratteri import glyph
from quick.aiuti.avvisi import real


def visual_items(window):
    """Repeater delegates belong to the visual tree, not QObject's ownership tree."""
    pending = [window.contentItem()]
    while pending:
        item = pending.pop()
        yield item
        pending.extend(item.childItems())


def form_ink(image, origin, width):
    """Count text, including the intermediate tones of the Widgets crossfade.

    Ignore title, card edges and lightly tinted fields: an empty page or empty
    cards must fail, while two half-opacity text layers still constitute content.
    """
    dpr, ink = image.devicePixelRatio(), 0
    background = image.pixelColor(int((origin.x()+18.5)*dpr), int((origin.y()+45.5)*dpr)).lightness()
    for y in range(55, 320, 2):
        for x in range(20, int(width) - 20, 2):
            colour = image.pixelColor(int((origin.x()+x+.5)*dpr), int((origin.y()+y+.5)*dpr))
            ink += abs(background - colour.lightness()) > 40
    return ink


class Fidelity(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = _setup.qt_or_skip()

    def test_copy_report_notes_confirms_without_moving_the_checks(self):
        from meridiana.gui.application import QuickWindow
        from PySide6.QtGui import QGuiApplication
        from meridiana.core.rules.checks import Item
        from meridiana.i18n import language, setup

        self.addCleanup(setup, language())
        setup('it')
        directory = self.enterContext(tempfile.TemporaryDirectory())
        host = QuickWindow(capannone(), Path(directory), real_views=True, theme={'reducedMotion': True})
        self.addCleanup(host.close)
        window = host.window
        window.resize(800, 720)
        window.show()
        wait_for(window.isExposed, seconds=5)
        pump(400)  # The initial arrangement can change where the Checks panel is docked.
        host.shell.panelRequested.emit('checks')
        button = item(window, 'checks-notes')
        view = item(window, 'checks-view')
        status = item(window, 'statusHint')
        checks = host.parts.controllers['checks']
        wait_for(button.isVisible, seconds=5)
        pump()
        checks.feed.cancel()
        notes = 'Synthetic report notes\n\nSecond paragraph.\n'
        checks._came(dict(items=[Item('warn', 'layout', 'Check the roof', target=('site',))],
                          extras=[], names={}, notes=notes))
        # The list keeps the previous model's current row (index -1) until the new rows are made: focus the new one.
        wait_for(lambda: item(window, 'checks-row-0', required=False) is not None, seconds=5)
        pump()
        item(window, 'checks-list').forceActiveFocus()          # R793: the table holds the focus, not a row
        focus = window.activeFocusItem()
        self.assertIsNotNone(focus)
        before = (point(view, 0, 0), view.size(), view.property('contentY'))
        summary = checks.summary
        confirmation = 'Note copiate'
        clipboard = Mock()
        with patch.object(QGuiApplication, 'clipboard', return_value=clipboard):
            click(self.app, window, point(button))
            pump()
            self.assertEqual(checks.summary, summary)
            self.assertEqual(status.property('text'), confirmation)
            self.assertEqual(window.activeFocusItem(), focus)
            self.assertEqual((point(view, 0, 0), view.size(), view.property('contentY')), before)
            pump(1100)
            click(self.app, window, point(button))
            pump(1100)
            self.assertEqual(status.property('text'), confirmation)
            wait_for(lambda: status.property('text') != confirmation, seconds=2)
            self.assertEqual(checks.summary, summary)
            self.assertEqual(window.activeFocusItem(), focus)
            self.assertEqual((point(view, 0, 0), view.size(), view.property('contentY')), before)
            self.assertEqual(clipboard.setText.call_args_list, [call(notes), call(notes)])

            error = 'Synthetic error'
            host.shell.show_notice(error, 0, 'error')
            click(self.app, window, point(button))
            self.assertEqual(status.property('text'), error)
            self.assertEqual(host.shell.noticeKind, 'error')
            self.assertEqual(clipboard.setText.call_args_list, [call(notes)] * 3)

            # A row coming from a wide title must not keep its old x below a narrow title.
            panel = item(window, 'checksPanel')
            panel.setProperty('floating', True)
            panel.setProperty('floatHeight', 300)
            page = item(window, 'checks-page')
            for n, width in enumerate((620, 290, 620), start=4):
                with self.subTest(width=width, copy=n):
                    panel.setProperty('floatWidth', width)
                    wait_for(lambda width=width: abs(panel.width()-width) < 1, seconds=5)
                    pump(200)
                    self.assertEqual(page.property('headFits'), width > 290)
                    self.assertTrue(panel.contains(button.mapToItem(panel, button.boundingRect().center())))
                    click(self.app, window, point(button))
                    pump()
                    self.assertEqual(clipboard.setText.call_args_list, [call(notes)] * n)

    def test_c3_header_help_and_fold_leave_no_empty_card(self):
        engine = QQmlApplicationEngine()
        install_controls(engine)
        engine.loadData(b'''import QtQuick
import QtQuick.Window
import Meridiana.Controls as M
Window { visible: true; width: 380; height: 300
 M.Section { objectName: "group"; density: "form"; width: 350; title: "Building"; helpId: "building"
  Rectangle { width: parent.width; height: 100 }
 }
}''')
        self.assertTrue(engine.rootObjects())
        window = engine.rootObjects()[0]
        try:
            QTest.qWait(60)
            group = window.findChild(QObject, 'group')
            # R21-F3: the one help mark, the round icon of 20 px (it was a 16 px square with a «?» for text)
            help_button = group.findChild(QObject, 'section-help:building')
            self.assertLessEqual(help_button.property('width'), 20, 'The help mark must fit the C3 title band')
            self.assertEqual(group.property('radius'), 6, 'C3 is a framed control, not an unframed card')
            group.setProperty('collapsed', True)
            QTest.qWait(220)
            self.assertLessEqual(group.property('height'), 32)
        finally:
            window.close()
            from shiboken6 import delete
            delete(engine)

    def test_label_columns_use_widgets_wrapping_at_each_text_size(self):
        from PySide6.QtGui import QFont
        from PySide6.QtWidgets import QLabel
        from meridiana.gui.backend.properties import PropertyField
        for size in (10, 12, 15):
            font = QFont('IBM Plex Sans', size)
            for text in ('Name', 'Potenza del singolo modulo', 'Azimut dei moduli rispetto al nord',
                         'Distanza minima tra i moduli e il bordo del tetto'):
                with self.subTest(size=size, text=text):
                    label = QLabel(text)
                    label.setFont(font)
                    label.setWordWrap(len(text) > 28)
                    hint = PropertyField(dict(label=text), None).labelHint(font)
                    self.assertEqual(hint['width'], label.sizeHint().width())
                    self.assertEqual(hint['height'], label.sizeHint().height())
                    label.deleteLater()

    def test_frame_probe_rejects_blank_cards_and_accepts_crossfaded_text(self):
        from PySide6.QtGui import QColor, QFont, QImage, QPainter
        image = QImage(740, 700, QImage.Format.Format_RGB32)
        image.setDevicePixelRatio(2)
        image.fill(QColor('#fafafa'))
        painter = QPainter(image)
        painter.setPen(QColor('#dddddd'))
        painter.setBrush(QColor('#eeeeee'))
        for y in (60, 100, 140, 180, 220):
            painter.drawRoundedRect(25, y, 320, 28, 6, 6)
        painter.end()
        self.assertEqual(form_ink(image, QPointF(), 370), 0)
        painter = QPainter(image)
        font = QFont('Arial'); font.setPixelSize(14)
        painter.setFont(font)
        painter.setPen(QColor('#999999'))
        for y in (80, 120, 160, 200, 240):
            painter.drawText(35, y, 'Edificio, altezza e proprieta del tetto')
        painter.end()
        self.assertGreater(form_ink(image, QPointF(), 370), 100)

    def test_field_minimum_widths_follow_widgets_range_and_choice_metrics(self):
        # the minimum widths of the Widgets' fields for these ranges in IBM Plex Sans at 9.75 pt, their font
        # (measured on 10/11/2026 with ui/properties.spin and combo, when the Widgets went)
        from PySide6.QtGui import QFont
        from meridiana.gui.backend.properties import PropertyField
        from meridiana.gui.style import theme
        family, _tight = theme._font_families('plex')
        self.assertEqual(family, 'IBM Plex Sans')
        font = QFont(family)
        font.setPointSizeF(9.75)
        for (lo, hi, unit, decimals), width in zip([(0, 1e9, 'kW', 2), (.5, 300, 'm', 2), (0, 50000, 'V', 0),
                                                    (-180, 180, '°', 1)], (171, 120, 105, 109), strict=True):
            data = dict(kind='number', minimum=lo, maximum=hi, unit=unit, decimals=decimals, special='')
            # the width of the longest number in the font: a pixel apart outside Windows (quick/aiuti/caratteri.py)
            self.assertAlmostEqual(PropertyField(data, None).editorMinimum(font), width, delta=glyph(), msg=unit)
        self.assertAlmostEqual(PropertyField(dict(kind='choice'), None).editorMinimum(font), 124, delta=glyph())

    def test_complete_pages_follow_selection_and_calculated_checks_in_workbench(self):
        from meridiana.app import jobs
        from meridiana.gui.application import QuickWindow
        with tempfile.TemporaryDirectory() as directory:
            host = QuickWindow(capannone(), Path(directory), real_views=True)
            try:
                host.window.show()
                # QTest.qWait can retain the GIL while native 3D waits for a
                # Python callback. Use the application's event loop, as the pilot.
                wait_for(lambda: host.window.isExposed() and host.window.property('modelInspector') is not None, seconds=5)
                # Modelling starts without Checks. Open it through the same command as the user.
                if not item(host.window, 'checksPanel').property('opened'):
                    host.window.runCommand('panel_checks')
                wait_for(lambda: item(host.window, 'checks-page').height() > 100)
                for name in ('properties-page', 'checks-page', 'project-tree-page'):
                    page = next((item for item in visual_items(host.window) if item.objectName() == name), None)
                    self.assertIsNotNone(page, name + ' must actually load in the window: ' + '\n'.join(host.warnings))
                    self.assertGreater(page.width(), 100)
                    self.assertGreater(page.height(), 100)
                self.assertTrue(hasattr(host, 'parts'), 'The actual window must install the parts registry')
                self.assertIn('properties', host.parts.controllers)
                self.assertIn('checks', host.parts.controllers)
                self.assertIn('project_tree', host.parts.controllers)
                backend = host.parts.controllers['properties']
                self.assertIsNotNone(backend.field('network.voltage_v'))
                host.bridge.session.select('building', 'b1')
                self.assertEqual(backend.kind, 'building')
                self.assertIsNotNone(backend.field('fire.activity'))
                results, keys, _ = jobs.layout_of(host.bridge.session.project)
                self.assertTrue(host.bridge.accept_layout(host.bridge.session.generation, results, keys))
                self.assertEqual(host.bridge.session.results.keys(), results.keys())
                checks = host.parts.controllers['checks']
                # the checks are a job that starts after the layout is accepted: wait for what is meant, the
                # items, not for a «not busy» that is also true before the job has started
                self.assertTrue(_setup.wait_until(self.app, lambda: bool(checks.items) and not checks.busy, seconds=30))
                from meridiana.core.rules.checks import Item
                # A positioned core check reaches the plan and the 3D view; the tree carries no marks (R604).
                checks.show_items([*checks.items, Item('warn', 'roof', 'Roof detail', target=('building', 'b1'))])
                self.assertTrue(host.plan.marks)
                inspectors = host.parts.controllers['inspectors']
                self.assertTrue(inspectors.marks3d)
                self.assertIsNotNone(host.window.findChild(QObject, 'check-scene-marks'))
                from meridiana.core.geometry import mesh
                from meridiana.app.view import viewaids
                x, y, z = viewaids.anchor(host.bridge.session.project, 'building', 'b1')
                mark = next(m for m in inspectors.marks3d if m['kind'] == 'building' and m['oid'] == 'b1')
                self.assertEqual(mark['point'], list(mesh.to_qt(x, y, z + .6)))
                tree = host.parts.controllers['project_tree']
                self.assertFalse([r for r in tree.rows if any(k.startswith('mark') for k in r)])
                # R793: the Report phase adds what the delivery view held (r21-f6c: the phase changes once the frame
                # is photographed, a frame after the gesture)
                host.window.showPhase('report')
                _setup.wait_until(self.app, lambda: checks._phase == 'report', seconds=5)
                self.assertEqual(checks._source(), checks.items + checks.extras)
                host.window.showPhase('model')
                _setup.wait_until(self.app, lambda: checks._phase == 'model', seconds=5)
                self.assertEqual(checks._source(), checks.items)
                # R597: the help of the selection is the card's «?», in its bubble (no more Meridio)
                book = host.parts.controllers['help']
                host.bridge.session.select('site', '')
                self.assertEqual(book.cardKey, 'site')
                host.bridge.session.select('building', 'b1')
                self.assertEqual(book.cardKey, 'building')
                self.assertTrue(book.entry('building')['text'])
                inspectors = host.parts.controllers['inspectors']
                inspectors.highlight_side('building', 'b1', 0)
                overlay = host.window.findChild(QObject, 'property-side-highlight')
                self.assertIsNotNone(overlay)
                self.assertTrue(overlay.property('visible'))
                self.assertEqual(inspectors.sideSegment, [list(p) for p in host.bridge.session.project.building('b1').footprint[:2]])
                plan = host.window.findChild(QObject, 'plan')
                first = overlay.property('b')
                plan.setProperty('zoom', plan.property('zoom') * 1.5)
                self.assertNotEqual(overlay.property('b'), first, 'Highlight must follow the same projection as the plan')
                host.bridge.session.select('site', '')
                self.assertFalse(overlay.property('visible'))
                inspectors.action('site', 'site', '')
                files = host.parts.controllers['filePart']
                self.assertTrue(files.dialogVisible)
                self.assertEqual(host.parts.controllers['dialogs'].kind, 'site')
                files.dismissDialog()
                host.bridge.session.select('subfield', 's1')
                backend.actionRequested.emit('catalog_module', 'subfield', 's1')
                plant = host.parts.controllers['plantActions']
                self.assertEqual(plant.dialog, 'catalog')
                _setup.wait_until(self.app, lambda: host.window.property('phase') == 'plant', seconds=5)   # r21-f6c
                self.assertEqual(host.window.property('phase'), 'plant')
                plant_loader = next(node for node in visual_items(host.window)
                                    if node.objectName() == 'propertiesPartLoader' and node.property('phaseId') == 'plant')
                wait_for(lambda: plant_loader.property('contentReady'), seconds=5)
                plant.dismiss()
                for phase in ('production', 'consumption', 'economics', 'report', 'model'):
                    host.window.showPhase(phase)
                    _setup.wait_until(self.app, lambda phase=phase: host.window.property('phase') == phase, seconds=5)   # r21-f6c
                    pump(40)
                    loaders = [item for item in visual_items(host.window) if item.objectName() == 'propertiesPartLoader']
                    loader = next(item for item in loaders if item.property('phaseId') == phase)
                    self.assertTrue(loader.property('visible'))
                    wait_for(lambda loader=loader: loader.property('contentReady'), seconds=5)
                    self.assertIsNotNone(loader.property('item'), phase + ' inspector must load')
                    if phase in ('production', 'consumption', 'economics'):
                        self.assertIs(loader.property('item').property('backend'), host.parts.controllers[phase + 'Editor'])
                self.assertFalse(real(host.warnings), host.warnings)
            finally:
                host.close()
                QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)
                self.app.processEvents()

    @unittest.skipUnless(os.environ.get('MERIDIANA_QUICK_NATIVE') == '1', 'Native R377 frames are opt-in')
    def test_r377_actual_workbench_never_shows_an_empty_inspector(self):
        from meridiana.gui.application import QuickWindow, create_app
        from quick.aiuti.realwindow import FrameRecorder
        create_app()
        with tempfile.TemporaryDirectory() as directory:
            host = QuickWindow(capannone(), Path(directory), real_views=True)
            try:
                host.window.show()
                host.window.resize(1600, 960)
                pump(200)
                panel = host.window.findChild(QObject, 'rightPanel')
                origin = panel.mapToScene(QPointF())
                with FrameRecorder(host.window) as recorder:
                    for kind, oid in [('building', 'b1'), ('subfield', 's1'), ('site', '')]:
                        host.bridge.session.select(kind, oid)
                        next_count = len(recorder.frames) + 10
                        def ready(limit=next_count):
                            host.window.update()
                            return len(recorder.frames) >= limit
                        wait_for(ready, seconds=5)
                recorder.assert_valid()
                if os.environ.get('MERIDIANA_QUICK_CAPTURE'):
                    recorder.save(Path(os.environ['MERIDIANA_QUICK_CAPTURE']))
                self.assertGreaterEqual(len(recorder.frames), 30)
                for n, frame in enumerate(recorder.frames):
                    ink = form_ink(frame.image, origin, panel.width())
                    self.assertGreater(ink, 100, f'Empty inspector in actual frame {n}')
                self.assertFalse(real(host.warnings), host.warnings)
            finally:
                host.close()
                QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)
                self.app.processEvents()


if __name__ == '__main__':
    unittest.main()
