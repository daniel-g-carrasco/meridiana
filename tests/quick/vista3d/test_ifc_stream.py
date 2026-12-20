"""Shared file, buffer and instance semantics for both read-only hosts."""
import hashlib
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import Mock, patch

import _setup
import numpy as np
from PySide6.QtCore import QPersistentModelIndex

from meridiana_ifc import stream
from meridiana_ifc.viewer_mesh import open_model
from meridiana_ifc_qt.layers import Federation
from meridiana_ifc_qt.pieces import ContextSlots

from .scene_pair import PAIR

setUpModule = _setup.keep_global_state


def repeated():
    # The same representation, distant from the world origin, with distinct owners.
    copies = []
    for i in range(1, 6):
        a, b, c, d = range(40*i, 40*i+4)
        copies.append(f"""#{a}=IFCCARTESIANPOINT(({800000+6*i}.,0.,90.));
#{b}=IFCAXIS2PLACEMENT3D(#{a},$,$);
#{c}=IFCLOCALPLACEMENT($,#{b});
#{d}=IFCBUILDINGELEMENTPROXY('{i:022d}',$,'Block',$,$,#{c},#14,$,.NOTDEFINED.);""")
    return PAIR[0].replace('ENDSEC;\nEND-ISO', '\n'.join(copies) + '\nENDSEC;\nEND-ISO')


