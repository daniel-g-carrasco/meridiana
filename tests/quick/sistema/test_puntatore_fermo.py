"""Daniel 18/12/2026, app-template docs/22 «Puntatore fermo»: after a click, the wheel or a flight of the camera, what the
pointer lights and its shape are those of what lies under it, also when it does not move. Qt Quick gives the areas
their enter, exit and shape at every frame, never a move to a pointer that stays: what Meridiana finds from the
pointer's coordinates is read again from its point. One case for each such place: the cube of the 3D view, the corners
and the handle of the 3D view, the pivot shown under the pointer, the plan (its corner and the tool's point) and the
chart's reading. Qt events sent to the test windows only, never the system pointer.

    python -m unittest quick.sistema.test_puntatore_fermo
"""
import tempfile
import unittest
from pathlib import Path

from PySide6.QtCore import QCoreApplication, QEvent, QObject, QPoint, QPointF, Qt, QUrl
from PySide6.QtGui import QMouseEvent, QWheelEvent
from PySide6.QtQml import QQmlApplicationEngine
from PySide6.QtQuick import QQuickView
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication

import _setup
from meridiana import i18n
from meridiana.core.model import model
from quick.gestures import pump
from quick.pianta import test_edit_window as edit
from quick.vista3d._fidelity_support import data, js

ROOT = Path(__file__).resolve().parents[3]
QML = ROOT / "src/meridiana/gui/qml"
APP = QApplication.instance() or QApplication([])
setUpModule = _setup.keep_global_state
HAND, ARROW = Qt.CursorShape.PointingHandCursor, Qt.CursorShape.ArrowCursor
REST = 450          # past the 3D camera's rest (180 ms) and the pause before what is under the pointer is looked for


def move(window, pos, modifiers=Qt.KeyboardModifier.NoModifier):
    pos = QPointF(pos)
    APP.sendEvent(window, QMouseEvent(QEvent.Type.MouseMove, pos, pos, QPointF(window.mapToGlobal(pos.toPoint())),
                                      Qt.MouseButton.NoButton, Qt.MouseButton.NoButton, modifiers))


def wheel(window, pos, notches=1):
    pos = QPointF(pos)
    APP.sendEvent(window, QWheelEvent(pos, QPointF(window.mapToGlobal(pos.toPoint())), QPoint(), QPoint(0, 120 * notches),
                                      Qt.MouseButton.NoButton, Qt.KeyboardModifier.NoModifier,
                                      Qt.ScrollPhase.NoScrollPhase, False))


class CubeTest(unittest.TestCase):
    def setUp(self):
        from meridiana.gui.backend.controls import install_controls
        self.view = QQuickView()
        self.view.engine().addImportPath(str(QML))
        self.theme = install_controls(self.view.engine())
        self.view.setSource(QUrl.fromLocalFile(str(QML / "Meridiana/View3D/ViewCube.qml")))
        self.assertEqual(self.view.status(), QQuickView.Status.Ready, str(self.view.errors()))
        self.view.show()
        self.assertTrue(QTest.qWaitForWindowExposed(self.view))
        self.cube = self.view.rootObject()

    def tearDown(self):
        self.view.close()
        self.view.deleteLater()
        APP.processEvents()

    def hits(self, bearing, elevation, points):
        self.cube.setProperty("bearing", bearing)
        self.cube.setProperty("elevation", elevation)
        return [js(self.cube, f"hit({x},{y})") for x, y in points]

    def test_the_part_under_a_still_pointer_follows_the_cube_as_it_turns(self):
        """The camera turns (a click on a face, an orbit, a flight): the part lit and the hand are the ones now under
        the pointer, or none and the arrow where the cube has gone from under it."""
        grid = [(x, y) for x in range(4, 74, 3) for y in range(4, 74, 3)]
        before, after = self.hits(30, -35, grid), self.hits(120, -85, grid)
        other = next(p for p, a, b in zip(grid, before, after, strict=True) if a and b and a != b)
        gone = next(p for p, a, b in zip(grid, before, after, strict=True) if a and not b)
        for point, wanted, shape in ((other, after[grid.index(other)], HAND), (gone, "", ARROW)):
            with self.subTest(point=point):
                self.hits(30, -35, [])
                move(self.view, QPoint(*point))
                pump(40)
                self.assertEqual(self.cube.property("hoverTarget"), before[grid.index(point)])
                self.assertEqual(self.view.cursor().shape(), HAND)
                self.hits(120, -85, [])
                pump(60)
                self.assertEqual(self.cube.property("hoverTarget"), wanted)
                self.assertEqual(self.view.cursor().shape(), shape)


