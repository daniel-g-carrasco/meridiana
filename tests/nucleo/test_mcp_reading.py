import _setup  # noqa: F401  isolate test profiles
import importlib.util
import json
import re
import tempfile
import unittest
import sys
import time
import asyncio
import threading
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from meridiana.app.mcp.contracts import AccessError, OUTPUT, envelope
from meridiana.app.mcp.contracts import REQUEST
from nucleo.mcp_fixtures import fixture
from nucleo.mcp_client import WireClient


@unittest.skipUnless(importlib.util.find_spec("mcp"), "MCP optional dependency is not installed")
class ReadingTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        from meridiana.app.mcp.files import FileStore
        from meridiana.app.mcp.reading import Reading
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path, self.profile, self.allowed, self.handle = fixture(Path(self.tmp.name))
        self.store = FileStore(self.allowed)
        self.reader = Reading(self.store, self.profile)
        self.addCleanup(self.reader.close)
        opened = await self.reader("get_active_project", {"project_handle": self.handle})
        self.context = opened["context"]

    async def test_all_eight_tools(self):
        calls = [("project_summary", {}), ("read_checks", {}), ("read_selection", {}),
                 ("read_results", {"section": "production"}), ("read_pedigree", {"calculation": "production"})]
        from jsonschema import validate
        for name, arguments in calls:
            result = await self.reader(name, {**self.context, **arguments})
            validate(result, OUTPUT)
        manual = await self.reader("search_manual", {"profile_id": "it", "query": "moduli"})
        validate(manual, OUTPUT)
        self.assertLessEqual(len(manual["data"]["passages"]), 4)

    async def test_same_saved_values_as_meridio(self):
        result = await self.reader("project_summary", self.context)
        self.assertEqual(result["data"]["project"], "MCP esempio")
        self.assertEqual(result["data"]["buildings"], [])
        self.assertFalse(result["data"]["year_computed"])

    async def test_units_and_ratios(self):
        from meridiana.app.mcp.reading import result_payload, units_of
        from meridiana.app.assistant import tools
        sim = SimpleNamespace(monthly={}, p_stc_kw=10.123, p_ac_kw=9, energy_kwh=12345.6,
            specific_yield=1234.56, pr=0.8, chain=[], arrays=[], notes=[])
        energy = {"sim": sim, "econ": SimpleNamespace(kpi={"npv": 1000, "irr": 0.1, "payback": 8.1234, "lcoe": 0.123456})}
        host = SimpleNamespace(energy=lambda: energy)
        for section in ("production", "economics"):
            data = result_payload(host, section)
            self.assertEqual(data, json.loads(tools.read_results(host, tools.State(), section).content))
        data = result_payload(host, "production")
        self.assertEqual(data["pr"], 0.8)
        self.assertEqual(units_of(data)["/pr"], "1")
        econ = result_payload(host, "economics")
        self.assertEqual(econ["irr"], 0.1)
        self.assertEqual(units_of(econ)["/lcoe"], "EUR/kWh")

    async def test_missing_stale_results(self):
        for section in ("production", "strings", "consumption", "economics"):
            result = await self.reader("read_results", {**self.context, "section": section})
            self.assertEqual(result["status"], "not_computed")
            self.assertIsNone(result["data"]["result"])
        self.assertEqual((await self.reader("read_checks", self.context))["status"], "pending")

    async def test_no_headless_selection(self):
        result = await self.reader("read_selection", self.context)
        self.assertEqual(result["status"], "not_available")
        self.assertEqual(result["data"], {"selection": [], "reason": "headless_no_selection"})

    async def test_manual_without_project(self):
        self.allowed.write_text(json.dumps({"version": 1, "projects": []}))
        result = await self.reader("search_manual", {"profile_id": "generic", "query": "moduli"})
        self.assertEqual(result["status"], "ready")
        self.assertIn("manual_context", result["context"])

    async def test_pages_are_complete_bounded_and_isolated(self):
        from jsonschema import validate
        from meridiana.app.mcp.reading import Pages, display_of, units_of

        pages = Pages(units_of=units_of, display_of=display_of)
        answer = envelope({"rows": [{"id": n, "text": "x" * 1000} for n in range(35)]}, context=self.context)
        first = pages.first(answer)
        self.assertIn("pagination", first)
        gathered = list(first["data"]["rows"])
        for n in range(2, first["pagination"]["pages"] + 1):
            page = pages.read(first["pagination"]["answer_id"], n, self.context)
            validate(page, OUTPUT)
            self.assertLessEqual(len(json.dumps(page, ensure_ascii=False).encode()), 16384)
            gathered += page["data"]["rows"]
        self.assertEqual(gathered, answer["data"]["rows"])
        with self.assertRaises(AccessError):
            Pages(units_of=units_of, display_of=display_of).read(first["pagination"]["answer_id"], 2, self.context)
        with self.assertRaises(AccessError):
            pages.first(envelope({"row": "x" * 20000}))

    async def test_revocation_before_reply_and_page(self):
        self.path.write_bytes(b"changed")
        with self.assertRaises(AccessError) as caught:
            await self.reader("project_summary", self.context)
        self.assertEqual(caught.exception.code, "stale_context")

    async def test_invariants(self):
        before = self.path.read_bytes()
        with patch("meridiana.core.model.model.Project.save", side_effect=AssertionError("write")):
            await self.reader("project_summary", self.context)
            await self.reader("read_checks", self.context)
        self.assertEqual(self.path.read_bytes(), before)

    async def test_context_limit_is_shared_with_manual(self):
        for _ in range(32):
            await self.reader("search_manual", {"profile_id": "it", "query": "moduli"})
        self.assertLessEqual(len(self.reader.contexts) + len(self.reader.manual_contexts) + len(self.reader.opening), 32)

    async def test_operational_budget_includes_opening(self):
        clock = [0.0]
        original = self.store.open
        def delayed(handle):
            clock[0] += 6
            return original(handle)
        with patch("meridiana.app.mcp.reading.time.monotonic", lambda: clock[0]), patch.object(self.store, "open", delayed):
            with self.assertRaises(AccessError) as caught:
                await self.reader("get_active_project", {"project_handle": self.handle})
        self.assertEqual(caught.exception.code, "operation_timeout")

    async def test_slow_open_is_cancelled_at_the_operational_deadline(self):
        original = self.store.open
        release, finished = threading.Event(), threading.Event()
        def delayed(handle):
            try:
                release.wait(1)
                return original(handle)
            finally:
                finished.set()
        started = time.perf_counter()
        with patch("meridiana.app.mcp.reading.OPERATION_TIMEOUT", 0.02, create=True), patch.object(self.store, "open", delayed):
            try:
                with self.assertRaises(AccessError) as caught:
                    await self.reader("get_active_project", {"project_handle": self.handle})
                self.assertEqual(caught.exception.code, "operation_timeout")
                self.assertLess(time.perf_counter() - started, 0.12)
            finally:
                release.set()
                self.assertTrue(await asyncio.to_thread(finished.wait, 1))

    async def test_cancellation_releases_consent_and_private_context(self):
        from meridiana.app.mcp.files import FileStore
        from meridiana.app.mcp.reading import Reading
        _, profile, allowed, handle = fixture(Path(self.tmp.name) / "cancel", reserved=True)
        store = FileStore(allowed)
        reader = Reading(store, profile)
        entered = asyncio.Event()
        class Wait:
            async def consent(self, key, message):
                entered.set()
                await asyncio.Event().wait()
        token = REQUEST.set(Wait())
        try:
            task = asyncio.create_task(reader("get_active_project", {"project_handle": handle}))
            await asyncio.wait_for(entered.wait(), 3)
            self.assertEqual(reader.active, 0, "human consent must not occupy the operational queue")
            task.cancel()
            with self.assertRaises(asyncio.CancelledError):
                await task
            self.assertEqual(reader.policy.pending, 0)
            self.assertEqual(reader.opening, {})
            self.assertEqual(store.snapshots, {})
        finally:
            REQUEST.reset(token)
            reader.close()


