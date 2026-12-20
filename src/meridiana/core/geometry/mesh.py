"""Geometry for the 3D view, without Qt: triangles for buildings and roof pitches, and the instance table
of the modules. The view (ui/view3d.py) only uploads what comes out of here.

Axes: the model has x East, y North, z up (geo.py); Qt Quick 3D has y up and looks down -z, so a model
point (x, y, z) is drawn at (x, z, -y). A module is the built-in "#Cube" (100 units a side) scaled to its
size, turned to face its azimuth and tilted, as Qt's instance table wants it: three rows of a 3x4
transform, a colour and a custom vector, 20 floats per module.
"""

from __future__ import annotations

import math
from collections.abc import Callable

import numpy as np

from . import geo

Point = tuple[float, float]
WALL = (0.85, 0.83, 0.79)
ROOF_FLAT = (0.72, 0.71, 0.69)
ROOF_PITCH = (0.66, 0.36, 0.28)
MODULE = (0.10, 0.16, 0.30)
MODULE_SELECTED = (1.00, 0.66, 0.10)
OBSTACLE = (0.56, 0.57, 0.60)
TREE = (0.31, 0.47, 0.27)


def to_qt(x: float, y: float, z: float) -> tuple[float, float, float]:
    return x, z, -y


def signed_area(ring: list[Point]) -> float:
    return 0.5 * sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(ring, ring[1:] + ring[:1], strict=True))


def triangulate(ring: list[Point]) -> list[tuple[int, int, int]]:
    """Ear clipping of a simple polygon (no holes): triangles as indices into `ring`, counter-clockwise."""
    n = len(ring)
    if n < 3:
        return []
    idx = list(range(n))
    if signed_area(ring) < 0:
        idx.reverse()

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    def inside(p, a, b, c):
        return cross(a, b, p) >= -1e-12 and cross(b, c, p) >= -1e-12 and cross(c, a, p) >= -1e-12

    out = []
    guard = 0
    while len(idx) > 3 and guard < 10 * n * n:
        guard += 1
        m = len(idx)
        for k in range(m):
            i0, i1, i2 = idx[(k - 1) % m], idx[k], idx[(k + 1) % m]
            a, b, c = ring[i0], ring[i1], ring[i2]
            if cross(a, b, c) <= 1e-12:
                continue                      # reflex or degenerate corner: not an ear
            if any(inside(ring[j], a, b, c) for j in idx if j not in (i0, i1, i2)):
                continue
            out.append((i0, i1, i2))
            del idx[k]
            break
        else:
            break                             # no ear found (a self-touching outline): stop, do not loop
    if len(idx) == 3:
        out.append(tuple(idx))
    return out


def _normal(p0, p1, p2):
    u = np.subtract(p1, p0)
    v = np.subtract(p2, p0)
    n = np.cross(u, v)
    length = np.linalg.norm(n)
    return n / length if length > 0 else np.array([0.0, 1.0, 0.0])


def _triangle(acc, a, b, c, colour, towards) -> None:
    """One triangle whose normal points to the side of `towards` (a Qt-axes vector): roofs face up, walls
    face out; the winding is swapped when needed, so lighting and culling agree. `acc` holds the lists of
    positions, normals and colours."""
    pos, nor, col = acc
    qa, qb, qc = to_qt(*a), to_qt(*b), to_qt(*c)
    n = _normal(qa, qb, qc)
    if float(np.dot(n, towards)) < 0:
        qb, qc = qc, qb
        n = -n
    for q in (qa, qb, qc):
        pos.append(q)
        nor.append(n)
        col.append(colour)


def _arrays(pos, nor, col) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    if not pos:
        empty = np.zeros((0, 3), dtype=np.float32)
        return empty, empty, empty
    return (np.asarray(pos, dtype=np.float32), np.asarray(nor, dtype=np.float32), np.asarray(col, dtype=np.float32))


def prism_triangles(ring: list[Point], z0: float, z1: float, colour=OBSTACLE) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """A vertical prism, its top and its sides: an obstacle on a roof, a parapet, a tree."""
    acc = ([], [], [])
    ring = [tuple(map(float, q)) for q in ring]
    up = np.array([0.0, 1.0, 0.0])
    for i0, i1, i2 in triangulate(ring):
        _triangle(acc, (*ring[i0], z1), (*ring[i1], z1), (*ring[i2], z1), colour, up)
    ccw = signed_area(ring) > 0
    for a, b in zip(ring, ring[1:] + ring[:1], strict=True):
        dx, dy = b[0] - a[0], b[1] - a[1]
        out = np.array(to_qt(*((dy, -dx) if ccw else (-dy, dx)), 0.0))
        _triangle(acc, (a[0], a[1], z0), (b[0], b[1], z0), (b[0], b[1], z1), colour, out)
        _triangle(acc, (a[0], a[1], z0), (b[0], b[1], z1), (a[0], a[1], z1), colour, out)
    return _arrays(*acc)


