"""The irradiance map (study 45, package 3): the same numbers as the engine. The tiles of a roof read by the map are
those shading() gives when the tiles are laid as modules; the modules' figures average to the year's irradiance of
their array; a coarse tile is the mean of the fine ones it holds; the cap on the tiles raises the step; the key moves
with what makes the figures and only with that; a stop asked stops the reading."""

import unittest

import numpy as np

import _setup  # noqa: F401
from _fixtures import capannone, clear_sky_meteo, mixed

from meridiana.app import jobs
from meridiana.core.compute import resources
from meridiana.core.energy import irradiance_map as im
from meridiana.core.energy import nearshade, system
from meridiana.core.energy.simulate import _first_pass

METEO = clear_sky_meteo()


class Tile:
    """A tile laid as a module (layout.PlacedModule's fields that nearshade reads)."""

    def __init__(self, c3, key, tilt, azimuth):
        self.corners = [(float(x), float(y)) for x, y in c3[:, :2]]
        m = c3.mean(axis=0)
        self.centre, self.z, self.tilt, self.azimuth, self.key = (float(m[0]), float(m[1])), float(m[2]), tilt, azimuth, key


def as_modules(surface, grid):
    n, e1, e2 = nearshade.plane_axes(surface.tilt, surface.azimuth)
    out = []
    for i, (u0, v0, u1, v1) in enumerate(grid.rects):
        c3 = np.array([u * e1 + v * e2 + surface.d * n for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))])
        out.append(Tile(c3, str(i), surface.tilt, surface.azimuth))
    return out


class ImportedModels(unittest.TestCase):
    """R772 (Daniel 27/11/2026, «alcune aree da modelli ifc non prendono i colori dell'irraggiamento»): the roofs of the
    bodies of a model of several bodies were never coloured, those of a model of one body were. They are coloured as
    any roof, but for the bodies nobody would lay on (imported.aside, the tree's «Other bodies»)."""

    @staticmethod
    def imported(name: str, drawn_on: str | None = None):
        from pathlib import Path

        from meridiana.app.exchange import ifc_import, ifc_read, ifc_worker
        from meridiana.core.model import model
        if not ifc_read.available():
            raise unittest.SkipTest("ifcopenshell is not installed")
        sample = Path(__file__).resolve().parents[1] / "data" / "ifc" / name
        found = ifc_worker.read(str(sample), "direct", lambda f, w: None, None, None)
        project = model.Project()
        ifc_import.apply(project, ifc_import.plan(found, project, "origin", None, name="t", source_name="t.ifc"))
        if drawn_on is not None:
            b = project.building(drawn_on)
            project.subfields.append(model.SubField(id="s_drawn", name="Drawn", ring=list(b.footprint), building=b.id))
        return project, {s.id for s in im.surfaces_of(project, jobs.layout_of(project)[0])}

    def test_the_roofs_of_a_model_of_several_bodies(self):
        project, surfaces = self.imported("solai-interni.ifc")
        self.assertTrue(all(b.group for b in project.buildings))
        # the three roofs; the slab of 3,6 x 5,8 m in the recess of the U holds fewer than 7 modules
        self.assertEqual(surfaces, {"b1:0", "b2:0", "b3:0"})

    def test_a_body_nobody_lays_on_until_the_designer_draws_on_it(self):
        _project, surfaces = self.imported("vetrata-inclinata.ifc")
        self.assertEqual(surfaces, {"b1:0"})                    # the 35 degree glazing is aside
        _project, surfaces = self.imported("vetrata-inclinata.ifc", drawn_on="b2")
        self.assertEqual(surfaces, {"b1:0", "b2:0"})


