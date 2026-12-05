import unittest

import numpy as np

from _fixtures import capannone_rho
from meridiana.app import jobs
from meridiana.app.report import reports, sun_map


class ReportSunMap(unittest.TestCase):
    def test_template_default_and_override(self):
        project = capannone_rho()
        self.assertTrue(reports.settings(project)["sun_map"])
        project.report = {"template": "compact"}
        self.assertFalse(reports.settings(project)["sun_map"])
        project.report["sun_map"] = True
        self.assertTrue(reports.settings(project)["sun_map"])

    def test_map_uses_the_placed_modules_and_loss_classes(self):
        project = capannone_rho()
        for sf in project.subfields:
            sf.filled = True
        results, _keys, _laid = jobs.layout_of(project)
        arrays = []
        for sf in project.subfields:
            keys = [str(pm.key) for pm in results[sf.id].modules]
            arrays.append({"subfield": sf.id, "keys": keys, "loss": np.full(len(keys), 4.0)})
        sheets = list(sun_map.sheets(project, results, arrays, "amber"))
        self.assertTrue(sheets)
        self.assertTrue(all(svg is not None for _title, svg in sheets))
        self.assertIn(b"2\xe2\x80\x935 %", sheets[0][1])
        self.assertIn(sun_map.loss_colours("amber")[1].encode(), sheets[0][1])
        for array in arrays:
            array["loss"].fill(0.5)
        self.assertTrue(all(svg is None for _title, svg in sun_map.sheets(project, results, arrays, "amber")))
        arrays[0]["keys"].pop()
        self.assertEqual(list(sun_map.sheets(project, results, arrays, "amber")), [])
