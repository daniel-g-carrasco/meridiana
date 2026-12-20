"""Read-only IFC layers and object inspection shared by the two Quick hosts."""
from __future__ import annotations

import math
from collections import deque
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from PySide6.QtCore import QObject, Property, Qt, QTimer, QUrl, Signal, Slot

from meridiana.i18n import _, number
from meridiana.app.work.center import Center
from meridiana_ifc import ifc_mesh, inspection, scene
from meridiana_ifc.viewer_mesh import open_model
from meridiana_ifc_qt.layers import Federation
from .scene_context import IfcContext, prepared


def _token(entry):
    return [entry['instance'], entry['geometry'].ifc_data.get('revision') or entry['cache']]


def hit(entries, origin, direction, near, far, *, with_normal=False):
    pieces = (dict(e, index=e['geometry'].ifc_index, token=_token(e)) for e in entries)
    return scene.hit(pieces, origin, direction, near, far, with_normal=with_normal)


def details(entry, step, point):
    data = entry['geometry'].ifc_data
    obj = data.get('objects', {}).get(str(step), {})
    x, y, z = np.asarray(point) - entry['centre']
    angle = math.radians(entry['turn'])
    c, s = math.cos(angle), math.sin(angle)
    scene_point = (np.asarray(entry['position']) + [c*x - s*y, z, -s*x - c*y]).tolist()
    if data:
        ref = inspection.reference(data, entry['instance'], step)
    else:
        cache = entry['cache']
        ref = dict(source=inspection.source_id(cache), instance=entry['instance'], revision=Path(cache).name,
                   step=int(step), globalId='', sourceKind='meshCache')
    rows = inspection.identity(data, obj, entry['file'], step, _)
    if not data:
        rows.append([_('IFC properties'), _('Reimport the IFC to read its properties.')])
    rows.append([_('IFC coordinates (m)'), '; '.join(number(v, 3) for v in point)])
    rows.extend([name, value] for name, value, _source in inspection.values(data, obj))
    return dict(title=obj.get('name') or obj.get('cls') or f'#{step}', rows=rows,
                reference=ref, sourcePoint=point, scenePoint=scene_point)


