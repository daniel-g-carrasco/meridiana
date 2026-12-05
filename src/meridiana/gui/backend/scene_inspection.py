"""Read-only IFC layers and object inspection shared by the two Quick hosts."""
from __future__ import annotations

import math
import os
import sys
import tempfile
from collections import deque
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from PySide6.QtCore import QObject, Property, QProcess, QProcessEnvironment, Qt, QTimer, QUrl, Signal, Slot

from meridiana.i18n import _, number
from meridiana_ifc import ifc_mesh, inspection
from .scene_context import IfcContext, prepared


def _token(entry):
    return [entry['instance'], entry['geometry'].ifc_data.get('revision') or entry['cache']]


def hit(entries, origin, direction, near, far, *, with_normal=False):
    origin, direction = np.asarray(origin, float), np.asarray(direction, float)
    best = {}
    for entry in entries:
        geometry = entry['geometry']
        index = geometry.ifc_index
        if index is None:
            continue
        angle = math.radians(entry['turn'])
        cosine, sine = math.cos(angle), math.sin(angle)
        inverse = np.array([[cosine, 0., -sine], [0., 1., 0.], [sine, 0., cosine]])
        local_origin = inverse @ (origin - entry['position'])
        local_direction = inverse @ direction
        found = index.cast(local_origin, local_direction, near, far, with_normal=with_normal)
        if found is None:
            continue
        far, step = found[:2]
        point = local_origin + local_direction * far
        source_point = (entry['centre'] + np.array([point[0], -point[2], point[1]])).tolist()
        best = dict(name=entry['name'], index=step, point=(origin + far*direction).tolist(),
                    sourcePoint=source_point, token=_token(entry))
        if with_normal:
            best['normal'] = (inverse.T @ found[2]).tolist()
    return best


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
    rows = [[_('Model'), entry['file']], ['STEP', f'#{step}']]
    if not data:
        rows.append([_('IFC properties'), _('Reimport the IFC to read its properties.')])
    for label, value in [('GlobalId', obj.get('guid')), (_('Class'), obj.get('cls')),
                         (_('Storey'), obj.get('storey')), (_('Description'), obj.get('description')),
                         ('Tag', obj.get('tag')), ('IFC', data.get('schema'))]:
        if value:
            rows.append([label, str(value)])
    rows.append([_('IFC coordinates (m)'), '; '.join(number(v, 3) for v in point)])
    for key in obj.get('sets', []):
        name, values = data['sets'][key]
        rows.extend([f'{name} · {prop}', str(value)] for prop, value in values.items())
    return dict(title=obj.get('name') or obj.get('cls') or f'#{step}', rows=rows,
                reference=ref, sourcePoint=point, scenePoint=scene_point)


class Inspector(QObject):
    selectionChanged = Signal()
    loadingChanged = Signal()
    layersChanged = Signal()
    opened = Signal()
    prepared = Signal(object, object)
    previousReady = Signal(object, object)

    def __init__(self, scene):
        super().__init__(scene)
        self.scene = scene
        self.layers = []
        self.previous = {}
        self.visible_previous = []
        self.previousReady.connect(self._previous_ready, Qt.ConnectionType.QueuedConnection)
        self.origin = None
        self.queue = deque()
        self.selected = {}
        self._request = None
        self._process = None
        self._closed = False
        self._serial = 0
        self._pool = ThreadPoolExecutor(max_workers=1)
        self._timer = QTimer(self, singleShot=True)
        self._timer.timeout.connect(self._upload)
        self._pending = None
        self.prepared.connect(self._take, Qt.ConnectionType.QueuedConnection)

    @Property('QVariantMap', notify=selectionChanged)
    def selection(self):
        return self.selected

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
        entries = [entry for layer, position, instance, label in self.layers
                   for entry in layer.placed(position, 0., instance, label, instance)]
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
        self._serial += 1
        temp = tempfile.TemporaryDirectory(prefix='prisma-ifc-')
        self._request = (self._serial, path, temp)
        self.loadingChanged.emit()
        process = self._process = QProcess(self)
        env = QProcessEnvironment.systemEnvironment()
        src = str(Path(__file__).resolve().parents[3])
        env.insert('PYTHONPATH', os.pathsep.join(filter(None, (src, env.value('PYTHONPATH')))))
        process.setProcessEnvironment(env)
        process.finished.connect(self._read)
        process.errorOccurred.connect(self._process_error)
        process.start(sys.executable, ['-m', 'meridiana_ifc.viewer_mesh', path, str(Path(temp.name) / 'mesh.npz')])

    def _process_error(self, error):
        if error == QProcess.ProcessError.FailedToStart:
            self.scene._say(self._process.errorString())
            self._finish()

    def _read(self, code, _status):
        request = self._request
        if not request or self._closed:
            return
        if code:
            lines = bytes(self._process.readAllStandardError()).decode(errors='replace').splitlines()
            self.scene._say(lines[-1] if lines else _('Could not open the IFC model'))
            self._finish()
            return
        def prepare():
            try:
                answer = prepared(ifc_mesh.load(Path(request[2].name) / 'mesh.npz'))
            except Exception as error:
                answer = str(error)
            if not self._closed:
                self.prepared.emit(request, answer)
        self._pool.submit(prepare)

    @Slot(object, object)
    def _take(self, request, result):
        if self._closed or request != self._request:
            return
        if isinstance(result, str):
            self.scene._say(result)
            self._finish()
            return
        layer = IfcContext(self)
        layer._centre, pieces, layer.info = result
        self._pending = layer, deque(pieces)
        self._upload()

    def _upload(self):
        layer, pieces = self._pending
        if pieces:
            layer._piece(*pieces.popleft())
            self._timer.start(0)
            return
        data = layer.info.catalogue
        if self.origin is None:
            ground = min(p[2][1] for p in layer._pieces) + layer._centre[2]
            self.origin = [layer._centre[0], layer._centre[1], ground]
        x, y, z = layer._centre - self.origin
        prefix = 'ifc-layer-' + data['source'] + '-'
        count = 1 + sum(instance.startswith(prefix) for _, _, instance, _ in self.layers)
        self.layers.append((layer, [x, z, -y], prefix + str(count), data['file']))
        self.scene._say()
        self.layersChanged.emit()
        self.opened.emit()
        self._finish()

    def _finish(self):
        if self._process is not None:
            self._process.deleteLater()
        self._process, self._pending, self._request = None, None, None
        self.loadingChanged.emit()
        self._next()

    @Slot()
    def cancel(self):
        self.queue.clear()
        self._timer.stop()
        if self._pending:
            layer, _ = self._pending
            for geometry, *_ in layer._pieces:
                geometry.deleteLater()
        self._serial += 1
        if self._process and self._process.state() != QProcess.ProcessState.NotRunning:
            self._process.finished.disconnect(self._read)
            self._process.kill()
            self._process.waitForFinished(2000)
        self._finish()

    def close(self):
        self._closed = True
        self.cancel()
        self._pool.shutdown(wait=True, cancel_futures=True)
