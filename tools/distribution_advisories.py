"""Refresh GitHub advisories for exact PyPI versions recorded in desktop package inventories."""
from __future__ import annotations

import argparse
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import subprocess
import tempfile
from urllib.parse import quote, urlencode

from packaging.version import Version

from tools.distribution_inventory import CHANNELS, require, sha256, versions_of


class QueryError(Exception):
    pass


def github(*args):
    try:
        return subprocess.run(["gh", *args], check=True, capture_output=True, encoding="utf-8", timeout=45).stdout
    except (OSError, subprocess.SubprocessError) as error:
        # The error type is sufficient to distinguish an incomplete audit. Don't copy CLI output or credentials.
        raise QueryError(f"GitHub request failed ({type(error).__name__})") from None


def lookup(name, version):
    endpoint = "advisories?" + urlencode({"ecosystem": "pip", "affects": f"{name}@{version}", "per_page": 100})
    try:
        pages = json.loads(github("api", "--paginate", "--slurp", endpoint))
        if not isinstance(pages, list) or not pages or any(not isinstance(page, list) for page in pages):
            raise ValueError("expected advisory pages")
        return [{"id": entry["ghsa_id"], "severity": entry["severity"]} for page in pages for entry in page]
    except (KeyError, TypeError, ValueError) as error:
        raise QueryError(f"invalid advisory response ({type(error).__name__})") from None


def scan(inventories, query, *, workers=1):
    targets = defaultdict(set)
    native = []
    for inventory in inventories:
        channel = inventory["channel"]
        for name, version in versions_of(inventory["distributions"]).items():
            targets[name, version].add(channel)
        evidence = inventory["native"]
        native.append({"channel": channel, "artifact_sha256": inventory["artifact"]["sha256"],
                       "advisory_coverage": evidence["advisory_coverage"], "paths": len(evidence["paths"]),
                       "external_runtime": evidence.get("external_runtime")})

    def row(pair):
        name, version = pair
        data = {"name": name, "version": version, "channels": sorted(targets[pair])}
        try:
            return {**data, "advisories": query(name, version)}
        except QueryError as error:
            return {**data, "error": str(error)}

    with ThreadPoolExecutor(max_workers=workers) as executor:
        findings = list(executor.map(row, sorted(targets)))
    failures = [item for item in findings if "error" in item]
    return {"checked_at": datetime.now(timezone.utc).isoformat(), "distinct_pairs": len(targets),
            "matches": [item for item in findings if item.get("advisories")], "failures": failures,
            "native_coverage": native}


def result_code(report):
    if report["failures"] or report.get("source_failures"):
        return 2
    return int(bool(report["matches"]))


def read_inventory(path):
    record = json.loads(path.read_text(encoding="utf-8"))
    channel = record["channel"]
    require(record["schema"] == 1 and channel in CHANNELS and record["ecosystem"] == "PyPI",
            "unsupported inventory schema, channel or ecosystem")
    require(re.fullmatch(r"[a-f0-9]{40}", record["source_sha"]), "invalid source revision")
    artifact = record["artifact"]
    suffix = ".exe" if channel == "windows" else ".flatpak"
    require(re.fullmatch(r"[a-zA-Z0-9._-]+", artifact["name"]) and artifact["name"].endswith(suffix)
            and re.fullmatch(r"[a-f0-9]{64}", artifact["sha256"]), "invalid artifact identity")
    pairs = versions_of(record["distributions"])
    require(bool(pairs), "empty PyPI inventory")
    for name, version in pairs.items():
        require(re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name), "invalid PyPI name")
        Version(version)
    return record


def release_inventory(path, channel, source_sha, artifact_name, assets):
    require("sha256:" + sha256(path) == assets[path.name]["digest"], "inventory sidecar digest differs from GitHub")
    inventory = read_inventory(path)
    require(inventory["source_sha"] == source_sha, "sidecar points to a different source revision")
    require(inventory["channel"] == channel and not inventory["policy_issues"], "wrong channel or failed package gate")
    artifact = inventory["artifact"]
    require(artifact["name"] == artifact_name and assets[artifact_name]["digest"] == "sha256:" + artifact["sha256"],
            "published binary differs from the inventory")
    return inventory


def releases_from(repo, fetch):
    pages = json.loads(fetch("api", "--paginate", "--slurp", f"repos/{repo}/releases?per_page=100"))
    return sorted((release for page in pages for release in page
                   if not release["draft"] and not release["prerelease"] and release["published_at"]
                   and re.fullmatch(r"v\d+\.\d+\.\d+", release["tag_name"])),
                  key=lambda release: release["published_at"], reverse=True)


def binary_name(channel, tag):
    return f"meridiana-setup-{tag}-windows-x64.exe" if channel == "windows" else "meridiana-linux-x86_64.flatpak"


def released(repo, fetch=None):
    require(re.fullmatch(r"[a-zA-Z0-9_.-]+/[a-zA-Z0-9_.-]+", repo), "invalid GitHub repository")
    fetch = fetch or github
    releases = releases_from(repo, fetch)
    result, failures = [], []
    with tempfile.TemporaryDirectory(prefix="meridiana-inventories-") as folder:
        for channel in CHANNELS:
            try:
                for release in releases:
                    tag = release["tag_name"]
                    name = binary_name(channel, tag)
                    assets = {asset["name"]: asset for asset in release["assets"]}
                    if name in assets:
                        break
                else:
                    raise ValueError("no stable release with the official binary")
                path = Path(folder) / f"meridiana-{channel}-inventory.json"
                require(path.name in assets, f"latest binary ({tag}) has no {path.name}")
                require(int(assets[path.name]["size"]) <= 2 * 1024**2, "inventory sidecar exceeds 2 MiB")
                fetch("release", "download", tag, "--repo", repo, "--pattern", path.name, "--output", str(path))
                commit = json.loads(fetch("api", f"repos/{repo}/commits/{quote(tag, safe='')}"))
                result.append(release_inventory(path, channel, commit["sha"], name, assets))
            except (KeyError, OSError, QueryError, TypeError, ValueError) as error:
                failures.append({"channel": channel, "error": str(error)})
    return result, failures


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inventories", type=Path, nargs="*", help="local evidence for a historical or candidate review")
    parser.add_argument("--released", metavar="OWNER/REPO", help="use official assets from the latest stable releases")
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    try:
        require(bool(args.released) != bool(args.inventories), "choose local inventories or --released")
        inventories, failures = (released(args.released) if args.released else
                                 ([read_inventory(path) for path in args.inventories], []))
        report = scan(inventories, lookup, workers=4)
        report["source_failures"] = failures
        code = result_code(report)
        report["status"] = {0: "no-matches", 1: "matches", 2: "incomplete"}[code]
    except (KeyError, OSError, QueryError, TypeError, ValueError) as error:
        report = {"status": "incomplete", "error": str(error)}
        code = 2
    try:
        with args.output.open("x", encoding="utf-8") as stream:
            json.dump(report, stream, indent=2)
            stream.write("\n")
    except OSError as error:
        parser.exit(2, f"Cannot write advisory review: {error}\n")
    if "error" in report:
        parser.exit(2, f"Advisory review incomplete: {report['error']}\n")
    print(f"PyPI: {report['distinct_pairs']} exact pairs, {len(report['matches'])} with advisories, "
          f"{len(report['failures'])} query failures. Native components are outside this advisory query.")
    for failure in report["source_failures"]:
        print(f"{failure['channel']}: {failure['error']}")
    return code


if __name__ == "__main__":
    raise SystemExit(main())
