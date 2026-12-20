"""3D input and section views, independent of frame rate and device pixels."""
from itertools import product
from pathlib import Path
import tempfile
import unittest

import _setup
import numpy as np
from PySide6.QtCore import QObject

from meridiana.app.session import ProjectSession
from meridiana.core.model.model import Project
from meridiana.gui.backend.scene_host import SceneWindow
from ._fidelity_support import data, js


setUpModule = _setup.keep_global_state


class SceneNavigationTest(unittest.TestCase):
    def setUp(self):
        self.app = _setup.qt_or_skip()
        folder = self.enterContext(tempfile.TemporaryDirectory())
        host = SceneWindow(ProjectSession(Project(name="Camera")), Path(folder))
        self.addCleanup(host.close)
        self.host = host
        host.window.show()
        self.app.processEvents()
        self.view = host.view
        self.view.setProperty("reducedMotion", True)
        self.scene = self.view.findChild(QObject, "sceneView")
        self.nav = self.view.findChild(QObject, "sceneNavigation")
        js(self.view, "sectionBox.setContent([-7,-1,-3,9,4,7]); sectionBox.active=true")

    def test_reset_shortcut_is_not_taken_as_redo(self):
        from PySide6.QtCore import Qt
        from PySide6.QtTest import QTest

        js(self.view, "sectionBox.applyAngle(34)")
        self.assertTrue(data(self.view, "sectionBox.changed"))
        self.view.forceActiveFocus()
        QTest.keyClick(self.host.window, Qt.Key_Y, Qt.ControlModifier | Qt.ShiftModifier)
        self.assertFalse(data(self.view, "sectionBox.changed"))
        QTest.keyClick(self.host.window, Qt.Key_Z, Qt.ControlModifier)
        self.assertTrue(data(self.view, "sectionBox.changed"))
        QTest.keyClick(self.host.window, Qt.Key_Y, Qt.ControlModifier)
        self.assertFalse(data(self.view, "sectionBox.changed"))

    def test_top_of_an_unturned_box_has_north_up(self):
        js(self.view, "sectionBox.activeFace=4; lookAtSection()")
        self.assertLess(data(self.scene, "project([0,0,-1])[1]"), data(self.scene, "project([0,0,1])[1]"))

    def test_six_faces_rotated_and_aligned_fit_and_return(self):
        initial = data(self.scene, "pose")
        for operation in ("sectionBox.applyAngle(34)",
                          "sectionBox.alignSection({normal:[.3,.5,-.4],point:[1,2,3]})"):
            js(self.view, operation)
            frame = data(self.view, "sectionBox.frame")
            axes = np.array(frame["axes"])
            limits = data(self.view, "sectionBox.limits")
            for face in range(6):
                with self.subTest(operation=operation, face=face):
                    js(self.view, f"sectionBox.activeFace={face}; lookAtSection()")
                    self.assertTrue(data(self.scene, "pose.ortho"))
                    direction = data(self.scene, "rayAt(width/2,height/2)[1]")
                    inward = axes[face % 3] * (1 if face < 3 else -1)
                    error = np.degrees(np.arccos(np.clip(np.dot(direction, inward), -1, 1)))
                    self.assertLess(error, .01)
                    for corner in product(*zip(limits[:3], limits[3:], strict=True)):
                        point = (frame["origin"] + np.array(corner) @ axes).tolist()
                        x, y = data(self.scene, f"project({point})")
                        self.assertTrue(0 < x < self.scene.width() and 0 < y < self.scene.height())
                    js(self.view, "lookAtSection()")
                    self.assertEqual(data(self.scene, "pose"), initial)

    def test_speed_in_view_heights_and_fractional_wheel(self):
        for radius in (.01, 2, 10000):
            js(self.scene, f"radius={radius}; centre=[0,0,0]; frameScene(false)")
            initial = data(self.scene, "pose")
            distance = np.linalg.norm(initial["position"])
            for height, packets in ((480, 1), (1440, 60)):
                self.host.window.resize(1600, height)
                self.app.processEvents()
                js(self.nav, "orbitPoint=[0,0,0]")
                self.assertGreater(self.nav.height(), 0)
                before = data(self.view, "bearing")
                js(self.nav, f"for (let i=0;i<{packets};++i) actions([{{kind:'orbit',phase:'move',"
                             f"dx:height/8/{packets},dy:0}}])")
                self.assertAlmostEqual((data(self.view, "bearing") - before) % 360, 22.5)
            js(self.scene, "for (let i=0;i<12;++i) requested(zoomed(.08333333333333333,centre),false)")
            self.assertAlmostEqual(np.linalg.norm(data(self.scene, "pose.position"))/distance, .8)
            for steps in (-10000, 10000):
                js(self.scene, f"requested(zoomed({steps},centre),false)")
                d = np.linalg.norm(data(self.scene, "pose.position"))
                self.assertTrue(0 < d <= radius * 101)
