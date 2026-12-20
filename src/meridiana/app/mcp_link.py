# SPDX-License-Identifier: GPL-3.0-or-later
"""The local channel between an MCP process and the app's open window, without a toolkit.

The window listens (the Casa kit, gui/casa/mcp_link.py) on a name made from the app and a session
code; the MCP process connects with the code the operator copied. One request per connection: a
JSON line {"code", "client", "tool", "arguments"} and one JSON line back, the envelope or a failure.
The code is checked in constant time, never appears in the channel's name, and serves one client:
the first that connects (Daniel 10/12/2026, decision 6). Same user only: a Windows pipe opened with
SECURITY_IDENTIFICATION, an AF_UNIX socket in the user's runtime folder."""
from __future__ import annotations

import asyncio
import hashlib
import hmac
import json
import os
import re
import secrets
import socket
import tempfile
import time
from pathlib import Path

from .mcp_contracts import (
    REQUEST_LIMIT,
    RESPONSE_LIMIT,
    AccessError,
    Limits,
    ToolSpec,
    failure,
    level_of,
    require_permission,
    response_size,
)

CODE = re.compile(r"[0-9a-f]{48}")
CLIENT = re.compile(r"[0-9a-f]{32}")
CONNECT = 5          # seconds to reach the window and send the request
# The answer may wait for the operator and then for one download in its child.
WAIT = Limits().confirm_seconds + 300 + 30
LIST, VALIDATE = "list", "validate"
FIELDS = {"code", "client", "tool", "arguments"}


def new_code():
    return secrets.token_hex(24)


def endpoint(app_id: str, code: str, *, flatpak: bool | None = None) -> str:
    """The channel's name: a Windows pipe name, or the path of a socket in the user's runtime folder."""
    if not isinstance(code, str) or not CODE.fullmatch(code):
        raise AccessError("invalid_session")
    suffix = hashlib.sha256(f"{app_id}\0{code}".encode()).hexdigest()[:32]
    if flatpak is None:
        flatpak = os.environ.get("FLATPAK_ID") == app_id
    if flatpak:
        runtime = Path(os.environ.get("XDG_RUNTIME_DIR", ""))
        if not runtime.is_absolute():
            raise AccessError("window_unavailable")
        # Flatpak shares only this per-app runtime folder with the host.
        return str(runtime / "app" / app_id / f"mcp-{suffix}")
    name = f"mcp-{suffix}"
    if os.name == "nt":
        return name
    runtime = os.environ.get("XDG_RUNTIME_DIR", "")
    return str(Path(runtime if Path(runtime).is_absolute() else tempfile.gettempdir()) / name)


def frame(value) -> bytes:
    return (json.dumps(value, ensure_ascii=False, allow_nan=False, separators=(",", ":")) + "\n").encode("utf-8")


# --- the MCP process's side

def _read_line(read):
    result = bytearray()
    while len(result) <= RESPONSE_LIMIT:
        data = read(RESPONSE_LIMIT + 1 - len(result))
        if not data:
            break
        result.extend(data)
        if result.endswith(b"\n"):
            return json.loads(result)
    raise AccessError("window_unavailable")


def _windows(name, raw, wait):
    import _winapi as pipe

    # The window may not impersonate this process, even if something else owns the name.
    security_identification = 0x00110000
    handle = pipe.CreateFile("\\\\.\\pipe\\" + name, pipe.GENERIC_READ | pipe.GENERIC_WRITE, 0, pipe.NULL,
                             pipe.OPEN_EXISTING, pipe.FILE_FLAG_OVERLAPPED | security_identification, pipe.NULL)

    def finish(operation, error, deadline):
        if error not in (0, pipe.ERROR_IO_PENDING):
            raise OSError(error, "local pipe operation")
        if error == pipe.ERROR_IO_PENDING:
            left = max(0, int(1000 * (deadline - time.monotonic())))
            if pipe.WaitForSingleObject(operation.event, left) != pipe.WAIT_OBJECT_0:
                operation.cancel()
                operation.GetOverlappedResult(True)
                raise TimeoutError("local pipe operation")
        count, error = operation.GetOverlappedResult(True)
        if error:
            raise OSError(error, "local pipe operation")
        return count

    try:
        if finish(*pipe.WriteFile(handle, raw, overlapped=True), time.monotonic() + CONNECT) != len(raw):
            raise OSError("incomplete pipe request")
        deadline = time.monotonic() + wait

        def read(limit):
            operation, error = pipe.ReadFile(handle, limit, overlapped=True)
            count = finish(operation, error, deadline)
            return operation.getbuffer()[:count]

        return _read_line(read)
    finally:
        pipe.CloseHandle(handle)


