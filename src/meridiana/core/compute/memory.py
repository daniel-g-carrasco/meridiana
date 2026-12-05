# SPDX-License-Identifier: GPL-3.0-or-later
"""What the machine can give the program right now: a budget in bytes for what it keeps in memory to save time,
which follows the machine («if I have 32 GB and no other process, I want to use the rest; with other processes it
shrinks; with 8 GB, what there is»), the caches that keep within it, one place that makes them all give memory back
when it gets short, and whether something may be prepared ahead.

procmem reads the machine (memory, pressure and battery). The watch samples memory on kernel events and on
a timer. A `Budget` applies the user's choice (Impostazioni > Prestazioni: «save», «auto», «all»; or a
fixed share for the trials) and answers with today's numbers.

The module knows no program: setup() is told, once in every process of the program, what the names of its
environment's variables start with and what each kind of cache may take of the budget (the program's
app/performance.py)."""

from __future__ import annotations

import os
import threading
import weakref
from contextlib import contextmanager, nullcontext
from dataclasses import dataclass, replace

from . import procmem
from .procmem import GIB, MIB, memory_is_short, on_battery

RESERVE = 2 * GIB            # left to the system and the other programs whatever the machine

MODES = ("save", "auto", "all")      # Impostazioni > Prestazioni: «Risparmia», «Automatico», «Usa tutto»
SAVE_SHARE = 0.15                   # «save»: at most this share of the machine, whatever is free
ALL_RESERVE = 1 * GIB               # «all»: what is left to the system
PRELOAD_MIN = 3 * GIB // 2          # under this budget nothing is prepared ahead: a PC short of memory

# what each kind of cache may take of the budget, and with «all»; the old names of a kind still asked for by name:
# the program's, given to setup()
CACHE_SHARES: dict = {}
CACHE_SHARES_ALL: dict = {}
KINDS: dict = {}
DEFAULT_SHARE = 0.1                 # a kind the table does not name

_MODE_OVERRIDES = {}
_WRITTEN_MODES = {}
_PREFIX = "APP"                     # what the names of the environment's variables start with: setup()


def setup(prefix: str, shares: dict, shares_all: dict | None = None, kinds: dict | None = None) -> None:
    """At the start of every process of the program (the window and the processes it starts): `prefix`, what the
    names of its environment's variables start with (<prefix>_MEMORY_MODE, <prefix>_PRELOAD...; the app's
    ENV_PREFIX), and its table: `shares`, what each kind of cache may take of the budget, `shares_all` the same with
    «all» (`shares` when not given), `kinds` the old names of a kind still asked for by name. A process started by
    the program takes the user's choice from the environment (<prefix>_MEMORY_MODE, set by configure)."""
    global _PREFIX, _MODE, _SNAPSHOT, CACHE_SHARES, CACHE_SHARES_ALL, KINDS
    _SNAPSHOT = None
    _PREFIX = prefix
    CACHE_SHARES = dict(shares)
    CACHE_SHARES_ALL = dict(shares if shares_all is None else shares_all)
    KINDS = dict(kinds or {})
    inherited = os.environ.get(variable("MEMORY_MODE"))
    if prefix not in _MODE_OVERRIDES:
        _MODE_OVERRIDES[prefix] = inherited if inherited in MODES and inherited != _WRITTEN_MODES.get(prefix) else None
    if inherited in MODES:
        _MODE = inherited


def setup_arguments() -> tuple:
    """What setup() was given, for a process this one starts to be set up the same (the pool's workers)."""
    return _PREFIX, dict(CACHE_SHARES), dict(CACHE_SHARES_ALL), dict(KINDS)


def variable(name: str) -> str:
    """The name of one of this module's variables of the environment: "<prefix>_<name>"."""
    return f"{_PREFIX}_{name}"


def thread_name(what: str) -> str:
    """The name of one of these modules' threads: the prefix as a slug, then `what` ("my-app-memory-watch")."""
    return f"{_PREFIX.lower().replace('_', '-')}-{what}"


@dataclass(frozen=True)
class _Memory:
    physical: tuple[int, int] | None
    kept: int
    short: bool


