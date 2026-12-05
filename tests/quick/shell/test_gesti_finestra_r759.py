"""Daniel 27/11/2026, points 2, 3 and 5 in the whole window (QuickWindow, its shortcuts and its File page), not the
plan alone: a corner dragged when Ctrl+Shift+S opens Save as, back with the page cancelled or after a save with a new
name; the side lit under the pointer; how long an arrow takes from the key to the first frame that shows the move.

    python -m unittest quick.shell.test_gesti_finestra_r759
"""
import statistics
import tempfile
import time
import unittest
from pathlib import Path

import _setup
from PySide6.QtCore import QEvent, QPointF, Qt
from PySide6.QtGui import QMouseEvent
from PySide6.QtTest import QTest

from meridiana.app import jobs
from meridiana.core.model import model
from meridiana.gui.application import QuickWindow, create_app
from quick.gestures import item, pump, wait_for


def project():
    p = model.Project(name='Gesti nella finestra')
    p.site = model.Site(lat=45.52, lon=9.04, address='Rho (MI)')
    p.buildings.append(model.Building(id='b1', name='Capannone', height=6.0,
                                      footprint=[[0, 0], [40, 0], [40, 20], [0, 20]]))
    p.subfields.append(model.SubField(id='s1', name='Sud', building='b1', filled=True,
                                      ring=[[2, 2], [38, 2], [38, 18], [2, 18]], params={'tilt': 15}))
    return p


def setUpModule():
    _setup.keep_global_state()


class WindowBase(unittest.TestCase):
    """One window for each class: in this offscreen window a round trip to the File page leaves the plan with no
    pointer events (at a045d82f too), so each case with the File page has a window of its own."""
    @classmethod
    def setUpClass(cls):
        cls.app = _setup.qt_or_skip()
        create_app()
        cls.folder = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        cls.host = QuickWindow(project(), Path(cls.folder.name), real_views=True,
                               theme={'theme': 'light', 'reducedMotion': True, 'phaseAnimations': False})
        cls.win = cls.host.window
        cls.host.keep_on_screen = lambda: None
        cls.host._placement.timeout.disconnect()
        cls.win.resize(1600, 1000)
        cls.win.show()
        cls.win.requestActivate()           # the window's shortcuts (Ctrl+Shift+S) and keys need it active
        QTest.qWaitForWindowActive(cls.win)
        pump(500)

    @classmethod
    def tearDownClass(cls):
        cls.host.close()
        cls.folder.cleanup()

    def setUp(self):
        self.session = self.host.bridge.session
        self.win.requestActivate()
        self.win.setProperty('fileOpen', False)
        self.win.showPhase('model')
        pump(300)
        self.host.plan.setTool('select')
        item(self.win, 'plan').setProperty('bearing', 0.0)
        pump(100)
        self.plan = item(self.win, 'plan')
        self.layer = item(self.win, 'worldLayer')
        self.assertIsNotNone(self.plan)
        self.host.plan.editor.select('building', 'b1')
        self.host.plan.refresh()
        pump(100)
        self.plan.forceActiveFocus()

    def at(self, point):
        return self.layer.mapToScene(QPointF(point[0], -point[1])).toPoint()

    def press_and_move(self, points):
        QTest.mouseMove(self.win, self.at(points[0]))        # the pointer comes to the corner first, as a hand does
        pump(60)
        QTest.mousePress(self.win, Qt.LeftButton, Qt.NoModifier, self.at(points[0]))
        for point in points[1:]:
            pos = QPointF(self.at(point))
            self.app.sendEvent(self.win, QMouseEvent(QEvent.MouseMove, pos, pos, self.win.mapToGlobal(pos.toPoint()),
                                                     Qt.NoButton, Qt.LeftButton, Qt.NoModifier))
            pump(20)

    def geometry(self):
        p = self.session.project
        return [b.footprint for b in p.buildings], [s.ring for s in p.subfields], self.session.undo.count()

    def save_as_during_a_drag(self):
        before = self.geometry()
        self.press_and_move([(40, 20), (44, 24), (48, 28)])
        self.assertEqual(self.plan.property('vertexDragIndex'), 2)
        QTest.keyClick(self.win, Qt.Key_S, Qt.ControlModifier | Qt.ShiftModifier)     # the window's own shortcut
        wait_for(lambda: self.win.property('fileShown'), 5)            # Ctrl+Shift+S opens the File page
        return before

    def back_to_the_plan(self, before):
        QTest.mouseRelease(self.win, Qt.LeftButton, Qt.NoModifier, self.at((48, 28)))
        self.win.setProperty('fileOpen', False)
        wait_for(lambda: not self.win.property('fileShown'), 5)
        pump(200)
        self.assertEqual(self.plan.property('vertexDragIndex'), -1, 'the drag is let go')
        self.assertFalse(item(self.win, 'vertexPreview').property('visible'), 'no guides')
        QTest.mouseMove(self.win, self.at((46, 26)))
        pump(50)
        self.assertEqual(self.geometry(), before, 'the corner where it was')
        # A new drag at once is proved on the plan alone (quick.pianta.test_gesti_interrotti): in this offscreen
        # window, after a round trip to the File page the plan receives no pointer event any more, at a045d82f too,
        # with or without a drag (27/11/2026): to be seen on a real window.


