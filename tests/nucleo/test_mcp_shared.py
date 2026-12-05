# SPDX-License-Identifier: GPL-3.0-or-later
"""Contracts, bounded results and stale contexts without the optional SDK."""
import unittest

import _setup

contracts = _setup.shared("app.mcp_contracts")
pages = _setup.shared("app.mcp_pages")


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
