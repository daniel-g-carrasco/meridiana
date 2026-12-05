"""The room of the modules (PIANO_POSA_R00, package P1; Daniel 27/11/2026: «queste cose devono essere gestite in
modo molto solido»): where the modules of a sub-field may stand and what they would run into, in one place for every
gesture that lays or moves them by hand (a row drawn, a module added, moved or pasted, the modules spaced, a side
dragged, a sub-field drawn, filled or moved), for the layout of a sub-field drawn as modules and for the checks.

- The surface: a sub-field drawn as modules (R445) stands on the roof it lies on, its outline following its modules;
  any other on its own outline; nothing bounds one drawn as modules on the ground or on its own plane.
- The distance from the perimeter of the roof (`Params.setback`, Daniel 28/11/2026, D4: one parameter, binding for
  every gesture, 0 m by default), from the edge of the building's bodies together, as the fire band
  (model.Project.fire_inner).
- The obstacles with their clearance (layout.blocked_zones: the fire rules' metre more around vents, openings and
  plant). Where a module on one is the designer's call (R445, decision 3) it stays so: the gesture says which.
- The modules of the sub-field itself and of the other sub-fields on the same surface (the same building, or the
  ground): a module never lies on another (invariant I1).

The geometry is layout's (footprints, off, out_area, into, overlapping) with its one tolerance,
layout.DISTANCE_TOLERANCE. No Qt."""

from __future__ import annotations

import threading

import numpy as np
import shapely
from shapely.geometry import Polygon

from meridiana.core.layout import layout
from meridiana.i18n import _

_LAID: dict = {}        # layout key of a sub-field laid automatically -> the corners of its modules
_LAID_MOST = 64
_LOCK = threading.Lock()
_NONE = np.zeros((0, 4, 2))


def _polygon(ring) -> Polygon:
    return Polygon([tuple(map(float, q)) for q in ring]).buffer(0)


def setback(project, sf) -> float:
    """The distance of the modules of `sf` from the perimeter of its roof (D4), from its parameters."""
    return max(0.0, float(project.fill_params(sf).setback or 0.0))


def inside_perimeter(project, sf):
    """What lies at least the perimeter distance inside the roof of `sf` (its building's bodies together), or None
    when no distance is asked or there is no roof (the ground, its own plane)."""
    band = setback(project, sf)
    b = project.building(sf.building)
    if band <= 0 or b is None or (sf.support is not None and sf.support.enabled):
        return None
    return project.fire_inner(b, band)


def surface(project, sf):
    """Where the modules of `sf` may stand, before the obstacles: the roof for a sub-field drawn as modules, its
    outline for any other, less the perimeter distance; None where nothing bounds them."""
    ring = project.host_ring(sf) if sf.flush else sf.ring
    inner = inside_perimeter(project, sf)
    if not ring or len(ring) < 3:
        return inner
    zone = _polygon(ring)
    return zone.intersection(inner) if inner is not None else zone


def _largest(zone) -> list:
    parts = [g for g in getattr(zone, "geoms", [zone]) if g.geom_type == "Polygon" and not g.is_empty]
    return [tuple(map(float, q)) for q in max(parts, key=lambda g: g.area).exterior.coords[:-1]] if parts else []


def host(project, sf):
    """The roof a sub-field drawn as modules lies on, less the perimeter distance: the ring layout.compute takes as
    `host` (its modules beyond it set aside, R445)."""
    ring = project.host_ring(sf)
    inner = inside_perimeter(project, sf)
    if not ring or inner is None:
        return ring
    return _largest(_polygon(ring).intersection(inner))


def area(project, sf, ring) -> list:
    """The outline an area is laid in (the automatic layout, a grid of modules), less the perimeter distance."""
    inner = inside_perimeter(project, sf)
    if inner is None:
        return [tuple(map(float, q)) for q in ring]
    return _largest(_polygon(ring).intersection(inner))


def obstacles(project, sf, params=None):
    """The obstacles of the surface of `sf` with their clearances, as one shape; None without any."""
    zones = layout.blocked_zones(params or project.fill_params(sf), project.exclusions_of(sf))
    return shapely.union_all(zones) if zones else None


