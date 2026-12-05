# SPDX-License-Identifier: GPL-3.0-or-later
"""Local stdio runtime with a named wake-up pipe on Windows."""
import asyncio
import os
import secrets
import socket
import sys
import threading
from concurrent.futures import Future


def run(coroutine):
    factory = None
    if os.name == "nt":
        import _winapi
        from asyncio import windows_utils

        class PipeLoop(asyncio.ProactorEventLoop):
            def _make_self_pipe(self):
                address = "\\\\.\\pipe\\desktop-mcp-" + secrets.token_hex(16)
                reader = _winapi.CreateNamedPipe(address,
                    _winapi.PIPE_ACCESS_INBOUND | _winapi.FILE_FLAG_FIRST_PIPE_INSTANCE | _winapi.FILE_FLAG_OVERLAPPED,
                    _winapi.PIPE_WAIT, 1, 0, 65536, _winapi.NMPWAIT_WAIT_FOREVER, _winapi.NULL)
                try:
                    writer = _winapi.CreateFile(address, _winapi.GENERIC_WRITE, 0, _winapi.NULL,
                        _winapi.OPEN_EXISTING, 0, _winapi.NULL)
                    _winapi.ConnectNamedPipe(reader, overlapped=True).GetOverlappedResult(True)
                except BaseException:
                    _winapi.CloseHandle(reader)
                    raise
                self._ssock = windows_utils.PipeHandle(reader)
                self._csock = windows_utils.PipeHandle(writer)
                self._internal_fds += 1

            def _write_to_self(self):
                writer = self._csock
                if writer is not None:
                    try:
                        _winapi.WriteFile(writer.fileno(), b"\0", False)
                    except (OSError, ValueError):
                        # Shutdown may close the wake-up pipe before a worker returns.
                        return
        factory = PipeLoop
    def execute():
        with asyncio.Runner(loop_factory=factory) as runner:
            return runner.run(coroutine)
    if os.name != "nt":
        return execute()
    # CPython installs a socket-only signal wakeup fd on the main thread.
    # A worker loop needs no signal socket; stdio EOF and cancellation close it.
    result = Future()
    def target():
        try:
            result.set_result(execute())
        except BaseException as error:  # noqa: BLE001 - propagate to the owner thread
            result.set_exception(error)
    thread = threading.Thread(target=target, name="mcp-stdio")
    thread.start()
    thread.join()
    return result.result()


def deny_network():
    """Block IP sockets and DNS from Python in this dedicated process."""
    def audit(event, args):
        if event == "socket.__new__" and args[1] in (socket.AF_INET, socket.AF_INET6):
            raise PermissionError("Network disabled in local MCP server")
        if event in ("socket.connect", "socket.bind"):
            sock = args[0]
            if sock.family in (socket.AF_INET, socket.AF_INET6):
                raise PermissionError("Network disabled in local MCP server")
        if event == "socket.getaddrinfo":
            raise PermissionError("Network disabled in local MCP server")
    sys.addaudithook(audit)
