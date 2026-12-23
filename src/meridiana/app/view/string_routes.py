"""The strings in the 3D (R693, R730): where each string runs over its modules, never through one.

Each module is a thin plate: its plan footprint (`corners`), its centre at `z`, its normal from its tilt and azimuth.
A string goes from the centre of a module to the next one's, `LIFT` above their faces along their normals. Between two
modules of one plane the straight leg already lies over the faces it crosses and stays as it is: the leg «on the
surface». Otherwise (the two halves of an east-west ridge, two rows of tilted tables, two pitches) the leg is pulled
over whatever it would cross: the upper hull of the faces' tops under its plan path, as a cable drawn taut over the
ridge. Those legs are the «jumps», dashed as on the plan. The faces are planes, so the hull of the ends of each face
crossed is above every point of it: no leg enters a module (`crossings` checks it).

Everything in project axes (x east, y north, z up); `mesh.to_qt` for the scene.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np

from meridiana.app.interface.view_colours import Strings3D

THICKNESS = 0.035          # mesh.module_table's plate
CELL = 4.0                 # metres of the grid that finds the modules under a leg
LIFT, DASH, GAP, SIGN, TINT = Strings3D.LIFT, Strings3D.DASH, Strings3D.GAP, Strings3D.SIGN, Strings3D.TINT


@dataclass
class Plate:
    corners: np.ndarray            # (4, 2) plan footprint
    top: np.ndarray                # a point of the upper face
    normal: np.ndarray             # unit, up

    def z(self, x: float, y: float) -> float:
        """The height of the upper face over a plan point."""
        n = self.normal
        return float(self.top[2] - (n[0] * (x - self.top[0]) + n[1] * (y - self.top[1])) / max(n[2], 1e-6))


def plate(m) -> Plate:
    from meridiana.core.geometry import geo
    fe, fn = geo.facing_vector(float(m.azimuth))
    b = math.radians(float(m.tilt))
    n = np.array([fe * math.sin(b), fn * math.sin(b), math.cos(b)])
    centre = np.array([float(m.centre[0]), float(m.centre[1]), float(m.z)])
    return Plate(np.asarray(m.corners, dtype=float)[:4], centre + n * THICKNESS / 2, n)


@dataclass
class Route:
    """One string: `legs` the polylines from module to module (project axes), `jump[i]` whether leg i leaves the
    plane, `plates` the modules in order (their faces for the marks), `colour` its tint as on the plan."""
    legs: list = field(default_factory=list)
    jump: list = field(default_factory=list)
    plates: list = field(default_factory=list)
    colour: str = "#f2b333"


class Faces:
    """The modules' plates and a grid of their plan boxes, to find those under a leg."""

    def __init__(self, plates: list[Plate]):
        self.plates = plates
        self.grid: dict = {}
        for i, p in enumerate(plates):
            lo, hi = p.corners.min(0), p.corners.max(0)
            for gx in range(int(math.floor(lo[0] / CELL)), int(math.floor(hi[0] / CELL)) + 1):
                for gy in range(int(math.floor(lo[1] / CELL)), int(math.floor(hi[1] / CELL)) + 1):
                    self.grid.setdefault((gx, gy), []).append(i)

    def near(self, a, b) -> set:
        lo, hi = np.minimum(a[:2], b[:2]), np.maximum(a[:2], b[:2])
        out = set()
        for gx in range(int(math.floor(lo[0] / CELL)), int(math.floor(hi[0] / CELL)) + 1):
            for gy in range(int(math.floor(lo[1] / CELL)), int(math.floor(hi[1] / CELL)) + 1):
                out.update(self.grid.get((gx, gy), ()))
        return out


def clip(poly: np.ndarray, a, b):
    """The part (t0, t1) of the plan segment a-b inside a convex polygon (Cyrus-Beck), None outside."""
    d = np.asarray(b[:2], float) - np.asarray(a[:2], float)
    t0, t1 = 0.0, 1.0
    area = sum(poly[i - 1][0] * poly[i][1] - poly[i][0] * poly[i - 1][1] for i in range(len(poly)))
    sign = 1.0 if area >= 0 else -1.0
    for i in range(len(poly)):
        p, q = poly[i], poly[(i + 1) % len(poly)]
        inward = sign * np.array([-(q[1] - p[1]), q[0] - p[0]])
        num = float(np.dot(inward, np.asarray(a[:2], float) - p))
        den = float(np.dot(inward, d))
        if abs(den) < 1e-12:
            if num < 0:
                return None
            continue
        t = -num / den
        if den > 0:
            t0 = max(t0, t)
        else:
            t1 = min(t1, t)
        if t0 > t1:
            return None
    return t0, t1


