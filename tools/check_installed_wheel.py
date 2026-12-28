#!/usr/bin/env python3
"""Smoke-test the installed distribution from outside the checkout with python -I."""

import argparse
import asyncio
import gettext
import json
import os
import runpy
import subprocess
import sys
import sysconfig
import tempfile
import traceback
from importlib.metadata import distribution
from pathlib import Path

CHECKOUT = Path(__file__).resolve().parents[1]


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def check_notices(dist):
    for name in ("LICENSE", "ATTRIBUTIONS.md"):
        entries = [path for path in dist.files or () if len(path.parts) == 3
                   and path.parts[0].endswith(".dist-info") and path.parts[1:] == ("licenses", name)]
        require(len(entries) == 1, f"The wheel must contain and record {name} in .dist-info/licenses")
        installed = dist.locate_file(entries[0])
        require(installed.is_file() and installed.read_bytes() == (CHECKOUT / name).read_bytes(),
                f"The installed notice is missing or differs from the source: {installed}")


def installed_package():
    from meridiana import PACKAGE_DIR

    path = PACKAGE_DIR.resolve()
    require(sys.flags.isolated and not Path.cwd().resolve().is_relative_to(CHECKOUT),
            "Run with python -I from outside the checkout")
    dist = distribution("meridiana")
    expected = Path(dist.locate_file("meridiana/__init__.py")).resolve()
    require(not path.is_relative_to(CHECKOUT) and path / "__init__.py" == expected,
            f"Expected the installed distribution, imported {path}")
    check_notices(dist)
    return path


async def search(session, query, profile):
    result = await session.call_tool("search_manual", {"query": query, "profile_id": profile})
    require(not result.is_error and result.structured_content["status"] == "ready",
            f"search_manual {profile}/{query!r} did not return ready")
    return result.structured_content["data"]["passages"]


def passage_found(passages, chapter, heading, text):
    return any(p["chapter"] == chapter and p["heading"] == heading and text in p["text"] for p in passages)


async def check_manual(work, report):
    from mcp import ClientSession, StdioServerParameters, stdio_client

    fixture = runpy.run_path(str(CHECKOUT / "tests/nucleo/mcp_fixtures.py"))["fixture"]
    for language in ("it", "en"):
        case = work / language
        project, profile, allowlist, handle = fixture(case)
        preferences = profile / "quick-profile/config/config.json"
        config = json.loads(preferences.read_text(encoding="utf-8"))
        preferences.write_text(json.dumps({**config, "language": language}), encoding="utf-8")
        command = StdioServerParameters(
            command=sys.executable, cwd=str(case),
            args=["-I", "-B", "-m", "meridiana.app.mcp", "--profile", str(profile), "--allowlist", str(allowlist)],
        )
        async with stdio_client(command) as streams, ClientSession(
            *streams, read_timeout_seconds=15,
        ) as client:
            await client.initialize()
            if language == "it":
                rows = await search(client, "moduli per tavola in altezza", "it")
                report["it_passages"] = [row["heading"] for row in rows]
                require(passage_found(rows, "1. Modellazione", "Moduli per tavola, in altezza",
                                      "Per una tavola 2V scegli moduli verticali e imposta due"),
                        f"The Italian wheel manual lacks the expected passage: {report['it_passages']}")
                before = project.read_bytes()
                active = await client.call_tool("get_active_project", {"project_handle": handle})
                require(not active.is_error, "Could not open the authorized synthetic project over stdio")
                summary = await client.call_tool("project_summary", active.structured_content["context"])
                require(not summary.is_error and summary.structured_content["data"]["project"] == "MCP esempio",
                        "Could not read the authorized synthetic project's summary")
                require(project.read_bytes() == before, "The read-only smoke changed the project")
                report["stdio_project_summary"] = "ready"
            else:
                rows = await search(client, "modules per table across", "generic")
                report["en_passages"] = [row["heading"] for row in rows]
                require(passage_found(rows, "1. Modelling", "Modules per table, across",
                                      "For a 2V table choose portrait modules and set"),
                        f"The English wheel manual lacks the expected passage: {report['en_passages']}")
                national = await search(client, "fire brigade", "it")
                generic = await search(client, "fire brigade", "generic")
                require(any(row["heading"] == "Fire brigade" for row in national)
                        and generic and all(row["heading"] != "Fire brigade" for row in generic),
                        "The generic profile must exclude the Italian-only Fire brigade section")
                report["generic_excludes_national_section"] = True


