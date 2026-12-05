"""The mounting of the laying (PIANO_POSA_R00, package P3; Daniel's decisions of 28/11/2026):

- D5: which mounting stands on which surface is one rule (model.mountings_for): tilted rows and east-west pairs on a
  pitch only up to the slope limit of the defaults (10° by default, Daniel's choice, not a threshold of a standard),
  the same for a new sub-field, the paste, a move onto another pitch and the panel;
- D1: a sub-field without modules (an IFC placement area) takes the mounting and the module of the defaults at its
  first drawing; one laid keeps its own, and the East-west tool in it is refused with the reason, nothing lost;
- D2: another mounting on a sub-field by hand keeps its outline and lays it again inside, the faces of east-west pairs
  truly East and West, the modules that stand where one stood keeping its key (its strings, its being taken out);
- east-west pairs are set aside whole (an obstacle under one half): half pairs come only from the designer's hand.

    python -m unittest nucleo.test_posa_metodo
"""
import unittest

import _setup  # noqa: F401
from _fixtures import laying_draw as draw, laying_project as project, layouts as lay
from _fixtures import modules_on_modules, modules_out

from meridiana.core.layout import layout, manual
from meridiana.core.model import clipboard, model, move


def sub(p, sfid):
    return next(s for s in p.subfields if s.id == sfid)


class SlopeLimit(unittest.TestCase):
    def test_one_rule_for_every_surface(self):
        self.assertEqual(model.mountings_for(None), model.ON_THE_GROUND)
        self.assertEqual(model.mountings_for(30.0), ("coplanar", "integrated"))
        self.assertIn("east_west", model.mountings_for(6.0))
        self.assertIn("east_west", model.mountings_for(10.0))
        self.assertNotIn("east_west", model.mountings_for(10.5))
        self.assertIn("east_west", model.mountings_for(10.5, limit=12.0))
        self.assertTrue(model.mounting_refused("east_west", 30.0))
        self.assertFalse(model.mounting_refused("coplanar", 30.0))
        self.assertTrue(model.mounting_refused("coplanar", None))

    def test_the_defaults_give_way_on_a_steep_pitch_and_not_on_a_gentle_one(self):
        for surface, expected in (("pitch30", "coplanar"), ("pitch6", "east_west")):
            with self.subTest(surface=surface):
                p = project(surface)
                sfid = draw(p, surface, "east_west", "modules")
                self.assertEqual(p.fill_params(sub(p, sfid)).mounting, expected)

    def test_the_limit_is_the_defaults_own(self):
        p = project("pitch30")
        self.assertEqual(model.slope_limit(p), model.SLOPE_LIMIT)
        p.layout_defaults = {"slope_limit": 35.0}
        self.assertEqual(model.slope_limit(p), 35.0)
        b = p.buildings[0]
        self.assertEqual(model.chosen_mounting("east_west", b, b.pitch_ref(0), 35.0), "east_west")

    def test_pasted_and_moved_onto_a_steep_pitch_it_becomes_coplanar(self):
        params = {"mounting": "east_west"}
        clipboard._fit_mounting(params, 30.0)
        self.assertEqual(params["mounting"], "coplanar")
        params = {"mounting": "east_west"}
        clipboard._fit_mounting(params, 6.0)
        self.assertEqual(params["mounting"], "east_west")
        p = project("pitch30")
        b = p.buildings[0]
        sf = model.SubField(id="s9", name="", ring=[[1, 9], [5, 9], [5, 12], [1, 12]], building=b.id,
                            pitch=b.pitch_ref(1), params={"mounting": "tilted_anchored"})
        move._lay_on_pitch(b, sf, 0, 10.0)
        self.assertEqual(sf.params["mounting"], "coplanar")


