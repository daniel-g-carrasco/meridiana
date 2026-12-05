"""R766 (Daniel 28/11/2026, «a»): the automatic layout on an IFC placement area (a sub-field on a placement plane of its
own), turned or irregular, laid few modules (34 m²: 3 coplanar, 0 east-west pairs). Two causes, measured: a band of
0,5 m inside an area that is already where the modules go, and the grid of before R418 (the import wrote no alignment).
Now such an area has no band and the grid of the sub-fields drawn since R418, unless its panel sets them.

    python -m unittest nucleo.test_posa_aree_ifc
"""
import math
import unittest

import _setup  # noqa: F401
from shapely.geometry import Polygon

from meridiana.core.layout import layout
from meridiana.core.model import model


def area(ring, mounting):
    p = model.Project(name="Aree IFC")
    p.site = model.Site(lat=45.5226, lon=9.03, address="Rho")
    p.buildings.append(model.Building(id="b1", name="Tetto", footprint=[[-30, -30], [30, -30], [30, 30], [-30, 30]],
                                      height=8.0))
    sf = model.SubField(id="s1", name="tetto.ifc: #1", ring=ring, building="b1", pitch=0, params={"mounting": mounting},
                        filled=True, support=model.SupportPlane(enabled=True, tilt=0.86, azimuth=45.3, z0=8.1))
    p.subfields.append(sf)
    return p, sf


def turned(w, h, degrees):
    a = math.radians(degrees)
    return [[round(x * math.cos(a) - y * math.sin(a), 4), round(x * math.sin(a) + y * math.cos(a), 4)]
            for x, y in ((0, 0), (w, 0), (w, h), (0, h))]


CASES = {"rectangle 6 x 9 m turned 45°": turned(6, 9, 45),
         "pentagon as Daniel's largest area": [[-271.7, -238.6], [-270.9, -235.5], [-264.8, -237.1], [-269.4, -244.6],
                                               [-270.6, -243.5]],
         "L of 10 x 8 m turned 30°": [[round(x * math.cos(0.52) - y * math.sin(0.52), 3),
                                      round(x * math.sin(0.52) + y * math.cos(0.52), 3)]
                                     for x, y in ((0, 0), (10, 0), (10, 3.5), (4, 3.5), (4, 8), (0, 8))]}


class PlacementArea(unittest.TestCase):
    def test_east_west_pairs_fit_with_their_raised_edges_on_a_sloping_support(self):
        project, sf = area([(0, 0), (1, 3), (7, 1), (3, -6), (1, -5)], "east_west")
        sf.support.azimuth = 0
        sf.support.tilt = 3
        result = project.fill(sf)
        self.assertEqual(len(result.modules), 6)
        outline = Polygon(sf.ring).buffer(1e-6)
        for module in result.modules:
            with self.subTest(module=module.key):
                self.assertTrue(outline.covers(Polygon(module.corners)))

    def test_a_raised_edge_also_clears_an_opening_inside_the_area(self):
        project, sf = area([(0, 0), (12, 0), (12, 12), (0, 12)], "east_west")
        sf.support.azimuth = 0
        sf.support.tilt = 7
        opening = layout.Exclusion([(4.1, 3.8), (5.1, 3.8), (5.1, 4.8), (4.1, 4.8)], clearance=0)
        result = layout.compute(sf.ring, project.surface_of(sf), project.module_of(sf), project.fill_params(sf),
                                exclusions=[opening])
        self.assertGreater(len(result.modules), 0)
        room = Polygon(sf.ring, [opening.ring]).buffer(1e-6)
        self.assertTrue(all(room.covers(Polygon(m.corners)) for m in result.modules))

    def test_more_modules_on_turned_and_irregular_areas(self):
        for name, ring in CASES.items():
            for mounting in ("coplanar", "tilted_anchored", "east_west"):
                with self.subTest(case=name, mounting=mounting):
                    p, sf = area(ring, mounting)
                    now = len(p.fill(sf).modules)
                    sf.params.update(edge=0.5, alignment="legacy")          # as it laid before R766
                    before = len(p.fill(sf).modules)
                    self.assertGreaterEqual(now, before)
                    if mounting != "east_west" or name != "pentagon as Daniel's largest area":
                        self.assertGreater(now, 0)

    def test_what_its_panel_sets_is_kept(self):
        p, sf = area(CASES["rectangle 6 x 9 m turned 45°"], "coplanar")
        self.assertEqual((p.fill_params(sf).edge, p.fill_params(sf).alignment), (0.0, "aligned"))
        sf.params.update(edge=0.3, alignment="free")
        self.assertEqual((p.fill_params(sf).edge, p.fill_params(sf).alignment), (0.3, "free"))
        sf.support.enabled = False                                      # an area drawn on the roof: as before
        del sf.params["edge"]
        self.assertEqual(p.fill_params(sf).edge, 0.5)


if __name__ == "__main__":
    unittest.main()
