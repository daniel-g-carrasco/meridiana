"""The IFC engine with Meridiana's process policy."""

from meridiana.core.compute import resources
from meridiana_ifc import ifc_scan as _engine

__getattr__ = _engine.__getattribute__


def _choose_workers(tasks: int) -> int:
    return resources.workers_for(tasks, per_worker=600 << 20)


def _init_piece_worker(parent: int) -> None:
    resources.watch_parent(parent)
    resources.raise_priority()      # not inherited from the worker: the designer waits for the pieces


def scan(path, progress=None, workers: int | None = None, cancelled=None) -> _engine.Scan:
    return _engine.scan(path, progress, workers, cancelled, _choose_workers=_choose_workers,
                        _piece_initializer=_init_piece_worker)
