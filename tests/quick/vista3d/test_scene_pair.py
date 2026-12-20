"""Repeated STEP numbers must keep both the drawn buffers and the selected source."""
import tempfile
import unittest
from pathlib import Path

import _setup
import numpy as np
from PySide6.QtCore import QPersistentModelIndex

from meridiana.gui.backend.scene_context import IfcContext, prepared
from meridiana.gui.backend.scene_inspection import hit
from meridiana_ifc import build_mesh, inspection, open_ifc, scene
from meridiana_ifc_qt.pieces import ContextSlots

from .scene_pair import CUTS, PAIR, RAYS

setUpModule = _setup.keep_global_state


class FederatedScene(unittest.TestCase):
    def test_append_rays_and_clips(self):
        _setup.qt_or_skip()
        slots = ContextSlots(None)
        entries = []
        with tempfile.TemporaryDirectory() as folder:
            for i, body in enumerate(PAIR):
                path = Path(folder) / f"model{i}.ifc"
                path.write_text(body, encoding="ascii")
                scan = open_ifc(path, workers=1)
                mesh = build_mesh(scan)
                mesh["inspection"] = inspection.encode(scan)
                layer = IfcContext(slots)
                layer._centre, pieces, layer.info = prepared(mesh)
                for piece in pieces:
                    layer._piece(*piece)
                if i == 0:
                    origin = scene.render_origin(layer._centre, min(p[2][1] for p in layer._pieces))
                    np.testing.assert_allclose(origin, [800000, 0, 90])
                place = scene.placement(layer._centre, origin).tolist()
                entries += layer.placed(place, 0., str(i), path.name, str(i))
                slots.show(entries)
                if i == 0:
                    first = QPersistentModelIndex(slots.index(0))
        self.assertTrue(first.isValid(), "Resetting the first delegate loses its GPU buffers")
        self.assertEqual(slots.rowCount(), 2)
        self.assertEqual([e["colour"][3] for e in entries], [1., .5])
        for o, d, owner, point in RAYS:
            found = hit(entries, o, d, 0., 30., with_normal=True)
            if owner is None:
                self.assertFalse(found)
                continue
            self.assertEqual((found["token"][0], found["index"]), (str(owner), 16))
            np.testing.assert_allclose(found["point"], point, atol=1e-6)
        for index, axis, limit, owner, point in CUTS:
            o, d = RAYS[index][:2]
            found = hit(entries, o, d, (limit - o[axis]) / d[axis], 30.)
            self.assertEqual(found["token"][0], str(owner))
            np.testing.assert_allclose(found["point"], point, atol=1e-6)
