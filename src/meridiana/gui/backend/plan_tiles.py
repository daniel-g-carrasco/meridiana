"""Fetching background tiles without stopping the window: QNetworkAccessManager, at most six requests at a
time, a disk cache (paths.cache, a folder for each source: Source.cache_name) written whole or not at all, an
identifying User-Agent as OpenStreetMap's policy asks (the same for every server), and a few retries for the
national orthophoto, whose server at times answers with an error document instead of the image. A tile that never
comes leaves the plan usable, only without that piece of background.

The sources are those of the plan (`sources`, the program's and the designer's, tiles.catalogue). A designer's
source with `{key}` in its address gets the key from the system's keyring when its first tile is asked; the key is
never written in the cache's names, in the log or in what is said of a failure.

R516, an orthophoto that stays: a WMS asked again is asked under another address (Source.tile_url's `attempt`: the
national orthophoto's server keeps the error of an exact address); a tile on disk is shown whatever its age and only
renewed in background when its source says it ages (a failed renewal leaves it); a tile that arrives after the view
moved on is kept on disk all the same; the tiles on show leave the memory last and, if they left it, are read again
from the disk instead of coming back empty; the area of a project is kept ahead (plan_offline.py)."""

from __future__ import annotations

import time
from collections import deque
from pathlib import Path
from threading import Event, RLock
from uuid import uuid4

from PySide6.QtCore import (QAbstractListModel, QByteArray, QModelIndex, QObject, Property,
                            QTimer, QUrl, Qt, Signal, Slot)
from PySide6.QtGui import QImage
from PySide6.QtNetwork import QNetworkAccessManager, QNetworkReply, QNetworkRequest
from PySide6.QtQuick import QQuickImageProvider

from meridiana import SLUG, __version__
from meridiana.app.platform import log
from meridiana.app.maps import tiles
from meridiana.core.compute import resources
from meridiana.i18n import _
from .image_cache import post_to_window
from . import plan_decode
from .plan_decode import tile_path
from .plan_maps import WORLD_MPP, PlanMaps, tile_problem, underlay_record


USER_AGENT = f"Meridiana/{__version__} (+https://github.com/daniel-g-carrasco/meridiana)".encode()
MAX_IN_FLIGHT = 6
RETRIES = (0.25, 2.0)           # under another address each time (R516): the first one need not wait
KEYS = f"{SLUG}-maps"           # the keyring's service of the designer's map keys (assistant/keys.py)