def path_triangles(ring, surface, thickness: float, colour, railing: bool = False):
    """A thin continuous band following a roof, with optional rails above its outer edges."""
    acc = ([], [], [])
    ring = [tuple(map(float, q)) for q in ring]
    up = np.array([0.0, 1.0, 0.0])
    for i0, i1, i2 in triangulate(ring):
        a, b, c = ((ring[i][0], ring[i][1], surface(*ring[i]) + thickness) for i in (i0, i1, i2))
        _triangle(acc, a, b, c, colour, up)
    for a, b in zip(ring, ring[1:] + ring[:1], strict=True):
        za, zb = surface(*a), surface(*b)
        out = np.array(to_qt(b[1] - a[1], a[0] - b[0], 0.0))
        _triangle(acc, (*a, za), (*b, zb), (*b, zb + thickness), colour, out)
        _triangle(acc, (*a, za), (*b, zb + thickness), (*a, za + thickness), colour, out)
    if railing:
        segments = []
        for a, b in zip(ring, ring[1:] + ring[:1], strict=True):
            za, zb = surface(*a) + thickness + 0.9, surface(*b) + thickness + 0.9
            segments.append((to_qt(*a, za), to_qt(*b, zb)))
            for point, z in ((a, za), (b, zb)):
                segments.append((to_qt(*point, z - 0.9), to_qt(*point, z)))
        rails = ribbons(np.asarray(segments), 0.05, (0.42, 0.46, 0.50))
        return tuple(np.concatenate(values) for values in zip(_arrays(*acc), rails, strict=True))
    return _arrays(*acc)


def rgb(hex_: str) -> tuple[float, float, float]:
    """A colour of the theme ("#rrggbb") as the 0-1 floats of the vertex colours and of the instance table."""
    h = hex_.lstrip("#")[:6]
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def building_triangles(footprint: list[Point], pitches, colours: dict | None = None, base: float = 0.0, *,
                       flat_slope: float = 5.0
                       ) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Positions, normals and colours (each N x 3, float32, Qt axes) of the walls and the roof pitches.
    `pitches` are roofs.Pitch: a wall rises from `base` (R453: the ground, or the height the body stands at) to the
    roof surface along its side, ridge ends included.
    `colours` ("wall", "roof", "roof_flat", as "#rrggbb" or 0-1 floats) replace the defaults: the selected
    building's, tinted."""
    pos, nor, col = [], [], []
    colours = colours or {}

    def given(key, default):
        c = colours.get(key, default)
        return rgb(c) if isinstance(c, str) else tuple(c)
    wall, roof, flat = given("wall", WALL), given("roof", ROOF_PITCH), given("roof_flat", ROOF_FLAT)

    def tri(a, b, c, colour, towards):
        _triangle((pos, nor, col), a, b, c, colour, towards)

    up = np.array([0.0, 1.0, 0.0])
    for p in pitches:
        colour = flat if p.tilt <= flat_slope + 1e-9 else roof      # a flat roof up to model.flat_slope
        ring = [tuple(map(float, q)) for q in p.ring]
        for i0, i1, i2 in triangulate(ring):
            a, b, c = ((ring[i][0], ring[i][1], p.z(*ring[i])) for i in (i0, i1, i2))
            tri(a, b, c, colour, up)
            if getattr(pitches, "open", False):
                tri(a, c, b, colour, -up)           # R281: a canopy's roof is seen from under it too
    if getattr(pitches, "open", False):
        return _arrays(pos, nor, col)               # R281: no walls, it stands on its columns (obstacle_prisms)

    roof_z = roof_heights(pitches)
    ring = [tuple(map(float, q)) for q in footprint]
    ccw = signed_area(ring) > 0
    for a, b in zip(ring, ring[1:] + ring[:1], strict=True):
        top = [a, *_roof_stops(pitches, a, b), b]
        dx, dy = b[0] - a[0], b[1] - a[1]
        nx, ny = (dy, -dx) if ccw else (-dy, dx)            # the side's outward normal, any outline shape
        out = np.array(to_qt(nx, ny, 0.0))
        for p0, p1 in zip(top, top[1:], strict=False):
            z0, z1 = roof_z(*p0), roof_z(*p1)
            tri((p0[0], p0[1], base), (p1[0], p1[1], base), (p1[0], p1[1], z1), wall, out)
            tri((p0[0], p0[1], base), (p1[0], p1[1], z1), (p0[0], p0[1], z0), wall, out)
    for p0, p1, low0, low1, top0, top1, nx, ny in step_walls(pitches):
        out = np.array(to_qt(nx, ny, 0.0))
        tri((*p0, low0), (*p1, low1), (*p1, top1), wall, out)
        tri((*p0, low0), (*p1, top1), (*p0, top0), wall, out)
    return _arrays(pos, nor, col)


# what a model's outline and its pitches may differ by: the IFC reader joins and simplifies them (ifc_read._outline)
ROOF_TOLERANCE = 0.06


def _closest_on_ring(ring, x: float, y: float) -> tuple[float, float, float]:
    """The point of a plan polygon closest to (x, y): (distance, its x, its y), the point itself when inside."""
    inside = False
    best = (math.inf, x, y)
    for a, b in zip(ring, ring[1:] + ring[:1], strict=True):
        ax, ay, bx, by = float(a[0]), float(a[1]), float(b[0]), float(b[1])
        if (ay > y) != (by > y) and x < ax + (y - ay) * (bx - ax) / (by - ay):
            inside = not inside
        dx, dy = bx - ax, by - ay
        d2 = dx * dx + dy * dy
        t = 0.0 if d2 <= 0.0 else max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / d2))
        qx, qy = ax + t * dx, ay + t * dy
        d = math.hypot(x - qx, y - qy)
        if d < best[0]:
            best = (d, qx, qy)
    return (0.0, x, y) if inside else best


def _roof_z(pitches, x: float, y: float) -> float:
    """The height of the roof at a point of the outline: the highest pitch that reaches it, or else the nearest pitch
    at its closest point. Never a plane prolonged beyond its own outline: a steep pitch prolonged stands tens of metres
    up (R14, a sports hall of 12 m whose walls reached 50,86 m through its pitch of 54 degrees)."""
    return roof_heights(pitches)(x, y)


# a box's distance is a lower bound of the distance to the ring inside it, but the closest point on a side is computed
# (a + t (b - a)) and may stand a rounding off its box: the bound is trusted only beyond this margin, far above it
_BOX_MARGIN = 1e-6


