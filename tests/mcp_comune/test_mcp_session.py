# SPDX-License-Identifier: GPL-3.0-or-later
"""The catalogue and the session on an invented document: grants, groups, confirmation, undo."""
import asyncio
import importlib.util
import json
import os
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

import _setup

try:            # the official client's tests come with app/mcp_stdio.py
    import _mcp_client
except ImportError:
    _mcp_client = None
SDK = bool(_mcp_client and _mcp_client.SDK)

contracts = _setup.shared("app.mcp_contracts")
pages = _setup.shared("app.mcp_pages")
review = _setup.shared("app.mcp_review")
JSONSCHEMA = importlib.util.find_spec("jsonschema") is not None
Level = contracts.Level
HERE = Path(__file__).resolve().parent


class Rows(unittest.TestCase):
    def test_page_rows_offsets_and_halving_within_one_response(self):
        context = {"document_handle": "h", "revision": "r"}
        rows = [{"id": f"r{index}", "text": "x" * 400} for index in range(200)]
        first = pages.page_rows(iter(rows), {}, context)
        self.assertLess(len(first["rows"]), 64)
        self.assertEqual(first["next_offset"], len(first["rows"]))
        self.assertLessEqual(contracts.response_size(contracts.envelope(first, context=context)),
                             contracts.RESPONSE_LIMIT)
        found, offset = [], 0
        while offset is not None:
            page = pages.page_rows(iter(rows), {"offset": offset, "limit": 128}, context)
            found += page["rows"]
            offset = page["next_offset"]
        self.assertEqual(found, rows)
        small = pages.page_rows(iter(rows[:3]), {"limit": 2}, context)
        self.assertEqual((len(small["rows"]), small["next_offset"]), (2, 2))
        self.assertIsNone(pages.page_rows(iter(rows[:3]), {"offset": 2}, context)["next_offset"])
        with self.assertRaises(contracts.AccessError):
            pages.page_rows(iter([{"text": "x" * contracts.RESPONSE_LIMIT}]), {}, context)


class Reviews(unittest.TestCase):
    def test_answers_and_what_a_session_answer_trusts(self):
        self.assertIs(review.decided(True), review.Decision.YES)
        for answer in (False, None, "maybe"):
            self.assertIs(review.decided(answer), review.Decision.NO)
        self.assertIs(review.decided("session"), review.Decision.SESSION)
        self.assertEqual(review.TRUST["group"], {"group", "undo", "redo", "file"})
        self.assertEqual(review.TRUST["network"], {"network"})
        with self.assertRaises(ValueError):
            review.Review("delete", "Doc", "Title")