_SNAPSHOT: _Memory | None = None


def system_memory():
    """Available RAM usable by new allocations, keeping 256 MiB of commit headroom on Windows."""
    margin = None if os.environ.get(variable("MEMORY_COMMIT")) == "0" else 256 * MIB
    return procmem.system_memory(commit_margin=margin)


def _read_memory():
    fake = os.environ.get(variable("MEMORY_FAKE"))
    if fake:
        total, available = (int(value) * MIB for value in fake.split(","))
        if not 0 <= available <= total or total <= 0:
            raise ValueError("MEMORY_FAKE expects total,available in MiB")
        return _Memory((total, available), held(), False)
    return _Memory(system_memory(), held(), memory_is_short())


def _memory():
    if _WATCH and _SNAPSHOT is not None and os.environ.get(variable("MEMORY_SNAPSHOT")) != "0":
        return _SNAPSHOT
    return _read_memory()


class Budget:
    """The memory the program may spend on what it keeps to save time, after the user's choice (`mode`):
    «save», at most SAVE_SHARE of the machine and nothing prepared ahead; «auto», what is available now less a
    reserve for the system (RESERVE); «all», the same with ALL_RESERVE only. `share` (<prefix>_MEMORY_SHARE, the
    trials) fixes a share of the machine instead. `bytes()` is asked again whenever a cache decides: it follows the
    machine, and drops to a quarter while the system says it is short of memory.

    What the caches of this process hold (`held()`) counts as available: it is this budget's already. Read on the
    available memory alone, the budget shrank by what the caches took, down to S/(1+S) of the free memory (S the
    sum of the shares)."""

    def __init__(self, share: float | None = None, mode: str = "auto"):
        self.share = share
        self.mode = mode if mode in MODES else "auto"

    def bytes(self) -> int:
        return self._bytes(_memory())

    def _bytes(self, sample) -> int:
        allowed = self._machine_budget(sample)
        return min(allowed, _CEILING) if _CEILING is not None else allowed

    def _machine_budget(self, sample) -> int:
        memory = sample.physical
        if memory is None:
            return 1 * GIB
        total, available = memory
        free = min(total, available + sample.kept)
        if self.share is not None:
            allowed = int(total * max(0.05, min(0.9, self.share)))
        elif self.mode == "all":
            allowed = max(512 * MIB, free - ALL_RESERVE)
        else:
            allowed = max(512 * MIB, free - RESERVE)
            if self.mode == "save":
                allowed = min(allowed, max(256 * MIB, int(total * SAVE_SHARE)))
        if sample.short:
            allowed //= 4
        return allowed


_SHARE: float | None = None
_MODE = "auto"
_CEILING: int | None = None


def ceiling(quota: int | None) -> None:
    """Set the current job's process quota in bytes. Zero or None removes the ceiling."""
    global _CEILING
    _CEILING = int(quota) if quota else None


def configure(mode: str | float | None = "auto") -> None:
    """The user's choice (Impostazioni > Prestazioni): «save», «auto» or «all». <prefix>_MEMORY_MODE at launch takes precedence.
    The chosen mode reaches existing workers over their pipe and new processes through the environment.
    <prefix>_MEMORY_SHARE fixes a share of the machine (the trials). A number (an old setting that was a share) is
    taken as the trials' share."""
    share = None
    if isinstance(mode, (int, float)) and not isinstance(mode, bool):
        share, mode = (float(mode) or None), "auto"
    forced = os.environ.get(variable("MEMORY_SHARE"))
    if forced:
        try:
            share = float(forced) or None
        except ValueError:
            pass
    _set_choice(_MODE_OVERRIDES.get(_PREFIX) or os.environ.get(variable("MEMORY_MODE_FORCED")) or mode, share)


def _set_choice(mode, share):
    global _MODE, _SHARE
    previous = (_MODE, _SHARE)
    _SHARE = share
    _MODE = mode if mode in MODES else "auto"
    os.environ[variable("MEMORY_MODE")] = _MODE
    _WRITTEN_MODES[_PREFIX] = _MODE
    if (_MODE, _SHARE) != previous and os.environ.get(variable("MEMORY_LIVE_MODE")) != "0":
        for item in registered():
            apply = getattr(item, "memory_mode_changed", None)
            if apply is not None:
                apply(_MODE, _SHARE)


