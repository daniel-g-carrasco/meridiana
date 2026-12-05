"""Daniel 27/11/2026: a minimized window closed from the taskbar with unsaved changes stopped the closing and showed
nothing (the question was inside a window that stayed minimized). Now it comes forward as it was before (normal or
maximized) and asks; Cancel, also from the Save as of the closing, keeps the project open with its changes; a second
close while the question is open asks nothing more; a project without changes closes at once, still minimized.
The window is closed as the taskbar does (QWindow.close: Workbench.onClosing, closingBackend.mayClose).

    python -m unittest quick.shell.test_chiusura_minimizzata_r759
"""
import tempfile
import unittest
from pathlib import Path

import _setup
from PySide6.QtCore import Qt

from meridiana.core.model import model
from meridiana.gui.application import QuickWindow, create_app
from quick.gestures import pump

MINIMIZED = Qt.WindowState.WindowMinimized
MAXIMIZED = Qt.WindowState.WindowMaximized


def project():
    p = model.Project(name='Chiusura da minimizzata')
    p.buildings.append(model.Building(id='b1', name='Capannone', height=6.0,
                                      footprint=[[0, 0], [40, 0], [40, 20], [0, 20]]))
    return p


def setUpModule():
    _setup.keep_global_state()


class CloseFromMinimized(unittest.TestCase):
    def setUp(self):
        self.app = _setup.qt_or_skip()
        create_app()
        self.folder = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.host = QuickWindow(project(), Path(self.folder.name), real_views=True,
                                theme={'theme': 'light', 'reducedMotion': True, 'phaseAnimations': False})
        self.win = self.host.window
        self.host.keep_on_screen = lambda: None
        self.host._placement.timeout.disconnect()
        self.win.resize(1200, 800)
        self.win.show()
        pump(400)
        self.closing = self.host.parts.controllers['closing']
        self.files = self.host.parts.controllers['files']
        self.session = self.host.bridge.session
        self.asked = []
        self.closing.changed.connect(lambda: self.asked.append(self.closing.property('asking')))
        self.states = []
        self.win.windowStateChanged.connect(lambda s: self.states.append(s))

    def tearDown(self):
        self.host.close()
        self.folder.cleanup()

    def change(self):
        self.session.edit('Rename', lambda p: setattr(p, 'name', 'Changed'))
        self.assertTrue(self.session.dirty())

    def minimize(self, maximized=False):
        if maximized:
            self.win.showMaximized()
            pump(200)
            self.assertTrue(self.win.windowStates() & MAXIMIZED)
        self.win.showMinimized()
        pump(200)
        self.assertTrue(self.win.windowStates() & MINIMIZED)
        self.states.clear()

    def test_with_changes_it_comes_forward_maximized_and_asks_once(self):
        self.change()
        self.minimize(maximized=True)
        self.win.close()                                        # the taskbar's Close window
        pump(200)
        self.assertTrue(self.win.isVisible(), 'the closing is stopped')
        self.assertFalse(self.win.windowStates() & MINIMIZED, 'the window comes forward')
        self.assertTrue(self.win.windowStates() & MAXIMIZED, 'as it was before: maximized')
        self.assertTrue(self.closing.property('asking'))
        self.win.close()                                        # a second close while the question is open
        pump(200)
        self.assertEqual(self.asked.count(True), 1, 'one question only')
        self.closing.answer('cancel')
        pump(100)
        self.assertTrue(self.win.isVisible())
        self.assertTrue(self.session.dirty(), 'Cancel keeps the changes')
        self.assertEqual(self.session.project.name, 'Changed')

    def test_with_changes_from_a_normal_window_it_comes_back_normal(self):
        self.change()
        self.minimize(maximized=False)
        self.win.close()
        pump(200)
        self.assertFalse(self.win.windowStates() & (MINIMIZED | MAXIMIZED))
        self.assertTrue(self.closing.property('asking'))
        self.closing.answer('cancel')

    def test_cancel_in_the_save_as_of_the_closing_keeps_the_project(self):
        self.change()
        self.minimize()
        asked_where = []
        self.files.fileDialogRequested.connect(lambda *a: asked_where.append(a[0]))
        self.win.close()
        pump(200)
        self.closing.answer('save')                             # a new project: where to save is asked first
        pump(200)
        self.assertEqual(asked_where, ['save'])
        self.win.minimize() if hasattr(self.win, 'minimize') else self.win.showMinimized()
        pump(100)
        self.win.close()                                        # closed again while Save as is open
        pump(200)
        self.assertFalse(self.win.windowStates() & MINIMIZED, 'shown')
        self.assertEqual(self.asked.count(True), 1, 'nothing more asked over Save as')
        self.files.fileChosen('save', '')                       # Cancel in Save as
        pump(200)
        self.assertTrue(self.win.isVisible())
        self.assertTrue(self.session.dirty())
        self.assertEqual(self.session.project.name, 'Changed')
        self.win.close()                                        # the next closing asks again
        pump(200)
        self.assertTrue(self.closing.property('asking'))
        self.closing.answer('cancel')

    def test_discard_closes(self):
        self.change()
        self.minimize()
        self.win.close()
        pump(200)
        self.closing.answer('discard')
        pump(400)
        self.assertFalse(self.win.isVisible())

    def test_without_changes_it_closes_at_once_still_minimized(self):
        self.assertFalse(self.session.dirty())
        self.minimize()
        self.win.close()
        pump(300)
        self.assertFalse(self.win.isVisible(), 'closed')
        self.assertFalse(any(not (s & MINIMIZED) for s in self.states), 'it never came forward')
        self.assertEqual(self.asked.count(True), 0)


if __name__ == '__main__':
    unittest.main()
