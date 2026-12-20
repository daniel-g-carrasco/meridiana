# SPDX-License-Identifier: GPL-3.0-or-later
"""The standard MCP entry of an app: python -m <package> --mcp, before any toolkit is imported.

Two modes, one process each, the network blocked and the writes held to the grants:
- the open window:  --mcp --window <code>    (or --window clipboard: the code the window copied);
- a document:       --mcp [--input FILE] [--grant LEVEL ...] [--export-dir FOLDER]
  the app opens the document itself; changes are confirmed by the client's own form when it has
  one, else in a window of its own (the kit's gui.casa.mcp_review), else refused.
--mcp-config claude-code|codex|json prints the line to give a client: the app never writes in its files.

The app calls main() with what only it knows: its IDs, how to open a document, its review module and
the modules of its children (heavy reads, downloads)."""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

from . import mcp_launcher
from .mcp_contracts import Level

SDK = "2.3.0"
CLIENTS = ("claude-code", "codex", "json")


def add_arguments(parser: argparse.ArgumentParser) -> argparse.ArgumentParser:
    parser.add_argument("--mcp", action="store_true", help="serve MCP on stdin and stdout")
    parser.add_argument("--window", metavar="CODE", help="attach to the open window: its session code, or 'clipboard'")
    parser.add_argument("--grant", action="append", default=[], choices=[level.value for level in Level],
                        help="a level granted to the client for a document (repeat); reading is always granted")
    parser.add_argument("--input", action="append", default=[], type=Path, help="a file chosen by the operator")
    parser.add_argument("--export-dir", type=Path, help="the folder granted for new files")
    parser.add_argument("--flatpak", action="store_true", help="the window runs in a Flatpak")
    parser.add_argument("--mcp-config", choices=CLIENTS, help="print the line to give a client, and stop")
    return parser


def sdk_problem():
    """None when the official SDK is the pinned one, else what to install, in words."""
    try:
        found = version("mcp")
    except PackageNotFoundError:
        found = None
    if found != SDK:
        return (f"MCP needs the optional dependencies: pip install mcp=={SDK} jsonschema"
                + (" pywin32" if os.name == "nt" else "") + (f" (found mcp {found})" if found else ""))
    return None


def quoted(parts):
    return subprocess.list2cmdline(parts) if os.name == "nt" else " ".join(_posix_quote(part) for part in parts)


def _posix_quote(part):
    import shlex
    return shlex.quote(part)


def client_lines(name: str, command: list[str]) -> dict[str, str]:
    """The lines to give each client for this server: the operator pastes them, the app writes nothing."""
    return {"claude-code": quoted(["claude", "mcp", "add", name, "--", *command]),
            "codex": quoted(["codex", "mcp", "add", name, "--", *command]),
            "json": json.dumps({"mcpServers": {name: {"command": command[0], "args": command[1:]}}}, indent=2)}


