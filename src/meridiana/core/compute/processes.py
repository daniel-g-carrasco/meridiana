# SPDX-License-Identifier: GPL-3.0-or-later
"""The processes of the computations: how many a divisible computation may use now (the processors, and the memory
of the budget), a pool kept from one computation to the next, the processes this one starts ending with it whatever
way it ends (no orphans), a process that ends with its parent, and the priorities of a process and of a thread.

The names of the environment's variables and of the threads come from resources.setup()."""

from __future__ import annotations

import os
import sys

from . import memory as resources
from .procmem import MIB

WORKER_BYTES = 365 * MIB     # private memory of a computation worker in the reference measurement
MIN_WEIGHT = 2000            # the weight of a computation (pieces x their size) under which processes cost more


def cpu_count() -> int:
    try:
        return len(os.sched_getaffinity(0))
    except AttributeError:
        return os.cpu_count() or 1


def workers_for(tasks: int, weight: int = MIN_WEIGHT, per_worker: int = WORKER_BYTES) -> int:
    """How many processes a computation of `tasks` independent pieces may use now: one when the work is small
    (`weight` under MIN_WEIGHT: starting a process costs a second or two), else the processors less one for the
    window, no more than the memory allows (`per_worker` each, within the budget), no more than the pieces.
    <prefix>_WORKERS in the environment fixes it (0 or 1: no processes)."""
    forced = os.environ.get(resources.variable("WORKERS"))
    if forced:
        try:
            return max(1, min(int(forced), tasks))
        except ValueError:
            pass
    if tasks < 2 or weight < MIN_WEIGHT:
        return 1
    by_cpu = max(1, cpu_count() - 1)
    by_memory = max(1, resources.room() // per_worker)
    return int(max(1, min(by_cpu, by_memory, tasks)))


class _PoolChoice:
    """One shared choice per pool. Workers sleep until their parent broadcasts a change."""

    def __init__(self, context):
        self.condition = context.Condition()
        choice = resources.budget()
        self.values = context.RawArray("d", [0, resources.MODES.index(choice.mode), choice.share or 0.0])

    def bytes(self):
        return 0

    def trim(self):
        pass

    def memory_mode_changed(self, mode, share):
        with self.condition:
            self.values[:] = [self.values[0] + 1, resources.MODES.index(mode), share or 0.0]
            self.condition.notify_all()

    def follow(self):
        import threading
        with self.condition:
            generation, index, share = self.values[:]
        resources.apply_parent_mode(resources.MODES[int(index)], share or None)

        def listen():
            seen = generation
            while True:
                with self.condition:
                    while self.values[0] == seen:
                        self.condition.wait()
                    seen, index, share = self.values[:]
                resources.apply_parent_mode(resources.MODES[int(index)], share or None)

        threading.Thread(target=listen, name=resources.thread_name("pool-mode"), daemon=True).start()


_POOL = None
_POOL_LOW = False
_POOL_INIT = None
_LOW = False                    # the computation in hand is one in the background (`background`)


def pool(workers: int, initializer=None):
    """A pool of `workers` processes for the divisible computations, kept from one to the next (the processes
    import what they need once); made again when a different size, priority or initializer is asked or a worker
    died. `initializer`, a function of a module without arguments, runs once in every worker after it is tied to
    this process and set up as this one (resources.setup): the imports a piece of the computation needs. `warm`
    starts it ahead, while something else runs."""
    global _POOL, _POOL_LOW, _POOL_INIT
    from concurrent.futures import ProcessPoolExecutor
    if _POOL is not None and (_POOL._max_workers != workers or getattr(_POOL, "_broken", False)
                              or _POOL_LOW != _LOW or _POOL_INIT != initializer):
        _POOL.shutdown(wait=False, cancel_futures=True)
        _POOL = None
    if _POOL is None:
        # one thread of BLAS in each worker: with its own threads for every processor in every process, the
        # workers trod on one another (a computation of small arrays on 11 processes took 45 s against 61 in
        # one, before this; BLAS threads give such pieces nothing)
        for name in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
            os.environ.setdefault(name, "1")
        # spawned on every system, so that each worker is a child of this process (Linux' default, forkserver since
        # Python 3.14, made them children of a server that outlived its process: two trees of 12 orphans for an
        # hour and a half after a run of the tests); each worker watches this process and ends with it
        import atexit
        import multiprocessing
        context = multiprocessing.get_context("spawn")
        choice = None
        if os.environ.get(resources.variable("MEMORY_LIVE_MODE")) != "0":
            choice = resources.register(_PoolChoice(context))
        _POOL = ProcessPoolExecutor(workers, mp_context=context, initializer=_start_worker,
                                    initargs=(_LOW, os.getpid(), initializer, resources.setup_arguments(), choice))
        _POOL_LOW = _LOW
        _POOL_INIT = initializer
        if not _ATEXIT:
            atexit.register(shutdown)
            _ATEXIT.append(True)
    return _POOL


_ATEXIT: list = []


def size_for(workers: int, initializer=None) -> int:
    """The size of pool to ask for `workers` processes: the pool kept when it can serve them as it is (same priority
    and initializer, at least that many processes, no <prefix>_WORKERS fixing the number), else `workers`. A smaller
    computation (an array of 30 modules after one of 1109) does not make the pool again for fewer processes."""
    if (_POOL is not None and not getattr(_POOL, "_broken", False) and _POOL_LOW == _LOW
            and _POOL_INIT == initializer and not os.environ.get(resources.variable("WORKERS"))):
        return max(workers, _POOL._max_workers)
    return workers


def watch_parent(pid: int) -> bool:
    """This process ends (os._exit) as soon as process `pid` has ended, however it ended (a pool's worker, the
    process of a computation, when the window or the test that made them is killed or crashes): a thread that
    waits on the process (Windows: its handle; Linux: a pidfd; elsewhere: asking every second). Whether the watch
    started; a process already gone ends this one at once."""
    import threading

    def gone():
        os._exit(1)
    try:
        if sys.platform == "win32":
            import ctypes
            from ctypes import wintypes
            kernel = ctypes.WinDLL("kernel32", use_last_error=True)
            kernel.OpenProcess.restype = wintypes.HANDLE
            kernel.WaitForSingleObject.argtypes = (wintypes.HANDLE, wintypes.DWORD)
            handle = kernel.OpenProcess(0x00100000, False, int(pid))         # SYNCHRONIZE
            if not handle:
                gone()

            def wait():
                kernel.WaitForSingleObject(handle, 0xFFFFFFFF)
                gone()
        elif hasattr(os, "pidfd_open"):
            try:
                fd = os.pidfd_open(int(pid))
            except ProcessLookupError:
                gone()

            def wait():
                import select
                select.select([fd], [], [])
                gone()
        else:
            def wait():
                import time
                while True:
                    try:
                        os.kill(int(pid), 0)
                    except ProcessLookupError:
                        gone()
                    except PermissionError:
                        pass
                    time.sleep(1.0)
        threading.Thread(target=wait, name=resources.thread_name("watch-parent"), daemon=True).start()
        return True
    except (OSError, AttributeError, ValueError):
        return False


def background(low: bool, workers: int | None) -> callable:
    """The priority and the processes of one computation in a process kept for the session: one in the background
    lowers its own thread and makes its pool low and small (`workers`); the next one, in the foreground, gets a
    pool of its own size at normal priority. Returns what puts things back."""
    global _LOW
    name = resources.variable("WORKERS")
    saved = os.environ.get(name)
    _LOW = bool(low)
    if low:
        _lower_thread()
        if workers:
            os.environ[name] = str(max(1, int(workers)))

    def restore():
        global _LOW
        _LOW = False
        if saved is None:
            os.environ.pop(name, None)
        else:
            os.environ[name] = saved
    return restore


def _lower_thread() -> bool:
    """The calling thread below the others: Windows THREAD_PRIORITY_LOWEST (in a process of normal priority, as
    a process below normal), Linux nice 10 for this thread alone (a thread cannot be raised again without
    privileges: the thread of a computation in the background is a new one each time)."""
    try:
        if sys.platform == "win32":
            import ctypes
            kernel = ctypes.windll.kernel32
            return bool(kernel.SetThreadPriority(kernel.GetCurrentThread(), -2))
        import threading
        tid = threading.get_native_id()
        os.setpriority(os.PRIO_PROCESS, tid, min(19, os.getpriority(os.PRIO_PROCESS, tid) + 10))
        return True
    except (OSError, AttributeError):
        return False


def _start_worker(low: bool = False, creator: int | None = None, initializer=None, setup: tuple | None = None,
                  choice=None):
    """The start of a worker of the pool: set up as the process that made it, tied to it (it does not outlive it,
    whatever way that one ends), low when asked, then the program's `initializer`."""
    if setup is not None:
        resources.setup(*setup)
    _die_with_parent()
    resources.watch()
    if choice is not None:
        choice.follow()
    if creator:
        watch_parent(creator)
    if low:
        lower_priority()
    if initializer is not None:
        initializer()


def _ready():
    return True


def warm(tasks: int = 1 << 30, weight: int = 1 << 30, initializer=None) -> list:
    """Start the pool now (its workers import what they need) for a computation that comes later, so that it finds
    the processes ready."""
    workers = workers_for(tasks, weight)
    if workers > 1:
        p = pool(workers, initializer)
        return [p.submit(_ready) for _ in range(workers)]
    return []


def shutdown(*, wait: bool = False) -> None:
    global _POOL
    if _POOL is not None:
        _POOL.shutdown(wait=wait, cancel_futures=True)
        _POOL = None


def contain_children() -> bool:
    """The processes this process starts end with it, whatever way it ends (no orphans of the computation's pool).
    Windows: a job object that kills its processes when its last handle closes, with this process in it (its
    children enter it by themselves); Linux: this process dies with its parent (PR_SET_PDEATHSIG), and the pool's
    workers do the same with theirs (`_start_worker`). Whether it took."""
    global _JOB
    try:
        if sys.platform == "win32":
            import ctypes
            from ctypes import wintypes
            kernel = ctypes.WinDLL("kernel32", use_last_error=True)
            kernel.CreateJobObjectW.restype = wintypes.HANDLE
            kernel.GetCurrentProcess.restype = wintypes.HANDLE
            kernel.SetInformationJobObject.argtypes = (wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p, wintypes.DWORD)
            kernel.AssignProcessToJobObject.argtypes = (wintypes.HANDLE, wintypes.HANDLE)
            job = kernel.CreateJobObjectW(None, None)
            if not job:
                return False

            class Basic(ctypes.Structure):
                _fields_ = [("PerProcessUserTimeLimit", ctypes.c_int64), ("PerJobUserTimeLimit", ctypes.c_int64),
                            ("LimitFlags", wintypes.DWORD), ("MinimumWorkingSetSize", ctypes.c_size_t),
                            ("MaximumWorkingSetSize", ctypes.c_size_t), ("ActiveProcessLimit", wintypes.DWORD),
                            ("Affinity", ctypes.c_size_t), ("PriorityClass", wintypes.DWORD),
                            ("SchedulingClass", wintypes.DWORD)]

            class Counters(ctypes.Structure):
                _fields_ = [(name, ctypes.c_uint64) for name in ("r", "w", "o", "rb", "wb", "ob")]

            class Extended(ctypes.Structure):
                _fields_ = [("BasicLimitInformation", Basic), ("IoInfo", Counters),
                            ("ProcessMemoryLimit", ctypes.c_size_t), ("JobMemoryLimit", ctypes.c_size_t),
                            ("PeakProcessMemoryUsed", ctypes.c_size_t), ("PeakJobMemoryUsed", ctypes.c_size_t)]
            info = Extended()
            info.BasicLimitInformation.LimitFlags = 0x2000              # JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
            if not kernel.SetInformationJobObject(job, 9, ctypes.byref(info), ctypes.sizeof(info)):
                return False                                            # 9: JobObjectExtendedLimitInformation
            if not kernel.AssignProcessToJobObject(job, kernel.GetCurrentProcess()):
                return False
            _JOB = job                                                  # kept open until this process ends
            return True
        return _die_with_parent()
    except (OSError, AttributeError, ValueError):
        return False


_JOB = None


def _die_with_parent() -> bool:
    """Linux: SIGKILL to this process when its parent ends (prctl PR_SET_PDEATHSIG); False elsewhere."""
    if not sys.platform.startswith("linux"):
        return False
    import ctypes
    import signal
    libc = ctypes.CDLL(None, use_errno=True)
    parent = os.getppid()
    if libc.prctl(1, int(signal.SIGKILL), 0, 0, 0) != 0:
        return False
    if os.getppid() != parent:             # the parent had already gone before the call
        os._exit(1)
    return True


def _set_priority_class(flag: int) -> bool:
    """The priority class of this process on Windows, with the types of a 64-bit handle (without them
    SetPriorityClass fails and says False). Whether it took."""
    import ctypes
    from ctypes import wintypes
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel.GetCurrentProcess.restype = wintypes.HANDLE
    kernel.SetPriorityClass.argtypes = (wintypes.HANDLE, wintypes.DWORD)
    return bool(kernel.SetPriorityClass(kernel.GetCurrentProcess(), flag))


def raise_priority() -> bool:
    """This process a little above the others (the reading of a large file, which the user waits for, shared the
    processors with a computation in the background and took twice as long): Windows ABOVE_NORMAL_PRIORITY_CLASS,
    which the processes it starts do NOT inherit (each one asks for itself). Elsewhere nothing (a raise needs the
    system's leave). Whether it took."""
    try:
        if sys.platform == "win32":
            return _set_priority_class(0x00008000)
    except (OSError, AttributeError):
        pass
    return False


def lower_priority() -> bool:
    """This process, and the processes it starts after, below the others (a computation in the background leaves
    the window and the other programs fluid): Windows BELOW_NORMAL_PRIORITY_CLASS, inherited by the children; nice
    10 elsewhere. Whether it took (without the types of the handle, on Windows it never did)."""
    try:
        if sys.platform == "win32":
            return _set_priority_class(0x00004000)
        os.nice(10)
        return True
    except (OSError, AttributeError):
        return False
