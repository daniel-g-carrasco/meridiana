"""Explicit headless worker. Imports of the SDK stay behind this entry point."""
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
    parser.add_argument("--live-session", metavar="TOKEN", help="Connect to an explicitly enabled Meridiana window")
    parser.add_argument("--edit", action="store_true", help="Expose change tools for an editable window")
    parser.add_argument("--flatpak", action="store_true", help="Connect to the installed Flatpak window on Linux")
    args = parser.parse_args()
    if args.edit and not args.live_session:
        parser.error("--edit requires --live-session")
    if args.flatpak and (not args.live_session or sys.platform != "linux"):
        parser.error("--flatpak requires --live-session on Linux")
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
        endpoint = None
        if args.live_session:
            from .live_wire import channel
            # On POSIX, tempfile probes its directory before caching the path.
            endpoint = channel(args.profile, args.allowlist, args.live_session, flatpak=args.flatpak)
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
            if endpoint is not None:
                from meridiana.app.mcp_stdio import serve_stdio as serve_shared
                from .live_worker import LiveWorker
                reading = LiveWorker(endpoint, args.live_session, store, args.profile, editing=args.edit)
                server = serve_shared(reading, name="Meridiana", registry=reading.registry,
                                      authorize=reading.authorize, request_factory=broker)
            else:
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
