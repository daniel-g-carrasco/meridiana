"""R810: model space, including the independent planes of an IFC import."""

import io
import math
import unittest
from unittest.mock import patch

import _setup  # noqa: F401
from shapely.geometry import Polygon, box

from meridiana.app.exchange import dxf_export as dxf
from meridiana.core.geometry import roofs
from meridiana.core.model import canopies, model


def rectangle(x=0, y=0, w=12, h=8):
    return [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]


def facets(n):
    # Same representation as ifc_import: independent planes measured on a mesh.
    faces = []
    for i in range(n):
        a, b, c, d = rectangle(i / 10, 0, 0.1, 0.1)
        for ring in ([a, b, c], [c, d, a]):
            faces.append(dict(id=str(len(faces)), ring=ring, eave_side=0, eave=5.0, tilt=10.0))
    return model.Building(
        "b", "Mesh", rectangle(w=n / 10, h=0.1), 5.0, model.Roof(type="free", joined=False, free_pitches=faces)
    )


def drawing(project, frame=None, progress=None):
    w = dxf.Writer(project, {}, parts=("buildings", "obstacles"), progress=progress)
    if frame:
        w.frame = frame
    w.setup()
    w.ratio = 100
    return w


def layer(w, name):
    return [e for e in w.msp if e.dxf.layer == name]


def reopened(w):
    stream = io.StringIO()
    w.doc.write(stream)
    stream.seek(0)
    return w.ezdxf.read(stream)


