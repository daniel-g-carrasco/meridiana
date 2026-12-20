"""Local axes, real IFC edges and one history entry per completed edit."""
import math
import unittest
from pathlib import Path

import _setup
import numpy as np
from PySide6.QtCore import QUrl
from PySide6.QtQml import QQmlComponent, QQmlEngine, QQmlExpression

from meridiana_ifc import inspection, scene, stream

setUpModule = _setup.keep_global_state


class SectionPrecision(unittest.TestCase):
    def setUp(self):
        self.app = _setup.qt_or_skip()
        self.engine = QQmlEngine()
        path = Path(__file__).resolve().parents[3] / "src/meridiana/gui/qml/Scene3D/SectionBox.qml"
        self.component = QQmlComponent(self.engine, QUrl.fromLocalFile(str(path)))
        self.box = self.component.create()
        self.assertIsNotNone(self.box, self.component.errorString())
        self.run_js("setContent([-5,-2,1,7,9,13]); toggle()")

    def run_js(self, code):
        expr = QQmlExpression(self.engine.contextForObject(self.box), self.box, code)
        result = expr.evaluate()[0]
        self.assertFalse(expr.hasError(), expr.error().toString())
        return result.toVariant() if hasattr(result, "toVariant") else result

    def test_signed_wrap_free_and_snap(self):
        run = self.run_js
        run("startTool('rotate'); beginTurn(0,0,179); moveTurn(10,0,true,-179)")
        self.assertAlmostEqual(run("angle"), 2)
        run("moveTurn(20,0,true,179)")
        self.assertAlmostEqual(run("angle"), 0)
        run("moveTurn(30,0,true,166.5)")
        self.assertAlmostEqual(run("angle"), -12.5)
        run("cancelTool()")
        self.assertFalse(run("changed || undoAvailable"))
        run("beginTurn(0,0,0)")
        for n in range(1, 41):
            run(f"moveTurn({n*5},0,true,{(n*20+180)%360-180})")
        self.assertEqual(run("angle"), 800)
        run("cancelTool()")
        run("turnStep=15; beginTurn(0,0,0); moveTurn(10,0,false,12)")
        self.assertEqual(run("angle"), 15)
        run("moveTurn(20,0,false,24)")
        self.assertEqual(run("angle"), 30)
        run("moveTurn(21,0,true,24.5)")
        self.assertEqual(run("angle"), 24.5)
        run("moveTurn(30,0,false,30); endTurn()")
        np.testing.assert_allclose(run("frame.axes[0]"), [math.sqrt(3)/2, 0, -.5], atol=1e-10)
        run("undoBox()")
        self.assertFalse(run("changed || undoAvailable"))
        run("redoBox()")
        self.assertTrue(run("changed"))
        for step in (1, 5, 15):
            run(f"turnStep={step}; beginTurn(0,0,null); moveTurn(-30,0,false,null)")
            self.assertEqual(run("angle"), {1: -11, 5: -10, 15: -15}[step])
            run("cancelTool()")

    def test_local_axes_after_two_turns(self):
        run = self.run_js
        centre = run("centre()")
        run("applyAngle(12.5); turnAxis=0; applyAngle(-12.5)")
        angle = math.radians(12.5)
        c, s = math.cos(angle), math.sin(angle)
        expected = [[c, 0, -s], [-s*s, c, -c*s], [s*c, s, c*c]]
        np.testing.assert_allclose(run("frame.axes"), expected, atol=1e-10)
        run("turnAxis=1; applyAngle(90)")
        np.testing.assert_allclose(run("frame.axes[0]"), -np.array(expected[1]), atol=1e-10)
        np.testing.assert_allclose(run("centre()"), centre, atol=1e-8)
        run("undoBox(); applyAngle(1)")
        self.assertFalse(run("redoAvailable"))

    def test_drag_reset_cancel_and_history(self):
        run = self.run_js
        start = run("snapshot()")
        drag = "beginDrag(3,faceCentre(3),[[7,4,0],[0,0,1]]); moveDrag([[4,4,0],[0,0,1]])"
        run(drag + "; moveDrag([[3,4,0],[0,0,1]]); endDrag()")
        self.assertEqual(run("limits[3]"), 3)
        run("applyAngle(20)")
        before = run("snapshot()")
        run("command('section_reset'); undoBox()")
        self.assertEqual(run("snapshot()"), before)
        run("undoBox(); undoBox()")
        self.assertEqual(run("snapshot()"), start)
        run(drag + "; cancelTool(); redoBox(); redoBox()")
        self.assertEqual(run("snapshot()"), before)

    def test_edge_projection_side_flip_and_degenerate_cases(self):
        run = self.run_js
        run("edgeMode=true; side=0; startTool('align')")
        for target in ("null", "{edge:[[0,0,0],[0,1,0]]}", "{edge:[[0,0,0],[0,0,0]]}"):
            run(f"alignSection({target})")
            self.assertTrue(run("tool==='align' && !changed && !undoAvailable"))
        line = "{edge:[[0,0,0],[-1,4,0.414213562373095]]}"
        run(f"alignSection({line})")
        self.assertAlmostEqual(run("frame.axes[0][2]"), -math.sin(math.pi/8))
        run(f"undoBox(); inverted=true; alignSection({line})")
        self.assertAlmostEqual(run("frame.axes[0][2]"), math.sin(math.pi/8))
        run(f"undoBox(); inverted=false; side=1; alignSection({line})")
        self.assertAlmostEqual(abs(run("frame.axes[2][2]")), math.sin(math.pi/8))
        np.testing.assert_allclose(run("centre()"), [1, 3.5, 7], atol=1e-10)

    def test_sloping_face_and_placement(self):
        run = self.run_js
        face = "{normal:[.6,.8,0],point:[1,6,2]}"
        run(f"placeFace=false; alignSection({face})")
        np.testing.assert_allclose(run("centre()"), [1, 3.5, 7], atol=1e-10)
        np.testing.assert_allclose(run("frame.axes[1]"), [.6, .8, 0], atol=1e-10)
        run(f"undoBox(); placeFace=true; alignSection({face})")
        offset = np.subtract(run("faceCentre(4)"), [1, 6, 2])
        self.assertAlmostEqual(offset @ [.6, .8, 0], 0.)
        run("undoBox(); side=2; alignSection({normal:[0,-1,0],point:[1,3,7]})")
        np.testing.assert_allclose(run("frame.axes[1]"), [0,-1,0], atol=1e-10)
        run("undoBox(); alignSection({normal:[0,0,0],point:[0,0,0]})")
        self.assertFalse(run("changed"))
        run("alignSection({normal:[1e-8,1,0],point:[1,3,7]})")
        self.assertAlmostEqual(run("frame.axes[1][0]"), 1e-8, places=10)