def _upper_hull(points):
    """The upper hull of (t, z) points sorted by t, from the first to the last."""
    hull = []
    for p in points:
        while len(hull) >= 2:
            (t1, z1), (t2, z2) = hull[-2], hull[-1]
            if (t2 - t1) * (p[1] - z1) - (z2 - z1) * (p[0] - t1) >= 0:   # hull[-1] under the chord: dropped
                hull.pop()
            else:
                break
        hull.append(p)
    return hull


def leg(faces: Faces, a, b, lift: float = LIFT) -> tuple[list, bool]:
    """The polyline from `a` to `b` (3D, already over their faces) over every face under its plan path, and whether
    it leaves the straight line (a jump)."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    pts = []
    for i in faces.near(a, b):
        p = faces.plates[i]
        span = clip(p.corners, a, b)
        if span is None:
            continue
        for t in span:
            x, y = a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])
            z = p.z(x, y) + lift
            if 1e-6 < t < 1 - 1e-6 and z > a[2] + t * (b[2] - a[2]) + 1e-4:    # above the straight leg: it climbs
                pts.append((t, z))
    if not pts:
        return [a, b], False
    hull = _upper_hull([(0.0, a[2])] + sorted(pts) + [(1.0, b[2])])
    if len(hull) == 2:
        return [a, b], False
    out = [a + t * (b - a) for t, _z in hull]
    for p, (_t, z) in zip(out, hull, strict=True):
        p[2] = z
    out[0], out[-1] = a, b
    return out, True


def crossings(routes, faces: Faces, tolerance: float = 1e-4) -> int:
    """The legs' pieces that go under the face of a module somewhere along them (the permanent test's check)."""
    bad = 0
    for r in routes:
        for line in r.legs:
            for a, b in zip(line, line[1:], strict=False):
                a, b = np.asarray(a, float), np.asarray(b, float)
                for i in faces.near(a, b):
                    p = faces.plates[i]
                    span = clip(p.corners, a, b)
                    if span is None or span[1] - span[0] < 1e-9:
                        continue
                    for t in np.linspace(span[0], span[1], 9):
                        q = a + t * (b - a)
                        if q[2] < p.z(q[0], q[1]) - tolerance:
                            bad += 1
                            break
    return bad


def run_orders(runs, index):
    """Keep missing slots for the plan, which also uses the orders to place optimizers."""
    return [[index.get(tuple(k.split("/", 1)), -1) for k in r.get("modules") or []] for r in runs]


def run_colours(runs, orders, router, tints=None):
    """The palette (also used for drafts) and one tint per run. Seed from the original
    first key, even if lost. Only modules still present count towards neighbouring runs."""
    import zlib

    from meridiana.app.interface import theme_colors
    from meridiana.core.geometry import string_paths

    palette = tints or theme_colors.string_tints(theme_colors.PRESETS["indigo"])
    seeds = [zlib.crc32(r["modules"][0].encode()) if r.get("modules") else i for i, r in enumerate(runs)]
    present = [[j for j in order if j >= 0] for order in orders]
    picks = string_paths.colours(present, router, len(palette), seeds)
    return palette, [palette[c] for c in picks]


def indexed_colours(project, runs, index, router, tints=None):
    """Match the plan's index during edits, without replacing the 3D or DXF geometry."""
    removed = {(sf.id, key) for sf in project.subfields for key in sf.removed}
    if removed:
        index = {ref: i for ref, i in index.items() if ref not in removed}
    return run_colours(runs, run_orders(runs, index), router, tints)[1]


def string_colours(project, results: dict, runs: list, tints: list[str] | None = None) -> list[str]:
    """The plan's tints for the 3D view, which has no plan router of its own."""
    from meridiana.core.geometry import string_paths

    index, quads = {}, []
    for sf in project.subfields:
        for m in getattr(results.get(sf.id), "modules", []):
            index[sf.id, m.key] = len(quads)
            quads.append(m.corners)
    router = string_paths.Router(quads) if quads else None
    return indexed_colours(project, runs, index, router, tints)


def _coplanar(p: Plate, q: Plate) -> bool:
    return float(np.dot(p.normal, q.normal)) > 1 - 1e-9 and abs(float(np.dot(p.normal, q.top - p.top))) < 1e-4


def _size(p: Plate) -> float:
    """The longer side of a module's footprint."""
    c = p.corners
    return float(max(np.linalg.norm(c[1] - c[0]), np.linalg.norm(c[3] - c[0])))