def check_catalogues(package):
    from meridiana import PACKAGE_RESOURCES, TEXTDOMAIN, i18n

    require(gettext.find(TEXTDOMAIN, str(PACKAGE_RESOURCES / "locale"), languages=["it"]),
            "The Italian gettext catalogue is missing from the installed package")
    i18n.setup("it")
    require(i18n.language() == "it" and i18n._("usage: {command} [PROJECT]") == "uso: {command} [PROGETTO]",
            "The installed Italian gettext catalogue did not translate the CLI usage")
    for language in ("it", "en"):
        i18n.setup(language)
        path = i18n.qt_catalogue()
        require(path and path.is_relative_to(package) and path.is_file(),
                f"Missing installed Qt catalogue for {language}")


def check_desktop(work, package, report):
    from meridiana import SLUG, __version__
    from meridiana.app.platform import config, paths

    # Pass only system variables needed by Python/Qt. The sample never opens a
    # project, prepares an assistant, checks updates or requests network tiles.
    inherited = ("PATH", "SYSTEMROOT", "SYSTEMDRIVE", "COMSPEC", "WINDIR", "PATHEXT",
                 "LD_LIBRARY_PATH", "LANG", "LC_ALL")
    env = {key: os.environ[key] for key in inherited if key in os.environ}
    for key in ("HOME", "USERPROFILE", "APPDATA", "LOCALAPPDATA", "XDG_CONFIG_HOME", "XDG_DATA_HOME", "XDG_CACHE_HOME", "XDG_STATE_HOME",
                "TMP", "TEMP", "TMPDIR", "MPLCONFIGDIR"):
        private = work / key.lower()
        private.mkdir()
        env[key] = str(private)
    env.update(QT_QPA_PLATFORM="offscreen", QT_QUICK_BACKEND="software", QSG_RENDER_LOOP="basic",
               PYTHONNOUSERSITE="1", PYTHONSAFEPATH="1", PYTHONUTF8="1")
    profile = Path(env["XDG_DATA_HOME"]) / SLUG / "quick"
    preferences = profile / "quick-profile/config/config.json"
    preferences.parent.mkdir(parents=True)
    preferences.write_text(json.dumps({
        "version": config.CONFIG_VERSION, "language": "it", "background": "none", "network_tiles": False,
        "background_year": False, "check_updates": False, "assistant_prepare_on_start": False, "tour_status": "done",
    }), encoding="utf-8")

    script = Path(sysconfig.get_path("scripts")) / ("meridiana.exe" if os.name == "nt" else "meridiana")
    require(script.is_file(), f"Missing installed console script {script}")
    version = subprocess.run([str(script), "--version"], cwd=work, env=env, capture_output=True, text=True,
                             encoding="utf-8", timeout=15)
    require(version.returncode == 0 and version.stdout.strip() == __version__,
            f"Console version check failed: {version.stderr}")
    report["console_version"] = version.stdout.strip()
    screenshot = work / "first-window.png"
    env.update(MERIDIANA_SCREENSHOT=str(screenshot), MERIDIANA_SCREENSHOT_DELAY="0")
    started = subprocess.run([str(script)], cwd=work, env=env, capture_output=True, text=True,
                             encoding="utf-8", errors="replace", timeout=50)
    report["console_exit"] = started.returncode
    report["console_stderr"] = started.stderr
    require(started.returncode == 0 and screenshot.is_file(), f"Installed desktop failed to open: {started.stderr}")
    from PySide6.QtGui import QImageReader

    size = QImageReader(str(screenshot)).size()
    require(size.width() > 0 and size.height() > 0, "The installed desktop did not produce a valid first image")
    started_log = profile / "quick-profile/state/fatal.log"
    require(started_log.is_file() and "start, pid " in started_log.read_text(encoding="utf-8"),
            "The console did not use the isolated profile")
    report["offscreen_window"] = [size.width(), size.height()]

    from meridiana.app.report import engine

    for path in (engine.TEMPLATE, package / "gui/qml/Meridiana/Controls/qmldir",
                 package / "gui/qml/Meridiana/Controls/edgefade.frag.qsb",
                 package / "gui/qml/Meridiana/Controls/LabelPlace.js",
                 package / "data/catalog/data/modules_cec.json.gz"):
        require(path.is_file(), f"Missing installed package data: {path.relative_to(package)}")
    for parts in (("fonts", "ibm-plex", "IBMPlexSans-Regular.ttf"), ("meridio", "meridio.svg"),
                  ("models", "catalog.json"), ("typst", "mitex", "lib.typ"), ("istat", "comuni-2026-02-21.json.gz")):
        asset = paths.shipped(*parts)
        require(asset and asset.is_file() and asset.is_relative_to(package), f"Missing installed asset: {'/'.join(parts)}")
    report["installed_resources"] = "package data, fonts, models, mascot, places and report assets"


