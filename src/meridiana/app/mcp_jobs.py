# SPDX-License-Identifier: GPL-3.0-or-later
"""Heavy reads in a cancellable child without the network, one download in a child with it,
and bounded reads in threads.

The MCP process itself never has the network. A child is a module of the app run with the same
Python (python -m <module>); its arguments never contain an address sent by the client."""
from __future__ import annotations

import asyncio
import json
import os
import sys
import threading
import time

from .mcp_contracts import RESPONSE_LIMIT, AccessError
from .mcp_runtime import deny_network

OUTPUT_LIMIT = 64 * 1024 * 1024
# What the network child may print: its answer goes to the client inside one response, which carries it twice and
# escaped (mcp_contracts.response_size). A quarter of the response leaves room for both (review M4).
NETWORK_OUTPUT = RESPONSE_LIMIT // 4


def _sources():
    """The environment of a child: the folder of this app's package first on its path, so that the child
    runs the same code as its parent also when the app runs from its sources (python -m <package>)."""
    top = sys.modules.get(__package__.split(".")[0])
    folder = os.path.dirname(os.path.dirname(os.path.abspath(top.__file__))) if getattr(top, "__file__", None) else ""
    if not folder:
        return None
    return {**os.environ, "PYTHONPATH": os.pathsep.join(filter(None, (folder, os.environ.get("PYTHONPATH"))))}


async def child(arguments, payload, timeout, failure, limit):
    """python -m <arguments...> with the same Python: payload on stdin (or nothing), stdout back.
    A timeout, a failure or more than limit bytes raise AccessError."""
    process = await asyncio.create_subprocess_exec(
        sys.executable, "-m", *arguments,
        stdin=asyncio.subprocess.PIPE if payload is not None else asyncio.subprocess.DEVNULL,
        stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.DEVNULL, env=_sources())
    try:
        output, _ = await asyncio.wait_for(process.communicate(payload), timeout=timeout)
    except TimeoutError as error:
        raise AccessError("operation_timeout") from error
    finally:
        if process.returncode is None:
            process.kill()
            await process.wait()
    if process.returncode or len(output) > limit:
        raise AccessError(failure)
    return output


async def offline(module: str, operation: str, payload, *, timeout: float = 60):
    """Run operation(*payload) in the module's serve_child, without the network. Returns its JSON.
    A path in the payload goes as its text."""
    output = await child([module, operation], json.dumps(payload, ensure_ascii=False, default=str).encode("utf-8"),
                          timeout, "document_operation_failed", OUTPUT_LIMIT)
    try:
        return json.loads(output)
    except ValueError as error:
        raise AccessError("document_operation_failed") from error


async def network(module: str, arguments: list[str], *, timeout: float = 300) -> str:
    """The only child with the network: one call, one short-lived process. Returns its text output."""
    output = await child([module, *arguments], None, timeout, "download_failed", NETWORK_OUTPUT)
    try:
        return output.decode("utf-8").strip()
    except UnicodeError as error:
        raise AccessError("download_failed") from error


def serve_child(operations, argv=None):
    """The body of an offline child: python -m <module> <operation>, payload on stdin as a JSON list."""
    deny_network()
    argv = sys.argv[1:] if argv is None else argv
    try:
        result = operations[argv[0]](*json.load(sys.stdin.buffer))
        sys.stdout.buffer.write(json.dumps(result, ensure_ascii=False, default=str).encode("utf-8"))
    except Exception:  # noqa: BLE001 - the parent sees only a failure code, never a traceback
        sys.exit(1)


def serve_network(function, argv=None):
    """The body of a network child: python -m <module> <arguments...>, the result on stdout."""
    argv = sys.argv[1:] if argv is None else argv
    try:
        print(function(*argv))
    except Exception:  # noqa: BLE001 - the parent sees only a failure code
        sys.exit(1)


class Budget:
    """Synchronous read work in a thread, with a deadline and at most `limit` jobs at once (anyio, from the SDK).

    The owner has `work_lock` (see work_lock()) and an `active` count."""

    def __init__(self, owner, seconds=5, *, deadline=None, limit=8):
        self.owner = owner
        self.limit = limit
        self.deadline = deadline if deadline is not None else time.monotonic() + seconds

    def extend(self, seconds):
        self.deadline += seconds

    async def call(self, function, *args):
        import anyio

        owner = self.owner
        with owner.work_lock:
            if owner.active >= self.limit:
                raise AccessError("busy")
            owner.active += 1
        job = {"started": False, "released": False}

        def release():
            with owner.work_lock:
                if not job["released"]:
                    owner.active -= 1
                    job["released"] = True

        def work():
            with owner.work_lock:
                if job["released"]:
                    return None
                job["started"] = True
            try:
                return function(*args)
            finally:
                release()

        try:
            # AnyIO workers are daemon threads. Abandoned reads cannot keep the stdio process alive.
            with anyio.fail_after(max(0, self.deadline - time.monotonic())):
                return await anyio.to_thread.run_sync(work, abandon_on_cancel=True)
        except TimeoutError as error:
            raise AccessError("operation_timeout") from error
        finally:
            with owner.work_lock:
                if not job["started"]:
                    release()


def work_lock():
    return threading.RLock()
