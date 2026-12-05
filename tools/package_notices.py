#!/usr/bin/env python3
"""Stage or verify Meridiana's two project notices in a package directory."""
import argparse
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NAMES = ("LICENSE", "ATTRIBUTIONS.md")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stage", action="store_true", help="copy the two notices before checking them")
    parser.add_argument("directory", type=Path)
    args = parser.parse_args(argv)
    if args.stage:
        args.directory.mkdir(parents=True, exist_ok=True)
        for name in NAMES:
            path = args.directory / name
            shutil.copyfile(ROOT / name, path)
            path.chmod(0o644)

    errors = []
    for name in NAMES:
        path = args.directory / name
        if not path.is_file():
            errors.append(f"missing notice: {path}")
        elif path.read_bytes() != (ROOT / name).read_bytes():
            errors.append(f"notice differs from the source: {path}")
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print(f"Both project notices match the source in {args.directory}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
