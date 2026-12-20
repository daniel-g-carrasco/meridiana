"""Saved views refer to the open revisions, never to an arbitrary path in JSON."""
import json
import math
import unittest
from types import SimpleNamespace

import numpy as np

from meridiana_ifc import views
from meridiana_ifc.viewer_mesh import Model, Scene


def scene(*sources):
    result = Scene()
    for source, revision, x in sources:
        data = dict(file=source, source=source, revision=revision, objects={"16": {}})
        result.add(Model(source, data, [], np.array([x, 0, 90]), np.zeros(3), np.ones(3)))
    return result


class SavedViews(unittest.TestCase):
    def setUp(self):
        self.original = scene(("a", "1", 800000), ("b", "2", 800004))
        self.original.layers[0].hidden.add(16)
        viewport = dict(camera=dict(position=[0, 1, 2], target=[0, 0, 0], rotation=[1, 0, 0, 0],
                                    fov=60, ortho=True),
                        section=dict(active=True, oriented=True, limits=[0, 0, 0, 2, 2, 2],
                                     frame=dict(origin=[1, 1, 1], axes=[[0, 1, 0], [-1, 0, 0], [0, 0, 1]])))
        self.saved = views.encode(self.original, viewport, self.original.layers[1].model.inspect(16)[0],
                                  SimpleNamespace(measures=[]))

    def test_reorder_and_rename_rebase_camera_and_box(self):
        reopened = scene(("b", "2", 800004), ("renamed", "1", 800000))
        state = views.decode(self.saved, reopened)
        self.assertEqual(state.selection, (reopened.layers[0], 16))
        self.assertEqual(state.visibility[0], (reopened.layers[1], {16}))
        self.assertEqual(state.viewport["camera"]["position"], [-4, 1, 2])
        self.assertEqual(state.viewport["section"]["frame"]["origin"], [-3, 1, 1])

    def test_missing_modified_and_ambiguous_sources(self):
        for other in (scene(("a", "1", 0)), scene(("a", "1", 0), ("b", "3", 4)),
                      scene(("x", "1", 0), ("y", "1", 4))):
            with self.assertRaises(views.Mismatch):
                views.decode(self.saved, other)
            self.assertFalse(any(layer.hidden for layer in other.layers))

    def test_bad_geometry_selection_and_measurements(self):
        for key, value in (("selection", [-1, 16]), ("selection", [0, 99]), ("origin", [0, 1, math.inf]),
                           ("measures", [{"mode": "area", "points": [], "kinds": []}]), ("format", "unknown")):
            raw = json.dumps({**json.loads(self.saved), key: value})
            with self.assertRaises(ValueError):
                views.decode(raw, self.original)
        bad = json.loads(self.saved)
        bad["section"]["frame"]["axes"][0] = [1, 0, 0]
        with self.assertRaises(ValueError):
            views.decode(json.dumps(bad), self.original)
