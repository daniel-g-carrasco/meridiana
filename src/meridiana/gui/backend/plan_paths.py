"""Prepare native Qt Shape paths once per layout, never on the render thread."""
from PySide6.QtCore import QPointF, QRectF, Qt, Property, Signal
from PySide6.QtGui import QBrush, QColor, QPainterPath, QPainterPathStroker, QPolygonF
from PySide6.QtQml import qmlRegisterType
from PySide6.QtQuick import QQuickItem, QQuickPaintedItem
from meridiana.app.interface.view_colours import PHOTO, WIDTHS
from meridiana.app.view.plan_wiring import joined


def drawing_bounds(scene):
    """Match PlanView.fit's stroked scene bounds, calculated only on scene changes."""
    if not scene['objects'] and not scene['modules']:
        return [-60., -60., 120., 120.]
    bounds = QRectF(*scene['bounds'])
    stroker = QPainterPathStroker()
    stroker.setJoinStyle(Qt.BevelJoin)
    for obj in scene['objects']:
        if obj['kind'] not in ('building', 'pitch', 'subfield', 'exclusion', 'prop'):
            continue
        path = QPainterPath()
        path.addPolygon(QPolygonF([QPointF(*p) for p in obj['points']]))
        path.closeSubpath()
        stroker.setWidth(obj['width']+WIDTHS['halo'])
        bounds = bounds.united(stroker.createStroke(path).boundingRect())
    return list(bounds.getRect())


ROW_JOIN = 0.03             # m: the gaps a row's fill closes between two modules side by side (the clamps')


def row_outlines(modules):
    """The fill of each row of modules from far (R707: what the plan fills instead of every module when a module is a
    few pixels): the very outlines of its modules, those side by side in a line of the row joined across the clamps'
    gap. Never a rectangle around the row (R743: with modules stacked or east-west it stood out of them and off the
    strings' colours): a module out of the row's frame keeps its own outline."""
    import numpy as np
    rows = {}
    for module in modules:
        rows.setdefault((module['oid'], module.get('rid')), []).append(module['points'])
    out = []
    for quads in rows.values():
        q = np.asarray(quads, dtype=float).reshape(-1, 4, 2)
        u = q[0, 1] - q[0, 0]
        u = u / max(float(np.hypot(*u)), 1e-12)
        v = np.array([-u[1], u[0]])
        centres = q.mean(axis=1)
        if np.ptp(centres @ v) > np.ptp(centres @ u):    # u along the row: its lines' modules are joined along u
            u, v = v, -u
        s, t = q @ u, q @ v
        s0, s1, t0, t1 = s.min(1), s.max(1), t.min(1), t.max(1)
        x, y = q[..., 0], q[..., 1]
        area = .5 * np.abs((x * np.roll(y, -1, 1) - np.roll(x, -1, 1) * y).sum(1))
        framed = np.isclose((s1 - s0) * (t1 - t0), area, rtol=1e-6, atol=1e-8)
        out += [dict(points=q[i].tolist()) for i in np.flatnonzero(~framed)]
        if not framed.any():
            continue
        s0, s1, t0, t1 = (a[framed] for a in (s0, s1, t0, t1))
        order = np.lexsort((s0, np.round(t1, 3), np.round(t0, 3)))
        s0, s1, t0, t1 = s0[order], s1[order], t0[order], t1[order]
        # a run starts where the line changes or the gap to the module before is wider than the clamps'
        starts = np.flatnonzero(np.r_[True, (np.abs(np.diff(t0)) >= 1e-3) | (np.abs(np.diff(t1)) >= 1e-3)
                                      | (s0[1:] - s1[:-1] > ROW_JOIN)])
        a, b, c, d = s0[starts], np.maximum.reduceat(s1, starts), t0[starts], t1[starts]
        corners = np.stack([np.stack(pair, axis=-1) for pair in ((a, c), (b, c), (b, d), (a, d))], axis=1)
        out += [dict(points=ring.tolist()) for ring in corners[..., :1] * u + corners[..., 1:] * v]
    return out


def batches(modules, fill='#192d5a', stroke='#c6cbd6'):
    """The rows of a layer joined in native paths (plan_wiring.joined, the one way to do it)."""
    return joined(modules, fill, stroke)


class ModulePaths(QQuickItem):
    """A data object only. Qt owns all drawing nodes and their lifetimes."""
    modulesChanged = Signal()
    pathsChanged = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._modules = []
        self._paths = []
        self.uploads = 0

    @Property('QVariantList', notify=modulesChanged)
    def modules(self):
        return self._modules

    @modules.setter
    def modules(self, value):
        if value == self._modules:
            return
        self._modules = value
        self._paths = batches(value)
        self.uploads += 1
        self.modulesChanged.emit()
        self.pathsChanged.emit()

    @Property('QVariantList', notify=pathsChanged)
    def paths(self):
        return self._paths

    @Property('QVariantList', notify=pathsChanged)
    def preset(self):
        return self._paths

    @preset.setter
    def preset(self, value):
        """Paths already joined by the controller: nothing to prepare here; the same paths again draw nothing anew (a
        layer told with the others that did change, R598)."""
        if value == self._paths:
            return
        self._paths = value
        self.uploads += 1
        self.pathsChanged.emit()


class SoftwareHatch(QQuickPaintedItem):
    """Qt's software Shape renderer has no fillItem. Paint the same screen-space brush."""
    polygonsChanged = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._polygons = []
        self.setSmooth(False)

    @Property('QVariantList', notify=polygonsChanged)
    def polygons(self):
        return self._polygons

    @polygons.setter
    def polygons(self, values):
        self._polygons = values
        self.polygonsChanged.emit()
        self.update()

    def paint(self, painter):
        painter.setPen(Qt.NoPen)
        painter.setBrush(QBrush(QColor(PHOTO['exclusion']), Qt.BDiagPattern))
        for points in self._polygons:
            painter.drawPolygon(QPolygonF([QPointF(*point) for point in points]))


_registered = False


def register_paths():
    global _registered
    if not _registered:
        qmlRegisterType(ModulePaths, 'Meridiana.Plan.Paths', 1, 0, 'ModulePaths')
        qmlRegisterType(SoftwareHatch, 'Meridiana.Plan.Paths', 1, 0, 'SoftwareHatch')
        _registered = True
