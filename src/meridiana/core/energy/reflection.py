"""One diffuse reflection from the first visible surface. PV faces are opaque and absorbing.

Buildings, obstructions and soil use the project's albedo. A reflected ray contributes only if the
emitting front sees the sun or the sky. Geometry is independent of the weather and the selected day.
"""

from __future__ import annotations

from dataclasses import dataclass
import time
from typing import NamedTuple

import numpy as np
from scipy.spatial import ConvexHull
from scipy.stats import qmc

from meridiana.core.compute import resources
from meridiana.i18n import _, number
from . import nearshade
from .year_progress import QUIET

UP = np.array([0.0, 0.0, 1.0])
EPS = nearshade.EPS
RAYS = 2048


@dataclass
class Scene:
    solids: list
    triangles: np.ndarray
    normals: np.ndarray
    emits: np.ndarray
    mark: bytes
    tree: object


def _tree(triangles, ids):
    if not len(ids):
        return None
    points = triangles[ids]
    lo = points.min(axis=(0, 1)) - EPS
    hi = points.max(axis=(0, 1)) + EPS
    if len(ids) <= 6:
        return lo, hi, ids, None
    axis = int(np.argmax(hi - lo))
    order = ids[np.argsort(points[:, :, axis].mean(axis=1), kind="stable")]
    left, right = np.array_split(order, 2)
    return lo, hi, None, (_tree(triangles, left), _tree(triangles, right))


def scene_of(solids):
    """Outward facets of convex solids, also handling zero-depth faces and coplanar IFC triangles."""
    tris, normals, emits = [], [], []
    for solid in solids:
        pts = np.unique(solid.corners, axis=0)
        if len(pts) < 3:
            continue
        _, singular, axes = np.linalg.svd(pts - pts.mean(axis=0), full_matrices=False)
        if singular[1] < EPS:
            continue
        if singular[-1] < EPS:
            normal = axes[-1]
            if normal[2] < 0:
                normal = -normal
            order = ConvexHull(pts @ axes[:2].T).vertices
            faces = [[order[0], a, b] for a, b in zip(order[1:-1], order[2:], strict=True)]
            outward = [normal] * len(faces)
        else:
            hull = ConvexHull(pts)
            faces, outward = hull.simplices, hull.equations[:, :3]
        tris.extend(pts[faces])
        normals.extend(outward)
        emits.extend([not solid.panel] * len(faces))
    triangles = np.asarray(tris).reshape(-1, 3, 3)
    return Scene(
        solids,
        triangles,
        np.asarray(normals).reshape(-1, 3),
        np.asarray(emits, dtype=bool),
        resources.fingerprint([(s.panel, s.corners) for s in solids]),
        _tree(triangles, np.arange(len(triangles))),
    )


_SCENES = resources.cache(
    "shading",
    lambda scene: scene.triangles.nbytes + scene.normals.nbytes + sum(s.corners.nbytes for s in scene.solids),
)


def cached_scene(solids):
    # The own roof can already occur among the adjacent pitches.
    unique = {(s.panel, np.ascontiguousarray(s.corners).tobytes()): s for s in solids}
    mark = resources.fingerprint(list(unique))
    scene = _SCENES.get(mark)
    if scene is None:
        start = time.perf_counter()
        scene = scene_of(list(unique.values()))
        _SCENES.put(mark, scene, cost=time.perf_counter() - start)
    return scene


def _cross(rows, vector):
    """np.cross of rows (n, 3) with one vector (3,): the same products and differences, so the same bits,
    without np.cross's handling of the axes, which was about half of the tracing on its small groups of rays."""
    x, y, z = rows[:, 0], rows[:, 1], rows[:, 2]
    bx, by, bz = vector
    out = np.empty(rows.shape)
    out[:, 0] = y * bz - z * by
    out[:, 1] = z * bx - x * bz
    out[:, 2] = x * by - y * bx
    return out


def _slabs(lo, hi, origins, inv, limit=np.inf):
    a, b = (lo - origins) * inv, (hi - origins) * inv
    return np.maximum(np.minimum(a, b).max(axis=1), EPS) <= np.minimum(np.maximum(a, b).min(axis=1), limit)


