"""Placed panels cast on the actual faces and roofs, even across fields and without a string."""

import tempfile
from pathlib import Path
from unittest.mock import patch

import copy
import unittest
from dataclasses import replace

import numpy as np
import _setup  # noqa: F401
from _fixtures import capannone, clear_sky_meteo, inverter_record

from meridiana.app import jobs, pipeline
from meridiana.gui.sample import recorded_weather
from meridiana.core.energy import irradiance_map as im, nearshade, system
from meridiana.core.energy.simulate import _first_pass
from meridiana.core.layout.layout import PlacedModule
from meridiana.core.energy import electrical_network as network


def panel(row, x, y):
    dy = np.sqrt(3)
    return PlacedModule(
        row,
        0,
        0,
        [(x + 2, y), (x + 2, y + dy), (x, y + dy), (x, y)],
        (x + 1, y + dy / 2),
        10.0003,
        30,
        0,
        key=f"m{row}",
    )


class FinitePanels(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.weather = clear_sky_meteo()
        cls.project = capannone()
        cls.project.subfields[0].params.update(tilt=30, pitch_mode="value", pitch=2)
        cls.base = jobs.layout_of(cls.project)[0]["s1"]
        cls.front, cls.back = panel(0, 0, 0), panel(1, 0, 2)

    def scene(self, *, split=False, offset=0, extra=False):
        project = copy.deepcopy(self.project)
        front = panel(0, offset, 0)
        if split:
            project.subfields.append(replace(project.subfields[0], id="s2"))
            layouts = {
                "s1": replace(self.base, modules=[front]),
                "s2": replace(self.base, modules=[self.back]),
            }
        else:
            layouts = {"s1": replace(self.base, modules=[front, self.back])}
        arrays = system.arrays_of(project, layouts)
        if extra:
            arrays = [replace(a, obstacles=[nearshade.Solid(nearshade.module_corners(front))]) for a in arrays]
        losses = replace(system.losses_of(project), albedo=0)
        first = _first_pass(self.weather, arrays, None, losses, None)
        return project, layouts, first

    def test_inspector_arrays_keep_values_without_shade_casters(self):
        project = self.project
        layouts = {"s1": replace(self.base, modules=[self.front, replace(self.back, azimuth=90)])}
        full = system.arrays_of(project, layouts)
        self.assertEqual(len(full), 2)
        self.assertTrue(all(a.panels for a in full))
        with patch.object(system, "panel_screens") as panels, patch.object(system, "obstacles_of") as obstacles, \
                patch.object(system, "receiving_surfaces") as reflectors:
            summaries = system.arrays_of(project, layouts, include_shading=False)
        for geometry in (panels, obstacles, reflectors):
            geometry.assert_not_called()
        self.assertEqual(summaries, [replace(a, panels=None, obstacles=[], reflectors=None) for a in full])

    def test_sun_and_union_on_finite_faces(self):
        # A solar elevation of 30 degrees is a node of the actual 4-degree grid.
        frac = 1 - 1 / np.sqrt(3)
        for split, offset, obstacle in (
            (False, 0, False),
            (True, 0, False),
            (True, 1, False),
            (True, 3, False),
            (True, 0, True),
        ):
            with self.subTest(split=split, offset=offset, obstacle=obstacle):
                _, _, first = self.scene(split=split, offset=offset, extra=obstacle)
                ap = first.per_array[-1]
                self.assertIsNotNone(ap.near)
                at = ap.near.keys.index(self.back.key)
                fraction = nearshade.at(ap.near.modules[at], [180], [30])[0]
                self.assertAlmostEqual(fraction, frac * max(0, 1 - offset / 2), places=4)
                self.assertFalse(ap.extra_rows.any())
                self.assertIsNone(network._row_key(ap, self.back))

    def test_map_and_obstacle_denominator(self):
        _, _, first = self.scene(extra=True)
        ap = first.per_array[0]
        light = im.prepare(self.weather, first.losses)
        values = im.module_values(light, ap)
        self.assertGreater(values.year[0], values.year[1])
        self.assertAlmostEqual(values.year.mean(), ap.g_near.sum() / 1000, places=5)
        np.testing.assert_allclose(values.loss, 0, atol=0.001)

    def test_unwired_front_still_casts_on_roof_and_other_field(self):
        project, layouts, first = self.scene(split=True)
        a = replace(first.per_array[0].a, connected=frozenset())
        b = first.per_array[1].a
        out = _first_pass(self.weather, [a, b], None, first.losses, None)
        self.assertLess(out.per_array[1].g_near.sum(), out.per_array[1].g_far.sum() * 0.99)
        roof = im.surfaces_of(project, layouts)[0]
        light = im.prepare(self.weather, first.losses)
        grid = im.grid_of(roof, 0.5)
        lev = im.read(
            light,
            im.surface_reader(light, roof),
            im.cast_surface(light, roof, grid),
            grid,
        )
        self.assertLess(np.nanmin(lev.year), lev.free * 0.9)
        self.assertLess(np.nanmax(lev.loss), 0.001)

    def test_connected_network_against_separate_finite_row_oracle(self):
        project = capannone()
        sf = project.subfields[0]
        sf.ring = [[2, 2], [10, 2], [10, 12], [2, 12]]
        sf.params.update(tilt=30, pitch_mode="value", pitch=4, mounting="tilted_ballasted")
        layouts = jobs.layout_of(project)[0]
        groups = [[pm for pm in layouts[sf.id].modules if pm.row == row] for row in (0, 1)]
        self.assertEqual(list(map(len, groups)), [6, 6])
        other = replace(sf, id="s2")
        project.subfields.append(other)
        layouts = {
            field.id: replace(layouts[sf.id], modules=row) for field, row in zip(project.subfields, groups, strict=True)
        }
        project.energy = {
            "losses": {"albedo": 0, "use_horizon": False},
            "inverters": [{"record": inverter_record(mppt_voltage_min_v=50), "count": 1}],
            "strings": {
                "runs": [
                    dict(
                        inverter=1,
                        mppt=i + 1,
                        modules=[f"{field.id}/{pm.key}" for pm in row],
                    )
                    for i, (field, row) in enumerate(zip(project.subfields, groups, strict=True))
                ]
            },
        }
        physical = system.arrays_of(project, layouts)
        oracle = [
            replace(
                array,
                panels=None,
                rows=1,
                obstacles=[nearshade.Solid(corners) for corners in nearshade.modules_corners(groups[1 - i])],
            )
            for i, array in enumerate(physical)
        ]
        with tempfile.TemporaryDirectory() as tmp:
            cache = Path(tmp)
            self.assertTrue(recorded_weather(project, cache))
            actual = pipeline.compute(project, layouts, cache, fetch=False)
            with patch.object(system, "arrays_of", return_value=oracle):
                expected = pipeline.compute(project, layouts, cache, fetch=False)
        self.assertGreater(actual.sim.energy_kwh, 1000)
        self.assertEqual(len(actual.plant.strings), 2)
        np.testing.assert_allclose(actual.sim.hourly.p_dc, expected.sim.hourly.p_dc, rtol=1e-10, atol=1e-6)
        np.testing.assert_allclose(actual.sim.hourly.p_ac, expected.sim.hourly.p_ac, rtol=1e-10, atol=1e-6)

    def test_in_plane_spin_and_two_panels_either_side_of_a_gap(self):
        tilt, spin = 28, 31
        n, e1, e2 = nearshade.plane_axes(tilt, 0.0)
        u, v = nearshade._axes(e1, e2, spin)

        def placed(key, x, z):
            c = np.array([0, 0, 10]) + x * u + z * n
            pts = np.array([c - u / 2 - v, c + u / 2 - v, c + u / 2 + v, c - u / 2 + v])
            return PlacedModule(0, 0, 0, pts[:, :2].tolist(), tuple(c[:2]), c[2], tilt, 0, key=key, spin=spin)

        receiver = placed("target", 0, 0)
        edges = [placed("left", -1, 1), placed("right", 1, 1)]
        for offset, expected in ((0.0, 0.0), (0.5, 0.5)):
            blockers = [nearshade.Solid(x, panel=True) for x in nearshade.modules_corners(edges + [receiver])]
            if offset:
                blockers.append(nearshade.Solid(nearshade.module_corners(placed("half", offset, 1)), panel=True))
            sh = nearshade.shading([receiver], blockers, tilt, 0)
            self.assertAlmostEqual(nearshade.at(sh.table, 180, 62), expected, places=6)
