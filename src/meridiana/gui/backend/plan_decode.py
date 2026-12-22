"""Decode map tiles and deliver cached images to the loader that requested them."""
from __future__ import annotations

import itertools
import os
import tempfile
from pathlib import Path
from threading import Event, RLock

from PySide6.QtCore import QObject, QRunnable, QThreadPool, Signal, Slot
from PySide6.QtGui import QImage

from meridiana.app.platform import log


DECODERS = 2                    # threads that read and decode the cached tiles
# r23-unita: one tile decoded at a time in the whole process. A run of tests/quick/pianta stopped for good (1 in 13,
# 08/11/2026) with the window's thread in AreaDownload._finished (QImage.fromData) and both decoders in ReadTile.run
# (QImage(path), then the emit): PySide's QImage.fromData keeps the GIL for most of a decode (measured: another Python
# thread ran about 20 % of the call; QImage(path) lets it go for all of it), so a decode on the window's thread that
# waits inside Qt for a decoder, while the decoders wait for the GIL, never ends. Under this lock no two decodes meet;
# waiting for it lets the GIL go. Decoding stays off the window's thread for the cache (the reason of the pool).
DECODE_LOCK = RLock()


def decode(data: bytes) -> QImage:
    """A tile arrived from the network, decoded on this thread under DECODE_LOCK (never beside a decoder)."""
    with DECODE_LOCK:
        return QImage.fromData(data)


PREMULTIPLIED = QImage.Format.Format_ARGB32_Premultiplied


def ready(image: QImage) -> QImage:
    """r24-fasi: an image in the format the scene graph uploads (premultiplied ARGB), converted on the thread that
    decoded it, not when the Image takes it on the window's thread."""
    if image.isNull() or image.format() == PREMULTIPLIED:
        return image
    return image.convertToFormat(PREMULTIPLIED)


def _cache_error(error):
    # The file name would disclose the source, zoom and coordinates.
    log.note(f"tile cache: {type(error).__name__} (errno {error.errno})")


def store_and_decode(path: Path, data: bytes, cancelled: Event) -> QImage:
    """r24-fasi (studio 41, S3): a tile arrived from the network, written next to its place, decoded from the file and
    put in its place only when it is an image (an old one on disk stays when the server answers junk); on a decoders'
    thread. QImage(path) lets the GIL go for all of the decode, QImage.fromData does not (DECODE_LOCK): the window's
    thread is not stopped by the tiles of a pan. A disk that refuses (full, read-only): decoded from the bytes, not
    kept, as before."""
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        fd, tmp = tempfile.mkstemp(dir=path.parent, suffix=".tmp")
        with os.fdopen(fd, "wb") as f:
            f.write(data)
    except OSError as error:
        _cache_error(error)
        return decode(data)
    with DECODE_LOCK:
        image = ready(QImage(tmp))
    try:
        if image.isNull() or cancelled.is_set():
            os.unlink(tmp)
        else:
            os.replace(tmp, path)
    except OSError as error:
        _cache_error(error)
    return image


def tile_path(cache_dir: Path, source, z: int, x: int, y: int) -> Path:
    """Where a tile of `source` (a Source, or a key) is kept under the cache folder (paths.cache)."""
    name = source.cache_name if hasattr(source, 'cache_name') else str(source)
    return Path(cache_dir) / "tiles" / name / str(z) / str(x) / f"{y}.img"


class _DecodeHub(QObject):
    """Where the decoders hand their images back, one for the process, on the window's thread, never destroyed while
    the program runs; it gives each image to the loader that asked it, if that loader is still there.

    r21-unita: each loader had its QThreadPool and each job its signals object, connected to the loader. A loader
    destroyed without close() (a test that leaves it to Python's collector, a parent deleted) destroyed its pool
    with the GIL held: ~QThreadPool waits for its jobs, a job needs the GIL to emit, so the window's thread stopped
    for ever (the hang of tests/quick/pianta in the whole folder), or the job emitted to a loader half destroyed
    (an access violation): of ten runs of a probe that drops loaders while they decode, eight crashed and one
    stopped. Now the pool and the
    hub outlive every loader, and a job knows its loader only by a number."""

    done = Signal(int, object, QImage)      # the loader's number, the tile (key, z, x, y), its image (null if none)
    arrived = Signal(int, object, QImage)   # the same for a tile come from the network (StoreTile)

    def __init__(self):
        super().__init__()
        import weakref
        self.loaders = weakref.WeakValueDictionary()
        self.done.connect(self._deliver)
        self.arrived.connect(self._deliver_arrived)

    @Slot(int, object, QImage)
    def _deliver(self, number, tile, image):
        loader = self.loaders.get(number)
        if loader is None:
            return
        import shiboken6
        if shiboken6.isValid(loader):
            loader.sync_access()
            if loader.number == number:
                loader._decoded(tile, image)

    @Slot(int, object, QImage)
    def _deliver_arrived(self, number, tile, image):
        loader = self.loaders.get(number)
        if loader is None:
            return
        import shiboken6
        if shiboken6.isValid(loader):
            loader._received(number, tile, image)


_HUB = None
_POOL = None
_NUMBERS = itertools.count(1)     # a loader's number, never given twice


def _decoders():
    """The hub and the decoders' pool of the process, made on the window's thread at the first tile read."""
    global _HUB, _POOL
    if _HUB is None:
        _HUB = _DecodeHub()
        _POOL = QThreadPool()
        _POOL.setMaxThreadCount(DECODERS)
        import atexit
        atexit.register(_drain)
    return _HUB, _POOL


def _drain():
    """At the interpreter's end, before the module lets the hub and the pool go: the jobs not started are dropped,
    those running end (waitForDone lets the GIL go). Without it a job still queued met a hub already deleted, and the
    pool destroyed with the GIL held stopped the end of the process."""
    if _POOL is not None:
        _POOL.clear()
        _POOL.waitForDone()


def register(loader, previous=None):
    """Both the visible map and offline areas share one pool and unique delivery numbers."""
    hub, pool = _decoders()
    if previous is not None:
        hub.loaders.pop(previous, None)
    number = next(_NUMBERS)
    hub.loaders[number] = loader
    return number, pool


def read_cached(path: Path) -> QImage:
    with DECODE_LOCK:
        return ready(QImage(str(path)))


class ReadTile(QRunnable):
    """A tile of the cache read and decoded away from the window's thread (a QImage may be made off the GUI
    thread, a QPixmap may not): the 15 tiles of an opening cost it 75-113 ms, one by one (task 18c, step 9)."""

    def __init__(self, number: int, tile: tuple, path: Path):
        super().__init__()
        self.number, self.tile, self.path = number, tile, path

    def run(self):
        image = read_cached(self.path)
        _HUB.done.emit(self.number, self.tile, image)


class StoreTile(QRunnable):
    """r24-fasi (studio 41, S3): a tile come from the network written to the cache and decoded on a decoders' thread
    (store_and_decode); before, both were done in TileLoader._done on the window's thread, 6-27 ms at each reply,
    the worst frame of a pan 83 ms on the Dell."""

    def __init__(self, number: int, tile: tuple, path: Path, data: bytes, cancelled: Event):
        super().__init__()
        self.number, self.tile, self.path, self.data = number, tile, path, data
        self.cancelled = cancelled

    def run(self):
        if self.cancelled.is_set():
            return
        image = store_and_decode(self.path, self.data, self.cancelled)
        self.data = b""
        _HUB.arrived.emit(self.number, self.tile, image)
