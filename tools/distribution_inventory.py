"""Inventory an installed Windows setup or an OSTree checkout of a Flatpak bundle."""
from __future__ import annotations

import argparse
import ast
from collections import Counter, defaultdict
import configparser
from datetime import datetime, timezone
import dis
from email.parser import BytesParser
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import re

from packaging.utils import canonicalize_name
from packaging.version import Version

APP = "io.github.daniel_g_carrasco.meridiana"
MINIMUM = {"pypdf": "6.21.4", "opentelemetry-api": "1.45.2"}
CHANNELS = {"windows": "windows-x64", "flatpak": "linux"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha256(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def metadata(path):
    with path.open("rb") as stream:
        headers = BytesParser().parse(stream, headersonly=True)
    name, version = headers.get("Name", ""), headers.get("Version", "")
    require(re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9._-]*", name), f"missing or invalid distribution name in {path.name}")
    require(bool(version), f"missing version for {name}")
    Version(version)
    return canonicalize_name(name), version


def versions_of(distributions):
    pairs = {}
    for row in distributions:
        name, version = row["name"], row["version"]
        require(name not in pairs, f"multiple installed records for {name}")
        pairs[name] = version
    return pairs


def policy(distributions):
    actual = versions_of(distributions)
    issues = []
    for name, minimum in MINIMUM.items():
        version = actual.get(name)
        if version is None:
            issues.append(f"{name} is missing")
        elif Version(version) < Version(minimum):
            issues.append(f"{name} {version} is below {minimum}")
    return issues


def windows_versions(root, names, read_code):
    for module in ("pypdf._version", "opentelemetry.trace", "anthropic._client"):
        require(module in names, f"missing frozen module {module}")
    instructions = list(dis.get_instructions(read_code("pypdf._version")))
    values = [previous.argval for previous, current in zip(instructions, instructions[1:], strict=False)
              if previous.opname == "LOAD_CONST" and current.opname == "STORE_NAME" and current.argval == "__version__"]
    require(len(values) == 1 and isinstance(values[0], str), "missing version in the frozen pypdf._version module")
    records = list((root / "_internal").glob("opentelemetry_api-*.dist-info/METADATA"))
    require(len(records) == 1, "expected one frozen opentelemetry-api METADATA")
    name, version = metadata(records[0])
    require(name == "opentelemetry-api", "wrong frozen opentelemetry-api metadata")
    return {"pypdf": values[0], name: version}


def windows(root, tocs):
    from PyInstaller.archive.readers import CArchiveReader

    reader = CArchiveReader(str(root / "Meridiana.exe"))
    pyz = [name for name in reader.toc if name.endswith(".pyz")]
    require(len(pyz) == 1, "expected one PYZ in Meridiana.exe")
    archive = reader.open_embedded_archive(pyz[0])
    observed = windows_versions(root, archive.toc, archive.extract)
    internal = root / "_internal"
    shipped = {file.relative_to(internal if file.is_relative_to(internal) else root).as_posix().lower()
               for file in root.rglob("*") if file.is_file()
               and not re.fullmatch(r"unins\d{3}\.(dat|exe|msg)", file.relative_to(root).as_posix(), re.IGNORECASE)}
    owners = defaultdict(set)
    for dist in importlib.metadata.distributions():
        for entry in dist.files or ():
            owners[os.path.normcase(os.path.abspath(dist.locate_file(entry)))].add(
                (canonicalize_name(dist.metadata["Name"]), dist.version))
    counts = defaultdict(Counter)
    native = []
    unmapped = Counter()
    for kind, filename, index in (("pyz", "PYZ-00.toc", 1), ("collect", "COLLECT-00.toc", 0)):
        toc = ast.literal_eval((tocs / filename).read_text(encoding="utf-8"))[index]
        names = {name if kind == "pyz" else name.replace("\\", "/").lower() for name, _, _ in toc}
        actual = set(archive.toc) if kind == "pyz" else shipped
        delta = actual.symmetric_difference(names)
        require(not delta, f"{kind} differs from the installed setup ({len(delta)} members): {', '.join(sorted(delta)[:3])}")
        for name, source, _ in toc:
            matches = owners.get(os.path.normcase(os.path.abspath(source)), ())
            if matches:
                for pair in matches:
                    counts[pair][kind] += 1
            else:
                unmapped[kind] += 1
            if kind == "collect" and Path(name).suffix.lower() in (".dll", ".pyd", ".exe"):
                # Wheel ownership covers the Python distribution, not independently versioned code in its DLLs.
                native.append(name.replace("\\", "/"))

    packages = [{"name": name, "version": version, "evidence": {"verified_members": dict(members)}}
                for (name, version), members in sorted(counts.items())]
    versions = versions_of(packages)
    for name, version in observed.items():
        require(versions.get(name) == version, f"{name} version in the setup disagrees with its build RECORD")
    return packages, {"unmapped_members": dict(unmapped), "paths": sorted(native)}


def source_version(path):
    for statement in ast.parse(path.read_bytes()).body:
        if isinstance(statement, ast.Assign) and any(
            isinstance(target, ast.Name) and target.id == "__version__" for target in statement.targets
        ):
            return ast.literal_eval(statement.value)
    raise ValueError(f"missing version in {path.name}")


def flatpak(root, architecture):
    manifest = configparser.ConfigParser(interpolation=None)
    with (root / "metadata").open(encoding="utf-8") as stream:
        manifest.read_file(stream)
    application = manifest["Application"]
    require(application["name"] == APP, "wrong Flatpak application")
    runtime = application["runtime"]
    require(len(runtime.split("/")) == 3 and runtime.split("/")[1] == architecture, "wrong Flatpak architecture")
    files = root / "files"
    packages = []
    sites = {}
    for record in sorted(files.glob("lib*/python*/site-packages/*.dist-info/METADATA")):
        name, version = metadata(record)
        packages.append({"name": name, "version": version, "evidence": {"metadata": record.relative_to(root).as_posix()}})
        sites[name] = record.parent.parent
    versions = versions_of(packages)
    for name, module, version_file in (
        ("pypdf", "pypdf/_version.py", "pypdf/_version.py"),
        ("opentelemetry-api", "opentelemetry/trace/__init__.py", "opentelemetry/version/__init__.py"),
        ("anthropic", "anthropic/_client.py", None),
    ):
        require(name in sites and (sites[name] / module).is_file(), f"missing Flatpak module {module}")
        if version_file:
            require(source_version(sites[name] / version_file) == versions[name],
                    f"{name} module version disagrees with its Flatpak METADATA")
    native = [file.relative_to(root).as_posix() for file in files.rglob("*")
              if re.search(r"\.so(?:\.\d+)*$", file.name) and file.is_file()]
    return packages, {"external_runtime": runtime, "paths": sorted(native)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("channel", choices=CHANNELS)
    parser.add_argument("--source-sha", required=True)
    parser.add_argument("--artifact", type=Path, required=True)
    parser.add_argument("--root", type=Path, required=True, help="app root from that setup or checkout from that bundle")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--tocs", type=Path, help="matching PyInstaller build directory, needed for Windows")
    parser.add_argument("--architecture", default="x86_64", choices=("x86_64", "aarch64"))
    args = parser.parse_args()
    try:
        require(re.fullmatch(r"[0-9a-f]{40}", args.source_sha), "expected the full source SHA")
        suffix = ".exe" if args.channel == "windows" else ".flatpak"
        require(args.artifact.suffix.lower() == suffix, f"expected a {suffix} artifact")
        if args.channel == "windows":
            require(args.tocs and args.architecture == "x86_64", "Windows x64 requires PyInstaller TOCs")
            packages, native = windows(args.root, args.tocs)
        else:
            packages, native = flatpak(args.root, args.architecture)
        issues = policy(packages)
        report = {"schema": 1, "channel": args.channel, "architecture": args.architecture,
                  "source_sha": args.source_sha, "generated_at": datetime.now(timezone.utc).isoformat(),
                  "artifact": {"name": args.artifact.name, "sha256": sha256(args.artifact)},
                  "ecosystem": "PyPI", "distributions": packages, "policy_issues": issues,
                  "native": {"advisory_coverage": "not-matched", **native}}
        with args.output.open("x", encoding="utf-8") as stream:
            json.dump(report, stream, indent=2)
            stream.write("\n")
    except (KeyError, OSError, ValueError) as error:
        parser.exit(2, f"Inventory incomplete: {error}\n")
    print(f"{args.channel}: {len(packages)} PyPI distributions; {len(native['paths'])} native paths")
    for issue in issues:
        print(issue)
    return int(bool(issues))


if __name__ == "__main__":
    raise SystemExit(main())
