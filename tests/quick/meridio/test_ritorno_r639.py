"""Meridio's status switch, conversation shortcut and recovery when the layout hides his dock."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from PySide6.QtCore import QObject, QPointF, QRectF, Qt
from PySide6.QtTest import QTest

from _fixtures import capannone
from meridiana.app import jobs
from meridiana.data import atomic
from meridiana.gui.application import QuickWindow, create_app
from meridiana.i18n import _
from quick.gestures import click, point, pump, wait_for
from quick.meridio.support import KeyStore, Voice


def find(window, name):
    """An item by name from the window's own root: Meridio's stage is in Qt's overlay, beside the content."""
    top = window.contentItem()
    while top.parentItem() is not None:
        top = top.parentItem()
    pending = [top]
    while pending:
        node = pending.pop()
        if node.objectName() == name:
            return node
        pending.extend(node.childItems())
    raise AssertionError('Missing Quick item: ' + name)


def shown(item):
    while item is not None:
        if not item.isVisible() or item.opacity() <= 0.01:
            return False
        item = item.parentItem()
    return True


class BackTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = create_app()

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(self.temp.cleanup)
        self.hosts = []
        self.start()

    def start(self):
        with patch('meridiana.gui.backend.assistant_chat.keys', KeyStore()), \
                patch('meridiana.gui.backend.voice.Voice', return_value=Voice()):
            self.host = QuickWindow(capannone(), Path(self.temp.name), real_views=True,
                                    theme={'theme': 'light', 'reducedMotion': True})
        self.hosts.append(self.host)
        win = self.window = self.host.window
        win.setFlags(Qt.WindowType.Window | Qt.WindowType.FramelessWindowHint)
        win.show()
        win.resize(1400, 900)
        results, keys, _ = jobs.layout_of(self.host.bridge.session.project)
        self.host.bridge.accept_layout(self.host.bridge.session.generation, results, keys)
        pump(300)
        wait_for(lambda: self.window.findChild(QObject, 'assistantLayer') is not None, 10)
        self.layer = self.window.findChild(QObject, 'assistantLayer')
        self.chat = self.host.parts.controllers['assistant']
        self.chat.cfg.assistant_introduced = True
        wait_for(lambda: self.layer.property('placedOnce'), 5)
        pump(300)

    def tearDown(self):
        for host in self.hosts:
            if host.window is not None:
                warnings = host.warnings[:]
                host.close()
                self.app.processEvents()
                self.assertEqual(warnings, [])

    def inside(self, item):
        p = item.mapToScene(QPointF(0, 0))
        r = QRectF(p.x(), p.y(), item.width(), item.height())
        return QRectF(0, 0, self.window.width(), self.window.height()).contains(r)

    def seen(self):
        """He is on screen: the character, or his conversation where it is drawn, inside the window."""
        character, bubble = find(self.window, 'assistantCharacter'), find(self.window, 'assistantBubble')
        return (shown(character) and self.inside(character)) or (shown(bubble) and self.inside(bubble))

    def status_button(self):
        click(self.app, self.window, point(find(self.window, 'statusMeridio')))
        pump(400)

    def shortcut(self):
        QTest.keyClick(self.window, Qt.Key.Key_L, Qt.KeyboardModifier.ControlModifier)
        pump(400)

    def assert_switch(self, enabled):
        button = find(self.window, 'statusMeridio')
        self.assertEqual(button.property('checked'), enabled)
        self.assertEqual(button.property('seen'), enabled)
        self.assertEqual(button.property('tip'), _('Disable Meridio') if enabled else _('Enable Meridio'))

    def dock_open(self):
        self.host.shell.trigger('assistant')
        wait_for(lambda: self.layer.property('opened'), 5)
        click(self.app, self.window, point(find(self.window, 'assistantDock')))
        dock = find(self.window, 'assistantDockPanel')
        wait_for(lambda: dock.isVisible(), 5)
        pump(300)
        self.assertTrue(self.seen())

    def test_docked_and_the_right_side_hidden_he_stays_in_view(self):
        self.dock_open()
        click(self.app, self.window, point(find(self.window, 'statusPanelRight')))
        pump(400)
        self.assertTrue(self.seen(), 'docked, the right side hidden: Meridio nowhere')
        self.status_button()
        self.assertFalse(self.seen())
        self.status_button()
        self.assertFalse(self.layer.property('opened'))
        self.assertTrue(self.seen())
        self.shortcut()
        self.assertTrue(self.layer.property('opened'))
        self.assertTrue(self.seen(), 'the status bar\'s «Meridio» did not bring him back')
        # docked, opened again he is his tab (R503), shown
        dock = find(self.window, 'assistantDockPanel')
        self.assertTrue(self.layer.property('dockedNow'))
        self.assertTrue(dock.isVisible())

    def test_docked_and_the_clean_screen_he_stays_in_view(self):
        self.dock_open()
        # what the clean screen does to the cards (Workbench.qml: every panel closed)
        workspace = self.window.property('workspaceItem')
        for panel in workspace.property('panels').toVariant():
            panel.setProperty('opened', False)
        pump(400)
        self.assertTrue(self.seen(), 'docked, every card closed: Meridio nowhere')
        self.status_button()
        self.shortcut()
        self.assertTrue(self.layer.property('opened'))
        self.assertTrue(self.seen())

    def test_turned_off_in_the_settings_the_status_button_brings_him_back(self):
        settings = self.host.parts.controllers['settings']
        settings.setValue('assistant', False)
        pump(300)
        self.assertFalse(self.seen())
        self.status_button()
        self.assertTrue(self.seen(), 'turned off: the status bar\'s «Meridio» did nothing')
        self.assertTrue(self.chat.cfg.assistant, 'shown again, the setting says so')
        self.assertFalse(self.layer.property('opened'))

    def test_switch_persists_and_shortcut_from_off_enables_and_opens(self):
        self.assert_switch(True)
        self.chat.cfg.assistant_prepare_on_start = True
        self.chat.windowReady()
        self.assertTrue(self.chat.startup_timer.isActive())
        hint = find(self.window, 'statusHint')
        self.assertNotEqual(hint.property('text'), self.chat.status)
        self.chat.host.set_status("Assistant notice")
        self.assertEqual(self.host.shell.notice, "Assistant notice")
        self.status_button()
        self.assertFalse(self.host.shell.notice)
        self.chat.refresh()
        self.assertFalse(self.host.shell.notice)
        self.assertNotEqual(hint.property('text'), self.chat.status)
        self.assert_switch(False)
        self.assertFalse(self.seen())
        self.assertFalse(self.layer.property('motionEnabled'))
        self.assertFalse(self.chat.startup_timer.isActive())

        previous = self.host
        previous.close()
        self.app.processEvents()
        self.hosts.remove(previous)
        self.start()
        self.assert_switch(False)
        self.assertFalse(self.seen())
        self.assertFalse(self.chat.startup_timer.isActive())

        self.shortcut()
        self.assert_switch(True)
        self.assertTrue(self.layer.property('opened'))
        self.assertTrue(shown(find(self.window, 'assistantBubble')))
        self.shortcut()
        self.assert_switch(True)
        self.assertFalse(self.layer.property('opened'))
        character = find(self.window, 'assistantCharacter')
        self.assertTrue(shown(character))
        click(self.app, self.window, point(character))
        wait_for(lambda: shown(find(self.window, 'assistantBubble')), 5)
        self.host.shell.set_notice_text("Project notice")
        self.status_button()
        self.assertEqual(self.host.shell.notice, "Project notice")
        self.assert_switch(False)
        self.assertFalse(self.layer.property('opened'))
        self.assertFalse(self.seen())

    def test_a_place_outside_the_window_comes_back_inside(self):
        self.layer.setProperty('avatarX', 5000)
        self.layer.setProperty('avatarY', -400)
        pump(100)
        self.shortcut()
        self.assertTrue(self.layer.property('opened'))
        self.assertTrue(self.inside(find(self.window, 'assistantCharacter')), 'opened outside the window')
        self.assertTrue(self.inside(find(self.window, 'assistantBubble')))

    def test_a_profile_with_a_place_outside_the_window_starts_inside(self):
        state = self.chat.host.state_file
        self.host.close()
        self.app.processEvents()
        self.hosts.remove(self.host)        # its own closing is not what is tested here
        atomic.write_json(state, {phase: ['left', 'top', 9000, 9000] for phase in ('model', 'plant')})
        self.start()
        self.assertTrue(self.seen(), 'started with a place outside the window: Meridio nowhere')

    def test_escape_then_the_shortcut(self):
        self.host.shell.trigger('assistant')
        wait_for(lambda: self.layer.property('opened'), 5)
        self.chat.host.dismissRequested.emit()
        wait_for(lambda: not self.layer.property('opened'), 5)
        self.assertTrue(self.seen())
        self.shortcut()
        self.assertTrue(self.layer.property('opened'))
        self.assertTrue(self.seen())


if __name__ == '__main__':
    unittest.main()
