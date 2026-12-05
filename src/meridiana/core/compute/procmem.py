# SPDX-License-Identifier: GPL-3.0-or-later
"""What the machine says, without psutil: the memory of a process and of its descendants (what a window watches
while a worker reads a large file: the worker is stopped before it takes the PC's memory), the memory of the
machine and how much of it is available, whether the system says it is short of memory, and whether the machine
runs on its battery. Windows through kernel32, Linux through /proc and /sys; None (or False) where neither works.

On Windows the python.exe of a virtual environment is a launcher: the interpreter is its child, and the launcher
holds 4 MB whatever the child does. `tree` adds the memory of the descendants: the window watches the worker that
way. Killing the launcher ends the child too (it puts it in a job that dies with it)."""

from __future__ import annotations

import os
import sys
from contextlib import contextmanager
from functools import lru_cache

GIB = 1 << 30
MIB = 1 << 20


def _windows_counters(pid: int | None):
    import ctypes
    from ctypes import wintypes

    class Counters(ctypes.Structure):
        _fields_ = [("cb", wintypes.DWORD), ("PageFaultCount", wintypes.DWORD),
                    ("PeakWorkingSetSize", ctypes.c_size_t), ("WorkingSetSize", ctypes.c_size_t),
                    ("QuotaPeakPagedPoolUsage", ctypes.c_size_t), ("QuotaPagedPoolUsage", ctypes.c_size_t),
                    ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t), ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
                    ("PagefileUsage", ctypes.c_size_t), ("PeakPagefileUsage", ctypes.c_size_t),
                    ("PrivateUsage", ctypes.c_size_t)]
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel.OpenProcess.restype = wintypes.HANDLE
    kernel.OpenProcess.argtypes = (wintypes.DWORD, wintypes.BOOL, wintypes.DWORD)
    kernel.GetCurrentProcess.restype = wintypes.HANDLE
    kernel.K32GetProcessMemoryInfo.argtypes = (wintypes.HANDLE, ctypes.POINTER(Counters), wintypes.DWORD)
    kernel.CloseHandle.argtypes = (wintypes.HANDLE,)
    own = pid is None or pid == os.getpid()
    handle = kernel.GetCurrentProcess() if own else kernel.OpenProcess(0x1000 | 0x0010, False, pid)
    if not handle:
        return None
    try:
        c = Counters()
        c.cb = ctypes.sizeof(Counters)
        if not kernel.K32GetProcessMemoryInfo(handle, ctypes.byref(c), c.cb):
            return None
        return c
    finally:
        if not own:
            kernel.CloseHandle(handle)


def _linux_status(pid: int | None, key: str) -> int | None:
    try:
        with open(f"/proc/{pid or 'self'}/status", encoding="ascii") as fh:
            for line in fh:
                if line.startswith(key + ":"):
                    return int(line.split()[1]) * 1024
    except (OSError, ValueError, IndexError):
        return None
    return None


def children(pid: int) -> list[int]:
    """The processes started by `pid` and by those, at any depth (Windows: a snapshot of the processes; Linux: /proc)."""
    parents: dict = {}
    if sys.platform == "win32":
        import ctypes
        from ctypes import wintypes

        class Entry(ctypes.Structure):
            _fields_ = [("dwSize", wintypes.DWORD), ("cntUsage", wintypes.DWORD), ("th32ProcessID", wintypes.DWORD),
                        ("th32DefaultHeapID", ctypes.c_size_t), ("th32ModuleID", wintypes.DWORD),
                        ("cntThreads", wintypes.DWORD), ("th32ParentProcessID", wintypes.DWORD),
                        ("pcPriClassBase", ctypes.c_long), ("dwFlags", wintypes.DWORD),
                        ("szExeFile", ctypes.c_wchar * 260)]
        kernel = ctypes.WinDLL("kernel32", use_last_error=True)
        kernel.CreateToolhelp32Snapshot.restype = wintypes.HANDLE
        kernel.CreateToolhelp32Snapshot.argtypes = (wintypes.DWORD, wintypes.DWORD)
        kernel.Process32FirstW.argtypes = (wintypes.HANDLE, ctypes.POINTER(Entry))
        kernel.Process32NextW.argtypes = (wintypes.HANDLE, ctypes.POINTER(Entry))
        kernel.CloseHandle.argtypes = (wintypes.HANDLE,)
        snap = kernel.CreateToolhelp32Snapshot(0x2, 0)          # TH32CS_SNAPPROCESS
        if not snap or snap == wintypes.HANDLE(-1).value:
            return []
        try:
            e = Entry()
            e.dwSize = ctypes.sizeof(Entry)
            ok = kernel.Process32FirstW(snap, ctypes.byref(e))
            while ok:
                parents.setdefault(int(e.th32ParentProcessID), []).append(int(e.th32ProcessID))
                ok = kernel.Process32NextW(snap, ctypes.byref(e))
        finally:
            kernel.CloseHandle(snap)
    else:
        try:
            names = [n for n in os.listdir("/proc") if n.isdigit()]
        except OSError:
            return []
        for n in names:
            try:
                with open(f"/proc/{n}/stat", encoding="ascii", errors="replace") as fh:
                    ppid = int(fh.read().rsplit(")", 1)[1].split()[1])
            except (OSError, ValueError, IndexError):
                continue
            parents.setdefault(ppid, []).append(int(n))
    out, todo = [], [pid]
    while todo:
        for c in parents.get(todo.pop(), []):
            if c not in out and c != pid:
                out.append(c)
                todo.append(c)
    return out