def roof_heights(pitches) -> Callable[[float, float], float]:
    """_roof_z for many points of the same roof, the same heights with fewer sums: the pitches' sides made floats once,
    and a pitch whose box is farther than the tolerance and than the nearest pitch found so far is left out, since it
    could change neither the highest nor the nearest (the pitches still taken in their order, so that a tie between
    the nearest goes the same way). The selection's outline of a model's body of 196 corners and 19 pitches asked
    3.724 distances to whole rings."""
    rings = []
    for p in pitches:
        pts = [(float(q[0]), float(q[1])) for q in p.ring]
        sides = [(ax, ay, bx, by, bx - ax, by - ay) for (ax, ay), (bx, by) in zip(pts, pts[1:] + pts[:1], strict=True)]
        xs, ys = [q[0] for q in pts], [q[1] for q in pts]
        box = (min(xs), min(ys), max(xs), max(ys)) if pts else (math.inf, math.inf, -math.inf, -math.inf)
        rings.append((p, sides, box))

    def closest(sides, x, y):
        # _closest_on_ring, sum for sum
        inside = False
        best = (math.inf, x, y)
        for ax, ay, bx, by, dx, dy in sides:
            if (ay > y) != (by > y) and x < ax + (y - ay) * (bx - ax) / (by - ay):
                inside = not inside
            d2 = dx * dx + dy * dy
            t = 0.0 if d2 <= 0.0 else max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / d2))
            qx, qy = ax + t * dx, ay + t * dy
            d = math.hypot(x - qx, y - qy)
            if d < best[0]:
                best = (d, qx, qy)
        return (0.0, x, y) if inside else best

    def at(x: float, y: float) -> float:
        best = None
        nearest = (math.inf, 0.0)
        for p, sides, (x0, y0, x1, y1) in rings:
            bound = math.hypot(max(x0 - x, 0.0, x - x1), max(y0 - y, 0.0, y - y1))
            if bound > ROOF_TOLERANCE + _BOX_MARGIN and (best is not None or bound > nearest[0] + _BOX_MARGIN):
                continue
            d, qx, qy = closest(sides, x, y)
            z = p.z(qx, qy)
            if d <= ROOF_TOLERANCE:
                best = z if best is None else max(best, z)
            if d < nearest[0]:
                nearest = (d, z)
        if best is not None:
            return best
        return nearest[1] if rings else 0.0
    return at


def _roof_stops(pitches, a, b) -> list[tuple[float, float]]:
    """Where the roof's profile bends along the outline's side a-b, in order from a: the corners of the pitches on the
    side or close by, and where the side crosses a pitch's edge. A wall rising straight from a to b under a ridge that
    ends on the side leaves a triangle of sky under it (R408: the ridge's corner lay a tenth of a millimetre off the side,
    rounded when it was drawn)."""
    length = math.dist(a, b)
    if length < 1e-9:
        return []
    ux, uy = (b[0] - a[0]) / length, (b[1] - a[1]) / length
    found: dict = {}

    def add(s, point):
        if 1e-6 < s < length - 1e-6:
            found[round(s, 4)] = point
    for p in pitches:
        ring = [(float(q[0]), float(q[1])) for q in p.ring]
        for c, d in zip(ring, ring[1:] + ring[:1], strict=True):
            s = (c[0] - a[0]) * ux + (c[1] - a[1]) * uy
            off = (c[0] - a[0]) * uy - (c[1] - a[1]) * ux
            if abs(off) <= ROOF_TOLERANCE:
                add(s, c)                   # the corner itself: the wall meets the roof where the roof is
            ex, ey = d[0] - c[0], d[1] - c[1]
            den = ux * ey - uy * ex
            if abs(den) > 1e-9:
                t = ((c[0] - a[0]) * uy - (c[1] - a[1]) * ux) / den
                if 0.0 < t < 1.0:
                    q = (c[0] + t * ex, c[1] + t * ey)
                    add((q[0] - a[0]) * ux + (q[1] - a[1]) * uy, q)
    # and where two pitches that both reach the side change places as the higher one
    if 1 < len(pitches) <= 40:
        heights = [(p.z(*a), p.z(*b)) for p in pitches]
        for i in range(len(pitches)):
            for j in range(i + 1, len(pitches)):
                d0, d1 = heights[i][0] - heights[j][0], heights[i][1] - heights[j][1]
                if d0 * d1 >= 0.0:
                    continue
                s = length * d0 / (d0 - d1)
                q = (a[0] + ux * s, a[1] + uy * s)
                if _closest_on_ring(pitches[i].ring, *q)[0] <= ROOF_TOLERANCE \
                        and _closest_on_ring(pitches[j].ring, *q)[0] <= ROOF_TOLERANCE:
                    add(s, q)
    # corners within a few centimetres of each other are one bend
    out: list = []
    for s in sorted(found):
        if out and s - out[-1][0] < ROOF_TOLERANCE / 3:
            continue
        out.append((s, found[s]))
    return [q for _s, q in out]


