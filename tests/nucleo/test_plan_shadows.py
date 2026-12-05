import unittest

import _setup  # noqa: F401  (src on the path)

from meridiana.core.model import model
from meridiana.app.view.plan_shadows import shadow_paths


class ShadowTest(unittest.TestCase):
    def test_cube_at_45_degrees_has_one_height_of_shadow_to_north(self):
        p=model.Project()
        p.buildings.append(model.Building(id='b1',name='Cube',height=10,
                           footprint=[[0,0],[10,0],[10,10],[0,10]]))
        paths=shadow_paths(p,180,45)
        self.assertEqual(len(paths),1)
        self.assertAlmostEqual(paths[0]['area'],200.)
        self.assertAlmostEqual(paths[0]['bounds'][3],20.)
        self.assertIn('-20',paths[0]['path'])
        self.assertEqual(shadow_paths(p,180,0),[])

    def test_non_finite_solar_position_is_refused(self):
        with self.assertRaises(ValueError):
            shadow_paths(model.Project(),0,float('nan'))


if __name__=='__main__':
    unittest.main()


class ShadowJobTest(unittest.TestCase):
    def test_the_job_gives_the_shadows_of_the_project_it_is_sent(self):
        import importlib
        from meridiana.app import shadow_job
        from meridiana.app.session import ProjectSession
        p = model.Project()
        p.buildings.append(model.Building(id='b1', name='Cube', height=10, footprint=[[0, 0], [10, 0], [10, 10], [0, 10]]))
        options = {'azimuth': 180., 'elevation': 45.}
        module, name = shadow_job.KIND.run.split(':')
        run = getattr(importlib.import_module(module), name)
        self.assertEqual(run(shadow_job.request(ProjectSession(p).photo(), options), None), shadow_paths(p, **options))