class TileLoader(QObject):
    tileReady = Signal(str, int, int, int, QImage)       # source key, z, x, y, image
    tileFailed = Signal(str, int, int, int, str)
    cacheMiss = Signal()

    def __init__(self, cache_dir: Path, parent=None, sources: dict | None = None):
        super().__init__(parent)
        self.cache_dir = Path(cache_dir) / "tiles"
        self.sources = sources if sources is not None else dict(tiles.SOURCES)
        self.keys: dict[str, str] = {}  # the designer's keys asked to the keyring, by source
        self.net = QNetworkAccessManager(self)
        self.queue: deque = deque()
        self.queued: set = set()
        self.in_flight: dict = {}
        self.attempts: dict = {}
        self.missing = set()           # confirmed local misses for the current offline view
        self.decoding: set = set()      # tiles of the cache being read in the decoders' threads
        self.arriving: dict = {}        # tiles come from the network being kept and decoded there: tile -> mime
        self.number, self.decoders = plan_decode.register(self)
        self._offline = False           # Preferences and project privacy: the cache only, nothing asked to servers
        self.retrying = {}
        self.cancelled = Event()
        self.sync_access = lambda: None
        self.renewing = set()           # shown from the disk, asked again because their source ages them (R516)
        self.wanted = None
        self.closed = False

    @property
    def offline(self) -> bool:
        self.sync_access()
        return self._offline

    @offline.setter
    def offline(self, value: bool) -> None:
        self.set_offline(value)

    def set_offline(self, value: bool, *, reset=False) -> None:
        changed = self._offline != value
        self._offline = value
        if reset or (changed and value):
            self.cancel_pending()
        elif changed:
            self.missing.clear()

    def cancel_pending(self):
        """Invalidate replies, decoder results and delayed sends before abort can deliver a signal."""
        self.cancelled.set()
        self.cancelled = Event()
        self.number, self.decoders = plan_decode.register(self, self.number)
        replies = tuple(self.in_flight)
        self.in_flight.clear()
        self.queue.clear()
        self.queued.clear()
        self.decoding.clear()
        self.missing.clear()
        self.arriving.clear()
        self.attempts.clear()
        self.renewing.clear()
        for timer in self.retrying.values():
            timer.stop()
            timer.deleteLater()
        self.retrying.clear()
        for reply in replies:
            reply.abort()

    def _path(self, key: str, z: int, x: int, y: int) -> Path:
        return tile_path(self.cache_dir.parent, self.sources.get(key) or key, z, x, y)

    def read(self, tile) -> QImage:
        """A tile read from the disk now, on this thread (MapImages, for a tile on show the memory let go)."""
        try:
            return plan_decode.read_cached(self._path(*tile))
        except (TypeError, ValueError):
            return QImage()

    def request(self, key: str, z: int, x: int, y: int, ahead: bool = False, *, cache_missing=False) -> None:
        """`ahead`: a tile the view does not show yet (R466), queued behind those it does."""
        offline = self.offline
        tile = (key, z, x, y)
        if (self.closed or tile in self.retrying or tile in self.in_flight.values() or tile in self.decoding
                or tile in self.arriving):
            return
        if tile in self.queued:
            if not ahead and self.queue and self.queue[0] != tile:
                self.queue.remove(tile)
                self.queue.appendleft(tile)
            return
        source = self.sources.get(key)
        if source is None:
            return
        path = self._path(*tile)
        if offline:
            # Offline tiles have no expiry. Let the existing disk reader handle a missing or invalid file as well.
            if not cache_missing and tile not in self.missing:
                self.decoding.add(tile)
                self.decoders.start(plan_decode.ReadTile(self.number, tile, path), 0 if ahead else 1)
            return
        age = None
        if not cache_missing:
            try:
                age = time.time() - path.stat().st_mtime
            except OSError:
                pass
        if age is not None:
            # R516: what is on disk is shown at once, whatever its age; an old one is renewed after it is shown
            if not source.fresh(age):
                self.renewing.add(tile)
            self.decoding.add(tile)
            self.decoders.start(plan_decode.ReadTile(self.number, tile, path), 0 if ahead else 1)
            return
        if ahead:
            self.queue.append(tile)
        else:
            self.queue.appendleft(tile)
        self.queued.add(tile)
        self._pump()

    def _decoded(self, tile: tuple, image: QImage) -> None:
        """A tile of the cache read: shown; a file that is not an image is asked to the server, as before."""
        tile = tuple(tile)
        self.decoding.discard(tile)
        if self.closed or (self.wanted is not None and tile not in self.wanted):
            return
        if not image.isNull():
            self.tileReady.emit(*tile, image)
            if tile in self.renewing and not self.offline and tile not in self.queued:
                self.queue.append(tile)         # behind the tiles still missing
                self.queued.add(tile)
                self._pump()
        elif self.offline:
            self.missing.add(tile)
            self.cacheMiss.emit()
        elif tile not in self.queued and tile not in self.in_flight.values():
            self.renewing.discard(tile)
            self.queue.append(tile)
            self.queued.add(tile)
            self._pump()

    def keep_only(self, wanted: set) -> None:
        """Forget queued tiles the view no longer needs (it moved on)."""
        self.wanted = set(wanted)
        self.missing.intersection_update(wanted)
        self.queue = deque(t for t in self.queue if t in wanted)
        self.queued = set(self.queue)

    def _pump(self) -> None:
        while not self.closed and not self.offline and self.queue and len(self.in_flight) < MAX_IN_FLIGHT:
            tile = self.queue.popleft()
            self.queued.discard(tile)
            key, z, x, y = tile
            source = self.sources.get(key)
            if source is None:
                continue
            secret = self._key(source)
            if source.needs_key and not secret:
                self.tileFailed.emit(*tile, 'no key')
                continue
            req = QNetworkRequest(QUrl(source.tile_url(z, x, y, key=secret, attempt=self.attempts.get(tile, 0))))
            req.setRawHeader(b"User-Agent", USER_AGENT)
            req.setTransferTimeout(20000)
            reply = self.net.get(req)
            self.in_flight[reply] = tile
            reply.finished.connect(self._finished)

    @Slot()
    def _finished(self):
        # A bound QObject slot has a receiver context. A closure owning the loader can release
        # its last Python reference inside the reply's deferred destructor, destroying its parent.
        self._done(self.sender())

    def _done(self, reply: QNetworkReply) -> None:
        self.sync_access()
        tile = self.in_flight.pop(reply, None)
        if tile is None:
            reply.deleteLater()
            return
        data = bytes(reply.readAll())
        mime = str(reply.header(QNetworkRequest.KnownHeaders.ContentTypeHeader) or "")
        error = reply.error()
        # Do not forward Qt's errorString: it may include the request URL.
        errors = QNetworkReply.NetworkError
        if error == errors.NoError:
            why = 'invalid'
        elif error in (errors.NetworkSessionFailedError, errors.TemporaryNetworkFailureError,
                       errors.HostNotFoundError, errors.ProxyNotFoundError, errors.ProxyConnectionRefusedError):
            why = 'connection'
        else:
            why = 'service'
        reply.deleteLater()
        if error == QNetworkReply.NetworkError.NoError and mime.startswith("image/") and not self.closed:
            # kept on disk and decoded on a decoders' thread (StoreTile), the rest in _arrived; a tile the view
            # no longer wants is kept on disk all the same (R516), it was paid for
            self.arriving[tile] = why
            self.decoders.start(plan_decode.StoreTile(self.number, tile, self._path(*tile), data, self.cancelled), 1)
        else:
            self._settle(tile, QImage(), why)
        self._pump()

    def _received(self, number, tile, image):
        self.sync_access()
        if number == self.number:
            self._arrived(tile, image)

    def _arrived(self, tile: tuple, image: QImage) -> None:
        tile = tuple(tile)
        why = self.arriving.pop(tile, None)
        if why is None:
            return
        self._settle(tile, image, why)
        self._pump()

    def _settle(self, tile: tuple, image: QImage, why: str) -> None:
        """A tile come from the network, decoded (stored already when it is an image): shown, or asked again."""
        if self.closed or self.offline or (self.wanted is not None and tile not in self.wanted):
            self.attempts.pop(tile, None)
            self.renewing.discard(tile)
            return
        if not image.isNull():
            self.attempts.pop(tile, None)
            self.renewing.discard(tile)
            self.tileReady.emit(*tile, image)
            return
        n = self.attempts.get(tile, 0)
        if n < len(RETRIES):
            self.attempts[tile] = n + 1
            timer = self.retrying[tile] = QTimer(self, singleShot=True)
            timer.tile = tile
            timer.timeout.connect(self._retry)
            timer.start(int(RETRIES[n] * 1000))
        else:
            self.attempts.pop(tile, None)
            if tile in self.renewing:
                # an old tile is on show: it stays, and is asked again the next time it is wanted
                self.renewing.discard(tile)
            else:
                self.tileFailed.emit(*tile, why)

    @Slot()
    def _retry(self):
        tile = self.sender().tile
        offline = self.offline
        timer = self.retrying.pop(tile, None)
        if timer is None:
            return
        timer.deleteLater()
        if self.closed or offline or (self.wanted is not None and tile not in self.wanted):
            self.attempts.pop(tile, None)
            self.renewing.discard(tile)
            return
        if tile not in self.queued and tile not in self.in_flight.values():
            self.queue.append(tile)
            self.queued.add(tile)
        self._pump()

    def close(self):
        """Stop requests before destroying an engine; no queued retry can revive them."""
        self.closed = True
        self.keep_only(set())
        self.set_offline(True, reset=True)
        self.decoders.waitForDone()

    def _key(self, source) -> str:
        """The designer's key of a source that needs one, from the keyring (asked once); "" when there is none or
        no keyring."""
        if not source.needs_key:
            return ""
        if source.key not in self.keys:
            from meridiana.app.assistant import keys
            try:
                self.keys[source.key] = keys.get(source.key, service=KEYS)
            except keys.KeyringMissing as error:
                log.complain("map key", error)
                self.keys[source.key] = ""
        return self.keys[source.key]


