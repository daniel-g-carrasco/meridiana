"""R810: an IFC file placed on the plan and returned to its own axes by the default DXF export."""

from pathlib import Path
import tempfile
import unittest

import _setup  # noqa: F401
from _fixtures import exported, generated
from shapely import STRtree
from shapely.geometry import Polygon

from meridiana.app.exchange import dxf_export, ifc_import, ifc_read
from meridiana.core.model import model


def campus(folder):
    """Keep the original geometry as an independent reference for the drawing in IFC coordinates."""
    import ifcopenshell
    import ifcopenshell.api

    source = generated(40, 1, 3)
    source.subfields.clear()
    for i, body in enumerate(source.buildings):
        kind = ("flat", "mono", "gable", "hip")[i % 4]
        if kind != "flat":
            body.roof = model.Roof(type=kind, tilt=15.0)
    for i, obstacle in enumerate(source.exclusions):
        obstacle.kind = ("plant", "chimney", "vent")[i % 3]
        obstacle.height = 1.0 + i % 3
    path, _, _ = exported(source, folder, "campus.ifc", map_conversion=False)
    file = ifcopenshell.open(str(path))
    ifcopenshell.api.run("georeference.edit_true_north", file, true_north=30.0)
    turned = folder / "campus-north.ifc"
    file.write(str(turned))
    return source, turned


@unittest.skipUnless(ifc_read.available(), "ifcopenshell is not installed")
@unittest.skipUnless(dxf_export.available(), "ezdxf is not installed")
class ImportedCampus(unittest.TestCase):
    def assert_outlines(self, space, layer, rings, tolerance):
        # The reader may change the first vertex, winding and order of bodies.
        expected = [Polygon(ring) for ring in rings]
        index = STRtree(expected)
        drawn = space.query(f'LWPOLYLINE[layer=="{layer}"]')
        self.assertEqual(len(drawn), len(expected), layer)
        matched = set()
        for entity in drawn:
            self.assertTrue(entity.closed)
            poly = Polygon(entity.get_points("xy"))
            self.assertTrue(poly.is_valid)
            i = int(index.nearest(poly.centroid))
            self.assertNotIn(i, matched)
            matched.add(i)
            self.assertLess(poly.boundary.hausdorff_distance(expected[i].boundary), tolerance, (layer, i))

    def test_import_then_export_in_plan_and_ifc_coordinates(self):
        import ezdxf

        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            source, path = campus(folder)
            found = ifc_read.read(path)
            self.assertAlmostEqual(found["true_north"], 30.0)
            project = model.Project(name="Campus")
            plan = ifc_import.plan(found, project, how="origin", at=(330, -170), source_name=path.name)
            ifc_import.apply(project, plan)
            self.assertEqual(len(project.buildings), len(source.buildings))
            self.assertEqual(len(project.exclusions), len(source.exclusions))
            a, b = project.buildings[0].footprint[:2]
            self.assertGreater(min(abs(a[0] - b[0]), abs(a[1] - b[1])), 1.0)

            for frame in ("local", "imported"):
                with self.subTest(frame=frame):
                    target = folder / f"{frame}.dxf"
                    dxf_export.export_project(project, target, frame=frame)
                    doc = ezdxf.readfile(target)
                    audit = doc.audit()
                    self.assertFalse(audit.errors)
                    self.assertFalse(audit.fixes)
                    self.assertEqual(doc.units, ezdxf.units.M)
                    space = doc.modelspace()
                    if frame == "local":
                        self.assert_outlines(space, "FV-EDIFICI", (b.footprint for b in project.buildings), 1e-7)
                        self.assert_outlines(space, "FV-OSTACOLI", (e.ring for e in project.exclusions), 1e-7)
                    else:
                        # Placement rounds both axes to millimetres. Compare to the reader's world
                        # coordinates before placement, independently of the DXF frame calculation.
                        rounding = 0.0005 * 2**0.5 + 1e-9
                        self.assert_outlines(
                            space, "FV-EDIFICI", (b["footprint"] for b in found["buildings"]), rounding
                        )
                        self.assert_outlines(space, "FV-OSTACOLI", (e["ring"] for e in found["obstacles"]), rounding)
                        # Also check the original solids. The reader closes narrow gaps between roof
                        # faces by buffering and simplifying their union, slightly rounding corners.
                        self.assert_outlines(space, "FV-EDIFICI", (b.footprint for b in source.buildings), 0.002)
                        self.assert_outlines(space, "FV-OSTACOLI", (e.ring for e in source.exclusions), rounding)
                    pitches = [e for e in space.query('LWPOLYLINE[layer=="FV-FALDE"]') if e.closed]
                    self.assertEqual(
                        len(pitches), sum(len(b.pitches()) for b in source.buildings if b.roof.type != "flat")
                    )
