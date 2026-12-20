# SPDX-License-Identifier: GPL-3.0-or-later
"""The official MCP client against _mcp_server.py, for the common tests that need the SDK."""
import asyncio
import importlib.util
import os
import sys
from contextlib import asynccontextmanager
from pathlib import Path

HERE = Path(__file__).resolve().parent
SDK = importlib.util.find_spec("mcp") is not None and importlib.util.find_spec("jsonschema") is not None
PYWIN32 = importlib.util.find_spec("win32security") is not None


@asynccontextmanager
async def connect(scenario, *options, cwd=None, elicitation=None, python=None):
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client

    environment = {key: value for key, value in os.environ.items() if key != "PYTHONPATH"}
    settings = StdioServerParameters(command=python or sys.executable, args=[str(HERE / "_mcp_server.py"), scenario, *options],
                                     env=environment, cwd=str(cwd or HERE))
    async with (stdio_client(settings) as (incoming, outgoing),
                ClientSession(incoming, outgoing, read_timeout_seconds=30, elicitation_callback=elicitation) as client):
        client.welcome = await client.initialize()      # the server's name, capabilities and instructions
        yield client


async def call(client, tool, arguments=None):
    result = await client.call_tool(tool, arguments or {})
    return result.is_error, result.structured_content


def run(coroutine):
    return asyncio.run(coroutine)
