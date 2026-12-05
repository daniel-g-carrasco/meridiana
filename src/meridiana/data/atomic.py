"""Files written whole or not at all, with the previous version kept.

A temporary file in the same folder, flushed to the disk, then renamed over the target: a crash, a full
disk or a pulled cable leave either the old file or the new one, never half of one. The file as it was
before is kept next to it as <name>.bak, and reading falls back to it when the file is damaged, saying so.
"""

from __future__ import annotations

import json
import os
import shutil
import tempfile
from collections.abc import Callable
from pathlib import Path


def publish_new(staged: Path, target: Path) -> None:
    """Publish complete bytes to a new name, with an exclusive filesystem operation."""
    if os.name == "nt":
        staged.rename(target)
    else:
        os.link(staged, target)


def _checked_backup(path: Path, backup: Path, backup_ok: Callable[[Path], bool]) -> None:
    fd, temporary = tempfile.mkstemp(prefix=f".{backup.name}.", suffix=".tmp", dir=path.parent)
    staged = Path(temporary)
    try:
        with os.fdopen(fd, "wb") as destination, path.open("rb") as source:
            shutil.copyfileobj(source, destination)
            destination.flush()
            os.fsync(destination.fileno())
        if backup_ok(staged):
            os.replace(staged, backup)
    finally:
        staged.unlink(missing_ok=True)


def write_json(path: Path, data, keep_backup: bool = True, *,
               backup_ok: Callable[[Path], bool] | None = None) -> None:
    """With backup_ok, promote only a complete copy accepted by the caller's reader."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
            json.dump(data, f, ensure_ascii=False, indent=1)
            f.write("\n")
            f.flush()
            os.fsync(f.fileno())
        if keep_backup and path.exists():
            backup = path.with_name(path.name + ".bak")
            if backup_ok is None:
                shutil.copy2(path, backup)
            else:
                _checked_backup(path, backup, backup_ok)
        os.replace(tmp, path)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise


def read_json(path: Path) -> tuple[object, str | None]:
    """The data and, when the file could not be read and the backup was used instead, why."""
    path = Path(path)
    try:
        return json.loads(path.read_text(encoding="utf-8")), None
    except (OSError, ValueError) as error:
        backup = path.with_name(path.name + ".bak")
        if not backup.exists():
            raise
        data = json.loads(backup.read_text(encoding="utf-8"))
        return data, f"{path.name} could not be read ({type(error).__name__}: {error}); the previous save was opened"