def wall_gap(footprint, pitches, samples: int = 6) -> float:
    """How far, at most, the walls drawn along the outline stop under the roof that reaches it, in metres: 0 when no sky
    shows between a wall and a pitch. Measured on the triangles building_triangles draws, so that it says what is seen;
    the bench and the tests ask it. Sides shorter than 15 cm are left out: the reader's outlines have steps of a few
    centimetres where two levels meet, and nothing can be seen through them."""
    if getattr(pitches, "open", False) or not pitches:
        return 0.0
    pos = building_triangles(footprint, pitches)[0].reshape(-1, 3, 3)
    tris = []
    for t in pos:
        xs, ys, zs = t[:, 0].astype(float), -t[:, 2].astype(float), t[:, 1].astype(float)
        area = abs((xs[1] - xs[0]) * (ys[2] - ys[0]) - (xs[2] - xs[0]) * (ys[1] - ys[0]))
        if area < 1e-3:
            tris.append((xs, ys, zs))
    ring = [tuple(map(float, q)) for q in footprint]
    worst = 0.0
    for a, b in zip(ring, ring[1:] + ring[:1], strict=True):
        length = math.dist(a, b)
        if length < 0.15:
            continue
        ux, uy = (b[0] - a[0]) / length, (b[1] - a[1]) / length
        stops = [0.0, *[(q[0] - a[0]) * ux + (q[1] - a[1]) * uy for q in _roof_stops(pitches, a, b)], length]
        spots = {length * (k + 0.5) / samples for k in range(samples)} | {min(max(s, 0.01), length - 0.01) for s in stops}
        # a wall may bend to a pitch's corner a few centimetres off the side's line
        side = [t for t in tris if max(abs((t[0][i] - a[0]) * uy - (t[1][i] - a[1]) * ux) for i in range(3))
                < ROOF_TOLERANCE * 1.1]
        for s in spots:
            x, y = a[0] + ux * s, a[1] + uy * s
            roof = None
            for p in pitches:
                d, qx, qy = _closest_on_ring(p.ring, x, y)
                if d <= ROOF_TOLERANCE:
                    z = p.z(qx, qy)
                    roof = z if roof is None else max(roof, z)
            if roof is None:
                continue
            top = None
            for xs, ys, zs in side:
                along = [(xs[i] - a[0]) * ux + (ys[i] - a[1]) * uy for i in range(3)]
                for i in range(3):
                    j = (i + 1) % 3
                    lo, hi = along[i], along[j]
                    if min(lo, hi) - 1e-4 <= s <= max(lo, hi) + 1e-4:
                        f = 0.0 if abs(hi - lo) < 1e-6 else (s - lo) / (hi - lo)
                        z = float(zs[i]) + f * (float(zs[j]) - float(zs[i])) if abs(hi - lo) >= 1e-6 else max(zs[i], zs[j])
                        top = z if top is None else max(top, z)
            worst = max(worst, roof - (top if top is not None else 0.0))
    return round(max(worst, 0.0), 3)


def step_walls(pitches) -> list[tuple]:
    """Where a pitch stands above the one beside it, the vertical band between them: (a, b, low at a, low at b, high at
    a, high at b, outward x, outward y) for each stretch. The outline's walls are drawn apart; these are what closes a
    roof of several levels, which otherwise shows the sky through its steps. Empty on a roof whose pitches meet."""
    out: list[tuple] = []
    if len(pitches) < 2:
        return out
    rings = [[(float(q[0]), float(q[1])) for q in p.ring] for p in pitches]
    for i, p in enumerate(pitches):
        ring = rings[i]
        ccw = signed_area(ring) > 0
        others = [(j, rings[j], pitches[j]) for j in range(len(pitches)) if j != i]
        corners = {q for _j, r, _p in others for q in r}
        for a, b in zip(ring, ring[1:] + ring[:1], strict=True):
            length = math.dist(a, b)
            if length < 1e-6:
                continue
            nx, ny = (b[1] - a[1]) / length, (a[0] - b[0]) / length
            if not ccw:
                nx, ny = -nx, -ny
            # the side is cut where a neighbour's corner stands on it, or close by (the reader's cuts leave a centimetre)
            stops = []
            for c in corners:
                t = ((c[0] - a[0]) * (b[0] - a[0]) + (c[1] - a[1]) * (b[1] - a[1])) / (length * length)
                if 0.0 < t < 1.0:
                    e = (a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1]))
                    if math.dist(c, e) <= ROOF_TOLERANCE:
                        stops.append(e)
            points = [a, *sorted(stops, key=lambda c: math.dist(a, c)), b]
            for p0, p1 in zip(points, points[1:], strict=False):
                if math.dist(p0, p1) < 0.01:
                    continue
                mx, my = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2
                qx, qy = mx + nx * ROOF_TOLERANCE * 1.2, my + ny * ROOF_TOLERANCE * 1.2
                beside = [(o.z(mx, my), o) for _j, r, o in others if _closest_on_ring(r, qx, qy)[0] == 0.0]
                if not beside:
                    continue
                low = max(beside, key=lambda v: v[0])[1]
                top0, top1, low0, low1 = p.z(*p0), p.z(*p1), low.z(*p0), low.z(*p1)
                if max(top0 - low0, top1 - low1) <= 0.01:
                    continue
                out.append((p0, p1, min(low0, top0), min(low1, top1), top0, top1, nx, ny))
    return out


# The outline of what is selected or under the pointer in 3D (Daniel, 23/10/2026: the selection «si schiarisce
# solamente», «andrebbero evidenziati i bordi esterni»): its edges as segments, (M, 2, 3) in Qt axes, drawn as
# ribbons a few pixels wide (ribbons below): Qt Quick 3D draws its lines one pixel wide with Direct3D.

def _segments(points) -> np.ndarray:
    pts = [to_qt(*q) for q in points]
    return np.array([[a, b] for a, b in zip(pts, pts[1:] + pts[:1], strict=True)], dtype=np.float64).reshape(-1, 2, 3)


def ring_edges(points3d) -> np.ndarray:
    """A closed ring of model points (x, y, z) as segments."""
    return _segments([tuple(map(float, q)) for q in points3d])


