"""Known dimensions through the IFC reader, triangle index and the shared ruler."""
import math
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock

import _setup
from meridiana_ifc.ruler import Probe, reading
from meridiana_ifc.viewer_mesh import Scene, open_model
from meridiana_ifc_qt.ruler import SceneRuler

from .scene_pair import PAIR

setUpModule = _setup.keep_global_state


class IfcMeasures(unittest.TestCase):
    def test_solid_in_both_units_near_and_far(self):
        for factor in (1, 1000):
            for east in (0, 800000):
                with self.subTest(factor=factor, east=east), tempfile.TemporaryDirectory() as folder:
                    x, y, z = 4.123, 3.057, 2.013
                    body = PAIR[0].replace("4.,4.", f"{x*factor},{y*factor}")
                    body = body.replace("#11,2.", f"#11,{z*factor}")
                    body = body.replace("800000.0,0.0,90.0", f"{east*factor}.,0.,{90*factor}.")
                    if factor == 1000:
                        body = body.replace("$,.METRE.", ".MILLI.,.METRE.")
                    path = Path(folder) / "block.ifc"
                    path.write_text(body, encoding="ascii")
                    scene = Scene(ground=True)
                    scene.add(open_model(path, context=Mock()))
                    hits = []
                    for i, j in ((-1,-1), (1,-1), (1,1), (-1,1)):
                        hit = scene.face([i*x*.49, 5., -j*y*.49], [0., -1., 0.], 0., 10.)
                        corner = min((v for pair in hit["edges"] for v in pair),
                                     key=lambda v: math.dist(v, hit["point"]))
                        hits.append(dict(hit, point=corner, kind="vertex"))
                    tool = SceneRuler(scene)
                    for mode, count, value, unit in [
                        ("point", 1, [east-x/2, -y/2, 90+z], "m"),
                        ("elevation", 1, [90+z], "m"),
                        ("distance", 2, [x], "m"),
                        ("angle", 3, [90.], "°"),
                        ("area", 4, [x*y], "m²"),
                    ]:
                        tool.reset()
                        for h in hits[:count]:
                            tool.place(mode, h)
                        if mode == "area":
                            tool.place(mode, hits[0])
                        result = tool.rows[0]
                        self.assertEqual(result["unit"], unit)
                        self.assertTrue(result["reference"])
                        self.assertLessEqual(result["step"], .01 if mode == "angle" else .001)
                        self.assertLess(math.dist(result["values"], value), .001)
                    tool.back()
                    self.assertEqual(len(tool.draft), 3)
                    tool.finish()
                    self.assertAlmostEqual(tool.rows[0]["values"][0], x*y/2, places=4)
                    tool.reset()
                    tool.place("distance", hits[0])
                    tool.place("distance", hits[2])
                    self.assertLess(abs(tool.rows[0]["values"][0] - math.hypot(x, y)), .001)
                    tool.edit(0)
                    self.assertEqual(len(tool.draft), 1)
                    tool.cancel()
                    self.assertEqual(tool.editing, -1)
                    tool.edit(0)
                    tool.place("distance", hits[1])
                    self.assertLess(abs(tool.rows[0]["values"][0] - x), .001)
                    scene.remove(0)
                    tool.reset()
                    tool.place("point", hits[0])
                    self.assertFalse(tool.rows)

    def test_the_plan_bridge_accepts_the_section_target_in_project_axes(self):
        from PySide6.QtCore import QObject, Signal

        from meridiana.gui.backend.measure import MeasureBridge
        from meridiana.gui.backend.scene_measure import SceneMeasure

        class SceneHost(QObject):
            sceneChanged = Signal()

        bridge = MeasureBridge()
        project = SceneMeasure(SceneHost(), bridge)
        bridge.tool.click(Probe((0., 0., 0.)))
        project.ifcAim(True, [3, 10, -4], [0, -1, 0], 0,
                       dict(point=[3, 12, -4], normal=[0, 1, 0], kind="vertex"))
        bridge.tool.finish()
        record, = bridge.tool.measures
        self.assertEqual(record.points[-1].point, (3, 4, 12))
        self.assertAlmostEqual(record.spans()[0].length, 13)

    def test_inclined_concave_and_invalid_rings(self):
        def area(*points):
            return reading("area", [Probe(p) for p in points])
        a, b, c, d = (0,0,0), (3,0,4), (3,3,4), (0,3,0)
        self.assertAlmostEqual(reading("angle", [Probe(a), Probe(b), Probe(d)])["values"][0],
                               math.degrees(math.atan2(3, 5)))
        self.assertAlmostEqual(area(a, b, c, (1.5, 1, 2), d)["values"][0], 10)
        self.assertAlmostEqual(area(d, c, b, a)["values"][0], 15)
        self.assertIsNone(area(a, b, d, c))
        self.assertIsNone(area(a, b, c, (0, 3, 1)))
        self.assertIsNone(area(a, b, a))
        self.assertIsNone(reading("angle", [Probe(a), Probe(a), Probe(b)]))
