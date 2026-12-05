"""Where what is laid ends up, one rule for every gesture that lays modules (manual.landing; Daniel 28/11/2026, R765: «non
può crearsi automaticamente quando inserisco la fila di pannelli? ... se c'è già area di posa eredita quella presente
sotto? anche sugli altri comandi?»):

1. an area under the point: the modules join it and take its mounting and module, an empty one the defaults' (D1);
2. else an area drawn as modules on the same surface that the modules touch or stand beside (one pitch of its rows):
   it grows; two areas are never merged;
3. else a pitch or flat roof: a new area drawn as modules with the defaults;
4. else refused with the reason.

The row, the paste of modules and the area drawn as modules ask it; the area laid automatically, the paste and the
duplicate of a sub-field draw areas, not modules, and stay as they were.

    python -m unittest nucleo.test_posa_aree
"""
import unittest

import _setup  # noqa: F401
from _fixtures import modules_on_modules, modules_out
from _fixtures import layouts as lay

from meridiana.core.layout import manual
from meridiana.core.model import clipboard, model


def roof():
    """A flat roof 40 x 20 m with «A», a row drawn on it (an area drawn as modules, tilted rows), and «E», an empty area
    on a plane of its own at 3 degrees (an IFC placement area); a gable house at 8 degrees; east-west in the defaults."""
    p = model.Project(name="Aree")
    p.site = model.Site(lat=45.5226, lon=9.03, address="Rho")
    p.buildings.append(model.Building(id="b1", name="Tetto", footprint=[[0, 0], [40, 0], [40, 20], [0, 20]], height=8.0))
    p.buildings.append(model.Building(id="b2", name="Casa", footprint=[[0, 30], [12, 30], [12, 38], [0, 38]],
                                      height=6.0, roof=model.Roof(type="gable", tilt=8.0)))
    p.subfields.append(model.SubField(id="sE", name="E", ring=[[24, 4], [38, 4], [38, 16], [24, 16]], building="b1",
                                      pitch=0, params={"mounting": "coplanar"}, filled=False,
                                      support=model.SupportPlane(enabled=True, tilt=3.0, azimuth=0.0, z0=8.2, x0=31,
                                                                 y0=10)))
    sid = manual.draw_free(p, [2, 2], [10, 2])(p)
    next(s for s in p.subfields if s.id == sid).name = "A"
    p.layout_defaults = {"params": {"mounting": "east_west"}}
    return p, sid


def sub(p, sid):
    return next(s for s in p.subfields if s.id == sid)


def solid(test, p):
    r = lay(p)
    test.assertEqual([], modules_on_modules(p, r))
    for sf in p.subfields:
        test.assertEqual([], modules_out(p, sf, r.get(sf.id)), sf.id)
    return r


class Landing(unittest.TestCase):
    def test_the_four_answers(self):
        p, a = roof()
        self.assertEqual(manual.landing(p, [30, 10])[0].id, "sE")                  # 1. under the point
        self.assertEqual(manual.landing(p, [6, 5.5])[0].id, a)                     # 2. beside A, within a pitch
        sf, host, why = manual.landing(p, [16, 14])                               # 3. a free roof
        self.assertEqual((sf, host[0].id, why), (None, "b1", ""))
        self.assertIn("roof", manual.landing(p, [60, 5])[2])                      # 4. the ground: refused

    def test_two_areas_are_never_merged(self):
        p, a = roof()
        sid = manual.draw_free(p, [2, 7], [10, 7])(p)
        with self.assertRaises(ValueError) as caught:
            manual.row_landing(p, [7.5, 0.5], [7.5, 15.5])
        self.assertIn("not merged", str(caught.exception))
        self.assertNotEqual(sid, a)


class Row(unittest.TestCase):
    def test_beside_an_area_drawn_as_modules_it_grows_and_takes_its_mounting(self):
        p, a = roof()
        before = len(lay(p)[a].modules)
        target = manual.row_landing(p, [16, 3.5], [9.4, 3.5])
        self.assertEqual(target.id, a)
        manual.draw(p, a, [16, 3.5], [9.4, 3.5])(p)
        r = solid(self, p)
        self.assertGreater(len(r[a].modules), before)
        self.assertEqual(p.fill_params(sub(p, a)).mounting, "tilted_anchored")     # A's, not the defaults'
        self.assertEqual(len(p.subfields), 2)

    def test_out_of_an_area_of_its_own_outline_it_is_refused(self):
        p, _a = roof()
        with self.assertRaises(ValueError):                                         # starts in E, leaves it
            manual.draw(p, "sE", [34, 6], [42, 6])(p)
        with self.assertRaises(ValueError):                                         # starts outside, enters E
            manual.free_row(p, [18, 6], [28, 6])

    def test_across_two_pitches_it_is_refused(self):
        p, _a = roof()
        with self.assertRaises(ValueError):
            manual.free_row(p, [3, 32], [3, 37])


class Paste(unittest.TestCase):
    def clip(self, p, a):
        r = lay(p)
        return clipboard.take_modules(p, r, [(a, m.key) for m in r[a].modules[:2]]), r

    def test_on_a_free_roof_its_area_is_made_with_the_defaults(self):
        p, a = roof()
        clip, r = self.clip(p, a)
        made = clipboard.paste(p, clip, [16, 14], r)(p)
        sf = sub(p, made[0])
        self.assertTrue(sf.flush)
        self.assertEqual(p.fill_params(sf).mounting, "east_west")
        self.assertEqual(len(solid(self, p)[sf.id].modules), 4)                     # two pairs

    def test_into_an_empty_area_it_takes_the_defaults_as_a_row_does(self):
        p, a = roof()
        clip, r = self.clip(p, a)
        clipboard.paste(p, clip, [30, 10], r)(p)
        self.assertEqual(p.fill_params(sub(p, "sE")).mounting, "east_west")
        solid(self, p)

    def test_on_the_ground_it_says_why(self):
        p, a = roof()
        clip, r = self.clip(p, a)
        self.assertIn("roof", clipboard.refused(p, clip, [60, 5], r))


class DrawnAsModules(unittest.TestCase):
    def test_drawn_in_an_area_the_modules_go_into_it(self):
        p, _a = roof()
        manual.draw_area(p, "sE", [[26, 6], [34, 6], [34, 12], [26, 12]])(p)
        sf = sub(p, "sE")
        self.assertEqual((len(p.subfields), p.fill_params(sf).mounting, sf.manual), (2, "east_west", True))
        self.assertGreater(len(solid(self, p)["sE"].modules), 0)

    def test_drawn_out_of_the_area_the_part_outside_is_left(self):
        p, _a = roof()
        manual.draw_area(p, "sE", [[30, 6], [44, 6], [44, 12], [30, 12]])(p)       # half beyond E: E's part only
        solid(self, p)


if __name__ == "__main__":
    unittest.main()