def routes(project, results: dict, tints: list[str] | None = None, lift: float = LIFT) -> tuple[list[Route], Faces]:
    """Every string of the project over its modules (Route), and the modules' faces."""
    good = {k: v for k, v in results.items() if not isinstance(v, Exception) and v is not None}
    runs = ((project.energy or {}).get("strings") or {}).get("runs") or []
    where, plates = {}, []
    for sfid, r in good.items():
        for m in getattr(r, "modules", []):
            where[(sfid, m.key)] = len(plates)
            plates.append(plate(m))
    faces = Faces(plates)
    if not runs or not plates:
        return [], faces
    colours = string_colours(project, good, runs, tints)
    out = []
    for r, colour in zip(runs, colours, strict=True):
        idx = [where[ref] for k in r.get("modules") or [] if (ref := tuple(k.split("/", 1))) in where]
        route = Route(plates=[plates[i] for i in idx], colour=colour)
        ends = [plates[i].top + plates[i].normal * lift for i in idx]
        for k, (a, b) in enumerate(zip(ends, ends[1:], strict=False)):
            pa, pb = plates[idx[k]], plates[idx[k + 1]]
            if _coplanar(pa, pb) and float(np.linalg.norm((a - b)[:2])) < 1.6 * _size(pa):
                route.legs.append([a, b])           # next modules of one plane: the leg lies over their faces
                route.jump.append(False)
                continue
            line, jumped = leg(faces, a, b, lift)
            route.legs.append(line)
            route.jump.append(jumped)
        out.append(route)
    return out, faces


def dashed(line, dash: float = DASH, gap: float = GAP) -> list:
    """The segments of the dashes along a polyline, the pattern going on across its corners."""
    out, phase = [], 0.0
    for a, b in zip(line, line[1:], strict=False):
        a, b = np.asarray(a, float), np.asarray(b, float)
        n = float(np.linalg.norm(b - a))
        s = 0.0
        while s < n:
            on = phase < dash
            step = min((dash - phase) if on else (dash + gap - phase), n - s)
            if on:
                out.append((a + (b - a) * (s / n), a + (b - a) * ((s + step) / n)))
            s += step
            phase = (phase + step) % (dash + gap)
    return out


def segments(route: Route, dash_jumps: bool = True) -> list:
    """The route as segments (pairs of 3D points): the legs on the surface whole, the jumps dashed."""
    out = []
    for line, jumped in zip(route.legs, route.jump, strict=True):
        if jumped and dash_jumps:
            out += dashed(line)
        else:
            out += list(zip(line, line[1:], strict=False))
    return out


def sign(p: Plate, at, plus: bool, size: float = SIGN) -> list:
    """A «+» or a «-» lying on a face at `at` (the string's ends), its arms along the module's sides (R771: on a roof
    not set on the north the scene's east made them crooked): the «-» along the side nearer the level."""
    at = np.asarray(at, float)
    c = p.corners
    sides = [np.array([b[0] - a[0], b[1] - a[1], p.z(*b) - p.z(*a)]) for a, b in ((c[0], c[1]), (c[0], c[3]))]
    u = min(sides, key=lambda s: abs(s[2]) / max(float(np.linalg.norm(s)), 1e-9))
    u = u / np.linalg.norm(u)
    v = np.cross(p.normal, u)
    h = size / 2
    out = [(at - u * h, at + u * h)]
    if plus:
        out.append((at - v * h, at + v * h))
    return out


def _seg_distance(p, a, b) -> float:
    """Plan distance of a point from a segment."""
    p, a, b = (np.asarray(v, float)[:2] for v in (p, a, b))
    d = b - a
    t = 0.0 if not d.any() else min(1.0, max(0.0, float(np.dot(p - a, d) / np.dot(d, d))))
    return float(np.linalg.norm(p - (a + t * d)))


def _candidates(p: Plate) -> list:
    """Where an end's sign may go on its module: towards each side and each corner, inside the module."""
    c = p.corners
    centre = c.mean(0)
    u, v = (c[1] - c[0]) / 2, (c[3] - c[0]) / 2
    out = []
    for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
        q = centre + .55 * (i * u + j * v)
        out.append(np.array([q[0], q[1], p.z(q[0], q[1])]) + p.normal * LIFT)
    return out


def _distances(q, a, b) -> np.ndarray:
    """Plan distances of a point from segments (a, b: (N, 2))."""
    d = b - a
    dd = np.einsum("ij,ij->i", d, d)
    t = np.clip(np.einsum("ij,ij->i", q[:2] - a, d) / np.where(dd > 0, dd, 1.0), 0.0, 1.0)
    return np.linalg.norm(q[:2] - (a + t[:, None] * d), axis=1)


