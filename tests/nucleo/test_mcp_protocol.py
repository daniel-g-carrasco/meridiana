"""The actual SDK and JSON-RPC wire, without a model or a provider."""
import _setup  # noqa: F401  isolate test profiles
import unittest
import tempfile
import sys
import json
from pathlib import Path
from importlib.util import find_spec

from nucleo.mcp_client import WireClient
from nucleo.mcp_fixtures import fixture


@unittest.skipUnless(find_spec("mcp"), "MCP optional dependency is not installed")
class ProtocolTests(unittest.TestCase):
    def test_modern_discovery_and_call(self):
        with WireClient() as client:
            discovery = client.request("server/discover")
            self.assertIn("result", discovery)
            listed = client.request("tools/list")["result"]["tools"]
            self.assertEqual([t["name"] for t in listed], ["get_active_project", "project_summary", "read_checks",
                "read_selection", "read_results", "read_pedigree", "search_manual", "read_more"])
            self.assertTrue(all(t["outputSchema"] for t in listed))
            result = client.call("get_active_project", {"project_handle": "a"})["result"]
            self.assertTrue(result["structuredContent"]["data"]["synthetic"])

    def test_legacy_initialize_and_call(self):
        with WireClient(version="2025-11-25") as client:
            self.assertEqual(len(client.request("tools/list")["result"]["tools"]), 8)
            self.assertIn("structuredContent", client.call("get_active_project", {"project_handle": "a"})["result"])

    def test_unsupported_version(self):
        with WireClient(version="2099-01-01") as client:
            self.assertIn("error", client.request("tools/list"))

    def test_unknown_tool_rejected(self):
        with WireClient() as client:
            for name in ("propose_edit", "propose_fix", "save", "go_to", "__import__"):
                self.assertTrue(client.call(name, {})["result"]["isError"])

    def test_invalid_arguments(self):
        with WireClient() as client:
            for args in ({}, {"project_handle": "a", "path": "secret"}, {"project_handle": True}):
                self.assertTrue(client.call("get_active_project", args)["result"]["isError"])
            for page in (True, 1, 2.5, float("nan"), float("inf")):
                args = {"manual_context": "x", "answer_id": "x", "page": page}
                response = client.call("read_more", args)
                self.assertTrue("error" in response or response["result"]["isError"])

    def test_stdout_is_protocol_only(self):
        with WireClient() as client:
            nested = b"[" * 2000 + b"0" + b"]" * 2000
            for raw in (b"{broken}\n", nested + b"\n", b'{"nested":' + nested + b"}\n"):
                client.process.stdin.write(raw)
                client.process.stdin.flush()
                self.assertIn("error", client.receive())
            self.assertIn("result", client.request("tools/list"))
            self.assertFalse(client.errors)

    def test_ids_are_preserved_and_oversized_ids_are_bounded(self):
        with WireClient() as client:
            meta = {"io.modelcontextprotocol/protocolVersion": client.version,
                    "io.modelcontextprotocol/clientCapabilities": {}}
            client.send({"jsonrpc": "2.0", "id": "synthetic-request", "method": "tools/list", "params": {"_meta": meta}})
            self.assertEqual(client.receive()["id"], "synthetic-request")
            client.send({"jsonrpc": "2.0", "id": "x" * 4096, "method": "tools/list", "params": {"_meta": meta}})
            reply = client.receive()
            self.assertIn("error", reply)
            self.assertLess(len(str(reply)), 1024)

    def test_protocol_errors_are_bounded_too(self):
        with WireClient(version="x" * 20000) as client:
            reply = client.request("tools/list")
            self.assertIn("error", reply)
            self.assertLessEqual(len(json.dumps(reply).encode()), 16384)
            client.version = "2026-07-28"
            self.assertIn("result", client.request("tools/list"))

    def test_eof_and_cancel_release_work(self):
        with WireClient() as client:
            client.send({"jsonrpc": "2.0", "method": "notifications/cancelled",
                         "params": {"requestId": 999, "reason": "synthetic"}})
            self.assertIn("result", client.request("tools/list"))

    def privacy_client(self, root, version, capabilities):
        path, profile, allowed, handle = fixture(root, reserved=True)
        code = '''
import sys
from pathlib import Path
from meridiana.app.mcp.server import serve_stdio
from meridiana.app.mcp.runtime import run
from meridiana.app.mcp.files import FileStore, deny_network
from meridiana.app.mcp.policy import Policy
from meridiana.app.mcp.consent import ConsentBroker
from meridiana.app.mcp.contracts import REQUEST, envelope
deny_network()
store = FileStore(Path(sys.argv[1]))
policy = Policy(Path(sys.argv[2]), store)
async def dispatch(name, arguments):
    snap = store.open(arguments['project_handle'])
    await policy.authorize(snap, REQUEST.get())
    return envelope({'synthetic': True}, context=snap.context)
run(serve_stdio(dispatch, request_factory=ConsentBroker()))
'''
        return WireClient([sys.executable, "-c", code, str(allowed), str(profile)], version, capabilities), handle

    def test_modern_form_elicitation_and_replay(self):
        with tempfile.TemporaryDirectory() as directory:
            client, handle = self.privacy_client(Path(directory), "2026-07-28", {"elicitation": {"form": {}}})
            with client:
                params = {"name": "get_active_project", "arguments": {"project_handle": handle}}
                asked = client.request("tools/call", params)["result"]
                self.assertEqual(asked["resultType"], "input_required")
                self.assertNotIn("MCP esempio", str(asked))
                nonce = asked["requestState"]
                result = client.request("tools/call", {**params, "requestState": nonce,
                    "inputResponses": {nonce: {"action": "accept", "content": {"decision": "yes"}}}})
                self.assertFalse(result["result"].get("isError", False))
                replay = client.request("tools/call", {**params, "requestState": nonce,
                    "inputResponses": {nonce: {"action": "accept", "content": {"decision": "yes"}}}})
                self.assertEqual(replay["result"]["structuredContent"]["error"]["code"], "consent_denied")
                self.assertFalse(client.request("tools/call", params)["result"].get("isError", False))

    def test_legacy_form_elicitation(self):
        with tempfile.TemporaryDirectory() as directory:
            client, handle = self.privacy_client(Path(directory), "2025-11-25", {"elicitation": {"form": {}}})
            with client:
                asked = client.call("get_active_project", {"project_handle": handle})
                self.assertEqual(asked["method"], "elicitation/create")
                self.assertNotIn("MCP esempio", str(asked))
                client.send({"jsonrpc": "2.0", "id": asked["id"],
                             "result": {"action": "accept", "content": {"decision": "yes"}}})
                self.assertFalse(client.receive()["result"].get("isError", False))

    def test_both_eras_without_elicitation_fail_closed(self):
        for version in ("2026-07-28", "2025-11-25"):
            with tempfile.TemporaryDirectory() as directory:
                client, handle = self.privacy_client(Path(directory), version, {})
                with client:
                    result = client.call("get_active_project", {"project_handle": handle})["result"]
                    self.assertEqual(result["structuredContent"]["error"]["code"], "consent_required")

    def test_bare_form_capability_matches_sdk_compatibility(self):
        for version in ("2026-07-28", "2025-11-25"):
            with tempfile.TemporaryDirectory() as directory:
                client, handle = self.privacy_client(Path(directory), version, {"elicitation": {}})
                with client:
                    response = client.call("get_active_project", {"project_handle": handle})
                    if version == "2026-07-28":
                        self.assertEqual(response["result"].get("resultType"), "input_required")
                    else:
                        self.assertEqual(response.get("method"), "elicitation/create")

    def test_eof_during_legacy_consent(self):
        with tempfile.TemporaryDirectory() as directory:
            client, handle = self.privacy_client(Path(directory), "2025-11-25", {"elicitation": {"form": {}}})
            with client:
                self.assertEqual(client.call("get_active_project", {"project_handle": handle})["method"], "elicitation/create")

    def test_modern_decline_and_replay_on_other_revision(self):
        with tempfile.TemporaryDirectory() as directory:
            client, handle = self.privacy_client(Path(directory), "2026-07-28", {"elicitation": {"form": {}}})
            with client:
                params = {"name": "get_active_project", "arguments": {"project_handle": handle}}
                asked = client.request("tools/call", params)["result"]
                nonce = asked["requestState"]
                declined = client.request("tools/call", {**params, "requestState": nonce,
                    "inputResponses": {nonce: {"action": "decline"}}})
                self.assertEqual(declined["result"]["structuredContent"]["error"]["code"], "consent_denied")
                replay = client.request("tools/call", {**params, "requestState": nonce,
                    "inputResponses": {nonce: {"action": "accept", "content": {"decision": "yes"}}}})
                self.assertEqual(replay["result"]["structuredContent"]["error"]["code"], "consent_denied")