class SceneTest(unittest.TestCase):
    """The whole window with its 3D view, as test_integration's."""

    @classmethod
    def setUpClass(cls):
        from meridiana.gui.application import create_app
        create_app()

    def setUp(self):
        from meridiana.gui.application import QuickWindow
        from quick.vista3d._fidelity_support import settle
        self.tmp = tempfile.TemporaryDirectory()
        p = model.Project()
        p.buildings = [model.Building('b1', 'Shed', [[0, 0], [40, 0], [40, 20], [0, 20]], height=9.5)]
        self.host = QuickWindow(p, Path(self.tmp.name), real_views=True)
        _setup.show_fixture(self.host.window)
        settle(APP, .1)
        self.window = self.host.window
        self.view = self.window.findChild(QObject, 'viewport3d')
        self.view.setProperty('reducedMotion', True)
        self.window.setProperty('viewMode', '3d')
        self.scene = self.host.scene
        self.assertTrue(_setup.wait_until(APP, lambda: len(self.scene.triangles[0]) and not self.scene.drawing))
        pump(400)

    def tearDown(self):
        warnings = self.host.warnings[:]
        self.host.close()
        QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)
        APP.processEvents()
        self.tmp.cleanup()
        self.assertFalse(warnings)

    def at(self, x, y):
        return self.view.mapToScene(QPointF(x, y))

    def zoom(self):
        """A flight of the camera with the pointer where it is: the toolbar's zoom, towards the view's middle."""
        self.host.parts.controllers['sceneControls'].zoom(1)
        pump(REST)

    def test_the_corner_and_the_handle_under_a_still_pointer_follow_the_camera(self):
        self.host.bridge.session.select('building', 'b1')
        self.host.plan.setTool('move')
        pump(400)
        self.assertTrue(self.view.property('cornersShown'))
        x, y = data(self.view, 'projectPoint(verticesData[0].point)')
        move(self.window, self.at(x, y))
        pump(60)
        self.assertEqual(self.view.property('hotCorner'), 0)
        self.zoom()
        wanted = js(self.view, f'vertexAt({x}, {y}, false)')
        self.assertNotEqual(wanted, 0, 'the zoom must take the corner from under the pointer')
        self.assertEqual(self.view.property('hotCorner'), wanted)

        grip = self.window.findChild(QObject, 'planeGrip')
        self.assertTrue(grip.isVisible())
        centre = grip.mapToItem(self.view, QPointF(grip.width() / 2, grip.height() / 2))
        move(self.window, self.at(centre.x(), centre.y()))
        pump(60)
        self.assertEqual(self.view.property('gizmoHot'), 'xy')
        self.host.parts.controllers['sceneControls'].zoom(-1)
        self.host.parts.controllers['sceneControls'].zoom(-1)
        pump(REST)
        # the view's own ids are seen from its input, not from the view
        wanted = js(self.window.findChild(QObject, 'sceneInput'), f'sceneCanvas.handleAt({centre.x()}, {centre.y()}, true)')
        self.assertNotEqual(wanted, 'xy', 'the zoom must take the handle from under the pointer')
        self.assertEqual(self.view.property('gizmoHot'), wanted)

    def test_the_pivot_shown_under_a_still_pointer_follows_the_camera(self):
        """AutoCAD's style shows the pivot with Shift held (its orbit is Shift and the middle button). Offscreen the
        3D view finds nothing under a point (View3D.pick needs a drawn scene, test_native.py): the navigation is given a
        surface that follows the camera, the plane its pinch zooms on."""
        navigation = self.window.findChild(QObject, 'sceneNavigation')
        js(navigation, 'navigation.pick = (x, y) => ({name: "roof", point: Cam.zoomPoint(navigation.pose, x, y,'
                       ' navigation.width, navigation.height, null)})')
        x, y = self.view.width() * .3, self.view.height() * .4
        move(self.window, self.at(x, y), Qt.KeyboardModifier.ShiftModifier)
        pump(60)
        first = data(self.view, 'hintPoint')
        self.assertIsNotNone(first)
        self.zoom()
        wanted = data(navigation, f'pivotAt(pick({x}, {y}))')
        self.assertGreater(sum(abs(a - b) for a, b in zip(wanted, first, strict=True)), .5,
                           'the zoom must bring another point under the pointer')
        for got, coordinate in zip(data(self.view, 'hintPoint'), wanted, strict=True):
            self.assertAlmostEqual(got, coordinate, places=6)

    def test_the_ring_under_a_still_pointer_stays_lit_when_the_camera_moves(self):
        """The section's Rotate: its rings keep their size on the screen round the box's centre. The camera zoomed on
        that centre leaves them where they were, and the ring under the pointer stays lit, with its hand."""
        controls = self.window.findChild(QObject, 'sectionControls')
        guide = self.window.findChild(QObject, 'sectionGuide')
        js(controls, 'box.toggle(); box.startTool("rotate")')
        pump(200)
        self.assertTrue(js(controls, 'box.active') and guide.isVisible())
        x, y = data(guide, 'rings[0][12]')
        move(self.window, guide.mapToScene(QPointF(x, y)))
        pump(60)
        lit = guide.property('hot')
        self.assertGreaterEqual(lit, 0)
        self.assertEqual(self.window.cursor().shape(), Qt.CursorShape.OpenHandCursor)
        navigation = self.window.findChild(QObject, 'sceneNavigation')
        js(navigation, 'applied(scene.zoomed(1, scene.sectionBox.centre()))')
        pump(120)
        wanted = js(guide, f'pick({x}, {y})')
        self.assertGreaterEqual(wanted, 0, 'the zoom on the centre must leave the ring under the pointer')
        self.assertEqual(guide.property('hot'), wanted)
        self.assertEqual(self.window.cursor().shape(), Qt.CursorShape.OpenHandCursor)


