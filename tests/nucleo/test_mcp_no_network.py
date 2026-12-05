import _setup  # noqa: F401  isolate test profiles
import importlib.util
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from nucleo.mcp_client import WireClient
from nucleo.mcp_fixtures import fixture


@unittest.skipUnless(importlib.util.find_spec("mcp"), "MCP optional dependency is not installed")
class NetworkTests(unittest.TestCase):
    def test_no_qt_imports(self):
        code = "from meridiana.app.mcp import files, server, reading, policy, consent; import sys; assert not any(x.startswith(('PySide6','shiboken6')) for x in sys.modules)"
        result = subprocess.run([sys.executable, "-c", code], capture_output=True, env={**os.environ,
            "PYTHONDONTWRITEBYTECODE": "1"}, timeout=15)
        self.assertEqual(result.returncode, 0, result.stderr.decode())

    def test_no_tcp_no_provider_no_writes(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path, profile, allowed, handle = fixture(root)
            before = {str(p.relative_to(root)): p.read_bytes() for p in root.rglob("*") if p.is_file()}
            with WireClient([sys.executable, "-m", "meridiana.app.mcp", "--profile", str(profile),
                             "--allowlist", str(allowed)]) as client:
                self.assertIn("result", client.request("tools/list"))
            after = {str(p.relative_to(root)): p.read_bytes() for p in root.rglob("*") if p.is_file()}
            self.assertEqual(before, after)

    def test_network_guard_in_child(self):
        code = '''
from meridiana.app.mcp.files import deny_network
deny_network()
import socket
for family in (socket.AF_INET, socket.AF_INET6):
    for operation in ('connect', 'bind'):
        try:
            s = socket.socket(family)
            getattr(s, operation)(('127.0.0.1', 1) if family == socket.AF_INET else ('::1', 1))
        except PermissionError:
            continue
        raise AssertionError('TCP was allowed')
'''
        result = subprocess.run([sys.executable, "-c", code], capture_output=True, timeout=15)
        self.assertEqual(result.returncode, 0, result.stderr.decode())

    def test_worker_refuses_audit_inside_project_directory(self):
        with tempfile.TemporaryDirectory() as directory:
            path, _, allowed, _ = fixture(Path(directory))
            result = subprocess.run([sys.executable, "-B", "-m", "meridiana.app.mcp", "--profile", str(path.parent),
                "--allowlist", str(allowed)], input=b"", capture_output=True, timeout=15)
            self.assertNotEqual(result.returncode, 0)