class CancelledInADrag(WindowBase):
    def test_ctrl_shift_s_in_a_drag_then_cancelled(self):
        before = self.save_as_during_a_drag()
        self.back_to_the_plan(before)


class SavedAsInADrag(WindowBase):
    def test_ctrl_shift_s_in_a_drag_then_saved_with_a_new_name(self):
        before = self.save_as_during_a_drag()
        files = self.host.parts.controllers.get('files')
        target = Path(self.folder.name) / 'copia-r759.mer'
        self.assertTrue(files.saveAs(str(target)), files.property('error'))
        wait_for(lambda: target.exists(), 10)
        again = model.Project.load(target)[0]
        self.assertEqual(again.buildings[0].footprint, project().buildings[0].footprint,
                         'the copy holds the corner confirmed, not the one dragged')
        self.back_to_the_plan(before)


class HoverAndArrows(WindowBase):
    def test_a_the_side_is_lit_under_the_pointer(self):
        side = item(self.win, 'sideMouse')
        lit = item(self.win, 'sideHover')
        for point, index in (((20, 20), 2), ((36, 20), 2), ((40, 10), 1)):
            QTest.mouseMove(self.win, self.at(point))
            pump(60)
            self.assertEqual(side.property('side'), index, point)
            self.assertTrue(lit.property('visible'), point)
        QTest.mouseMove(self.win, self.at((40, 20)))
        pump(60)
        self.assertFalse(lit.property('visible'), 'on the corner the corner wins')

    def test_b_arrow_to_first_frame(self):
        """Key press to the first frame after the move reached the plan's geometry; the plan turned by 30 degrees."""
        self.win.showPhase('plant')
        pump(300)
        results, keys, _p = jobs.layout_of(self.session.project)
        self.host.bridge.accept_layout(self.session.generation, results, keys)
        pump(200)
        self.plan.setProperty('bearing', 30.0)
        self.host.plan.editor.select('subfield', 's1')
        self.host.plan.setTool('move')
        self.plan.forceActiveFocus()
        pump(200)
        frames = []
        self.win.frameSwapped.connect(lambda: frames.append(time.perf_counter()))
        times, model_ms, ring = [], [], lambda: [list(q) for q in self.session.project.subfields[0].ring]
        for _i in range(12):
            start, before = time.perf_counter(), ring()
            QTest.keyClick(self.win, Qt.Key_Right)
            wait_for(lambda b=before: ring() != b, 5)
            moved = time.perf_counter()
            model_ms.append((moved - start) * 1000)
            wait_for(lambda m=moved: any(t >= m for t in frames), 5)
            times.append((next(t for t in frames if t >= moved) - start) * 1000)
        dx = ring()[0][0] - [2, 2][0]
        dy = ring()[0][1] - [2, 2][1]
        self.assertAlmostEqual(dx, 1.2 * 0.8660254, places=3, msg='12 presses, 10 cm each along the screen')
        self.assertAlmostEqual(dy, 1.2 * 0.5, places=3)
        print(f'\narrow -> frame (offscreen, ms): median {statistics.median(times):.1f}, max {max(times):.1f}, '
              f'all {[round(t, 1) for t in times]}; arrow -> model: median {statistics.median(model_ms):.1f}')
        # measured, not judged: 351 to 515 ms median offscreen on 27/11/2026 (software frames); a hang fails
        self.assertLess(max(times), 3000)


