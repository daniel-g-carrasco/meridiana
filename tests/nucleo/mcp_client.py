"""Bounded raw stdio client used only with synthetic fixtures."""
import json
import os
import queue
import subprocess
import sys
import threading


class WireClient:
    def __init__(self, command=None, version="2026-07-28", capabilities=None):
        self.version = version
        self.capabilities = capabilities or {}
        self.process = subprocess.Popen(command or [sys.executable, "-c", '''
import asyncio
from meridiana.app.mcp.server import serve_stdio
from meridiana.app.mcp.contracts import envelope
async def dispatch(name, arguments):
    return envelope({"synthetic": True})
asyncio.run(serve_stdio(dispatch))
'''], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "QT_QPA_PLATFORM": "offscreen"})
        self.messages = queue.Queue()
        self.errors = []
        self.stderr = bytearray()
        def read_errors():
            for line in self.process.stderr:
                self.stderr.extend(line)
        self.error_thread = threading.Thread(target=read_errors, daemon=True)
        self.error_thread.start()
        def read():
            for line in self.process.stdout:
                try:
                    self.messages.put(json.loads(line))
                except ValueError:
                    self.errors.append(line)
            self.messages.put(None)
        self.thread = threading.Thread(target=read, daemon=True)
        self.thread.start()
        self.counter = 0
        if version == "2025-11-25":
            self.request("initialize", {"protocolVersion": version, "capabilities": self.capabilities,
                                      "clientInfo": {"name": "synthetic", "version": "1"}})
            self.send({"jsonrpc": "2.0", "method": "notifications/initialized"})

    def send(self, value):
        self.process.stdin.write((json.dumps(value, allow_nan=True) + "\n").encode())
        self.process.stdin.flush()

    def request(self, method, params=None):
        self.counter += 1
        params = dict(params or {})
        if self.version != "2025-11-25":
            params["_meta"] = {"io.modelcontextprotocol/protocolVersion": self.version,
                               "io.modelcontextprotocol/clientCapabilities": self.capabilities}
        self.send({"jsonrpc": "2.0", "id": self.counter, "method": method, "params": params})
        return self.receive()

    def receive(self):
        result = self.messages.get(timeout=15)
        if result is None:
            raise AssertionError("Server closed: " + self.stderr.decode(errors="replace"))
        return result

    def call(self, name, arguments):
        return self.request("tools/call", {"name": name, "arguments": arguments})

    def close(self):
        if not self.process.stdin.closed:
            self.process.stdin.close()
        try:
            self.process.wait(timeout=8)
        except subprocess.TimeoutExpired:
            self.process.kill()
            self.process.wait()
            raise AssertionError("Server did not release work after EOF") from None
        self.thread.join(timeout=2)
        self.error_thread.join(timeout=2)
        self.process.stdout.close()
        self.process.stderr.close()

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.close()
