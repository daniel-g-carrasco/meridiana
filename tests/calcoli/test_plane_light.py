"""The light on a plane before the obstacles (study 45, package 1): the first pass keeps its three parts (direct with
circumsolar, sky, ground) after the horizon and the rows, the obstacles act on them as on the year, and plane_light,
the same steps on a plane without modules, gives the year's own light.

Two kinds of array, each with its own contract:
- without the modules' own geometry (no panels, no reflectors: infinite rows, the ground of a free plane) the three
  parts are the light after the rows and add up to it to the last bit (PlaneLight, the arrays stripped of both);
- with it, as the layout gives them (finite shadows module by module and one reflection from the surfaces in view),
  the direct and the sky parts stay those of the free plane, because the map applies each module's own shadow to
  them, the ground part is what the surfaces in view reflect, and the light after the rows is the parts with the
  mean shadow of the modules (FiniteLight)."""

import dataclasses
import unittest

import numpy as np

import _setup  # noqa: F401
from _fixtures import clear_sky_meteo, mixed

from meridiana.app import jobs
from meridiana.core.energy import system
from meridiana.core.energy.meteo import Horizon
from meridiana.core.energy.pedigree import Source
from meridiana.core.energy.simulate import Losses, _first_pass, plane_light, sun_path

METEO = clear_sky_meteo()
# a horizon that hides some sun and some sky, so that the far shading is not a factor of 1
HORIZON = Horizon(np.array([0.0, 90.0, 180.0, 270.0]), np.array([12.0, 6.0, 9.0, 4.0]), Source("input", "hills"))


def laid_arrays():
    """The arrays of the mixed project as the layout gives them, and its losses."""
    project = mixed()                           # the shed's tilted rows with obstacles, a gable pitch with a chimney
    results = jobs.layout_of(project)[0]
    return system.arrays_of(project, results), system.losses_of(project)


