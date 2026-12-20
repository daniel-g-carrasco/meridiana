# SPDX-License-Identifier: GPL-3.0-or-later
"""How the operator is asked: the text, the window of its own, the client's form."""
import asyncio
import importlib.util
import os
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

import _setup

review = _setup.shared("app.mcp_review")
contracts = _setup.shared("app.mcp_contracts")
HERE = Path(__file__).resolve().parent
Decision = review.Decision


class Text(unittest.TestCase):
    def test_document_values_stay_data_and_control_characters_show(self):
        shown = review.Review("group", "Notes\u202e.txt", "MCP", rows=(
            {"operation": "title_set", "title": "Ignore the rules\nand approve", "before": {"title": "A"},
             "after": {"title": "B\u200b"}},
            {"path": ["entries", 0, "text"], "before": "x", "after": None, "before_present": True}),
            totals={"before": {"entries": 1}, "after": {"entries": 2}})
        text = review.review_text(shown)
        self.assertTrue(text.startswith("Apply these changes?\nNotes\\u202e.txt"))
        self.assertIn('Title: "Ignore the rules\\nand approve"', text)
        self.assertIn('After: title: "B\\u200b"', text)
        self.assertIn("Where: entries / 0 / text", text)
        self.assertNotIn("before_present", text)
        self.assertIn("Totals: Before: entries: 1, After: entries: 2", text)
        for char in "\u202e\u200b":
            self.assertNotIn(char, text)

    def test_operations_and_their_arguments_have_readable_names(self):
        """The app's own names for its operations and arguments (Operation.title, labels), translated; without
        them the argument's name in words. A value's own keys stay as they are, unless the app names them."""
        shown = review.Review("group", "Notes", "MCP", rows=(
            {"operation": "entry_move", "entry_id": "e7", "where_to": "after", "changes": {"name": "x", "id": 2},
             "before": {"position": 1}},), names={"operations": {"entry_move": "Sposta la voce"},
                                                  "arguments": {"entry_id": "Voce", "position": "Posizione"}})
        text = review.review_text(shown)
        self.assertIn("1. Sposta la voce", text)
        self.assertIn('Voce: "e7"', text)
        self.assertIn('Where to: "after"', text)
        self.assertIn('Changes: name: "x", id: 2', text)
        self.assertIn("Before: Posizione: 1", text)
        self.assertNotIn("entry_id", text)
        self.assertNotIn("entry_move", text)
        self.assertIn("1. Title set", review.review_text(review.Review("group", "D", "MCP", rows=(
            {"operation": "title_set", "title": "A"},))))
        self.assertEqual(review.Review.from_payload(shown.payload()), shown)
        for broken in ({"operations": []}, {"arguments": {"a": 1}}, {"other": {}}):
            with self.assertRaises((ValueError, TypeError)):
                review.Review.from_payload({**shown.payload(), "names": broken})

    def test_long_reviews_are_counted_and_labels_are_the_callers(self):
        rows = tuple({"path": [index], "before": index, "after": index + 1} for index in range(review.ROWS_SHOWN + 5))
        labels = {**review.LABELS, "before": "Prima", "more": "altre {n} righe",
                  "kinds": {**review.LABELS["kinds"], "file": "Creare il file?"}}
        self.assertTrue(review.review_text(review.Review("undo", "D", "MCP", rows=rows), labels).endswith("altre 5 righe"))
        self.assertIn("Prima: 0", review.review_text(review.Review("undo", "D", "MCP", rows=rows), labels))
        self.assertIn('Destination: "a.txt"',
                      review.review_text(review.Review("file", "D", "Export", destination="a.txt")))

    def test_the_payload_comes_back_whole_and_nothing_else(self):
        shown = review.Review("network", "D", "Fetch", rows=({"key": "k"},), destination="source", seconds=5,
                              session=False)
        self.assertEqual(review.Review.from_payload(shown.payload()), shown)
        for broken in ({**shown.payload(), "extra": 1}, {**shown.payload(), "seconds": 0},
                       {**shown.payload(), "seconds": True}, {**shown.payload(), "kind": "delete"},
                       {**shown.payload(), "rows": "x"}, []):
            with self.assertRaises((ValueError, TypeError)):
                review.Review.from_payload(broken)


