"""R778 (Daniel 28/11/2026): in the plan a pitch's slope arrow stays on its pitch and says how long it is, so the
plan leaves it out where it would be too short to read (plan_levels.SLOPE_ARROW)."""
import unittest

from PySide6.QtCore import QUrl
from PySide6.QtQml import QQmlComponent
from PySide6.QtQuick import QQuickItem
from shapely.geometry import Point, Polygon

from quick.pianta import test_window as window_tests
from meridiana.app.view import plan_levels
from meridiana.core.model import model
from meridiana.gui.backend import plan_scene

setUpModule = window_tests.setUpModule

SMALL_TRIANGLE = [(0.0, 0.0), (1.2, 0.0), (0.3, 0.9)]
THIN_TRIANGLE = [(0.0, 0.0), (6.0, 0.0), (0.0, 0.8)]
L_SHAPE = [(0.0, 0.0), (9.0, 0.0), (9.0, 2.0), (2.0, 2.0), (2.0, 9.0), (0.0, 9.0)]
C_SHAPE = [(0.0, 0.0), (6.0, 0.0), (6.0, 1.5), (1.5, 1.5), (1.5, 4.5), (6.0, 4.5), (6.0, 6.0), (0.0, 6.0)]


class PlanSceneTest(unittest.TestCase):
    """The plan draws the arrow the rule gives, and says how long it is so the plan can leave it out from far."""

    def slopes(self, footprint, tilt=20.0, eave_side=0):
        project = model.Project()
        project.buildings.append(model.Building(id="b1", name="B", footprint=[list(p) for p in footprint],
                                                roof=model.Roof(type="mono", eave_side=eave_side, tilt=tilt)))
        return [o for o in plan_scene.scene_of(project, {})["objects"] if o["kind"] == "slope"]

    def test_the_arrow_of_a_small_or_concave_pitch_stays_on_it(self):
        for footprint in (SMALL_TRIANGLE, THIN_TRIANGLE, L_SHAPE, C_SHAPE):
            for side in range(len(footprint)):
                with self.subTest(footprint=footprint, side=side):
                    drawn = self.slopes(footprint, eave_side=side)
                    self.assertTrue(drawn)
                    poly = Polygon(footprint)
                    for item in drawn:
                        for x, y in item["points"]:
                            self.assertTrue(poly.contains(Point(x, -y)), (x, -y))
                        self.assertGreater(item["span"], 0.0)

    def test_a_flat_roof_has_no_arrow(self):
        self.assertEqual(self.slopes(L_SHAPE, tilt=0.0), [])



class SpanShownTest(unittest.TestCase):
    """The plan's layer leaves out an arrow shorter on screen than plan_levels.SLOPE_ARROW; nearer, it comes back."""
    setUp = window_tests.WindowTest.setUp
    tearDown = window_tests.WindowTest.tearDown

    def test_an_arrow_too_short_on_screen_is_not_drawn_and_comes_back_nearer(self):
        component = QQmlComponent(self.engine)
        component.setData(b'''import QtQuick
import Meridiana.Plan
Item {
    transformOrigin: Item.TopLeft
    PolygonLayer {
        objectName: "spans"
        objects: [{kind:"slope", points:[Qt.point(1,1),Qt.point(2,1)], stroke:"red", fill:"transparent",
                   closed:false, width:1, span:1.0},
                  {kind:"slope", points:[Qt.point(1,2),Qt.point(1.1,2)], stroke:"red", fill:"transparent",
                   closed:false, width:1, span:0.1},
                  {kind:"building", points:[Qt.point(0,0),Qt.point(3,0),Qt.point(3,3)], stroke:"red",
                   fill:"transparent", closed:true, width:1}]
    }
}''', QUrl())
        holder = component.create()
        self.assertIsNotNone(holder, component.errors())
        holder.setParentItem(self.plan)
        layer = holder.findChild(QQuickItem, "spans")
        layer.setProperty("spanPixels", plan_levels.SLOPE_ARROW)

        def shown():
            shapes = [c for c in layer.childItems() if c.metaObject().className().startswith("QQuickShape")]
            self.assertEqual(len(shapes), 3)
            return [s.isVisible() for s in shapes]

        holder.setProperty("scale", 1.2 * plan_levels.SLOPE_ARROW)        # 1 m is 29 px, 0.1 m is 3 px
        self.assertEqual(shown(), [True, False, True])
        holder.setProperty("scale", 0.5 * plan_levels.SLOPE_ARROW)        # far: neither arrow, the outline stays
        self.assertEqual(shown(), [False, False, True])
        holder.setProperty("scale", 12 * plan_levels.SLOPE_ARROW)         # near: both
        self.assertEqual(shown(), [True, True, True])
        holder.deleteLater()


if __name__ == "__main__":
    unittest.main()
