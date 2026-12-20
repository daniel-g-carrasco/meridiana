"""The saved projects' MCP process: an explicit list of files, read only. Imports of the SDK stay behind this entry point.

An assistant on the project open in the window starts another entry: python -m meridiana --mcp --window <code>, given
by Help > Connect an assistant (app/mcp/launch.py)."""
import argparse
import logging
import sys
from importlib.util import find_spec
from pathlib import Path

from meridiana import i18n
from meridiana.app.platform import config

from .contracts import AccessError
from .files import FileStore, deny_network, restrict_writes, stable_bytes
from .runtime import run

WORKER = "meridiana.app.mcp"


def main():
    parser = argparse.ArgumentParser(description="Meridiana local stdio MCP server")
    parser.add_argument("--profile", required=True, type=Path)
    parser.add_argument("--allowlist", required=True, type=Path)
    args = parser.parse_args()
    if not args.profile.is_absolute() or not args.allowlist.is_absolute() or not args.profile.is_dir():
        parser.error("profile and allowlist must be explicit absolute paths")
    if find_spec("mcp") is None:
        print("MCP startup refused: install the optional MCP dependencies.", file=sys.stderr)
        return 1
    if sys.platform == "win32" and find_spec("win32file") is None:
        print("MCP startup refused: install the optional Windows MCP dependencies.", file=sys.stderr)
        return 1
    deny_network()
    try:
        restrict_writes(args.profile / "mcp-audit.log")
        logging.disable(logging.CRITICAL)  # SDK tracebacks may contain untrusted arguments.
        language = ""
        try:
            raw, _ = stable_bytes(args.profile / "quick-profile/config/config.json", 1024 * 1024)
            language = config.parse_readonly(raw).language
        except (AccessError, OSError, ValueError, TypeError):
            language = ""  # Public text can use the system language; Policy still denies corrupt reserved access.
        i18n.setup(language)
        with FileStore(args.allowlist) as store:
            store.validate_audit_directory(args.profile)
            from .consent import ConsentBroker
            from .reading import Reading
            from .server import serve_stdio
            broker = ConsentBroker()
            reading = Reading(store, args.profile, on_invalidate=broker.close)
            server = serve_stdio(reading, request_factory=broker)
            try:
                run(server)
            finally:
                reading.close()
                broker.close()
    except (AccessError, OSError):
        print("MCP startup refused: authorization unavailable.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
