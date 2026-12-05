"""The checks of the laying (PIANO_POSA_R00, package P4; Daniel 27/11/2026, R762-R764): what the gestures refuse since
P1 said of the files saved before, and of what the gestures cannot see.

- Modules on modules, in their sub-field or on another one on the same surface: a fault (two modules counted in one
  place), with «Lay again automatically» for a sub-field by hand; modules side by side only touch, and are not said.
- A sub-field drawn as modules whose outline stayed behind its modules (a module changed before P2).
- Rows by hand closer than the pitch of the sub-field's rule (layout.spacing).
None of them on the sub-fields laid as the program lays them (the matrix of test_posa_matrice).

    python -m unittest nucleo.test_posa_verifiche
"""
import unittest

import _setup  # noqa: F401
from _fixtures import LAYING_SURFACES as SURFACES, LAYING_WAYS as WAYS, SIX_MODULES as SIX
from _fixtures import laying_draw as draw, laying_mountings as mountings, laying_project as project, layouts as lay
from _fixtures import modules_on_modules

from meridiana.core.layout import manual, room
from meridiana.core.model import imported
from meridiana.core.rules import checks


def said(p, words):
    return [i for i in checks.gather(p, lay(p), None) if words in i.text]


def moved_behind_its_back(p, sfid, dx):
    """A sub-field moved as a file of before could hold it: no gesture, no refusal."""
    sf = next(s for s in p.subfields if s.id == sfid)
    sf.ring = [[x + dx, y] for x, y in sf.ring]
    sf.rows = [dict(r, x=r["x"] + dx) for r in sf.rows]


class OnModules(unittest.TestCase):
    def test_the_modules_of_two_sub_fields_on_each_other_are_a_fault_for_both(self):
        p = project("flat")
        a = draw(p, "flat", "tilted_anchored", "modules")
        b = draw(p, "flat", "tilted_anchored", "modules", x0=20.0)
        moved_behind_its_back(p, b, -18.5)
        items = said(p, "lie on the modules of")
        names = imported.namer(p)
        self.assertEqual(sorted(i.target for i in items), [("subfield", a), ("subfield", b)])
        self.assertTrue(all(i.level == "fail" and not i.fix for i in items))
        self.assertTrue(all(len(i.text) <= checks.TEXT_LENGTH for i in items))
        self.assertTrue(any(f"«{names.subfield(p.subfields[1]) or b}»" in i.text for i in items))
        # the program's census and the tests' own measure find the same modules
        found = room.lying(p, lay(p))
        measured = modules_on_modules(p, lay(p))
        self.assertEqual(found[a][1][b], len({(s, k) for s, k, *_rest in measured if s == a} |
                                             {(s2, k2) for _s, _k, s2, k2, _m in measured if s2 == a}))

    def test_modules_side_by_side_are_not_said(self):
        p = project("flat")
        draw(p, "flat", "tilted_anchored", "modules")
        b = draw(p, "flat", "tilted_anchored", "modules", x0=20.0)
        moved_behind_its_back(p, b, -19.0 + SIX + 0.0005)          # half a millimetre apart
        self.assertEqual([], said(p, "lie on"))

    def test_modules_on_their_own_are_a_fault_laid_again_by_hand(self):
        p = project("flat")
        sfid = draw(p, "flat", "tilted_anchored", "hand")
        sf = p.subfields[0]
        twin = dict(sf.rows[0], id="f99", x=sf.rows[0]["x"] + 0.5)           # a row put over the first one
        twin.pop("keys", None)
        sf.rows = sf.rows + [twin]
        items = said(p, "lie on other modules")
        self.assertEqual(len(items), 1)
        self.assertEqual((items[0].level, items[0].fix), ("fail", ("action", "relayout", "subfield", sfid)))


class Outline(unittest.TestCase):
    def test_an_outline_left_behind_its_modules_is_said(self):
        p = project("pitch30")
        draw(p, "pitch30", "coplanar", "modules")
        self.assertEqual([], said(p, "beyond its outline"))
        p.subfields[0].module = "big"                    # a file of before P2: the module changed, the outline not
        items = said(p, "beyond its outline")
        self.assertEqual([i.level for i in items], ["info"])
        manual.refresh_outline(p, p.subfields[0])
        self.assertEqual([], said(p, "beyond its outline"))


class Pitch(unittest.TestCase):
    def test_rows_by_hand_closer_than_the_pitch_of_the_rule_are_said(self):
        p = project("flat")
        sfid = draw(p, "flat", "tilted_anchored", "hand")
        self.assertEqual([], said(p, "closer than the pitch"))
        r = lay(p)[sfid]
        rows = sorted(r.rows, key=lambda row: row.y)
        self.assertGreaterEqual(len(rows), 2)
        free = rows[1].y - rows[0].y - 2.278 * 0.985                      # the gap behind the first row, on the plan
        manual.translate(p, sfid, rows[1].id, 0.0, -(free - 0.2), r)(p)   # 20 cm behind it: no module on another
        items = said(p, "closer than the pitch")
        self.assertEqual(len(items), 1)
        self.assertEqual((items[0].level, items[0].fix), ("warn", ("action", "relayout", "subfield", sfid)))
        self.assertIn("1 row closer than the pitch of", items[0].text)


class NothingOnWhatTheProgramLays(unittest.TestCase):
    def test_none_of_them_on_two_sub_fields_laid_side_by_side(self):
        for surface in SURFACES:
            for mounting in mountings(surface):
                for way in WAYS:
                    with self.subTest(case=(surface, mounting, way)):
                        p = project(surface)
                        draw(p, surface, mounting, way)
                        draw(p, surface, mounting, way, x0=1.0 + SIX + 0.05)
                        texts = [i.text for i in checks.gather(p, lay(p), None)]
                        self.assertEqual([], [t for t in texts if "lie on" in t or "lies on" in t
                                              or "beyond its outline" in t or "closer than the pitch" in t])


if __name__ == "__main__":
    unittest.main()