class IrradianceMap(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.project = mixed()
        cls.results = jobs.layout_of(cls.project)[0]
        cls.losses = system.losses_of(cls.project)
        cls.light = im.prepare(METEO, cls.losses)
        cls.surfaces = {s.id: s for s in im.surfaces_of(cls.project, cls.results)}
        cls.roof = cls.surfaces["b1:0"]             # the shed's flat roof: parapet, smoke vent, plant

    def test_the_surfaces(self):
        # the shed (flat), the house (gable), the villa (hip), the shelter (mono-pitch)
        self.assertEqual(set(self.surfaces), {"b1:0", "b10:0", "b10:1", "b10:2", "b10:3", "b11:0", "b9:0", "b9:2"})
        self.assertEqual({k for k, s in self.surfaces.items() if s.modules}, {"b1:0", "b9:0"})
        self.assertIsNotNone(self.roof.under)                   # the plant stands on it
        self.assertTrue(all(s.solids and s.weight > 0 for s in self.surfaces.values()))

    def test_the_map_reads_what_the_engine_gives_the_tiles(self):
        for sid in ("b1:0", "b9:0"):
            with self.subTest(surface=sid):
                s = self.surfaces[sid]
                grid = im.grid_of(s, 1.0)
                shadows = im.cast_surface(self.light, s, grid)
                ref = nearshade.shading(as_modules(s, grid), s.solids, s.tilt, s.azimuth, self.light.needed, (1, 1), 0)
                got = np.concatenate([t for _start, t in nearshade.shares(shadows, grid.rects)])
                self.assertGreater(float(ref.modules.max()), 0.5)
                # shading() makes the rectangles again from the tiles' corners in space, a few 1e-15 m from the
                # grid's: the shares differ by 8e-15 at most (b1:0, 789 values of 1,2 million); with shading()'s own
                # rectangles the light way is identical to the bit (test_nearshade_cast)
                self.assertLessEqual(float(np.abs(got.astype(float) - ref.modules.astype(float)).max()), 1e-12)
                reader = im.surface_reader(self.light, s)
                level = im.read(self.light, reader, shadows, grid)
                expected,_,hrs,baseline = reader.read(ref.modules, ref.panels,reference_values=True)
                ground = im._surface_reflection(self.light, s, grid.rects) - reader.ground
                y,l,_ = im._with_ground(expected, baseline, ground)
                for name, value in zip(("year", "loss", "hours"), (y,l,hrs), strict=True):
                    np.testing.assert_allclose(getattr(level, name).ravel()[grid.index], value, rtol=1e-6, atol=1e-6)
                self.assertTrue(np.isnan(level.year.ravel()[np.setdiff1d(np.arange(level.year.size), grid.index)]).all())

    def test_dense_grid_integrates_the_same_panel_and_increment_areas(self):
        from dataclasses import replace
        surface = self.roof
        coarse = im.grid_of(surface, 2.)
        needed = np.zeros_like(self.light.needed)
        needed[::4, ::6] = True
        needed[7, 45] = True  # a hole whose edge coincides with a tile boundary
        light = replace(self.light, needed=needed)
        old = im.cast_surface(light, surface, coarse)
        compact = im.cast_surface(light, surface, coarse, compact=True)
        self.assertIsInstance(compact, nearshade.GridCast)
        for step in (2., 1., .5):
            grid = im.grid_of(surface, step)
            reference = nearshade.shares(old.panels, grid.rects)
            extra = nearshade.shares(nearshade.obstacle_increment(old), grid.rects)
            batches = nearshade.grid_shares(compact, grid, nearshade.SHARE_CHUNK)
            for (_, total, panels), (_, base), (_, more) in zip(batches, reference, extra, strict=True):
                np.testing.assert_allclose(panels, base, atol=1e-7, rtol=0)
                np.testing.assert_allclose(total, np.minimum(1, base.astype(float) + more), atol=1e-7, rtol=0)

    def test_a_boundary_coincident_hole_uses_its_true_covered_area(self):
        # The fast GEOS rectangular clip can return the complement on this real fixture.
        import shapely
        surface=self.roof
        grid=im.grid_of(surface,1)
        box=np.array([33.,14.,34.,15.])
        tiles=as_modules(surface,grid)
        tile=tiles[np.flatnonzero(np.all(grid.rects==box,axis=1))[0]]
        needed=np.zeros_like(self.light.needed)
        needed[7,45]=True
        shadows=nearshade.cast(surface.solids,surface.tilt,surface.azimuth,surface.d,grid.bounds,needed)
        area=shapely.intersection(shadows.shadow[0],shapely.box(*box)).area
        exact=nearshade.shading([tiles[0],tile,tiles[-1]],surface.solids,surface.tilt,surface.azimuth,needed,(1,1))
        self.assertAlmostEqual(area,.9650498138008904,places=7)
        self.assertAlmostEqual(exact.modules[1,7,45],area,places=6)

    def test_the_modules_average_to_the_years_irradiance(self):
        first = _first_pass(METEO, system.arrays_of(self.project, self.results), None, self.losses, None)
        for ap in first.per_array:
            with self.subTest(array=ap.a.key):
                values = im.module_values(self.light, ap)
                year = float(ap.g_near.sum()) / 1000.0
                self.assertIsNotNone(ap.near)
                self.assertEqual(len(values.year), len(ap.near.keys))
                self.assertLess(abs(float(values.year.astype(float).mean()) - year) / year, 0.0005)    # study 45: 0,05 %
                self.assertAlmostEqual(values.free, float(ap.g_rows.sum()) / 1000.0, places=6)
                self.assertGreater(float(values.loss.max()), 0.0)

    def test_without_obstacles_the_modules_are_the_year(self):
        project = capannone()
        results = jobs.layout_of(project)[0]
        first = _first_pass(METEO, system.arrays_of(project, results), None, system.losses_of(project), None)
        ap = first.per_array[0]
        self.assertIsNotNone(ap.near)
        values = im.module_values(self.light, ap)
        self.assertAlmostEqual(values.year.mean(), float(ap.g_near.sum()) / 1000.0, places=5)
        self.assertFalse(values.loss.any())

    def test_a_coarse_tile_is_the_mean_of_its_fine_tiles(self):
        coarse, fine = im.grid_of(self.roof, 2.0), im.grid_of(self.roof, 0.5)
        shadows = im.cast_surface(self.light, self.roof, coarse)            # one cast for both steps
        reader = im.surface_reader(self.light, self.roof)
        big, small = (im.read(self.light, reader, shadows, g) for g in (coarse, fine))
        ri, ci = coarse.iv * 4 - fine.iv, coarse.iu * 4 - fine.iu         # where the coarse grid starts in the fine
        checked = 0
        for i, j in zip(*np.nonzero(np.isfinite(big.year)), strict=True):
            block = (slice(ri + 4 * i, ri + 4 * i + 4), slice(ci + 4 * j, ci + 4 * j + 4))
            years = small.year[block]
            if years.shape != (4, 4) or not np.isfinite(years).all():
                continue                    # on the border or under an obstacle: not every fine tile is computed
            checked += 1
            for name in ("year", "hours"):
                self.assertAlmostEqual(float(getattr(big, name)[i, j]), float(getattr(small, name)[block].astype(float).mean()),
                                       delta=1e-6 * max(1.0, abs(float(getattr(big, name)[i, j]))) * 4)
        self.assertGreater(checked, 100)
        self.assertGreater(float(np.nanmax(big.loss)), 1.0)

    def test_the_cap_raises_the_step(self):
        grid = im.grid_of(self.roof, 0.5, cap=500)
        self.assertGreater(grid.step, 0.5)
        self.assertEqual(grid.step % 0.5, 0.0)
        self.assertLessEqual(int(grid.inside.sum()), 500)
        self.assertGreater(int(im.grid_of(self.roof, grid.step / 2.0).inside.sum()), 500)

    def test_the_key_moves_with_what_makes_the_figures(self):
        s, grid = self.roof, im.grid_of(self.roof, 1.0)
        key = im.key_of(self.light, s, grid)
        again = im.surfaces_of(self.project, self.results)
        self.assertEqual(im.key_of(self.light, next(x for x in again if x.id == s.id), grid), key)
        far = nearshade.prism([(5000, 5000), (5001, 5000), (5001, 5001)], 0.0, 3.0, "far")
        near = nearshade.prism([(10, 25), (12, 25), (12, 27)], 0.0, 30.0, "tower")
        from dataclasses import replace
        self.assertNotEqual(im.key_of(self.light, replace(s, solids=s.solids + far), grid), key)
        # A distant face cannot cast here, but can change the illumination of a visible reflecting surface.
        self.assertNotEqual(im.key_of(self.light, replace(s, solids=s.solids + near), grid), key)
        self.assertNotEqual(im.key_of(self.light, s, im.grid_of(s, 0.5)), key)
        self.assertNotEqual(im.key_of(im.with_day(self.light, (6, 21)), s, grid), key)
        self.assertNotEqual(im.key_of(im.prepare(METEO, system.Losses.from_dict({"albedo": 0.3})), s, grid), key)

    def test_another_day_reuses_the_cast(self):
        grid = im.grid_of(self.roof, 2.0)
        shadows = im.cast_surface(self.light, self.roof, grid)
        june = im.with_day(self.light, (6, 21))
        december = im.read(self.light, im.surface_reader(self.light, self.roof), shadows, grid)
        summer = im.read(june, im.surface_reader(june, self.roof), shadows, grid)
        self.assertGreater(summer.day_free, december.day_free + 5.0)
        self.assertTrue(np.array_equal(summer.year, december.year, equal_nan=True))

    def test_a_stop_asked_stops_the_reading(self):
        grid = im.grid_of(self.roof, 2.0)
        shadows = im.cast_surface(self.light, self.roof, grid)
        reader = im.surface_reader(self.light, self.roof)
        seen = []

        def progress(done, total):
            seen.append((done, total))
            resources.STOP.set()
        try:
            with self.assertRaises(resources.Stopped):
                im.read(self.light, reader, shadows, grid, chunk=10, progress=progress)
        finally:
            resources.STOP.clear()
        self.assertEqual(seen, [(10, len(grid.rects))])

    def test_the_classes(self):
        loss = np.array([0.0, 1.99, 2.0, 4.9, 5.1, 10.0, 19.9, 39.0, 40.0, 99.0, 100.0, np.nan, -1e-12, 3.0])
        inside = np.ones(len(loss), dtype=bool)
        inside[-2] = False
        under = np.zeros(len(loss), dtype=bool)
        under[-1] = True
        got = im.classes(loss, inside, under)
        self.assertEqual(got.dtype, np.uint8)
        self.assertEqual(got.tolist(), [0, 0, 1, 1, 2, 3, 3, 4, 5, 5, 5, im.OUTSIDE, im.OUTSIDE, im.UNDER])


if __name__ == "__main__":
    unittest.main()