def _place_signs(routes: list) -> list:
    """For each string its ends: (plate, point, plus), the point the candidate of the end's module farthest from
    every line and sign of the other strings (its own line counted at half the distance), placed one after the
    other (R730: never over another string's line or sign)."""
    a, b, owner = [], [], []
    for s, r in enumerate(routes):
        for line in r.legs:
            for p, q in zip(line, line[1:], strict=False):
                a.append(p[:2]); b.append(q[:2]); owner.append(s)
    a, b, owner = np.asarray(a, float).reshape(-1, 2), np.asarray(b, float).reshape(-1, 2), np.asarray(owner)
    placed, placed_owner = [], []
    out = []
    for s, r in enumerate(routes):
        ends = []
        for plate_, plus in ((r.plates[0], True), (r.plates[-1], False)) if r.plates else ():
            centre = plate_.corners.mean(0)
            near = np.flatnonzero((np.abs(a - centre).sum(1) < 8) | (np.abs(b - centre).sum(1) < 8))
            weight = np.where(owner[near] == s, 2.0, 1.0)
            best, score = None, -1.0
            for q in _candidates(plate_):
                d = (_distances(q, a[near], b[near]) * weight).min() if len(near) else 9.0
                if placed:
                    d = min(d, float(np.linalg.norm(np.asarray(placed)[:, :2] - q[:2], axis=1).min()))
                if d > score:
                    best, score = q, d
            placed.append(best); placed_owner.append(s)
            ends.append((plate_, best, plus))
        out.append(ends)
    return out


def scene(project, results: dict, tints: list[str] | None = None) -> dict:
    """The strings of the Plant in the 3D as Daniel chose them (22/11/2026, look B of R730): each string's modules
    tinted in its colour, a thin path a darker shade of it over them, the jumps dashed, a small + and - inside the
    end modules away from the other strings. Qt axes: `lines` (M, 2, 3) and `line_colours` (M, 3, the string's own
    colour: the view darkens it by DARK, or with the sun map on lightens it as the plan does, R776), `marks` and
    `mark_colours` the same for the signs, `tints` {"sub-field/key": (r, g, b)}, and `routes` (string_routes.Route)."""
    from meridiana.core.geometry import mesh

    def qt(p):
        return mesh.to_qt(float(p[0]), float(p[1]), float(p[2]))
    found, _faces = routes(project, results, tints)
    runs = ((project.energy or {}).get("strings") or {}).get("runs") or []
    lines, line_colours, marks, mark_colours, tint = [], [], [], [], {}
    for r, run in zip(found, runs, strict=False):
        colour = rgb(r.colour)
        for a, b in segments(r):
            lines.append((qt(a), qt(b)))
            line_colours.append(colour)
        for k in run.get("modules") or []:
            tint[k] = colour
    for ends in _place_signs(found):
        for plate_, at, plus in ends:
            for a, b in sign(plate_, at, plus):
                marks.append((qt(a), qt(b)))
                mark_colours.append(Strings3D.PLUS if plus else Strings3D.MINUS)
    return {"lines": np.asarray(lines, float).reshape(-1, 2, 3), "line_colours": np.asarray(line_colours, float).reshape(-1, 3),
            "marks": np.asarray(marks, float).reshape(-1, 2, 3), "mark_colours": np.asarray(mark_colours, float).reshape(-1, 3),
            "tints": tint, "routes": found}


def rgb(colour: str) -> tuple:
    c = colour.lstrip("#")
    return tuple(int(c[i:i + 2], 16) / 255 for i in (0, 2, 4))


def clearance(routes: list) -> dict:
    """The permanent test's measures (R730): the least plan distance from a sign to a line or a sign of another
    string (`sign`, metres), and the pieces of line of two strings that run on one another, parallel and nearer than
    5 cm (`overlaps`)."""
    signs = _place_signs(routes)
    legs = [[(a, b) for line in r.legs for a, b in zip(line, line[1:], strict=False)] for r in routes]
    least = math.inf
    for s, ends in enumerate(signs):
        for _plate, q, _plus in ends:
            for t, segs in enumerate(legs):
                if t != s:
                    least = min([least] + [_seg_distance(q, a, b) - SIGN / 2 for a, b in segs])
            for t, other in enumerate(signs):
                if t != s:
                    least = min([least] + [float(np.linalg.norm((q - o)[:2])) - SIGN for _p, o, _x in other])
    overlaps = 0
    for s, segs in enumerate(legs):
        for t in range(s + 1, len(legs)):
            for a, b in segs:
                d = np.asarray(b, float)[:2] - np.asarray(a, float)[:2]
                if not d.any():
                    continue
                for c, e in legs[t]:
                    f = np.asarray(e, float)[:2] - np.asarray(c, float)[:2]
                    if not f.any() or abs(float(np.dot(d, f))) < .95 * np.linalg.norm(d) * np.linalg.norm(f):
                        continue
                    near = max(_seg_distance(c, a, b), _seg_distance(e, a, b))
                    if min(near, max(_seg_distance(a, c, e), _seg_distance(b, c, e))) < .05:
                        overlaps += 1
    return {"sign": least, "overlaps": overlaps}
