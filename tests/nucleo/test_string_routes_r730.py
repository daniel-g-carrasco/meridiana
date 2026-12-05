"""R730: the strings in the 3D on an east-west roof. No leg of a string goes through a module (it climbs over the
ridge and the aisle instead, dashed); the + and - of the ends never sit on a line or a sign of another string, even
where the end of one string and the start of the next are on modules side by side; the legs between two modules of
one plane stay on their faces. Photographs of the same plant: tools/stringhe_3d_foto.py."""
import unittest

import numpy as np

from _fixtures import east_west_strings
from meridiana.app import jobs, scene_job
from meridiana.app.view import string_routes


class EastWest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.project = east_west_strings()
        cls.results, _keys, _laid = jobs.layout_of(cls.project)
        cls.routes, cls.faces = string_routes.routes(cls.project, cls.results)

    def test_no_leg_goes_through_a_module(self):
        self.assertGreaterEqual(len(self.routes), 8)
        self.assertEqual(string_routes.crossings(self.routes, self.faces), 0)

    def test_the_old_straight_legs_would_have(self):
        """The check sees what Daniel saw (22/11/2026): the straight leg from the east half to the west half."""
        straight = [string_routes.Route(legs=[[line[0], line[-1]] for line, jumped in zip(r.legs, r.jump, strict=True)
                                              if jumped], jump=[True] * sum(r.jump)) for r in self.routes]
        self.assertGreater(string_routes.crossings(straight, self.faces), 0)

    def test_a_jump_for_each_change_of_half_or_ridge_and_none_on_one_plane(self):
        runs = self.project.energy["strings"]["runs"]
        where = {(sfid, m.key): m for sfid, r in self.results.items() for m in r.modules}
        for run, route in zip(runs, self.routes, strict=True):
            mods = [where[tuple(k.split("/", 1))] for k in run["modules"]]
            changes = [(a.azimuth, a.rid) != (b.azimuth, b.rid) for a, b in zip(mods, mods[1:], strict=False)]
            self.assertEqual(route.jump, changes)

    def test_the_signs_keep_off_the_other_strings(self):
        measure = string_routes.clearance(self.routes)
        self.assertGreater(measure["sign"], 0.05, "a sign's edge at least 5 cm from another string's line or sign")
        self.assertEqual(measure["overlaps"], 0, "no two strings' lines on one another")

    def test_ends_side_by_side_are_in_the_plant(self):
        """The case of Daniel's picture: the end of a string next to the module where another string's jump lands."""
        runs = self.project.energy["strings"]["runs"]
        where = {(sfid, m.key): m for sfid, r in self.results.items() for m in r.modules}
        ends = [where[tuple(r["modules"][-1].split("/", 1))] for r in runs]
        others = [where[tuple(k.split("/", 1))] for r in runs for k in r["modules"]]
        near = min(np.hypot(e.centre[0] - o.centre[0], e.centre[1] - o.centre[1])
                   for i, e in enumerate(ends) for j, r in enumerate(runs) if j != i
                   for o in (where[tuple(k.split("/", 1))] for k in r["modules"]))
        self.assertTrue(others)
        side = max(string_routes._size(string_routes.plate(m)) for m in ends)
        self.assertLess(near, 1.2 * side, "modules of two strings side by side at an end")

    def test_the_job_gives_the_paths_the_signs_and_the_tints(self):
        made = scene_job.strings_of(self.project, self.results)
        runs = self.project.energy["strings"]["runs"]
        self.assertEqual(set(made["tints"]), {k for r in runs for k in r["modules"]})
        strings, _optimizers, marks = made["ribbons"]
        self.assertEqual(len(strings[0]), 24 * len(made["lines"]), "a tube of eight triangles for each piece")
        self.assertEqual(len(marks[0]), 24 * 3 * len(runs), "a + (two pieces) and a - (one) for each string")


class TurnedRoof(unittest.TestCase):
    """R771 (Daniel 27/11/2026, «i simboli + e - sul 3d sono storti»): on a roof not set on the north the + and the -
    lie along the sides of their module, not along the scene's east."""

    def test_the_signs_follow_the_sides_of_their_module(self):
        project = east_west_strings(turn=30.0)
        results, _keys, _laid = jobs.layout_of(project)
        routes, _faces = string_routes.routes(project, results)
        ends = [end for found in string_routes._place_signs(routes) for end in found]
        self.assertEqual(len(ends), 2 * len(routes))
        worst = 0.0
        for plate, at, plus in ends:
            c = plate.corners
            sides = []
            for a, b in ((c[0], c[1]), (c[0], c[3])):
                side = np.array([b[0] - a[0], b[1] - a[1], plate.z(*b) - plate.z(*a)])
                sides.append(side / np.linalg.norm(side))
            for start, stop in string_routes.sign(plate, at, plus):
                arm = (np.asarray(stop) - np.asarray(start)) / np.linalg.norm(np.asarray(stop) - np.asarray(start))
                off = min(np.degrees(np.arccos(min(1.0, abs(float(arm @ side))))) for side in sides)
                worst = max(worst, off)
        self.assertLess(worst, 1.0, "the arms of the signs parallel to a side of their module")


if __name__ == "__main__":
    unittest.main()
