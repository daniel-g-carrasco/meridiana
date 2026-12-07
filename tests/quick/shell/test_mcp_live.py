"""Two stdio clients, the actual Quick consent dialog and an explicit Save As."""
import json
import secrets
import sys
import unittest
from concurrent.futures import ThreadPoolExecutor
from importlib.util import find_spec
from pathlib import Path
from tempfile import TemporaryDirectory

from PySide6.QtCore import QObject

import _setup
from meridiana.core.model.model import FORMAT_VERSION, Project
from meridiana.gui.application import QuickWindow, create_app
from nucleo.mcp_client import WireClient
from nucleo.mcp_fixtures import fixture
from quick.gestures import click, item, point, wait_for


@unittest.skipUnless(find_spec("mcp"), "MCP optional dependency is not installed")
class LiveWindowTest(unittest.TestCase):
    def test_two_clients_with_current_archive(self):
        self.exercise(archive=True)

    def test_two_clients_with_legacy_json(self):
        self.exercise(archive=False)

    def exercise(self, archive):
        app = _setup.qt_or_skip()
        create_app()
        directory = TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(directory.cleanup)
        self.exercise_window(app, Path(directory.name), archive)

    def exercise_window(self, app, directory, archive):
        from meridiana.gui.backend.mcp_session import SessionBridge

        path, profile, allowlist, handle = fixture(directory, archive=archive, buildings=1)
        settings = profile / "quick-profile/config/config.json"
        preferences = json.loads(settings.read_bytes())
        settings.write_text(json.dumps({**preferences, "network_tiles": False, "network_pvgis": False}),
                            encoding="utf-8")
        if not archive:
            data = json.loads(path.read_bytes())
            data["version"] = FORMAT_VERSION - 1
            path.write_text(json.dumps(data), encoding="utf-8")
        original = path.read_bytes()
        project, _ = Project.load(path)
        host = QuickWindow(project, profile, theme={"theme": "light"}, real_views=True, path=path)
        token = secrets.token_hex(16)
        bridge = SessionBridge(host, profile, allowlist, token, editing=True)
        host.tasks.bind_mcp(bridge)
        win = host.window
        win.resize(1050, 680)
        win.show()
        command = [sys.executable, "-B", "-m", "meridiana.app.mcp", "--profile", str(profile),
                   "--allowlist", str(allowlist), "--live-session", token, "--edit"]
        dialog = item(win, "mcpReview")
        session = host.bridge.session
        sources = {"project_handle": handle}

        try:
            with ThreadPoolExecutor(1) as pool, WireClient(command) as first, WireClient(
                    command, version="2025-11-25") as second:
                catalog = first.request("tools/list")["result"]["tools"]
                self.assertEqual(len(catalog), 13)

                def wire(client, name, arguments):
                    pending = pool.submit(client.call, name, arguments)
                    wait_for(pending.done, seconds=16)
                    return pending.result()["result"]["structuredContent"]

                def decide(accept):
                    wait_for(lambda: dialog.property("opened"))
                    if accept:
                        self.assertIn("Synthetic roof", host.tasks.mcpReview["text"])
                    confirm = dialog.findChild(QObject, "dialogAccept")
                    cancel = dialog.findChild(QObject, "dialogReject")
                    # An opened popup can precede its footer layout. A click needs two distinct targets.
                    wait_for(lambda: confirm.isVisible() and cancel.isVisible() and confirm.width() > 0
                             and cancel.width() > 0 and not cancel.boundingRect().intersects(
                                 confirm.mapRectToItem(cancel, confirm.boundingRect())))
                    click(app, win, point(confirm if accept else cancel))
                    wait_for(lambda: not dialog.property("visible"))

                opened = wire(first, "get_active_project", sources)["context"]
                other = wire(second, "get_active_project", sources)["context"]
                self.assertEqual(wire(second, "project_summary", other)["status"], "ready")
                previous = session.project.buildings[0].name

                def preview(context, changes):
                    return wire(first, "propose_edit", {**context, "kind": "building", "id": "b0",
                        "reason": "Synthetic test", "changes": changes})

                invalid = preview(opened, {"name": "Synthetic roof", "height": -10})
                self.assertEqual(invalid["error"]["code"], "invalid_change")
                self.assertEqual(session.project.buildings[0].name, previous)
                result = preview(opened, {"name": "Synthetic roof"})
                self.assertEqual(result["data"]["changes"][0]["after"], "Synthetic roof")
                apply = {**opened, "proposal_id": result["data"]["proposal_id"]}
                foreign = wire(second, "apply_change", {**other, "proposal_id": apply["proposal_id"]})
                self.assertEqual(foreign["error"]["code"], "invalid_proposal")
                self.assertEqual(wire(first, "apply_change", apply)["status"], "pending")
                self.assertEqual(session.project.buildings[0].name, previous)
                decide(False)
                self.assertEqual(wire(first, "change_status", apply)["data"]["outcome"], "consent_denied")
                self.assertEqual(session.undo.count(), 0)

                result = preview(opened, {"name": "Synthetic roof"})
                apply = {**opened, "proposal_id": result["data"]["proposal_id"]}
                competing = wire(second, "propose_edit", {**other, "kind": "building", "id": "b0",
                    "reason": "Synthetic conflict", "changes": {"name": "Competing roof"}})["data"]
                wire(first, "apply_change", apply)
                decide(True)
                changed = wire(first, "change_status", apply)
                self.assertEqual(changed["data"]["outcome"], "applied")
                self.assertNotEqual(opened["revision"], changed["context"]["revision"])
                self.assertEqual(session.project.buildings[0].name, "Synthetic roof")
                self.assertEqual(wire(second, "project_summary", other)["error"]["code"], "stale_context")
                stale = wire(second, "apply_change", {**other, "proposal_id": competing["proposal_id"]})
                self.assertEqual(stale["error"]["code"], "stale_context")
                self.assertEqual(path.read_bytes(), original)

                context = changed["context"]
                for action, name in (("undo", previous), ("redo", "Synthetic roof")):
                    proposed = wire(first, "propose_undo", {**context, "action": action})
                    apply = {**context, "proposal_id": proposed["data"]["proposal_id"]}
                    wire(first, "apply_change", apply)
                    decide(True)
                    receipt = wire(first, "change_status", apply)
                    self.assertEqual(receipt["data"]["outcome"], "applied")
                    self.assertNotEqual(context["revision"], receipt["context"]["revision"])
                    context = receipt["context"]
                    self.assertEqual(session.project.buildings[0].name, name)

                changed_here = preview(context, {"name": "Unused stale proposal"})
                apply = {**context, "proposal_id": changed_here["data"]["proposal_id"]}
                wire(first, "apply_change", apply)
                wait_for(lambda: dialog.property("opened"))
                session.edit("Local edit", lambda p: setattr(p.buildings[0], "height", 11))
                wait_for(lambda: not dialog.property("visible"))
                self.assertEqual(wire(first, "change_status", apply)["data"]["outcome"], "stale_context")
                self.assertEqual(session.project.buildings[0].name, "Synthetic roof")
                self.assertEqual(path.read_bytes(), original)

                output = directory / "synthetic_R01.mer"
                files = host.parts.controllers["files"]
                files.write(str(output))
                wait_for(lambda: session.path == output and not session.dirty())
                self.assertTrue(files.openPath(str(output)))
                self.assertEqual(session.project.buildings[0].name, "Synthetic roof")
                self.assertEqual(session.project.buildings[0].height, 11)
                self.assertEqual(path.read_bytes(), original)
        finally:
            bridge.close()
            host.close()