class MapImages(QQuickImageProvider):
    """Decoded images shared with QML without re-reading or re-encoding a tile on the GUI thread. They stay in
    memory within the tiles' share of the memory budget (resources.Cache, R466): a zoom or a place seen before comes
    back from here, not from the disk or the server.

    R516: the tiles on show (`pin`) leave the memory last, and a tile on show that left it is read again from the
    disk (`reread`) when Qt asks it again (an Image made again, the scene graph rebuilt): before, it came back empty
    and stayed so, since the plan believed it loaded. An identifier made older by the same tile come again (the ring
    around, a renewal) still gives the tile."""

    KEEP_IDS = 4096                     # identifiers remembered beyond the memory's tiles and the pinned ones

    def __init__(self, reread=None):
        super().__init__(QQuickImageProvider.ImageType.Image)
        self.cache = resources.cache("images", lambda entry: entry[1].sizeInBytes() + 512, post=post_to_window)
        self.reread = reread
        self.by_id = {}                 # identifier -> tile
        self.lock = RLock()

    def requestImage(self, identifier, size, requested_size):
        with self.lock:
            tile = self.by_id.get(identifier)
            entry = self.cache.get(tile) if tile is not None else None
            image = entry[1] if entry is not None else QImage()
        if image.isNull() and tile is not None and self.reread is not None:
            image = self.reread(tile)
            if not image.isNull():
                with self.lock:
                    if self.by_id.get(identifier) != tile:
                        return QImage()
                    self.cache.put(tile, (identifier, image))
        size.setWidth(image.width())
        size.setHeight(image.height())
        return image

    def forget(self, keys):
        with self.lock:
            for identifier, tile in list(self.by_id.items()):
                if tile[0] in keys:
                    self.by_id.pop(identifier)
                    self.cache.pop(tile, None)

    def pin(self, tiles):
        """The tiles on show: the last to leave the memory."""
        self.cache.pinned = set(tiles)

    def put(self, identifier, tile, image, cost=1.0):
        with self.lock:
            self.cache.put(tile, (identifier, image), cost)
            self.by_id[identifier] = tile
            if len(self.by_id) > 2 * len(self.cache) + self.KEEP_IDS:
                keep, items = self.cache.pinned, list(self.by_id.items())
                self.by_id = {i: t for i, t in items if t in keep or t in self.cache}
                self.by_id.update(items[-self.KEEP_IDS:])

    def url_of(self, tile):
        """The image's address when the tile is in memory, else None."""
        with self.lock:
            entry = self.cache.get(tile)
            return entry[0] if entry is not None else None

    def __contains__(self, tile):
        with self.lock:
            return self.cache.get(tile) is not None