def out_of(project, sf, corners) -> int:
    """How many of the modules with `corners` lie out of the surface of `sf` by more than the tolerance."""
    zone = surface(project, sf)
    if zone is None or not len(corners):
        return 0
    gone = shapely.area(shapely.difference(layout.footprints(corners), zone.buffer(layout.DISTANCE_TOLERANCE)))
    return int((gone > layout.AREA_NOISE).sum())


def further_out(project, sf, new, old=()) -> bool:
    """Whether the modules with the corners `new` lie further out of the surface of `sf` than those with the corners
    `old` they replace (none: a new module), by more than the tolerance: a module already out in a file of before
    may still move inwards or along the edge."""
    zone = surface(project, sf)
    if zone is None:
        return False
    before = layout.out_area(layout.footprints(old), zone, 0.0)
    return layout.out_area(layout.footprints(new), zone) > before + layout.AREA_NOISE


def laid(project, sf, result=None) -> np.ndarray:
    """The plan corners (N, 4, 2) of the modules of `sf` laid now: those of its layout in hand (`result`), else of
    its rows by hand (less those taken out, and set aside on a sub-field drawn as modules), else of its layout made
    from its parameters, once for each layout key."""
    if result is not None and not isinstance(result, Exception) and getattr(result, "corners", None) is not None:
        return np.asarray(result.corners, dtype=float).reshape(-1, 4, 2)
    if sf.manual:
        p = project.fill_params(sf)
        placed = layout.modules_of(sf.hand_rows(), project.module_of(sf), p, project.surface_of(sf), set(sf.removed))
        roof = host(project, sf) if sf.flush else None
        if roof and placed:
            placed = layout.set_aside(placed, roof, p, project.exclusions_of(sf), set(sf.kept))[0]
        return np.array([m.corners for m in placed], dtype=float).reshape(-1, 4, 2)
    if not sf.filled or len(sf.ring) < 3:
        return _NONE
    return _automatic(project, sf)


def _automatic(project, sf) -> np.ndarray:
    """The corners of the modules of one sub-field laid from its parameters, kept by its layout key (made by
    app/year_key.py for the filled ones together, here for this one alone): a gesture beside it lays it once."""
    key = project.layout_key(sf)
    with _LOCK:
        hit = _LAID.get(key)
    if hit is not None:
        return hit
    from meridiana.core.energy import system        # the layout out of the shadows needs them
    try:
        result = project.fill(sf, shade=system.shadow_exclusions)
    except ValueError:
        return _NONE
    return remember(key, result)


def remember(key: str, result) -> np.ndarray:
    """Keep the modules of a layout made automatically (jobs.layout_of): a gesture beside it does not lay it again."""
    corners = np.asarray(result.corners if result.corners is not None else
                         [m.corners for m in result.modules], dtype=float).reshape(-1, 4, 2)
    with _LOCK:
        _LAID[key] = corners
        while len(_LAID) > _LAID_MOST:
            _LAID.pop(next(iter(_LAID)))
    return corners


def _reach(project, sf):
    """A box no module of the rows by hand of `sf` goes beyond: their origins, grown by the longest row and two
    tables across (cheaper than their modules)."""
    rows = sf.hand_rows()
    if not rows:
        return None
    m = project.module_of(sf)
    p = project.fill_params(sf)
    grow = max((max(r.places) if r.places else 0.0) for r in rows) + 2 * max(1, int(p.stack)) * max(m.length, m.width) \
        + 2 * p.ew_ridge_gap + 1.0
    xs, ys = [r.x for r in rows], [r.y for r in rows]
    return shapely.box(min(xs) - grow, min(ys) - grow, max(xs) + grow, max(ys) + grow)


def neighbours(project, sf, near) -> list:
    """The other sub-fields on the surface of `sf` (the same building, or the ground) that come near `near` (a plan
    geometry), each with the corners of its modules laid now that come near it."""
    if near is None or near.is_empty:
        return []
    reach = near.buffer(4 * layout.DISTANCE_TOLERANCE)
    x0, y0, x1, y1 = reach.bounds
    out = []
    for other in project.subfields:
        if other.id == sf.id or other.building != sf.building:
            continue
        if other.manual:
            box = _reach(project, other)
            if box is None or not box.intersects(reach):
                continue
        elif not other.filled or len(other.ring) < 3 or not _polygon(other.ring).intersects(reach):
            continue
        corners = laid(project, other)
        if not len(corners):
            continue
        close = ((corners[:, :, 0].max(axis=1) >= x0) & (corners[:, :, 0].min(axis=1) <= x1)
                 & (corners[:, :, 1].max(axis=1) >= y0) & (corners[:, :, 1].min(axis=1) <= y1))
        if close.any():
            out.append((other, corners[close]))
    return out