def apply_parent_mode(mode, share):
    """Apply a change received through the private worker pipe, including a fixed trial share."""
    _set_choice(mode, share)
    give_back()


def mode() -> str:
    return _MODE


def budget() -> Budget:
    return Budget(_SHARE, _MODE)


def room() -> int:
    """Bytes for new work, after the reserve and memory already retained by the program."""
    sample = _memory()
    allowed = budget()._bytes(sample)
    if sample.physical is None or os.environ.get(variable("MEMORY_ROOM")) == "0":
        return allowed
    _, available = sample.physical
    reserve = ALL_RESERVE if _MODE == "all" else RESERVE
    return max(0, min(allowed - sample.kept, available - reserve))


def cache_limit(kind: str) -> int:
    """The cache's share, with a 32 MiB floor within the process budget."""
    return _share(kind, budget().bytes())


def _share(kind, available):
    shares = CACHE_SHARES_ALL if _MODE == "all" else CACHE_SHARES
    share = shares.get(KINDS.get(kind, kind), DEFAULT_SHARE)
    return min(available, max(32 * MIB, int(available * share)))


_LOANS = threading.RLock()


def cache(kind, size_of, *, post=None):
    """A cost-aware cache that can borrow unused space from the other kinds."""
    return Cache(lambda: cache_limit(kind), size_of, kind=KINDS.get(kind, kind), post=post)


def kept(kind, size_of, most=None, *, post=None):
    """An ordered cache that shares the process budget with other named caches."""
    return Kept(lambda: cache_limit(kind), size_of, most, kind=KINDS.get(kind, kind), post=post)


@contextmanager
def _admission(owner, key, size):
    if owner.kind is None:
        yield owner.limit()
        return
    with _LOANS:
        total = budget().bytes()
        own = owner.bytes()
        objects = registered()
        peers = [item for item in objects if getattr(item, "kind", None) == owner.kind and item is not owner]
        guaranteed = max(0, _share(owner.kind, total) - sum(item.bytes() for item in peers))
        if os.environ.get(variable("MEMORY_LOANS")) == "0":
            yield guaranteed
            return
        available = total - sum(item.bytes() for item in objects if item is not owner)
        desired = min(guaranteed, own + size - owner._entry_size(key))
        if desired > available and size <= total:
            groups = {}
            for item in objects:
                kind = getattr(item, "kind", None)
                if kind is not None and kind != owner.kind:
                    groups.setdefault(kind, []).append(item)
            for kind, members in groups.items():
                excess = sum(item.bytes() for item in members) - _share(kind, total)
                for donor in members:
                    request = min(desired - available, excess)
                    if request <= 0:
                        break
                    before = donor.bytes()
                    donor.trim_to(max(0, before - request))
                    freed = before - donor.bytes()
                    available += freed
                    excess -= freed
                if available >= desired:
                    break
        yield max(0, available)


def preload() -> bool:
    """Whether what the user will likely ask next may be prepared ahead, in background: not with «save», not under
    PRELOAD_MIN of budget, not while the system is short of memory, not on battery unless «all» was chosen.
    <prefix>_PRELOAD=0 or 1 in the environment decides (the trials)."""
    forced = os.environ.get(variable("PRELOAD"))
    if forced in ("0", "1"):
        return forced == "1"
    if _MODE == "save":
        return False
    if _MODE != "all" and on_battery():
        return False
    return budget().bytes() >= PRELOAD_MIN


def in_use() -> dict:
    """What the program holds in memory now: this process (`window`) and the processes it started (`helpers`), the
    machine's total and available memory and today's budget, in bytes; 0 where they cannot be read. Also the mode
    and what the registered caches hold (`kept`)."""
    own = procmem.rss() or 0
    pid = os.getpid()
    helpers = sum(procmem.rss(c) or 0 for c in procmem.children(pid))
    total, available = system_memory() or (0, 0)
    return {"window": own, "helpers": helpers, "total": total, "available": available, "budget": budget().bytes(),
            "mode": _MODE, "kept": held()}