class ModuleWithTheArrows(WindowBase):
    """Daniel 27/11/2026, point 5, «the arrows are slow»: a module of a sub-field by hand moved with the arrows was
    drawn moved only once the presses stopped (the layout job waits 120 ms of quiet, layout_job.SETTLE, then runs in
    its process). A small change by hand is now laid out at once, with the views that draw it (bridge._lay_now):
    after each press the layout in hand already has the module moved, and the job is not asked."""

    def test_each_press_lays_the_module_at_once_and_undo_takes_them_back(self):
        from meridiana.core.layout import manual
        s = self.session
        self.win.showPhase('plant')
        pump(300)
        results, keys, _p = jobs.layout_of(s.project)
        s.edit('by hand', manual.take(s.project, 's1', results['s1']))
        key = results['s1'].modules[5].key
        # P1 (PIANO_POSA_R00): a module does not move onto its neighbour; the two after it in its row are taken out,
        # so that the arrows' metre and more along the row is free
        moved = next(m for m in results['s1'].modules if m.key == key)
        after = sorted((m for m in results['s1'].modules if m.rid == moved.rid and m.centre[0] > moved.centre[0]),
                       key=lambda m: m.centre[0])[:2]
        s.edit('out', manual.delete_modules(s.project, 's1', [m.key for m in after], results['s1']))
        results, keys, _p = jobs.layout_of(s.project)
        self.host.bridge.accept_layout(s.generation, results, keys)
        pump(300)
        self.plan.setProperty('bearing', 30.0)
        self.host.plan.editor.select('subfield', 's1', key)
        self.host.plan.setTool('move')
        self.plan.forceActiveFocus()
        self.host.bridge._enabled = True        # as the window after its start (application: bridge.recompute)
        pump(300)
        asked = []
        ask = self.host.bridge._ask_layout
        self.host.bridge._ask_layout = lambda: (asked.append(1), ask())[1]

        def centre():
            m = next(m for m in s.results['s1'].modules if m.key == key)
            return m.centre
        start, undo = centre(), s.undo.index
        frames, times = [], []
        self.win.frameSwapped.connect(lambda: frames.append(time.perf_counter()))
        for i in range(12):                                  # a burst: no pause between the presses
            t0 = time.perf_counter()
            QTest.keyClick(self.win, Qt.Key_Right)
            now = centre()
            self.assertAlmostEqual(now[0] - start[0], 0.1 * (i + 1) * 0.8660254, places=3,
                                   msg='the layout in hand has the module moved as soon as the key is handled')
            self.assertAlmostEqual(now[1] - start[1], 0.1 * (i + 1) * 0.5, places=3)
            wait_for(lambda t=t0: any(x >= t for x in frames), 5)
            times.append((next(x for x in frames if x >= t0) - t0) * 1000)
        self.assertEqual(asked, [], 'no layout job for a small change by hand')
        pump(400)
        self.assertTrue(s.layouts_answer(), 'at the end the layouts are those of the project')
        print(f'\nmodule arrow -> next frame (ms): median {statistics.median(times):.1f}, max {max(times):.1f}')
        presses = s.undo.index - undo
        self.assertGreaterEqual(presses, 1)
        for _i in range(presses):
            s.undo.undo()
        pump(400)
        self.assertEqual(centre(), start, 'undo takes the presses back')


if __name__ == '__main__':
    unittest.main()
