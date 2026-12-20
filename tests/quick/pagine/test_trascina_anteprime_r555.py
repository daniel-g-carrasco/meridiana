"""R555 (Daniel 13/11/2026: «manipolare la vista la ridisegna di continuo durante il movimento»): the previews of the
canopy and of the building from a template, turned with a drag, as the windows show them (GeometryPreview.qml). The
faces of the scene are made once per change of the form, never by the drag; the pointer passing over the drawing
without reaching a measure draws nothing; a step of the drag draws one frame, and that frame costs little more than
its painting. Before: 29 frames for 30 moves of the pointer that changed nothing, and a frame of the canopy's drag
cost 15,7 ms for 3,2 ms of painting (the frame went through a PNG, written, put in base64 and read back)."""
import time
import unittest
from pathlib import Path

from PySide6.QtCore import QPoint, Qt, QUrl
from PySide6.QtQml import QQmlComponent
from PySide6.QtQuick import QQuickView
from PySide6.QtTest import QTest

import _setup
from meridiana.app.session import ProjectSession
from meridiana.gui.backend import dialogs_preview
from meridiana.gui.backend.controls import install_controls
from meridiana.gui.backend.dialogs import DialogsBackend
from quick.gestures import pump

setUpModule = _setup.keep_global_state
ROOT = Path(__file__).resolve().parents[3]
PREVIEW = ROOT / 'src' / 'meridiana' / 'gui' / 'qml' / 'Meridiana' / 'Dialogs' / 'GeometryPreview.qml'


class Counted:
    """Counts the calls of a function of a module or a class, and the time they take."""

    def __init__(self, test, owner, name):
        self.calls, self.spent = 0, 0.
        original = getattr(owner, name)

        def wrapper(*args, **kwargs):
            self.calls += 1
            start = time.perf_counter()
            try:
                return original(*args, **kwargs)
            finally:
                self.spent += time.perf_counter() - start
        setattr(owner, name, wrapper)
        test.addCleanup(setattr, owner, name, original)

    def reset(self):
        self.calls, self.spent = 0, 0.