class PlanTest(unittest.TestCase):
    """The plan window of quick.pianta.test_edit_window."""
    setUp = edit.EditWindowTest.setUp
    tearDown = edit.EditWindowTest.tearDown
    screen = edit.EditWindowTest.screen

    @classmethod
    def setUpClass(cls):
        edit.setUpModule()

    def world(self, pos):
        p = self.layer.mapFromScene(QPointF(pos))
        return p.x(), -p.y()

    def test_the_corner_and_the_tools_point_follow_the_view_under_a_still_pointer(self):
        self.controller.editor.select('building', 'b1')
        APP.processEvents()
        corner = self.screen((40, 20))
        move(self.window, corner)
        pump(40)
        self.assertEqual(self.plan.property('hotVertex'), 2)
        # the wheel zooms on the pointer: the corner stays under it, and lit
        wheel(self.window, corner)
        pump(120)
        self.assertEqual(self.plan.property('hotVertex'), 2)

        self.controller.setTool('building')
        APP.processEvents()
        seen = []
        machine = self.controller.drawing
        original = machine.move
        machine.move = lambda point, *rest: (seen.append(tuple(point)), original(point, *rest))[1]
        self.addCleanup(lambda: setattr(machine, 'move', original))
        here = self.screen((10, 8))
        move(self.window, here)
        pump(40)
        self.assertTrue(seen)
        # a zoom on the middle of the view, the pointer where it is: the tool's point is where it stands now
        self.controller.viewCommand.emit('zoom_in')
        pump(120)
        x, y = self.world(here)
        self.assertGreater(abs(x - 10) + abs(y - 8), .5, 'the zoom must bring another point under the pointer')
        self.assertAlmostEqual(seen[-1][0], x, delta=.05)
        self.assertAlmostEqual(seen[-1][1], y, delta=.05)


class ChartTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from meridiana.gui.backend import charts_bridge
        i18n.setup("it")
        charts_bridge.register()

    def setUp(self):
        from meridiana.gui.backend import charts_data
        from meridiana.gui.backend.controls import install_controls
        self.engine = QQmlApplicationEngine()
        self.theme = install_controls(self.engine)
        self.engine.addImportPath(str(QML))
        series = charts_data.line(list(range(168)), [("load", [i % 24 + 2 for i in range(168)])], "kW", title="Week")
        self.engine.rootContext().setContextProperty("testData", series.to_dict())
        self.engine.loadData(b'''import QtQuick
import Meridiana.Charts
Window { width: 1000; height: 600; visible: true
 Chart { objectName: "chart"; anchors.fill: parent; chartData: testData }
}''', QUrl.fromLocalFile(str(QML / "test.qml")))
        self.window = self.engine.rootObjects()[0]
        self.chart = self.window.findChild(QObject, "chart")
        self.assertTrue(_setup.wait_until(APP, lambda: js(self.chart, '!!geometry'), 10))

    def tearDown(self):
        self.window.close()
        self.engine.deleteLater()
        APP.processEvents()

    def test_the_reading_under_a_still_pointer_follows_the_span(self):
        wheel(self.window, QPoint(420, 220), 4)
        pump(30)
        here = QPoint(300, 220)
        move(self.window, here)
        pump(30)
        zoomed = self.chart.property("hoverIndex")
        # a double click shows the whole span again, the pointer where it is: the reading is the one under it now
        QTest.mouseDClick(self.window, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, here)
        pump(30)
        after = self.chart.property("hoverIndex"), self.chart.property("readout")
        move(self.window, QPoint(500, 220))
        move(self.window, here)
        pump(30)
        wanted = self.chart.property("hoverIndex"), self.chart.property("readout")
        self.assertNotEqual(wanted[0], zoomed, 'the whole span must bring another point under the pointer')
        self.assertEqual(after, wanted)


if __name__ == '__main__':
    unittest.main()