class Inspector(QObject):
    selectionChanged = Signal()
    loadingChanged = Signal()
    layersChanged = Signal()
    opened = Signal()
    previousReady = Signal(object, object)

    def __init__(self, scene):
        super().__init__(scene)
        self.scene = scene
        self._layers = Federation(self)
        self.layers = self._layers.scene.layers
        self._center = Center()
        self.previous = {}
        self.visible_previous = []
        self.previousReady.connect(self._previous_ready, Qt.ConnectionType.QueuedConnection)
        self.queue = deque()
        self.selected = {}
        self._request = None
        self._closed = False
        self._pool = ThreadPoolExecutor(max_workers=1)
        self._timer = QTimer(self, interval=20)
        self._timer.timeout.connect(self._center.pump)

    @Property(QObject, constant=True)
    def ruler(self):
        return self._layers.ruler if self._layers else None

    @Property("QStringList", notify=layersChanged)
    def models(self):
        return [layer.label for layer in self.layers]

    @Slot(int)
    def removeModel(self, index):
        if not self.loading and 0 <= index < len(self.layers):
            removed = self._layers.remove(index)
            if self.selected.get("reference", {}).get("instance") == removed:
                self.select("", -1, [])
            self._sync()

    @Property('QVariantMap', notify=selectionChanged)
    def selection(self):
        return self.selected

    @Property("QVariantMap", notify=selectionChanged)
    def selectionBounds(self):
        ref = self.selected.get("reference")
        return self._layers.scene.navigation_bounds(ref) if ref else {}

    @Property(bool, notify=loadingChanged)
    def loading(self):
        return self._request is not None

    @Slot('QVariantList', 'QVariantList', float, float, result='QVariantMap')
    def cast(self, origin, direction, near, far):
        return hit(self.scene._context, origin, direction, near, far)

    @Slot('QVariantList', 'QVariantList', float, float, result='QVariantMap')
    def castFace(self, origin, direction, near, far):
        return hit(self.scene._context, origin, direction, near, far, with_normal=True)

    @Slot('QVariantMap')
    def selectHit(self, result):
        entry = next((e for e in self.scene._context if e['name'] == result.get('name')), None)
        if entry and _token(entry) == result.get('token'):
            self.select(entry['name'], result['index'], result['sourcePoint'])
        else:
            self.select('', -1, [])

    @Slot(str, int, 'QVariantList')
    def select(self, name, step, point):
        entry = next((e for e in self.scene._context if e['name'] == name), None)
        self.selected = details(entry, step, point) if entry and len(point) == 3 else {}
        self.selectionChanged.emit()

    def entries(self, project):
        entries = list(self._layers.visible())
        refs = (project.resources or {}).get('ifc_previous_contexts') or []
        alive = {b.id for b in project.buildings}
        keys = set()
        self.visible_previous = []
        for ref in refs:
            anchor = (ref.get('anchor') or {}).get('building')
            ctx = ref.get('context') or {}
            if anchor not in alive or not ctx.get('mesh'):
                continue
            key = anchor, ctx['mesh'], tuple(ctx.get('skip') or ())
            keys.add(key)
            if key not in self.previous:
                self.previous[key] = None
                self._pool.submit(self._prepare_previous, key)
            layer = self.previous[key]
            if layer:
                placed = layer.entries(project, ref, 'ifc-previous-' + anchor)
                if placed:
                    entries.extend(placed)
                    self.visible_previous.append(ref)
        for key in self.previous.keys() - keys:
            layer = self.previous.pop(key)
            if layer:
                for geometry, *_ in layer._pieces:
                    geometry.deleteLater()
        return entries

    def _prepare_previous(self, key):
        try:
            result = prepared(ifc_mesh.load(key[1]), key[2])
        except (OSError, ValueError, KeyError) as error:
            result = str(error)
        if not self._closed:
            self.previousReady.emit(key, result)

    @Slot(object, object)
    def _previous_ready(self, key, result):
        if key not in self.previous or self._closed:
            return
        if isinstance(result, str):
            self.scene._say(result)
            return
        layer = IfcContext(self)
        layer._file = key[1:]
        layer._centre, pieces, layer.info = result
        pending = deque(pieces)
        def upload():
            if self._closed or key not in self.previous:
                for geometry, *_ in layer._pieces:
                    geometry.deleteLater()
                return
            if pending:
                layer._piece(*pending.popleft())
                QTimer.singleShot(0, self, upload)
            else:
                self.previous[key] = layer
                self.layersChanged.emit()
        upload()

    @Slot(QUrl)
    def openFile(self, url):
        self.add(url.toLocalFile())

    def add(self, path):
        if path:
            self.queue.append(str(Path(path).resolve()))
            if self._request is None:
                self._next()

    def _next(self):
        if self._closed or not self.queue:
            return
        path = self.queue.popleft()
        self._request = self._center.submit(open_model, self._layers.start(path),
                                            name=_("Open IFC"), on_event=self._event)
        self.loadingChanged.emit()
        self._timer.start()

    def _sync(self):
        self.layersChanged.emit()
        if not self.scene._context:
            self.scene.context_slots.retain([])

    def _event(self, event):
        kind = event["kind"]
        if kind == "progress":
            return
        try:
            if kind == "partial":
                if self._layers.take(event["key"], event["data"]):
                    self._sync()
                    self.opened.emit()
                else:
                    self._layers.stage(self.scene.context_slots)
                return
            if kind == "completed" and self._layers.finish(event["result"]):
                self.scene._say()
                self._sync()
                self.opened.emit()
            else:
                if self._layers.discard():
                    self._sync()
                self.scene._say(event.get("message") or _("Could not open the IFC model"))
        except (TypeError, ValueError, RuntimeError, OSError, OverflowError, MemoryError) as error:
            self.cancel()
            self.scene._say(str(error))
            return
        self._finish()

    def _finish(self):
        self._timer.stop()
        self._request = None
        self.loadingChanged.emit()
        self._next()

    @Slot()
    def cancel(self):
        self.queue.clear()
        if self._request:
            self._request.cancel()
        if self._layers.discard() and not self._closed:
            self._sync()
        self._finish()

    def close(self):
        self._closed = True
        self.cancel()
        self._center.close()
        self._pool.shutdown(wait=True, cancel_futures=True)
