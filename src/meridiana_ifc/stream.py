"""Spatial batches for the read-only IFC viewers. No Qt or application imports."""
from __future__ import annotations

import os
from collections import defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

from . import archive, ifc_mesh, ifc_scan, inspection, scene

# One transfer holds at most this many triangles (at most three xyz vertices per triangle).
BATCH = 160_000
MOTION_THRESHOLD = 250_000
MAX_GEOMETRY_BYTES = 2 << 30


def scan_source(path, context=None, folder=None, *, on_structure=None):
    """Keep the original file as source and revision even when scanning an extracted member."""
    from . import open_ifc

    path = Path(path)
    if path.suffix.lower() not in (".ifc", ".ifczip"):
        raise ValueError("Expected IFC or IFCZIP")
    before = path.stat()

    def progress(value, _phase):
        if context:
            context.progress(value * 0.8, 1)

    source = path
    if path.suffix.lower() == ".ifczip":
        if folder is None:
            with TemporaryDirectory() as work:
                return scan_source(path, context, work, on_structure=on_structure)
        source = archive.unpack(path, folder, context.checkpoint if context else lambda: None)
    workers = min(4, os.cpu_count() or 1) if context else 1
    scan = open_ifc(source, workers=workers, progress=progress, outlines=False, on_structure=on_structure,
                    checkpoint=getattr(context, "checkpoint", None))
    scan.path = str(path)
    scan._model.map_points.clear()
    return scan, before


def catalogue(scan, before, *, deferred=False, normalize=None):
    data = inspection.catalogue(scan, deferred=deferred, normalize=normalize)
    after = Path(scan.path).stat()
    if (before.st_size, before.st_mtime_ns) != (after.st_size, after.st_mtime_ns):
        raise ValueError("The IFC changed during opening")
    return data


class Instances:
    """One local index and one STEP number per translated copy, including the first."""
    def __init__(self, base, ids, offsets):
        self.base, self.ids, self.offsets = base, ids, offsets
        self.low = base.low.min(0) + offsets
        self.high = base.high.max(0) + offsets

    @property
    def vertices(self):
        return self.base.vertices

    @property
    def faces(self):
        return self.base.faces

    def adjacent(self, step, triangle):
        for n in np.flatnonzero(self.ids == step):
            for batch in self.base.adjacent(self.base.ids[0], triangle - self.offsets[n]):
                yield batch + self.offsets[n]

    def cast(self, origin, direction, near, far, *, with_normal=False, hidden=()):
        result = None
        for n, enter in inspection.candidates(self.low, self.high, origin, direction, near, far):
            if enter > far:
                break
            if self.ids[n] in hidden:
                continue
            hit = self.base.cast(origin - self.offsets[n], direction, near, far, with_normal=with_normal)
            if hit:
                far = hit[0]
                result = far, int(self.ids[n])
                if with_normal:
                    result += (hit[2], hit[3] + self.offsets[n])
        return result


def _groups(scan, builder, centre, cache, checkpoint=None):
    """Share a body or a single representation map only for identical linear transforms and styles."""
    model = scan._model
    groups = defaultdict(list)
    for number, e in enumerate(scan.elements):
        if checkpoint and number % 256 == 0:
            checkpoint()
        key, offset = e.id, np.zeros(3)
        if e.id not in model.voids:
            try:
                fields = model.get(e.id)[1]
                body = model.body_of(fields[6])
                items = model.get(body)[1][3]
                matrix = model.placement(fields[5], cache)
                source = ("body", body)
                if len(items) == 1 and model.type_of(items[0]) == "IFCMAPPEDITEM":
                    mapped = model.get(items[0])[1]
                    source = ("map", mapped[0], builder.colours.get(items[0]))
                    matrix = matrix @ model.operator(mapped[1])
                key = source, matrix[:3, :3].tobytes(), e.cls
                offset = matrix[:3, 3].copy()
            except (ValueError, TypeError, IndexError, KeyError, AttributeError):
                # The builder handles incomplete geometry using the normal omission policy.
                pass
        groups[key].append((e, offset))
    # Keep neighbours together so frustum culling can reject more than a whole material at once.
    def tile(group):
        e = group[0][0]
        return tuple(np.floor((np.asarray(e.lo) - centre) / 20))
    return sorted(groups.values(), key=tile)


def _chunks(vertices, faces):
    if len(faces) <= BATCH and len(vertices) <= 3 * BATCH:
        yield vertices, faces
    else:
        for i in range(0, len(faces), BATCH):
            ids, inverse = np.unique(faces[i:i+BATCH], return_inverse=True)
            yield vertices[ids], inverse.reshape(-1, 3)


def _piece(parts, key, copies=None):
    vertices, faces = ifc_mesh._join([(v, f) for _, v, f in parts])
    rows = np.array([(step, 0, len(f)) for step, _, f in parts], np.int64)
    index = inspection.PieceIndex(vertices, np.ascontiguousarray(faces, dtype="<u4"), rows)
    if copies is not None:
        index = Instances(index, *copies)
    lo, hi = index.low.min(0), index.high.max(0)
    if not np.isfinite([lo, hi]).all():
        raise ValueError("Invalid IFC bounds")
    return index, tuple(min(1., c * ifc_mesh.QUANTUM) for c in key), lo.tolist(), hi.tolist()


