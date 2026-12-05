"""Long names remain readable and copyable in the clickable rows of File and Settings."""

import tempfile
import unittest
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtQml import QQmlExpression, qmlContext
from PySide6.QtTest import QTest

import _setup
from meridiana.gui.backend.files_page import build_page
from quick.aiuti.alignment import items
from quick.pagine.test_fidelity import find_item


setUpModule = _setup.keep_global_state


class ClickableRows(unittest.TestCase):
    def setUp(self):
        _setup.qt_or_skip()
        folder = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.host = build_page('file', folder=self.folder, width=1450, height=800)
        self.addCleanup(self.host.close)
        self.window = self.host.window
        self.window.show()

    def hover(self, button):
        point = button.mapToScene(button.boundingRect().center()).toPoint()
        QTest.mouseMove(self.window, point)
        QTest.qWait(70)  # wait: the row takes the hover a frame or two after the pointer's move
        self.assertTrue(button.property('hovered'))
        return point

    def assert_centered(self, button, label):
        center = label.mapToScene(label.boundingRect().center())
        target = button.mapToScene(button.boundingRect().center())
        self.assertAlmostEqual(center.y(), target.y(), delta=1)
        for corner in (label.boundingRect().topLeft(), label.boundingRect().bottomRight()):
            point = button.mapFromItem(label, corner)
            self.assertTrue(button.boundingRect().adjusted(-0.5, -0.5, .5, .5).contains(point), point)
        self.assertEqual(QQmlExpression(qmlContext(label), label, 'Number(elide)').evaluate()[0],
                         Qt.TextElideMode.ElideMiddle.value)

    def test_recent_name_and_directory_share_the_hovered_row_as_the_window_resizes(self):
        directory = self.folder / ('folder-' + 'synthetic-directory-' * 3 + 'end')
        directory.mkdir()
        recent = directory / ('start-' + 'synthetic-design-' * 4 + 'revision.mer')
        recent.write_text('{}')
        self.host.files.cfg.recent = [str(recent)]
        self.host.files.stateChanged.emit()
        QTest.qWait(180)  # wait: the page lays out the list of the recent files given to it
        row = find_item(self.window.contentItem(), 'fileRecent_0')
        name = find_item(row, 'listRowTitle')
        detail = find_item(row, 'listRowDetail')
        self.assertEqual(name.property('copyText'), recent.stem)
        self.assertEqual(detail.property('copyText'), str(recent))
        self.assertEqual(row.property('tip'), str(recent))
        sizes = []
        for width in (1450, 810, 1450):
            self.window.resize(width, 800)
            QTest.qWait(110)  # wait: the page lays out again after the window's new width
            self.hover(row)
            for label in (name, detail):
                self.assert_centered(row, label)
            self.assertLessEqual(name.mapToScene(name.boundingRect().topRight()).x(),
                                 detail.mapToScene(detail.boundingRect().topLeft()).x())
            sizes.append((name.width(), detail.width()))
            if width == 810:
                self.assertTrue(name.property('truncated'))
                self.assertTrue(detail.property('truncated'))
        self.assertLess(sizes[1][0], sizes[0][0])
        self.assertLess(sizes[1][1], sizes[0][1])
        self.assertEqual(sizes[0], sizes[2])
        self.assertEqual([], self.host.warnings)

    def test_settings_choice_keeps_the_complete_synthetic_value_in_the_popup(self):
        self.host.files.selectSection('preferences:appearance')
        QTest.qWait(250)  # wait: the section of the settings comes in with the change of page
        nav = find_item(self.window.contentItem(), 'fileNav_appearance')
        self.hover(nav)
        self.assert_centered(nav, find_item(nav, 'listRowTitle'))
        combo = find_item(self.window.contentItem(), 'setting_theme')
        choice = 'start-' + ('synthetic-choice-' * 18) + 'finish'
        combo.setProperty('options', [{'value': 'light', 'label': choice}])
        QTest.qWait(60)  # wait: the combo box takes the options given to it
        self.assertEqual(combo.property('displayText'), choice)
        self.assertIn(choice, combo.property('shownTip'))
        point = self.hover(combo)
        QTest.mouseClick(self.window, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, point)
        QTest.qWait(150)  # wait: the popup of the choices opens with its movement
        for entry in items(self.window.contentItem()):
            if entry.objectName() == 'menuText' and entry.isVisible() and entry.property('text') == choice:
                break
        else:
            self.fail('The open list has no entry with the full text')
        button = entry.parentItem().parentItem()
        self.hover(button)
        self.assert_centered(button, entry)
        self.assertTrue(entry.property('truncated'))
        self.assertEqual(button.property('tip'), choice)
        self.assertEqual([], self.host.warnings)
