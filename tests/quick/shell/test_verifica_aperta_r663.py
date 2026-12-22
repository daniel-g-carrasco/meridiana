"""A check opened from its mark is the row chosen in the table, and can be let go (R663/R675, the table of R793)."""
import os
import tempfile
import unittest
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor
from PySide6.QtTest import QTest

import _setup
from meridiana.app import jobs
from meridiana.core.rules.types import Item
from meridiana.gui.application import QuickWindow, create_app
from quick.aiuti.differential import connected_fixture
from quick.gestures import click, point, pump, wait_for

if os.environ.get('QT_QPA_PLATFORM') == 'offscreen':
    os.environ.setdefault('QSG_RENDER_LOOP', 'basic')


class CheckOpened(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = _setup.qt_or_skip()
        create_app()
        project = connected_fixture()
        results, keys, _laid = jobs.layout_of(project)
        cls.folder = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        cls.host = QuickWindow(project, Path(cls.folder.name), real_views=True, theme={'theme': 'light'})
        checks = cls.host.parts.controllers['checks']
        # The tests supply a fixed result so background checks cannot replace it between gestures.
        checks.feed.leave(checks._came)
        cls.host.bridge.accept_layout(cls.host.bridge.session.generation, results, keys)
        cls.win = cls.host.window
        cls.win.show()
        pump(80)
        # Offscreen clamps the initial show to its screen (318 px at scale 2.5).
        # Resize after showing, as the other window fixtures do.
        cls.win.resize(1180, 820)
        pump(800)

    @classmethod
    def tearDownClass(cls):
        cls.host.close()
        cls.folder.cleanup()

    def items(self):
        out, pending = [], [self.win.contentItem()]
        while pending:
            o = pending.pop()
            if o.isVisible():
                out.append(o)
                pending.extend(o.childItems())
        return out

    def find(self, name):
        return next((o for o in self.items() if o.objectName() == name), None)

    def chosen(self):
        """The rows drawn with the ground of the row chosen (the same as every list's, R663)."""
        tokens = self.host.engine.rootContext().contextProperty('themeTokens')
        selected = QColor(tokens.property('colors')['select_bg']).name()
        return [o for o in self.items() if o.objectName().startswith('checks-row-')
                and QColor(o.property('color')).name() == selected]

    def key(self, key):
        QTest.keyClick(self.win, key)
        pump(150)

    def open_fixture(self):
        checks = self.host.parts.controllers['checks']
        self.win.showPhase('model')
        pump(800)
        checks.selectRow(-1)
        checks.show_items([
            Item('warn', 'layout', 'Another object', target=('building', 'other')),
            Item('warn', 'layout', 'Marked object', target=('building', 'b1'), detail='Fixture detail'),
        ])
        self.host.bridge.session.select('building', 'b1')
        self.win.runCommand('focus_checks')
        self.win.property('workspaceItem').setProperty('bottomExtent', 300)
        pump(500)
        self.host.plan.selectMark('building', 'b1')
        wait_for(lambda: len(self.chosen()) == 1, 5)
        self.assertEqual(checks.currentIndex, 1)
        return checks

    def test_plan_reveals_mark_even_after_manual_close(self):
        checks = self.host.parts.controllers['checks']
        self.win.showPhase('model')
        choices = self.win.property('checksChoices')
        prev_choices = choices.toVariant() if hasattr(choices, 'toVariant') else dict(choices)
        self.addCleanup(self.win.setProperty, 'checksChoices', prev_choices)
        checks.show_items([Item('fail', 'rules', 'Unrelated failure'),
                           Item('fail', 'layout', 'Marked building', target=('building', 'b1'))])
        if self.find('checksPanel') is not None:
            self.win.runCommand('panel_checks')
            wait_for(lambda: self.find('checksPanel') is None, 5)
        for _attempt in range(2):
            self.assertFalse(self.find('checksPanel'))
            self.host.plan.selectMark('building', 'b1')
            wait_for(lambda: self.find('checksPanel') is not None, 5)
            self.assertEqual(checks.currentIndex, 1)
            self.assertEqual(self.host.bridge.session.selection, ('building', 'b1'))
            self.assertEqual(self.win.property('phase'), 'model')
            self.win.runCommand('panel_checks')
            wait_for(lambda: self.find('checksPanel') is None, 5)

    def test_mark_keeps_other_messages_visible(self):
        checks = self.open_fixture()
        # the object's check first (R793, in place of «This object»), the other one still there
        self.assertEqual([r['text'] for r in checks.rows], ['Marked object', 'Another object'])
        self.assertEqual(self.chosen()[0].objectName(), 'checks-row-0')

    def dismiss(self, gesture):
        checks = self.open_fixture()
        rows = [r['itemIndex'] for r in checks.rows]
        table = self.find('checks-list')
        view = self.find('checks-view')
        if gesture == 'escape':
            wait_for(table.hasActiveFocus, 5)
            self.key(Qt.Key.Key_Escape)
        else:
            self.assertLess(view.property('contentHeight'), view.height() - 8)
            click(self.app, self.win, point(view, y=view.height() - 4))
        pump(150)
        self.assertEqual(self.chosen(), [], gesture)
        self.assertEqual(checks.currentIndex, -1, gesture)
        self.assertEqual([r['itemIndex'] for r in checks.rows], rows)

    def test_mark_deselect_escape(self):
        self.dismiss('escape')

    def test_mark_deselect_empty_click(self):
        self.dismiss('empty')

    def test_mark_shows_its_level_when_it_was_hidden(self):
        checks = self.open_fixture()
        checks.selectRow(-1)
        checks.toggleLevel('warn')
        self.assertEqual(checks.rows, [])
        self.host.plan.selectMark('building', 'b1')
        wait_for(lambda: len(self.chosen()) == 1)
        self.assertEqual(checks.currentIndex, 1)
        self.assertIn('warn', checks.shownLevels)

    def test_tab_moves_the_choice_to_the_next_check(self):
        checks = self.open_fixture()
        table = self.find('checks-list')
        wait_for(table.hasActiveFocus, 5)
        self.key(Qt.Key.Key_Tab)
        self.assertEqual(checks.currentIndex, 0)
        self.assertEqual(self.chosen()[0].objectName(), 'checks-row-1')
        self.key(Qt.Key.Key_Backtab)
        self.assertEqual(checks.currentIndex, 1)

    def test_selection_covers_edges_and_title_keeps_body_weight(self):
        self.host.shell.trigger('phase_plant')
        pump(800)
        self.win.runCommand('focus_checks')
        pump(500)
        checks = self.host.parts.controllers['checks']
        checks.show_items([Item('warn', 'layout', 'Fixture check', '', ('building', 'b1'), detail='Fixture detail')])
        checks.showRelated('building', 'b1')
        self.host.plan.markClicked.emit('building', 'b1')
        wait_for(lambda: len(self.chosen()) == 1, 5)
        row = self.chosen()[0]
        index = row.objectName().removeprefix('checks-row-')
        title = self.find(f'checks-cell-{index}-1')
        tokens = self.host.engine.rootContext().contextProperty('themeTokens')
        normal = tokens.property('text')['body']['weight']
        pump(80)
        self.assertTrue(any(r.get('related') for r in checks.rows), 'exercise the related title too')
        for expanded in (False, True):
            data = checks.rows[int(index)]
            if bool(data['expanded']) != expanded:
                checks.toggleDetail(data['itemIndex'])
                pump(80)
            self.assertEqual(title.property('font').weight(), normal)
        result = row.grabToImage()
        ready = []
        result.ready.connect(lambda: ready.append(True))
        wait_for(lambda: bool(ready))
        image = result.image()
        ratio = image.width() / row.width()
        selected = QColor(tokens.property('colors')['select_bg'])
        for x in (1, row.width() / 2):
            for y in (0, row.height() - 2):
                with self.subTest(x=x, y=y):
                    self.assertEqual(image.pixelColor(int((x+.5)*ratio), int((y+.5)*ratio)), selected)
        eye = self.find('checks-eye-' + str(checks.rows[int(index)]['itemIndex']))
        self.assertEqual(eye.width(), eye.height(), 'the common square icon button')
        self.assertEqual(eye.height(), tokens.property('size')['CHIP'])
        self.key(Qt.Key.Key_Escape)
        self.assertEqual(title.property('font').weight(), normal, 'Esc changes no font weight')


if __name__ == '__main__':
    unittest.main()
