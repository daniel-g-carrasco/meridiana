"""Original entry points for the shared computation and memory services."""
import os

from . import memory, processes
from .context import STOP as STOP
from .context import Cancelled
from .context import checkpoint as checkpoint
from .fingerprint import fingerprint as fingerprint

Stopped = Cancelled
_pool_initializer = None


def configure_pool(initializer):
    global _pool_initializer
    _pool_initializer = initializer


def pool(workers):
    return processes.pool(workers, initializer=_pool_initializer)


def warm(tasks=1 << 30, weight=1 << 30):
    return processes.warm(tasks, weight, initializer=_pool_initializer)


def map_shared(function, job, items, workers, *, stats=None):
    """`function(job, item)` for each of `items`, in their order: here when `workers` is 1, else in the pool kept for
    the computations (`processes.size_for`), whose processes each read `job` once from a file (R435: a file read by
    every worker costs less than a pickle sent to each through its pipe). `function` is a function of a module.
    Closing the iterator (a stop asked by the caller) cancels the items not started; the workers end the ones in
    hand. `stats`, a dict, gets the time and the size of the job's file added (`job_s`, `job_mb`).
    The one way of the divisible computations of the year: the electrical network, the reflected light."""
    if workers <= 1 or len(items) <= 1:
        for item in items:
            yield function(job, item)
        return
    import pickle
    import tempfile
    import time
    started = time.perf_counter()
    with tempfile.NamedTemporaryFile(prefix="meridiana-job-", suffix=".pkl", delete=False) as f:
        data = pickle.dumps(job, protocol=5)
        f.write(data)
        path = f.name
    if stats is not None:
        stats["job_s"] += time.perf_counter() - started
        stats["job_mb"] += len(data) / 1e6
    del data
    try:
        shared = pool(processes.size_for(min(workers, len(items)), _pool_initializer))
        yield from shared.map(_shared_call, [(path, function, item) for item in items])
    finally:
        try:
            os.unlink(path)
        except OSError:
            pass


_JOBS: dict = {}            # in a worker: the job of the file read last


def _shared_call(args):
    path, function, item = args
    job = _JOBS.get(path)
    if job is None:
        import pickle
        _JOBS.clear()
        with open(path, "rb") as f:
            job = _JOBS[path] = pickle.load(f)  # noqa: S301 - file created by this computation for its pool
    return function(job, item)


def __getattr__(name):
    """Keep live state such as the active pool and cached memory readings in its owning module."""
    if hasattr(memory, name):
        return getattr(memory, name)
    return getattr(processes, name)