@unittest.skipUnless(importlib.util.find_spec("mcp"), "MCP optional dependency is not installed")
class WorkerReadingTests(unittest.TestCase):
    def test_explicit_profile_language_controls_display(self):
        with tempfile.TemporaryDirectory() as directory:
            path, profile, allowed, handle = fixture(Path(directory))
            config_path = profile / "quick-profile/config/config.json"
            config_path.write_text(json.dumps({"version": 37, "language": "it"}))
            command = [sys.executable, "-B", "-m", "meridiana.app.mcp", "--profile", str(profile), "--allowlist", str(allowed)]
            with WireClient(command) as client:
                opened = client.call("get_active_project", {"project_handle": handle})["result"]["structuredContent"]
                summary = client.call("project_summary", opened["context"])["result"]["structuredContent"]
                self.assertIn(",", summary["display"]["/site/lat"])

    def test_project_reads_on_true_stdio_and_isolated_pages(self):
        with tempfile.TemporaryDirectory() as directory:
            path, profile, allowed, handle = fixture(Path(directory), buildings=60)
            command = [sys.executable, "-B", "-m", "meridiana.app.mcp", "--profile", str(profile), "--allowlist", str(allowed)]
            with WireClient(command) as first, WireClient(command) as second:
                context = first.call("get_active_project", {"project_handle": handle})["result"]["structuredContent"]["context"]
                summary = first.call("project_summary", context)["result"]["structuredContent"]
                self.assertNotIn("error", summary, summary)
                pagination = summary["pagination"]
                rows = list(summary["data"]["buildings"])
                for page in range(2, pagination["pages"] + 1):
                    args = {**context, "answer_id": pagination["answer_id"], "page": page}
                    reply = first.call("read_more", args)
                    self.assertLessEqual(len(json.dumps(reply, ensure_ascii=False).encode()), 16384)
                    rows += reply["result"]["structuredContent"]["data"]["buildings"]
                self.assertEqual(len(rows), 60)
                denied = second.call("read_more", {**context, "answer_id": pagination["answer_id"], "page": 2})
                self.assertTrue(denied["result"]["isError"])
                for name, args in (("read_checks", {}), ("read_selection", {}),
                                   ("read_results", {"section": "production"}),
                                   ("read_pedigree", {"calculation": "production"})):
                    self.assertFalse(first.call(name, {**context, **args})["result"]["isError"], name)

    def test_manual_queries_on_true_stdio(self):
        with tempfile.TemporaryDirectory() as directory:
            _, profile, allowed, _ = fixture(Path(directory))
            config_path = profile / "quick-profile/config/config.json"
            config_path.write_text(json.dumps({"version": 42, "language": "it"}))
            command = [sys.executable, "-B", "-m", "meridiana.app.mcp", "--profile", str(profile),
                       "--allowlist", str(allowed)]
            with WireClient(command) as client:
                for query in ("moduli", "FV", "MCP", "qzx", "..."):
                    with self.subTest(query=query):
                        reply = client.call("search_manual", {"query": query, "profile_id": "it"})
                        result = reply["result"]
                        self.assertFalse(result["isError"], result["structuredContent"])
                        self.assertLessEqual(len(json.dumps(reply, ensure_ascii=False).encode()), 16384)
                        answer = result["structuredContent"]
                        self.assertEqual(answer["status"], "ready")
                        self.assertIn("manual_context", answer["context"])
                        passages = answer["data"]["passages"]
                        self.assertLessEqual(len(passages), 4)
                        self.assertLessEqual(len(answer["data"]["commands"]), 6)
                        if query in ("qzx", "..."):
                            self.assertEqual(answer["data"], {"passages": [], "commands": []})
                        else:
                            self.assertTrue(passages)
                            self.assertTrue(any(re.search(rf"\b{query}\b", row["heading"] + " " + row["text"], re.I)
                                                for row in passages), passages)
