"""The laying of the modules across its combinations (PIANO_POSA_R00, sections 4 and 5; Daniel 27/11/2026: «queste
cose devono essere gestite in modo molto solido»), on the core alone: every surface (a pitch at 30 degrees, a pitch at
6 degrees, a flat roof, the ground), every mounting that stands there, every way of laying (drawn as modules, an
area laid automatically, an area taken by hand), then a gesture or a change, and the invariants measured on their own
(_fixtures: modules_on_modules, modules_out, outline_drift):

- I1 no module on another, in its sub-field or in another one on the same surface;
- I2 every module in its room; I3 the outline of a sub-field drawn as modules on its modules.

A gesture may be refused (ValueError, the project as it was): that keeps the invariants too. The gestures are those
of the hand in the plan (Gestures, P1: the rules of the room in one place); the changes of what stands on a place
(Changes: module, orientation, modules across: manual.retune, P2; the mounting: P3, Daniel's D2) are made as the panel
makes them; what waits for its package is marked as an expected failure: when one passes, the run says so
(«unexpected success») and its mark goes.

    python -m unittest nucleo.test_posa_matrice
"""
import copy
import math
import unittest

import _setup  # noqa: F401
from _fixtures import LAYING_SURFACES as SURFACES, LAYING_WAYS as WAYS, SIX_MODULES as SIX
from _fixtures import laying_draw as draw, laying_mountings as mountings, laying_project as project, layouts as lay
from _fixtures import modules_on_modules, modules_out, outline_drift

from meridiana.core.layout import manual
from meridiana.core.model import move

class Laying(unittest.TestCase):
    def assert_solid(self, p, results=None, where=""):
        results = results if results is not None else lay(p)
        errors = [r for r in results.values() if isinstance(r, Exception)]
        self.assertEqual([], errors, where)
        self.assertEqual([], modules_on_modules(p, results), f"{where}: modules on modules")
        for sf in p.subfields:
            self.assertEqual([], modules_out(p, sf, results.get(sf.id)), f"{where}: {sf.id} out of its room")
            self.assertLess(outline_drift(p, sf), 0.01, f"{where}: {sf.id} outline off its modules")

    def cases(self, ways=WAYS):
        for surface in SURFACES:
            for mounting in mountings(surface):
                for way in ways:
                    yield surface, mounting, way

    def attempt(self, p, make, *args, **kwargs):
        """The change `make(*args, **kwargs)` gives (or makes) applied as session.edit applies it: refused, the
        project as it was."""
        before = copy.deepcopy(p)
        try:
            out = make(*args, **kwargs)
            if callable(out):
                out(p)
            return True
        except ValueError:
            p.__dict__.update(copy.deepcopy(before).__dict__)
            return False


def along(p, sfid, result):
    """The plan vector of a metre along the rows of the sub-field."""
    sf = next(s for s in p.subfields if s.id == sfid)
    f, _size, _params = manual.frame(p, sf, manual.rows_now(p, sf, result))
    return f.along()


class Gestures(Laying):
    """The gestures of the hand (P1): the room of the modules in one place."""

    def test_drawn_alone(self):
        for case in self.cases():
            with self.subTest(case=case):
                p = project(case[0])
                draw(p, *case)
                self.assert_solid(p, where=str(case))

    def test_a_module_moved_onto_its_neighbour(self):
        for case in self.cases():
            with self.subTest(case=case):
                p = project(case[0])
                sfid = draw(p, *case)
                r = lay(p)[sfid]
                if len(r.modules) < 2:
                    continue
                ax, ay = along(p, sfid, r)
                first = min(r.modules, key=lambda m: m.centre[0])
                self.attempt(p, manual.move_module, p, sfid, first.key, 0.6 * ax, 0.6 * ay, r)
                self.assert_solid(p, where=str(case))

    def test_a_sub_field_drawn_over_another(self):
        for case in self.cases(("modules",)):
            with self.subTest(case=case):
                p = project(case[0])
                draw(p, *case)
                self.attempt(p, draw, p, *case, x0=1.5)
                self.assert_solid(p, where=str(case))

    def test_a_sub_field_moved_onto_another(self):
        for case in self.cases():
            with self.subTest(case=case):
                p = project(case[0])
                a = draw(p, *case)
                draw(p, *case, x0=1.0 + SIX + 0.05)
                self.attempt(p, move.translate, p, "subfield", a, 3.0, 0.0)
                self.assert_solid(p, where=str(case))

    def test_the_modules_spaced_towards_the_sub_field_beside(self):
        for case in self.cases(("modules", "hand")):
            with self.subTest(case=case):
                p = project(case[0])
                a = draw(p, *case)
                draw(p, *case, x0=1.0 + SIX + 0.05)
                r = lay(p)
                if p.fill_params(p.subfields[0]).mounting == "east_west":
                    continue                    # east-west pairs keep their spacing (respace refuses)
                self.attempt(p, manual.respace, p, a, gap=0.3, result=r[a])
                self.assert_solid(p, where=str(case))

    def test_a_side_pushed_towards_the_sub_field_beside(self):
        for case in self.cases(("modules",)):
            with self.subTest(case=case):
                p = project(case[0])
                a = draw(p, *case)
                draw(p, *case, x0=1.0 + SIX + 0.05)
                sf = p.subfields[0]
                ring = sf.ring
                side = max(range(len(ring)), key=lambda i: ring[i][0] + ring[(i + 1) % len(ring)][0])
                r = lay(p)
                self.attempt(p, manual.shift_side, p, a, side, 3.0, r[a])
                self.assert_solid(p, where=str(case))

    def test_a_module_pasted_onto_the_sub_field_beside(self):
        for case in self.cases(("modules",)):
            with self.subTest(case=case):
                p = project(case[0])
                a = draw(p, *case)
                b = draw(p, *case, x0=1.0 + SIX + 0.05)
                r = lay(p)
                if not r[b].modules:
                    continue
                target = min(r[b].modules, key=lambda m: m.centre[0])
                item = (0.0, 0.0, r[a].rows[0].azimuth, False)
                self.attempt(p, manual.paste_modules, p, a, [item], target.centre, r[a])
                self.assert_solid(p, where=str(case))

    def test_a_row_on_a_free_pitch_over_a_sub_field(self):
        for case in self.cases(("modules",)):
            if case[0] == "ground":
                continue
            with self.subTest(case=case):
                p = project(case[0])
                draw(p, *case, x0=8.0)
                _b, y0, _depth = SURFACES[case[0]]
                self.attempt(p, manual.draw_free, p, [1.0, y0 + 0.05], [14.0, y0 + 0.05])
                self.assert_solid(p, where=str(case))

    def test_a_row_drawn_across_the_edge_of_an_empty_area(self):
        # the acceptance on a roof from IFC (28/11/2026): in a placement area still empty, a row of east-west pairs
        # drawn along its edge was laid with the second face of its pairs over the edge; a row stays in its room as
        # every gesture does (refused with the reason, the preview says it)
        for surface in SURFACES:
            for mounting in mountings(surface):
                with self.subTest(surface=surface, mounting=mounting):
                    p = project(surface)
                    _b, y0, depth = SURFACES[surface]
                    ring = [[1.0, y0], [1.0 + SIX, y0], [1.0 + SIX, y0 + depth], [1.0, y0 + depth]]
                    b, pitch = move.host(p, ring)
                    p.add_subfield(p.new_subfield("s1", "", ring, b.id if b else None, pitch))
                    p.layout_defaults = {"params": {"mounting": mounting}}
                    refused = [not self.attempt(p, manual.draw, p, "s1", (1.1, y), (end, y))
                               for y in (y0 + 0.1, y0 + depth - 0.1) for end in (SIX, SIX + 4.0)]
                    self.assertTrue(any(refused), f"{surface} {mounting}: a row over the edge is refused")
                    self.assert_solid(p, where=f"{surface} {mounting}")


