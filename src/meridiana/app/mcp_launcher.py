# SPDX-License-Identifier: GPL-3.0-or-later
"""The MCP launcher an assistant's client starts: it finds the app and the session code, then serves.

The app copies this file into its data folder at every start (mcp_launch.install_launcher), beside a
launch.json that says how to start the app as it is installed now: the command, its folder and its
environment. The client's configuration names this fixed file, so it keeps working when the app moves
or is updated. Only the standard library: any Python 3.10+ runs it.

The session code comes from the variable named in launch.json (<APP>_MCP_CODE), else from the clipboard,
where «Help > Connect an assistant» put it. The launcher never writes in the client's files."""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

CODE = re.compile(r"(?:--window\s+)?\b([0-9a-f]{48})\b")
LAUNCH = "launch.json"


def clipboard_text() -> str:
    """The clipboard's text, or "" when there is none or no way to read it."""
    if os.name == "nt":
        import ctypes
        from ctypes import wintypes

        user32, kernel32 = ctypes.windll.user32, ctypes.windll.kernel32
        user32.GetClipboardData.restype = wintypes.HANDLE
        kernel32.GlobalLock.restype = ctypes.c_void_p
        kernel32.GlobalLock.argtypes = (wintypes.HGLOBAL,)
        kernel32.GlobalUnlock.argtypes = (wintypes.HGLOBAL,)
        if not user32.OpenClipboard(None):
            return ""
        try:
            handle = user32.GetClipboardData(13)          # CF_UNICODETEXT
            pointer = kernel32.GlobalLock(handle) if handle else None
            if not pointer:
                return ""
            try:
                return ctypes.wstring_at(pointer)
            finally:
                kernel32.GlobalUnlock(handle)
        finally:
            user32.CloseClipboard()
    for command in (("wl-paste", "--no-newline"), ("xclip", "-selection", "clipboard", "-o"),
                    ("xsel", "--clipboard", "--output")):
        if shutil.which(command[0]):
            try:
                return subprocess.run(command, capture_output=True, text=True, timeout=5, check=False).stdout
            except (OSError, subprocess.SubprocessError):
                continue
    return ""


def find_code(variable: str = "", text: str | None = None) -> str:
    """The session code from the variable, else from the clipboard (or `text`); "" when there is none."""
    if variable and (found := CODE.search(os.environ.get(variable, ""))):
        return found.group(1)
    found = CODE.search(clipboard_text() if text is None else text)
    return found.group(1) if found else ""



def read_launch(folder: Path) -> dict:
    launch = json.loads((folder / LAUNCH).read_text(encoding="utf-8"))
    if not isinstance(launch, dict) or not isinstance(launch.get("command"), list) or not launch["command"]:
        raise ValueError(LAUNCH)
    return launch


def main(argv=None, folder: Path | None = None) -> int:
    folder = folder or Path(__file__).resolve().parent
    try:
        launch = read_launch(folder)
    except (OSError, ValueError):
        sys.stderr.write(f"MCP: start the app once: {folder / LAUNCH} is missing or unreadable.\n")
        return 2
    name = launch.get("name") or "the app"
    code = find_code(launch.get("code_variable", ""))
    if not code:
        sys.stderr.write(f"MCP: in {name} choose Help > Connect an assistant, then restart this server.\n")
        return 2
    environment = {**os.environ, **{key: str(value) for key, value in launch.get("env", {}).items()}}
    command = [str(part) for part in launch["command"]]
    variable = launch.get("code_variable", "")
    if variable:
        # the code in the environment, not on the command line that every process can read; flatpak run hands its
        # environment to the app, so no --env= either (review M2)
        environment[variable] = code
        command += ["--mcp", "--window", "clipboard"]
    else:
        command += ["--mcp", "--window", code]
    # the client's pipes, given by name: started by pythonw (the app's shortcut) the app would not get them
    # otherwise, and the client would wait for an answer that never comes
    streams = {key: stream if stream is not None else subprocess.DEVNULL
               for key, stream in (("stdin", sys.stdin), ("stdout", sys.stdout), ("stderr", sys.stderr))}
    return subprocess.run(command, cwd=launch.get("cwd") or None, env=environment, check=False,
                          **streams).returncode


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
