"""python -m meridiana --mcp --window <code>: the MCP process of an assistant connected to the open window, without Qt
(the model's app/mcp_launch.py). What only Meridiana knows: its IDs, the variable of the code, and the launcher it keeps
in the window's data folder for the clients (written at every start of the window). The saved projects keep their own
entry, python -m meridiana.app.mcp --profile ... --allowlist ... (app/mcp/__main__.py)."""
from meridiana import APP_ID, ENV_PREFIX, SLUG
from meridiana.app import mcp_launch

NAME = "Meridiana"
CODE_VARIABLE = ENV_PREFIX + "_MCP_CODE"


def launcher(paths):
    """The launcher the clients start, with how to start this Meridiana as it is installed now. Its path."""
    command, cwd, env = mcp_launch.app_command(package="meridiana", app_id=APP_ID, flatpak_command=SLUG)
    return mcp_launch.install_launcher(paths.data / "mcp", name=NAME, command=command, cwd=cwd, env=env,
                                      code_variable=CODE_VARIABLE)


def client_lines(paths):
    """The lines for Claude Code and Codex (and the JSON), for the window's question: Meridiana writes in no file of
    theirs (Daniel 10/12/2026, decision 5)."""
    return mcp_launch.client_lines(SLUG, mcp_launch.client_command(launcher(paths)))


def main(argv):
    return mcp_launch.main(argv, app_id=APP_ID, name=NAME, code_variable=CODE_VARIABLE)
