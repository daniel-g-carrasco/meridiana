"""Scene metres, with east, up and south axes. Input positions are east, north and up."""
import math

import numpy as np


def positions(vertices):
    result = np.empty_like(vertices, dtype="<f4")
    result[:, 0], result[:, 1], result[:, 2] = vertices[:, 0], vertices[:, 2], -vertices[:, 1]
    return result


def render_origin(centre, bottom):
    """Metric origin on the first layer's lowest plane, below its XY centre."""
    return np.asarray(centre, float) + [0., 0., bottom]


def placement(centre, origin):
    """Subtract metric coordinates before rounding to the precision of the renderer."""
    offset = positions(np.subtract(centre, origin).reshape(1, 3))[0].astype(float)
    if not np.isfinite(offset).all():
        raise ValueError("Invalid IFC model position")
    return offset


def bounds(low, high):
    """A sphere for fitting and a small working margin around the initial clipping planes."""
    low, high = (np.asarray(point, np.float32).astype(float) for point in (low, high))
    return ((low + high) / 2, max(0.001, float(np.linalg.norm(high - low) / 2)),
            [*(low - 0.1).tolist(), *(high + 0.1).tolist()])


def hit(entries, origin, direction, near, far, *, with_normal=False, neighbours=None):
    origin, direction = np.asarray(origin, float), np.asarray(direction, float)
    best = {}
    if with_normal:
        entries = list(entries)
    for entry in entries:
        index = entry['index']
        if index is None:
            continue
        angle = math.radians(entry['turn'])
        cosine, sine = math.cos(angle), math.sin(angle)
        inverse = np.array([[cosine, 0., -sine], [0., 1., 0.], [sine, 0., cosine]])
        local_origin = inverse @ (origin - entry['position'])
        local_direction = inverse @ direction
        found = index.cast(local_origin, local_direction, near, far, with_normal=with_normal,
                           hidden=entry.get("hidden", ()))
        if found is None:
            continue
        far, step = found[:2]
        point = local_origin + local_direction * far
        source_point = (entry['centre'] + np.array([point[0], -point[2], point[1]])).tolist()
        best = dict(name=entry['name'], index=step, point=(origin + far*direction).tolist(),
                    sourcePoint=source_point, token=entry["token"])
        if with_normal:
            best['normal'] = (inverse.T @ found[2]).tolist()
            triangle = found[3]
            position, rotation = entry["position"], inverse
    if best and with_normal:
        # A product can straddle material groups and stream batches. Check only the winning
        # product in its local coordinates before rotating the segment ends into scene space.
        indices = neighbours(best["token"]) if neighbours else (
            e["index"] for e in entries if e["index"] is not None and e["token"] == best["token"])
        corners = triangle @ rotation + position
        best["triangle"] = corners.tolist()
        best["edges"] = [corners[[i, (i+1) % 3]].tolist()
                         for i in boundary_edges(indices, best["index"], triangle)]
    return best


def boundary_edges(indices, step, triangle):
    """Exclude diagonals shared by coplanar triangles on opposite sides, regardless of winding."""
    keep = {0, 1, 2}
    for index in indices:
        for batch in index.adjacent(step, triangle):
            for i in sorted(keep):
                a, b, c = triangle[[i, (i+1) % 3, (i+2) % 3]]
                at_a = (batch == a).all(2)
                at_b = (batch == b).all(2)
                shared = at_a.any(1) & at_b.any(1)
                if not shared.any():
                    continue
                other = batch[shared[:, None] & ~(at_a | at_b)]
                normal = np.cross(b - a, c - a)
                across = np.cross(b - a, other - a)
                size = np.linalg.norm(normal) * np.linalg.norm(across, axis=1)
                if np.any((across @ normal) < -size * (1 - 1e-10)):
                    keep.remove(i)
            if not keep:
                return []
    return sorted(keep)
