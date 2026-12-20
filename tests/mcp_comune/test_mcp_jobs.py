# SPDX-License-Identifier: GPL-3.0-or-later
"""Children with and without the network, bounded thread work, and the hardened MCP process."""
import asyncio
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import _setup

contracts = _setup.shared("app.mcp_contracts")
jobs = _setup.shared("app.mcp_jobs")
HERE = Path(__file__).resolve().parent


class Children(unittest.TestCase):
    def setUp(self):
        # The children import _mcp_job and _setup from this folder, as an app's children import its package.
        patcher = mock.patch.dict(os.environ, {"PYTHONPATH": os.pathsep.join(
            filter(None, (str(HERE), os.environ.get("PYTHONPATH"))))})
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_an_offline_child_answers_in_json_and_has_no_network(self):
        self.assertEqual(asyncio.run(jobs.offline("_mcp_job", "double", [21])), {"twice": 42})
        with self.assertRaises(contracts.AccessError) as error:
            asyncio.run(jobs.offline("_mcp_job", "connect", []))
        self.assertEqual(error.exception.code, "document_operation_failed")
        with self.assertRaises(contracts.AccessError) as error:
            asyncio.run(jobs.offline("_mcp_job", "wait", [30], timeout=1))
        self.assertEqual(error.exception.code, "operation_timeout")

    def test_the_network_child_may_open_sockets_and_answers_in_text(self):
        expected = (HERE / "_mcp_job.py").read_text(encoding="utf-8").count("Notes")
        self.assertEqual(asyncio.run(jobs.network("_mcp_job", [json.dumps({"key": "Notes"})])),
                         str(expected))
        with self.assertRaises(contracts.AccessError) as error:
            asyncio.run(jobs.network("_mcp_job", ["not json"]))
        self.assertEqual(error.exception.code, "download_failed")

    @unittest.skipUnless(importlib.util.find_spec("anyio"), "Budget runs on anyio, part of the optional MCP SDK")
    def test_a_budget_bounds_the_jobs_at_once(self):
        class Owner:
            work_lock = jobs.work_lock()
            active = 0

        owner = Owner()
        budget = jobs.Budget(owner, 5, limit=1)
        self.assertEqual(asyncio.run(budget.call(lambda: 7)), 7)
        owner.active = 1
        with self.assertRaises(contracts.AccessError) as error:
            asyncio.run(budget.call(lambda: 7))
        self.assertEqual(error.exception.code, "busy")


HARDENED = r"""
import json, os, subprocess, sys, tempfile
from pathlib import Path
import _setup
runtime = _setup.shared("app.mcp_runtime")
folder, single, outside = map(Path, sys.argv[1:4])
early = os.open(outside / "keep.txt", os.O_WRONLY | os.O_APPEND)   # a file outside, opened before
runtime.harden(writes=[folder, single], children=["_mcp_job"])
outcome = {}
def attempt(name, action):
    try:
        action()
        outcome[name] = "allowed"
    except PermissionError:
        outcome[name] = "refused"
attempt("granted_file", lambda: single.write_text("x"))
attempt("inside_folder", lambda: (folder / "a.txt").write_text("x"))
def publish():
    staging = tempfile.TemporaryDirectory(dir=folder)
    (Path(staging.name) / "b.txt").write_text("x")
    os.rename(Path(staging.name) / "b.txt", folder / "b.txt")
    staging.cleanup()
attempt("publish", publish)
def atomic():
    # how the apps save: a temporary file beside the target, written through its descriptor, then renamed
    descriptor, temporary = tempfile.mkstemp(dir=folder, suffix=".tmp")
    with os.fdopen(descriptor, "wb") as stream:
        stream.write(b"x")
    os.replace(temporary, folder / "c.txt")
    with tempfile.NamedTemporaryFile(dir=folder, delete=False) as named:
        named.write(b"y")
    os.replace(named.name, folder / "d.txt")
attempt("atomic", atomic)
attempt("descriptor_outside", lambda: open(early, "ab", closefd=False).write(b"x"))
attempt("outside", lambda: (outside / "c.txt").write_text("x"))
attempt("rename_out", lambda: os.rename(folder / "a.txt", outside / "a.txt"))
attempt("remove_outside", lambda: os.remove(outside / "keep.txt"))
attempt("declared_child", lambda: subprocess.run([sys.executable, "-m", "_mcp_job", "double"], input=b"[1]",
                                                 capture_output=True, check=True))
attempt("quiet_child", lambda: subprocess.run([sys.executable, "-m", "_mcp_job", "double"], input=b"[1]",
                                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True))
attempt("other_child", lambda: subprocess.run([sys.executable, "-m", "json.tool", "--help"], capture_output=True))
attempt("shell", lambda: os.system("echo hi"))
print(json.dumps(outcome))
"""


class Answers(unittest.TestCase):
    def test_m4_what_a_download_may_answer_fits_one_response(self):
        """The network child's output is bounded so that the session's answer with it reaches the client: no download
        that succeeds and then fails as result_too_large (review M4)."""
        text = ('{"source": "Prezzario 2026", "rows": 1234, "note": "ok"} ' * 2000)[:jobs.NETWORK_OUTPUT]
        context = {"document_handle": "h" * 32, "revision": "r" * 32}
        self.assertLessEqual(contracts.response_size(contracts.envelope({"result": text}, context=context)),
                             contracts.RESPONSE_LIMIT)


class Hardened(unittest.TestCase):
    def test_writes_and_children_stay_within_the_grants(self):
        with tempfile.TemporaryDirectory() as root:
            folder, outside = Path(root) / "out", Path(root) / "elsewhere"
            folder.mkdir()
            outside.mkdir()
            (outside / "keep.txt").write_text("keep", encoding="utf-8")
            single = Path(root) / "audit.log"
            environment = {**os.environ, "PYTHONPATH": str(HERE)}
            result = subprocess.run([sys.executable, "-c", HARDENED, str(folder), str(single), str(outside)],
                                    check=False, cwd=HERE, env=environment, capture_output=True, text=True,
                                    timeout=60)
            self.assertEqual(result.returncode, 0, result.stderr)
            outcome = json.loads(result.stdout.splitlines()[-1])
            self.assertEqual(outcome, {"granted_file": "allowed", "inside_folder": "allowed", "publish": "allowed",
                                       "atomic": "allowed", "descriptor_outside": "refused", "outside": "refused", "rename_out": "refused", "remove_outside": "refused",
                                       "declared_child": "allowed", "quiet_child": "allowed", "other_child": "refused",
                                       "shell": "refused"})
            self.assertEqual(sorted(path.name for path in outside.iterdir()), ["keep.txt"])
            self.assertEqual(sorted(path.name for path in folder.iterdir()), ["a.txt", "b.txt", "c.txt", "d.txt"])


if __name__ == "__main__":
    unittest.main()
