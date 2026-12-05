"""The year «not up to date» right after opening a project (seen on r17-unita), and what changed when it is (R437)."""
import json
import tempfile
import unittest
from pathlib import Path

import _setup  # noqa: F401

from meridiana.app import jobs
from meridiana.core.model import model
from meridiana.app.session import ProjectSession


def project():
    p = model.Project(name="Year state")
    p.buildings.append(model.Building(id="b1", name="Shed", footprint=[[0, 0], [40, 0], [40, 20], [0, 20]]))
    p.subfields.append(model.SubField(id="s1", name="South", building="b1", filled=True,
                                    ring=[[1, 1], [39, 1], [39, 19], [1, 19]], params={"tilt": 15.0}))
    return p


class YearState(unittest.TestCase):
    def year(self, s, before=None):
        """As the Quick shell does: the year asked at launch, the layouts of the worker, then the year."""
        generation = s.energy_asked(s.expected_layout_keys())      # gui/bridge.py _asked_year
        if before:
            before(s)
        results, keys, _laid = jobs.layout_of(s.project, s.known_layouts())
        s.layout_done(s.generation, results, keys)
        s.energy_done(generation, {"annual_kwh": 1.0})

    def test_the_year_computed_at_opening_is_up_to_date(self):
        s = ProjectSession(project())
        self.assertEqual(s.layout_keys, {})           # opening: no layout in hand when the year is asked
        self.year(s)
        self.assertFalse(s.year_outdated())
        self.assertEqual(s.year_changes(), [])

    def test_a_change_while_the_year_is_computed_leaves_it_out_of_date_and_says_what(self):
        s = ProjectSession(project())

        def change(session):
            session.edit("tilt", lambda p: p.subfields[0].params.update(tilt=25.0))
        self.year(s, before=change)
        self.assertTrue(s.year_outdated())
        self.assertIn("the layout of the modules", s.year_changes())

    def test_out_of_date_always_says_what_changed(self):
        s = ProjectSession(project())
        self.year(s)
        s.edit("strings", lambda p: p.energy.update(losses={"soiling": 3.0}))
        self.assertTrue(s.year_outdated())
        self.assertTrue(s.year_changes())

    def test_an_empty_area_keeps_the_year_and_laying_it_only_changes_the_layout(self):
        s = ProjectSession(project())
        self.year(s)
        key = s.year_fingerprint()
        area = model.SubField("s2", "New area", [[60, 2], [77, 2], [77, 16], [60, 16]])
        s.edit("area", lambda p: p.subfields.append(area))
        self.assertEqual(s.year_fingerprint(), key)
        self.assertFalse(s.energy_stale())
        self.assertFalse(s.year_outdated())
        self.assertEqual(s.year_changes(), [])
        s.edit("lay", lambda p: setattr(p.subfields[1], "filled", True))
        self.assertTrue(s.year_outdated())
        self.assertEqual(s.year_changes(), ["the layout of the modules"])
        self.year(s)
        s.edit("wire", lambda p: p.subfields[1].params.update(inverter=1, mppt=1))
        self.assertEqual(s.year_changes(), ["the inverters"])
        self.year(s)
        s.edit("shade", lambda p: setattr(p.buildings[0], "height", 20))
        self.assertIn("the buildings and the obstacles", s.year_changes())

    def test_a_reopened_project_can_still_read_its_year_kept_with_an_empty_area(self):
        from meridiana.app import report_job, year_key, year_read
        from meridiana.data import year_store

        with tempfile.TemporaryDirectory() as folder:
            cache = Path(folder)
            p = project()
            p.subfields.append(model.SubField("s2", "Outline", [[60, 2], [77, 2], [77, 16]]))
            path = cache / "plant.mer"
            p.save(path)
            s = ProjectSession(model.Project.load(path)[0])
            self.year(s)
            key = s.expected_key()
            old = json.loads(key)
            old["wired"]["s2"] = [None, None]
            legacy = json.dumps(old, sort_keys=True, default=str)
            key_was = year_key.fingerprint(legacy)
            year_store.write(cache, key_was, legacy, {"sim": 12}, s.results, s.layout_keys)
            stored = year_key.stored_key(s.project, key, cache)
            self.assertEqual(stored, legacy)
            blob = year_read.run(year_read.store_request(cache, year_key.fingerprint(stored)), None)
            data = year_store.light_of(blob, stored)
            s.take_year(data["results"], data["layout_keys"], data["energy"])
            self.assertFalse(s.year_outdated())
            self.assertEqual(report_job.year_spec(s, cache)["store"]["key"], legacy)
            s.edit("shade", lambda project: setattr(project.buildings[0], "height", 20))
            self.assertIsNone(year_key.stored_key(s.project, s.expected_key(), cache))


if __name__ == "__main__":
    unittest.main()
