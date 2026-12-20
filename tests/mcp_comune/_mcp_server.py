# SPDX-License-Identifier: GPL-3.0-or-later
"""A synthetic stdio server for the common MCP tests, started by the official client.

    python _mcp_server.py <scenario> [option]

It runs in a process of its own with the network blocked. Every document is invented here."""
import json
import sys

import _setup

contracts = _setup.shared("app.mcp_contracts")
runtime = _setup.shared("app.mcp_runtime")
stdio = _setup.shared("app.mcp_stdio")


def tools(_option):
    """Many descriptors of every level: tools/list must come in pages."""
    levels = list(contracts.Level)
    registry = {}
    for index in range(40):
        name = f"tool_{index:02d}"
        registry[name] = contracts.ToolSpec(name, "Synthetic tool. " + "x" * 300,
                                            json.dumps(contracts.object_schema({})), level=levels[index % len(levels)])

    async def dispatch(name, _arguments):
        return contracts.envelope({"name": name})

    return dispatch, registry, lambda _level, _arguments: None


def session(option):
    """The invented document behind a Session; the operator always answers <option>."""
    import _mcp_document

    session_module = _setup.shared("app.mcp_session")
    levels = {contracts.Level.READ, contracts.Level.VIEW, contracts.Level.EDIT}

    async def confirm(_review):
        return option or "no"

    host = session_module.Session(_mcp_document.Notes(), _mcp_document.make_catalogue(),
                                  session_module.Grants(levels), confirm=confirm, name="Notes")
    return host, host.registry, host.authorize


def files(option):
    """New files in a granted folder and one network child, in a hardened process.

    option: the operator's answer and the folder, as <answer>:<folder>."""
    import _mcp_document

    session_module = _setup.shared("app.mcp_session")
    files_module = _setup.shared("app.mcp_files")
    answer, folder = option.split(":", 1)
    runtime.harden(writes=[folder], children=["_mcp_job"])
    levels = {contracts.Level.READ, contracts.Level.WRITE, contracts.Level.NETWORK}

    async def confirm(_review):
        return answer

    host = session_module.Session(_mcp_document.Notes(), _mcp_document.make_catalogue(),
                                  session_module.Grants(levels, outputs=files_module.OutputFolder(folder)),
                                  confirm=confirm, name="Notes")
    return host, host.registry, host.authorize


def elicit(_option):
    """The invented document confirmed by the client's own form (ElicitationConsent)."""
    import _mcp_document

    session_module = _setup.shared("app.mcp_session")
    review = _setup.shared("app.mcp_review")
    consent = review.ElicitationConsent()
    host = session_module.Session(_mcp_document.Notes(), _mcp_document.make_catalogue(),
                                  session_module.Grants({contracts.Level.READ, contracts.Level.EDIT}),
                                  confirm=consent, name="Notes")
    return host, host.registry, host.authorize, consent.request_factory


def launch(option):
    """The standard entry (mcp_launch.main) in document mode: the invented notes, the client's form.

    option: the folder granted for new files."""
    import _mcp_document

    launcher = _setup.shared("app.mcp_launch")

    def document(_args):
        return _mcp_document.Notes(), _mcp_document.make_catalogue(), "Notes"

    raise SystemExit(launcher.main(["--mcp", "--grant", "edit", "--grant", "write", "--export-dir", option],
                                   app_id="org.example.notes", name="Notes", code_variable="NOTES_MCP_CODE",
                                   document=document, children=("_mcp_job",)))


SCENARIOS = {"tools": tools, "session": session, "files": files, "elicit": elicit, "launch": launch}


def main(argv):
    runtime.deny_network()
    dispatch, registry, authorize, *factory = SCENARIOS[argv[0]](argv[1] if len(argv) > 1 else "")
    runtime.run(stdio.serve_stdio(dispatch, name="Synthetic", registry=registry, authorize=authorize,
                                  request_factory=factory[0] if factory else None))


if __name__ == "__main__":
    main(sys.argv[1:])
