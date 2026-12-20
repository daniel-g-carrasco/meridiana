"""Translate snapped scene points once at the double-precision federation origin."""
from math import dist, isfinite

from PySide6.QtCore import Property, QLocale, QObject, Signal, Slot

from meridiana_ifc.ruler import EPS, SPECS, Probe, Ruler, reading


class SceneRuler(QObject, Ruler):
    changed = Signal()

    def __init__(self, scene):
        super().__init__()
        self.scene = scene
        self.mode = "distance"
        self._rows = []
        self._editing = -1
        self._error = False

    def _scene_point(self, probe):
        x, y, z = probe.point
        a, b, c = self.scene.origin
        return [float(x-a), float(z-c), float(b-y)]

    @Property("QVariantList", notify=changed)
    def rows(self):
        return self._rows

    @Property("QVariantList", notify=changed)
    def draft(self):
        return [self._scene_point(p) for p in self.points]

    @Property(bool, notify=changed)
    def invalid(self):
        return self._error

    @Slot(str, result=str)
    def scale(self, mode):
        _, reference, unit, decimals = SPECS[mode]
        return reference + " · " + QLocale().toString(10.**-decimals, 'f', decimals) + " " + unit

    @Property(int, notify=changed)
    def editing(self):
        return self._editing

    @Slot(int)
    def edit(self, index):
        if 0 <= index < len(self.measures):
            record = self.measures[index]
            self.mode = record.mode
            self.points = list(record.points[:-1])
            self._editing = index
            self.changed.emit()

    @Slot()
    def cancel(self):
        self._editing = -1
        self._clear()
        self._error = False
        self.changed.emit()

    @Slot()
    def reset(self):
        Ruler.reset(self)
        self._rows.clear()
        self.cancel()

    @Slot()
    def back(self):
        if self._editing >= 0:
            self.cancel()
            return
        if not self.points and self.measures and self.measures[-1].mode == self.mode:
            self.points = list(self.measures.pop().points)
            self._rows.pop()
        if self.points:
            self.points.pop()
        self._error = False
        self.changed.emit()

    @Slot(str, "QVariantMap")
    def place(self, mode, hit):
        if mode not in SPECS or self.scene.origin is None:
            return
        token = hit.get("token")
        layer = next((v for v in self.scene.layers if v.model.token == token), None)
        if layer is None or hit["index"] in layer.hidden:
            return
        x, up, south = hit["point"]
        a, b, c = self.scene.origin
        point = float(a+x), float(b-south), float(c+up)
        if not all(map(isfinite, point)):
            return
        if mode != self.mode:
            self._clear()
            self.mode = mode
        if self.points and dist(point, self.points[-1].point) <= EPS:
            return
        if mode == "area" and len(self.points) >= 3 and dist(point, self.points[0].point) <= EPS:
            self.finish()
            return
        self._place(Probe(point, hit["kind"]))
        self._error = False
        if self._editing >= 0 or len(self.points) == SPECS[mode][0]:
            self.finish()
        else:
            self.changed.emit()

    def restore(self, measurements):
        self.reset()
        for mode, points, result in measurements:
            self.mode, self.points = mode, points
            self._record(result)
        self.changed.emit()

    def _record(self, result):
        row = dict(result, points=self.draft, kinds=[p.kind for p in self.points])
        if self._editing >= 0:
            self._rows[self._editing] = row
            self.measures[self._editing].points = tuple(self.points)
            self._editing = -1
            self._clear()
        else:
            self._rows.append(row)
            super().finish(self.mode == "area")

    @Slot()
    def finish(self):
        result = reading(self.mode, self.points)
        if result is None:
            if self._editing >= 0:
                self.points = list(self.measures[self._editing].points[:-1])
            self._error = True
        else:
            self._record(result)
            self._error = False
        self.changed.emit()