# Every cache of the process is registered here, so the budget counts what they hold (Budget.bytes) and one place
# makes them all give memory back when it gets short (give_back), not only at their next entry. `watch` looks at the
# machine every few seconds in a thread of its own: the window's thread never waits for it.
_CACHES: dict = {}                      # id -> weak reference of every Cache and Kept alive in this process
GIVE_BACK_EVERY = 3.0                   # seconds between two looks at the machine
SHRINK = 0.85                           # the budget under this share of the highest seen since the last giving back
_LOOK = {"budget": None, "short": False}


def register(cache):
    """`cache` (anything with bytes() and trim()) counted in the budget and asked to give back; returns it."""
    key = id(cache)
    _CACHES[key] = weakref.ref(cache, lambda _ref: _CACHES.pop(key, None))
    return cache


def registered() -> list:
    """The registered caches alive now (by identity: two empty Kept are equal dicts, not the same cache)."""
    return [c for c in (ref() for ref in list(_CACHES.values())) if c is not None]


def held() -> int:
    """The bytes the registered caches of this process hold now."""
    return sum(c.bytes() for c in registered())


def look(pressure: bool = False) -> bool:
    """One look at the machine: whether the caches must give memory back now, because the system has just said it is
    short of memory or the budget fell under SHRINK of the highest seen since the last time they gave back (another
    program took memory, or the user chose to spare it). A budget that grows only raises the mark."""
    global _SNAPSHOT
    sample = _read_memory()
    if pressure and not sample.short:
        sample = replace(sample, short=True)
    _SNAPSHOT = sample
    short = sample.short
    now = budget()._bytes(sample)
    mark = _LOOK["budget"]
    give = (short and not _LOOK["short"]) or (mark is not None and now < mark * SHRINK)
    _LOOK["short"] = short
    if give or mark is None or now > mark:
        _LOOK["budget"] = now
    return give


def give_back() -> int:
    """Every registered cache down to its limit of now (the most costly to make again stay); the bytes given back."""
    objects = registered()
    before = sum(cache.bytes() for cache in objects)
    for cache in objects:
        if getattr(cache, "kind", None) is None:
            cache.trim()
    with _LOANS:
        total = budget().bytes()
        by_kind = {}
        for cache in objects:
            kind = getattr(cache, "kind", None)
            if kind is not None:
                by_kind[kind] = by_kind.get(kind, 0) + cache.bytes()
        for cache in objects:
            kind = getattr(cache, "kind", None)
            if kind is not None and by_kind[kind]:
                target = _share(kind, total) * cache.bytes() // by_kind[kind]
                cache.trim_to(target)
    freed = before - sum(cache.bytes() for cache in objects)
    if freed > 0:
        release_unused()
    return freed


_WATCH: list = []
_WATCH_LOCK = threading.Lock()
_RELEASE = threading.Event()


def release_unused():
    """Return free allocator pages after document or window close, on the memory guard thread."""
    if (os.environ.get(variable("MEMORY_HEAP_TRIM")) == "0"
            or os.environ.get(variable("MEMORY_WATCH")) == "0" or not procmem.can_trim_heap()):
        return
    _RELEASE.set()
    watch()
    fd = procmem.release_fd()
    if fd is not None:
        try:
            os.eventfd_write(fd, 1)
        except BlockingIOError:
            pass