def check_meridio(package, report):
    import anthropic
    import keyring
    import opentelemetry.trace
    from packaging.requirements import Requirement
    import pypdf

    from meridiana.app.assistant import providers

    requirements = [Requirement(line) for line in distribution("meridiana").requires or ()]
    active = {req.name: req.specifier for req in requirements if req.marker is None
              or req.marker.evaluate({"extra": "meridio"})}
    require(Path(providers.__file__).resolve().is_relative_to(package), "Meridio must come from the installed wheel")
    for name, module in (("pypdf", pypdf), ("opentelemetry-api", opentelemetry.trace),
                         ("anthropic", anthropic), ("keyring", keyring)):
        dist = distribution(name)
        require(name in active and dist.version in active[name], f"{name} {dist.version} violates the wheel requirements")
        file = Path(module.__file__).resolve()
        require(any(Path(dist.locate_file(entry)).resolve() == file for entry in dist.files or ()),
                f"{name} was imported from a different installation")
        report[name] = dist.version
    provider = providers.Anthropic(model="unit-test", key="unit-test", base_url="https://meridio.test")
    with provider._client() as client:
        require(isinstance(client, anthropic.Anthropic), "Meridio could not instantiate the installed SDK")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--desktop", action="store_true", help="open the installed console application offscreen")
    mode.add_argument("--meridio", action="store_true", help="verify the optional provider without calling a service")
    args = parser.parse_args()
    report_path = args.report
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report = {"status": "failed"}
    try:
        package = installed_package()
        report["package"] = str(package)
        with tempfile.TemporaryDirectory(prefix="meridiana-installed-") as folder:
            if args.desktop:
                check_desktop(Path(folder), package, report)
            elif args.meridio:
                check_meridio(package, report)
            else:
                asyncio.run(check_manual(Path(folder), report))
                from meridiana.app.interface.help import manual_dir

                manual = manual_dir()
                require(manual and manual.is_relative_to(package), "The manual must come from the installed package")
                check_catalogues(package)
                report["catalogues"] = ["it.mo", "it.qm", "en.qm"]
        report["status"] = "passed"
    except Exception as error:
        report["error"] = "".join(traceback.format_exception(error))
        raise
    finally:
        report_path.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Installed wheel smoke: {report['status']} ({report_path})")


if __name__ == "__main__":
    main()
