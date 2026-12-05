"""Draw the plan's existing map in the 3D viewport."""

import numpy as np
from PySide6.QtCore import QByteArray, QObject, QSize, QTimer, QUrl, Property, Signal, Slot
from PySide6.QtGui import QImage, QVector3D
from PySide6.QtQml import qmlRegisterType
from PySide6.QtQuick3D import QQuick3DGeometry, QQuick3DTextureData

from meridiana.app import sun_map as sm
from meridiana.app.interface import view_colours
from meridiana.app.interface.theme_colors import _to_lin
from meridiana.app.view import plan_levels, sun_map_scene
from meridiana.core.geometry.mesh import rgb

from .plan_map import palette

_LIFT = 0.01  # Above the roof, below the top face of a flush 35 mm module.
_UV = np.array(((0, 0), (1, 0), (1, 1), (0, 0), (1, 1), (0, 1)), dtype=float)


class SunMapTile(QQuick3DTextureData):
    """A texture owned by its QML delegate, with the quad for the same grid."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._geometry = QQuick3DGeometry()
        self._geometry.setParent(self)
        a = self._geometry.Attribute
        self._geometry.setStride(20)
        self._geometry.setPrimitiveType(self._geometry.PrimitiveType.Triangles)
        self._geometry.addAttribute(a.Semantic.PositionSemantic, 0, a.ComponentType.F32Type)
        self._geometry.addAttribute(a.Semantic.TexCoord0Semantic, 12, a.ComponentType.F32Type)
        self.setFormat(self.Format.RGBA8)
        self.setHasTransparency(True)
        self._grid_key = None

    @Property(QObject, constant=True)
    def mesh(self):
        return self._geometry

    def fill(self, image, surface, level):
        height, width = level["shape"]
        step = level["step"]
        grid_key = (surface.key, surface.d, level["iu"], level["iv"], width, height, step)
        if grid_key != self._grid_key:
            u = (level["iu"] + _UV[:, :1] * width) * step
            v = (level["iv"] + _UV[:, 1:] * height) * step
            world = u * surface.u + v * surface.v + (surface.d + _LIFT) * np.asarray(surface.normal)
            positions = world[:, [0, 2, 1]] * [1, 1, -1]
            vertices = np.column_stack((positions, _UV)).astype("<f4")
            self._geometry.setVertexData(QByteArray(vertices.tobytes()))
            self._geometry.setBounds(QVector3D(*positions.min(axis=0)), QVector3D(*positions.max(axis=0)))
            self._geometry.update()
            self._grid_key = grid_key
        data = image.convertToFormat(QImage.Format.Format_RGBA8888)
        self.setSize(QSize(data.width(), data.height()))
        self.setTextureData(QByteArray(bytes(data.constBits())))


_registered = False


def register_type():
    global _registered
    if not _registered:
        qmlRegisterType(SunMapTile, "Meridiana.SunMap3D", 1, 0, "SunMapTile")
        _registered = True


class SceneSunMap(QObject):
    changed = Signal()
    modulesChanged = Signal()

    def __init__(self, plan):
        super().__init__()
        self.plan, self.sun, self.center = plan, plan.sun, plan.center
        self._scene = None
        self._active, self._closed = False, False
        self._source = QUrl()
        self._handle, self._sign = None, None
        self._ready_sign, self._ready_table, self._ready_source = None, None, QUrl()
        self._timer = QTimer(self)
        self._timer.setSingleShot(True)
        self._timer.setInterval(50)
        self._timer.timeout.connect(self._make_modules)
        self.plan.changed.connect(self._view_changed)
        self.plan.legendChanged.connect(self._queue_modules)
        self.sun.subscribe(self._told)

    def follow(self, scene):
        self._scene = scene
        scene.sceneChanged.connect(self._queue_modules)

    @Property(QObject, constant=True)
    def planMap(self):
        return self.plan

    @Property(bool, notify=changed)
    def on(self):
        return self._active and self.sun.on

    @Property(bool, notify=changed)
    def tilesActive(self):
        return self._active and (self.sun.on or self.sun.keep_drawing)

    @Property(QUrl, notify=modulesChanged)
    def moduleSource(self):
        return self._source

    @Property('QVariantMap', constant=True)
    def outline(self):
        """R773: the coloured modules' outline as the plan draws it (plan_map: the theme's module line, of the width of
        WIDTHS) and where it fades out as a module gets small on screen (plan_levels: from STRING down to
        OUTLINE_GONE logical pixels of its shorter side)."""
        return {'width': view_colours.WIDTHS['module_line'], 'full': plan_levels.STRING,
                'gone': plan_levels.OUTLINE_GONE}

    def _set_source(self, source):
        if source != self._source:
            self._source = source
            self.modulesChanged.emit()

    @Slot(bool)
    def setActive(self, active):
        if not self._closed and active != self._active:
            self._active = active
            self._view_changed()

    def _view_changed(self):
        self.changed.emit()
        self._queue_modules()

    def _told(self, what):
        if not self.sun.on:
            self.changed.emit()
        if sm.EVERYTHING in what or sm.MODULES in what:
            self._queue_modules()

    def _queue_modules(self):
        if not self._closed and not self._timer.isActive():
            self._timer.start()

    def _make_modules(self):
        sun, scene = self.sun, self._scene
        enabled = (self.on and scene is not None and self.center is not None and sun.modules
                   and not sun.changing and not sun.modules_stale and sun.colour != "surfaces")
        if enabled:
            table, keys = scene.module_instances()
            edges = sun.edges()
            sign = (id(table), sun.modules_key, sun.quantity, sun.colour, sun.scale, edges)
        else:
            sign = None
        if sign == self._sign:
            return
        prior = self._sign
        self._sign = sign
        if self._handle is not None and self._handle.active:
            self.center.cancel(self._handle)
        if sign is None or prior is None or sign[0] != prior[0]:
            self._set_source(QUrl())
        if sign is None or not len(table):
            return
        if table is self._ready_table and sign == self._ready_sign and self._ready_source.isLocalFile():
            self._set_source(self._ready_source)
            return
        arrays = [a for sid, found in sun.modules.items() if sid not in sun.surfaces or sun.layers(sid)[1] for a in found]
        colours = [tuple(map(_to_lin, rgb(colour))) for colour in palette(sun.scale, sun.quantity, len(edges) - 1)]
        request = dict(table=table, keys=keys, arrays=arrays, quantity=sun.quantity, edges=edges,
                       colours=colours, folder=scene.cache)
        self._handle = self.center.submit(sun_map_scene.KIND, request,
                                          on_done=lambda path, _: self._ready(sign, table, path))

    def _ready(self, sign, table, path):
        if self.on and sign == self._sign:
            self._ready_table = table
            self._ready_sign, self._ready_source = sign, QUrl.fromLocalFile(path) if path else QUrl()
            self._set_source(self._ready_source)

    @Slot(QObject, str, str, result=bool)
    def upload(self, texture, sid, source):
        surface, level = self.sun.surfaces.get(sid), self.sun.level_of(sid)
        image = self.plan.images.image(source.rsplit("/", 1)[-1])
        if not self.on or surface is None or surface.stale or self.sun.changing or level is None or image is None:
            return False
        self.center.timed("sun_map.scene_texture", texture.fill, image, surface, level)
        return True

    @Slot(str, int, float, float, float, result=str)
    def valuesAt(self, name, index, east, up, south):
        if not self.on or self.sun.changing:
            return ""
        found = None
        if name == "modules" and self._scene is not None and not self.sun.modules_stale:
            _, keys = self._scene.module_instances()
            if 0 <= index < len(keys):
                field, key = keys[index]
                found = self.sun.module_at(field, str(key))
        if found is None:
            found = self.sun.value_at(east, -south, elevation=up)
        return self.plan.format_values(found) if found is not None and not found.get("stale") else ""

    def close(self):
        self._closed = True
        self._active = False
        self._timer.stop()
        if self._handle is not None and self._handle.active:
            self.center.cancel(self._handle)