def watch(every: float = GIVE_BACK_EVERY, complain=None) -> bool:
    """A thread of this process that looks at the machine every `every` seconds and makes the caches give back when
    it is short (`look`, `give_back`); once per process. Whether it started now. What goes wrong is said through
    `complain(what, error)` and the watch goes on. <prefix>_MEMORY_WATCH=0 keeps it off (the tests: a watch that
    trimmed their caches while they count them)."""
    with _WATCH_LOCK:
        if _WATCH or os.environ.get(variable("MEMORY_WATCH")) == "0":
            return False
        stop = threading.Event()
        _WATCH.append(stop)

    def run():
        events = os.environ.get(variable("MEMORY_EVENTS")) != "0"
        with procmem.pressure_wait() if events else nullcontext(None) as wait_pressure:
            pressure = False
            while not stop.is_set():
                try:
                    if look(pressure):
                        give_back()
                    if _RELEASE.is_set():
                        _RELEASE.clear()
                        procmem.trim_heap()
                except Exception as error:      # noqa: BLE001  report and try again on the next sample
                    if complain is not None:
                        complain("the memory's watch", error)
                interval = every * 5 if events and not held() and not pressure else every
                # A Windows notification stays signalled while memory is low. Rearm after a normal interval.
                if wait_pressure is None or pressure:
                    stop.wait(interval)
                    pressure = False
                else:
                    pressure = wait_pressure(interval)
    thread = threading.Thread(target=run, name=thread_name("memory-watch"), daemon=True)
    thread.start()
    return True


class _Retention:
    def _bind(self, kind, post):
        self.kind = kind
        self._post = post
        self._owner = threading.get_ident()
        self._pending = None

    def trim(self):
        self.trim_to(self.limit())

    def trim_to(self, limit):
        """Queue one trim for thread-affine values. Only count bytes after the owner released them."""
        with self._lock:
            if self._post is None or threading.get_ident() == self._owner:
                self._trim(limit)
                return
            if self._pending is not None:
                self._pending = min(self._pending, limit)
                return
            self._pending = limit
        try:
            self._post(self._trim_pending)
        except Exception:
            with self._lock:
                self._pending = None
            raise

    def _trim_pending(self):
        with self._lock:
            target, self._pending = self._pending, None
            if target is None:
                return
            before = self.bytes()
            self._trim(target)
            freed = self.bytes() < before
        if freed:
            release_unused()


class Cache(_Retention):
    """A cache with a limit in bytes read again at each entry (`limit`, a function: the budget follows the machine)
    and an eviction that weighs how recently an entry was used against what it cost to make: when room is needed,
    the entry with the lowest `(cost / bytes) x 0.5 ^ (uses since its last use / HALF_LIFE)` goes first, so a result that
    took a minute survives many cheap ones used after it. `size_of(value)` gives an entry's bytes, `cost` the
    seconds it took. Thread-safe. Registered: the budget counts what it holds, `give_back` trims it."""

    HALF_LIFE = 8

    def __init__(self, limit, size_of, *, kind=None, post=None):
        self.limit, self.size_of = limit, size_of
        self._bind(kind, post)
        self._entries: dict = {}            # key -> [value, bytes, cost, last use]
        self._bytes = 0                     # the sum of the entries' bytes, kept as they come and go
        self._clock = 0
        self._lock = _LOANS if kind is not None else threading.Lock()
        self.hits = self.misses = 0         # what was found and what was not, since the process started
        self.pinned = set()                 # keys that leave last (what is on show)
        register(self)

    def get(self, key, default=None):
        with self._lock:
            entry = self._entries.get(key)
            if entry is None:
                self.misses += 1
                return default
            self.hits += 1
            self._clock += 1
            entry[3] = self._clock
            return entry[0]

    def put(self, key, value, cost: float = 1.0) -> bool:
        """Keeps `value` if it fits the limit alone; False when it does not."""
        size = self.size_of(value)
        with _admission(self, key, size) as limit, self._lock:
            if size > limit:
                return False
            self._clock += 1
            old = self._entries.get(key)
            if old is not None:
                self._bytes -= old[1]
            self._entries[key] = [value, size, max(cost, 1e-3), self._clock]
            self._bytes += size
            self._trim(limit)
        return True

    def _entry_size(self, key):
        entry = self._entries.get(key)
        return entry[1] if entry is not None else 0

    def _trim(self, limit: int) -> None:
        """Out first the unpinned entries of lowest worth (cost halved every HALF_LIFE uses since the last), then the
        pinned ones; the last entry stays. One sort, whatever is let go."""
        if self._bytes <= limit:
            return
        pinned, clock, half = self.pinned, self._clock, self.HALF_LIFE
        per_byte = os.environ.get(variable("MEMORY_COST_PER_BYTE")) != "0"

        def worth(key):
            _, size, cost, last = self._entries[key]
            if per_byte:
                cost /= max(1, size)
            return key in pinned, cost * 0.5 ** ((clock - last) / half)

        order = sorted(self._entries, key=worth)
        for key in (order if self.kind is not None else order[:-1]):
            if self._bytes <= limit:
                break
            self._bytes -= self._entries.pop(key)[1]

    def pop(self, key, default=None):
        """`key`'s value taken out (given once: what its asker keeps is no longer the cache's)."""
        with self._lock:
            entry = self._entries.pop(key, None)
            if entry is None:
                return default
            self._bytes -= entry[1]
            return entry[0]

    def clear(self) -> None:
        """Everything forgotten (the trials that count what is computed)."""
        with self._lock:
            self._entries.clear()
            self._bytes = 0

    def __len__(self):
        return len(self._entries)

    def __contains__(self, key):
        """Whether `key` is kept, without counting it as a use."""
        return key in self._entries

    def bytes(self) -> int:
        return self._bytes


