"""Dragging an edge of the workspace lays out nothing but the cards' frames (R37, Daniel 21/11/2026: «il
ridimensionamento delle schede è molto scattante in qualsiasi fase»).

Before, every pixel laid out the whole inspector again (30-45 ms a step on Plant), drew a new image of the plan at the
new size (25-30 ms with 2000 modules) and laid out the charts of the page in the middle (20-45 ms): 80-180 ms a frame
with the right edge. The two viewports now keep their screen coordinates until the edge is released or cancelled.

Since r39 (the template's kit, Daniel 21/11/2026: «vorrei che il contenuto si spostasse dinamicamente... come
Electron»): what the cards hold follows the edge live; only when a step costs too much (the median of the last five
past 33 ms, after the first eight) the cards hold it for the rest of the drag, as before."""
import statistics
import tempfile
import time
import unittest
from pathlib import Path

import _setup
from PySide6.QtCore import QEvent, QPointF, Qt
from PySide6.QtGui import QAccessible
from PySide6.QtQml import QQmlEngine, QQmlExpression

from _fixtures import capannone
from meridiana.gui.application import QuickWindow, create_app
from quick.gestures import item, mouse, point, pump, wait_for

setUpModule = _setup.keep_global_state


class LightEdges(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = create_app()

    def test_viewports_stay_at_the_same_screen_coordinates_throughout_an_edge_drag(self):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
            host = QuickWindow(capannone(), Path(folder), real_views=True, theme={'reducedMotion': True})
            host.bridge.configure_background(enabled=False)
            win = host.window
            win.show()
            win.resize(1600, 960)
            try:
                work = item(win, 'workspace')
                plan = item(win, 'plan')
                scene = item(win, 'view3dHost')
                wait_for(lambda: not plan.property('startingUp') and not work.property('settling'), 6)

                def bounds(view):
                    origin = view.mapToScene(QPointF())
                    return (origin.x(), origin.y(), view.width(), view.height())

                for phase, mode, edge, offset in (
                    ('model', 'both', 'left', QPointF(12, 0)),
                    ('plant', 'both', 'right', QPointF(-12, 0)),
                    ('plant', '3d', 'left', QPointF(-10, 0)),
                    ('model', 'plan', 'right', QPointF(10, 0)),
                    ('plant', 'both', 'bottom', QPointF(0, -9)),
                ):
                    with self.subTest(phase=phase, mode=mode, edge=edge):
                        host.shell.trigger('phase_' + phase)
                        win.setProperty('viewMode', mode)
                        wait_for(lambda expected=phase: win.property('phase') == expected and not work.property('settling'), 4)
                        pump(480)
                        views = [v for v in (plan, scene) if v.isVisible()]
                        self.assertEqual(len(views), 2 if mode == 'both' else 1)
                        self.assertTrue(all(v.width() > 0 and v.height() > 0 for v in views))
                        before = [bounds(v) for v in views]
                        sizes = []

                        def measure(log=sizes, watched=views):
                            log.append([bounds(view) for view in watched])

                        for v in views:
                            v.widthChanged.connect(measure)
                            v.heightChanged.connect(measure)
                        handle = item(win, edge+'ResizeHandle')
                        start = point(handle)
                        mouse(self.app, win, QEvent.Type.MouseButtonPress, start,
                              Qt.MouseButton.LeftButton, Qt.MouseButton.LeftButton)
                        samples = []
                        try:
                            for step in range(1, 6):
                                at = start + offset * step
                                mouse(self.app, win, QEvent.Type.MouseMove, at,
                                      Qt.MouseButton.NoButton, Qt.MouseButton.LeftButton)
                                pump(35)
                                samples.append([bounds(v) for v in views])
                            self.assertAlmostEqual(point(handle).x(), at.x(), delta=1)
                            self.assertAlmostEqual(point(handle).y(), at.y(), delta=1)
                        finally:
                            for v in views:
                                v.widthChanged.disconnect(measure)
                                v.heightChanged.disconnect(measure)
                            if edge == 'bottom':
                                handle.ungrabMouse()
                                self.assertFalse(work.property('resizing'))
                            mouse(self.app, win, QEvent.Type.MouseButtonRelease, at,
                                  Qt.MouseButton.LeftButton, Qt.MouseButton.NoButton)
                        pump(250)
                        self.assertEqual(sizes, [])
                        self.assertEqual(samples, [before] * len(samples))
                        self.assertFalse(work.property('resizing'))
                        self.assertTrue(all(bounds(v)[2:] != b[2:] for v, b in zip(views, before, strict=True)))
                        self.assertAlmostEqual(item(win, 'viewsSplit').width(),
                                               item(win, 'centralPanel').width(), delta=2)
            finally:
                host.close()
                pump(100)

    def test_resize_reuses_panel_topology_and_reframes_once(self):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
            host = QuickWindow(capannone(), Path(folder), real_views=True, theme={'reducedMotion': True})
            host.bridge.configure_background(enabled=False)
            host.keep_on_screen = lambda: None
            win = host.window
            win.resize(1600, 960)
            win.show()
            try:
                win.setProperty('viewMode', 'plan')
                workspace = item(win, 'workspace')
                panel = item(win, 'rightPanel')
                plan = item(win, 'plan')
                wait_for(lambda: plan.width() > 0 and plan.height() > 0 and panel.isVisible(), 5)

                def evaluate(obj, code):
                    expr = QQmlExpression(QQmlEngine.contextForObject(obj), obj, code)
                    value, _undefined = expr.evaluate()
                    self.assertFalse(expr.hasError(), expr.error().toString())
                    return value

                with self.subTest('topology shared by the geometry bindings'):
                    before = panel.width()
                    shared = evaluate(workspace, '''(function() {
                        const right = sliceList("right");
                        rightExtent += 40;
                        return right === sliceList("right");
                    })()''')
                    self.assertAlmostEqual(panel.width(), before+40, delta=1)
                    self.assertTrue(shared)

                with self.subTest('one settled camera'):
                    evaluate(plan, 'fitBounds([0, 0, 90, 40])')
                    draws = plan.property('geometryDraws')
                    evaluate(plan, 'fitBounds([100, -60, 140, 60])')
                    self.assertEqual(plan.property('geometryDraws')-draws, 1)
                    camera = plan.property('renderCamera').toVariant()
                    self.assertEqual([camera[k] for k in ('x', 'y', 'zoom')],
                                     [plan.property(k) for k in ('panX', 'panY', 'zoom')])

                with self.subTest('short costly drag settles the card on release'):
                    body = panel.property('contentItem')
                    handle = item(win, 'rightResizeHandle')
                    start = point(handle)
                    mouse(self.app, win, QEvent.Type.MouseButtonPress, start,
                          Qt.MouseButton.LeftButton, Qt.MouseButton.LeftButton)
                    self.assertTrue(handle.property('pressed'))
                    for expected_hold in (False, True):
                        evaluate(workspace, 'stepAt = Date.now() - 100')
                        win.frameSwapped.emit()
                        self.assertEqual(workspace.property('holdContent'), expected_hold)
                    width, held = panel.width(), body.width()
                    end = start - QPointF(40, 0)
                    mouse(self.app, win, QEvent.Type.MouseMove, end, Qt.MouseButton.NoButton, Qt.MouseButton.LeftButton)
                    self.assertAlmostEqual(panel.width(), width+40, delta=1)
                    self.assertAlmostEqual(body.width(), held, delta=1)
                    mouse(self.app, win, QEvent.Type.MouseButtonRelease, end,
                          Qt.MouseButton.LeftButton, Qt.MouseButton.NoButton)
                    self.assertFalse(workspace.property('holdContent'))
                    wait_for(lambda: abs(body.width()-(held+40)) <= 1, 2)

                with self.subTest('card action remains named and reachable'):
                    close = item(panel, 'cardClose')
                    accessible = QAccessible.queryAccessibleInterface(close)
                    self.assertTrue(accessible.text(QAccessible.Text.Name))
                    close.forceActiveFocus()
                    self.assertTrue(close.hasActiveFocus())
            finally:
                host.close()
                pump(100)

    def test_an_edge_dragged_moves_the_frames_and_lays_out_the_content_once_at_the_release(self):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
            host = QuickWindow(capannone(), Path(folder), real_views=True, theme={'reducedMotion': True})
            host.bridge.configure_background(enabled=False)
            win = host.window
            win.show()
            win.resize(1600, 960)
            pump(1000)
            try:
                host.shell.trigger('phase_plant')
                pump(800)
                workspace = item(win, 'workspace')
                right = item(win, 'rightPanel')
                body = right.property('contentItem')
                plan = item(win, 'plan')
                wait_for(lambda: not workspace.property('settling') and not plan.property('startingUp')
                         and not plan.property('motionActive'), 5)
                pump(300)
                card, held = right.width(), body.width()
                draws = plan.property('geometryDraws')
                handle = item(win, 'rightResizeHandle')
                start = point(handle)
                mouse(self.app, win, QEvent.Type.MouseButtonPress, start, Qt.MouseButton.LeftButton,
                      Qt.MouseButton.LeftButton)
                costs = []
                for step in range(1, 41):
                    # The card advances by two pixels. Its neighbour keeps the same render buffer.
                    at = start + QPointF(-2*step, 0)
                    began = time.perf_counter()
                    mouse(self.app, win, QEvent.Type.MouseMove, at, Qt.MouseButton.NoButton, Qt.MouseButton.LeftButton)
                    costs.append((time.perf_counter()-began)*1000)
                    pump(8)
                self.assertAlmostEqual(right.width()-card, 80, delta=1)        # the card follows the pointer
                if workspace.property('holdContent'):                          # the steps cost: held, as before
                    self.assertLess(body.width(), held+79)
                else:                                                          # light: it follows live
                    self.assertAlmostEqual(body.width(), held+80, delta=1)
                self.assertGreaterEqual(len(workspace.property('stepCosts').toVariant()), 8)
                if plan.property('retained'):
                    # The retained plan has no reason to draw until release.
                    self.assertEqual(plan.property('geometryDraws'), draws)
                # the move's own cost, bindings and layouts: 40-55 ms a step before on the real window, 10-20 after;
                # here a margin for a busy machine, far under what a layout of the inspector costs
                # live or held, the last steps of the drag stay light
                self.assertLess(statistics.median(costs[-10:]), 25, (costs, workspace.property('holdContent')))
                mouse(self.app, win, QEvent.Type.MouseButtonRelease, at, Qt.MouseButton.LeftButton,
                      Qt.MouseButton.NoButton)
                pump(600)
                self.assertFalse(workspace.property('resizing'))
                self.assertAlmostEqual(body.width(), held+80, delta=1)         # laid out once, at the release
                wait_for(lambda: plan.property('geometryDraws') > draws, 3)    # and the plan drawn at rest
                wait_for(lambda: plan.property('renderCamera').toVariant()['x'] == plan.property('panX'), 3)
            finally:
                host.close()
                pump(100)


if __name__ == '__main__':
    unittest.main()