class RealEdges(unittest.TestCase):
    def test_split_coplanar_diagonal_translated_instance_and_occlusion(self):
        v = np.array([[0, 0, 0], [1, 0, 0], [1, 0, 1], [0, 0, 1]], float)
        entries = []
        for face in ([0, 1, 2], [2, 3, 0]):
            index = inspection.PieceIndex(v, np.array([face]), np.array([[1, 0, 1]]))
            copies = stream.Instances(index, np.array([4, 5]), np.array([[0, 0, 0], [0, 2, 0]]))
            entries.append(dict(index=copies, turn=0, position=[2, 0, 0], centre=np.zeros(3),
                                token=["model", "one"], name="layer"))
        for near, owner, y in ((0., 5, 2), (2., 4, 0)):
            face = scene.hit(entries, [2.4, 3, .2], [0, -1, 0], near, 5, with_normal=True)
            self.assertEqual(face["index"], owner)
            self.assertEqual(len(face["edges"]), 2)
            for a, b in face["edges"]:
                self.assertEqual(a[1], y)
                self.assertAlmostEqual(math.dist(a, b), 1)


class SectionPanel(unittest.TestCase):
    def test_empty_error_label_cannot_steal_the_placement_click(self):
        import tempfile

        from PySide6.QtCore import QEvent
        from quick.gestures import click, item, point, pump
        from meridiana.app.session import ProjectSession
        from meridiana.core.model.model import Project
        from meridiana.gui.backend.scene_host import SceneWindow
        from ._fidelity_support import data, js

        app = _setup.qt_or_skip()
        folder = self.enterContext(tempfile.TemporaryDirectory())
        host = SceneWindow(ProjectSession(Project()), Path(folder), width=1240, height=880)
        try:
            host.window.show()
            pump(250)
            js(host.view, "sectionBox.setContent([-1,-1,-1,1,1,1]); sectionBox.toggle(); "
                          "sectionBox.placeFace=false; startSectionTool('align')")
            pump(100)
            click(app, host.window, point(item(host.window, 'atPoint')))
            pump(40)
            self.assertTrue(data(host.view, "sectionBox.placeFace && sectionTool === 'align'"))
        finally:
            host.close()
            app.sendPostedEvents(None, QEvent.Type.DeferredDelete)
