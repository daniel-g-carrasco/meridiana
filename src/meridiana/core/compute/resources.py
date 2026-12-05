"""Original entry points for the shared computation and memory services."""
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


def __getattr__(name):
    """Keep live state such as the active pool and cached memory readings in its owning module."""
    if hasattr(memory, name):
        return getattr(memory, name)
    return getattr(processes, name)