def _posix(name, raw, wait):
    with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as local:
        local.settimeout(CONNECT)
        local.connect(name)
        local.sendall(raw)
        deadline = time.monotonic() + wait

        def read(limit):
            local.settimeout(max(0.001, deadline - time.monotonic()))
            return local.recv(limit)

        return _read_line(read)


def exchange(name: str, packet: dict, *, wait: float = WAIT) -> dict:
    """One request to the window and its answer; the window's refusal raises AccessError with its code."""
    raw = frame(packet)
    if len(raw) > REQUEST_LIMIT:
        raise AccessError("request_too_large")
    try:
        answer = (_windows if os.name == "nt" else _posix)(name, raw, wait)
        if not isinstance(answer, dict):
            raise ValueError("window answer")
    except (OSError, ValueError, RecursionError) as error:
        raise AccessError("window_unavailable") from error
    if "error" in answer:
        code = answer["error"].get("code") if isinstance(answer["error"], dict) else None
        raise AccessError(code if isinstance(code, str) else "window_unavailable")
    return answer


class WindowClient:
    """The dispatch of serve_stdio for an MCP process attached to the open window."""

    def __init__(self, app_id: str, code: str, *, flatpak: bool | None = None, wait: float = WAIT):
        self.endpoint = endpoint(app_id, code, flatpak=flatpak)
        self.code, self.wait = code, wait
        self.client = secrets.token_hex(16)
        self.registry = {}
        offset = 0
        while offset is not None:
            page = self.exchange(LIST, {"offset": offset})
            for row in page["data"]["tools"]:
                spec = ToolSpec(row["name"], row["description"], row["schema_json"], level=level_of(row["level"]))
                self.registry[spec.name] = spec
            offset = page["data"]["next_offset"]
        self.levels = frozenset(spec.access for spec in self.registry.values())

    def authorize(self, level, _arguments):
        require_permission(self.levels, level_of(level))

    def exchange(self, tool, arguments):
        return exchange(self.endpoint, {"code": self.code, "client": self.client, "tool": tool,
                                        "arguments": arguments}, wait=self.wait)

    async def __call__(self, name, arguments):
        return await asyncio.to_thread(self.exchange, name, arguments)

    async def validate_emission(self, structured, *, wire_id):
        if structured.get("context"):
            await asyncio.to_thread(self.exchange, VALIDATE, structured["context"])


# --- the window's side: everything but the sockets

class Pending:
    """A result that comes later on the window's thread: what the session awaits instead of a loop of asyncio.

    `resolve` and `fail` once; `then` runs the callbacks, on the window's thread. No toolkit: the Qt kit and a GTK
    window use the same (review M5)."""

    def __init__(self):
        self.done, self.value, self.error, self._then = False, None, None, []

    def resolve(self, value=None):
        self._finish(value, None)

    def fail(self, error):
        self._finish(None, error)

    def _finish(self, value, error):
        if self.done:
            return
        self.done, self.value, self.error = True, value, error
        for callback in self._then:
            callback(self)
        self._then.clear()

    def then(self, callback):
        if self.done:
            callback(self)
        else:
            self._then.append(callback)

    def __await__(self):
        if not self.done:
            yield self
        if self.error is not None:
            raise self.error
        return self.value