def _trace(scene, origins, dirs, ground=True):
    """Closest positive triangle intersection. AABB slabs discard rays outside each candidate."""
    if ground:
        dist = np.divide(
            -origins[:, 2],
            dirs[:, 2],
            out=np.full(len(origins), np.inf),
            where=dirs[:, 2] < -1e-12,
        )
        dist[dist <= EPS] = np.inf
    else:
        dist = np.full(len(origins), np.inf)
    hit = np.where(np.isfinite(dist), len(scene.triangles), -1)
    inv = np.divide(1, dirs, out=np.full_like(dirs, 1e15), where=np.abs(dirs) > 1e-15)
    stack = [(scene.tree, np.arange(len(origins)))] if scene.tree is not None else []
    while stack:
        resources.checkpoint()
        (lo, hi, leaf, children), ids = stack.pop()
        keep = ids[_slabs(lo, hi, origins[ids], inv[ids], dist[ids])]
        if not len(keep):
            continue
        if children is not None:
            stack.extend((child, keep) for child in children)
            continue
        rays, starts = dirs[keep], origins[keep]
        for i in leaf:
            tri = scene.triangles[i]
            a, b = tri[1] - tri[0], tri[2] - tri[0]
            cross = _cross(rays, b)
            det = cross @ a
            invdet = np.divide(1, det, out=np.zeros_like(det), where=np.abs(det) > 1e-12)
            offset = starts - tri[0]
            v = (offset * cross).sum(axis=1) * invdet
            q = _cross(offset, a)
            w = (rays * q).sum(axis=1) * invdet
            t = (q @ b) * invdet
            met = (v >= -1e-10) & (w >= -1e-10) & (v + w <= 1 + 1e-10) & (t > EPS) & (t < dist[keep])
            indices = keep[met]
            hit[indices] = i
            dist[indices] = t[met]
    return hit, dist


def _axes(normal):
    tilt = float(np.degrees(np.arccos(np.clip(normal[2], -1, 1))))
    az = float(np.degrees(np.arctan2(-normal[0], -normal[1]))) if tilt > 1e-9 else 0.0
    return tilt, az, nearshade.plane_axes(tilt, az)