def prism_edges(ring: list[Point], z0: float, z1: float) -> np.ndarray:
    """The edges of a vertical prism: its foot, its top and its corners."""
    ring = [tuple(map(float, q)) for q in ring]
    verticals = np.array([[to_qt(x, y, z0), to_qt(x, y, z1)] for x, y in ring], dtype=np.float64).reshape(-1, 2, 3)
    return np.concatenate([ring_edges([(x, y, z0) for x, y in ring]), ring_edges([(x, y, z1) for x, y in ring]),
                           verticals])


def building_edges(footprint: list[Point], pitches, base: float = 0.0) -> np.ndarray:
    """The edges of a building: its foot (at `base`), the corners up to the roof, the outline of each pitch (the
    eaves, the ridges, the hips)."""
    ring = [tuple(map(float, q)) for q in footprint]
    roof_z = roof_heights(pitches)
    parts = [] if getattr(pitches, "open", False) else [      # R281: a canopy has no walls, only its roof
        ring_edges([(x, y, base) for x, y in ring]),
        np.array([[to_qt(x, y, base), to_qt(x, y, roof_z(x, y))] for x, y in ring],
                 dtype=np.float64).reshape(-1, 2, 3)]
    for p in pitches:
        parts.append(ring_edges([(float(x), float(y), p.z(float(x), float(y))) for x, y in p.ring]))
    return np.concatenate(parts) if parts else np.zeros((0, 2, 3))


def module_edges(m, along: float, across: float, thickness: float = 0.035, *, midplane=False) -> np.ndarray:
    """The outline where module_table draws it, on the top face or the layout's midplane."""
    mat, (tx, ty, tz) = _module_transform(m, along, across, thickness)
    face = 0 if midplane else 50
    corners = [mat @ np.array(c) + (tx, ty, tz)
               for c in ((-50, face, -50), (50, face, -50), (50, face, 50), (-50, face, 50))]
    return np.array([[a, b] for a, b in zip(corners, corners[1:] + corners[:1], strict=True)], dtype=np.float64)


def ribbons(segments: np.ndarray, width: float, colour) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Each segment as a square tube `width` across (positions, normals and colours of its triangles, as
    building_triangles gives them), a little longer than the segment so that the corners close."""
    segs = np.asarray(segments, dtype=np.float64).reshape(-1, 2, 3)
    if len(segs) == 0 or width <= 0:
        empty = np.zeros((0, 3), dtype=np.float32)
        return empty, empty, empty
    h = width / 2
    a, b = segs[:, 0], segs[:, 1]
    d = b - a
    n = np.linalg.norm(d, axis=1, keepdims=True)
    keep = n[:, 0] > 1e-9
    a, b, d, n = a[keep], b[keep], d[keep], n[keep]
    d = d / n
    a, b = a - d * h, b + d * h
    up = np.tile([0.0, 1.0, 0.0], (len(d), 1))
    side = np.where((np.abs(d[:, 1]) > 0.99)[:, None], np.tile([1.0, 0.0, 0.0], (len(d), 1)), up)
    u = np.cross(d, side)
    u /= np.linalg.norm(u, axis=1, keepdims=True)
    v = np.cross(d, u)
    offsets = [(u + v), (u - v), (-u - v), (-u + v)]           # the four long edges of the tube
    quads = []
    for k in range(4):
        o0, o1 = offsets[k] * h, offsets[(k + 1) % 4] * h
        normal = o0 + o1
        normal /= np.linalg.norm(normal, axis=1, keepdims=True)
        p00, p01, p10, p11 = a + o0, a + o1, b + o0, b + o1
        quads.append((p00, p10, p11, normal))
        quads.append((p00, p11, p01, normal))
    pos = np.concatenate([np.stack([q[0], q[1], q[2]], axis=1) for q in quads]).reshape(-1, 3)
    nor = np.concatenate([np.repeat(q[3][:, None, :], 3, axis=1) for q in quads]).reshape(-1, 3)
    col = np.tile(np.asarray(colour, dtype=np.float64), (len(pos), 1))
    return pos.astype(np.float32), nor.astype(np.float32), col.astype(np.float32)


RING_SEGMENTS = 48


def ring(radius: float = 1.0, axis: int = 1, segments: int = RING_SEGMENTS) -> np.ndarray:
    """A circle as `segments` segments (M, 2, 3) in Qt axes, in the plane across the axis `axis` (0 x, 1 y, 2 z),
    counter-clockwise seen from the end of that axis, closed exactly. The ring of the pivot's cross-hair; theme B's
    rotation handles are the same circle."""
    b, c = (axis + 1) % 3, (axis + 2) % 3
    t = np.linspace(0.0, 2 * math.pi, segments + 1)
    pts = np.zeros((segments + 1, 3))
    pts[:, b] = radius * np.cos(t)
    pts[:, c] = radius * np.sin(t)
    pts[-1] = pts[0]
    return np.stack([pts[:-1], pts[1:]], axis=1)


def rings(width: float, colour, radius: float = 1.0, segments: int = RING_SEGMENTS
          ) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Three orthogonal rings, one across each axis, as square tubes `width` across (ribbons): Autodesk's «ball with
    three belts», which makes any rotation of the view perceivable (Safe 3D Navigation, 2008)."""
    return ribbons(np.concatenate([ring(radius, axis, segments) for axis in range(3)]), width, colour)


