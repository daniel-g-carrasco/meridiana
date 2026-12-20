"""First-hit optical transfer checked against the free plane and high-sample study, using the recorded year."""

from dataclasses import replace
from pathlib import Path
import tempfile
import unittest

import numpy as np
import _setup  # noqa: F401
from _fixtures import capannone

from meridiana.app import pipeline, jobs, irradiance_job
from meridiana.core.energy import nearshade, reflection, system, irradiance_map as im
from meridiana.core.layout.layout import PlacedModule
from meridiana.core.energy.simulate import sun_path, _first_pass
from meridiana.gui.sample import recorded_weather


def panel(xyz, tilt, az):
    _, u, v = nearshade.plane_axes(tilt, az)
    low = np.asarray(xyz)
    return np.array([low - 3 * u, low + 3 * u, low + 3 * u + 2 * v, low - 3 * u + 2 * v])


class VisibleReflection(unittest.TestCase):
    def test_reflecting_patch_reuses_sunlight_only_outside_the_shadow_reach(self):
        x = np.linspace(-1, 1, 16)
        points = np.column_stack((x, np.zeros_like(x), np.zeros_like(x)))
        weights = np.full((2, len(x)), 1 / len(x))
        args = (reflection.UP, points, weights, None, np.zeros(len(x), dtype=int), 1)
        distant = nearshade.Solid(panel((0, -180, 1), 0, 0), panel=True)
        tall = nearshade.Solid(panel((0, -38, 4), 0, 0), panel=True)
        clear = reflection._solar_table(reflection.cached_scene([]), *args)
        remote = reflection.cached_scene([distant])
        self.assertIs(reflection._solar_table(remote, *args), clear)
        np.testing.assert_array_equal(clear, reflection._compute_solar_table(remote, *args))
        shaded = reflection.cached_scene([distant, tall])
        change = reflection._solar_table(shaded, *args)
        self.assertTrue(np.any(change < clear))
        np.testing.assert_array_equal(change, reflection._compute_solar_table(shaded, *args))

    def test_reflected_samples_match_closed_shadow_unions_across_receiver_planes(self):
        import shapely

        from meridiana.core.energy.year_progress import QUIET

        solids = (nearshade.prism([(-2, -1), (2, -1), (2, 1), (-2, 1)], 0, 3)
                  + [nearshade.Solid(panel((0, -2, 1.5), 30, 0), panel=True)])
        xy = np.array([(x, y) for x in (-2, -1, 0, 1, 2) for y in (-1, 0, 1)])
        for tilt, az, d in ((0, 0, 0), (0, 0, 1.5), (70, -35, 0.3)):
            with self.subTest(tilt=tilt, az=az, height=d):
                n, u, v = nearshade.plane_axes(tilt, az)
                _, lit = nearshade._lit_suns(n, None)
                axes = np.stack((u, v))
                points = xy @ axes + d * n
                old = nearshade._cast(solids, tilt, az, float(points[0] @ n), None, None, 0.)
                expected = np.zeros((lit.sum(), len(xy)), dtype=bool)
                cell, point = shapely.STRtree(shapely.points(points @ axes.T)).query(old.shadow, predicate="covers")
                expected[old.cells[cell], point] = True
                _, actual = reflection._point_shadows(reflection.cached_scene(solids), (tilt, az, (n, u, v)),
                                                     points, None, solids, QUIET)
                np.testing.assert_array_equal(actual, expected)

    def test_reflected_points_under_rotated_rows_match_the_projected_union(self):
        import shapely
        from meridiana.core.energy.year_progress import QUIET

        _, u, v = nearshade.plane_axes(0, -30)
        panels = [nearshade.Solid(panel(6.2 * x * u + 2.5 * y * v + .15 * reflection.UP, 15, -30), panel=True)
                  for x in range(5) for y in range(4)]
        solids = panels + nearshade.prism([(-2, -2), (6, -2), (6, 6), (-2, 6)], 0, 3)
        self.assertEqual(len(list(nearshade.panel_rows(solids))), 1)
        needed = np.zeros((len(nearshade.ELEVATIONS), len(nearshade.AZIMUTHS)), dtype=bool)
        needed[::4, ::6] = True
        sun, lit = nearshade._lit_suns(reflection.UP, needed)
        edge = panels[0].corners[0]
        boundary = edge - sun[lit][0] * edge[2] / sun[lit][0, 2]
        points = np.vstack([boundary, [x * u + y * v for x in range(-4, 30) for y in range(-2, 12)]])
        union = nearshade._cast(solids, 0., 0., 0., None, needed, 0.)
        expected = np.zeros((lit.sum(), len(points)), dtype=bool)
        # Even at zero tilt, the local basis differs from world XY by a few ulps at shared edges.
        axes = np.stack(nearshade.plane_axes(0, 0)[1:])
        cell, point = shapely.STRtree(shapely.points(points @ axes.T)).query(union.shadow, predicate="covers")
        expected[union.cells[cell], point] = True
        _, actual = reflection._point_shadows(reflection.scene_of(solids), reflection._axes(reflection.UP),
                                              points, needed, solids, QUIET)
        np.testing.assert_array_equal(actual, expected)

    def test_cancelled_reflected_projection_restarts_without_a_partial_table(self):
        from meridiana.core.compute import resources
        from meridiana.core.energy.year_progress import Detail

        solids = [nearshade.Solid(panel((x, 0, 2), 20, 0), panel=True) for x in (0, 2)]
        scene = reflection.cached_scene(solids)
        points = np.column_stack((np.linspace(-2, 2, 16), np.zeros(16), np.zeros(16)))
        args = (scene, reflection.UP, points, np.ones((2, 16)), None, np.zeros(16, dtype=int), 1)
        events = []

        def stop(done, total, what):
            if done == 1:
                raise resources.Stopped()

        with self.assertRaises(resources.Stopped):
            reflection._solar_table(*args, Detail(stop))
        record = Detail(lambda done, total, what: events.append((done, total)))
        completed = reflection._solar_table(*args, record)
        self.assertIn((len(solids), len(solids)), events)
        events.clear()
        self.assertIs(reflection._solar_table(*args, record), completed)
        self.assertFalse(events)

    @classmethod
    def setUpClass(cls):
        p = capannone()
        with tempfile.TemporaryDirectory() as tmp:
            recorded_weather(p, Path(tmp))
            cls.weather = pipeline.weather_of(p, Path(tmp))
        cls.sun = sun_path(cls.weather)
        cls.losses = system.losses_of(p)

    def transfer(self, scene, face, tilt, az):
        incoming, glass = reflection.irradiance(scene, face[None], tilt, az, self.weather, self.sun, self.losses)
        self.assertTrue(np.all(glass >= 0))
        self.assertTrue(np.all(glass <= incoming + 1e-7))
        return incoming.sum() / 1000

    def test_free_ground(self):
        tilt = 30
        scene = reflection.cached_scene([])
        free = self.transfer(scene, panel([0, 0, 0.2], tilt, 0), tilt, 0)
        expected = self.weather.data.ghi.sum() / 1000 * self.losses.albedo * (1 - np.cos(np.radians(tilt))) / 2
        self.assertAlmostEqual(free, expected, delta=0.1)

    def test_lower_receiver_sees_exposed_wall_upper_sees_roof_and_ground(self):
        upper = panel([0, 0.5, 3.2], 30, 0)
        lower = panel([0, -0.5, 0.2], 30, 180)
        solids = nearshade.prism([(-12, 0), (12, 0), (12, 16), (-12, 16)], 0, 3)
        scene = reflection.cached_scene(solids + [nearshade.Solid(x, panel=True) for x in (upper, lower)])
        self.assertAlmostEqual(self.transfer(scene, upper, 30, 0), 19.380, delta=0.25)
        self.assertAlmostEqual(self.transfer(scene, lower, 30, 180), 97.301, delta=1.0)

    def test_east_west_edge_and_interior(self):
        slope = 30
        c = np.cos(np.radians(slope))
        faces = [
            (panel([ridge + sign * 2 * c, 0, 0.2], slope, az), az)
            for ridge in np.array([-1, 0, 1]) * (4 * c + 0.5)
            for sign, az in ((1, -90), (-1, 90))
        ]
        scene = reflection.cached_scene([nearshade.Solid(face, panel=True) for face, _ in faces])
        val = [self.transfer(scene, face, slope, az) for face, az in faces]
        np.testing.assert_allclose(val, [4.218, 19.201, 4.245, 4.209, 19.195, 4.185], rtol=0, atol=0.32)

    def test_grouping_preserves_the_physical_receiver_and_albedo_only_scales_flux(self):
        faces = np.array([panel([0, 0, 0.2], 30, 0), panel([0, 4, 0.2], 30, 0)])
        scene = reflection.cached_scene([nearshade.Solid(face, panel=True) for face in faces])
        together, _ = reflection.irradiance(scene, faces, 30, 0, self.weather, self.sun, self.losses)
        for i, face in enumerate(faces):
            alone, _ = reflection.irradiance(
                scene, face[None], 30, 0, self.weather, self.sun, replace(self.losses, albedo=0.4)
            )
            np.testing.assert_allclose(alone[0], 2 * together[i], atol=1e-6)

    def test_map_and_simulation_use_the_same_reflection_and_caches_follow_geometry(self):
        p = capannone()
        spec = system.arrays_of(p, jobs.layout_of(p)[0])[0]
        lower = panel([0, -0.5, 0.2], 30, 180)
        centre = lower.mean(axis=0)
        pm = PlacedModule(0, 0, 0, lower[:, :2].tolist(), tuple(centre[:2]), centre[2], 30, 180, key="lower")
        body = nearshade.prism([(-12, 0), (12, 0), (12, 16), (-12, 16)], 0, 3)
        screens = [nearshade.Solid(face, panel=True) for face in (lower, panel([0, 0.5, 3.2], 30, 0))]
        a = replace(spec, placed=[pm], tilt=30, azimuth=180, panels=screens, obstacles=body, reflectors=[], modules=1)
        ap = _first_pass(self.weather, [a], None, self.losses, None).per_array[0]
        self.assertAlmostEqual(ap.module_ground_year[0], 97.301, delta=1)
        light = im.prepare(self.weather, self.losses)
        vals = im.module_values(light, ap)
        self.assertAlmostEqual(vals.year[0], ap.g_near.sum() / 1000, places=5)
        key = irradiance_job.modules_key(light, [a])
        moved = replace(pm, z=pm.z + 0.5)
        self.assertNotEqual(key, irradiance_job.modules_key(light, [replace(a, placed=[moved])]))
        self.assertNotEqual(key, irradiance_job.modules_key(light, [replace(a, obstacles=[])]))
        brighter = im.prepare(self.weather, replace(self.losses, albedo=0.4))
        self.assertNotEqual(key, irradiance_job.modules_key(brighter, [a]))

    def test_cohorts_on_processes_give_the_same_bits_and_one_rising_count(self):
        """10/12/2026: the reflected light of 1109 modules took about 20 minutes on one processor, and its bar went
        back at every cohort (a count of solids inside the count of modules), so the time left was the inner one's."""
        from unittest.mock import patch

        from meridiana.core.compute import resources
        from meridiana.core.energy.year_progress import Detail

        self.addCleanup(resources.shutdown)
        faces = np.array([panel([x, y, 0.2], 30, 0) for x in range(-15, 16, 6) for y in (0, 4, 8)])[:17]
        body = nearshade.prism([(-20, 12), (20, 12), (20, 16), (-20, 16)], 0, 4)
        scene = reflection.cached_scene(body + [nearshade.Solid(face, panel=True) for face in faces])
        runs = []
        for workers, cached in ((1, False), (2, False), (2, True)):
            if not cached:
                reflection._CACHED.clear()
            hits, counts = reflection._CACHED.hits, []
            with patch.object(nearshade, "modules_corners", return_value=faces):
                runs.append(reflection.modules(
                    scene, [None] * len(faces), 30, 0, self.weather, self.sun, self.losses, None, None,
                    electrical=True, workers=workers, detail=Detail(lambda done, total, what, counts=counts: counts.append(done))))
            with self.subTest(workers=workers, cached=cached):
                self.assertEqual(counts, [0, 8, 16, 17])
                # the terms made in the processes are kept here: the second pass of the year finds them
                self.assertEqual(reflection._CACHED.hits - hits, 3 if cached else 0)
        for serial, *parallel in zip(*runs, strict=True):
            for other in parallel:
                np.testing.assert_array_equal(serial, other)

    def test_map_memory_is_bounded_and_production_keeps_only_one_hourly_matrix(self):
        from unittest.mock import patch
        from types import SimpleNamespace

        count, hours = 10_000, 8760
        with patch.object(reflection.resources, "room", return_value=32 * 2**20):
            self.assertEqual(reflection._receiver_batch(count, hours, False, 0), reflection.COHORT)
            with self.assertRaises(MemoryError):
                reflection._receiver_batch(count, hours, True, 0)
        # 19/12/2026: a PC with less than the reserve free has no room at all; the map's modules, which keep no
        # matrix, go on in whole cohorts instead of being refused, the production's matrix is still refused
        with patch.object(reflection.resources, "room", return_value=0):
            self.assertEqual(reflection._receiver_batch(102, hours, False, 0), reflection.COHORT)
            with self.assertRaises(MemoryError):
                reflection._receiver_batch(102, hours, True, 0)
        count, hours = 26, 48
        shape = (count, hours)
        corners = np.repeat(np.eye(4, 3)[None], count, axis=0)
        corners[:, :, 0] += np.arange(count)[:, None]
        meteo = SimpleNamespace(data=np.empty(hours))
        sun = SimpleNamespace(azimuth=np.zeros(hours), elevation=np.full(hours, 30.0))
        scene = SimpleNamespace(mark=b"memory")
        empty = np.empty

        def cohort(_job, item):
            part, _terms = item
            profile = np.broadcast_to(part[:, 0, 0, None], (len(part), hours)).astype(np.float32)
            return None, profile, profile * np.float32(0.9), 0.0

        for electrical in (False, True):
            stored = []

            def allocate(dims, *args, stored=stored, **kwargs):
                if dims == shape:
                    stored.append(dims)
                return empty(dims, *args, **kwargs)

            with (
                patch.object(nearshade, "modules_corners", return_value=corners),
                patch.object(reflection, "_cohort", side_effect=cohort),
                patch.object(reflection.np, "empty", side_effect=allocate),
            ):
                raw, glass, annual, diff = reflection.modules(
                    scene, [None] * count, 30, 0, meteo, sun, self.losses, None, None, electrical=electrical,
                    workers=1,
                )
            self.assertEqual(len(stored), int(electrical))
            np.testing.assert_allclose(raw.mean(), corners[:, 0, 0].mean())
            np.testing.assert_allclose(annual, corners[:, 0, 0] * hours / 1000)
            if electrical:
                np.testing.assert_allclose(diff.mean(axis=0), 0, atol=1e-6)
            else:
                self.assertIsNone(diff)