def rss(pid: int | None = None, tree: bool = False) -> int | None:
    """The bytes a process holds in memory now (its working set), with its descendants' when `tree`; None when it
    cannot be read."""
    if sys.platform == "win32":
        c = _windows_counters(pid)
        own = int(c.WorkingSetSize) if c is not None else None
    else:
        own = _linux_status(pid, "VmRSS")
    if not tree or pid is None or own is None:
        return own
    return own + sum(rss(c) or 0 for c in children(pid))


def _private(pid: int | None) -> int | None:
    if sys.platform == "win32":
        counters = _windows_counters(pid)
        return int(counters.PrivateUsage) if counters is not None else None
    try:
        with open(f"/proc/{pid or 'self'}/smaps_rollup", encoding="ascii") as stream:
            return sum(int(line.split()[1]) * 1024 for line in stream
                       if line.startswith(("Private_Clean:", "Private_Dirty:", "Private_Hugetlb:")))
    except (OSError, ValueError, IndexError):
        return _linux_status(pid, "VmRSS")


def private(pid: int | None = None, tree: bool = False) -> int | None:
    """Private memory of an idle worker and, when requested, its own helper processes."""
    root = os.getpid() if pid is None else pid
    own = _private(root)
    if not tree or own is None:
        return own
    return own + sum(_private(child) or 0 for child in children(root))


def peak(pid: int | None = None) -> int | None:
    """The most bytes a process has held in memory (its peak working set), None when it cannot be read."""
    if sys.platform == "win32":
        c = _windows_counters(pid)
        return int(c.PeakWorkingSetSize) if c is not None else None
    return _linux_status(pid, "VmHWM")


def _available(physical: int, commitment: int, margin: int | None):
    return physical if margin is None else min(physical, max(0, commitment - margin))


def _windows_memory(commit_margin: int | None) -> tuple[int, int] | None:
    """(total, available) from Windows' MEMORYSTATUSEX (GlobalMemoryStatusEx): the one place that reads it."""
    import ctypes
    from ctypes import wintypes

    class Status(ctypes.Structure):
        _fields_ = [("dwLength", wintypes.DWORD), ("dwMemoryLoad", wintypes.DWORD),
                    ("ullTotalPhys", ctypes.c_uint64), ("ullAvailPhys", ctypes.c_uint64),
                    ("ullTotalPageFile", ctypes.c_uint64), ("ullAvailPageFile", ctypes.c_uint64),
                    ("ullTotalVirtual", ctypes.c_uint64), ("ullAvailVirtual", ctypes.c_uint64),
                    ("ullAvailExtendedVirtual", ctypes.c_uint64)]
    status = Status()
    status.dwLength = ctypes.sizeof(Status)
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    if not kernel.GlobalMemoryStatusEx(ctypes.byref(status)):
        return None
    return int(status.ullTotalPhys), _available(status.ullAvailPhys, status.ullAvailPageFile, commit_margin)


def system_memory(commit_margin: int | None = None) -> tuple[int, int] | None:
    """(total, available) in bytes, or None where it cannot be read."""
    if sys.platform == "win32":
        return _windows_memory(commit_margin)
    try:
        values = {}
        with open("/proc/meminfo", encoding="ascii") as f:
            for line in f:
                name, _sep, rest = line.partition(":")
                values[name] = int(rest.split()[0]) * 1024
        return values["MemTotal"], values.get("MemAvailable", values.get("MemFree", 0))
    except (OSError, KeyError, ValueError, IndexError):
        return None


def physical() -> int | None:
    """The PC's memory in bytes, None when it cannot be read."""
    memory = system_memory()
    return memory[0] if memory else None


def limit(share: float = 0.5, most: int = 8 * GIB) -> int:
    """What a worker may take before it is stopped: half the PC's memory, 8 GiB at most (4 GiB when it cannot be
    read)."""
    total = physical()
    return min(most, int(total * share)) if total else 4 * GIB


_low_memory_handle = None


