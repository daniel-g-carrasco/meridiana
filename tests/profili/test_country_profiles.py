"""Location, persistence and declared Polish building checks."""
import unittest
from pathlib import Path

from meridiana.app.session import ProjectSession
from meridiana.core.model.model import Project, Site
from meridiana.core.rules import checks, registry


class CountryProfiles(unittest.TestCase):
    def test_sites_and_enclaves(self):
        for lat, lon, expected in [(45.46, 9.19, "it"), (38.12, 13.36, "it"),
                                   (52.23, 21.01, "pl"), (48.86, 2.35, "fr"), (35.68, 139.75, "generic"),
                                   (0, 0, "generic"), (43.935, 12.447, "generic"),
                                   (41.9029, 12.4534, "generic")]:
            with self.subTest(lat=lat, lon=lon):
                p = Project(site=Site(lat, lon))
                self.assertEqual(p.regulatory_profile, expected)
                self.assertTrue(p.profile_automatic)

    def test_mode_survives_moves_save_reopen_and_undo(self):
        session = ProjectSession(Project())
        session.edit("Move", lambda p: p.set_site(Site(52.23, 21.01)))
        self.assertEqual(session.project.regulatory_profile, "pl")
        session.edit("Pin", lambda p: p.choose_profile("pl"))
        self.assertFalse(session.project.profile_automatic)
        session.edit("Move", lambda p: p.set_site(Site(0, 0)))
        self.assertEqual(session.project.regulatory_profile, "pl")
        restored = Project.from_json(session.project.to_json())
        self.assertFalse(restored.profile_automatic)
        session.edit("Automatic", lambda p: p.choose_profile("auto"))
        self.assertEqual(session.project.regulatory_profile, "generic")
        self.assertTrue(Project.from_json(session.project.to_json()).profile_automatic)
        session.undo.undo()
        self.assertEqual(session.project.regulatory_profile, "pl")
        self.assertFalse(session.project.profile_automatic)

    def test_old_file_retains_saved_profile_after_move(self):
        path = Path(__file__).parents[1] / "formati/file/progetto-v36.meridiana"
        p, _ = Project.load(path)
        p.set_site(Site(52.23, 21.01))
        self.assertEqual(p.regulatory_profile, "it")
        self.assertFalse(p.profile_automatic)
        p.choose_profile("auto")
        self.assertEqual(p.regulatory_profile, "pl")

    def test_regime_and_rooftop_limits(self):
        p = Project(site=Site(52.23, 21.01))
        policy = registry.for_project(p)
        def items():
            return policy.rule_items(policy.facts(p))
        self.assertIn("394", items()[0].source)
        self.assertEqual(items()[0].level, "warn")
        p.rules.update(pl_regime="earlier")
        self.assertEqual([x.level for x in items()], ["info"])
        p.rules.update(pl_regime="current", pl_roof="multiple", pl_sector_area=1600,
                       pl_sector_span=40, pl_sector_gap=5)
        def sectors():
            return [x.level for x in items() if "§ 306 pkt" in x.source and x.level != "info"]
        self.assertEqual(sectors(), ["ok", "ok", "ok"])
        p.rules.update(pl_sector_area=1600.01, pl_sector_span=40.01, pl_sector_gap=4.99)
        self.assertEqual(sectors(), ["fail", "fail", "fail"])
        p.rules.update(pl_roof="one", pl_sector_span=-1)
        self.assertEqual(sectors(), ["fail", "warn"])
        self.assertTrue(all(x.source for x in items()))
        self.assertTrue(any("§ 306 pkt 2" in x.source for x in checks.gather(p, {}, None)))

    def test_report_and_manual_use_the_selected_profile(self):
        from meridiana.app import jobs
        from meridiana.app.mcp.contracts import REGISTRY
        from meridiana.app.report.compose import compose
        from _fixtures import capannone

        project = capannone()
        project.choose_profile("pl")
        project.rules.update(pl_regime="current", pl_roof="multiple", pl_sector_gap=4)
        layouts, _, _ = jobs.layout_of(project)
        policy = registry.for_project(project)
        data = {"results": layouts, "rules_facts": policy.facts(project, layouts),
                "checks": checks.gather(project, layouts, {})}
        for template in ("complete", "compact"):
            project.report = {"template": template}
            doc = compose(project, data).document
            head = doc["cover"] or doc["head"]
            self.assertIn(registry.names()["pl"], str(head))
            self.assertIn(policy.text("scope"), str(doc["body"]))
        self.assertIn("pl", REGISTRY["search_manual"].schema["properties"]["profile_id"]["enum"])

    def test_rescue_shutdown_alternatives(self):
        p = Project(regulatory_profile="pl", rules={"pl_regime": "current", "pl_roof": "none",
                    "pl_shutdown": "voltage", "pl_dc_voltage": 30, "pl_dc_time": 30})
        policy = registry.for_project(p)
        def reduction():
            return [x.level for x in policy.rule_items(policy.facts(p)) if "§ 304 ust. 1 pkt 1" in x.source]
        self.assertEqual(reduction(), ["fail", "ok"])
        p.rules.update(pl_dc_voltage=29.99, pl_dc_time=30.01)
        self.assertEqual(reduction(), ["ok", "fail"])
        p.rules["pl_shutdown"] = "switch"
        self.assertEqual(reduction(), [])
        p.rules["pl_dc_time"] = float("nan")
        with self.assertRaisesRegex(ValueError, "pl_dc_time"):
            Project.from_json(p.to_json())
