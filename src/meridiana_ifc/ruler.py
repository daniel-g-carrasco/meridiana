"""One metric ruler for plan, model and IFC views. Points are east, north, up in metres."""
from __future__ import annotations

import math
from dataclasses import dataclass, replace

Point3 = tuple[float, float, float]
Edge3 = tuple[Point3, Point3]

EPS = 1e-9
LEVEL = 0.005           # a span whose ends differ by less than this in height is level (it shows as 0,00)


def _sub(a, b) -> Point3:
    return a[0] - b[0], a[1] - b[1], a[2] - b[2]


@dataclass(frozen=True)
class Span:
    length: float              # the true length, metres
    plan: float                # its length in plan
    rise: float                # height of the end over the start (negative when it goes down)
    slope: float               # degrees from the horizontal, 0 to 90
    percent: float | None      # the slope in percent; None for a vertical span
    bearing: float | None      # degrees from North, clockwise; None when it has no length in plan

    @property
    def level(self) -> bool:
        return abs(self.rise) < LEVEL


def span(a, b) -> Span:
    d = _sub(b, a)
    plan = math.hypot(d[0], d[1])
    length = math.hypot(plan, d[2])
    slope = math.degrees(math.atan2(abs(d[2]), plan))
    percent = abs(d[2]) / plan * 100.0 if plan > EPS else None
    bearing = None
    if plan > EPS:
        bearing = math.degrees(math.atan2(d[0], d[1])) % 360.0
        bearing = 0.0 if bearing >= 360.0 else bearing          # -1e-17 % 360 is 360.0
    return Span(length, plan, d[2], 0.0 if length < EPS else slope, percent, bearing)


def totals(points, closed: bool = False) -> tuple[float, float]:
    """(true length, length in plan) of the path through `points`, back to the first one when `closed`."""
    pts = list(points)
    pairs = list(zip(pts, pts[1:] + (pts[:1] if closed and len(pts) > 2 else []), strict=False))
    spans = [span(a, b) for a, b in pairs]
    return sum(s.length for s in spans), sum(s.plan for s in spans)


def plan_area(points) -> float:
    """Shoelace relative to the first point, even when the drawing is far from zero."""
    pts = list(points)
    if len(pts) < 3:
        return 0.0
    x, y = pts[0][:2]
    return abs(math.fsum((a[0]-x)*(b[1]-y) - (a[1]-y)*(b[0]-x)
                         for a, b in zip(pts, pts[1:], strict=False))) / 2


@dataclass(frozen=True)
class Probe:
    """The point under the pointer, as a view found it (state, section 2.3)."""
    point: Point3
    kind: str = "free"                   # vertex, midpoint, edge, intersection, perpendicular, face, free
    edge: tuple[Point3, Point3] | None = None
    normal: Point3 | None = None         # of the face under the point
    exact: bool = True                   # False when the coordinates are the 3D view's hit (float32)
    ray: tuple[Point3, Point3] | None = None     # the pointer's ray (origin, direction), only in the 3D view
    guides: tuple = ()                   # the view's guides (the plan's polar ones): snapping.Guide or dicts
    # the height mode's top, on the foot's vertical, keeps the point it took its height from (the vertex snapped, the
    # surface under the pointer): the dotted line of the reference, never the measure
    source: Point3 | None = None


@dataclass
class Measure:
    id: int
    mode: str
    points: tuple                        # of Probe
    closed: bool = False

    def spans(self) -> list:
        pts = [p.point for p in self.points]
        pairs = list(zip(pts, pts[1:], strict=False)) + ([(pts[-1], pts[0])] if self.closed else [])
        return [span(a, b) for a, b in pairs]


class Ruler:
    """The project and standalone viewers share point capture, selection and measurement records."""

    def __init__(self):
        self.measures: list[Measure] = []
        self.selected: set[int] = set()
        self._next_id = 1
        self._clear()

    def _clear(self):
        self.points: list[Probe] = []

    def _place(self, p: Probe):
        self.points.append(replace(p, ray=None, guides=()))

    def finish(self, closed: bool = False):
        if len(self.points) >= (1 if self.mode in ("point", "elevation") else 2):
            self.measures.append(Measure(self._next_id, self.mode, tuple(self.points), closed))
            self._next_id += 1
        self._clear()

    def select(self, ids, add: bool = False):
        known = {m.id for m in self.measures}
        chosen = {i for i in ids if i in known}
        self.selected = (self.selected | chosen) if add else chosen

    def choose(self, measure_id: int, modifiers=frozenset()) -> None:
        """A click on a measurement made, by the rule of the selection (docs/quick/regole.md, R529): alone it is the
        only one chosen, with Shift it is added, with Ctrl it is added or taken away."""
        if measure_id not in {m.id for m in self.measures}:
            return
        if "ctrl" in modifiers:
            self.selected = self.selected ^ {measure_id}
        else:
            self.select([measure_id], add="shift" in modifiers)

    def reset(self) -> None:
        """Another project in hand: the measurement in hand and those made go (they are of the project before)."""
        self._clear()
        self.remove_all()

    def remove_selected(self) -> int:
        before = len(self.measures)
        self.measures = [m for m in self.measures if m.id not in self.selected]
        self.selected = set()
        return before - len(self.measures)

    def remove_all(self) -> int:
        n = len(self.measures)
        self.measures, self.selected = [], set()
        return n


# Fixed display increments, independent of file units. The angle is at the second point.
SPECS = {
    "point": (1, "XYZ IFC", "m", 3),
    "distance": (2, "3D", "m", 3),
    "elevation": (1, "Z IFC", "m", 3),
    "angle": (3, "ABC 3D", "°", 2),
    "area": (None, "A 3D", "m²", 3),
}


def _area(points):
    """Project a simple, planar ring to its own orthonormal frame. Reject warped rings."""
    import numpy as np
    from shapely import Polygon

    local = np.asarray(points, dtype=float) - points[0]
    axis = local[np.argmax(np.linalg.norm(local, axis=1))]
    length = np.linalg.norm(axis)
    if length <= EPS:
        return None
    u = axis / length
    normals = np.cross(u, local)
    normal = normals[np.argmax(np.linalg.norm(normals, axis=1))]
    length = np.linalg.norm(normal)
    if length <= EPS:
        return None
    normal /= length
    if np.max(np.abs(local @ normal)) > 1e-4:
        return None
    projected = np.column_stack((local @ u, local @ np.cross(normal, u)))
    return plan_area(projected) if Polygon(projected).is_valid else None


def reading(mode, probes):
    count, reference, unit, decimals = SPECS[mode]
    points = [p.point for p in probes]
    if (count and len(points) != count) or (count is None and len(points) < 3):
        return None
    if mode == "point":
        values = list(points[0])
    elif mode == "elevation":
        values = [points[0][2]]
    elif mode == "distance":
        values = [span(*points).length]
    elif mode == "angle":
        a, b, c = points
        u, v = _sub(a, b), _sub(c, b)
        if min(math.hypot(*u), math.hypot(*v)) <= EPS:
            return None
        cross = [u[i-1]*v[i] - v[i-1]*u[i] for i in range(3)]
        values = [math.degrees(math.atan2(math.hypot(*cross), sum(x*y for x,y in zip(u,v,strict=True))))]
    else:
        area = _area(points)
        if area is None:
            return None
        values = [area]
    return dict(mode=mode, values=values, reference=reference, unit=unit,
                decimals=decimals, step=10.**-decimals)
