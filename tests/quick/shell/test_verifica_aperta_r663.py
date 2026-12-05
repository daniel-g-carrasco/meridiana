"""A check opened from its mark or from This object can be deselected (R663/R675)."""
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

    def opened(self):
        return [o for o in self.items() if o.objectName() == 'checkOpened']

    def key(self, key):
        QTest.keyClick(self.win, key)
        pump(150)

    def open_fixture(self, from_object_filter=False):
        checks = self.host.parts.controllers['checks']
        self.win.showPhase('model')
        pump(800)
        checks.showSubset([])
        checks.show_items([
            Item('warn', 'layout', 'Another object', target=('building', 'other')),
            Item('warn', 'layout', 'Marked object', target=('building', 'b1'), detail='Fixture detail'),
        ])
        self.host.bridge.session.select('building', 'b1')
        self.win.runCommand('focus_checks')
        self.win.property('workspaceItem').setProperty('bottomExtent', 300)
        pump(500)
        if from_object_filter:
            button = next(o for o in self.items() if o.objectName() == 'checks-object')
            click(self.app, self.win, point(button))
        else:
            self.host.plan.selectMark('building', 'b1')
        wait_for(lambda: len(self.opened()) == 1, 5)
        self.assertEqual(self.opened()[0].parentItem().parentItem().objectName(), 'checks-row-1')
        return checks

    def test_mark_keeps_other_messages_visible(self):
        checks = self.open_fixture()
        self.assertFalse(checks.objectOnly)
        self.assertEqual([r['text'] for r in checks.rows if not r['header']], ['Another object', 'Marked object'])
        ground = self.opened()[0]
        tokens = self.host.engine.rootContext().contextProperty('themeTokens')
        self.assertEqual(QColor(ground.property('color')).name(), QColor(tokens.property('colors')['select_bg']).name())

    def dismiss(self, gesture, from_object_filter=False):
        checks = self.open_fixture(from_object_filter)
        rows = checks.rows
        list_item = next(o for o in self.items() if o.objectName() == 'checks-list')
        if gesture == 'reclick':
            row = self.opened()[0].parentItem().parentItem()
            click(self.app, self.win, point(row, 12, 12))
        elif gesture == 'escape':
            wait_for(list_item.hasActiveFocus, 5)
            self.key(Qt.Key.Key_Escape)
        else:
            self.assertLess(list_item.property('contentHeight'), list_item.height() - 8)
            click(self.app, self.win, point(list_item, y=list_item.height() - 4))
        pump(150)
        self.assertEqual(self.opened(), [], gesture)
        page = next(o for o in self.items() if o.objectName() == 'checks-page')
        self.assertFalse(page.property('keyboardMode'), gesture)
        self.assertEqual(checks.objectOnly, from_object_filter)
        self.assertEqual([r['itemIndex'] for r in checks.rows], [r['itemIndex'] for r in rows])

    def test_mark_deselect_reclick(self):
        self.dismiss('reclick')

    def test_mark_deselect_escape(self):
        self.dismiss('escape')

    def test_mark_deselect_empty_click(self):
        self.dismiss('empty')

    def test_object_filter_deselect_reclick(self):
        self.dismiss('reclick', from_object_filter=True)

    def test_object_filter_deselect_escape(self):
        self.dismiss('escape', from_object_filter=True)

    def test_object_filter_deselect_empty_click(self):
        self.dismiss('empty', from_object_filter=True)

    def test_mark_opens_its_collapsed_group_and_releases_the_object_filter(self):
        checks = self.open_fixture(from_object_filter=True)
        checks.toggleGroup('level|warn')
        self.assertFalse(any(not r['header'] for r in checks.rows))
        self.host.plan.selectMark('building', 'b1')
        wait_for(lambda: len(self.opened()) == 1)
        self.assertFalse(checks.objectOnly)
        self.assertEqual(checks.currentIndex, 1)
        self.assertEqual([r['itemIndex'] for r in checks.rows if not r['header']], [0, 1])

    def test_tab_moves_the_highlight_to_the_next_check(self):
        self.open_fixture()
        list_item = next(o for o in self.items() if o.objectName() == 'checks-list')
        wait_for(list_item.hasActiveFocus, 5)
        self.key(Qt.Key.Key_Backtab)
        self.assertEqual(len(self.opened()), 1)
        self.assertEqual(self.opened()[0].parentItem().parentItem().objectName(), 'checks-row-0')

    def test_selection_covers_edges_and_title_keeps_body_weight(self):
        self.host.shell.trigger('phase_plant')
        pump(800)
        self.win.runCommand('focus_checks')
        pump(500)
        checks = self.host.parts.controllers['checks']
        checks.show_items([Item('warn', 'layout', 'Fixture check', '', ('building', 'b1'), detail='Fixture detail')])
        checks.showRelated('building', 'b1')
        self.host.plan.markClicked.emit('building', 'b1')
        wait_for(lambda: len(self.opened()) == 1, 5)
        ground = self.opened()[0]
        row = ground
        while not row.objectName().startswith('checks-row-'):
            row = row.parentItem()
        index = row.objectName().removeprefix('checks-row-')
        title = next(o for o in self.items() if o.objectName() == 'checks-text-' + index)
        tokens = self.host.engine.rootContext().contextProperty('themeTokens')
        normal = tokens.property('text')['body']['weight']
        pump(80)
        self.assertTrue(any(r.get('related') for r in checks.rows), 'exercise the related title too')
        for expanded in (False, True):
            data = next(r for r in checks.rows if not r['header'] and str(r['itemIndex']) == index)
            if bool(data['expanded']) != expanded:
                checks.toggleDetail(int(index))
                pump(80)
            self.assertEqual(title.property('font').weight(), normal)
        result = row.grabToImage()
        ready = []
        result.ready.connect(lambda: ready.append(True))
        wait_for(lambda: bool(ready))
        image = result.image()
        ratio = image.width() / row.width()
        selected = QColor(tokens.property('colors')['select_bg'])
        radius = tokens.property('radius')['CONTROL']
        for x in (radius + 1, row.width() - radius - 2):
            for y in (0, row.height() - 1):
                with self.subTest(x=x, y=y):
                    self.assertEqual(image.pixelColor(int((x+.5)*ratio), int((y+.5)*ratio)), selected)
        eye = next(o for o in self.items() if o.objectName() == 'checks-eye-' + index)
        self.assertEqual(eye.width(), eye.height(), 'the common square icon button')
        self.assertEqual(eye.height(), tokens.property('size')['CHIP'])
        self.key(Qt.Key.Key_Escape)
        self.assertEqual(title.property('font').weight(), normal, 'Esc changes no font weight')


if __name__ == '__main__':
    unittest.main()