class Changes(Laying):
    """What stands on a place changes (P2, P3: Daniel's decisions D1-D3 first). Expected failures until then."""

    def change_all(self, change, ways=WAYS):
        for case in self.cases(ways):
            with self.subTest(case=case):
                p = project(case[0])
                sfid = draw(p, *case)
                self.attempt(p, change, p, sfid, case)
                self.assert_solid(p, where=str(case))

    def test_east_west(self):
        # as the panel converts it (properties: manual.conversion on rows by hand, the value written on the others)
        def change(p, sfid, case):
            sf = next(s for s in p.subfields if s.id == sfid)
            if sf.manual and sf.rows:
                return manual.conversion(p, sfid, "east_west")[0]
            sf.params["mounting"] = "east_west"
        self.change_all(change)

    def test_a_bigger_module_adapted(self):
        self.change_all(lambda p, sfid, case: manual.change_module(p, sfid, "big", True))

    def test_a_smaller_module_adapted(self):
        self.change_all(lambda p, sfid, case: manual.change_module(p, sfid, "small", True))

    def test_a_bigger_module_laid_again(self):
        def change(p, sfid, case):
            manual.change_module(p, sfid, "big", False)(p)
            sf = next(s for s in p.subfields if s.id == sfid)
            if case[2] == "modules":
                self.assertTrue(sf.flush and sf.manual, "drawn as modules, it stays its modules")
        self.change_all(change)

    def test_the_module_of_the_project(self):
        self.change_all(lambda p, sfid, case: manual.project_module(p, "big", p.modules["big"]))

    def test_landscape(self):
        # as the panel changes it (properties: manual.retune on rows by hand, the value written on the others)
        self.change_all(lambda p, sfid, case: manual.retune(p, sfid, values={"portrait": False}))

    def test_two_modules_across(self):
        self.change_all(lambda p, sfid, case: manual.retune(p, sfid, values={"stack": 2}))


class Measure(unittest.TestCase):
    """The tests' own measure finds what it is for: a module on a module, a module out, an outline off."""

    def test_it_finds_two_modules_on_each_other(self):
        # the program refuses them now: the second sub-field is put over the first behind its back, as a file of
        # before could hold it
        for shift, found in ((0.5, True), (SIX + 0.0005, False)):         # over it; beside it, touching
            p = project("flat")
            draw(p, "flat", "tilted_anchored", "modules")
            second = draw(p, "flat", "tilted_anchored", "modules", x0=20.0)
            b = next(s for s in p.subfields if s.id == second)
            b.ring = [[x - 19.0 + shift, y] for x, y in b.ring]
            b.rows = [dict(r, x=r["x"] - 19.0 + shift) for r in b.rows]
            self.assertEqual(found, bool(modules_on_modules(p, lay(p))), shift)

    def test_it_finds_an_outline_off_its_modules(self):
        p = project("pitch30")
        sfid = draw(p, "pitch30", "coplanar", "modules")
        sf = next(s for s in p.subfields if s.id == sfid)
        self.assertLess(outline_drift(p, sf), 0.01)
        sf.ring = [[x + 0.2, y] for x, y in sf.ring]
        self.assertGreater(outline_drift(p, sf), 0.5)
        self.assertTrue(math.isfinite(outline_drift(p, sf)))


if __name__ == "__main__":
    unittest.main()
