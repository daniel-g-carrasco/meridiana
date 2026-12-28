"""Cross-country checks, including the three ways a designer reads the same result."""
import json
from types import SimpleNamespace
import unittest

from meridiana.app.profiles import registry as app
from meridiana.app.session import ProjectSession
from meridiana.core.model.model import Project, Site
from meridiana.core.rules import checks, registry
from meridiana.core.rules.profiles.national import Choice, Limit
from meridiana.gui.backend.properties_schema import Schema, site_schema


SITES = {
    "at": (48.21, 16.37), "be": (50.85, 4.35), "ch": (46.95, 7.45),
    "de": (48.14, 11.57), "es": (40.42, -3.70), "fr": (48.86, 2.35),
    "gb": (51.51, -0.13), "nl": (52.37, 4.89), "pt": (38.72, -9.14),
}


class NationalIntegration(unittest.TestCase):
    def test_sites_fields_evidence_and_scoped_assistant(self):
        from meridiana.app.mcp.contracts import REGISTRY
        self.assertCountEqual(SITES, registry.DECLARED_IDS)
        for key, coords in SITES.items():
            with self.subTest(key=key):
                project = Project(site=Site(*coords))
                self.assertEqual(project.regulatory_profile, key)
                policy = registry.get(key)
                self.assertEqual(policy.id, key)
                registry.validate_timezone(registry.effective_timezone(project))
                self.assertIn(key, REGISTRY["search_manual"].schema["properties"]["profile_id"]["enum"])
                schema = Schema(profile_id=key)
                site_schema(schema, project)
                fields = [f for section in schema.sections for f in section["fields"] if f["id"].startswith("rules.")]
                self.assertEqual([f["id"] for f in fields], ["rules." + f.key for f in policy.country.visible({})])
                self.assertTrue(fields)
                items = policy.rule_items(policy.facts(project))
                self.assertTrue(any(x.level == "warn" for x in items))
                self.assertTrue(all(x.source and x.level in {"warn", "info"} for x in items))
                gathered = checks.gather(project, {}, {})
                self.assertTrue(all(x in gathered for x in items))
                result = app.get(key).read_rules(SimpleNamespace(project=project), None, "")
                report = json.loads(result.content)
                self.assertEqual(report["scope"], policy.text("scope"))
                expected = [dict(level=x.level, source=x.source, text=x.text) for x in items]
                for row, field in zip(expected[:len(fields)], fields, strict=True):
                    row["rule_id"] = field["id"].removeprefix("rules.")
                self.assertEqual(report["checks"], expected)

    def test_references_and_country_scope_reach_both_report_formats(self):
        from meridiana.app import jobs
        from meridiana.app.report.compose import compose
        from _fixtures import capannone

        project = capannone()
        for key in SITES:
            project.choose_profile(key)
            layouts, _, _ = jobs.layout_of(project)
            policy = registry.get(key)
            data = {"results": layouts, "rules_facts": policy.facts(project, layouts),
                    "checks": checks.gather(project, layouts, {})}
            first = next(x for x in policy.rule_items(data["rules_facts"]) if x.level == "warn")
            for template in ("complete", "compact"):
                with self.subTest(country=key, template=template):
                    project.report = {"template": template}
                    doc = compose(project, data).document
                    self.assertIn(registry.names()[key], str(doc["cover"] or doc["head"]))
                    self.assertIn(policy.text("scope"), str(doc["body"]))
                    if template == "complete":
                        self.assertTrue(first.source in str(doc["body"]), first.source)

    def test_registered_conditions_cannot_refer_to_hidden_or_unknown_answers(self):
        for key in SITES:
            country = registry.get(key).country
            declared = {}
            for spec in (*country.fields, *country.notes):
                for name, codes in spec.when:
                    self.assertIsInstance(declared[name], Choice)
                    self.assertLessEqual(set(codes.split("|")), set(declared[name].options))
                self.assertTrue(spec.source)
                if isinstance(spec, (Choice, Limit)):
                    self.assertNotIn(spec.key, declared)
                    self.assertTrue(spec.key.startswith(key + "_"))
                    declared[spec.key] = spec
                    invalid = (True, [], "unknown") if isinstance(spec, Choice) else (True, -2, float("nan"), "1")
                    for value in invalid:
                        with self.assertRaises(ValueError):
                            country.validate({spec.key: value})
                    if isinstance(spec, Limit):
                        self.assertIn(spec.result(spec.threshold).level, {"warn", "info"} if spec.advisory else {"ok", "fail"})

    def test_assistant_rule_identifier_selects_a_declared_measurement(self):
        host = SimpleNamespace(project=Project(regulatory_profile="es"))
        def read(key):
            return app.get("es").read_rules(host, None, key)
        self.assertTrue(read("es_power").error)
        host.project.rules.update(es_mode="comp")
        for value, level in ((None, "warn"), (90, "ok"), (120, "fail")):
            if value is not None:
                host.project.rules["es_power"] = value
            result = read("es_power")
            self.assertFalse(result.error)
            data = json.loads(result.content)
            self.assertEqual([(i["rule_id"], i["level"]) for i in data["checks"]], [("es_power", level)])
            self.assertEqual([(i["id"], i["value"]) for i in data["declarations"]], [("es_power", value)])
        self.assertFalse(read("es_mode").error)
        self.assertFalse(read(data["checks"][0]["source"]).error)
        self.assertTrue(read("unknown_id").error)

    def test_assistant_shows_the_answers_only_for_active_branches(self):
        host = SimpleNamespace(project=Project(regulatory_profile="es"))
        def answers():
            outcome = app.get("es").read_rules(host, None, "")
            return {r["id"]: r["value"] for r in json.loads(outcome.content)["declarations"]}
        host.project.rules.update(es_exemption="apply", es_span="over", es_group=44)
        self.assertNotIn("es_group", answers())
        for case in ("new", "change"):
            host.project.rules["es_roof"] = case
            self.assertEqual(answers()["es_roof"], case)
            self.assertEqual(answers()["es_group"], 44)

    def test_switch_persist_and_undo(self):
        session = ProjectSession(Project(site=Site(*SITES["es"])))
        first = registry.get("es").country.visible({})[0]
        self.assertIsInstance(first, Choice)
        value = next(iter(first.options))
        session.edit("Declare", lambda p: p.rules.update({first.key: value}))
        session.edit("Move", lambda p: p.set_site(Site(*SITES["gb"])))
        self.assertEqual(session.project.regulatory_profile, "gb")
        restored = Project.from_json(session.project.to_json())
        self.assertEqual(restored.regulatory_profile, "gb")
        self.assertEqual(restored.rules[first.key], value)
        session.undo.undo()
        self.assertEqual(session.project.regulatory_profile, "es")
        self.assertEqual(session.project.rules[first.key], value)
        session.undo.redo()
        self.assertEqual(session.project.regulatory_profile, "gb")

    def test_no_overseas_guess_or_cross_border_fallback(self):
        for coords in [(28.12, -15.44), (37.74, -25.67), (4.94, -52.33), (12.16, -68.28), (53.34, -6.26)]:
            with self.subTest(site=coords):
                self.assertEqual(registry.at_site(*coords), "generic")

    def test_plant_handles_absent_and_partial_design_temperatures(self):
        from meridiana.core.energy import plant
        from meridiana.gui.backend.plant_presenter import present
        for profile in ("generic", "pl", *SITES):
            with self.subTest(profile=profile):
                project = Project(regulatory_profile=profile)
                data = present(plant.build(project, {}), project)
                self.assertEqual(data["temperatures"], "– / – / – °C")
                self.assertTrue(data["conditionsText"])
                project.energy["t_min"] = -6
                data = present(plant.build(project, {}), project)
                self.assertEqual(data["temperatures"].count("–"), 1)
                self.assertIn("-6", data["temperatures"])