class TileModel(QAbstractListModel):
    """The parts of the tiles on show, as a model that adds and removes only what changes: a Repeater over a plain
    list made every Image again at each tile that arrived (R466)."""

    ROLES = ('url', 'clipRect', 'quad', 'key', 'zoom')          # names free of Item's and Image's own
    FIELDS = dict(url='source', clipRect='clip', quad='matrix', key='key', zoom='zoom')

    def __init__(self, parent=None):
        super().__init__(parent)
        self._rows = []

    def rowCount(self, parent=QModelIndex()):     # noqa: B008 - the invalid index, never changed: Qt's own default
        return 0 if parent.isValid() else len(self._rows)

    def roleNames(self):
        return {Qt.ItemDataRole.UserRole + i: QByteArray(name.encode()) for i, name in enumerate(self.ROLES)}

    def data(self, index, role=Qt.ItemDataRole.DisplayRole):
        if not index.isValid() or not 0 <= index.row() < len(self._rows):
            return None
        name = self.ROLES[role - Qt.ItemDataRole.UserRole] if 0 <= role - Qt.ItemDataRole.UserRole < len(self.ROLES) else None
        return self._rows[index.row()].get(self.FIELDS[name]) if name else None

    @staticmethod
    def _identity(record):
        return record['source'], tuple(record['clip'])

    def set_records(self, records):
        wanted = {self._identity(r) for r in records}
        # removed, from the end so the rows above keep their numbers
        for row in range(len(self._rows) - 1, -1, -1):
            if self._identity(self._rows[row]) not in wanted:
                self.beginRemoveRows(QModelIndex(), row, row)
                del self._rows[row]
                self.endRemoveRows()
        present = {self._identity(r) for r in self._rows}
        new = [r for r in records if self._identity(r) not in present]
        if new:
            self.beginInsertRows(QModelIndex(), len(self._rows), len(self._rows) + len(new) - 1)
            self._rows.extend(new)
            self.endInsertRows()

    @property
    def records(self):
        return list(self._rows)