class Kept(dict, _Retention):
    """A dict with a limit in bytes (`limit`, a function, read again at each entry) and at most `most` entries, the
    oldest put or asked for (`get`) going first; a value larger than the limit alone is not kept. Registered as a
    Cache is: for what the program keeps that is given once or whole (the readings of a file, a geometry prepared
    ahead, images decoded, pages drawn), where a cost does not tell them apart. Still a dict (`in`, `==`,
    iteration); its writes take a lock of their own. `size_of(value)` gives a value's bytes. `put(..., force=True)`:
    a value somebody waits for (the page an image asked for, the model a view waits for), kept whatever its size
    until it is taken or the next one waited for comes."""

    def __init__(self, limit, size_of, most: int | None = None, *, kind=None, post=None):
        super().__init__()
        self.limit, self.size_of, self.most = limit, size_of, most
        self._bind(kind, post)
        self._sizes: dict = {}
        self._bytes = 0
        self._forced = None                     # the key of the value waited for, never let go by a trim
        self._lock = _LOANS if kind is not None else threading.RLock()
        register(self)

    def __setitem__(self, key, value):
        self.put(key, value)

    def put(self, key, value, force: bool = False) -> bool:
        """`value` kept for `key` (the last to go); False when it is larger than the limit alone and not forced."""
        size = self.size_of(value)
        with _admission(self, key, size) as limit, self._lock:
            self._drop(key)
            if size > limit and not force:
                return False
            super().__setitem__(key, value)
            self._sizes[key] = size
            self._bytes += size
            if force:
                self._forced = key
            self._trim(limit)
            return True

    def _entry_size(self, key):
        return self._sizes.get(key, 0)

    def _drop(self, key):
        if super().__contains__(key):
            super().__delitem__(key)
            self._bytes -= self._sizes.pop(key, 0)
            if key == self._forced:
                self._forced = None

    def _trim(self, limit: int) -> None:
        most = self.most if self.most is not None else len(self)
        for key in [k for k in self if k != self._forced]:
            if self._bytes <= limit and len(self) <= most:
                break
            self._drop(key)

    def __delitem__(self, key):
        with self._lock:
            if not super().__contains__(key):
                raise KeyError(key)
            self._drop(key)

    def get(self, key, default=None):
        """The value of `key`, now the last to go."""
        with self._lock:
            if not super().__contains__(key):
                return default
            value = super().pop(key)
            super().__setitem__(key, value)
            return value

    def pop(self, key, *default):
        with self._lock:
            if super().__contains__(key):
                value = super().__getitem__(key)
                self._drop(key)
                return value
            if default:
                return default[0]
            raise KeyError(key)

    def popitem(self):
        with self._lock:
            key = next(reversed(self))
            return key, self.pop(key)

    def clear(self):
        with self._lock:
            super().clear()
            self._sizes.clear()
            self._bytes = 0
            self._forced = None

    def setdefault(self, key, default=None):
        with self._lock:
            if not super().__contains__(key):
                self[key] = default
            return super().get(key, default)

    def update(self, *others, **pairs):
        for key, value in dict(*others, **pairs).items():
            self[key] = value

    def bytes(self) -> int:
        return self._bytes