@unittest.skipUnless(JSONSCHEMA, "needs jsonschema, part of the optional MCP extra")
class SessionTests(unittest.TestCase):
    def setUp(self):
        import _mcp_document

        self.documents = _mcp_document
        self.session_module = _setup.shared("app.mcp_session")
        self.catalogue_module = _setup.shared("app.mcp_catalogue")
        self.answers = []
        self.asked = []

    def make(self, levels=(Level.READ, Level.VIEW, Level.EDIT), *, document=None, outputs=None, inputs=None,
             extra=(), **options):
        self.document = document or self.documents.Notes()

        async def confirm(shown):
            self.asked.append(shown)
            answer = self.answers.pop(0) if self.answers else "no"
            return answer() if callable(answer) else answer

        self.session = self.session_module.Session(self.document, self.documents.make_catalogue(extra),
                                                   self.session_module.Grants(levels, outputs=outputs, inputs=inputs),
                                                   confirm=confirm,
                                                   name="Notes", **options)
        return self.session

    def call(self, name, arguments=None, *, error=None):
        try:
            answer = asyncio.run(self.session(name, arguments or {}))
        except contracts.AccessError as refused:
            if error is None:
                raise
            self.assertEqual(refused.code, error)
            return None
        self.assertIsNone(error, f"{name} should have been refused with {error}")
        return answer

    def opened(self):
        return self.call("open_document")["context"]

    def propose(self, context, *operations):
        return self.call("propose_group", {**context, "operations": list(operations)})

    # --- the catalogue and the grants

    def test_only_granted_tools_are_listed(self):
        reading = set(self.make((Level.READ,)).registry)
        self.assertEqual(reading, {"open_document", "read_more", "title_read", "everything", "entries"})
        viewing = set(self.make((Level.READ, Level.VIEW)).registry)
        self.assertEqual(viewing - reading, {"entry_select"})
        editing = set(self.make().registry)
        self.assertEqual(editing - viewing, {"propose_group", "apply_change", "change_status", "undo", "redo",
                                             "title_set", "entry_add", "entry_remove"})
        self.assertTrue(self.session.registry["title_set"].description.startswith("Preview: "))
        self.call("title_set", {**self.opened(), "title": "x"})
        self.make((Level.READ,))
        self.call("entry_select", {**self.opened(), "entry_id": "e1"}, error="unknown_tool")
        with self.assertRaises(contracts.AccessError):
            self.session.authorize(Level.EDIT, {})

    def test_a_document_that_cannot_change_grants_reading_and_viewing_only(self):
        self.make(document=self.documents.Notes(editable=False))
        self.assertEqual(self.session.grants.levels, {Level.READ, Level.VIEW})
        self.assertNotIn("propose_group", self.session.registry)

    def test_operations_are_declared_once_and_never_as_generic_tools(self):
        operation = self.catalogue_module.Operation
        with self.assertRaises(ValueError):
            operation("undo", "x", {}, print)
        with self.assertRaises(ValueError):
            self.documents.make_catalogue([operation("title_read", "x", {}, print)])
        with self.assertRaises(ValueError):
            operation("fetch", "x", {}, print, kind="network")
        with self.assertRaises(ValueError):
            operation("export", "x", {}, print, kind="file")

    def test_the_context_names_are_the_apps(self):
        project = self.catalogue_module.Catalogue(self.documents.operations(), context=("project_handle", "revision"))
        schema = project.registry(self.session_module.Grants({Level.READ}))["title_read"].schema
        self.assertEqual(schema["required"], ["project_handle", "revision"])

    # --- reading

    def test_reads_need_the_current_context(self):
        self.make()
        context = self.opened()
        self.assertEqual(self.call("title_read", context)["data"], {"title": "Example"})
        self.call("title_read", {**context, "revision": "old"}, error="stale_context")
        self.call("title_read", {**context, "extra": 1}, error="invalid_arguments")
        self.document.by_hand("Changed")
        self.session.document_changed()
        self.call("title_read", context, error="stale_context")
        self.assertEqual(self.call("title_read", self.opened())["data"], {"title": "Changed"})

    def test_rows_and_large_answers_come_in_pages(self):
        entries = [{"id": f"e{index}", "text": "x" * 500} for index in range(60)]
        self.make(document=self.documents.Notes({"title": "Big", "entries": entries}))
        context = self.opened()
        first = self.call("entries", {**context, "limit": 128})
        self.assertLess(len(first["data"]["rows"]), 60)
        rest = self.call("entries", {**context, "offset": first["data"]["next_offset"], "limit": 128})
        self.assertEqual(rest["data"]["rows"][0]["id"], f"e{first['data']['next_offset']}")
        answer = self.call("everything", context)
        pagination = answer["pagination"]
        self.assertGreater(pagination["pages"], 1)
        second = self.call("read_more", {**context, "answer_id": pagination["answer_id"], "page": 2})
        self.assertEqual(second["context"], context)
        self.assertTrue(second["data"]["entries"])

    def test_a_view_moves_the_window(self):
        self.make()
        answer = self.call("entry_select", {**self.opened(), "entry_id": "e1"})
        self.assertEqual((answer["data"], self.document.selected), ({"selected": "e1"}, "e1"))

    # --- groups, confirmation and one undo step

    def test_a_confirmed_group_is_one_undo_step(self):
        self.make()
        context = self.opened()
        proposal = self.propose(context, {"operation": "title_set", "title": "Renamed"},
                                {"operation": "entry_add", "text": "Second"}, {"operation": "entry_remove",
                                                                               "entry_id": "e1"})
        data = proposal["data"]
        self.assertEqual((proposal["status"], data["count"]), ("pending", 3))
        self.assertEqual(data["operations"][0]["before"], {"title": "Example"})
        self.assertEqual(data["operations"][0]["after"], {"title": "Renamed"})
        self.assertEqual(data["totals"], {"before": {"entries": 1}, "after": {"entries": 1}})
        self.assertEqual(self.document.value["title"], "Example", "a proposal changes nothing")
        self.answers.append("yes")
        applied = self.call("apply_change", {**context, "proposal_id": data["proposal_id"]})
        self.assertEqual(applied["data"]["outcome"], "applied")
        self.assertNotEqual(applied["context"]["revision"], context["revision"])
        self.assertEqual(self.document.value, {"title": "Renamed", "entries": [{"id": "e2", "text": "Second"}]})
        self.assertEqual(len(self.document.done), 1)
        self.assertEqual([shown.kind for shown in self.asked], ["group"])
        self.assertEqual(self.asked[0].document, "Notes")
        self.assertEqual(self.asked[0].seconds, 60)
        self.call("apply_change", {**applied["context"], "proposal_id": data["proposal_id"]},
                  error="invalid_proposal")
        status = self.call("change_status", {**context, "proposal_id": data["proposal_id"]})
        self.assertEqual((status["data"]["outcome"], status["status"]), ("applied", "ready"))

    def test_an_error_in_the_middle_discards_the_whole_group(self):
        self.make()
        context = self.opened()
        self.call("propose_group", {**context, "operations": [{"operation": "title_set", "title": "Renamed"},
                  {"operation": "entry_remove", "entry_id": "missing"}]}, error="invalid_change")
        self.assertEqual(self.document.value["title"], "Example")
        self.assertIsNone(self.session.proposal)
        self.call("propose_group", {**context, "operations": [{"operation": "title_set", "title": 3}]},
                  error="invalid_arguments")
        self.call("propose_group", {**context, "operations": [{"operation": "title_read"}]},
                  error="invalid_arguments")
        self.call("title_set", {**context, "title": "Example"}, error="no_change")

    def test_the_operator_says_no(self):
        self.make()
        context = self.opened()
        identifier = self.call("title_set", {**context, "title": "Renamed"})["data"]["proposal_id"]
        self.answers.append(False)
        self.call("apply_change", {**context, "proposal_id": identifier}, error="confirmation_denied")
        self.assertEqual(self.document.value["title"], "Example")
        status = self.call("change_status", {**context, "proposal_id": identifier})
        self.assertEqual(status["data"]["outcome"], "confirmation_denied")

    def test_a_change_during_the_confirmation_is_not_applied(self):
        self.make()
        context = self.opened()
        identifier = self.call("title_set", {**context, "title": "Renamed"})["data"]["proposal_id"]

        def meanwhile():
            self.document.by_hand("By hand")
            self.session.document_changed()
            return "yes"

        self.answers.append(meanwhile)
        self.call("apply_change", {**context, "proposal_id": identifier}, error="stale_context")
        self.assertEqual(self.document.value["title"], "By hand")

    def test_a_new_revision_drops_the_proposal_and_a_newer_proposal_replaces_it(self):
        self.make()
        context = self.opened()
        first = self.call("title_set", {**context, "title": "One"})["data"]["proposal_id"]
        second = self.call("title_set", {**context, "title": "Two"})["data"]["proposal_id"]
        self.call("apply_change", {**context, "proposal_id": first}, error="invalid_proposal")
        self.assertEqual(self.call("change_status", {**context, "proposal_id": first})["data"]["outcome"],
                         "replaced")
        self.session.document_changed()
        self.call("apply_change", {**self.opened(), "proposal_id": second}, error="invalid_proposal")
        self.assertEqual(self.call("change_status", {**context, "proposal_id": second})["data"]["outcome"],
                         "stale_context")

    def test_a_busy_window_refuses_to_apply(self):
        self.make()
        context = self.opened()
        identifier = self.call("title_set", {**context, "title": "Renamed"})["data"]["proposal_id"]
        self.document.occupied = True
        self.call("apply_change", {**context, "proposal_id": identifier}, error="busy")
        self.assertEqual(self.asked, [])

    def test_the_rate_is_limited(self):
        self.make(limits=contracts.Limits(per_minute=3, group=2))
        context = self.opened()
        entry = {"operation": "entry_add", "text": "x"}
        self.call("propose_group", {**context, "operations": [entry] * 3}, error="invalid_arguments")
        self.propose(context, entry, entry)
        self.propose(context, entry)
        self.call("propose_group", {**context, "operations": [entry]}, error="rate_limited")

    def test_undo_and_redo_show_the_step_and_ask(self):
        self.make()
        context = self.opened()
        self.call("undo", context, error="nothing_to_undo")
        identifier = self.call("title_set", {**context, "title": "Renamed"})["data"]["proposal_id"]
        self.answers += ["yes", "yes", "no", "yes"]
        context = self.call("apply_change", {**context, "proposal_id": identifier})["context"]
        undone = self.call("undo", context)
        self.assertEqual(self.document.value["title"], "Example")
        self.assertEqual(self.asked[-1].kind, "undo")
        self.assertEqual(self.asked[-1].rows, ({"path": ["title"], "before": "Renamed", "after": "Example"},))
        self.call("redo", undone["context"], error="confirmation_denied")
        redone = self.call("redo", undone["context"])
        self.assertEqual((self.document.value["title"], redone["data"]["can_redo"]), ("Renamed", False))

    # --- trust for this session

    def test_allow_for_this_session_asks_no_more_until_trust_ends(self):
        self.make()
        context = self.opened()
        identifier = self.call("title_set", {**context, "title": "One"})["data"]["proposal_id"]
        self.answers.append("session")
        context = self.call("apply_change", {**context, "proposal_id": identifier})["context"]
        self.assertEqual(self.session.trusted, review.TRUST["group"])
        self.assertEqual(self.call("open_document")["data"]["trusted"], ["file", "group", "redo", "undo"])
        identifier = self.call("title_set", {**context, "title": "Two"})["data"]["proposal_id"]
        context = self.call("apply_change", {**context, "proposal_id": identifier})["context"]
        context = self.call("undo", context)["context"]
        self.assertEqual((len(self.asked), self.document.value["title"]), (1, "One"))
        self.assertNotIn("network", self.session.trusted)
        self.session.end_trust()
        self.call("undo", context, error="confirmation_denied")
        self.assertEqual(len(self.asked), 2)

    def test_a_revoked_session_refuses_everything(self):
        self.make()
        context = self.opened()
        self.session.trust({"group"})
        self.session.revoke()
        self.assertEqual(self.session.trusted, frozenset())
        self.call("title_read", context, error="session_revoked")
        with self.assertRaises(contracts.AccessError):
            asyncio.run(self.session.validate_emission({"context": context}, wire_id=1))

    # --- new files and the network

    def test_a_new_file_is_confirmed_in_the_granted_folder_and_never_replaces(self):
        files = _setup.shared("app.mcp_files")
        with tempfile.TemporaryDirectory() as folder:
            outputs = files.OutputFolder(folder)
            self.assertNotIn("export_text", self.make((Level.READ, Level.WRITE)).registry)
            self.assertNotIn("export_text", self.make((Level.READ,), outputs=outputs).registry)
            self.make((Level.READ, Level.EDIT, Level.WRITE), outputs=outputs)
            context = self.opened()
            self.call("export_text", {**context, "name": "list.txt"}, error="confirmation_denied")
            self.assertEqual(list(Path(folder).iterdir()), [])
            self.answers.append("yes")
            answer = self.call("export_text", {**context, "name": "list.txt", "heading": "Heading"})
            self.assertEqual(answer["data"], {"name": "list.txt", "saved": True})
            self.assertEqual((Path(folder) / "list.txt").read_text(encoding="utf-8"), "Heading\nFirst")
            self.assertEqual((self.asked[-1].kind, self.asked[-1].destination), ("file", "list.txt"))
            asked = len(self.asked)
            self.call("export_text", {**context, "name": "list.txt"}, error="destination_exists")
            self.call("export_text", {**context, "name": "../list.txt"}, error="invalid_destination")
            self.call("export_text", {**context, "name": "list.csv"}, error="invalid_destination")
            self.assertEqual(len(self.asked), asked)
            # Allowing a group for the session also allows new files in the granted folder.
            identifier = self.call("title_set", {**context, "title": "Two"})["data"]["proposal_id"]
            self.answers.append("session")
            context = self.call("apply_change", {**context, "proposal_id": identifier})["context"]
            self.call("export_text", {**context, "name": "two.txt"})
            self.assertEqual(len(self.asked), asked + 1)
            self.assertEqual(sorted(path.name for path in Path(folder).iterdir()), ["list.txt", "two.txt"])

    def test_the_network_is_granted_and_trusted_on_its_own(self):
        patcher = mock.patch.dict(os.environ, {"PYTHONPATH": str(HERE)})
        patcher.start()
        self.addCleanup(patcher.stop)
        self.assertNotIn("fetch", self.make().registry)
        self.make((Level.READ, Level.EDIT, Level.NETWORK))
        context = self.opened()
        self.answers.append("session")
        answer = self.call("fetch", {**context, "key": "Notes"})
        expected = (HERE / "_mcp_job.py").read_text(encoding="utf-8").count("Notes")
        self.assertEqual(answer["data"], {"result": str(expected)})
        self.assertEqual((self.asked[-1].kind, self.asked[-1].rows), ("network", ({"key": "Notes"},)))
        self.assertEqual(self.session.trusted, {"network"})
        self.call("fetch", {**context, "key": "Notes"})
        self.assertEqual(len(self.asked), 1)
        identifier = self.call("title_set", {**context, "title": "Two"})["data"]["proposal_id"]
        self.call("apply_change", {**context, "proposal_id": identifier}, error="confirmation_denied")
        self.assertEqual(len(self.asked), 2, "trusting the network does not trust changes")

    # --- the technical audit

    def test_the_audit_notes_changes_without_text_and_blocks_when_it_cannot_write(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "audit.log"
            self.make(audit=self.session_module.FileAudit(path))
            context = self.opened()
            self.call("title_read", context)
            identifier = self.call("title_set", {**context, "title": "Secret title"})["data"]["proposal_id"]
            self.answers.append("yes")
            self.call("apply_change", {**context, "proposal_id": identifier})
            text = path.read_text(encoding="ascii")
            events = [json.loads(line) for line in text.splitlines()]
            self.assertEqual([event["tool"] for event in events], ["title_set", "apply_change", "apply_change"])
            self.assertNotIn("Secret", text)

        class Broken:
            required = True

            def note(self, _event):
                return False

        self.make(audit=Broken())
        context = self.opened()
        identifier = self.call("title_set", {**context, "title": "Renamed"}, error="audit_unavailable")
        self.session.audit = None
        identifier = self.call("title_set", {**context, "title": "Renamed"})["data"]["proposal_id"]
        self.session.audit = Broken()
        self.answers.append("yes")
        self.call("apply_change", {**context, "proposal_id": identifier}, error="audit_unavailable")
        self.assertEqual(self.document.value["title"], "Example")


    # --- the findings of the review of 11/12/2026 (modello-mcp-revisione-20261211_R00.md)

    def trusted_change(self, title, context=None):
        context = context or self.opened()
        identifier = self.call("title_set", {**context, "title": title})["data"]["proposal_id"]
        return self.call("apply_change", {**context, "proposal_id": identifier})["context"]

    def test_b1_in_trust_undo_asks_for_the_operators_own_steps(self):
        self.make()
        self.answers.append("session")
        context = self.trusted_change("By the assistant")
        self.assertEqual(len(self.asked), 1)
        self.document.by_hand_step("By hand")
        self.session.document_changed()
        context = self.opened()
        self.call("undo", context, error="confirmation_denied")       # not its step: it asks, the answer is no
        self.assertEqual((len(self.asked), self.asked[-1].kind), (2, "undo"))
        self.assertEqual(self.asked[-1].rows[0]["after"], "By the assistant")
        self.assertEqual(self.document.value["title"], "By hand")
        self.answers.append("yes")
        context = self.call("undo", context)["context"]               # asked again, yes: the operator's step goes
        self.assertEqual(len(self.asked), 3)
        context = self.call("undo", context)["context"]               # its own step: trusted, no question
        self.assertEqual((len(self.asked), self.document.value["title"]), (3, "Example"))
        self.call("redo", context)                                     # redoing its own step: trusted
        self.assertEqual((len(self.asked), self.document.value["title"]), (3, "By the assistant"))

    def test_c1_a_group_holds_only_operations_of_the_granted_levels(self):
        above = self.catalogue_module.Operation("wipe", "A change at the write level.", {"title": contracts.TEXT},
                                                self.documents.set_title, kind="edit", level=Level.WRITE)
        self.document = self.documents.Notes()
        self.session = self.session_module.Session(
            self.document, self.documents.make_catalogue([above]), self.session_module.Grants({Level.READ, Level.EDIT}),
            confirm=lambda _review: None, name="Notes")
        context = self.opened()
        self.assertNotIn("wipe", self.session.registry)
        self.call("propose_group", {**context, "operations": [{"operation": "wipe", "title": "Wiped"}]},
                  error="invalid_arguments")
        self.assertEqual(self.document.value["title"], "Example")

    def test_c2_the_channels_verbs_are_not_operation_names(self):
        for name in ("list", "validate"):
            with self.assertRaises(ValueError):
                self.catalogue_module.Operation(name, "x", {}, print)

    def test_c3_a_heavy_read_runs_as_a_job_with_a_deadline(self):
        slow = self.catalogue_module.Operation("slow", "A heavy read.", {}, lambda document: {"title":
                                               document.value["title"]}, heavy=True)
        ran = []

        class Jobs(self.session_module.Jobs):
            async def read(self, function, seconds):
                ran.append(seconds)
                return await super().read(function, seconds)

        self.document = self.documents.Notes()
        self.session = self.session_module.Session(
            self.document, self.documents.make_catalogue([slow]), self.session_module.Grants({Level.READ}),
            confirm=lambda _review: None, name="Notes", jobs=Jobs(),
            limits=contracts.Limits(read_seconds=0.2))
        context = self.opened()
        self.assertEqual(self.call("slow", context)["data"], {"title": "Example"})
        self.assertEqual(ran, [0.2])
        self.session.catalogue.operations["slow"] = self.catalogue_module.Operation(
            "slow", "A heavy read.", {}, lambda _document: __import__("time").sleep(2), heavy=True)
        self.call("slow", context, error="operation_timeout")

    def test_c9_the_audit_tells_trust_refusals_and_trusted_changes_apart(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "audit.log"
            self.make(audit=self.session_module.FileAudit(path))
            context = self.opened()
            identifier = self.call("title_set", {**context, "title": "Refused"})["data"]["proposal_id"]
            self.call("apply_change", {**context, "proposal_id": identifier}, error="confirmation_denied")
            self.answers.append("session")
            context = self.trusted_change("One", context)
            self.trusted_change("Two", context)
            self.session.end_trust()
            self.session.revoke()
            events = [json.loads(line) for line in path.read_text(encoding="ascii").splitlines()]
        outcomes = [(event["tool"], event["outcome"]) for event in events if event["tool"] != "title_set"]
        self.assertIn(("apply_change", "denied"), outcomes)
        self.assertIn(("trust", "trust_granted"), outcomes)
        self.assertIn(("apply_change", "confirmed"), outcomes)
        self.assertIn(("apply_change", "trusted"), outcomes)
        self.assertEqual(outcomes[-2:], [("trust", "trust_ended"), ("session", "revoked")])

    def test_c9_a_change_made_is_applied_even_if_the_last_note_fails(self):
        class LastFails:
            required = True
            calls = 0

            def note(self, event):
                LastFails.calls += 1
                return event["outcome"] != "ready" or event["tool"] != "apply_change"

        self.make(audit=LastFails())
        context = self.opened()
        identifier = self.call("title_set", {**context, "title": "Renamed"})["data"]["proposal_id"]
        self.answers.append("yes")
        answer = self.call("apply_change", {**context, "proposal_id": identifier})
        self.assertEqual((answer["data"]["outcome"], self.document.value["title"]), ("applied", "Renamed"))

    def test_c10_trust_has_a_limit_then_the_question_comes_back(self):
        with tempfile.TemporaryDirectory() as folder:
            files = _setup.shared("app.mcp_files")
            self.make((Level.READ, Level.EDIT, Level.WRITE), outputs=files.OutputFolder(folder),
                      limits=contracts.Limits(trusted_per_minute=3))
            context = self.opened()
            self.answers.append("session")
            for index in range(4):
                self.call("export_text", {**context, "name": f"n{index}.txt"})
            self.assertEqual(len(self.asked), 1)                       # the first asked and trusted, three trusted
            self.call("export_text", {**context, "name": "n4.txt"}, error="confirmation_denied")
            self.assertEqual(len(self.asked), 2)                       # the fourth trusted one: asked again
            self.assertEqual(len(list(Path(folder).iterdir())), 4)

    def test_c11_a_list_that_changes_length_gives_a_compact_difference(self):
        entries = [{"id": f"e{number}", "text": f"Entry number {number} of a long list"} for number in range(1, 301)]
        self.make(document=self.documents.Notes({"title": "Long", "entries": entries}))
        context = self.opened()
        added = self.call("entry_add", {**context, "text": "New", "after_id": "e150"})["data"]["changes"]
        self.assertEqual(added, [{"path": ["entries", 150], "before": None, "after": {"id": "e301", "text": "New"},
                                  "before_present": False, "after_present": True}])
        removed = self.propose(context, {"operation": "entry_remove", "entry_id": "e2"},
                               {"operation": "entry_remove", "entry_id": "e299"})["data"]["changes"]
        self.assertEqual([(row["path"], row["before"]["id"], row["after_present"]) for row in removed],
                         [(["entries", 1], "e2", False), (["entries", 298], "e299", False)])
        diff = self.session_module.json_diff
        # one entry changed beside one added: the changed one by its own field, the added one whole
        before = [{"id": "a", "text": "A"}, {"id": "b", "text": "B"}]
        after = [{"id": "a", "text": "A"}, {"id": "b", "text": "B, changed"}, {"id": "c", "text": "C"}]
        self.assertEqual([(row["path"], row["after"]) for row in diff(before, after)],
                         [([1, "text"], "B, changed"), ([2], {"id": "c", "text": "C"})])
        self.assertEqual(list(diff([1, 2, 3], [1, 3])), [{"path": [1], "before": 2, "after": None,
                                                          "before_present": True, "after_present": False}])
        self.assertEqual(list(diff(["x"], [])), [{"path": [0], "before": "x", "after": None,
                                                 "before_present": True, "after_present": False}])

    def test_c12_an_unexpected_error_of_the_app_in_commit_is_change_failed(self):
        class Failing(self.documents.Notes):
            def commit(self, _title, _working):
                raise RuntimeError("the app's own failure")

        self.make(document=Failing())
        context = self.opened()
        identifier = self.call("title_set", {**context, "title": "Renamed"})["data"]["proposal_id"]
        self.answers.append("yes")
        self.call("apply_change", {**context, "proposal_id": identifier}, error="change_failed")
        self.assertEqual(self.call("change_status", {**context, "proposal_id": identifier})["data"]["outcome"],
                         "change_failed")
        self.assertEqual(self.document.value["title"], "Example")

    def test_c13_the_edit_mode_is_checked_at_every_call(self):
        self.make()
        context = self.opened()
        identifier = self.call("title_set", {**context, "title": "Renamed"})["data"]["proposal_id"]
        self.document.can_edit = False                              # the window left its edit mode
        self.call("title_set", {**context, "title": "Again"}, error="read_only")
        self.call("propose_group", {**context, "operations": [{"operation": "title_set", "title": "Again"}]},
                  error="read_only")
        self.call("apply_change", {**context, "proposal_id": identifier}, error="read_only")
        self.assertEqual((self.asked, self.document.value["title"]), ([], "Example"))
        self.assertEqual(self.call("title_read", context)["data"], {"title": "Example"})   # reading goes on
        self.document.can_edit = True
        identifier = self.call("title_set", {**context, "title": "Renamed"})["data"]["proposal_id"]
        self.answers.append(lambda: setattr(self.document, "can_edit", False) or "yes")   # left during the question
        self.call("apply_change", {**context, "proposal_id": identifier}, error="read_only")
        self.assertEqual(self.document.value["title"], "Example")
        self.document.can_edit = True
        context = self.opened()
        self.answers.append("yes")
        identifier = self.call("title_set", {**context, "title": "Renamed"})["data"]["proposal_id"]
        context = self.call("apply_change", {**context, "proposal_id": identifier})["context"]
        self.document.can_edit = False
        self.call("undo", context, error="read_only")
        self.assertEqual(self.document.value["title"], "Renamed")

    def test_m6_trust_ends_after_a_while_without_calls(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "audit.log"
            self.make(limits=contracts.Limits(trust_idle=0.5), audit=self.session_module.FileAudit(path))
            self.assertIsNone(self.session.trust_left())
            self.answers.append("session")
            context = self.trusted_change("One")
            self.assertLessEqual(self.session.trust_left(), 0.5)
            for _ in range(3):                                          # reading keeps the session active
                time.sleep(0.25)
                self.call("title_read", context)
            context = self.trusted_change("Two", context)
            self.assertEqual(len(self.asked), 1)
            time.sleep(0.6)                                              # nothing for longer than trust_idle
            self.assertTrue(self.session.expire_trust())
            self.assertEqual((self.session.trusted, self.session.trust_left()), (frozenset(), None))
            identifier = self.call("title_set", {**context, "title": "Three"})["data"]["proposal_id"]
            self.call("apply_change", {**context, "proposal_id": identifier}, error="confirmation_denied")
            self.assertEqual(len(self.asked), 2)                          # asked again
            events = [json.loads(line) for line in path.read_text(encoding="ascii").splitlines()]
        self.assertIn(("trust", "trust_expired"), [(event["tool"], event["outcome"]) for event in events])
        self.assertEqual(contracts.Limits().trust_idle, contracts.Limits().context_ttl)

    def test_m6_trust_expires_also_when_the_next_call_comes_late(self):
        self.make(limits=contracts.Limits(trust_idle=0.3))
        self.answers.append("session")
        context = self.trusted_change("One")
        time.sleep(0.4)
        identifier = self.call("title_set", {**context, "title": "Two"})["data"]["proposal_id"]
        self.call("apply_change", {**context, "proposal_id": identifier}, error="confirmation_denied")
        self.assertEqual(len(self.asked), 2)

    # --- what an app needs to keep no MCP code of its own (review of 12/12/2026, Q3-Q6)

    def children_find_their_module(self):
        patcher = mock.patch.dict(os.environ, {"PYTHONPATH": str(HERE)})
        patcher.start()
        self.addCleanup(patcher.stop)

    def chosen(self, *titles):
        """Files the operator chose (--input), each with a title."""
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        paths = []
        for number, title in enumerate(titles):
            paths.append(Path(folder.name) / f"other-{number}.json")
            paths[-1].write_text(json.dumps({"title": title}), encoding="utf-8")
        return _setup.shared("app.mcp_files").Inputs(paths)

    def test_q3_the_files_the_operator_chose_reach_the_operations_by_number(self):
        operation = self.catalogue_module.Operation

        def title_of(path):
            return json.loads(path.read_text(encoding="utf-8"))["title"]

        extra = [operation("other_title", "Read the title of a chosen file.", {"other": contracts.INDEX},
                           lambda _document, other: {"title": title_of(other)}, inputs=("other",)),
                 operation("title_from", "Take the title of a chosen file.", {"other": contracts.INDEX},
                           lambda working, other: working.value.update(title=title_of(other)), kind="edit",
                           inputs=("other",))]
        self.make((Level.READ, Level.EDIT), extra=extra)
        self.assertFalse({"other_title", "title_from", "selected_inputs"} & set(self.session.registry))
        self.call("propose_group", {**self.opened(), "operations": [{"operation": "title_from", "other": 0}]},
                  error="invalid_arguments")
        self.make((Level.READ, Level.EDIT), extra=extra, inputs=self.chosen("Zero", "One"))
        context = self.opened()
        self.assertEqual(self.call("selected_inputs", context)["data"]["rows"],
                         [{"input": 0, "name": "other-0.json"}, {"input": 1, "name": "other-1.json"}])
        self.assertEqual(self.call("other_title", {**context, "other": 1})["data"], {"title": "One"})
        self.call("other_title", {**context, "other": 2}, error="unknown_input")
        preview = self.propose(context, {"operation": "title_from", "other": 0})["data"]
        self.assertEqual(preview["operations"], [{"operation": "title_from", "other": 0}])   # a number, not a path
        self.answers.append("yes")
        self.call("apply_change", {**context, "proposal_id": preview["proposal_id"]})
        self.assertEqual(self.document.value["title"], "Zero")
        with self.assertRaises(ValueError):
            operation("named", "An input that is not an argument.", {}, print, inputs=("other",))

    def test_the_review_names_the_operations_and_arguments_as_the_app_does(self):
        operation = self.catalogue_module.Operation
        extra = [operation("title_put", "Change the title.", {"title": contracts.TEXT}, self.documents.set_title,
                           kind="edit", title="Rinomina", labels={"title": "Titolo"})]
        self.make(extra=extra)
        context = self.opened()
        identifier = self.propose(context, {"operation": "title_put", "title": "Nuovo"},
                                  {"operation": "entry_add", "text": "Altra"})["data"]["proposal_id"]
        self.call("apply_change", {**context, "proposal_id": identifier}, error="confirmation_denied")
        self.assertEqual(self.asked[-1].names, {"operations": {"title_put": "Rinomina"},
                                                "arguments": {"title": "Titolo"}})
        text = review.review_text(self.asked[-1])
        self.assertIn('1. Rinomina\nTitolo: "Nuovo"', text)
        self.assertIn('2. Entry add\nText: "Altra"', text)

    def test_a_heavy_read_in_a_child_whose_result_the_app_keeps(self):
        """Operation.keep: what a child read stays with the app for the next calls (a price list opened for its
        searches), on the session's thread; the client gets what keep gives."""
        import threading

        self.children_find_their_module()
        operation = self.catalogue_module.Operation
        threads = []

        def keep(document, rows):
            threads.append(threading.current_thread())
            document.opened = rows
            return {"opened": len(rows)}

        extra = [operation("entries_child", "Open the entries in a child and keep them.", {"times": contracts.INDEX},
                           "_mcp_job", heavy=True, prepare=lambda document, _arguments: document.value["entries"],
                           keep=keep)]
        self.make((Level.READ,), extra=extra)
        self.assertEqual(self.call("entries_child", {**self.opened(), "times": 2})["data"], {"opened": 1})
        self.assertEqual(self.document.opened[0]["text"], "FirstFirst")
        self.assertNotEqual(self.document.opened[0]["process"], os.getpid())
        self.assertEqual(threads, [threading.main_thread()])
        with self.assertRaises(ValueError):
            operation("light", "A light read kept.", {}, print, keep=print)

    def test_q4_a_heavy_read_runs_in_an_offline_child_with_a_deadline(self):
        self.children_find_their_module()
        operation = self.catalogue_module.Operation
        extra = [operation("entries_child", "Read the entries in a child.", {"times": contracts.INDEX}, "_mcp_job",
                           kind="rows", heavy=True, prepare=lambda document, _arguments: document.value["entries"]),
                 operation("slow_child", "A read that never ends.", {}, "_mcp_job", heavy=True)]
        self.make((Level.READ,), extra=extra)
        rows = self.call("entries_child", {**self.opened(), "times": 2})["data"]["rows"]
        self.assertEqual([row["text"] for row in rows], ["FirstFirst"])
        self.assertNotEqual(rows[0]["process"], os.getpid())
        self.make((Level.READ,), extra=extra, limits=contracts.Limits(read_seconds=1))
        self.call("slow_child", self.opened(), error="operation_timeout")
        with self.assertRaises(ValueError):
            operation("light", "A module for a read that is not heavy.", {}, "_mcp_job")
        with self.assertRaises(ValueError):
            operation("light", "Prepared without a job.", {}, print, prepare=print)

    def test_q5_a_new_files_format_is_chosen_by_an_argument_and_prepared_with_the_window(self):
        files = _setup.shared("app.mcp_files")
        operation = self.catalogue_module.Operation

        def export(document, path, format):
            path.write_text(("," if format == "csv" else "\n").join(document.value), encoding="utf-8")

        extra = [operation("export_as", "Write the entries in a chosen format.", {}, export, kind="file",
                           suffix={"text": ".txt", "csv": ".csv"},
                           prepare=lambda document, _arguments: [document.selected, *(
                               entry["text"] for entry in document.value["entries"])])]
        with tempfile.TemporaryDirectory() as folder:
            self.make((Level.READ, Level.WRITE), outputs=files.OutputFolder(folder), extra=extra)
            schema = self.session.registry["export_as"].schema
            self.assertEqual((schema["properties"]["format"], "format" in schema["required"]),
                             ({"enum": ["text", "csv"]}, True))
            context = self.opened()
            self.document.selected = "e1"            # the window's state, read on the session's thread
            self.answers.append("yes")
            self.assertEqual(self.call("export_as", {**context, "name": "list.csv", "format": "csv"})["data"],
                             {"name": "list.csv", "saved": True})
            self.assertEqual((Path(folder) / "list.csv").read_text(encoding="utf-8"), "e1,First")
            self.call("export_as", {**context, "name": "list.txt", "format": "csv"}, error="invalid_destination")
            self.call("export_as", {**context, "name": "list.pdf", "format": "pdf"}, error="invalid_arguments")
        with self.assertRaises(ValueError):
            operation("bad", "A format without its dot.", {}, print, kind="file", suffix={"text": "txt"})
        with self.assertRaises(ValueError):
            operation("bad", "Its own format.", {"format": contracts.TEXT}, print, kind="file", suffix={"text": ".txt"})

    def test_q6_the_network_child_gets_the_apps_own_arguments_from_the_adapter(self):
        self.children_find_their_module()
        with tempfile.TemporaryDirectory() as folder:
            library = Path(folder) / "library.txt"
            library.write_text("Notes Notes Notes", encoding="utf-8")
            extra = [self.catalogue_module.Operation(
                "fetch_library", "Count a word in the app's library.", {"key": contracts.TEXT}, "_mcp_job",
                kind="network", prepare=lambda document, _arguments: {"source": document.library})]
            document = self.documents.Notes()
            document.library = library               # the app's own, never the client's
            self.make((Level.READ, Level.NETWORK), document=document, extra=extra)
            self.assertEqual(list(self.session.registry["fetch_library"].schema["properties"]),
                             ["document_handle", "revision", "key"])
            self.answers.append("yes")
            self.assertEqual(self.call("fetch_library", {**self.opened(), "key": "Notes"})["data"], {"result": "3"})

@unittest.skipUnless(SDK, "needs the optional MCP SDK (mcp==2.3.0) and jsonschema")
class OfficialClient(unittest.TestCase):
    def test_propose_apply_read_undo_and_refusals_over_stdio(self):
        async def scenario(answer):
            async with _mcp_client.connect("session", answer) as client:
                names = {tool.name for tool in (await client.list_tools()).tools}
                _, opened = await _mcp_client.call(client, "open_document")
                context = opened["context"]
                _, proposal = await _mcp_client.call(client, "propose_group", {**context, "operations": [
                    {"operation": "title_set", "title": "Renamed"}, {"operation": "entry_add", "text": "Second"}]})
                identifier = proposal["data"]["proposal_id"]
                refused, applied = await _mcp_client.call(client, "apply_change",
                                                          {**context, "proposal_id": identifier})
                _, status = await _mcp_client.call(client, "change_status", {**context, "proposal_id": identifier})
                result = {"names": names, "refused": refused, "applied": applied, "status": status}
                if not refused:
                    current = applied["context"]
                    _, result["entries"] = await _mcp_client.call(client, "entries", current)
                    result["stale"] = await _mcp_client.call(client, "entries", context)
                    _, result["undone"] = await _mcp_client.call(client, "undo", current)
                return result

        accepted = _mcp_client.run(scenario("yes"))
        self.assertIn("propose_group", accepted["names"])
        self.assertFalse(accepted["refused"])
        self.assertEqual(accepted["status"]["data"]["outcome"], "applied")
        self.assertEqual([row["text"] for row in accepted["entries"]["data"]["rows"]], ["First", "Second"])
        self.assertEqual(accepted["stale"][1]["error"]["code"], "stale_context")
        self.assertEqual((accepted["undone"]["data"]["title"], accepted["undone"]["data"]["entries"]), ("Example", 1))
        denied = _mcp_client.run(scenario("no"))
        self.assertTrue(denied["refused"])
        self.assertEqual(denied["applied"]["error"]["code"], "confirmation_denied")
        self.assertEqual(denied["status"]["data"]["outcome"], "confirmation_denied")


    def test_new_files_and_a_download_in_a_hardened_process(self):
        async def scenario(folder):
            async with _mcp_client.connect("files", "yes:" + folder) as client:
                names = {tool.name for tool in (await client.list_tools()).tools}
                _, opened = await _mcp_client.call(client, "open_document")
                context = opened["context"]
                saved = await _mcp_client.call(client, "export_text", {**context, "name": "notes.txt"})
                again = await _mcp_client.call(client, "export_text", {**context, "name": "notes.txt"})
                fetched = await _mcp_client.call(client, "fetch", {**context, "key": "Notes"})
                return names, saved, again, fetched

        with tempfile.TemporaryDirectory() as folder:
            names, saved, again, fetched = _mcp_client.run(scenario(folder))
            self.assertEqual(sorted(path.name for path in Path(folder).iterdir()), ["notes.txt"])
            self.assertEqual((Path(folder) / "notes.txt").read_text(encoding="utf-8"), "First")
        self.assertTrue({"export_text", "fetch"} <= names)
        self.assertNotIn("propose_group", names)
        self.assertEqual(saved, (False, {**saved[1], "data": {"name": "notes.txt", "saved": True}}))
        self.assertEqual(again[1]["error"]["code"], "destination_exists")
        self.assertFalse(fetched[0])
        self.assertTrue(fetched[1]["data"]["result"].isdigit())


@unittest.skipUnless(SDK, "needs the official MCP SDK")
class OfficialClientForm(unittest.TestCase):
    """ElicitationConsent (mcp_review) with the official client's form, through a Session."""

    def test_the_clients_form_says_yes_each_time_or_refuses(self):
        async def scenario(answer):
            import mcp_types as types

            asked = []

            async def elicitation(_context, params):
                asked.append(params.message)
                if answer is None:
                    return types.ElicitResult(action="decline")
                return types.ElicitResult(action="accept", content={"decision": answer})

            async with _mcp_client.connect("elicit", elicitation=elicitation) as client:
                _, opened = await _mcp_client.call(client, "open_document")
                results = []
                for title in ("First", "Second"):
                    context = opened["context"]
                    _, proposal = await _mcp_client.call(client, "title_set", {**context, "title": title})
                    refused, opened = await _mcp_client.call(
                        client, "apply_change", {**context, "proposal_id": proposal["data"]["proposal_id"]})
                    results.append(refused)
                    if refused:
                        opened = (await _mcp_client.call(client, "open_document"))[1]
                return results, asked, opened

        results, asked, last = _mcp_client.run(scenario("yes"))
        self.assertEqual(results, [False, False])
        self.assertEqual(len(asked), 2)                       # no trust from the client: it is asked each time (B2)
        self.assertTrue(asked[0].startswith("Apply these changes?\nNotes"))
        self.assertEqual(last["data"]["title"], "Second")
        results, asked, _ = _mcp_client.run(scenario(None))
        self.assertEqual(results, [True, True])
        self.assertEqual(len(asked), 2)


if __name__ == "__main__":
    unittest.main()