@unittest.skipUnless(dxf.available(), "ezdxf is not installed")
class Architecture(unittest.TestCase):
    def test_one_flat_free_pitch_can_have_its_own_outline(self):
        ring = rectangle(1, 1, 6, 3)
        face = dict(id="f", ring=ring, eave_side=0, eave=5.0, tilt=0.0)
        body = model.Building("b", "B", rectangle(), 5.0, model.Roof(type="free", joined=False, free_pitches=[face]))
        w = drawing(model.Project(buildings=[body]))
        w.buildings()
        self.assertEqual(len(layer(w, "FV-FALDE")), 1)
        self.assertEqual(list(map(tuple, layer(w, "FV-FALDE")[0].get_points("xy"))), ring)

    def test_many_props_keep_plan_numbering_and_exclude_non_shading_objects(self):
        props = [model.Prop(str(i), ("conifer", "broadleaf", "walkway")[i % 3], at=[i * 12.0, 0]) for i in range(1500)]
        p = model.Project(props=props)
        w = drawing(p)
        w.obstacles()
        visible = [x for x in props if x.casts_shadow()]
        outlines = layer(w, "FV-OSTACOLI")
        self.assertEqual(len(outlines), len(visible))
        for i in (0, 1, 100, -1):
            self.assertIn(p.prop_label(visible[i]), "".join(t.value for t in outlines[i].get_xdata("MERIDIANA")))
            self.assertEqual(list(map(tuple, outlines[i].get_points("xy"))), visible[i].footprint())

    def test_hip_and_gable_have_the_plan_ridge_and_arrows(self):
        for kind, n in (("gable", 1), ("hip", 5)):
            body = model.Building("b", "B", rectangle(w=24, h=12), roof=model.Roof(type=kind, tilt=25))
            w = drawing(model.Project(buildings=[body]))
            w.buildings()
            ridges = layer(w, "FV-COLMI")
            self.assertEqual(len(ridges), n)
            self.assertEqual(
                list(map(tuple, ridges[0].get_points("xy"))), list(roofs.ridges(body.pitches(), body.height)[0])
            )
            arrows = [e for e in layer(w, "FV-FALDE") if not e.closed]
            self.assertEqual(len(arrows), 2 * len(body.pitches()))
            for i, pt in enumerate(body.pitches()):
                arrow = roofs.slope_arrow(pt.ring, pt.azimuth, 0.8, 0.4)
                for e, line in zip(arrows[2 * i : 2 * i + 2], arrow.lines, strict=True):
                    self.assertEqual(list(map(tuple, e.get_points("xy"))), line)

    def test_raised_equipment_and_metre_wide_plant(self):
        w = drawing(
            model.Project(
                exclusions=[
                    model.ExclusionItem("duct", rectangle(), height=4.5, base=1.5),
                    model.ExclusionItem("plant", rectangle(15, 0, 1, 1), height=2.2),
                ]
            )
        )
        w.obstacles()
        texts = [e.dxf.text.replace(",", ".") for e in layer(w, "FV-TESTI")]
        self.assertTrue(any("1.50" in t and "4.50" in t for t in texts))
        self.assertTrue(any("2.20" in t for t in texts))

    def test_scattered_models_and_tiny_ifc_bodies_remain_measurable(self):
        bodies = [
            model.Building(str(i), f"Model {i}", rectangle(i * 310, -i * 500), group=str(i // 8)) for i in range(160)
        ]
        bodies += [
            model.Building(str(-i - 1), "Small", [(i, 0), (i + 0.04, 0), (i, 0.05)], group="mesh") for i in range(500)
        ]
        for frame in (
            dxf.Frame(),
            dxf.Frame("utm", 0.03, (500000, 4900000)),
            dxf.Frame("imported", 1.2, (123456, -80000), 1000, "mm"),
        ):
            with self.subTest(frame=frame.key):
                w = drawing(model.Project(buildings=bodies), frame)
                w.buildings()
                for b, outline in zip(bodies, layer(w, "FV-EDIFICI"), strict=True):
                    self.assertTrue(outline.closed)
                    for q, xy in zip(b.footprint, outline.get_points("xy"), strict=True):
                        self.assertLess(math.dist(frame(*q), xy), 1e-6)
                names = [e.dxf.text for e in layer(w, "FV-TESTI")]
                self.assertEqual(sum(s.startswith("Model ") for s in names), 160)
                self.assertEqual(names.count("Small"), 0)

    def test_dense_mesh_has_no_unreadable_annotations_or_pairwise_overlays(self):
        from shapely.geometry.base import BaseGeometry

        n = 2048
        w = drawing(model.Project(buildings=[facets(n // 2)]))
        original = BaseGeometry.intersection
        calls = 0

        def counted(*args, **kwargs):
            nonlocal calls
            calls += 1
            self.assertLess(calls, n * 5)
            return original(*args, **kwargs)

        with patch.object(BaseGeometry, "intersection", counted):
            w.buildings()
        self.assertEqual(len(layer(w, "FV-FALDE")), n)
        self.assertFalse(layer(w, "FV-TESTI"))

    def test_cancel_during_one_roof_or_many_exclusions(self):
        def stop(fraction, message):
            if len(w.msp) > 1:
                raise dxf.Interrupted

        for method in ("buildings", "obstacles"):
            with self.subTest(method=method):
                p = model.Project(
                    buildings=[facets(70)],
                    exclusions=[model.ExclusionItem(str(i), rectangle(i, 0, 0.03, 0.04)) for i in range(300)],
                )
                w = drawing(p, progress=stop)
                with self.assertRaises(dxf.Interrupted):
                    getattr(w, method)()

    def test_no_fake_valley_on_a_mesh_seam_or_between_storeys(self):
        a, b, c, d = rectangle()
        for dz in (0, 3):
            pitches = [roofs.Pitch([a, b, c], 15, 0, 5, 0, 0), roofs.Pitch([a, c, d], 15, 0, 5 + dz, 0, 0)]
            body = model.Building("b", "B", rectangle())
            with patch.object(body, "pitches", return_value=pitches):
                w = drawing(model.Project(buildings=[body]))
                w.buildings()
            self.assertFalse(layer(w, "FV-COMPLUVI"))

    def test_real_hip_valley_and_partial_shared_side_in_both_windings(self):
        # z rises along the diagonal. The lower right triangle meets only its first half.
        for sign, target in ((1, "FV-COLMI"), (-1, "FV-COMPLUVI")):
            body = model.Building("b", "B", rectangle(w=10, h=10))
            pitches = [
                roofs.Pitch([(0, 0), (10, 10), (0, 10)], 20, 90 * sign, 10, 0, 0),
                roofs.Pitch([(0, 0), (5, 5), (5, 0)], 20, 0 if sign == 1 else 180, 10, 0, 0),
            ]
            with patch.object(body, "pitches", return_value=pitches):
                w = drawing(model.Project(buildings=[body]))
                w.buildings()
            lines = [e for e in layer(w, target) if all(x == y for x, y in e.get_points("xy"))]
            self.assertEqual(len(lines), 1)
            self.assertEqual(sorted(map(tuple, lines[0].get_points("xy"))), [(0, 0), (5, 5)])

    def test_level_text_fits_after_rotation_and_does_not_stack_across_layers(self):
        ring = rectangle(w=15, h=9)
        p = model.Project(
            buildings=[model.Building(str(i), "Body " + str(i), ring, parapet=0.5, base=1) for i in range(4)],
            exclusions=[model.ExclusionItem(str(i), ring, height=2.2) for i in range(4)],
        )
        w = drawing(p, dxf.Frame("imported", 0.87, (4200, 3200), 100, "cm"))
        w.buildings()
        w.obstacles()
        area = Polygon([w.frame(*q) for q in ring])
        boxes = []
        for e in layer(w, "FV-TESTI"):
            x, y, _ = e.dxf.align_point
            h = e.dxf.height
            d = h * len(e.dxf.text) * 0.37
            bounds = box(x - d, y - 0.7 * h, x + d, y + 0.7 * h)
            self.assertTrue(area.covers(bounds))
            self.assertFalse(any(bounds.intersects(b) for b in boxes))
            boxes.append(bounds)
        self.assertGreaterEqual(len(boxes), 3)

    def test_tiny_obstacle_and_long_name_keep_data_on_the_outline(self):
        name = "Città " * 70
        p = model.Project(
            buildings=[model.Building("b", name, rectangle())],
            exclusions=[model.ExclusionItem("e", rectangle(w=0.08, h=0.03), height=3.5, clearance=0.5, base=1.5)],
        )
        w = drawing(p)
        w.buildings()
        w.obstacles()
        self.assertEqual(len(layer(w, "FV-ESCLUSIONI")), 1)
        self.assertTrue(all(len(t.dxf.text) < 80 for t in layer(w, "FV-TESTI")))
        doc = reopened(w)
        audit = doc.audit()
        self.assertFalse(audit.errors)
        self.assertFalse(audit.fixes)
        for key, expected in (("FV-EDIFICI", name.strip()), ("FV-OSTACOLI", "3.50")):
            e = next(e for e in doc.modelspace() if e.dxf.layer == key)
            self.assertIn(expected, "".join(str(t.value) for t in e.get_xdata("MERIDIANA")).replace(",", "."))

    def test_repeated_canopies_share_structure_in_file_units(self):
        bodies = [
            model.Building(
                str(i), "Canopy", rectangle(50 * i), canopy=model.Canopy(), roof=model.Roof(type="mono", tilt=5)
            )
            for i in range(30)
        ]
        w = drawing(model.Project(buildings=bodies), dxf.Frame("imported", 0.4, (350, 240), 1000, "mm"))
        w.buildings()
        refs = layer(w, "FV-PENSILINE")
        self.assertEqual(len(refs), len(bodies))
        self.assertEqual(len({r.dxf.name for r in refs}), 1)
        for ref, b in zip(refs, bodies, strict=True):
            for e, item in zip(ref.virtual_entities(), canopies.structure(b), strict=True):
                for pt, got in zip(item["ring"], e.get_points("xy"), strict=True):
                    self.assertLess(math.dist(w.frame(*pt), got), 1e-5)