class MapController(QObject):
    """Qt transport for PlanMaps. updateView is called when a gesture settles, never at each move."""

    changed = Signal()
    extentChanged = Signal()
    error = Signal(str)

    def __init__(self, cache_dir: Path, parent=None, *, origin=None, sources=None, offline=False):
        super().__init__(parent)
        self.state = PlanMaps(origin, sources=sources)
        self.loader = TileLoader(cache_dir, self, sources=self.state.sources)
        self._manual_offline = offline
        self._access_block = ''
        self.loader.offline = offline
        self.loader.tileReady.connect(self._ready)
        self.loader.tileFailed.connect(self._failed)
        self.loader.cacheMiss.connect(self._publish)
        self.provider = MapImages(reread=self.loader.read)
        self.state.memory = self._memory_url        # the stand-ins of the tiles on their way (R540)
        self.provider_name = 'planmaps' + uuid4().hex
        self._tiles, self._underlays, self._world = [], [], {}
        self._model = TileModel(self)
        self._ahead = QTimer(self)
        self._ahead.setSingleShot(True)
        self._ahead.setInterval(250)
        self._ahead.timeout.connect(self._ask_ahead)
        self._world_key = None
        self._generation = 0
        self._published = None
        self.cache_dir = Path(cache_dir)
        self.area = None                # the area of the project kept ahead (plan_offline.AreaDownload), R516
        self._area_key = None
        self._offline_text = ''
        self._failure = ''
        self._project_number = 0
        self._notice = self.state.notice('', '')

    @Property('QVariantList', notify=extentChanged)
    def extent(self):
        """The settled plan in scene axes (east, south), in metres."""
        west, south, east, north = self.state.bounds
        return [west, -north, east - west, north - south]

    @Slot(QObject, result=int)
    def textureLimit(self, window):
        # The map is one RGBA layer. Stay within 4 MiB on Intel and unknown devices.
        from PySide6.QtGui import QRhi
        rhi = window.rhi() if window else None
        if not rhi:
            return 1024
        driver = rhi.driverInfo()
        name = bytes(driver.deviceName).lower()
        cap = 1024 if not name or driver.vendorId == 0x8086 or b'intel' in name else 2048
        return min(cap, rhi.resourceLimit(QRhi.ResourceLimit.TextureSizeMax))

    def _memory_url(self, tile):
        identifier = self.provider.url_of(tile)
        return None if identifier is None else f'image://{self.provider_name}/{identifier}'

    def install(self, engine):
        engine.addImageProvider(self.provider_name, self.provider)
        from .underlays import PROVIDER, UnderlayImages     # study 56: the underlays' pyramids, with the map
        engine.addImageProvider(PROVIDER, UnderlayImages())

    @property
    def blocked_by(self):
        self.loader.sync_access()
        return self._access_block or ('offline' if self._manual_offline else '')

    def set_access(self, reason, origin, *, replaced=False):
        changed = reason != self._access_block
        self._access_block = reason
        moved = self._set_origin(origin)
        if replaced:
            self._project_number += 1
        if replaced or moved or changed:
            if not moved:
                self.state.retry()
            self._failure = ''
            self._stop_background()
            self.loader.set_offline(bool(reason) or self._manual_offline, reset=True)
        return replaced or moved or changed

    def _set_origin(self, origin):
        if origin is None or origin == self.state.origin:
            return False
        self.state.origin = origin
        self.state.loaded.clear()
        self.state.under.clear()
        self.state.retry()
        return True

    def _stop_background(self):
        self._ahead.stop()
        self._stop_area()

    def _stop_area(self):
        area, self.area = self.area, None
        self._area_key = None
        self._offline_text = ''
        if area is not None:
            area.stop()
            area.deleteLater()

    def configure(self, *, origin=None, custom_sources=None, offline=None, underlays=None):
        self.loader.sync_access()
        if self._set_origin(origin):
            self._stop_background()
            self.loader.cancel_pending()
        if custom_sources is not None:
            replaced = self.state.set_catalogue(custom_sources)
            if replaced:
                self._stop_background()
                self.loader.cancel_pending()
                self.provider.forget(replaced)
                self._failure = ""
            self.loader.sources = self.state.sources
            self.loader.keys.clear()
        if offline is not None and self._manual_offline != offline:
            self._manual_offline = offline
            if offline:
                self._stop_background()
            self.loader.set_offline(bool(self._access_block) or offline, reset=True)
        if underlays is not None:
            self._underlays = [underlay_record(item) for item in underlays]
        self.state.choose()
        self._refresh()
        self._fetch_ahead()

    @Slot(float, float, float, float, float, float)
    def updateView(self, west, south, east, north, mpp, dpr=1):
        self.loader.sync_access()
        previous = self.state.bounds
        self.state.set_view((west, south, east, north), mpp, dpr)
        if previous != self.state.bounds:
            self.extentChanged.emit()
        self._refresh()
        self._fetch_ahead()

    @Slot(str)
    def setSource(self, choice):
        self.loader.sync_access()
        self.state.set_source(choice)
        self._refresh()
        self._fetch_ahead()

    @Slot()
    def retryBackground(self):
        self.loader.sync_access()
        self._failure = ''
        self.loader.missing.clear()
        if self.area is not None and self.area.finished and self.area.failed:
            self._stop_area()
            self.keepArea(self._area_bounds)
        self.state.retry()
        self._refresh()
        self._fetch_ahead()

    def _fetch_ahead(self):
        """The tiles around the view and one zoom out, asked once per view, behind those on show (R466): a moment
        after the view settles, so their 100-200 looks at the disk cache never delay the tiles on show."""
        if self.state.around and not self.loader.offline:
            self._ahead.start()
        else:
            self._ahead.stop()

    def _ask_ahead(self):
        if self.loader.offline:
            return
        for tile in self.state.around:
            if tile not in self.provider:
                self.loader.request(*tile, ahead=True)

    @Slot(float)
    def setVeil(self, strength):
        self.state.veil = min(1.0, max(0.0, strength))
        self.changed.emit()

    @Slot()
    def close(self):
        self._stop_background()
        self.loader.close()

    def keepArea(self, bounds):
        """R516: the area of the project (`bounds`, west, south, east, north in metres of the plan around the
        site's origin) kept on disk once, in background, at every useful zoom of the orthophoto the plan shows
        near: from then on the plan works without network. Only for a source whose licence allows it
        (Source.bulk), never with the network off; a run cut short goes on from where it was next time."""
        from . import plan_offline
        if self.loader.offline:
            return
        source = self.sources_photo()
        if source is None or not source.bulk:
            self._stop_area()
            return
        area = plan_offline.area_tiles(source, self.state.origin, bounds)
        key = (source.cache_name, frozenset(area))
        if key == self._area_key and self.area is not None:
            return
        self._stop_area()
        self._area_key = key
        self._area_bounds = bounds
        self.area = plan_offline.AreaDownload(self.cache_dir, source, area, self,
                                              network=lambda: not self.loader.offline)
        self.area.progress.connect(self._area_progress)
        # a moment after the plan opened: the tiles on show come first
        QTimer.singleShot(int(plan_offline.START_DELAY * 1000), self.area, self.area.start)

    def sources_photo(self):
        """The orthophoto the plan shows near the site for the designer's choice."""
        key = tiles.effective(self.state.choice, self.state.sources, self.state.origin.lon, self.state.origin.lat, .3)
        source = self.state.sources.get(key)
        return source if source is not None and source.imagery == 'photo' else None

    def _area_progress(self, done, total):
        text = '' if done >= total else _('Keeping the orthophoto for use without network: {percent} %').format(
            percent=int(100 * done / max(1, total)))
        if text != self._offline_text:
            self._offline_text = text
            self._publish()
        elif done >= total:
            self._publish()

    def _refresh(self):
        self.loader.sync_access()
        state = self.state
        self.loader.keep_only(state.wanted | state.around | state.backdrop)
        # What the memory already holds is on show at once: nothing is read or asked again (R466).
        for tile in state.wanted - state.loaded.keys():
            identifier = self.provider.url_of(tile)
            if identifier is not None:
                state.ready(tile, f'image://{self.provider_name}/{identifier}')
        for tile in state.backdrop - state.under.keys():
            identifier = self.provider.url_of(tile)
            if identifier is not None:
                state.ready(tile, f'image://{self.provider_name}/{identifier}')
        self._tiles = state.records()
        self.provider.pin(set(state.loaded) | set(state.under))
        self._model.set_records(self._tiles)
        if state.mpp >= WORLD_MPP:
            world_key = (state.origin, state.equal_earth)
            if world_key != self._world_key:
                self._world = state.world()
                self._world_key = world_key
        self._publish()
        visible, backdrop = state.wanted - state.loaded.keys(), state.backdrop - state.under.keys()
        visible -= state.failures
        if not (visible or backdrop):
            return
        # A new profile has no tile cache. Check the directory once for this view, including the coarse backdrop.
        cache_missing = not self.loader.cache_dir.is_dir()
        if cache_missing and self.loader.offline:
            return
        for tile in visible:
            if tile not in state.wanted:  # a missing key can cause synchronous failover
                return
            self.loader.request(*tile, cache_missing=cache_missing)
        # asked last, so first in the queue: the few coarse tiles that keep the bands away (R540)
        for tile in backdrop:
            self.loader.request(*tile, cache_missing=cache_missing)

    def _publish(self):
        # A camera movement transforms retained QML items. Notify only when their
        # data changes, otherwise the underlay delegates are recreated.
        reason = self.blocked_by
        # A local read is asynchronous. Do not ask for consent while cached tiles are arriving.
        if reason and self.state.wanted.isdisjoint(self.loader.missing) and self.loader.cache_dir.is_dir():
            reason = ''
        incomplete = self.area is not None and self.area.finished and self.area.failed
        self._notice = self.state.notice(reason, self._failure, incomplete)
        self._notice['project'] = self._project_number
        published = (self._notice, self._underlays, self._world, self.attribution,
                     self.fallbackMessage, self.equalEarth, self.worldVisible,
                     self.veil, self.sourceKey, self.choice, self._offline_text)
        if published != self._published:
            self._published = published
            self.changed.emit()

    def _ready(self, key, z, x, y, image):
        tile = (key, z, x, y)
        if tile not in self.state.wanted and tile not in self.state.around and tile not in self.state.backdrop:
            return
        self._generation += 1
        identifier = str(self._generation)
        self.provider.put(identifier, tile, image)
        if tile not in self.state.wanted and tile not in self.state.backdrop:
            return
        self.state.ready(tile, f'image://{self.provider_name}/{identifier}')
        self._refresh()

    def _failed(self, key, z, x, y, why):
        tile = (key, z, x, y)
        if tile not in self.state.wanted:
            return
        self._failure = why
        if self.state.failed(tile):
            self._refresh()
        else:
            self._publish()
        self.error.emit(tile_problem(why))

    notice = Property('QVariantMap', lambda self: self._notice, notify=changed)
    tileParts = Property('QVariantList', lambda self: self._tiles, notify=changed)
    tileModel = Property(QObject, lambda self: self._model, constant=True)
    underlays = Property('QVariantList', lambda self: self._underlays, notify=changed)
    world = Property('QVariantMap', lambda self: self._world, notify=changed)
    attribution = Property(str, lambda self: self.state.attribution, notify=changed)
    fallbackMessage = Property(str, lambda self: self.state.fallback_message, notify=changed)
    equalEarth = Property(bool, lambda self: self.state.equal_earth, notify=changed)
    worldVisible = Property(bool, lambda self: self.state.mpp >= WORLD_MPP, notify=changed)
    veil = Property(float, lambda self: self.state.veil if self.state.veil_visible else 0, notify=changed)
    sourceKey = Property(str, lambda self: self.state.source, notify=changed)
    choice = Property(str, lambda self: self.state.choice, notify=changed)
    offlineText = Property(str, lambda self: self._offline_text, notify=changed)
