"""Strings on east-west pairs (Daniel 28/11/2026: «ci sarebbero da alternare file che sono orientate da un lato e file
che sono orientate dall'altro, solo nel caso di ottimizzatori si può fare, a meno che non siano ottimizzatori con due
uscite per due pannelli: in quel caso a due a due devono avere stesso orientamento»). The rules are the program's
already (R433, energy/faces.py; the optimizers' pairs, plant.py «opt_pair_geometry»): fixed here on an east-west field.

- The proposal keeps each string on one face, without optimizers.
- A string drawn by hand over both faces, without optimizers: a warning with the estimate of the loss.
- Two modules on one optimizer of two inputs (SolarEdge S1000) on the two faces: a fault; on one face, none.

    python -m unittest calcoli.test_stringhe_est_ovest
"""
import unittest

import _setup  # noqa: F401
from _fixtures import RHO

from meridiana.app import jobs
from meridiana.core.energy import faces, plant
from meridiana.core.model import model
from meridiana.data import catalog


def record(kind: str, maker: str, name: str) -> dict:
    return next(r for r in catalog.search(kind, manufacturer=maker, limit=None) if r["model"] == name)


def field(inverter=("Huawei", "SUN2000-10KTL-M1"), optimizer=None) -> model.Project:
    """A flat roof of 20 x 12 m, one sub-field of east-west pairs at 10 degrees laid automatically."""
    p = model.Project(name="Est-ovest")
    p.site = model.Site(**RHO)
    p.buildings.append(model.Building(id="b1", name="Tetto", height=8.0, footprint=[[0, 0], [20, 0], [20, 12], [0, 12]]))
    p.subfields.append(model.SubField(id="s1", name="EO", building="b1", filled=True,
                                      ring=[[1, 1], [19, 1], [19, 11], [1, 11]],
                                      params={"mounting": "east_west", "tilt": 10.0, "alignment": "aligned"}))
    entry = {"record": record("inverters", *inverter), "count": 1, "name": ""}
    if optimizer:
        entry["optimizer"] = record("optimizers", *optimizer)
    p.energy["inverters"] = [entry]
    return p


def by_face(results) -> tuple[list, list]:
    mods = sorted(results["s1"].modules, key=lambda m: (m.centre[0], m.centre[1]))
    east = [m for m in mods if -135 < m.azimuth < -45]
    west = [m for m in mods if 45 < m.azimuth < 135]
    return east, west


class EastWestStrings(unittest.TestCase):
    def test_the_proposal_keeps_each_string_on_one_face(self):
        p = field()
        results = jobs.layout_of(p)[0]
        east, west = by_face(results)
        self.assertTrue(east and west)
        faces_of = {m.key: ("E" if m in east else "W") for m in east + west}
        out = plant.proposal(p, results)
        self.assertTrue(out.strings)
        for s in out.strings:
            self.assertEqual(len({faces_of[key] for _sf, key, _c in s.modules}), 1, s.label)
        self.assertFalse(out.crossings)

    def test_a_string_over_both_faces_without_optimizers_is_a_warning(self):
        p = field()
        results = jobs.layout_of(p)[0]
        east, west = by_face(results)
        p.energy["strings"] = {"runs": [{"inverter": 1, "mppt": 1,
                                         "modules": [f"s1/{m.key}" for m in east[:6] + west[:6]]}]}
        out = plant.build(p, results)
        (s,) = [x for x in out.strings if x.modules]
        check = next(k for k in s.plan.checks if k.key == faces.KEY)
        self.assertEqual(check.level, "warn")
        self.assertIn("%", check.detail)

    def test_two_modules_of_one_optimizer_must_face_alike(self):
        two = ("SolarEdge", "S1000")
        for mixed in (True, False):
            with self.subTest(mixed=mixed):
                p = field(("SolarEdge", "SE50K"), two)
                results = jobs.layout_of(p)[0]
                east, west = by_face(results)
                n = 8
                order = ([m for pair in zip(east[:n], west[:n], strict=True) for m in pair] if mixed
                         else east[:n] + west[:n])
                p.energy["strings"] = {"runs": [{"inverter": 1, "mppt": 1, "modules": [f"s1/{m.key}" for m in order]}]}
                out = plant.build(p, results)
                (s,) = [x for x in out.strings if x.modules]
                found = [k for k in s.plan.checks if k.key == "opt_pair_geometry"]
                if mixed:
                    self.assertEqual([k.level for k in found], ["fail"])
                else:
                    self.assertEqual(found, [])


if __name__ == "__main__":
    unittest.main()