def _box(corners):
    c = np.asarray(corners, dtype=float).reshape(-1, 4, 2)
    return shapely.box(c[:, :, 0].min(), c[:, :, 1].min(), c[:, :, 0].max(), c[:, :, 1].max())


def on_own(corners, own) -> int:
    """How many of the modules with the corners `corners` lie on the modules `own` of their sub-field."""
    pairs = layout.overlapping(corners, own)
    return int(len(np.unique(pairs[:, 0]))) if len(pairs) else 0


def on_others(project, sf, corners) -> list:
    """The other sub-fields on the surface of `sf` whose modules the modules with these corners would lie on, with
    how many of them: [(sub-field, n)]."""
    corners = np.asarray(corners, dtype=float).reshape(-1, 4, 2)
    if not len(corners):
        return []
    out = []
    for other, theirs in neighbours(project, sf, _box(corners)):
        pairs = layout.overlapping(corners, theirs)
        if len(pairs):
            out.append((other, int(len(np.unique(pairs[:, 0])))))
    return out


def reason_others(project, found) -> str:
    """Why modules cannot go where they would lie on another sub-field's modules (on_others), or ""."""
    if not found:
        return ""
    from meridiana.core.model import imported
    other = found[0][0]
    return _("it would lie on the modules of «{name}»: put it where the place is free").format(
        name=imported.namer(project).subfield(other) or other.id)


def refuse_others(project, sf, corners=None) -> None:
    """ValueError, with the reason, when modules of `sf` would lie on the modules of another sub-field on its surface:
    `corners` those that are new or move; without them its modules laid now, or for one laid automatically the area
    its layout may use (its outline less its band and its obstacles)."""
    if corners is None:
        if sf.manual:
            near = _reach(project, sf)
        elif sf.filled and len(sf.ring) >= 3:
            near = layout.usable_area(_polygon(sf.ring), project.fill_params(sf), project.exclusions_of(sf))
        else:
            return
        around = neighbours(project, sf, near)      # none near, nothing to lay out to know it (the arrows)
        if not around:
            return
        if not sf.manual:
            for other, theirs in around:
                if layout.into(layout.footprints(theirs), near).any():
                    raise ValueError(reason_others(project, [(other, 1)]))
            return
        corners = laid(project, sf)
    found = on_others(project, sf, corners)
    if found:
        raise ValueError(reason_others(project, found))


def lying(project, results) -> dict:
    """The modules laid that lie on others (invariant I1), for the checks, files of before included: {sub-field id:
    (how many of its modules lie on another of its own, {other sub-field id: how many lie on that one's})}, only the
    sub-fields that have any. The layouts in hand (`results`), the same rule as the gestures (layout.overlapping)."""
    groups: dict = {}
    for sf in project.subfields:
        r = results.get(sf.id)
        if not sf.filled or r is None or isinstance(r, Exception) or not getattr(r, "modules", None):
            continue                    # a sub-field not filled lays nothing, whatever a result says
        groups.setdefault(sf.building, []).append((sf.id, laid(project, sf, r)))
    out: dict = {}
    for group in groups.values():
        corners = np.concatenate([c for _sfid, c in group])
        owner = np.concatenate([np.full(len(c), k) for k, (_sfid, c) in enumerate(group)])
        pairs = layout.overlapping(corners)
        if not len(pairs):
            continue
        own: dict = {}
        across: dict = {}
        for i, j in pairs.tolist():
            a, b = group[owner[i]][0], group[owner[j]][0]
            if a == b:
                own.setdefault(a, set()).update((i, j))
            else:
                across.setdefault(a, {}).setdefault(b, set()).add(i)
                across.setdefault(b, {}).setdefault(a, set()).add(j)
        for sfid in set(own) | set(across):
            out[sfid] = (len(own.get(sfid, ())), {o: len(m) for o, m in across.get(sfid, {}).items()})
    return out