def _windows_low_handle(kernel, wintypes):
    global _low_memory_handle
    if _low_memory_handle is None:
        kernel.CreateMemoryResourceNotification.restype = wintypes.HANDLE
        _low_memory_handle = kernel.CreateMemoryResourceNotification(0)
    return _low_memory_handle


@lru_cache(maxsize=1)
def _malloc_trim():
    if not sys.platform.startswith("linux"):
        return None
    import ctypes
    function = getattr(ctypes.CDLL(None), "malloc_trim", None)
    if function is not None:
        function.argtypes = (ctypes.c_size_t,)
        function.restype = ctypes.c_int
    return function


def can_trim_heap():
    return _malloc_trim() is not None


def trim_heap():
    function = _malloc_trim()
    return bool(function and function(0))


@lru_cache(maxsize=1)
def release_fd():
    """A process-lifetime eventfd lets document close wake the same guard as kernel pressure."""
    if hasattr(os, "eventfd"):
        try:
            return os.eventfd(0, os.EFD_CLOEXEC | os.EFD_NONBLOCK)
        except OSError:
            pass
    return None


@contextmanager
def pressure_wait():
    """Yield a blocking wait(seconds) for an early pressure signal, or None when unsupported."""
    if sys.platform == "win32":
        import ctypes
        from ctypes import wintypes
        kernel = ctypes.WinDLL("kernel32", use_last_error=True)
        handle = _windows_low_handle(kernel, wintypes)
        if handle:
            kernel.WaitForSingleObject.argtypes = (wintypes.HANDLE, wintypes.DWORD)
            yield lambda seconds: kernel.WaitForSingleObject(handle, int(1000 * seconds)) == 0
            return
    elif sys.platform.startswith("linux"):
        import select
        fd = None
        poll = select.poll()
        wake = release_fd()
        if wake is not None:
            poll.register(wake, select.POLLIN)
        try:
            fd = os.open("/proc/pressure/memory", os.O_RDWR | os.O_NONBLOCK)
            os.write(fd, b"some 150000 2000000\x00")
            poll.register(fd, select.POLLPRI)
        except OSError:
            if fd is not None:
                os.close(fd)
                fd = None
        if fd is not None or wake is not None:
            def wait(seconds):
                pressure = False
                for source, flags in poll.poll(int(seconds * 1000)):
                    if source == wake:
                        os.eventfd_read(wake)
                    elif flags & select.POLLPRI:
                        pressure = True
                return pressure
            try:
                yield wait
            finally:
                if fd is not None:
                    os.close(fd)
            return
    yield None


def memory_is_short() -> bool:
    """Whether the system says it is short of memory: Windows' low-memory resource notification, Linux' memory
    pressure (`some avg10` above 10 % in /proc/pressure/memory: a tenth of the last ten seconds spent waiting for
    memory). False where neither can be read."""
    if sys.platform == "win32":
        try:
            import ctypes
            from ctypes import wintypes
            kernel = ctypes.WinDLL("kernel32", use_last_error=True)
            handle = _windows_low_handle(kernel, wintypes)
            if not handle:
                return False
            state = wintypes.BOOL()
            kernel.QueryMemoryResourceNotification.argtypes = (wintypes.HANDLE, ctypes.POINTER(wintypes.BOOL))
            if not kernel.QueryMemoryResourceNotification(handle, ctypes.byref(state)):
                return False
            return bool(state.value)
        except (OSError, AttributeError):
            return False
    try:
        with open("/proc/pressure/memory", encoding="ascii") as f:
            for line in f:
                if line.startswith("some"):
                    fields = dict(part.split("=") for part in line.split()[1:])
                    return float(fields.get("avg10", 0)) > 10
    except (OSError, ValueError):
        pass
    return False


def on_battery() -> bool:
    """Whether the machine runs on its battery now: Windows GetSystemPowerStatus, Linux /sys/class/power_supply;
    False when it cannot be told (a desktop)."""
    if sys.platform == "win32":
        import ctypes

        class Status(ctypes.Structure):
            _fields_ = [("ac", ctypes.c_ubyte), ("flag", ctypes.c_ubyte), ("percent", ctypes.c_ubyte),
                        ("saver", ctypes.c_ubyte), ("life", ctypes.c_ulong), ("full", ctypes.c_ulong)]
        status = Status()
        try:
            if not ctypes.windll.kernel32.GetSystemPowerStatus(ctypes.byref(status)):
                return False
        except (OSError, AttributeError):
            return False
        return status.ac == 0                       # 0 offline, 1 online, 255 unknown
    from pathlib import Path
    supplies = Path("/sys/class/power_supply")
    try:
        mains = [p for p in supplies.iterdir() if (p / "type").read_text().strip() == "Mains"]
        return bool(mains) and not any((p / "online").read_text().strip() == "1" for p in mains)
    except OSError:
        return False
