"""Daniel 27/11/2026, point 3: a corner of a field dragged, Ctrl+Shift+S pressed in the middle of the drag. The window
showed the File page (the plan hidden), and back on the plan the corner was still away from the field, with the magenta
guides. The plan lost the press when it was hidden, and its corner and side areas had no `onCanceled`: the drag shown
stayed, with nothing in the project. A gesture the plan loses is let go: nothing changes, the guides go, the next
gesture starts at once. Point 2: the side under the pointer is lit before the press, the corner still wins near it.

    python -m unittest quick.pianta.test_gesti_interrotti
"""
import unittest

from PySide6.QtCore import QEvent, QPointF, Qt
from PySide6.QtGui import QMouseEvent
from PySide6.QtTest import QTest

from quick.pianta import test_edit_window as edit

setUpModule = edit.setUpModule


class InterruptedGestures(unittest.TestCase):
    setUp = edit.EditWindowTest.setUp
    tearDown = edit.EditWindowTest.tearDown
    visual = edit.EditWindowTest.visual
    screen = edit.EditWindowTest.screen
    click = edit.EditWindowTest.click
    key = edit.EditWindowTest.key
    drag = edit.EditWindowTest.drag
    select_building = edit.EditWindowTest.select_building

    def press_and_move(self, points):
        QTest.mousePress(self.window, Qt.LeftButton, Qt.NoModifier, self.screen(points[0]))
        for point in points[1:]:
            pos = QPointF(self.screen(point))
            event = QMouseEvent(QEvent.MouseMove, pos, pos, self.window.mapToGlobal(pos.toPoint()),
                                Qt.NoButton, Qt.LeftButton, Qt.NoModifier)
            edit.APP.sendEvent(self.window, event)
            edit.APP.processEvents()

    def hide_and_show(self):
        """As the File page does (Workbench: the workspace hidden while it shows), then back."""
        host = self.plan.parentItem()
        host.setVisible(False)
        edit.APP.processEvents()
        host.setVisible(True)
        edit.APP.processEvents()

    def test_a_corner_dragged_when_the_plan_is_hidden_is_let_go(self):
        self.select_building()
        before = self.session.snapshot()
        self.press_and_move([(40, 20), (45, 25), (50, 30)])
        self.assertEqual(self.plan.property('vertexDragIndex'), 2)
        self.assertTrue(self.visual('vertexPreview').property('visible'))
        self.hide_and_show()
        self.assertEqual(self.plan.property('vertexDragIndex'), -1, 'the drag must end with the press lost')
        self.assertFalse(self.visual('vertexPreview').property('visible'), 'no guides left on the plan')
        # the button let go somewhere else, then the pointer back over the plan: nothing moves, nothing is applied
        QTest.mouseRelease(self.window, Qt.LeftButton, Qt.NoModifier, self.screen((50, 30)))
        QTest.mouseMove(self.window, self.screen((48, 28)))
        edit.APP.processEvents()
        self.assertEqual(self.session.snapshot(), before)
        self.assertEqual(self.session.undo.count(), 0)
        # and a new drag works at once
        self.drag([(40, 20), (39, 19), (38, 18)])
        point = self.session.project.buildings[0].footprint[2]
        self.assertAlmostEqual(point[0], 38, delta=.08)
        self.assertAlmostEqual(point[1], 18, delta=.08)
        self.assertEqual(self.session.undo.count(), 1)

    def test_a_side_dragged_when_the_plan_is_hidden_is_let_go(self):
        self.select_building()
        before = self.session.snapshot()
        self.press_and_move([(20, 20), (20, 22), (20, 24)])
        self.assertIsNotNone(self.controller.editor.side)
        self.assertEqual(self.controller.editor.preview.get('type'), 'side')
        self.hide_and_show()
        self.assertIsNone(self.controller.editor.side, 'the side must be let go with the press lost')
        self.assertFalse(self.controller.editor.preview, 'no preview left on the plan')
        self.assertEqual(self.controller.editor.tool, 'select')
        QTest.mouseRelease(self.window, Qt.LeftButton, Qt.NoModifier, self.screen((20, 24)))
        edit.APP.processEvents()
        self.assertEqual(self.session.snapshot(), before)
        self.assertEqual(self.session.undo.count(), 0)

    def test_a_corner_dragged_when_the_phase_changes_is_let_go(self):
        self.select_building()
        before = self.session.snapshot()
        self.press_and_move([(40, 20), (45, 25)])
        self.controller.setPhase('plant')
        edit.APP.processEvents()
        self.assertEqual(self.plan.property('vertexDragIndex'), -1)
        QTest.mouseRelease(self.window, Qt.LeftButton, Qt.NoModifier, self.screen((45, 25)))
        edit.APP.processEvents()
        self.assertEqual(self.session.snapshot(), before)

    def test_the_side_under_the_pointer_is_lit_and_the_corner_wins_near_it(self):
        self.select_building()
        side = self.visual('sideMouse')
        self.assertIsNotNone(side)
        for point, index in (((20, 20), 2), ((38.5, 20), 2), ((40, 10), 1)):
            with self.subTest(point=point):
                QTest.mouseMove(self.window, self.screen(point))
                edit.APP.processEvents()
                self.assertEqual(side.property('side'), index)
                self.assertTrue(self.visual('sideHover').property('visible'), 'the side taken is lit before the press')
        QTest.mouseMove(self.window, self.screen((40, 20)))
        edit.APP.processEvents()
        self.assertEqual(side.property('side'), -1, 'on the corner the corner wins')
        self.assertFalse(self.visual('sideHover').property('visible'))
        self.assertEqual(self.plan.property('hotVertex'), 2)


if __name__ == '__main__':
    unittest.main()
