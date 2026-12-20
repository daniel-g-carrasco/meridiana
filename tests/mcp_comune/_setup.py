# SPDX-License-Identifier: GPL-3.0-or-later
"""The tests' _setup.py (tests/_setup.py), for the common MCP tests and the children they start with this folder
alone on PYTHONPATH: one module, whichever of the two names is found first."""
import importlib.util
import sys
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_setup", Path(__file__).resolve().parent.parent / "_setup.py")
_module = importlib.util.module_from_spec(_spec)
sys.modules["_setup"] = _module
_spec.loader.exec_module(_module)