def drive(coroutine, done, later):
    """Run a session's call on the window's thread, a step at a time. It may await only a Pending; when one is
    resolved, later(step) runs the next step on a later turn of the window's events (Qt: QTimer.singleShot(0, step);
    GTK: GLib.idle_add). done(value, error) at the end."""
    def step():
        try:
            awaited = coroutine.send(None)
        except StopIteration as stop:
            done(stop.value, None)
            return
        except Exception as error:  # noqa: BLE001 - the caller turns it into a failure code
            done(None, error)
            return
        if not isinstance(awaited, Pending):
            coroutine.close()
            done(None, TypeError("A window session awaits only a Pending"))
            return
        awaited.then(lambda _pending: later(step))

    step()


class Door:
    """What the window does with a request's bytes before and after its session answers.

    The kit reads one line, calls `open(raw)` for (tool, arguments) or an AccessError, answers
    `list` with `listing()` itself and gives the rest to the session; `reply()` makes the bytes."""

    def __init__(self, code: str):
        if not CODE.fullmatch(code):
            raise ValueError("code")
        self.code = code
        self.client = None          # the one client this code serves, bound by its first call (not by list)
        self.bound = False          # True once, at the first request: the window may empty the clipboard

    def open(self, raw: bytes):
        self.bound = False
        try:
            packet = json.loads(raw)
        except (ValueError, RecursionError) as error:
            raise AccessError("invalid_request") from error
        if not isinstance(packet, dict) or set(packet) != FIELDS:
            raise AccessError("invalid_request")
        code, client, tool, arguments = (packet[key] for key in ("code", "client", "tool", "arguments"))
        if not isinstance(code, str) or not hmac.compare_digest(code.encode(), self.code.encode()):
            raise AccessError("permission_denied")
        if (not isinstance(client, str) or not CLIENT.fullmatch(client) or not isinstance(tool, str)
                or not isinstance(arguments, dict)):
            raise AccessError("invalid_request")
        if tool in (LIST, VALIDATE):
            # listing the tools does not take the code: a client's health check or a second process would
            # otherwise use it up (review C6); the first real call does
            if self.client is not None and not hmac.compare_digest(client, self.client) and tool == VALIDATE:
                raise AccessError("session_taken")
            return tool, arguments
        if self.client is None:
            self.client, self.bound = client, True
        elif not hmac.compare_digest(client, self.client):
            raise AccessError("session_taken")
        return tool, arguments

    @staticmethod
    def listing(registry, arguments):
        """A page of tool descriptors that fits one answer."""
        offset = arguments.get("offset")
        specs = list(registry.values())
        if type(offset) is not int or not 0 <= offset <= len(specs):
            raise AccessError("invalid_arguments")
        rows = []
        for spec in specs[offset:]:
            row = {"name": spec.name, "description": spec.description, "schema_json": spec.schema_json,
                   "level": str(spec.access)}
            if rows and len(frame({"data": {"tools": [*rows, row]}})) + 256 > RESPONSE_LIMIT:
                break
            rows.append(row)
        if specs[offset:] and not rows:
            raise AccessError("result_too_large")
        following = offset + len(rows)
        return {"schema_version": 1, "context": {}, "status": "ready", "units": {}, "display": {},
                "data": {"tools": rows, "next_offset": following if following < len(specs) else None}}

    @staticmethod
    def reply(result=None, error: AccessError | None = None) -> bytes:
        raw = frame(failure(error.code, error.message) if error is not None else result)
        return raw if len(raw) <= RESPONSE_LIMIT else frame(failure("result_too_large"))

    @staticmethod
    def answer(result=None, error: AccessError | None = None) -> bytes:
        """The bytes of a session's answer, measured as the MCP process measures what it sends to the client
        (mcp_contracts.response_size): what would fail there is result_too_large here already (review M7)."""
        if error is None and result and response_size(result) > RESPONSE_LIMIT:
            error = AccessError("result_too_large")
        return Door.reply(result, error)
