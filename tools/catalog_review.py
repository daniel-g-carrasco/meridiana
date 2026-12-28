"""Generate or check a private review sheet for a change to the curated product catalogues.

    python tools/catalog_review.py --base REF --author NAME --out NEW_FILE
    python tools/catalog_review.py --base REF --author NAME --check REVIEWED_FILE --archive CATALOGUE_DIR

This offline check records a second person's decision. Names are self-declared. It neither
authenticates reviewers nor changes, imports or publishes a model. Keep sheets outside Git.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from meridiana.data.catalog import DATA, KINDS  # noqa: E402
from meridiana.data.catalog.audit import audit_record  # noqa: E402


def indexed(rows):
    by_key = {}
    for row in rows:
        key = (row["manufacturer"], row["model"])
        if key in by_key:
            raise ValueError(f"Duplicate catalogue row: {key}")
        by_key[key] = row
    return by_key


def changes(kind, old, new):
    before, after = indexed(old), indexed(new)
    for maker, model in sorted(before.keys() | after.keys()):
        key = maker, model
        if before.get(key) == after.get(key):
            continue
        a, b = before.get(key, {}), after.get(key, {})
        info = audit_record(b or a, kind)
        yield dict(kind=kind, maker=maker, model=model,
                   change="added" if not a else "removed" if not b else "updated",
                   fields=sorted(k for k in a.keys() | b.keys() if k not in a or k not in b or a[k] != b[k]),
                   url=info["source"], revision=info["revision"], markets=(b or a).get("markets", []),
                   issues=info["issues"] if b else [])


def compare(base, author):
    def git(*args):
        return subprocess.check_output(["git", *args], cwd=ROOT)

    revision = git("rev-parse", "--verify", "--end-of-options", base + "^{commit}").decode().strip()
    rows, stamps = [], {}
    for kind in KINDS:
        path = DATA / f"{kind}_curated.json"
        current = path.read_bytes()
        stamps[path.name] = hashlib.sha256(current).hexdigest()
        previous = git("show", revision + ":" + path.relative_to(ROOT).as_posix())
        rows.extend(changes(kind, json.loads(previous), json.loads(current)))
    for filename in ("optimizer_rules.json", "lifecycle.json", "preferred_makers.json"):
        path = DATA / filename
        current = path.read_bytes()
        stamps[filename] = hashlib.sha256(current).hexdigest()
        previous = git("show", revision + ":" + path.relative_to(ROOT).as_posix())
        if json.loads(previous) != json.loads(current):
            rows.append(dict(kind="rules", model=filename, change="updated", issues=[]))
    return dict(base=revision, author=author, files=stamps, rows=rows)


def form(batch):
    return dict(batch=batch, reviewer="", decisions=[
        dict(kind=row["kind"], model=row["model"], maker=row.get("maker", ""), status="pending",
             evidence=[dict(file="", sha256="", page="")], comment="") for row in batch["rows"]])


def verify(batch, sheet, archive):
    if sheet.get("batch") != batch:
        raise ValueError("Stale sheet or different batch")
    reviewer = sheet["reviewer"].strip().casefold()
    if not reviewer or reviewer == batch["author"].strip().casefold():
        raise ValueError("A separate reviewer is required")
    root, hashes = archive.resolve(strict=True), {}
    for item, row in zip(sheet["decisions"], batch["rows"], strict=True):
        if any(item[k] != row.get(k, "") for k in ("kind", "model", "maker")):
            raise ValueError("Review order or identity changed")
        if row["issues"] or item["status"] != "approved" or not item["evidence"] or not item["comment"].strip():
            raise ValueError(f'Unresolved: {row["kind"]} / {row["model"]}')
        for source in item["evidence"]:
            relative = Path(source["file"])
            path = (root / relative).resolve()
            if relative.anchor or not path.is_relative_to(root) or not path.is_file() or not source["page"].strip():
                raise ValueError(f'Invalid reference for {row["model"]}')
            if path not in hashes:
                with path.open("rb") as stream:
                    hashes[path] = hashlib.file_digest(stream, "sha256").hexdigest()
            if hashes[path] != source["sha256"].lower():
                raise ValueError(f"Source changed: {relative}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", required=True)
    parser.add_argument("--author", required=True)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--out", type=Path)
    group.add_argument("--check", type=Path)
    parser.add_argument("--archive", type=Path)
    args = parser.parse_args()
    if not args.author.strip() or (args.check and not args.archive):
        parser.error("Provide a non-empty author and, for verification, an archive")
    batch = compare(args.base, args.author)
    if args.out:
        with args.out.open("x", encoding="utf-8") as f:
            json.dump(form(batch), f, indent=2, ensure_ascii=False, allow_nan=False)
            f.write("\n")
        print(f'{len(batch["rows"])} changes awaiting independent review')
    else:
        verify(batch, json.loads(args.check.read_text(encoding="utf-8-sig")), args.archive)
        print(f'{len(batch["rows"])} decisions checked')


if __name__ == "__main__":
    try:
        main()
    except (OSError, KeyError, ValueError, TypeError, subprocess.CalledProcessError) as error:
        sys.exit(str(error))
