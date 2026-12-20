# SPDX-License-Identifier: GPL-3.0-or-later
"""The child of the common MCP tests: python -m _mcp_job <operation> (offline), or
python -m _mcp_job <arguments> (the network child, simulated with a local file)."""
import json
import os
import socket
import sys
import time
from pathlib import Path

import _setup

jobs = _setup.shared("app.mcp_jobs")


def double(value):
    return {"twice": value * 2}


def wait(seconds):
    time.sleep(seconds)
    return {}


def connect():
    socket.socket(socket.AF_INET, socket.SOCK_STREAM).close()
    return {"network": True}


def entries_child(entries, arguments):
    """A heavy read of a session (Operation.heavy with a module): what the app prepared, then the client's arguments."""
    return [{**entry, "text": entry["text"] * arguments["times"], "process": os.getpid()} for entry in entries]


def slow_child(_value, _arguments):
    """A heavy read that never ends, writing its process number where MCP_JOB_PIDS says (a stop kills it)."""
    if "MCP_JOB_PIDS" in os.environ:
        Path(os.environ["MCP_JOB_PIDS"]).write_text(str(os.getpid()), encoding="ascii")
    time.sleep(60)


def fetch(arguments, own=None):
    """A download that reads a local file named by the app, never by the client: its own text, or the file the app
    gives as its own argument (own: {"source": path}). The key "slow" stays (writing its process number where
    MCP_JOB_PIDS says), for the tests that stop a download under way."""
    key = json.loads(arguments)["key"]
    if key == "slow":
        Path(os.environ["MCP_JOB_PIDS"]).write_text(str(os.getpid()), encoding="ascii")
        time.sleep(60)
    source = Path(json.loads(own)["source"]) if own else Path(__file__)
    return source.read_text(encoding="utf-8").count(key)


OPERATIONS = {"double": double, "wait": wait, "connect": connect, "entries_child": entries_child,
              "slow_child": slow_child}

if __name__ == "__main__":
    if sys.argv[1] in OPERATIONS:
        jobs.serve_child(OPERATIONS)
    else:
        connect()  # the network child may open sockets
        jobs.serve_network(fetch, sys.argv[1:])