def install_launcher(folder: Path, *, name: str, command: list[str], cwd: str = "", env: dict | None = None,
                     code_variable: str = "") -> Path:
    """Copy the launcher into the app's data folder with launch.json, only what changed. The launcher's path."""
    folder.mkdir(parents=True, exist_ok=True)
    launcher = folder / "avvia_mcp.py"
    source = Path(mcp_launcher.__file__).read_bytes().replace(b"\r\n", b"\n")
    launch = (json.dumps({"name": name, "command": command, "cwd": cwd, "env": env or {},
                          "code_variable": code_variable}, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    for path, data in ((launcher, source), (folder / mcp_launcher.LAUNCH, launch)):
        if not path.is_file() or path.read_bytes() != data:
            temporary = path.with_name(path.name + ".new")
            temporary.write_bytes(data)
            os.replace(temporary, path)
    return launcher


def in_flatpak() -> bool:
    return os.path.exists("/.flatpak-info")


def app_command(*, package: str, app_id: str, flatpak_command: str) -> tuple[list[str], str, dict]:
    """How the launcher starts this copy of the app: (command, folder, environment).

    From the sources: this Python with the sources on its path. Frozen: the executable. Flatpak: flatpak run on
    the host, which the launcher reaches (the app's data folder is ~/.var/app/<id>/... there too)."""
    if in_flatpak():
        return ["flatpak", "run", f"--command={flatpak_command}", app_id], "", {}
    if getattr(sys, "frozen", False):
        return [sys.executable], "", {}
    source = Path(sys.modules[package].__file__).resolve().parents[1]
    return [sys.executable, "-m", package], str(source.parent), {"PYTHONPATH": str(source)}


def client_command(launcher: Path) -> list[str]:
    """What a client starts: the launcher with this Python (the host's python3 for a Flatpak), or the frozen app
    reading the code itself."""
    if in_flatpak():
        return ["python3", str(launcher)]
    if getattr(sys, "frozen", False):
        return [sys.executable, "--mcp", "--window", "clipboard"]
    return [sys.executable, str(launcher)]


def main(argv, *, app_id: str, name: str, code_variable: str, document=None, review_module: str | None = None,
         language: str = "en", children=(), audit_path: Path | None = None, client=None, extend=None,
         host=None) -> int:
    """document(args): (adapter, catalogue, shown name) for the document mode, or None when the app has none.
    children: modules the process may start besides the review window and the catalogue's own (Catalogue.modules).
    client(): the command a client starts (client_command), for --mcp-config.
    extend(parser): the app's own arguments (a library, an output, a profile).
    host(args, grants, confirm): the app's own dispatch instead of one Session on one document (a list of saved
    projects): an object with registry, authorize and async __call__, as Session."""
    parser = add_arguments(argparse.ArgumentParser(prog=f"{name} --mcp"))
    if extend is not None:
        extend(parser)
    args = parser.parse_args(argv)
    if args.mcp_config:
        if client is None:
            sys.stderr.write("MCP: this app gives no client command.\n")
            return 2
        sys.stdout.write(client_lines(name.lower().replace(" ", "-"), client())[args.mcp_config] + "\n")
        return 0
    problem = sdk_problem()
    if problem:
        sys.stderr.write(problem + "\n")
        return 2
    from . import mcp_runtime, mcp_stdio

    mcp_runtime.deny_network()
    if args.window:
        from .mcp_link import WindowClient

        code = mcp_launcher.find_code(code_variable) if args.window == "clipboard" else args.window
        if not code:
            sys.stderr.write(f"MCP: in {name} choose Help > Connect an assistant, then restart this server.\n")
            return 2
        from .mcp_contracts import AccessError
        try:
            dispatch = WindowClient(app_id, code, flatpak=args.flatpak or None)
        except AccessError:
            # a code of a window closed or disconnected, or of an older link: a sentence, not a traceback
            sys.stderr.write(f"MCP: no window of {name} holds this session code. In {name} choose Help > Connect an "
                             "assistant, copy the code again, then restart this server.\n")
            return 2
        mcp_runtime.harden()
        mcp_runtime.run(mcp_stdio.serve_stdio(dispatch, name=name, registry=dispatch.registry,
                                              authorize=dispatch.authorize))
        return 0
    if document is None and host is None:
        sys.stderr.write(f"MCP: {name} serves only its open window: --window <code>.\n")
        return 2
    from .mcp_files import Inputs, OutputFolder
    from .mcp_review import ElicitationConsent, ReviewProcess
    from .mcp_session import FileAudit, Grants, Session

    consent = ElicitationConsent(ReviewProcess(review_module, language=language, app=name) if review_module else None)
    levels = {Level.READ, *(Level(level) for level in args.grant)}
    grants = Grants(frozenset(levels), inputs=Inputs(args.input) if args.input else None,
                    outputs=OutputFolder(args.export_dir) if args.export_dir else None)
    modules = [*([review_module] if review_module else []), *children]
    if host is not None:
        dispatch = host(args, grants, consent)
    else:
        adapter, catalogue, shown = document(args)
        audit = FileAudit(audit_path) if audit_path else None
        dispatch = Session(adapter, catalogue, grants, confirm=consent, audit=audit, name=shown)
        modules += [module for module in catalogue.modules() if module not in modules]
    if args.export_dir:
        from .mcp_files import sweep
        sweep(args.export_dir)
    writes = [path for path in (args.export_dir, audit_path) if path]
    mcp_runtime.harden(writes=writes, children=modules)
    mcp_runtime.run(mcp_stdio.serve_stdio(dispatch, name=name, registry=dispatch.registry,
                                          authorize=dispatch.authorize, request_factory=consent.request_factory))
    return 0