class FirstDrawing(unittest.TestCase):
    def placement_area(self):
        """A flat roof with an IFC placement area at 3° (an unfilled sub-field on its own plane, coplanar as the import
        makes it) and east-west chosen in the defaults."""
        p = project("flat")
        sf = model.SubField(id="s1", name="tetto.ifc: #123", ring=[[2, 2], [18, 2], [18, 14], [2, 14]], building="b1",
                            pitch=0, params={"mounting": "coplanar"}, filled=False,
                            support=model.SupportPlane(enabled=True, tilt=3.0, azimuth=0.0, z0=8.0, x0=10.0, y0=8.0))
        p.subfields.append(sf)
        p.layout_defaults = {"params": {"mounting": "east_west"}, "module": "big"}
        return p

    def test_a_placement_area_takes_the_mounting_and_the_module_chosen(self):
        p = self.placement_area()
        manual.draw(p, "s1", (4.0, 4.0), (12.0, 4.0))(p)
        sf = sub(p, "s1")
        self.assertEqual((p.fill_params(sf).mounting, sf.module), ("east_west", "big"))
        r = lay(p)["s1"]
        self.assertEqual(sorted({round(m.azimuth) for m in r.modules}), [0, 180])   # the pairs, both faces

    def test_a_laid_sub_field_keeps_its_own_and_the_east_west_tool_there_is_refused(self):
        p = project("pitch6")
        sfid = draw(p, "pitch6", "coplanar", "modules")
        before = len(lay(p)[sfid].modules)
        p.layout_defaults = {"params": {"mounting": "east_west"}}
        with self.assertRaises(ValueError) as caught:
            manual.draw(p, sfid, (1.0, 0.31), (5.0, 0.31), east_west=True)
        self.assertIn("convert it to east-west", str(caught.exception))
        self.assertEqual(len(lay(p)[sfid].modules), before)
        self.assertEqual(p.fill_params(sub(p, sfid)).mounting, "coplanar")

    def test_the_east_west_tool_on_a_steep_pitch_is_refused_with_the_reason(self):
        p = project("pitch30")
        with self.assertRaises(ValueError) as caught:
            manual.free_row(p, (2.0, 1.0), (10.0, 1.0), east_west=True)
        self.assertIn("30", str(caught.exception))


class Conversion(unittest.TestCase):
    def test_east_west_inside_the_outline_true_faces_counted_keys_kept(self):
        for surface, mounting, way in (("flat", "tilted_anchored", "modules"), ("flat", "coplanar", "hand"),
                                       ("pitch6", "coplanar", "modules")):
            with self.subTest(case=(surface, mounting, way)):
                p = project(surface)
                sfid = draw(p, surface, mounting, way)
                old = {m.key: m.centre for m in lay(p)[sfid].modules}
                change, before, after = manual.conversion(p, sfid, "east_west")
                self.assertEqual(before, len(old))
                change(p)
                r = lay(p)
                self.assertEqual(len(r[sfid].modules), after)
                self.assertEqual([], modules_on_modules(p, r))
                self.assertEqual([], modules_out(p, sub(p, sfid), r[sfid]))
                if surface == "flat":                        # facing truly East and West
                    self.assertEqual(sorted({round(m.azimuth) for m in r[sfid].modules}), [-90, 90])
                for m in r[sfid].modules:                    # a key kept stands where its module stood
                    if m.key in old:
                        self.assertLess(abs(m.centre[0] - old[m.key][0]) + abs(m.centre[1] - old[m.key][1]), 0.02)

    def test_on_a_steep_pitch_it_is_refused(self):
        p = project("pitch30")
        sfid = draw(p, "pitch30", "coplanar", "modules")
        with self.assertRaises(ValueError):
            manual.conversion(p, sfid, "east_west")


