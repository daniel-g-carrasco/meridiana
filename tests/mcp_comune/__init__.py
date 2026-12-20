# SPDX-License-Identifier: GPL-3.0-or-later
"""The common MCP tests of the model (impronte/mcp.json), with their helpers beside them. The folder is never
called «mcp»: with the tests on the path it would hide the SDK's package.

The common tests import their helpers (_mcp_client, _mcp_document...) by name, as in an app whose tests are in one
folder: this folder goes on sys.path. Their children run with this folder alone on PYTHONPATH: _setup.py here is the
tests' own."""
import sys
from pathlib import Path

HERE = str(Path(__file__).resolve().parent)
if HERE not in sys.path:
    sys.path.insert(0, HERE)