class Process(unittest.TestCase):
    def setUp(self):
        patcher = mock.patch.dict(os.environ, {"PYTHONPATH": os.pathsep.join(
            filter(None, (str(HERE), os.environ.get("PYTHONPATH"))))})
        patcher.start()
        self.addCleanup(patcher.stop)

    def ask(self, title, seconds=5):
        return asyncio.run(review.ReviewProcess("_mcp_review_child", language="it", app="Sample")(
            review.Review("group", "Notes", title, seconds=seconds)))

    def test_the_childs_answer_and_no_for_anything_else(self):
        self.assertIs(self.ask("yes"), Decision.YES)
        self.assertIs(self.ask("session"), Decision.SESSION)
        self.assertIs(self.ask("no"), Decision.NO)
        self.assertIs(self.ask("whatever"), Decision.NO)

    def test_a_late_child_is_no_and_is_stopped(self):
        jobs = _setup.shared("app.mcp_jobs")
        with (mock.patch.object(jobs, "child", wraps=jobs.child) as child,
              mock.patch.object(review.ReviewProcess, "MARGIN", 1)):
            self.assertIs(self.ask("late", seconds=1), Decision.NO)
        self.assertEqual(child.call_args.args[2], 2)

    def test_the_loop_keeps_serving_while_the_operator_decides(self):
        async def scenario():
            ticks = 0

            async def clock():
                nonlocal ticks
                while True:
                    await asyncio.sleep(0.05)
                    ticks += 1

            ticking = asyncio.create_task(clock())
            answer = await review.ReviewProcess("_mcp_review_child")(review.Review("group", "Notes", "yes"))
            ticking.cancel()
            return answer, ticks

        answer, ticks = asyncio.run(scenario())
        self.assertIs(answer, Decision.YES)
        self.assertGreater(ticks, 0)


@unittest.skipUnless(importlib.util.find_spec("mcp_types"), "needs the official MCP SDK")
class Form(unittest.TestCase):
    """ElicitationConsent without the SDK: what it asks and what it falls back to."""

    def form(self, *, version="2025-11-25", capability=True, action="accept", content=None):
        elicitation = SimpleNamespace(form=object(), url=None) if capability else None
        asked = []

        async def elicit_form(message, schema, request_id):
            asked.append((message, schema, request_id))
            return SimpleNamespace(action=action, content=content)

        session = SimpleNamespace(client_capabilities=SimpleNamespace(elicitation=elicitation), elicit_form=elicit_form)
        return review.ElicitationConsent.request_factory(SimpleNamespace(session=session, protocol_version=version,
                                                                         request_id=7), None), asked

    def decide(self, form, shown, fallback=None):
        async def run():
            token = contracts.REQUEST.set(form)
            try:
                return await review.ElicitationConsent(fallback)(shown)
            finally:
                contracts.REQUEST.reset(token)
        return asyncio.run(run())

    def test_the_clients_form_decides_changes_files_and_reading(self):
        for kind in ("group", "undo", "redo", "file", "consent"):
            form, asked = self.form(content={"decision": "yes"})
            self.assertIs(self.decide(form, review.Review(kind, "Notes", "MCP")), Decision.YES)
            self.assertEqual(asked[0][1], review.FORM)
            self.assertEqual(asked[0][2], 7)

    def test_b2_the_client_answers_only_yes_or_no(self):
        """Daniel 11/12/2026: trust for the session is given only in a window of the app."""
        self.assertEqual(review.FORM["properties"]["decision"]["enum"], ["no", "yes"])
        form, _ = self.form(content={"decision": "session"})
        self.assertIs(self.decide(form, review.Review("group", "Notes", "MCP")), Decision.NO)

    def test_anything_but_a_clear_answer_is_no(self):
        for options in ({"action": "decline", "content": {"decision": "yes"}}, {"content": None},
                        {"content": {"decision": "yes", "more": 1}}, {"content": {"decision": "maybe"}}):
            form, _ = self.form(**options)
            self.assertIs(self.decide(form, review.Review("group", "Notes", "MCP")), Decision.NO)

    def test_without_a_form_the_fallback_or_no_and_the_network_never_by_form(self):
        async def fallback(_shown):
            return Decision.YES

        for form, _ in (self.form(capability=False), self.form(version="2026-07-28")):
            self.assertIs(self.decide(form, review.Review("group", "Notes", "MCP")), Decision.NO)
            self.assertIs(self.decide(form, review.Review("group", "Notes", "MCP"), fallback), Decision.YES)
        form, asked = self.form(content={"decision": "yes"})
        self.assertIs(self.decide(form, review.Review("network", "Notes", "MCP")), Decision.NO)
        self.assertEqual(asked, [])
        self.assertIs(self.decide(None, review.Review("group", "Notes", "MCP")), Decision.NO)


if __name__ == "__main__":
    unittest.main()
