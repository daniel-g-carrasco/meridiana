"""Transactions in the same ProjectSession used by the window."""
import tempfile
import unittest
from importlib.util import find_spec
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import _setup  # noqa: F401

from meridiana.app.mcp_contracts import AccessError
from meridiana.app.session import ProjectSession

from .mcp_fixtures import fixture


class Host:
    cfg = SimpleNamespace(mcp_reserved_policy="ask")

    def __init__(self, session):
        self.session = session

    @property
    def project(self):
        return self.session.project

    def history_text(self, action):
        return getattr(self.session.undo, action + "_text")()

    def history(self, action):
        getattr(self.session.undo, action)()


@unittest.skipUnless(find_spec("mcp"), "MCP optional dependency is not installed")
class LiveTest(unittest.TestCase):
    def test_exact_consent_stale_revision_history_and_explicit_save(self):
        from meridiana.app.mcp.live import LiveSession
        with tempfile.TemporaryDirectory() as directory:
            path, profile, allowlist, handle = fixture(directory, buildings=1)
            session = ProjectSession()
            session.open(path)
            old = path.read_bytes()
            live = LiveSession(Host(session), profile, allowlist, editing=True)
            first, second = "1" * 32, "2" * 32
            opened = live.dispatch(first, "get_active_project", {"project_handle": handle})["context"]
            other = live.dispatch(second, "get_active_project", {"project_handle": handle})["context"]
            proposed = live.dispatch(first, "propose_edit", {**opened, "kind": "building", "id": "b0",
                "changes": {"name": "Fictitious name"}, "reason": "Synthetic test"})["data"]
            apply = {**opened, "proposal_id": proposed["proposal_id"]}
            self.assertEqual(proposed["changes"][0]["after"], "Fictitious name")
            with self.assertRaises(AccessError) as denied:
                live.dispatch(second, "apply_change", {**other, "proposal_id": proposed["proposal_id"]})
            self.assertEqual(denied.exception.code, "invalid_proposal")
            self.assertEqual(live.dispatch(first, "apply_change", apply)["status"], "pending")
            self.assertNotEqual(session.project.buildings[0].name, "Fictitious name")
            live.confirm(True)
            receipt = live.dispatch(first, "change_status", apply)
            self.assertEqual(receipt["data"]["outcome"], "applied")
            self.assertTrue(session.dirty())
            self.assertEqual(path.read_bytes(), old)
            with self.assertRaises(AccessError) as stale:
                live.dispatch(second, "project_summary", other)
            self.assertEqual(stale.exception.code, "stale_context")
            context = receipt["context"]
            for action in ("undo", "redo"):
                proposal = live.dispatch(first, "propose_undo", {**context, "action": action})["data"]
                apply = {**context, "proposal_id": proposal["proposal_id"]}
                live.dispatch(first, "apply_change", apply)
                live.confirm(True)
                context = live.dispatch(first, "change_status", apply)["context"]
                if action == "undo":
                    self.assertNotEqual(session.project.buildings[0].name, "Fictitious name")
                else:
                    self.assertEqual(session.project.buildings[0].name, "Fictitious name")
            copy = Path(directory) / "saved.mer"
            session.save(copy)
            session.open(copy)
            self.assertEqual(session.project.buildings[0].name, "Fictitious name")
            self.assertEqual(path.read_bytes(), old)

    def test_reserved_read_grant_and_audit_failure_do_not_authorize_a_change(self):
        import json
        from meridiana.app.mcp.live import LiveSession

        with tempfile.TemporaryDirectory() as directory:
            path, profile, allowlist, handle = fixture(directory, reserved=True, buildings=1)
            session = ProjectSession()
            session.open(path)
            host = Host(session)
            live = LiveSession(host, profile, allowlist, editing=True)
            first, second = "1" * 32, "2" * 32
            args = {"project_handle": handle}
            self.assertEqual(live.dispatch(first, "get_active_project", args)["status"], "pending")
            live.confirm(True)
            context = live.dispatch(first, "get_active_project", args)["context"]
            self.assertEqual(live.dispatch(second, "get_active_project", args)["status"], "pending")
            live.confirm(False)
            with self.assertRaises(AccessError) as denied:
                live.dispatch(second, "get_active_project", args)
            self.assertEqual(denied.exception.code, "consent_denied")
            result = live.dispatch(first, "propose_edit", {**context, "kind": "building", "id": "b0",
                "changes": {"name": "Fictitious name"}, "reason": "Synthetic test"})
            apply = {**context, "proposal_id": result["data"]["proposal_id"]}
            live.dispatch(first, "apply_change", apply)
            original = session.photo()
            with patch("meridiana.app.mcp.live.log.note", return_value=False):
                live.confirm(True)
            self.assertEqual(live.dispatch(first, "change_status", apply)["data"]["outcome"], "audit_unavailable")
            self.assertEqual(session.photo(), original)
            self.assertFalse(session.dirty())
            self.assertEqual(session.undo.count(), 0)

            settings = profile / "quick-profile/config/config.json"
            policy = json.loads(settings.read_bytes())
            policy["mcp_reserved_policy"] = "block"
            settings.write_text(json.dumps(policy), encoding="utf-8")
            with self.assertRaises(AccessError) as revoked:
                live.validate_emission(first, context)
            self.assertEqual(revoked.exception.code, "stale_context")
            with self.assertRaises(AccessError) as blocked:
                live.dispatch(first, "get_active_project", args)
            self.assertEqual(blocked.exception.code, "reserved_blocked")

    def test_mismatched_effect_is_rolled_back_inside_session_edit(self):
        from meridiana.app.mcp.live import LiveSession

        with tempfile.TemporaryDirectory() as directory:
            path, profile, allowlist, handle = fixture(directory, buildings=1)
            session = ProjectSession()
            session.open(path)
            live = LiveSession(Host(session), profile, allowlist, editing=True)
            client = "1" * 32
            context = live.dispatch(client, "get_active_project", {"project_handle": handle})["context"]
            result = live.dispatch(client, "propose_edit", {**context, "kind": "building", "id": "b0",
                "changes": {"name": "approved"}, "reason": "Synthetic test"})
            identifier = result["data"]["proposal_id"]
            apply = {**context, "proposal_id": identifier}
            live.dispatch(client, "apply_change", apply)
            original = session.photo()
            live.proposals[identifier].action.change = lambda p: setattr(p.buildings[0], "name", "different")
            live.confirm(True)
            self.assertEqual(live.dispatch(client, "change_status", apply)["data"]["outcome"], "stale_context")
            self.assertEqual(session.photo(), original)
            self.assertEqual(session.undo.count(), 0)
