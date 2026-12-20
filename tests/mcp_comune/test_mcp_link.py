# SPDX-License-Identifier: GPL-3.0-or-later
"""The channel to the open window, without a toolkit: names, the door's checks, a real exchange."""
import asyncio
import json
import os
import socket
import tempfile
import threading
import unittest
from pathlib import Path
from unittest import mock

import _setup

contracts = _setup.shared("app.mcp_contracts")
link = _setup.shared("app.mcp_link")
APP_ID = "org.example.notes"


class Names(unittest.TestCase):
    def test_the_code_is_checked_and_never_in_the_name(self):
        code = link.new_code()
        self.assertRegex(code, r"^[0-9a-f]{48}$")
        name = link.endpoint(APP_ID, code, flatpak=False)
        self.assertNotIn(code, name)
        self.assertEqual(name, link.endpoint(APP_ID, code, flatpak=False))
        self.assertNotEqual(name, link.endpoint("org.example.other", code, flatpak=False))
        for bad in ("", "0" * 47, "G" * 48, "0" * 49, None):
            with self.assertRaises(contracts.AccessError):
                link.endpoint(APP_ID, bad)

    def test_flatpak_uses_the_apps_runtime_folder(self):
        code = link.new_code()
        with mock.patch.dict(os.environ, {"XDG_RUNTIME_DIR": str(Path(tempfile.gettempdir()).resolve())}):
            name = Path(link.endpoint(APP_ID, code, flatpak=True))
        self.assertEqual(name.parent.name, APP_ID)
        self.assertEqual(name.parent.parent.name, "app")
        with mock.patch.dict(os.environ, {"XDG_RUNTIME_DIR": "relative"}), self.assertRaises(contracts.AccessError):
            link.endpoint(APP_ID, code, flatpak=True)


class DoorTests(unittest.TestCase):
    def packet(self, door, client="a" * 32, **change):
        value = {"code": door.code, "client": client, "tool": "open_document", "arguments": {}}
        return json.dumps({**value, **change}).encode()

    def test_one_client_and_the_right_code(self):
        door = link.Door(link.new_code())
        self.assertEqual(door.open(self.packet(door)), ("open_document", {}))
        self.assertTrue(door.bound)
        door.open(self.packet(door))
        self.assertFalse(door.bound)
        for raw, code in ((self.packet(door, client="b" * 32), "session_taken"),
                          (self.packet(door, code="0" * 48), "permission_denied"),
                          (self.packet(door, client="short"), "invalid_request"),
                          (self.packet(door, arguments=[]), "invalid_request"),
                          (b"{not json", "invalid_request"),
                          (json.dumps({"code": door.code}).encode(), "invalid_request")):
            with self.subTest(code=code), self.assertRaises(contracts.AccessError) as refused:
                door.open(raw)
            self.assertEqual(refused.exception.code, code)

    def test_c6_listing_the_tools_does_not_take_the_code(self):
        """A client that only lists the tools (a health check, a second process) leaves the code to the one that calls."""
        door = link.Door(link.new_code())
        door.open(self.packet(door, client="a" * 32, tool="list"))
        door.open(self.packet(door, client="c" * 32, tool="validate"))
        self.assertIsNone(door.client)
        door.open(self.packet(door, client="b" * 32))
        self.assertEqual(door.client, "b" * 32)
        with self.assertRaises(contracts.AccessError) as refused:
            door.open(self.packet(door, client="a" * 32))
        self.assertEqual(refused.exception.code, "session_taken")

    def test_tool_pages_fit_one_answer_and_cover_all(self):
        registry = {f"tool_{index}": contracts.ToolSpec(f"tool_{index}", "x" * 900, json.dumps(contracts.object_schema({})),
                                                       level=contracts.Level.READ) for index in range(60)}
        names, offset = [], 0
        while offset is not None:
            page = link.Door.listing(registry, {"offset": offset})
            self.assertLessEqual(len(link.frame(page)), contracts.RESPONSE_LIMIT)
            names += [row["name"] for row in page["data"]["tools"]]
            offset = page["data"]["next_offset"]
        self.assertEqual(names, list(registry))
        for bad in (-1, 61, "0", None, True):
            with self.assertRaises(contracts.AccessError):
                link.Door.listing(registry, {"offset": bad})

    def test_replies_are_bounded(self):
        self.assertEqual(json.loads(link.Door.reply(error=contracts.AccessError("busy")))["error"]["code"], "busy")
        big = contracts.envelope({"text": "x" * contracts.RESPONSE_LIMIT})
        self.assertEqual(json.loads(link.Door.reply(big))["error"]["code"], "result_too_large")

    def test_m7_a_sessions_answer_is_measured_as_the_mcp_process_measures_it(self):
        """Less than 16 KiB on the channel, more once the MCP process sends it twice: refused here (review M7)."""
        answer = contracts.envelope({"text": "x" * 9000})
        self.assertLess(len(link.frame(answer)), contracts.RESPONSE_LIMIT)
        self.assertGreater(contracts.response_size(answer), contracts.RESPONSE_LIMIT)
        self.assertEqual(json.loads(link.Door.answer(answer))["error"]["code"], "result_too_large")
        small = contracts.envelope({"text": "x" * 100})
        self.assertEqual(json.loads(link.Door.answer(small)), small)
        self.assertEqual(json.loads(link.Door.answer(error=contracts.AccessError("busy")))["error"]["code"], "busy")


