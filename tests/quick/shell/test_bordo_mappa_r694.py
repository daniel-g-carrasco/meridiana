"""The views fill their hosts and meet the card's edges on four sides, after panel gestures (R694; since Daniel
14/12/2026 «bordo a bordo»: no padding left round them, the card covers its own corners)."""
import tempfile
import unittest
from pathlib import Path

import _setup
from PySide6.QtCore import QPointF

from _fixtures import capannone
from meridiana.gui.application import QuickWindow, create_app
from quick.gestures import drag, item, point, pump, wait_for
from quick.aiuti.avvisi import real

setUpModule = _setup.keep_global_state


class ViewMargins(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = create_app()

    def test_views_fill_the_card_after_resize_close_reopen_and_move(self):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
            host = QuickWindow(capannone(), Path(folder), real_views=True,
                               theme={'reducedMotion': False})
            host.bridge.configure_background(enabled=False)
            win = host.window
            win.show()
            win.resize(1600, 960)
            pump(1000)
            workspace = item(win, 'workspace')
            central = item(win, 'centralPanel')
            plan = item(win, 'plan').parentItem()
            scene_host = item(win, 'view3dHost')

            def measure(mode, gesture):
                wait_for(lambda: not workspace.property('settling') and
                         not workspace.property('landing') and
                         workspace.property('draggedPanel') == '', seconds=3)
                pump(100)
                loaders = [plan] if mode == 'plan' else []
                if mode != 'plan':
                    loaders.extend(child for child in scene_host.childItems()
                                   if child.property('frozen') is not None)
                if mode == 'both':
                    loaders.append(plan)
                corners = []
                for loader in loaders:
                    frame = loader.parentItem()
                    with self.subTest(mode=mode, gesture=gesture, view=loader.metaObject().className()):
                        self.assertAlmostEqual(loader.x(), 0, delta=0.01)
                        self.assertAlmostEqual(loader.y(), 0, delta=0.01)
                        self.assertAlmostEqual(loader.width(), frame.width(), delta=0.01)
                        self.assertAlmostEqual(loader.height(), frame.height(), delta=0.01)
                    corners.append((loader.mapToItem(central, QPointF()),
                                    loader.mapToItem(central, QPointF(loader.width(), loader.height()))))
                margins = (min(a.x() for a, b in corners), min(a.y() for a, b in corners),
                           central.width() - max(b.x() for a, b in corners),
                           central.height() - max(b.y() for a, b in corners))
                with self.subTest(mode=mode, gesture=gesture, margins=margins):
                    for margin in margins:
                        # the card's padding was 6 px (Space.S) on the four sides (Daniel 17/11/2026); since Daniel
                        # 14/12/2026 the views go from edge to edge of the card, after every gesture
                        self.assertAlmostEqual(margin, 0, delta=0.01)

            try:
                for mode in ('plan', '3d', 'both'):
                    win.setProperty('viewMode', mode)
                    pump(500)
                    measure(mode, 'initial')
                    for delta in (-160, 240):
                        before = item(win, 'leftPanel').width()
                        start = point(item(win, 'leftResizeHandle'))
                        drag(self.app, win, start, start + QPointF(delta, 0), steps=12, pause=8)
                        measure(mode, f'resize {delta}')
                        self.assertAlmostEqual(item(win, 'leftPanel').width() - before, delta, delta=1)
                    project = item(win, 'leftPanel')
                    for opened in (False, True):
                        project.setProperty('opened', opened)
                        pump(500)
                        measure(mode, 'reopen' if opened else 'close')
                        self.assertEqual(project.isVisible(), opened)
                    # the title held at its left end: Meridio, over everything, may stand in its middle
                    # under the middle: Meridio, over everything, starts in the middle of the views and would take
                    # the next press on the title (the views edge to edge moved him by 6 px onto it)
                    drag(self.app, win, point(item(win, 'checksTitleDrag')),
                         point(workspace, workspace.width()/2, workspace.height()/2 + 150), steps=20, pause=20)
                    measure(mode, 'float checks')
                    self.assertTrue(item(win, 'checksPanel').property('floating'))
                    drag(self.app, win, point(item(win, 'checksTitleDrag')),
                         point(workspace, workspace.width()/2, workspace.height()-10), steps=20, pause=20)
                    measure(mode, 'dock checks')
                    self.assertEqual(item(win, 'checksPanel').property('zone'), 'bottom')
                    workspace.setProperty('previousLayout', None)
                    win.runCommand('default_layout')
                    pump(500)
                self.assertEqual(real(host.warnings), [])
            finally:
                host.close()
                pump(100)


if __name__ == '__main__':
    unittest.main()
