"""Plant declarations follow their variant, including during undo and file I/O."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from meridiana.app.session import ProjectSession
from meridiana.core.model.model import FORMAT_VERSION, Project
from meridiana.core.rules import registry
from meridiana.core.rules.profiles.national import Choice
from meridiana.data.project_archive import FutureVersionError


class VariantDeclarations(unittest.TestCase):
    def assert_compensation(self, project, kw, level):
        self.assertEqual(project.rules["es_power"], kw)
        policy = registry.for_project(project)
        items = policy.rule_items(policy.facts(project))
        self.assertEqual([i.level for i in items if i.level in ("ok", "fail")], [level])

    def test_compensation_keeps_its_own_power_after_switch_save_and_reopen(self):
        project = Project(regulatory_profile="es", rules={"es_mode": "comp", "es_power": 90})
        first = project.variant
        second = project.add_variant("B")
        self.assert_compensation(project, 90, "ok")
        project.rules["es_power"] = 120
        self.assert_compensation(project, 120, "fail")
        project.switch_variant(first)
        self.assert_compensation(project, 90, "ok")
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "variants.mer"
            project.save(path)
            reopened, notice = Project.load(path)
        self.assertIsNone(notice)
        self.assert_compensation(reopened, 90, "ok")
        reopened.switch_variant(second)
        self.assert_compensation(reopened, 120, "fail")

    def test_undo_redo_edit_and_switch_notify_checks(self):
        session = ProjectSession(Project(regulatory_profile="es", rules={"es_mode": "comp", "es_power": 90}))
        first = session.project.variant
        session.edit("Copy", lambda p: p.add_variant("B"))
        topics = session.edit("Resize", lambda p: p.rules.update(es_power=120))
        self.assertTrue({"project:rules", "checks"} <= topics)
        topics = session.edit("Switch", lambda p: p.switch_variant(first))
        self.assertTrue({"project:rules", "checks", "project:variants"} <= topics)
        self.assert_compensation(session.project, 90, "ok")
        session.undo.undo()
        self.assert_compensation(session.project, 120, "fail")
        session.undo.undo()
        self.assert_compensation(session.project, 90, "ok")
        session.undo.redo()
        self.assert_compensation(session.project, 120, "fail")
        session.undo.redo()
        self.assert_compensation(session.project, 90, "ok")

    def test_all_declared_profiles_are_local_even_when_inactive(self):
        shared = {"connection": "BT", "pl_regime": "current", "custom": "keep"}
        project = Project(regulatory_profile="it", rules=dict(shared))
        first = project.variant
        second = project.add_variant("B")
        declarations = {}
        for profile_id in registry.DECLARED_IDS:
            for field in registry.get(profile_id).country.fields:
                declarations[field.key] = next(iter(field.options)) if isinstance(field, Choice) else field.threshold
        project.rules.update(declarations)
        raw = project.to_json()
        self.assertEqual(raw["rules"], shared)
        self.assertNotIn("declarations", raw["variants"][0]["design"])
        self.assertEqual(raw["variants"][1]["design"]["declarations"], declarations)
        project = Project.from_json(raw)
        project.switch_variant(first)
        self.assertEqual(project.rules, shared)
        project.rules.update(connection="MT", pl_regime="earlier")
        project.switch_variant(second)
        self.assertEqual(project.rules, dict(shared | declarations, connection="MT", pl_regime="earlier"))

    def test_invalid_declarations_in_parked_design_are_rejected_on_open(self):
        project = Project(regulatory_profile="it")
        project.add_variant("B")
        for bad in (None, [], {"es_power": True}, {"es_power": -2}, {"es_mode": "unknown"},
                    {"fr_area": 1}, {"pl_regime": "earlier"}, {"connection": "BT"}):
            raw = project.to_json()
            raw["variants"][0]["design"]["declarations"] = bad
            with self.subTest(bad=bad), self.assertRaisesRegex(ValueError, r"variants\[0\]\.design\.declarations"):
                Project.from_json(raw)

    def test_previous_shared_answers_are_inherited_once_and_then_independent(self):
        project = Project(regulatory_profile="es")
        first = project.variant
        project.add_variant("B")
        raw = project.to_json()
        raw["version"] = 38
        raw["rules"] = {"es_mode": "comp", "es_power": 90, "connection": "BT"}
        restored = Project.from_json(raw)
        self.assertEqual(restored.to_json()["rules"], {"connection": "BT"})
        self.assert_compensation(restored, 90, "ok")
        restored.rules.clear()
        restored.switch_variant(first)
        self.assert_compensation(restored, 90, "ok")
        self.assertEqual(raw["rules"]["es_power"], 90)

    def test_inactive_legacy_values_are_validated_before_inheritance(self):
        raw = Project(regulatory_profile="it").to_json()
        raw["version"] = 38
        raw["rules"]["es_power"] = "120"
        with self.assertRaisesRegex(ValueError, r"rules\.es_power"):
            Project.from_json(raw)

    def test_format_38_reader_must_refuse_both_saved_documents(self):
        fixture = Path(__file__).parents[1] / "formati/file/progetto-v39.meridiana"
        project, notice = Project.load(fixture)
        self.assertIsNone(notice)
        project.choose_profile("es")
        self.assert_compensation(project, 90, "ok")
        project.switch_variant("v2")
        self.assert_compensation(project, 120, "fail")
        with tempfile.TemporaryDirectory() as folder:
            for suffix in (".mer", ".meridiana"):
                with self.subTest(suffix=suffix):
                    path = Path(folder) / ("variants" + suffix)
                    project.save(path)
                    with patch("meridiana.core.model.model.FORMAT_VERSION", 38):
                        with self.assertRaises(FutureVersionError):
                            Project.load(path)
                    reopened, notice = Project.load(path)
                    self.assertIsNone(notice)
                    self.assert_compensation(reopened, 120, "fail")
                    reopened.switch_variant("v1")
                    self.assert_compensation(reopened, 90, "ok")

    def test_format_38_with_variant_answers_preserves_explicit_designs(self):
        project = Project(regulatory_profile="es", rules={"es_mode": "comp", "es_power": 90})
        first = project.variant
        project.add_variant("B")
        project.rules["es_power"] = 120
        raw = project.to_json()
        raw["version"] = 38
        raw["rules"]["es_power"] = 60
        restored = Project.from_json(raw)
        self.assert_compensation(restored, 120, "fail")
        restored.switch_variant(first)
        self.assert_compensation(restored, 90, "ok")

    def test_format_39_rejects_misplaced_answers_instead_of_losing_them(self):
        raw = Project(regulatory_profile="it").to_json()
        raw["rules"]["es_power"] = 120
        with self.assertRaisesRegex(ValueError, r"rules\.es_power"):
            Project.from_json(raw)

    def test_no_declarations_preserves_original_shape_and_content(self):
        project = Project(regulatory_profile="pl", rules={"pl_regime": "current", "connection": "BT"})
        project.add_variant("B")
        raw = project.to_json()
        self.assertEqual(raw["version"], FORMAT_VERSION)
        self.assertEqual(raw["rules"], project.rules)
        for variant in raw["variants"]:
            self.assertNotIn("declarations", variant["design"])
        self.assertEqual(Project.from_json(raw).to_json(), raw)