def ring_bands(width: float, colour, radius: float = 1.0, segments: int = RING_SEGMENTS
               ) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """The same three circles as flat bands `width` across, each in its own plane (two triangles per segment, the
    normals along the axis): what the tubes stand on as their halo, drawn dark and translucent."""
    pos, nor = [], []
    for axis in range(3):
        inner = ring(radius - width / 2, axis, segments)
        outer = ring(radius + width / 2, axis, segments)
        i0, i1, o0, o1 = inner[:, 0], inner[:, 1], outer[:, 0], outer[:, 1]
        pos.append(np.stack([i0, o0, o1, i0, o1, i1], axis=1).reshape(-1, 3))
        normal = np.zeros(3)
        normal[axis] = 1.0
        nor.append(np.tile(normal, (segments * 6, 1)))
    pos, nor = np.concatenate(pos), np.concatenate(nor)
    col = np.tile(np.asarray(colour, dtype=np.float64), (len(pos), 1))
    return pos.astype(np.float32), nor.astype(np.float32), col.astype(np.float32)


# the gizmo of Move and Rotate (task 16b; gizmo.py says where its handles are): solids turned about an axis, in Qt
# axes, one unit long (the view scales the unit to a length on the screen), white (the material gives the colour)

def _axes_of(direction) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    d = np.asarray(direction, dtype=np.float64)
    d = d / np.linalg.norm(d)
    helper = np.array([0.0, 1.0, 0.0]) if abs(d[1]) < 0.9 else np.array([1.0, 0.0, 0.0])
    u = np.cross(d, helper)
    u /= np.linalg.norm(u)
    return d, u, np.cross(d, u)


def lathe(direction, profile, segments: int = 16, closed: bool = False,
          colour=(1.0, 1.0, 1.0)) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """A solid turned about the axis `direction` through the origin: `profile` is the list of (t, r), t along the
    axis and r from it, each pair of points sweeping a band of `segments` quads; `closed` joins the last point to
    the first (a ring's section). The triangles face away from the axis where r grows, as a solid's outside does."""
    d, u, v = _axes_of(direction)
    a = np.linspace(0.0, 2 * math.pi, segments + 1)[:-1]
    around = np.cos(a)[:, None] * u + np.sin(a)[:, None] * v                   # (segments, 3)
    pts = [d * t + around * r for t, r in profile]
    pairs = list(zip(range(len(pts) - 1), range(1, len(pts)), strict=True))
    if closed:
        pairs.append((len(pts) - 1, 0))
    pos = []
    for i, j in pairs:
        p, q = pts[i], pts[j]
        p1, q1 = np.roll(p, -1, axis=0), np.roll(q, -1, axis=0)
        pos.append(np.stack([p, q1, q, p, p1, q1], axis=1).reshape(-1, 3))
    pos = np.concatenate(pos)
    tri = pos.reshape(-1, 3, 3)
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    length = np.linalg.norm(n, axis=1, keepdims=True)
    n = np.where(length > 1e-12, n / np.maximum(length, 1e-12), d)
    nor = np.repeat(n, 3, axis=0)
    col = np.tile(np.asarray(colour, dtype=np.float64), (len(pos), 1))
    return pos.astype(np.float32), nor.astype(np.float32), col.astype(np.float32)


# R302 (Daniel, 02/11/2026: «troppo spessi, e forse un po' troppo grandi»): thin lines, about 2 pixels at gizmo.PIXELS;
# what takes a press is wider than what is drawn (gizmo.TOLERANCE)
GIZMO_SHAFT = (0.14, 0.80, 0.011)        # an arrow's shaft: from, to, radius (units of the arrow's length)
GIZMO_HEAD = (0.80, 1.0, 0.040)          # its head: a cone from, to, radius at the base
GIZMO_RING = (0.80, 0.011, 0.006)        # the ring: radius, half the width of its band, half its thickness
GIZMO_PLANE = (0.26, 0.42)               # the square of the horizontal plane, between these along East and North
GIZMO_HALO = 0.012                       # what the halo adds all round


def arrow(direction, halo: float = 0.0, segments: int = 16) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """An arrow of the gizmo along `direction` from near the origin to 1: a shaft and a cone, closed at both ends;
    `halo` makes it that much thicker (and a little longer), the dark one drawn under it."""
    t0, t1, rs = GIZMO_SHAFT
    _h0, t2, rh = GIZMO_HEAD
    return lathe(direction, [(t0 - halo, 0.0), (t0 - halo, rs + halo), (t1, rs + halo), (t1, rh + 1.6 * halo),
                             (t2 + 1.6 * halo, 0.0)], segments)


def annulus(radius: float, half_width: float, half_thickness: float, axis=(0.0, 1.0, 0.0),
            segments: int = RING_SEGMENTS) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """A flat cylinder with a hole (a washer) across `axis`: the ring of the gizmo's rotation, `segments` sides."""
    h, w = half_thickness, half_width
    return lathe(axis, [(-h, radius - w), (-h, radius + w), (h, radius + w), (h, radius - w)], segments, closed=True)


def square(a: float, b: float, u=(1.0, 0.0, 0.0), v=(0.0, 0.0, -1.0)) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """The square of a plane of the gizmo, from a to b along u and v (East and North by default), both faces."""
    u, v = np.asarray(u, dtype=np.float64), np.asarray(v, dtype=np.float64)
    c = [u * a + v * a, u * b + v * a, u * b + v * b, u * a + v * b]
    pos = np.array([c[0], c[1], c[2], c[0], c[2], c[3], c[0], c[2], c[1], c[0], c[3], c[2]])
    n = np.cross(u, v)
    nor = np.array([n] * 6 + [-n] * 6)
    return pos.astype(np.float32), nor.astype(np.float32), np.ones((12, 3), dtype=np.float32)


def _on_segment(p, a, b, tol: float = 1e-6) -> bool:
    ab = (b[0] - a[0], b[1] - a[1])
    ap = (p[0] - a[0], p[1] - a[1])
    length2 = ab[0] ** 2 + ab[1] ** 2
    if length2 < 1e-18:
        return math.dist(p, a) < tol
    t = (ap[0] * ab[0] + ap[1] * ab[1]) / length2
    if t < -tol or t > 1 + tol:
        return False
    return abs(ap[0] * ab[1] - ap[1] * ab[0]) / math.sqrt(length2) < tol


