"""The ribbon uses the real modelling and plant commands at window width."""
import tempfile
import unittest
from pathlib import Path

import _setup
from PySide6.QtCore import QEvent, QObject, QPointF, Qt
from PySide6.QtGui import QAccessible
from PySide6.QtTest import QTest

from _fixtures import capannone
from meridiana import i18n
from meridiana.gui.application import QuickWindow, create_app
from meridiana.gui.style.popups import tip_html
from quick.gestures import click, item, mouse, point, pump, wait_for, wait_for_layout

setUpModule = _setup.keep_global_state


def visible_item(root, name):
    if root.objectName() == name and root.isVisible():
        return root
    for child in root.childItems():
        found = visible_item(child, name)
        if found is not None:
            return found
    return None


def all_tooltips(button):
    return [node for node in button.findChildren(QObject) if 'ToolTip' in node.metaObject().className()]


def tooltips(button):
    return [tip for tip in all_tooltips(button) if tip.property('opened')]


class PhaseToolbar(unittest.TestCase):
    def setUp(self):
        self.app = create_app()
        i18n.setup('en')
        folder = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(folder.cleanup)
        self.host = QuickWindow(capannone(), Path(folder.name), real_views=True, theme={'reducedMotion': True})
        self.addCleanup(pump, 80)
        self.addCleanup(self.host.close)
        self.host.bridge.configure_background(enabled=False)
        self.win = self.host.window
        self.host.keep_on_screen = lambda: None
        self.win.setProperty('viewMode', 'plan')
        self.win.show()
        self.win.resize(1800, 850)
        self.win.showPhase('model')
        self.header = item(self.win, 'phaseBar')
        self.bar = item(self.win, 'phaseToolbar')
        wait_for(self.bar.isVisible, 3)

    def hover(self, control):
        wait_for_layout(self.win)
        no_button = Qt.MouseButton.NoButton
        mouse(self.app, self.win, QEvent.Type.MouseMove, point(self.win.contentItem(), self.win.width()-4, 1), no_button, no_button)
        wait_for(lambda: not any(tip.property('held') for tip in all_tooltips(control)), 3)
        mouse(self.app, self.win, QEvent.Type.MouseMove, point(control), no_button, no_button)
        wait_for(lambda: tooltips(control), 3)
        visible = tooltips(control)
        self.assertEqual(len(visible), 1)
        return visible[0]

    def face(self, split):
        return next(child for child in split.childItems() if child.property('mode') is not None)

    def test_real_split_tooltip_keeps_the_shortcut_and_cedes_to_the_menu(self):
        self.win.setProperty('toolbarMode', 'icons')
        pitch = visible_item(self.bar, 'tool_tool_pitch')
        face = self.face(pitch)
        tip = self.hover(face)
        self.assertTrue(tip.property('text').startswith('Pitch (P)\n'))
        self.assertIn('>P</span>', tip_html(tip.property('text')))
        self.assertEqual(QAccessible.queryAccessibleInterface(face).text(QAccessible.Text.Name), 'Pitch')

        pitch.forceActiveFocus()
        QTest.keyClick(self.win, Qt.Key.Key_Down)
        wait_for(lambda: pitch.property('menuOpened'), 3)
        self.assertFalse(tooltips(pitch), 'the face and arrow yield to the open menu')
        menu = pitch.findChild(QObject, 'tool_tool_pitchMenu')
        menu.setProperty('currentIndex', 0)
        QTest.keyClick(self.win, Qt.Key.Key_Down)
        QTest.keyClick(self.win, Qt.Key.Key_Return)
        wait_for(lambda: not pitch.property('menuOpened'), 3)
        self.assertEqual(self.header.property('selectedTool'), 'ridge')

    def test_busy_split_is_explained_and_can_be_cancelled_from_the_status_bar(self):
        self.win.showPhase('plant')
        self.win.setProperty('toolbarMode', 'icons')
        work = self.host.parts.controllers['work']
        cancelled = []
        job = work.center.adopt('String simulation', cancel=lambda: cancelled.append(True), slot='plant_strings')
        self.addCleanup(job.end)
        for position, prefix in (('top', 'tool_'), ('left', 'sideTool_')):
            with self.subTest(position=position):
                self.win.setProperty('toolbarPosition', position)
                split = item(self.win, prefix + 'strings_auto')
                face = self.face(split)
                wait_for(lambda face=face: face.isVisible() and not face.isEnabled(), 3)
                self.assertTrue(item(face, 'toolRing').isVisible())
                tip = self.hover(face)
                self.assertEqual(tip.property('text'), 'String simulation in progress: Cancel in the status bar')
                click(self.app, self.win, point(face))
                self.assertTrue(job.active)
                self.assertEqual(self.host.parts.controllers['plantActions'].dialog, '')
                # the kit's split button (09/12/2026): with every entry of its menu busy the arrow is off and the menu
                # does not open; the face's tooltip, read above, says how to stop the job
                split.forceActiveFocus()
                QTest.keyClick(self.win, Qt.Key.Key_Down)
                QTest.qWait(200)        # wait: a menu that opened would be up by now
                self.assertFalse(split.property('menuOpened'))
                self.assertFalse(item(split, split.objectName() + 'Arrow').isEnabled())
                for command in ('strings_auto', 'strings_complete'):
                    entry = split.findChild(QObject, 'phaseMenu_' + command)
                    self.assertFalse(entry.property('enabled'))
                    self.assertEqual(entry.property('shortcutText'), tip.property('text'))
                self.assertFalse(tooltips(split))
        status = item(self.win, 'statusProgress')
        wait_for(status.isVisible, 3)
        cancel = item(self.win, 'statusProgressCancel')
        wait_for(cancel.isVisible, 3)
        click(self.app, self.win, point(cancel))
        self.assertFalse(job.active)
        self.assertEqual(cancelled, [True])
        face = self.face(item(self.win, 'sideTool_strings_auto'))
        self.assertTrue(face.isEnabled())
        self.assertEqual(QAccessible.queryAccessibleInterface(face).text(QAccessible.Text.Name),
                         'String automatically\u2026')
        self.assertTrue(self.hover(face).property('text').startswith('String automatically\u2026\n'))

    def test_two_rows_and_overflow_follow_the_window_width(self):
        self.win.setProperty('toolbarMode', 'under')
        self.assertEqual(self.header.property('barMode'), 'under')
        self.win.setProperty('toolbarMode', 'small')
        wait_for_layout(self.win)
        build = visible_item(self.bar, 'tool_tool_building')
        canopy = visible_item(self.bar, 'tool_carport')
        rack = visible_item(self.bar, 'tool_fixed_rack')
        a, b, c = [node.mapToItem(self.bar, QPointF()) for node in (build, canopy, rack)]
        self.assertEqual(a.x(), b.x())
        self.assertLess(a.y(), b.y())
        self.assertGreater(c.x(), a.x())

        self.win.setProperty('toolbarMode', 'under')
        self.win.setMinimumWidth(300)
        self.win.resize(300, 780)
        wait_for(lambda: visible_item(self.bar, 'phaseMoreButton') is not None, 3)
        wait_for_layout(self.win)
        more = visible_item(self.bar, 'phaseMoreButton')
        self.assertEqual(self.win.width(), 300)
        self.assertEqual(self.header.property('barMode'), 'small')
        self.assertLessEqual(more.mapToItem(self.bar, more.width(), 0).x(), self.bar.width())
        self.assertLessEqual(visible_item(self.bar, 'tool_sun_map').mapToItem(self.bar, 0, 0).x(), more.mapToItem(self.bar, 0, 0).x())
        click(self.app, self.win, point(more))
        self.assertTrue(item(self.win, 'phaseMore_tool_measure').property('enabled'))
        QTest.keyClick(self.win, Qt.Key.Key_Escape)
        self.win.resize(1800, 850)
        wait_for(lambda: self.header.property('barMode') == 'under', 3)
        self.assertFalse(more.isVisible())


class TooltipKeys(unittest.TestCase):
    def test_arrow_tokens_in_shortcuts_are_rendered_as_arrows(self):
        self.assertIn('>Ctrl+\u2190</span>', tip_html('Long command name (Ctrl+Left)\nWhat it changes'))
        self.assertIn('Keep Left aligned', tip_html('Keep Left aligned'))
