"""A clipped ray must find the next face and skip snaps on the removed face."""

import unittest

from meridiana.app.view.measure_tool import Wanted
from meridiana.app.view.scene_probe import SceneProbe


class SectionProbeTest(unittest.TestCase):
    def setUp(self):
        triangles = [[(-2, -2, z), (2, -2, z), (0, 2, z)] for z in (4, 0)]
        self.probe = SceneProbe([p for face in triangles for p in face])

    def test_two_faces_of_one_mesh(self):
        ray = ((0, 0, 8), (0, 0, -1), (0.05, 0.0), Wanted(frozenset(), False, ()))
        self.assertEqual(self.probe.probe(*ray).point, (0, -4, 0))
        bounds = ([-3, -3, -1], [3, 3, 1])
        self.assertEqual(self.probe.probe(*ray, section=bounds).point, (0, 0, 0))
        self.assertIsNone(self.probe.probe(*ray, section=([-3, -3, 1], [3, 3, 2])))

    def test_snap_uses_only_points_still_inside(self):
        ray = ((0, 2, 8), (0, 0, -1), (0.05, 0.0), Wanted(frozenset({'vertex'}), False, ()))
        self.assertEqual(self.probe.probe(*ray).point, (0, -4, 2))
        clipped = self.probe.probe(*ray, section=([-3, -3, -1], [3, 3, 1]))
        self.assertEqual(clipped.point, (0, 0, 2))
        self.assertTrue(clipped.exact)