class Waiting(unittest.TestCase):
    """Pending and drive: a session's call on a window's thread, step by step, for any toolkit (review M5)."""

    def test_m5_a_call_waits_for_pendings_resolved_later_on_the_same_thread(self):
        turns = []

        def later(step):
            turns.append(step)

        def run_turns():
            while turns:
                turns.pop(0)()

        asked, done = link.Pending(), []

        async def call():
            answer = await asked
            return f"answer: {answer}"

        link.drive(call(), lambda value, error: done.append((value, error)), later)
        self.assertEqual(done, [])
        asked.resolve("yes")
        asked.resolve("no")                         # once only
        run_turns()
        self.assertEqual(done, [("answer: yes", None)])

        failed, done = link.Pending(), []
        link.drive(self._awaiting(failed), lambda value, error: done.append((value, error)), later)
        failed.fail(ValueError("no"))
        run_turns()
        self.assertIsInstance(done[0][1], ValueError)

        async def wrong():
            await asyncio.sleep(0)

        done = []
        link.drive(wrong(), lambda value, error: done.append((value, error)), later)
        self.assertIsInstance(done[0][1], TypeError)
        ready = link.Pending()
        ready.resolve(3)
        seen = []
        ready.then(lambda pending: seen.append(pending.value))
        self.assertEqual(seen, [3])

    @staticmethod
    async def _awaiting(pending):
        return await pending


class Exchange(unittest.TestCase):
    """A real exchange over the platform's channel with a toy window."""

    def serve(self, name, answer):
        if os.name == "nt":
            import _winapi as pipe
            # byte mode, blocking: PIPE_TYPE_BYTE | PIPE_READMODE_BYTE | PIPE_WAIT are 0
            handle = pipe.CreateNamedPipe("\\\\.\\pipe\\" + name, pipe.PIPE_ACCESS_DUPLEX, 0, 1,
                                          65536, 65536, 0, pipe.NULL)

            def run():
                try:
                    pipe.ConnectNamedPipe(handle, pipe.NULL)
                except OSError as error:
                    if error.winerror != 535:   # ERROR_PIPE_CONNECTED: the client came first, which is fine
                        raise
                data = b""
                while not data.endswith(b"\n"):
                    data += pipe.ReadFile(handle, 65536)[0]
                pipe.WriteFile(handle, answer(json.loads(data)))
                pipe.CloseHandle(handle)
        else:
            server = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
            server.bind(name)
            server.listen(1)
            self.addCleanup(lambda: os.path.exists(name) and os.unlink(name))

            def run():
                peer, _ = server.accept()
                data = b""
                while not data.endswith(b"\n"):
                    data += peer.recv(65536)
                peer.sendall(answer(json.loads(data)))
                peer.close()
                server.close()
        thread = threading.Thread(target=run, daemon=True)
        thread.start()
        return thread

    def test_a_request_and_its_answer_or_refusal(self):
        for reply, expected in ((lambda packet: link.frame(contracts.envelope({"tool": packet["tool"]})), "open_document"),
                                (lambda _packet: link.Door.reply(error=contracts.AccessError("busy")), "busy")):
            with self.subTest(expected=expected):
                code = link.new_code()
                name = link.endpoint(APP_ID, code, flatpak=False)
                thread = self.serve(name, reply)
                packet = {"code": code, "client": "a" * 32, "tool": "open_document", "arguments": {}}
                if expected == "busy":
                    with self.assertRaises(contracts.AccessError) as refused:
                        link.exchange(name, packet, wait=20)
                    self.assertEqual(refused.exception.code, "busy")
                else:
                    self.assertEqual(link.exchange(name, packet, wait=20)["data"], {"tool": expected})
                thread.join(20)

    def test_no_window_and_a_request_too_large(self):
        code = link.new_code()
        with self.assertRaises(contracts.AccessError) as missing:
            link.exchange(link.endpoint(APP_ID, code, flatpak=False), {"tool": "x"}, wait=1)
        self.assertEqual(missing.exception.code, "window_unavailable")
        with self.assertRaises(contracts.AccessError) as large:
            link.exchange("unused", {"text": "x" * contracts.REQUEST_LIMIT}, wait=1)
        self.assertEqual(large.exception.code, "request_too_large")


if __name__ == "__main__":
    unittest.main()
