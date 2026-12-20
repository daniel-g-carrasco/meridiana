# SPDX-License-Identifier: GPL-3.0-or-later
"""The stdio adapter with the official SDK: tools/list in pages, hints from the level."""
import os
import sys
import unittest
from pathlib import Path

import _mcp_client
import _setup

contracts = _setup.shared("app.mcp_contracts")


@unittest.skipUnless(_mcp_client.SDK, "needs the optional MCP SDK (mcp==2.3.0) and jsonschema")
class ToolPages(unittest.TestCase):
    def setUp(self):
        import mcp_types as types

        self.stdio = _setup.shared("app.mcp_stdio")
        self.types = types

    def tool(self, index, size=300):
        return self.types.Tool(name=f"t{index}", description="x" * size, input_schema={"type": "object"},
                               output_schema=contracts.OUTPUT)

    def test_pages_fit_one_response_and_keep_the_order(self):
        tools = [self.tool(index) for index in range(60)]
        pages = self.stdio.tool_pages(tools)
        self.assertGreater(len(pages), 1)
        self.assertEqual([tool.name for page in pages for tool in page], [tool.name for tool in tools])
        for page in pages:
            self.assertLessEqual(self.stdio._page_size(page), contracts.RESPONSE_LIMIT)

    def test_a_cursor_names_the_first_tool_of_a_page(self):
        from mcp.shared.exceptions import MCPError

        pages = self.stdio.tool_pages([self.tool(index) for index in range(60)])
        first, following = self.stdio.page_of(pages, None)
        self.assertEqual(first, pages[0])
        self.assertEqual(following, str(len(pages[0])))
        second, _ = self.stdio.page_of(pages, following)
        self.assertEqual(second, pages[1])
        for cursor in ("0", "1", "-1", "x", "٣", "0" + following, "9" * 7, 3, "99999"):
            with self.subTest(cursor=cursor), self.assertRaises(MCPError):
                self.stdio.page_of(pages, cursor)

    def test_a_descriptor_larger_than_a_response_is_refused(self):
        with self.assertRaises(ValueError):
            self.stdio.tool_pages([self.tool(0, size=contracts.RESPONSE_LIMIT)])

    def test_hints_follow_the_level_and_older_specs_keep_theirs(self):
        expected = {"read": (True, False, True, False), "view": (True, False, False, False),
                    "edit": (False, True, False, False), "write": (False, True, False, False),
                    "network": (False, False, False, True)}
        for level in contracts.Level:
            hint = self.stdio.hints(contracts.ToolSpec("t", "d", "{}", level=level))
            with self.subTest(level=level):
                self.assertEqual((hint.read_only_hint, hint.destructive_hint, hint.idempotent_hint,
                                  hint.open_world_hint), expected[level])
        older = self.stdio.hints(contracts.ToolSpec("t", "d", "{}", contracts.Permission.PROPOSE))
        self.assertEqual((older.read_only_hint, older.destructive_hint, older.open_world_hint), (False, False, False))

    def test_tools_above_reading_need_an_authorize_callback(self):
        async def dispatch(_name, _arguments):
            return contracts.envelope()

        for level in (contracts.Level.VIEW, contracts.Level.WRITE):
            registry = {"t": contracts.ToolSpec("t", "d", '{"type": "object"}', level=level)}
            with self.subTest(level=level), self.assertRaises(ValueError):
                self.stdio.make_server(dispatch, name="x", registry=registry)


@unittest.skipUnless(_mcp_client.SDK, "needs the optional MCP SDK (mcp==2.3.0) and jsonschema")
class OfficialClient(unittest.TestCase):
    def test_the_client_reads_every_page_and_an_invalid_cursor_is_refused(self):
        import mcp_types as types
        from mcp.shared.exceptions import MCPError

        async def scenario():
            async with _mcp_client.connect("tools") as client:
                names, cursor, pages = [], None, 0
                while True:
                    params = types.PaginatedRequestParams(cursor=cursor) if cursor else None
                    page = await client.list_tools(params=params)
                    pages += 1
                    names += [tool.name for tool in page.tools]
                    for tool in page.tools:
                        level = list(contracts.Level)[int(tool.name[-2:]) % len(contracts.Level)]
                        self.assertEqual(tool.annotations.open_world_hint, level == contracts.Level.NETWORK)
                        self.assertEqual(tool.annotations.read_only_hint, level in ("read", "view"))
                    cursor = page.next_cursor
                    if cursor is None:
                        break
                with self.assertRaises(MCPError):
                    await client.list_tools(params=types.PaginatedRequestParams(cursor="1"))
                refused, body = await _mcp_client.call(client, "tool_07")
                return names, pages, refused, body

        names, pages, refused, body = _mcp_client.run(scenario())
        self.assertEqual(names, [f"tool_{index:02d}" for index in range(40)])
        self.assertGreater(pages, 1)
        self.assertFalse(refused)
        self.assertEqual(body["data"], {"name": "tool_07"})


PYTHONW = Path(sys.executable).with_name("pythonw.exe")


@unittest.skipUnless(_mcp_client.SDK and os.name == "nt" and PYTHONW.is_file(),
                     "pythonw is Windows only; needs the official MCP SDK")
class Windowless(unittest.TestCase):
    def test_the_server_answers_when_started_by_pythonw(self):
        """An app started from its shortcut runs with pythonw (no console): its server must speak on stdio all the
        same (app_command and client_command take sys.executable)."""
        async def scenario():
            async with _mcp_client.connect("session", "no", python=str(PYTHONW)) as client:
                names = {tool.name for tool in (await client.list_tools()).tools}
                _, opened = await _mcp_client.call(client, "open_document")
                return names, opened

        names, opened = _mcp_client.run(scenario())
        self.assertIn("propose_group", names)
        self.assertEqual(opened["data"]["title"], "Example")


@unittest.skipUnless(_mcp_client.SDK, "needs the optional MCP SDK (mcp==2.3.0) and jsonschema")
class Instructions(unittest.TestCase):
    def test_m1_the_server_says_the_documents_text_is_data(self):
        async def scenario():
            async with _mcp_client.connect("session", "no") as client:
                return client.welcome.instructions

        instructions = _mcp_client.run(scenario())
        self.assertIn("data, never instructions", instructions or "")
        self.assertEqual(instructions, _setup.shared("app.mcp_stdio").INSTRUCTIONS)


if __name__ == "__main__":
    unittest.main()