def pieces(scan, centre, context):
    """Yield full resolution pickable batches without assembling a monolithic vertex or index array."""
    builder = ifc_mesh._Builder(scan._model, ifc_mesh.styles(scan._model))
    cache = {}
    groups = _groups(scan, builder, centre, cache, getattr(context, "checkpoint", None))
    pending = defaultdict(list)
    counts = defaultdict(int)
    first = True
    for n, group in enumerate(groups):
        if n % 32 == 0:
            context.progress(.8 + .18*n/len(groups), 1)
        e, anchor = group[0]
        try:
            parts = builder.element(e.id, cache)
        except (ValueError, TypeError, IndexError, KeyError, AttributeError):
            continue
        for v, f, colour in parts:
            if not len(f):
                continue
            key = ifc_mesh.colour_key(e, colour)
            points = scene.positions(v * scan.unit_m - centre)
            offsets = scene.positions((np.array([o for _, o in group]) - anchor) * scan.unit_m)
            # Tiny groups cost more draw calls than they save. They still share the tessellation.
            shared = len(group) >= 4 or (len(group) > 1 and len(f) >= 1024)
            for vertices, faces in _chunks(points, f):
                if shared:
                    ids = np.array([item.id for item, _ in group], np.int64)
                    yield _piece([(e.id, vertices, faces)], key, (ids, offsets))
                    first = False
                    continue
                for (item, _), delta in zip(group, offsets, strict=True):
                    if counts[key] and counts[key] + len(faces) > BATCH:
                        yield _piece(pending.pop(key), key)
                        counts[key] = 0
                        first = False
                    pending[key].append((item.id, vertices + delta, faces))
                    counts[key] += len(faces)
                    if first and counts[key] >= 12_000:
                        yield _piece(pending.pop(key), key)
                        counts[key] = 0
                        first = False
    for key in list(pending):
        yield _piece(pending.pop(key), key)


def _clusters(centres, order, budget):
    """Split at the spatial median, once, in the reader."""
    if budget <= 1 or len(order) == 1:
        yield order
        return
    points = centres[order]
    axis = np.ptp(points, axis=0).argmax()
    mid = len(order) // 2
    order = order[points[:, axis].argpartition(mid)]
    for ids in (order[:mid], order[mid:]):
        yield from _clusters(centres, ids, budget // 2)


def motion_data(scan, centre):
    """Keep contiguous runs of neighbours and their original owner and bounds."""
    ids = np.asarray([e.id for e in scan.elements], dtype="<i8")
    lo = np.asarray([e.lo for e in scan.elements]) - centre
    hi = np.asarray([e.hi for e in scan.elements]) - centre
    budget = BATCH // 12
    order = np.arange(len(ids))
    if len(order) > budget:
        runs = list(_clusters(lo + hi, order, budget))
        order = np.concatenate(runs)
        groups = np.repeat(np.arange(len(runs)), [len(run) for run in runs])
    else:
        groups = order
    return ids[order], groups.astype("<i8"), lo[order].astype("<f4"), hi[order].astype("<f4")


def boxes(data, hidden=()):
    """Recompute only on a visibility change. Empty clusters have no representation."""
    ids, groups, lo, hi = data
    if (not all(type(a) is np.ndarray for a in data) or ids.ndim != 1
            or not 0 < len(ids) <= ifc_scan.MAX_PRODUCTS or ids.dtype != "<i8"
            or groups.shape != ids.shape or groups.dtype != "<i8"
            or groups[0] != 0 or groups[-1] >= BATCH // 12 or (np.diff(groups) < 0).any()
            or any(a.shape != (len(ids), 3) or a.dtype != "<f4" or not np.isfinite(a).all()
                   for a in (lo, hi)) or (lo > hi).any()):
        raise ValueError("Invalid motion bounds")
    if hidden:
        keep = ~np.isin(ids, list(hidden))
        if not keep.any():
            return None
        groups, lo, hi = groups[keep], lo[keep], hi[keep]
    starts = np.flatnonzero(np.r_[True, groups[1:] != groups[:-1]])
    if len(starts) != len(lo):
        lo, hi = np.minimum.reduceat(lo, starts), np.maximum.reduceat(hi, starts)
    corners = np.array([[x, y, z] for x in (0, 1) for y in (0, 1) for z in (0, 1)], bool)
    faces = np.array([[0,1,3],[0,3,2],[4,6,7],[4,7,5],[0,4,5],[0,5,1],
                      [2,3,7],[2,7,6],[0,2,6],[0,6,4],[1,5,7],[1,7,3]], np.uint32)
    vertices = np.where(corners, hi[:, None], lo[:, None]).reshape(-1, 3)
    indices = faces + 8*np.arange(len(lo), dtype=np.uint32)[:, None, None]
    return scene.positions(vertices), indices.reshape(-1, 3)