class Streaming(unittest.TestCase):
    def setUp(self):
        _setup.qt_or_skip()
        self.slots = ContextSlots(None)
        self.host = Federation(self.slots)
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))

    def test_preview_keeps_one_index_per_prototype_and_exact_ray_ownership(self):
        path = self.root / "many.ifc"
        path.write_text(repeated(), encoding="ascii")
        ctx = Mock()
        previews = []

        def partial(key, data):
            if self.host.take(key, data):
                self.slots.show(self.host.visible())
                previews.append(QPersistentModelIndex(self.slots.index(0)))
                self.assertFalse(self.host.scene.layers)

        ctx.partial = partial
        with patch.object(stream, "MOTION_THRESHOLD", 10):
            model = open_model(*self.host.start(path), context=ctx)
        self.assertEqual(len(previews), 1)
        self.assertTrue(self.host.finish(model))
        self.slots.show(self.host.visible())
        self.assertTrue(previews[0].isValid())
        self.assertEqual(self.slots.rowCount(), 2)  # prototype and motion geometry
        self.assertEqual(len(model.pieces), 1)
        index = model.pieces[0][0]
        self.assertEqual((len(index.faces), len(index.ids)), (12, 6))
        for i, step in enumerate([16, 43, 83, 123, 163, 203]):
            ray = ([-15 + 6*i, 5, 0], [0, -1, 0])
            hit = self.host.scene.cast(*ray, 0, 10)
            self.assertEqual(hit["index"], step)
            np.testing.assert_allclose(hit["sourcePoint"], [800000 + 6*i, 0, 92])
            self.assertFalse(self.host.scene.cast(*ray, 0, 2))

        layer = self.host.scene.layers[0]
        reference = {"instance": layer.model.instance, "step": 16}
        bounds = self.host.scene.navigation_bounds
        self.assertEqual(bounds(reference), {"centre": [-15, 1, 0], "radius": 3})
        layer.hidden.add(16)
        self.assertEqual(bounds(reference), {})
        self.assertEqual(bounds()["centre"], [3, 1, 0])
        rows = self.host.render({})
        motion, = [r for r in rows if r["motion"]]
        self.assertTrue(motion["shown"])
        self.assertEqual(len(motion["geometry"].indexData()), 5 * 12 * 3 * 4)
        self.assertTrue(all(r["detailed"] for r in rows if not r["motion"]))
        self.assertFalse(self.host.scene.cast([-15, 5, 0], [0, -1, 0], 0, 10))
        layer.hidden.update(index.ids)
        self.assertFalse(any(r.get("shown", True) for r in self.host.render({})))
        layer.hidden.clear()
        self.host.render({})
        self.assertEqual(len(motion["geometry"].indexData()), 6 * 12 * 3 * 4)

    def test_visibility_keeps_existing_geometry_and_bounds(self):
        path = self.root / "many.ifc"
        path.write_text(repeated(), encoding="ascii")
        model = open_model(*self.host.start(path), context=Mock(partial=self.host.take))
        self.assertTrue(self.host.finish(model))
        self.slots.show(self.host.render({}))
        layer, = self.host.scene.layers
        original = self.slots._rows[0]
        with patch.object(ContextSlots, "_row", side_effect=AssertionError("static geometry rebuilt")):
            layer.hidden.update(map(int, model.catalogue["objects"]))
            self.slots.show(self.host.render({}), appearance_only=True)
            self.assertFalse(self.slots.shown())
            layer.hidden.clear()
            self.slots.show(self.host.render(selected={model.instance: set(map(int, model.catalogue["objects"]))}),
                            appearance_only=True)
            self.assertTrue(self.slots.shown())
            self.assertTrue(self.slots._rows[0]["selected"])
            self.assertIs(self.slots._rows[0]["sphere"], original["sphere"])
        # A partial selection creates new geometry even when styles are the only input change.
        self.slots.show(self.host.render(selected={model.instance: {16, 43}}), appearance_only=True)
        self.assertEqual(len([r for r in self.slots._rows if r["shown"]]), 2)

    def test_selected_instances_share_a_subset_and_hidden_ones_leave_its_bounds(self):
        path = self.root / "many.ifc"
        path.write_text(repeated(), encoding="ascii")
        model = open_model(*self.host.start(path), context=Mock(partial=self.host.take))
        self.assertTrue(self.host.finish(model))
        picked = {model.instance: {16, 43, 203}}

        def check(count, centre):
            rows = self.host.render(selected=picked)
            shown = [r for r in rows if r.get("shown", True)]
            selected, = [r for r in shown if r.get("selected")]
            self.assertEqual(selected["geometry"].translations.count, count)
            self.assertEqual(self.host.scene.navigation_bounds(selected=picked)["centre"], centre)

        check(3, [0, 1, 0])
        self.host.scene.layers[0].hidden.add(203)
        check(2, [-12, 1, 0])
        self.assertEqual(self.host.scene.navigation_bounds(selected={}), {})

    def test_mixed_clusters_exclude_hidden_extremes(self):
        for count in (13333, 13334):
            scan = Mock(elements=[Mock(id=i, lo=(i, 0, 0), hi=(i+1, 1, 1)) for i in range(count)])
            data = stream.motion_data(scan, np.zeros(3))
            vertices, faces = stream.boxes(data, {0})
            self.assertEqual(vertices[:, 0].min(), 1)
            self.assertLessEqual(len(faces), stream.BATCH)
            vertices, faces = stream.boxes(data, set(range(1, count)))
            self.assertEqual((vertices[:, 0].max(), len(faces)), (1, 12))
            with self.assertRaises(ValueError):
                stream.boxes((*data[:3], data[3][:-1]))

    def test_ray_prefilter_matches_exhaustive_hits(self):
        path = self.root / "copies.ifc"
        path.write_text(repeated(), encoding="ascii")
        layer = self.host.scene.add(open_model(path, context=Mock()))
        for hidden in (set(), {16, 43}):
            layer.hidden = hidden
            for x in (-30, -17, -15, -13, -9, 0, 15, 30):
                for far in (2, 10):
                    args = ([x, 5, 0], [0, -1, 0], 0, far)
                    with patch.object(layer, "intersecting", return_value=layer.model.pieces):
                        expected = self.host.scene.face(*args)
                    self.assertEqual(self.host.scene.face(*args), expected)

    def test_hidden_staging_does_not_commit_on_cancel(self):
        path = self.root / "parts.ifc"
        path.write_text(PAIR[0], encoding="ascii")
        ctx = Mock()

        def take(key, data):
            if self.host.take(key, data):
                self.slots.show(self.host.visible())
            else:
                self.host.stage(self.slots)

        ctx.partial = take
        with patch.object(stream, "BATCH", 1):
            open_model(*self.host.start(path), context=ctx)
            # One preview, eleven waiting, then a twelfth part.
            self.host.take("piece-extra", self.host.parts[-1])
            self.host.stage(self.slots)
        self.assertEqual(self.slots.rowCount(), 13)
        self.assertEqual(sum(row["shown"] for row in self.slots._rows), 1)
        self.assertTrue(self.host.discard())
        self.slots.retain(self.host.visible())
        self.assertFalse(self.slots.rowCount())

    def test_aborted_first_chunk_does_not_commit_a_layer(self):
        path = self.root / "sample.ifc"
        path.write_text(PAIR[0], encoding="ascii")
        ctx = Mock()
        def stop(key, data):
            if self.host.take(key, data):
                raise InterruptedError
        ctx.partial = stop
        with self.assertRaises(InterruptedError):
            open_model(*self.host.start(path), context=ctx)
        self.assertTrue(self.host.discard())
        self.assertFalse(self.host.visible())
        self.assertEqual(self.host.scene.bounds, [])

    def test_archive_uses_original_identity_and_clean_scratch(self):
        path = self.root / "sample.IFCZIP"
        with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
            z.writestr("../outside.IFC", PAIR[0])
        ctx = Mock()
        ctx.partial = self.host.take
        request = self.host.start(path)
        model = open_model(*request, context=ctx)
        self.assertTrue(self.host.finish(model))
        self.assertFalse(Path(request[2]).exists())
        self.assertEqual(model.catalogue["file"], path.name)
        self.assertEqual(model.catalogue["revision"], hashlib.sha256(path.read_bytes()).hexdigest())

    def test_dense_motion_batch_covers_outliers_without_joining_distant_sites(self):
        points = np.array([[x, 0, z] for z in (0, 1000) for x in range(13)] + [[2, 0, 1004]])
        scan = Mock(elements=[Mock(id=i, lo=p, hi=p+1) for i, p in enumerate(points)])
        with patch.object(stream, "BATCH", 48):
            vertices, faces = stream.boxes(stream.motion_data(scan, np.zeros(3)))
        self.assertLessEqual(len(faces), 48)
        grid = vertices.reshape(-1, 8, 3)
        low, high = grid.min(1), grid.max(1)
        self.assertLess(np.max(high[:, 1] - low[:, 1]), 10)
        for x, y, z in points:
            covers = (low <= [x, z, -y-1]).all(1) & (high >= [x+1, z+1, -y]).all(1)
            self.assertTrue(covers.any())

    def test_split_inside_one_product_preserves_faces_and_owner(self):
        path = self.root / "solid.ifc"
        path.write_text(PAIR[0], encoding="ascii")
        with patch.object(stream, "BATCH", 5):
            model = open_model(path, context=Mock())
        self.assertEqual([len(x[0].faces) for x in model.pieces], [5, 5, 2])
        self.host.scene.add(model)
        self.assertEqual(self.host.scene.pick([0, 3, 0], [0, -1, 0], 0, 10)[1], 16)