class PlaneLight(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        laid, cls.losses = laid_arrays()
        # without the modules' own geometry: the rows as infinite rows, the ground as a free plane's
        cls.arrays = [dataclasses.replace(a, panels=None, reflectors=None) for a in laid]
        cls.first = _first_pass(METEO, cls.arrays, None, cls.losses, HORIZON)
        cls.passes = {ap.a.key: ap for ap in cls.first.per_array}

    def test_the_cases_are_there(self):
        self.assertTrue(self.losses.use_horizon and self.losses.use_near)
        self.assertTrue(any(ap.a.rows > 1 for ap in self.first.per_array), "an array with rows")
        self.assertTrue(any(ap.a.rows <= 1 for ap in self.first.per_array), "an array without rows")
        self.assertTrue(any(ap.near is not None for ap in self.first.per_array), "an array with obstacles")
        self.assertTrue(all(ap.a.panels is None and ap.a.reflectors is None for ap in self.first.per_array))

    def test_the_three_parts_add_up_to_the_light_after_the_rows(self):
        for ap in self.first.per_array:
            with self.subTest(array=ap.a.key):
                self.assertTrue(np.array_equal(ap.beam_rows + ap.sky_rows + ap.ground_rows, ap.g_rows))

    def test_the_obstacles_act_on_the_three_parts_as_on_the_year(self):
        # what the map will do with them: the direct part loses the obstacles' shade, the sky what they hide
        for ap in self.first.per_array:
            with self.subTest(array=ap.a.key):
                if ap.near is None:
                    self.assertTrue(np.array_equal(ap.g_near, ap.g_rows))
                    continue
                near = ap.beam_rows * (1.0 - ap.f_obst) + ap.sky_rows * ap.near.sky + ap.ground_rows
                self.assertTrue(np.array_equal(near, ap.g_near))
                self.assertTrue(np.array_equal(ap.beam_left, ap.beam_rows * (1.0 - ap.f_obst)))

    def test_plane_light_is_the_years_light_on_a_plane_without_rows(self):
        flat = [ap for ap in self.first.per_array if ap.a.rows <= 1]
        for ap in flat:
            for sun in (None, sun_path(METEO, HORIZON)):
                with self.subTest(array=ap.a.key, shared_sun=sun is not None):
                    light = plane_light(METEO, ap.a.tilt, ap.a.azimuth, self.losses, HORIZON, sun=sun)
                    self.assertTrue(np.array_equal(light.beam, ap.beam_rows))
                    self.assertTrue(np.array_equal(light.sky, ap.sky_rows))
                    self.assertTrue(np.array_equal(light.ground, ap.ground_rows))
                    self.assertTrue(np.array_equal(light.beam + light.sky + light.ground, ap.g_far))
                    self.assertEqual((light.dome, light.alb), (ap.dome, ap.alb))
                    self.assertLess(light.dome, 1.0)        # the horizon took part of the sky

    def test_the_rows_act_on_the_planes_light(self):
        for ap in (ap for ap in self.first.per_array if ap.a.rows > 1):
            with self.subTest(array=ap.a.key):
                light = plane_light(METEO, ap.a.tilt, ap.a.azimuth, self.losses, HORIZON)
                self.assertTrue(np.array_equal(light.beam + light.sky + light.ground, ap.g_far))
                self.assertTrue(np.array_equal(ap.beam_rows, light.beam * (1.0 - ap.shaded)))
                self.assertTrue(np.array_equal(ap.sky_rows, light.sky * (1.0 - ap.sky_mask)))
                self.assertTrue(np.all(ap.ground_rows <= light.ground))
                self.assertEqual(1.0 - ap.ground_rows.sum() / light.ground.sum(), ap.ground_lost)
                self.assertGreater(ap.ground_lost, 0.0)

    def test_without_the_horizon_in_the_losses_the_plane_sees_the_whole_sky(self):
        losses = Losses.from_dict({"use_horizon": False})
        light = plane_light(METEO, 30.0, 0.0, losses, HORIZON)
        open_sky = plane_light(METEO, 30.0, 0.0, losses)
        self.assertEqual((light.dome, light.alb), (1.0, 1.0))
        self.assertTrue(np.array_equal(light.beam, open_sky.beam))
        self.assertTrue(np.array_equal(light.beam, light.poa_beam + light.circum))


class FiniteLight(unittest.TestCase):
    """The arrays with their modules' geometry: finite shadows and one reflection."""

    @classmethod
    def setUpClass(cls):
        cls.arrays, cls.losses = laid_arrays()
        cls.first = _first_pass(METEO, cls.arrays, None, cls.losses, HORIZON)

    def test_the_cases_are_there(self):
        self.assertTrue(self.losses.use_horizon and self.losses.use_near and self.losses.albedo)
        self.assertTrue(all(ap.a.panels is not None and ap.a.reflectors is not None and ap.a.placed
                            for ap in self.first.per_array))
        self.assertTrue(any(ap.a.rows > 1 for ap in self.first.per_array), "an array with rows")
        self.assertTrue(any(ap.a.rows <= 1 for ap in self.first.per_array), "an array without rows")
        self.assertTrue(all(ap.near is not None and ap.near.panels is not None for ap in self.first.per_array))

    def test_the_direct_and_sky_parts_are_the_free_planes(self):
        # the map reads them and applies the shadow of each module: they must not carry the mean shadow already
        for ap in self.first.per_array:
            for sun in (None, sun_path(METEO, HORIZON)):
                with self.subTest(array=ap.a.key, shared_sun=sun is not None):
                    light = plane_light(METEO, ap.a.tilt, ap.a.azimuth, self.losses, HORIZON, sun=sun)
                    self.assertTrue(np.array_equal(light.beam, ap.beam_rows))
                    self.assertTrue(np.array_equal(light.sky, ap.sky_rows))
                    self.assertTrue(np.array_equal(light.beam + light.sky + light.ground, ap.g_far))
                    self.assertEqual((light.dome, light.alb), (ap.dome, ap.alb))

    def test_the_light_after_the_rows_is_the_parts_with_the_modules_mean_shadow(self):
        for ap in self.first.per_array:
            with self.subTest(array=ap.a.key):
                after = ap.beam_rows * (1 - ap.shaded) + ap.sky_rows * (1 - ap.sky_mask) + ap.ground_rows
                self.assertTrue(np.array_equal(after, ap.g_rows))
                self.assertTrue(np.all((ap.shaded >= 0.0) & (ap.shaded <= 1.0)))
                self.assertGreater(ap.shaded.max(), 0.0)        # the modules do shade one another at some hour
                self.assertTrue(0.0 < ap.sky_mask < 1.0)
                self.assertTrue(np.all(ap.g_rows <= ap.beam_rows + ap.sky_rows + ap.ground_rows))

    def test_the_ground_part_is_what_the_surfaces_in_view_reflect(self):
        for ap in self.first.per_array:
            with self.subTest(array=ap.a.key):
                light = plane_light(METEO, ap.a.tilt, ap.a.azimuth, self.losses, HORIZON)
                self.assertTrue(np.all(ap.ground_rows >= 0.0))
                self.assertFalse(np.array_equal(ap.ground_rows, light.ground))
                # the change from the free plane's ground, as the record of the rows says it
                self.assertEqual(float(1 - ap.ground_rows.sum() / light.ground.sum()), ap.ground_lost)
                self.assertEqual(float(ap.ground_rows.sum() / 1000), ap.example["reflected_year"])
                self.assertEqual(float((ap.ground_rows - light.ground).sum() / 1000), ap.example["reflection_change"])

    def test_the_obstacles_act_on_the_three_parts_as_on_the_year(self):
        # the shadow of the obstacles and of the modules together, on the free plane's parts
        for ap in self.first.per_array:
            with self.subTest(array=ap.a.key):
                near = ap.beam_rows * (1.0 - ap.f_obst) + ap.sky_rows * ap.near.sky + ap.ground_rows
                self.assertTrue(np.array_equal(near, ap.g_near))
                self.assertTrue(np.array_equal(ap.beam_left, ap.beam_rows * (1.0 - ap.f_obst)))
                self.assertTrue(np.all(ap.g_near <= ap.g_rows))


if __name__ == "__main__":
    unittest.main()
