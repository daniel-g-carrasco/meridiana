import _setup  # noqa: F401  isolate test profiles
import asyncio
import importlib.util
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from meridiana.app.platform import config
from meridiana.app.mcp.contracts import AccessError
from nucleo.mcp_fixtures import fixture


class ConfigPolicyTests(unittest.TestCase):
    def test_migration_41_to_42_and_all_previous(self):
        self.assertEqual(config.CONFIG_VERSION, 42)
        for version in range(1, config.CONFIG_VERSION + 1):
            data = config.migrate({"version": version, "future_field": {"keep": True}})
            cfg = config.Config.from_json(data)
            self.assertEqual(cfg.mcp_reserved_policy, "ask")
            self.assertEqual(cfg.to_json()["future_field"], {"keep": True})
        for value in ("invalid", "ALLOW", "", None, 1, False, []):
            self.assertEqual(config.Config.from_json({"mcp_reserved_policy": value}).mcp_reserved_policy, "ask")


class FakeConsent:
    def __init__(self, value=True, callback=None):
        self.value = value
        self.callback = callback
        self.calls = 0

    async def consent(self, key, message):
        self.calls += 1
        if self.callback:
            self.callback()
        return self.value


@unittest.skipUnless(importlib.util.find_spec("mcp"), "MCP optional dependency is not installed")
class PolicyTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        from meridiana.app.mcp.files import FileStore
        from meridiana.app.mcp.policy import Policy
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path, self.profile, allowed, handle = fixture(Path(self.tmp.name), reserved=True)
        self.store = FileStore(allowed)
        self.addCleanup(self.store.close)
        self.snap = self.store.open(handle)
        self.policy = Policy(self.profile, self.store)

    def choice(self, value):
        (self.profile / "quick-profile/config/config.json").write_text(
            json.dumps({"version": config.CONFIG_VERSION, "mcp_reserved_policy": value}), encoding="utf-8")

    async def test_matrix(self):
        for reserved in (False, True):
            self.snap.project.reserved = reserved
            for choice in ("ask", "block", "allow"):
                for capable in (False, True):
                    self.choice(choice)
                    self.policy.clear()
                    adapter = FakeConsent() if capable else None
                    if reserved and (choice == "block" or (choice == "ask" and not capable)):
                        with self.assertRaises(AccessError):
                            await self.policy.authorize(self.snap, adapter)
                    else:
                        stamp = await self.policy.authorize(self.snap, adapter)
                        self.policy.validate(self.snap, stamp)

    async def test_decline_cancel_malformed(self):
        for value in (False, None, "yes", {"consent": True}, 1):
            with self.assertRaises(AccessError):
                await self.policy.authorize(self.snap, FakeConsent(value))

    async def test_consent_cached_only_for_revision(self):
        adapter = FakeConsent()
        await self.policy.authorize(self.snap, adapter)
        await self.policy.authorize(self.snap, adapter)
        self.assertEqual(adapter.calls, 1)
        self.snap.revision = "new"
        await self.policy.authorize(self.snap, adapter)
        self.assertEqual(adapter.calls, 2)

    async def test_policy_change_during_consent(self):
        with self.assertRaises(AccessError) as caught:
            await self.policy.authorize(self.snap, FakeConsent(callback=lambda: self.choice("allow")))
        self.assertEqual(caught.exception.code, "stale_context")

    async def test_file_change_during_consent(self):
        with self.assertRaises(AccessError):
            await self.policy.authorize(self.snap, FakeConsent(callback=lambda: self.path.write_bytes(b"changed")))

    async def test_corrupt_config_never_repaired(self):
        self.choice("allow")
        path = self.profile / "quick-profile/config/config.json"
        path.write_bytes(b"{bad")
        with self.assertRaises(AccessError):
            await self.policy.authorize(self.snap, FakeConsent())
        self.assertEqual(path.read_bytes(), b"{bad")
        self.assertFalse(path.with_suffix(".json.bak").exists())

    async def test_timeout(self):
        class Slow:
            async def consent(self, key, message):
                await asyncio.sleep(1)
        with patch("meridiana.app.mcp.policy.CONSENT_TIMEOUT", 0.01):
            with self.assertRaises(AccessError):
                await self.policy.authorize(self.snap, Slow())

    async def test_audit_and_failure(self):
        self.choice("allow")
        stamp = await self.policy.authorize(self.snap, None)
        for name in ("get_active_project", "read_more", "project_summary"):
            self.policy.before_reply(self.snap, stamp, name, 128)
        text = (self.profile / "mcp-audit.log").read_text()
        self.assertEqual(len(text.splitlines()), 3)
        self.assertNotIn("MCP esempio", text)
        self.assertNotIn(str(self.path), text)
        with patch("meridiana.app.platform.log.note", return_value=False):
            with self.assertRaises(AccessError) as caught:
                self.policy.before_reply(self.snap, stamp, "read_more", 128)
        self.assertEqual(caught.exception.code, "audit_unavailable")

    async def test_audit_hardlink_never_writes_project(self):
        from meridiana.app.mcp.files import FileStore
        from meridiana.app.mcp.policy import Policy

        self.choice("allow")
        before = self.path.read_bytes()
        os.link(self.path, self.profile / "mcp-audit.log")
        # Linux updates the inode change time when creating a hard link.
        with FileStore(self.store.allowlist) as store:
            snap = store.open(self.snap.handle)
            policy = Policy(self.profile, store)
            stamp = await policy.authorize(snap, None)
            with self.assertRaises(AccessError) as caught:
                policy.before_reply(snap, stamp, "get_active_project", 100)
        self.assertEqual(caught.exception.code, "audit_unavailable")
        self.assertEqual(self.path.read_bytes(), before)