def _row_shadows(group, sampled, d, suns, mask, boundary):
    """Inverse projection on a horizontal emitter. At a given sun every face in a row
    projects to the same strip. Look up only the strips spanning a sample, then the
    preceding left endpoint along the strip. Return to GEOS for numeric boundaries."""
    _, axes, z, side, rows, starts, width, stride, left, right = group
    x, y = (sampled[:, :2] @ axes.T).T
    dx, dy = ((suns[:, :2] @ axes.T) / suns[:, 2:]).T
    run, rise = side[:2] @ axes.T
    run, rise = run - side[2] * dx, rise - side[2] * dy
    pad = 4 * EPS
    # Keep temporary arrays bounded even for a large set of reflected samples.
    step = max(1, (1 << 17) // len(x))
    for start in range(0, len(suns), step):
        resources.checkpoint()
        block = slice(start, start + step)
        v = y + (z - d) * dy[block, None]
        end = v - rise[block, None]
        lo = np.searchsorted(rows, np.minimum(v, end) - pad)
        hi = np.searchsorted(rows, np.maximum(v, end) + pad)
        c, p = np.nonzero(lo < hi)
        r = lo[c, p]
        while len(r):
            sun = c + start
            height = rise[sun]
            t = (v[c, p] - rows[r]) / np.where(height == 0, 1., height)
            u = x[p] + (z - d) * dx[sun] - t * run[sun]
            key = u + stride * r
            k = np.searchsorted(starts, key, side="right") - 1
            gap = key - starts[k]
            hit = (k >= 0) & (gap <= width)
            # The search must stay in this row even when a grazing projection is far outside it.
            hit &= (u >= left) & (u <= right)
            mask[sun[hit], p[hit]] = True
            margin = pad * (1 + abs(run[sun]) / np.maximum(abs(height), pad))
            close = ((abs(height) < pad) | (abs(gap - width) < margin) | (abs(gap) < margin)
                     | (abs(starts[np.minimum(k + 1, len(starts) - 1)] - key) < margin)
                     | (np.minimum(t, 1 - t) * abs(height) < pad))
            boundary[sun[close]] = True
            more = r + 1 < hi[c, p]
            c, p, r = c[more], p[more], r[more] + 1


def _covered(hulls, at, xy):
    """Test convex hulls against all their supporting half-planes
    in parallel. On a line or an ambiguous edge defer to the union as before."""
    import shapely

    sizes = shapely.get_num_coordinates(hulls)
    offset = np.cumsum(sizes) - sizes
    points = shapely.get_coordinates(hulls)
    x, y = xy.T
    distance = np.full(len(at), np.inf)
    sign = np.where(shapely.is_ccw(shapely.get_exterior_ring(hulls)), -1., 1.)
    for k in range(sizes.max() - 1):
        ids = np.flatnonzero(sizes[at] > k + 1)
        i = offset[at[ids]] + k
        a = points[i]
        dx, dy = (points[i + 1] - a).T
        cross = (x[ids] - a[:, 0]) * dy - (y[ids] - a[:, 1]) * dx
        distance[ids] = np.minimum(distance[ids], sign[at[ids]] * cross / np.maximum(np.hypot(dx, dy), 1e-30))
    return distance > 0, (abs(distance) <= EPS) | (sizes[at] < 4)


def _point_shadows(scene, plane, sampled, needed, solids, detail):
    """Test projected hulls at the samples. On numeric boundaries use the original GEOS union."""
    import shapely

    tilt, az, (n, u, v) = plane
    d = float(sampled[0] @ n)
    axes = np.stack((u, v))
    vectors, front = nearshade._lit_suns(n, needed)
    suns = vectors[front]
    boundary = np.zeros(len(suns), dtype=bool)
    xy = sampled @ axes.T
    points = shapely.points(xy)
    tree = shapely.STRtree(points)
    mask = np.zeros((len(suns), len(points)), dtype=bool)
    if len(solids) >= nearshade.MIN_ROW_PANELS and np.array_equal(n, UP):
        handled = set()
        for group in nearshade.panel_rows(solids):
            if min(group.z, group.z + group.side[2]) > d + 2 * EPS:
                _row_shadows(group, sampled, d, suns, mask, boundary)
                handled.update(group.indices)
        solids = [s for i, s in enumerate(solids) if i not in handled]
    # Cap the worst-case STRtree result (two index arrays) at 4 MiB on a 64-bit machine.
    step = max(1, (1 << 18) // len(points))
    for solid in detail.counted(_("Projecting shadows of solids"), solids):
        vertices = nearshade._projected_vertices(solid, n, d, axes, suns)
        if vertices is None:
            continue
        for start in range(0, len(suns), step):
            resources.checkpoint()
            part = vertices[start : start + step]
            boxes = shapely.box(*(part.min(axis=1) - EPS).T, *(part.max(axis=1) + EPS).T)
            cell, point = tree.query(boxes)
            unseen = ~mask[start + cell, point]
            cell, point = cell[unseen], point[unseen]
            if len(cell):
                used, inverse = np.unique(cell, return_inverse=True)
                hulls = nearshade._projection_hulls(part[used])
                if len(point) > 1024 and shapely.get_num_coordinates(hulls).max() <= 16:
                    covered, close = _covered(hulls, inverse, xy[point])
                else:
                    samples = points[point]
                    edges = np.where(shapely.get_dimensions(hulls) == 2, shapely.boundary(hulls), hulls)
                    close = shapely.dwithin(edges[inverse], samples, EPS)
                    covered = shapely.covers(hulls[inverse], samples)
                boundary[start + cell[close]] = True
                mask[start + cell[covered], point[covered]] = True
    if boundary.any():
        # Noding overlapping edges in a GEOS union can move its boundary by a few ulps.
        # EPS only selects the exact union path, never the lit/shaded classification.
        cells = np.zeros_like(front)
        cells[front] = boundary
        reference = _boundary_cast(scene, tilt, az, n, d, axes, cells, detail)
        rows = np.flatnonzero(boundary)
        mask[rows] = False
        cell, point = tree.query(reference.shadow, predicate="covers")
        mask[rows[reference.cells[cell]], point] = True
    return front, mask


_SUN_SHADOWS = resources.cache("shading", nearshade._cast_bytes)


def _boundary_cast(scene, tilt, az, n, d, axes, cells, detail):
    key = resources.fingerprint(scene.mark, round(tilt, 7), round(az, 7), round(d, 7), cells)
    found = _SUN_SHADOWS.get(key)
    if found is not None:
        return found
    start = time.perf_counter()
    bounds = None
    floor = np.allclose(n, UP, atol=1e-8) and abs(d) < EPS
    if not floor:
        coplanar = scene.emits & (np.abs(scene.triangles @ n - d).max(axis=1) < 1e-6)
        if coplanar.any():
            xy = scene.triangles[coplanar].reshape(-1, 3) @ axes.T
            bounds = (*xy.min(axis=0), *xy.max(axis=0))
    found = nearshade._cast(scene.solids, tilt, az, d, bounds, cells, 0.0, detail=detail)
    _SUN_SHADOWS.put(key, found, cost=time.perf_counter() - start)
    return found


_SOLAR_TABLES = resources.cache("shading", lambda table: table.nbytes)


def _solar_table(scene, normal, points, weights, needed, owner, count, detail=QUIET):
    # First hits and sky visibility are traced against the whole current scene. The direct flux of
    # their emitting patch depends only on solids reachable by its sampled solar directions.
    solids = nearshade.shadow_candidates(scene.solids, points, normal, float((points @ normal).min()))
    key = resources.fingerprint(normal, points, weights, needed, owner, count,
                                [(s.panel, s.corners.dtype.str, s.corners.shape, s.corners.tobytes()) for s in solids])
    found = _SOLAR_TABLES.get(key)
    if found is not None:
        return found
    start = time.perf_counter()
    table = _compute_solar_table(scene, normal, points, weights, needed, owner, count, detail, solids=solids)
    _SOLAR_TABLES.put(key, table, cost=time.perf_counter() - start)
    return table


def _compute_solar_table(scene, normal, points, weights, needed, owner, count, detail=QUIET, *, solids=None):
    """Weighted lit area as a function of sun direction, using the same convex projections as beam shading."""
    plane = _axes(normal)
    if len(points) < 12:
        # A tiny visible feature has only a handful of return points. Trace those rays directly.
        n = plane[2][0]
        vectors, front = nearshade._lit_suns(n, needed)
        suns = vectors[front]
        targets = np.repeat(points + 4 * EPS * n, len(suns), axis=0)
        hits, _ = _trace(scene, targets, np.tile(suns, (len(points), 1)), ground=False)
        mask = (hits >= 0).reshape(len(points), len(suns)).T
    else:
        front, mask = _point_shadows(scene, plane, points, needed, scene.solids if solids is None else solids, detail)
    table = np.zeros(
        (count, 2, len(nearshade.ELEVATIONS) * len(nearshade.AZIMUTHS)),
        dtype=np.float32,
    )
    # On a grazing boundary, the direct flux of this plane itself tends to zero.
    for i in np.unique(owner):
        use = owner == i
        table[i][:, front] = weights[:, use] @ (~mask[:, use]).T
    return table.reshape(count, 2, len(nearshade.ELEVATIONS), len(nearshade.AZIMUTHS))


def _iam(cosines, module, b0):
    from .simulate import profile_iam

    profile = module.iam_profile if module is not None else None
    if profile:
        return profile_iam(
            np.degrees(np.arccos(np.clip(cosines, 0, 1))),
            profile["theta"],
            profile["iam"],
        )
    return np.clip(1.0 - b0 * (1.0 / np.maximum(cosines, 1e-12) - 1.0), 0.0, 1.0)


def _paths(scene, corners, tilt, azimuth, horizon, module, b0, rays):
    """Directional beam and isotropic-sky transfer for an area-weighted group of coplanar rectangles."""
    n, _, _ = nearshade.plane_axes(tilt, azimuth)
    if tilt == 0 and (
        not scene.emits.any() or scene.triangles[scene.emits, :, 2].max() <= corners[:, :, 2].min() + EPS
    ):
        return
    q = qmc.Sobol(7, scramble=True, seed=701).random_base2(int(np.log2(rays))).T
    if q.shape[1] != rays:
        raise ValueError("the Sobol ray budget must be a power of two")
    selected = np.repeat(np.arange(len(corners)), rays)
    q = np.tile(q, (1, len(corners)))
    c = corners[selected]
    pos = c[:, 0] + q[0, :, None] * (c[:, 1] - c[:, 0]) + q[1, :, None] * (c[:, 3] - c[:, 0])
    z = 2 * q[3] - 1
    el = 0.5 * np.pi * z * np.abs(z)
    phi = 2 * np.pi * q[2]
    ray = np.column_stack([np.cos(el) * np.cos(phi), np.cos(el) * np.sin(phi), np.sin(el)])
    cosine = ray @ n
    weight = 4 * np.pi * np.abs(z) * np.cos(el) * np.maximum(0, cosine) / rays
    front = weight > 0
    if len(scene.triangles) > 128 and scene.emits.sum() < 256:
        # An upward ray missing every emitting solid can hit only an absorbing face or sky.
        # Apply the same slab test before visiting the much larger tree of opaque panels.
        possible = ray[:, 2] < 0
        for solid in scene.solids:
            if solid.panel:
                continue
            lo, hi = solid.corners.min(0) - EPS, solid.corners.max(0) + EPS
            if hi[2] < pos[:, 2].min():
                continue
            idx = np.flatnonzero(front & ~possible)
            if not len(idx):
                break
            inv = np.divide(1, ray[idx], out=np.full((len(idx), 3), 1e15), where=np.abs(ray[idx]) > 1e-15)
            possible[idx] |= _slabs(lo, hi, pos[idx], inv)
        front &= possible
    hit, t = _trace(scene, pos[front], ray[front])
    normals = np.vstack([scene.normals, UP])
    emit = np.r_[scene.emits, True]
    keep = (hit >= 0) & emit[hit] & ((ray[front] * normals[hit]).sum(axis=1) < 0)
    if not keep.any():
        return
    idx = np.flatnonzero(front)[keep]
    points = pos[idx] + t[keep, None] * ray[idx]
    ns = normals[hit[keep]]
    weights = np.stack([weight[idx], weight[idx] * _iam(cosine[idx], module, b0)])
    planes = np.round(np.column_stack([ns, (points * ns).sum(axis=1)]), 7)
    _, groups = np.unique(planes, axis=0, return_inverse=True)
    for group in range(int(groups.max()) + 1):
        chosen = np.flatnonzero(groups == group)
        f = ns[chosen[0]]
        _, _, (_, u, v) = _axes(f)
        r = np.sqrt(q[4, idx[chosen]])
        phi = 2 * np.pi * q[5, idx[chosen]]
        sky_rays = (r * np.cos(phi))[:, None] * u + (r * np.sin(phi))[:, None] * v + np.sqrt(1 - r * r)[:, None] * f
        p = points[chosen]
        i, _ = _trace(scene, p + EPS * 4 * f, sky_rays, ground=False)
        visible = (i < 0) & (sky_rays[:, 2] > 0)
        if horizon is not None:
            az = np.degrees(np.arctan2(sky_rays[:, 0], sky_rays[:, 1])) % 360
            visible &= np.degrees(np.arcsin(np.clip(sky_rays[:, 2], -1, 1))) > horizon.at(az)
        w = weights[:, chosen]
        owner = selected[idx[chosen]]
        yield f, p, w, owner, visible, q[6, idx[chosen]]


def transport(scene, corners, tilt, azimuth, needed, horizon, module, b0, rays=RAYS, *, detail=QUIET):
    count = len(corners)
    out = []
    detail.report(_("Tracing reflected light paths"))
    for f, p, w, owner, visible, _hour in _paths(scene, corners, tilt, azimuth, horizon, module, b0, rays):
        diffuse = np.array([np.bincount(owner, weights=row * visible, minlength=count) for row in w]).T
        out.append((f, diffuse, _solar_table(scene, f, p, w, needed, owner, count, detail)))
    return out


def _direct_flux(n, vec, ghi, dhi, dni, sun):
    direct = np.maximum(ghi - dhi, 0) if n[2] > 1 - 1e-9 else np.maximum(vec @ n, 0) * dni
    return np.where((sun.elevation > 0) & ~sun.blocked, direct, 0)


def annual(scene, corners, tilt, azimuth, light, *, rays=512):
    """Annual-only map quadrature. Importance-sample solar hours by incident direct energy on the emitter."""
    total = np.zeros(len(corners))
    sun = light.sun
    vec = nearshade.sun_vectors(sun.azimuth, sun.elevation)
    ghi, dhi, dni = (light.meteo.data[name].to_numpy() for name in ("ghi", "dhi", "dni"))
    sky_sum = np.where(sun.elevation > 0, dhi, 0).sum()
    for normal, points, weights, owner, sky, hour in _paths(
        scene, corners, tilt, azimuth, light.horizon, None, 0.0, rays
    ):
        flux = _direct_flux(normal, vec, ghi, dhi, dni, sun)
        emitted = sky * sky_sum
        cdf = np.cumsum(flux)
        if cdf[-1] > 0:
            when = np.searchsorted(cdf, hour * cdf[-1], side="right")
            seen, _ = _trace(scene, points + 4 * EPS * normal, vec[when], ground=False)
            emitted = emitted + (seen < 0) * cdf[-1]
        total += np.bincount(owner, weights=weights[0] * emitted, minlength=len(corners))
    return light.losses.albedo * total / 1000


_CACHED = resources.cache(
    "shading",
    lambda terms: sum(n.nbytes + w.nbytes + t.nbytes for n, w, t in terms) + 128,
)


def _terms_key(scene, corners, tilt, azimuth, needed, horizon, losses, module, rays):
    return resources.fingerprint(
        scene.mark,
        rays,
        corners,
        tilt,
        azimuth,
        needed,
        horizon,
        losses.iam_b0,
        module.iam_profile if module is not None else None,
    )


def irradiance(scene, corners, tilt, azimuth, meteo, sun, losses, horizon=None, module=None, *, rays=RAYS, detail=QUIET):
    """Hourly incident and glass-transmitted irradiance in W/m², using the project albedo once."""
    needed = nearshade.needed_cells(sun.azimuth, sun.elevation)
    key = _terms_key(scene, corners, tilt, azimuth, needed, horizon, losses, module, rays)
    terms = _CACHED.get(key)
    if terms is None:
        start = time.perf_counter()
        terms = transport(scene, corners, tilt, azimuth, needed, horizon, module, losses.iam_b0, rays, detail=detail)
        _CACHED.put(key, terms, cost=time.perf_counter() - start)
    return _hourly(terms, len(corners), meteo, sun, losses)


def _hourly(terms, count, meteo, sun, losses):
    """The hours of `count` receivers from their transfer terms."""
    vec = nearshade.sun_vectors(sun.azimuth, sun.elevation)
    d = meteo.data
    ghi, dhi, dni = (d[name].to_numpy() for name in ("ghi", "dhi", "dni"))
    up = sun.elevation > 0
    result = np.zeros((2, count, len(d)))
    weights = nearshade._weights(nearshade._corners(sun.azimuth, sun.elevation))
    diffuse = np.where(up, dhi, 0)
    for n, sky, beam in terms:
        direct = _direct_flux(n, vec, ghi, dhi, dni, sun)
        incident = nearshade._read(beam.reshape(count * 2, -1), slice(None), weights)
        result += sky.T[:, :, None] * diffuse + direct * incident.reshape(count, 2, -1).swapaxes(0, 1)
    result *= losses.albedo
    return result


COHORT = 8              # receivers that share their projection and sky rays (groups)


def groups(corners, *, size=COHORT):
    """Spatial cohorts share projection and sky rays. Each receiver keeps its own first-hit measurements."""
    centres = corners.mean(axis=1)
    order = np.lexsort((centres[:, 0], centres[:, 1], centres[:, 2]))
    for start in range(0, len(order), size):
        idx = order[start : start + size]
        yield idx, corners[idx]


def _receiver_batch(count, hours, retain, reserved):
    # The only array proportional to receivers * hours is the electrical correction, when requested: it must fit, and
    # the cohorts take what is left. Per-worker room already accounts for the shared caches; the preceding arrays of
    # this year are live too. Without it (the sun map's modules) a whole cohort holds about 6 MiB, whatever the room:
    # on a PC with less than memory.RESERVE free the room is nothing, and the map's modules, refused for want of
    # 0.8 MiB, stopped the map as over its job's quota (19/12/2026: 311 MB held against 2 GiB).
    if not retain:
        return COHORT
    matrix = count * hours * np.dtype(np.float32).itemsize
    fixed = count * 8 + hours * 16
    per_receiver = hours * 24 + RAYS * 256
    room = max(0, resources.room() - reserved)
    slots = (room - matrix - fixed) // per_receiver
    if slots < 1:
        raise MemoryError(
            _(
                "The memory budget for reflected light is exhausted. This array needs at least "
                "{need} MiB and {room} MiB are available."
            ).format(need=number((matrix + fixed + per_receiver) / 2**20, 1), room=number(room / 2**20, 1))
        )
    return min(COHORT, slots)


class _Cohorts(NamedTuple):
    """What every cohort of one array shares: read once by each process of the pool (resources.map_shared)."""
    scene: Scene
    tilt: float
    azimuth: float
    meteo: object
    sun: object
    losses: object
    horizon: object
    module: object
    needed: object


def _cohort(job, item):
    """One cohort's hours as float32 (incident, through the glass), with its transfer terms when made here (None when
    they came with the item) and the seconds they took: in a process of the pool or here, the same operations."""
    corners, terms = item
    made, seconds = None, 0.0
    if terms is None:
        start = time.perf_counter()
        terms = made = transport(job.scene, corners, job.tilt, job.azimuth, job.needed, job.horizon, job.module,
                                 job.losses.iam_b0)
        seconds = time.perf_counter() - start
    raw, glass = _hourly(terms, len(corners), job.meteo, job.sun, job.losses)
    return made, raw.astype(np.float32), glass.astype(np.float32), seconds


def modules(scene, placed, tilt, azimuth, meteo, sun, losses, horizon, module, *, electrical, reserved=0, workers=None,
            detail=QUIET):
    """Stream optical means and individual annual totals; keep only the electrical hourly deviations when needed.
    The cohorts are independent: on `workers` processes at once (`resources.workers_for` when None), each with the
    same operations on the same numbers as one after the other, and summed here in their order. The progress counts
    the modules done, the only count of this step (a count inside it sent the bar back at every cohort)."""
    count, hours = len(placed), len(meteo.data)
    keep = electrical and count > 1
    batch = _receiver_batch(count, hours, keep, reserved)
    means = np.zeros((2, hours))
    annual = np.empty(count)
    differences = np.empty((count, hours), dtype=np.float32) if keep else None
    corners = nearshade.modules_corners(placed)
    cohorts = list(groups(corners, size=batch))
    needed = nearshade.needed_cells(sun.azimuth, sun.elevation) if cohorts else None
    keys = [_terms_key(scene, part, tilt, azimuth, needed, horizon, losses, module, RAYS) for _idx, part in cohorts]
    items = [(part, _CACHED.get(key)) for (_idx, part), key in zip(cohorts, keys, strict=True)]
    if workers is None:
        workers = resources.workers_for(len(items), weight=count * RAYS)
    job = _Cohorts(scene, tilt, azimuth, meteo, sun, losses, horizon, module, needed)
    completed = 0
    label = _("Reflected light on modules")
    detail.report(label, completed, count)
    results = resources.map_shared(_cohort, job, items, workers)
    try:
        for (idx, _part), key, (made, incident, effective, seconds) in zip(cohorts, keys, results, strict=False):
            if made is not None:
                _CACHED.put(key, made, cost=seconds)
            means[0] += incident.sum(axis=0, dtype=np.float64)
            means[1] += effective.sum(axis=0, dtype=np.float64)
            annual[idx] = incident.sum(axis=1, dtype=np.float64) / 1000
            if keep:
                differences[idx] = effective
            completed += len(idx)
            detail.report(label, completed, count)
    finally:
        results.close()
    means /= count
    if keep:
        # In-place ufunc: the hourly row is broadcast without a second receiver-by-hour allocation.
        np.subtract(differences, means[1], out=differences)
        differences *= 1 - losses.soiling / 100
    return means[0], means[1], annual, differences
