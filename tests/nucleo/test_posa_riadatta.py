"""What stands on the places changes (PIANO_POSA_R00, package P2; Daniel 28/11/2026, D3 and D4): the rows by hand
seated again in both directions (manual.retune), what no longer fits taken out and counted, a refusal only when no
module would be left; a sub-field drawn as modules laid again where its rows start; the modules taken out by hand,
half an east-west pair too, still taken out after it (Daniel: «nella pratica è una cosa che viene fatta»); the
distance from the perimeter of the roof one parameter that binds every gesture.

    python -m unittest nucleo.test_posa_riadatta
"""
import copy
import unittest

import _setup  # noqa: F401
from _fixtures import LAYING_SURFACES as SURFACES, SIX_MODULES as SIX
from _fixtures import laying_draw as draw, laying_project as project, layouts as lay
from _fixtures import modules_on_modules, modules_out, outline_drift

from meridiana.core.layout import layout, manual
from meridiana.core.model import model, move
from meridiana.core.rules import checks


def sub(p, sfid):
    return next(s for s in p.subfields if s.id == sfid)


def lines(p, sfid):
    """The front edges of the lines of a sub-field, front to back, in its work frame."""
    sf = sub(p, sfid)
    grouped, _size = manual._lines(p, sf, sf.hand_rows())
    return [v for group in grouped.values() for v, _entries in group]


class Seated(unittest.TestCase):
    def assert_solid(self, p):
        results = lay(p)
        self.assertEqual([], modules_on_modules(p, results))
        for sf in p.subfields:
            self.assertEqual([], modules_out(p, sf, results.get(sf.id)))
            self.assertLess(outline_drift(p, sf), 0.01)

    def test_a_bigger_module_keeps_the_keys_and_the_corridor_left_by_hand(self):
        p = project("flat")
        sfid = draw(p, "flat", "tilted_anchored", "hand", width=12.0)
        r = lay(p)[sfid]
        rows = sorted(r.rows, key=lambda row: row.y)
        manual.translate(p, sfid, rows[1].id, 0.0, 1.0, r)(p)            # a corridor of 1 m more behind the first row
        before = lines(p, sfid)
        keys = sorted(m.key for m in lay(p)[sfid].modules)
        gone = manual.retune(p, sfid, module_id="big")(p)
        after = lines(p, sfid)
        laid = sorted(m.key for m in lay(p)[sfid].modules)
        self.assertLessEqual(set(laid), set(keys))                  # the same modules, by key, less those that went
        self.assertEqual(len(laid), len(keys) - gone)
        # the corridor stays a corridor: what the first gap has beyond the pitch of the rule, before and after
        sf = sub(p, sfid)

        def pitch(module):
            size = layout.Sizes.of(module, p.fill_params(sf), 10.0)
            return layout.spacing(size, p.fill_params(sf), 0.0, p.site.lat, p.site.lon)[1]
        generic = layout.Module(**{k: model.GENERIC_MODULES["generic-450"][k] for k in ("length", "width", "power_kw")})
        self.assertAlmostEqual(before[1] - before[0] - pitch(generic), 1.0, delta=0.01)
        self.assertAlmostEqual(after[1] - after[0] - pitch(p.module_of(sf)), 1.0, delta=0.01)
        self.assert_solid(p)

    def test_what_no_longer_fits_goes_and_is_counted(self):
        # a sub-field drawn as modules filling the flat roof to its edge: a bigger module cannot keep them all
        p = project("flat")
        sfid = draw(p, "flat", "tilted_anchored", "modules", x0=30.0 - SIX - 0.001)
        before = len(lay(p)[sfid].modules)
        gone = manual.retune(p, sfid, module_id="big")(p)
        self.assertGreater(gone, 0)
        self.assertEqual(len(lay(p)[sfid].modules), before - gone)
        self.assert_solid(p)

    def test_no_module_left_is_refused_and_nothing_changes(self):
        p = project("flat")
        sfid = draw(p, "flat", "tilted_anchored", "modules")
        p.modules["huge"] = {"manufacturer": "Prova", "model": "40 m", "length": 40.0, "width": 30.0,
                             "power_kw": 9.0}
        before = copy.deepcopy(sub(p, sfid))
        with self.assertRaises(ValueError):
            manual.retune(p, sfid, module_id="huge")
        self.assertEqual(model._subfield_json(sub(p, sfid)), model._subfield_json(before))

    def test_lay_again_keeps_the_rows_of_an_outline_tight_on_them(self):
        # on a pitch of 6 degrees an outline tight on four rows gave three when gridded again from its own corner
        for surface, mounting in (("pitch6", "coplanar"), ("flat", "tilted_anchored"), ("pitch30", "coplanar")):
            with self.subTest(surface=surface):
                p = project(surface)
                sfid = draw(p, surface, mounting, "modules")
                before = sorted(m.key for m in lay(p)[sfid].modules)
                manual.relayout(p, sfid)(p)
                self.assertEqual(sorted(m.key for m in lay(p)[sfid].modules), before)