class WholePairs(unittest.TestCase):
    def test_an_obstacle_under_one_half_sets_the_pair_aside_whole(self):
        p = project("flat")
        sfid = draw(p, "flat", "east_west", "modules")
        r = lay(p)[sfid]
        front = next(m for m in r.modules if m.slot % 2 == 0)
        x0, y0 = (min(c[0] for c in front.corners), min(c[1] for c in front.corners))
        p.exclusions.append(model.ExclusionItem(id="e1", ring=[[x0 + 0.3, y0 + 0.3], [x0 + 0.6, y0 + 0.3],
                                                               [x0 + 0.6, y0 + 0.6], [x0 + 0.3, y0 + 0.6]],
                                                kind="skylight", building="b1"))
        r = lay(p)[sfid]
        aside = {(m.rid, m.slot // 2) for m in r.blocked}
        self.assertIn((front.rid, front.slot // 2), aside)
        halves = [m for m in r.blocked if (m.rid, m.slot // 2) == (front.rid, front.slot // 2)]
        self.assertEqual(len(halves), 2)
        laid = {(m.rid, m.slot // 2) for m in r.modules}
        self.assertFalse(laid & aside)
        self.assertEqual(layout.Params().mounting, "tilted_anchored")


class FlatRoof(unittest.TestCase):
    """One threshold of a flat roof, 5° (Daniel 28/11/2026: «anche 5 gradi ci può stare»), a parameter of the defaults:
    below it a pitch is a flat roof for the mounting proposed and for its colour in 3D; the energy keeps the true
    slope. His roof at 0,86° was proposed coplanar and drawn terracotta."""

    def gentle(self, tilt=0.86):
        p = project("flat")
        p.buildings[0].roof = model.Roof(type="mono", tilt=tilt, eave_side=0)
        return p, p.buildings[0]

    def test_a_gentle_pitch_proposes_the_mounting_of_a_flat_roof(self):
        p, b = self.gentle()
        self.assertEqual(model.host_mounting(b, b.pitch_ref(0), model.flat_slope(p)), "tilted_anchored")
        self.assertEqual(model.chosen_mounting(None, b, b.pitch_ref(0), model.slope_limit(p), model.flat_slope(p)),
                         "tilted_anchored")
        p, b = self.gentle(6.0)
        self.assertEqual(model.host_mounting(b, b.pitch_ref(0), model.flat_slope(p)), "coplanar")
        p.layout_defaults = {"flat_slope": 8.0}
        self.assertEqual(model.flat_slope(p), 8.0)
        self.assertEqual(model.host_mounting(b, b.pitch_ref(0), model.flat_slope(p)), "tilted_anchored")

    def test_a_gentle_pitch_is_drawn_as_a_flat_roof_in_3d(self):
        from meridiana.core.geometry import mesh
        for tilt, flat in ((0.86, True), (0.0, True), (6.0, False)):
            with self.subTest(tilt=tilt):
                p, b = self.gentle(tilt)
                colours = {"wall": (0.1, 0.1, 0.1), "roof": (0.9, 0.2, 0.1), "roof_flat": (0.5, 0.5, 0.5)}
                _pos, _nor, col = mesh.building_triangles(b.footprint, b.pitches(), colours, b.base,
                                                          flat_slope=model.flat_slope(p))
                seen = {tuple(round(float(v), 3) for v in c) for c in col.reshape(-1, 3)}
                self.assertEqual((0.5, 0.5, 0.5) in seen, flat)
                self.assertEqual((0.9, 0.2, 0.1) in seen, not flat)

    def test_the_energy_keeps_the_true_slope(self):
        p, b = self.gentle()
        sfid = draw(p, "flat", "tilted_anchored", "area")
        self.assertAlmostEqual(p.surface_of(sub(p, sfid)).tilt, 0.86, places=6)

    def test_an_empty_area_with_nothing_chosen_takes_the_proposal_of_its_slope(self):
        # an IFC placement area saved coplanar at 0,86° (files of before): at its first drawing, with «As the
        # surface» in the defaults, it takes the flat roof's mounting
        p = project("flat")
        sf = model.SubField(id="s1", name="tetto.ifc: #9", ring=[[2, 2], [18, 2], [18, 14], [2, 14]], building="b1",
                            pitch=0, params={"mounting": "coplanar"}, filled=False,
                            support=model.SupportPlane(enabled=True, tilt=0.86, azimuth=0.0, z0=8.0, x0=10.0, y0=8.0))
        p.subfields.append(sf)
        manual.draw(p, "s1", (4.0, 4.0), (12.0, 4.0))(p)
        self.assertEqual(p.fill_params(sub(p, "s1")).mounting, "tilted_anchored")


if __name__ == "__main__":
    unittest.main()