def _module_transforms(tilt, azimuth, along: float, across: float, thickness: float, spin=None) -> np.ndarray:
    """The 3 x 3 matrices (N, 3, 3) of "#Cube" (100 units a side) made modules: the `along` side with the row,
    the `across` side up the tilt, facing the azimuth; for arrays of tilts and azimuths, one multiplication for
    all the modules of a sub-field (task 18c, step 7). `spin` (degrees, layout.PlacedModule.spin) turns each about
    its normal: a row on a pitch that does not run level (R278, R280)."""
    mats = _level_transforms(tilt, azimuth, along, across, thickness)
    if spin is None:
        return mats
    theta = np.radians(np.asarray(spin, dtype=float))
    if not theta.any():
        return mats
    k = mats[:, :, 1] / np.linalg.norm(mats[:, :, 1], axis=1, keepdims=True)    # the normal, facing out
    cross = np.zeros((len(k), 3, 3))
    cross[:, 0, 1], cross[:, 0, 2], cross[:, 1, 2] = -k[:, 2], k[:, 1], -k[:, 0]
    cross[:, 1, 0], cross[:, 2, 0], cross[:, 2, 1] = k[:, 2], -k[:, 1], k[:, 0]
    s, c = np.sin(theta)[:, None, None], np.cos(theta)[:, None, None]
    turn = np.eye(3) + s * cross + (1.0 - c) * (cross @ cross)                    # Rodrigues
    return turn @ mats


def _level_transforms(tilt, azimuth, along: float, across: float, thickness: float) -> np.ndarray:
    """_module_transforms with the `along` side level."""
    b = np.radians(geo.azimuth_to_bearing(np.asarray(azimuth, dtype=float)))
    fe, fn = np.sin(b), np.cos(b)
    yaw = np.arctan2(fe, -fn)                 # local +z towards the side the module faces
    beta = np.radians(np.asarray(tilt, dtype=float))
    cy, sy, cb, sb = np.cos(yaw), np.sin(yaw), np.cos(beta), np.sin(beta)
    n = len(cy)
    ry = np.zeros((n, 3, 3))
    ry[:, 0, 0], ry[:, 0, 2], ry[:, 1, 1], ry[:, 2, 0], ry[:, 2, 2] = cy, sy, 1.0, -sy, cy
    rx = np.zeros((n, 3, 3))
    rx[:, 0, 0], rx[:, 1, 1], rx[:, 1, 2], rx[:, 2, 1], rx[:, 2, 2] = 1.0, cb, -sb, sb, cb
    # `along` and `across` one for all, or one each (a module turned by 90° has them the other way, task 16c)
    scale = np.zeros((n, 3, 3))
    scale[:, 0, 0] = np.broadcast_to(np.asarray(along, dtype=float) / 100.0, (n,))
    scale[:, 1, 1] = thickness / 100.0
    scale[:, 2, 2] = np.broadcast_to(np.asarray(across, dtype=float) / 100.0, (n,))
    return ry @ rx @ scale


def _sides(modules, along: float, across: float) -> tuple:
    """`along` and `across` for each module: swapped where its row is turned by 90° (layout.Row.turned)."""
    turned = np.array([bool(getattr(m, "turned", False)) for m in modules])
    if not turned.any():
        return along, across
    return np.where(turned, across, along), np.where(turned, along, across)


def _module_transform(m, along: float, across: float, thickness: float) -> tuple[np.ndarray, tuple]:
    """The 3 x 3 matrix and the place of one module."""
    x, y = m.centre
    a, c = _sides([m], along, across)
    return (_module_transforms([m.tilt], [m.azimuth], a, c, thickness, [getattr(m, "spin", 0.0)])[0],
            to_qt(x, y, m.z))


def module_table(modules, along: float, across: float, thickness: float = 0.035,
                 selected: set[int] = frozenset(), colour=MODULE, selected_colour=MODULE_SELECTED) -> np.ndarray:
    """The instance table (N x 20 float32) for Qt Quick 3D's "#Cube": the module's `along` side runs with
    the row, the `across` side up its tilt, facing its azimuth. Built in numpy for all the modules at once;
    a selection changes only its colours (`recoloured`)."""
    n = len(modules)
    table = np.zeros((n, 20), dtype=np.float32)
    if n == 0:
        return table
    a, c = _sides(modules, along, across)
    mats = _module_transforms([m.tilt for m in modules], [m.azimuth for m in modules], a, c, thickness,
                              [getattr(m, "spin", 0.0) for m in modules])
    centres = np.array([m.centre for m in modules], dtype=float)
    table[:, 0:3], table[:, 3] = mats[:, 0], centres[:, 0]
    table[:, 4:7], table[:, 7] = mats[:, 1], [m.z for m in modules]
    table[:, 8:11], table[:, 11] = mats[:, 2], -centres[:, 1]
    table[:, 15] = 1.0
    return recoloured(table, colour, selected, selected_colour, copy=False)


def recoloured(table: np.ndarray, colour=MODULE, selected=frozenset(), selected_colour=MODULE_SELECTED,
               copy: bool = True) -> np.ndarray:
    """The same instance table in these colours: `selected` are the rows in the selection's colour. The table
    given is left as it is (a copy comes back) unless `copy` is off."""
    out = table.copy() if copy else table
    out[:, 12:15] = colour
    rows = [i for i in selected if 0 <= i < len(out)]
    if rows:
        out[rows, 12:15] = selected_colour
    return out


