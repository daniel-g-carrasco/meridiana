"""The open window's project in the common MCP session (app/mcp/window.py): reads, a group confirmed or refused in the
window, one undo step, trust only from the window and only for the session's own steps, the reserved projects."""
import asyncio
import tempfile
import unittest
from importlib.util import find_spec
from types import SimpleNamespace

import _setup  # noqa: F401

from meridiana.app.mcp_contracts import AccessError, Level
from meridiana.app.session import ProjectSession

from .mcp_fixtures import fixture


class Host:
    """What Meridio's tools read of the window: its session and its preferences."""

    def __init__(self, session, policy="ask"):
        self.session = session
        self.cfg = SimpleNamespace(mcp_reserved_policy=policy)

    @property
    def project(self):
        return self.session.project

    def history_text(self, action):
        return getattr(self.session.undo, action + "_text")()

    def history(self, action):
        getattr(self.session.undo, action)()

    def layouts(self):
        return self.session.layouts

    def energy(self):
        return self.session.energy

    def selection(self):
        return self.session.selection

    def phase(self):
        return "model"

    def checks(self):
        return []


@unittest.skipUnless(find_spec("jsonschema"), "MCP optional dependency is not installed")
class WindowDocument(unittest.TestCase):
    def setUp(self):
        from meridiana.app import mcp_session
        from meridiana.app.mcp import window
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path, *_rest = fixture(folder.name, buildings=1)
        self.session = ProjectSession()
        self.session.open(self.path)
        self.saved = self.path.read_bytes()
        self.host = Host(self.session)
        self.document = window.ProjectDocument(self.host)
        self.answers, self.reviews = [], []

        async def confirm(review):
            self.reviews.append(review)
            return self.answers.pop(0) if self.answers else "no"
        self.session_of = lambda levels: mcp_session.Session(
            self.document, window.catalogue(self.document), mcp_session.Grants(frozenset(levels)), confirm=confirm,
            name=self.document.name())

    def call(self, mcp, name, arguments=None):
        return asyncio.run(mcp(name, {**mcp.context(), **(arguments or {})}))

    def test_reading_only_lists_no_change(self):
        mcp = self.session_of({Level.READ})
        self.assertNotIn("edit", mcp.registry)
        self.assertNotIn("apply_change", mcp.registry)
        summary = self.call(mcp, "project_summary")
        self.assertEqual(summary["status"], "ready")
        self.assertIn("MCP building 0", str(summary["data"]))
        opened = asyncio.run(mcp("open_document", {}))
        self.assertEqual(opened["data"]["project"], "MCP esempio")
        self.assertFalse(opened["data"]["dirty"])

    def test_a_change_waits_for_yes_and_is_one_undo_step(self):
        mcp = self.session_of({Level.READ, Level.EDIT})
        before = self.session.project.buildings[0].name
        preview = self.call(mcp, "propose_group", {"operations": [
            {"operation": "edit", "kind": "building", "id": "b0", "changes": {"name": "Synthetic roof"},
             "reason": "Synthetic test"},
            {"operation": "edit", "kind": "building", "id": "b0", "changes": {"height": 9}, "reason": "Synthetic"}]})
        self.assertEqual(preview["data"]["count"], 2)
        self.assertEqual(preview["data"]["operations"][0]["before"], {"name": before})
        self.assertEqual(preview["data"]["operations"][0]["after"], {"name": "Synthetic roof"})
        self.assertEqual(self.session.project.buildings[0].name, before, "nothing changes before the confirmation")
        with self.assertRaises(AccessError) as refused:
            self.call(mcp, "apply_change", {"proposal_id": preview["data"]["proposal_id"]})
        self.assertEqual(refused.exception.code, "confirmation_denied")
        self.assertEqual(self.session.undo.count(), 0)
        preview = self.call(mcp, "edit", {"kind": "building", "id": "b0", "changes": {"name": "Synthetic roof"},
                                          "reason": "Synthetic test"})
        self.answers.append("yes")
        applied = self.call(mcp, "apply_change", {"proposal_id": preview["data"]["proposal_id"]})
        self.assertEqual(applied["data"]["outcome"], "applied")
        self.assertEqual(self.session.project.buildings[0].name, "Synthetic roof")
        self.assertEqual(self.session.undo.count(), 1)
        self.assertTrue(self.session.dirty())
        self.assertEqual(self.path.read_bytes(), self.saved, "the file is written only by Save")
        self.assertEqual(self.reviews[-1].kind, "group")

    def test_a_refused_value_is_an_invalid_change(self):
        mcp = self.session_of({Level.READ, Level.EDIT})
        with self.assertRaises(AccessError) as refused:
            self.call(mcp, "edit", {"kind": "building", "id": "b0", "changes": {"height": -10}, "reason": "Synthetic"})
        self.assertEqual(refused.exception.code, "invalid_change")

    def test_trust_comes_from_the_window_and_undoes_only_the_sessions_own_steps(self):
        mcp = self.session_of({Level.READ, Level.EDIT})
        self.session.edit("By hand", lambda p: setattr(p.buildings[0], "height", 11))      # the operator's step
        preview = self.call(mcp, "edit", {"kind": "building", "id": "b0", "changes": {"name": "Synthetic roof"},
                                          "reason": "Synthetic test"})
        self.answers.append("session")              # «Allow for this session», ticked in the window
        self.call(mcp, "apply_change", {"proposal_id": preview["data"]["proposal_id"]})
        self.assertTrue(mcp.trusted)
        asked = len(self.reviews)
        self.call(mcp, "undo")                      # the session's own step: no question
        self.assertEqual(len(self.reviews), asked)
        with self.assertRaises(AccessError):
            self.call(mcp, "undo")                  # the operator's: asked, and no answer is no
        self.assertEqual(len(self.reviews), asked + 1)
        self.assertEqual(self.session.project.buildings[0].height, 11)

    def test_another_project_in_the_window_ends_the_document(self):
        mcp = self.session_of({Level.READ})
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.session.open(fixture(folder.name)[0])
        with self.assertRaises(AccessError) as gone:
            self.call(mcp, "project_summary")
        self.assertEqual(gone.exception.code, "window_disconnected")

    def test_a_reserved_project_blocked_in_settings_refuses_every_call(self):
        mcp = self.session_of({Level.READ})
        self.session.edit("Reserved", lambda p: setattr(p, "reserved", True))
        self.host.cfg.mcp_reserved_policy = "block"
        for name in ("project_summary", "read_checks"):
            with self.subTest(name=name), self.assertRaises(AccessError) as blocked:
                asyncio.run(mcp(name, {**mcp.context()}))
            self.assertEqual(blocked.exception.code, "reserved_blocked")
        self.host.cfg.mcp_reserved_policy = "ask"     # asked when the operator connected: the reads go on
        self.assertEqual(asyncio.run(mcp("project_summary", mcp.context()))["status"], "ready")


if __name__ == "__main__":
    unittest.main()
