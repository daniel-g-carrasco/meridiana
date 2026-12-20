# SPDX-License-Identifier: GPL-3.0-or-later
"""Contracts, bounded results and stale contexts without the optional SDK."""
import unittest

import _setup

contracts = _setup.shared("app.mcp_contracts")
pages = _setup.shared("app.mcp_pages")


class Levels(unittest.TestCase):
    def test_each_level_is_granted_on_its_own(self):
        granted = {contracts.Level.READ, contracts.Level.EDIT}
        contracts.require_permission(granted, contracts.Level.EDIT)
        for level in (contracts.Level.VIEW, contracts.Level.WRITE, contracts.Level.NETWORK):
            with self.subTest(level=level), self.assertRaises(contracts.AccessError):
                contracts.require_permission(granted, level)

    def test_the_older_permissions_map_to_levels(self):
        expected = {"read": "read", "propose": "edit", "apply": "edit", "undo": "edit"}
        for permission in contracts.Permission:
            with self.subTest(permission=permission):
                self.assertEqual(contracts.level_of(permission), expected[permission.value])
                self.assertEqual(contracts.level_of(permission.value), expected[permission.value])
        self.assertIs(contracts.level_of("network"), contracts.Level.NETWORK)
        with self.assertRaises(ValueError):
            contracts.level_of("admin")

    def test_a_spec_declares_a_level_or_keeps_its_older_permission(self):
        older = contracts.ToolSpec("apply", "Apply.", "{}", contracts.Permission.APPLY)
        self.assertIsNone(older.level)
        self.assertIs(older.access, contracts.Level.EDIT)
        self.assertIs(older.grant, contracts.Permission.APPLY)
        newer = contracts.ToolSpec("export", "Export.", "{}", level=contracts.Level.WRITE)
        self.assertIs(newer.access, contracts.Level.WRITE)
        self.assertIs(newer.grant, contracts.Level.WRITE)

    def test_limits_and_recurring_schemas(self):
        limits = contracts.Limits()
        self.assertEqual((limits.group, limits.per_minute, limits.contexts, limits.context_ttl,
                          limits.confirm_seconds, limits.concurrent), (500, 1000, 32, 300, 60, 8))
        schema = contracts.fields(("a", "b"))
        self.assertEqual((schema["minProperties"], schema["additionalProperties"]), (1, False))
        self.assertEqual(list(contracts.context_schema()), ["document_handle", "revision"])
        self.assertEqual(list(contracts.context_schema(("project_handle", "revision"))), ["project_handle", "revision"])

    def test_finite_and_bounded_values(self):
        self.assertTrue(contracts.finite({"a": [1, 2.5, "x"]}))
        self.assertFalse(contracts.finite({"a": [float("nan")]}))
        self.assertFalse(contracts.finite([float("inf")]))
        deep = current = {}
        for _ in range(70):
            current["x"] = {}
            current = current["x"]
        self.assertFalse(contracts.bounded_json(deep))
        self.assertTrue(contracts.bounded_json({"x": {"y": [1]}}))


class Contracts(unittest.TestCase):
    def test_permission_for_one_operation_does_not_grant_another(self):
        permissions = {contracts.Permission.READ, contracts.Permission.PROPOSE}
        contracts.require_permission(permissions, contracts.Permission.PROPOSE)
        with self.assertRaisesRegex(contracts.AccessError, "requested data"):
            contracts.require_permission(permissions, contracts.Permission.APPLY)
        with self.assertRaises(contracts.AccessError) as error:
            contracts.require_permission(permissions, contracts.Permission.UNDO)
        self.assertEqual(error.exception.code, "permission_denied")

    def test_context_requires_the_same_handle_and_revision(self):
        expected = {"document": "example", "revision": "r2"}
        contracts.require_context(expected, {**expected, "value": "another argument"})
        for sent in ({"document": "other", "revision": "r2"},
                     {"document": "example", "revision": "r1"},
                     {"document": "example"}):
            with self.subTest(sent=sent), self.assertRaises(contracts.AccessError) as error:
                contracts.require_context(expected, sent)
            self.assertEqual(error.exception.code, "stale_context")

    def test_bounded_pages_are_scoped_to_a_revision_and_revocable(self):
        context = {"document": "demo", "revision": "r1"}
        rows = ["x" * 512 + str(index) for index in range(35)]
        store = pages.Pages(units_of=lambda _data: {"rows": "1"}, display_of=lambda _data: {})
        first = store.first(contracts.envelope({"rows": rows}, context=context))
        pagination = first["pagination"]
        answer_id = pagination["answer_id"]
        found = list(first["data"]["rows"])
        for page in range(2, pagination["pages"] + 1):
            part = store.read(answer_id, page, context)
            self.assertEqual(part["units"], {"rows": "1"})
            self.assertLessEqual(contracts.response_size(part), contracts.RESPONSE_LIMIT)
            found.extend(part["data"]["rows"])
        self.assertEqual(found, rows)
        with self.assertRaises(contracts.AccessError):
            store.read(answer_id, 2, {**context, "revision": "r2"})
        store.clear()
        with self.assertRaises(contracts.AccessError):
            store.read(answer_id, 2, context)