class TheDragTurnsTheViewOnly(unittest.TestCase):
    def setUp(self):
        _setup.qt_or_skip()
        dialogs_preview.register()
        self.backend = DialogsBackend(ProjectSession())
        self.addCleanup(self.backend.close)
        self.view = QQuickView()
        self.addCleanup(self.view.close)
        install_controls(self.view.engine(), dict(theme='light', reducedMotion=True))
        self.view.resize(520, 380)
        component = QQmlComponent(self.view.engine(), self.view)
        component.setData(b"""
            import QtQuick
            Flickable {
                id: page
                property var backend
                contentHeight: height * 3
                GeometryPreview {
                    objectName: "preview"
                    backend: page.backend
                    width: page.width; height: page.height
                }
            }
        """, QUrl.fromLocalFile(str(PREVIEW.with_name('PreviewGesture.qml'))))
        self.root = component.createWithInitialProperties({'backend': self.backend})
        self.assertIsNotNone(self.root, component.errorString())
        self.addCleanup(self.root.setProperty, 'backend', None)
        self.view.setResizeMode(QQuickView.ResizeMode.SizeRootObjectToView)
        self.view.setContent(QUrl(), component, self.root)
        self.view.show()
        self.drawing = self.root.findChild(dialogs_preview.DialogPreview)
        self.frames = 0
        self.drawing.sourceChanged.connect(self.count)

    def test_vertical_rotation_keeps_the_page_and_restores_the_cursor(self):
        for kind in ('template', 'canopy', 'fixed-rack'):
            with self.subTest(kind=kind):
                self.backend.open(kind)
                self.root.setProperty('contentY', 40)
                pump(80)
                start = QPoint(12, 150)
                QTest.mouseMove(self.view, start)
                self.assertEqual(self.drawing.cursor().shape(), Qt.CursorShape.OpenHandCursor)
                initial_elevation = self.drawing.elevation
                QTest.mousePress(self.view, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, start)
                self.assertEqual(self.view.cursor().shape(), Qt.CursorShape.ClosedHandCursor)
                for dy in (10, 25, 45, 70):
                    QTest.mouseMove(self.view, start + QPoint(0, dy))
                    pump(10)
                end = start + QPoint(0, 70)
                self.assertEqual(self.root.property('contentY'), 40)
                self.assertGreater(self.drawing.elevation, initial_elevation)
                QTest.mouseRelease(self.view, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, end)
                self.assertEqual(self.drawing.cursor().shape(), Qt.CursorShape.OpenHandCursor)
                self.assertFalse(self.drawing.keepMouseGrab())
                pill = next(p for p in self.drawing._pills if p.editable)
                point = self.drawing.mapToScene(self.drawing._rects[pill.key].center()).toPoint()
                QTest.mouseMove(self.view, point)
                self.assertEqual(self.drawing.cursor().shape(), Qt.CursorShape.PointingHandCursor)
                QTest.mousePress(self.view, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, point)
                self.drawing.ungrabMouse()
                self.assertFalse(self.drawing.keepMouseGrab())
                self.assertNotEqual(self.view.cursor().shape(), Qt.CursorShape.ClosedHandCursor)
                QTest.mouseRelease(self.view, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, point)
                preview = self.drawing.parentItem()
                self.assertEqual(preview.property('editingSide'), '')
                QTest.mouseClick(self.view, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, point)
                self.assertEqual(preview.property('editingSide'), str(pill.key))
                preview.closeField()
                # Below the drawing the same page still scrolls normally.
                outside = QPoint(12, 365)
                QTest.mousePress(self.view, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, outside)
                for dy in (12, 30, 55, 80):
                    QTest.mouseMove(self.view, outside - QPoint(0, dy))
                    pump(12)
                QTest.mouseRelease(self.view, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier,
                                   outside - QPoint(0, 80))
                self.assertGreater(self.root.property('contentY'), 40)
                self.root.cancelFlick()

    def count(self):
        self.frames += 1

    def test_a_drag_projects_the_same_faces_again_and_a_pass_of_the_pointer_draws_nothing(self):
        for kind, scene in (('canopy', 'canopy_scene'), ('template', 'template_scene')):
            with self.subTest(kind=kind):
                rebuilt = Counted(self, dialogs_preview, scene)
                painted = Counted(self, dialogs_preview.DialogPreview, 'paint')
                framed = Counted(self, dialogs_preview.DialogPreview, '_render_image')
                self.backend.open(kind)
                pump(300)
                self.assertTrue(self.drawing.property('source'), 'the preview shows a frame')
                # the pointer over the middle of the drawing, where there is no measure: nothing to draw again
                centre = QPoint(260, 170)
                QTest.mouseMove(self.view, centre)
                pump(50)
                self.frames = 0
                for i in range(30):
                    QTest.mouseMove(self.view, centre + QPoint(i % 3, 0))
                    pump(5)
                self.assertEqual(self.frames, 0, f'{kind}: frames drawn while nothing changed')
                rebuilt.reset(), painted.reset(), framed.reset()
                self.frames = 0
                start = self.drawing.azimuth
                QTest.mousePress(self.view, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, centre)
                for i in range(1, 21):
                    QTest.mouseMove(self.view, centre + QPoint(4 * i, i))
                    pump(10)
                QTest.mouseRelease(self.view, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier,
                                   centre + QPoint(80, 20))
                pump(100)
                self.assertNotEqual(self.drawing.azimuth, start, f'{kind}: the drag turned the view')
                self.assertEqual(rebuilt.calls, 0, f'{kind}: the scene\'s faces made again by a drag')
                self.assertGreaterEqual(self.frames, 10, f'{kind}: the drawing follows the drag')
                self.assertLessEqual(self.frames, 21, f'{kind}: more than a frame a step')
                # a frame is its painting and little else (the PNG of before was three times the painting)
                self.assertLess(framed.spent, 2 * painted.spent,
                                f'{kind}: {1000 * framed.spent / framed.calls:.1f} ms a frame, '
                                f'{1000 * painted.spent / painted.calls:.1f} ms of it painting')


if __name__ == '__main__':
    unittest.main()
