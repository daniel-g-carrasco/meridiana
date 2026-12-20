"""Run the optional MCP core and Quick tests with a strict platform contract."""

import argparse
import json
import os
import subprocess
import sys
from importlib import import_module
from importlib.metadata import version
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WINDOWS = sys.platform == "win32"

# Keep the core, the model's common modules, Quick Shell and Quick settings in their own test processes.
SUITES = {
    "core": (
        "nucleo.test_mcp_files.FileTests",
        "nucleo.test_mcp_window.WindowDocument",
        "nucleo.test_mcp_no_network.NetworkTests",
        "nucleo.test_mcp_policy.PolicyTests",
        "nucleo.test_mcp_protocol.ProtocolTests",
        "nucleo.test_mcp_reading.ReadingTests",
        "nucleo.test_mcp_reading.WorkerReadingTests",
    ),
    # the model's common MCP modules with their own tests (impronte/mcp.json, tests/mcp_comune)
    "common": tuple(f"mcp_comune.test_mcp_{name}" for name in (
        "files", "jobs", "launch", "link", "review", "session", "shared", "stdio")),
    "live-window": ("quick.shell.test_mcp_live.LiveWindowTest",),
    "settings": ("quick.sistema.test_mcp_settings.McpSettingsTests.test_worker_reads_the_same_profile_file_as_gui",),
}
EXPECTED_COUNTS = {"core": 67, "common": 107, "live-window": 2, "settings": 1}
WINDOWS_ONLY = {
    "core": {
        "nucleo.test_mcp_files.FileTests.test_kernel_reader_excludes_writer",
        "nucleo.test_mcp_files.FileTests.test_kernel_reader_excludes_real_gui_save",
        "nucleo.test_mcp_files.FileTests.test_unverifiable_acl_entry_fails_closed",
    },
    "common": {
        "mcp_comune.test_mcp_files.Folders.test_without_pywin32_the_allow_list_is_refused_on_windows",
        "mcp_comune.test_mcp_launch.Launcher.test_under_pythonw_the_launcher_hands_the_clients_pipes_to_the_app",
        "mcp_comune.test_mcp_stdio.Windowless.test_the_server_answers_when_started_by_pythonw",
    },
}


def dependencies() -> dict[str, str]:
    modules = ["mcp", "mcp_types"]
    distributions = ["mcp", "mcp-types"]
    if WINDOWS:
        modules.extend(("win32api", "win32con", "win32file", "win32security"))
        distributions.append("pywin32")
    for module in modules:
        import_module(module)
    return {package: version(package) for package in distributions}


def main(evidence: Path) -> int:
    # the workflow's steps before this one already wrote the wheel's checks in this folder (check_installed_wheel.py)
    evidence.mkdir(parents=True, exist_ok=True)
    try:
        packages = dependencies()
    except ImportError as error:
        print(f'Cannot run the MCP checks: {error}. Install the declared extra with pip install ".[mcp]".',
              file=sys.stderr)
        return 1
    print(f"MCP dependencies on {sys.platform}: {packages}", flush=True)
    (evidence / "dependencies.json").write_text(json.dumps(packages, indent=2), encoding="utf-8")
    env = dict(os.environ, QT_QPA_PLATFORM="offscreen", QT_QUICK_BACKEND="software", MERIDIANA_NO_NATIVE="1")
    paths = [str(ROOT / "src"), str(ROOT / "tests")]
    if env.get("PYTHONPATH"):
        paths.append(env["PYTHONPATH"])
    env["PYTHONPATH"] = os.pathsep.join(paths)

    failed = False
    for suite, count in EXPECTED_COUNTS.items():
        names = SUITES.get(suite)
        if not names:
            print(f"MCP {suite}: no tests selected, expected {count}", file=sys.stderr, flush=True)
            failed = True
            continue
        report = evidence.resolve() / f"{suite}.json"
        print(f"\nMCP {suite}: {', '.join(names)}", flush=True)
        command = [sys.executable, "-W", "default", str(ROOT / "tools" / "run_tests.py"),
                   "--names", *names, "--report", str(report)]
        status = subprocess.run(command, cwd=ROOT, env=env, check=False).returncode
        if not report.is_file():
            print(f"MCP {suite}: no report (exit {status})", file=sys.stderr, flush=True)
            failed = True
            continue
        result = json.loads(report.read_text(encoding="utf-8"))
        skipped = set(result["skips"])
        print(f"MCP {suite}: {result['run'] - result['skipped']} executed, {result['skipped']} skipped, "
              f"{len(result['failures'])} failures, {len(result['errors'])} errors", flush=True)
        expected_skips = set() if WINDOWS else WINDOWS_ONLY.get(suite, set())
        if result["run"] != count or result["skipped"] != len(expected_skips) or skipped != expected_skips:
            print(f"MCP {suite}: expected {count} tests and skips {sorted(expected_skips)}, "
                  f"got {result['run']} tests and skips {result['skips']}", file=sys.stderr, flush=True)
            failed = True
        failed |= status != 0
    return int(failed)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("evidence", type=Path, help="new directory for JSON reports")
    sys.exit(main(parser.parse_args().evidence))