class TakenOutByHand(unittest.TestCase):
    """Half an east-west pair, or a whole face of a row, taken out by hand stays taken out."""

    def east_west(self):
        p = project("flat")
        sfid = draw(p, "flat", "east_west", "modules")
        r = lay(p)[sfid]
        fronts = sorted({m.rid for m in r.modules})
        first = fronts[0]
        face = [m.key for m in r.modules if m.rid == first and int(m.key.split(":")[1]) % 2 == 0]   # the front halves
        one = next(m.key for m in r.modules if m.rid != first and int(m.key.split(":")[1]) % 2 == 1)  # a back half
        manual.delete_modules(p, sfid, face, r)(p)
        manual.delete_module(p, sfid, one, lay(p)[sfid])(p)
        out = set(face) | {one}
        laid = {m.key for m in lay(p)[sfid].modules}
        self.assertFalse(out & laid, "taken out")
        self.assertEqual(out, set(sub(p, sfid).removed))
        return p, sfid, out, len(laid)

    def test_they_can_be_taken_out_and_are_no_fault(self):
        p, sfid, out, n = self.east_west()
        self.assertEqual([], [i for i in checks.gather(p, lay(p), None) if "lie on" in i.text or "lies on" in i.text])

    def test_they_stay_out_after_lay_again(self):
        p, sfid, out, n = self.east_west()
        manual.relayout(p, sfid)(p)
        laid = {m.key for m in lay(p)[sfid].modules}
        self.assertEqual(len(laid), n)
        self.assertFalse(out & laid)

    def test_they_stay_out_after_a_module_of_other_sizes(self):
        p, sfid, out, n = self.east_west()
        manual.retune(p, sfid, module_id="small")(p)
        laid = {m.key for m in lay(p)[sfid].modules}
        self.assertFalse(out & laid)
        self.assertTrue(out <= set(sub(p, sfid).removed))

    def test_they_stay_out_after_the_sub_field_moves(self):
        p, sfid, out, n = self.east_west()
        move.translate(p, "subfield", sfid, 1.0, 0.5)(p)
        laid = {m.key for m in lay(p)[sfid].modules}
        self.assertEqual(len(laid), n)
        self.assertFalse(out & laid)


class Perimeter(unittest.TestCase):
    """D4: one parameter (Params.setback), 0 m by default, binding for every gesture."""

    def test_no_module_nearer_the_perimeter_than_the_distance(self):
        from shapely.geometry import Polygon
        for way in ("modules", "area"):
            with self.subTest(way=way):
                p = project("flat")
                p.layout_defaults = {"params": {"setback": 1.5}}
                sfid = draw(p, "flat", "tilted_anchored", way, x0=0.2)
                sub(p, sfid).params["setback"] = 1.5
                r = lay(p)[sfid]
                inner = Polygon(SURFACES["flat"][0]["footprint"]).buffer(-1.5 + 0.001, join_style="mitre")
                self.assertTrue(r.modules)
                self.assertTrue(all(inner.covers(Polygon(m.corners)) for m in r.modules))

    def test_a_module_moved_into_the_band_is_refused(self):
        p = project("flat")
        sfid = draw(p, "flat", "tilted_anchored", "modules", x0=3.0)
        sub(p, sfid).params["setback"] = 1.5
        r = lay(p)[sfid]
        left = min(r.modules, key=lambda m: m.centre[0])
        with self.assertRaises(ValueError):
            manual.move_module(p, sfid, left.key, -2.0, 0.0, r)

    def test_none_by_default(self):
        self.assertEqual(layout.Params().setback, 0.0)
        self.assertIn("setback", model.DEFAULT_KEYS)


if __name__ == "__main__":
    unittest.main()