def support_triangles(project, sf, colour=(0.30, 0.60, 0.65)) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """The auxiliary support as a visible plane, also before laying modules. No change to the received building."""
    acc = ([], [], [])
    if sf.support is not None and sf.support.enabled:
        ring = [tuple(q) for q in sf.ring]
        surface = project.surface_of(sf)
        for indices in triangulate(ring):
            points = [(ring[i][0], ring[i][1], surface.z(*ring[i])) for i in indices]
            _triangle(acc, *points, colour, (0, 1, 0))
    return _arrays(*acc)


def prop_triangles(project, colours: dict | None = None, tint=None, ids: list | None = None) -> list:
    """R269: the 3D objects of the project where they stand, each as (positions, normals, colours) in Qt axes, with
    props.py's palette (`colours` replaces some of its keys); `tint(prop, palette)` may give one its own palette (the
    selection). An object a hand-edited file made impossible is left out; `ids`, when given, gets the id of each
    object drawn, in the same order."""
    from . import props
    from meridiana.core.model.model import roof_z as model_roof_z
    out = []
    for x in getattr(project, "props", []):
        palette = {**props.DEFAULT_COLOURS, **(colours or {})}
        if tint is not None:
            palette = tint(x, palette)
        try:
            surface = None
            if x.path is not None and x.kind == "walkway":
                building = project.building(x.building)
                surface = ((lambda px, py, b=building: model_roof_z(b, [(px, py)])[0]) if building is not None
                           else (lambda _x, _y: 0.0))
                from meridiana.core.model import model
                gentle = building is not None and building.pitches()[0].tilt <= model.flat_slope(project) + 1e-9
                roof = palette.get("roof_flat" if gentle else "roof", ROOF_FLAT)
                palette["obstacle"] = tuple(max(0.0, channel - 0.08) for channel in roof)
            out.append(props.placed_mesh(x.kind, x.at, project.prop_base(x), x.rotation, x.height, x.width,
                                         x.length, palette, x.path, x.railing, surface))
        except ValueError:
            continue
        if ids is not None:
            ids.append(x.id)
    return out


def project_scene(project, results: dict, colours: dict | None = None, sides=None, owners: list | None = None
                  ) -> tuple[tuple[np.ndarray, np.ndarray, np.ndarray], np.ndarray, np.ndarray]:
    """The project's 3D scene with nothing selected, as the report draws it (ui/report_3d.py): the triangles of
    the buildings and of the obstacles (positions, normals, colours), the modules' instance table, the buildings'
    edges as segments (Qt axes). `colours` ("wall", "roof", "roof_flat", "module", "obstacle", "tree", 0-1 floats)
    replace mesh.py's; `sides(project, sf)` gives a sub-field's module as laid (jobs.module_sides by default).
    `owners`, when given, gets one (part, id, triangles) for each run of triangles in order, part "building"
    (walls and roof), "exclusion", "building_part" (a parapet, a canopy's columns: id is the building's), "prop"
    or "support" (id is the sub-field's): what a click in the 3D view hit (R488)."""
    if sides is None:
        from meridiana.app.jobs import module_sides as sides
    c = {"wall": WALL, "roof": ROOF_PITCH, "roof_flat": ROOF_FLAT, "module": MODULE, "obstacle": OBSTACLE,
         "tree": TREE, **(colours or {})}
    from meridiana.core.model import model
    flat_slope = model.flat_slope(project)
    parts, edges, tags = [], [], []
    for b in project.buildings:
        try:
            pitches = b.pitches()
            parts.append(building_triangles(b.footprint, pitches, {k: c[k] for k in ("wall", "roof", "roof_flat")},
                                            b.base, flat_slope=flat_slope))
            edges.append(building_edges(b.footprint, pitches, b.base))
        except (ValueError, IndexError):
            continue                                    # an outline the roof cannot be made of: the plan says it
        tags.append(("building", b.id))
    exclusions = {e.id for e in project.exclusions}
    for o in project.obstacle_prisms():
        colour = {"tree": c["tree"], "parapet": c["wall"]}.get(o["kind"], c["obstacle"])
        parts.append(prism_triangles(o["ring"], o["z0"], o["z1"], colour))
        if o.get("subfield"):
            tags.append(("support", o["subfield"]))
        else:
            tags.append(("exclusion", o["id"]) if o["id"] in exclusions and
                        o["kind"] not in ("parapet", "column", "beam") else ("building_part", o["building"] or o["id"]))
    prop_ids = []
    parts += prop_triangles(project, {"tree": c["tree"], "obstacle": c["obstacle"]}, ids=prop_ids)       # R269
    tags += [("prop", pid) for pid in prop_ids]
    for sf in project.subfields:
        if sf.support is not None and sf.support.enabled:
            parts.append(support_triangles(project, sf))
            tags.append(("support", sf.id))
    if owners is not None:
        owners.extend((part, oid, len(tri[0]) // 3) for (part, oid), tri in zip(tags, parts, strict=True))
    tri =tuple(np.concatenate([p[i] for p in parts]) if parts else np.zeros((0, 3), np.float32) for i in range(3))
    tables = []
    for sf in project.subfields:
        r = results.get(sf.id)
        if r is None or isinstance(r, Exception) or not sf.filled or not getattr(r, "modules", None):
            continue
        along, across = sides(project, sf)
        table = r.table if getattr(r, "table", None) is not None and len(r.table) == len(r.modules) else \
            module_table(r.modules, along, across)
        tables.append(recoloured(table, c["module"]))
    table = np.concatenate(tables) if tables else np.zeros((0, 20), np.float32)
    segs = np.concatenate(edges) if edges else np.zeros((0, 2, 3))
    return tri, table, segs
