"""Help > Connect an assistant on the window (Daniel 10/12/2026, decision 1): the choice, the code copied, an MCP client
process on the window (python -m meridiana --mcp --window <code>), the confirmation in the window with No and Yes, the
trust given only there with its own box, the padlock while it lasts, Disconnect. The file is written only by Save."""
import os
import sys
import unittest
from concurrent.futures import ThreadPoolExecutor
from importlib.util import find_spec
from pathlib import Path
from tempfile import TemporaryDirectory

from PySide6.QtCore import QObject
from PySide6.QtGui import QGuiApplication

import _setup
from meridiana.core.model.model import Project
from meridiana.gui.application import QuickWindow, create_app
from nucleo.mcp_client import WireClient
from nucleo.mcp_fixtures import fixture
from quick.gestures import click, item, point, wait_for, wait_for_layout


@unittest.skipUnless(find_spec("mcp"), "MCP optional dependency is not installed")
class LiveWindowTest(unittest.TestCase):
    def setUp(self):
        self.app = _setup.qt_or_skip()
        create_app()
        folder = TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(folder.cleanup)
        self.directory = Path(folder.name)
        self.path, self.profile, _allowlist, _handle = fixture(self.directory, buildings=1)
        self.original = self.path.read_bytes()
        project, _notice = Project.load(self.path)
        self.host = QuickWindow(project, self.profile, theme={"theme": "light"}, real_views=True, path=self.path)
        self.addCleanup(self.host.close)
        self.win = self.host.window
        self.win.resize(1050, 680)
        self.win.show()
        self.session = self.host.bridge.session
        self.pool = ThreadPoolExecutor(1)
        self.addCleanup(self.pool.shutdown)

    def message(self):
        return self.host.shell.message

    def choose(self, text, *, copy_code=False):
        """Click the requested grant, then explicitly copy the code from the connection dialog."""
        dialog = item(self.win, "assistantMessage")
        wait_for(lambda: dialog.property("visible") and any(a["text"] == text for a in self.message()["actions"]))
        asked = self.message()["title"], self.message()["message"]
        click(self.app, self.win, point(self.action(dialog, text)))
        wait_for(lambda: (self.message()["title"], self.message()["message"]) != asked)
        if copy_code:
            self.assertFalse(QGuiApplication.clipboard().text().startswith("--mcp --window "))
            copy = self.action(dialog, self.host.assistant.tr("Copy the code"))
            click(self.app, self.win, point(copy))
            wait_for(lambda: QGuiApplication.clipboard().text().startswith("--mcp --window "))
        if dialog.property("visible"):
            self.press(dialog, "dialogReject")
            wait_for(lambda: not dialog.property("visible"))

    def action(self, dialog, text):
        """A dialog's action at the left of its buttons (M.Dialog, dialogActions), once the row is laid out: just made,
        its buttons stand one over the other for a frame, and a click meant for the first went to the last."""
        row = dialog.findChild(QObject, "dialogActions")

        def laid():
            shown = [b for b in row.childItems() if b.isVisible() and b.width() > 0]
            return any(b.property("text") == text for b in shown) and len({round(b.x()) for b in shown}) == len(shown)
        wait_for(laid)
        return next(b for b in row.childItems() if b.property("text") == text and b.isVisible())

    def connect(self, choice):
        self.host.shell.trigger("connect_assistant")                # Help > Connect an assistant
        self.choose(choice, copy_code=True)
        line = QGuiApplication.clipboard().text()
        self.assertRegex(line, r"^--mcp --window [0-9a-f]{48}$", "the code is copied for the client")
        return line.split()[-1]

    def client(self, code):
        os.environ["PYTHONPATH"] = os.pathsep.join(
            dict.fromkeys(filter(None, (str(_setup.ROOT / "src"), os.environ.get("PYTHONPATH")))))
        return WireClient([sys.executable, "-B", "-m", "meridiana", "--mcp", "--window", code])

    def wire(self, client, name, arguments=None, *, answer=None):
        """A call from the client, the window's events going on meanwhile; `answer(dialog)` while it waits."""
        pending = self.pool.submit(client.call, name, arguments or {})
        if answer is not None:
            dialog = item(self.win, "mcpReview")
            wait_for(lambda: dialog.property("visible"), seconds=20)
            answer(dialog)
        wait_for(pending.done, seconds=30)
        return pending.result()["result"]["structuredContent"]

    def release(self, client):
        """EOF to the client's server while the window goes on: it still checks the last answer with the window."""
        pending = self.pool.submit(client.close)
        wait_for(pending.done, seconds=20)
        pending.result()

    def tools(self, client):
        """Every page of tools/list (the descriptors come in pages that fit one answer)."""
        names, cursor = set(), None
        while True:
            pending = self.pool.submit(client.request, "tools/list", {"cursor": cursor} if cursor else None)
            wait_for(pending.done, seconds=30)
            result = pending.result()["result"]
            names |= {tool["name"] for tool in result["tools"]}
            cursor = result.get("nextCursor")
            if not cursor:
                return names

    def press(self, dialog, name):
        button = dialog.findChild(QObject, name)
        wait_for(lambda: button is not None and button.isVisible() and button.width() > 0)
        click(self.app, self.win, point(button))

    def yes(self, dialog, *, trust=False):
        if trust:
            self.press(dialog, "mcpTrust")
            wait_for(lambda: dialog.findChild(QObject, "mcpTrust").property("checked"))
        click(self.app, self.win, point(self.action(dialog, self.host.assistant.tr("Yes"))))
        wait_for(lambda: not dialog.property("visible"))

    def no(self, dialog):
        self.press(dialog, "dialogAccept")      # No: the button with the focus (Return refuses too)
        wait_for(lambda: not dialog.property("visible"))

    def test_a_change_waits_for_the_windows_yes_and_trust_is_given_only_there(self):
        code = self.connect(self.host.assistant.tr("Read, navigate and change"))
        before = self.session.project.buildings[0].name
        padlock = item(self.win, "assistantTrust")

        def positions():
            return [point(item(self.win, name)) for name in ("statusPanelLeft", "statusHelp", "statusMeridio")]

        # The first checks arrive asynchronously. In Model their counters share the status
        # bar. Compare the padlock before and after consent with the same counters present.
        wait_for(lambda: item(self.win, "status-checks-info").isVisible(), seconds=20)
        wait_for_layout(self.win)
        idle = positions()
        with self.client(code) as client:
            names = self.tools(client)
            self.assertTrue({"open_document", "project_summary", "edit", "fix", "propose_group", "apply_change",
                             "undo", "redo"} <= names, names)
            context = self.wire(client, "open_document")["context"]
            self.assertEqual(self.wire(client, "project_summary", context)["status"], "ready")

            def edit(name):
                preview = self.wire(client, "edit", {**context, "kind": "building", "id": "b0",
                                                     "changes": {"name": name}, "reason": "Synthetic test"})
                return {**context, "proposal_id": preview["data"]["proposal_id"]}

            refused = self.wire(client, "apply_change", edit("Synthetic roof"), answer=self.no)
            self.assertEqual(refused["error"]["code"], "confirmation_denied")
            self.assertEqual(self.session.project.buildings[0].name, before)
            self.assertFalse(padlock.isVisible())
            applied = self.wire(client, "apply_change", edit("Synthetic roof"),
                                answer=lambda dialog: self.yes(dialog, trust=True))
            self.assertEqual(applied["data"]["outcome"], "applied")
            self.assertEqual(self.session.project.buildings[0].name, "Synthetic roof")
            wait_for(padlock.isVisible)
            wait_for_layout(self.win)
            self.assertEqual(positions(), idle, "the trust button must not shift help or the assistant")
            self.assertTrue(self.host.assistant.trusted)
            context = applied["context"]
            again = self.wire(client, "apply_change", edit("Trusted roof"))     # in trust: no question
            self.assertEqual(again["data"]["outcome"], "applied")
            context = again["context"]
            click(self.app, self.win, point(padlock))                          # the padlock ends the trust
            wait_for(lambda: not padlock.isVisible())
            wait_for_layout(self.win)
            self.assertEqual(positions(), idle)
            self.assertFalse(self.host.assistant.trusted)
            undone = self.wire(client, "undo", context, answer=self.yes)        # asked again
            self.assertEqual(undone["status"], "ready")
            self.assertEqual(self.session.project.buildings[0].name, "Synthetic roof")
            self.release(client)
        self.assertTrue(self.session.dirty())
        self.assertEqual(self.path.read_bytes(), self.original, "the file is written only by Save")

    def test_reading_only_offers_no_change_and_disconnect_ends_the_link(self):
        code = self.connect(self.host.assistant.tr("Read only"))
        with self.client(code) as client:
            names = self.tools(client)
            self.assertNotIn("apply_change", names)
            self.assertNotIn("edit", names)
            context = self.wire(client, "open_document")["context"]
            self.host.shell.trigger("connect_assistant")                            # the same command, now connected
            self.choose(self.host.assistant.tr("Disconnect"))
            self.assertFalse(self.host.assistant.linked)
            gone = self.wire(client, "project_summary", context)
            self.assertIn(gone["error"]["code"], ("window_unavailable", "window_disconnected"))
            self.release(client)


if __name__ == "__main__":
    unittest.main()
