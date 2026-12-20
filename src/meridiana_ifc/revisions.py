"""Compare supported IFC products before any viewer recentering, batching or float32 conversion."""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from functools import partial

import numpy as np

from . import inspection, stream
from .ifc_scan import SI_PREFIX, Ref, Typed

TOLERANCE = 0.0001  # metres, for translations and dimensions


@dataclass(frozen=True)
class Change:
    kind: str
    guid: str
    name: str
    cls: str
    before: int | None
    after: int | None
    detail: str = ""


@dataclass
class Report:
    counts: tuple[int, int]
    missing: tuple[int, int]
    omitted: tuple[int, int]
    changes: list[Change]
    offset: tuple = ()

    @property
    def incomplete(self):
        return any(self.missing) or not all(self.counts)


@dataclass
class _Product:
    step: int
    name: str
    cls: str
    properties: dict
    anchor: np.ndarray
    rotation: np.ndarray
    centre: np.ndarray
    shape: np.ndarray


def _unit(model, ref, depth=0):
    record = model.get(ref) if ref and depth < 8 else None
    if not record:
        return "", 1.
    kind, fields = record
    if kind == "IFCSIUNIT":
        power = {".AREAUNIT.": 2, ".VOLUMEUNIT.": 3}.get(fields[1], 1)
        return fields[3], SI_PREFIX.get(str(fields[2]).strip("."), 1.) ** power
    if kind == "IFCCONVERSIONBASEDUNIT":
        factor, base = model.get(fields[3])[1][:2]
        name, scale = _unit(model, base, depth + 1)
        return name, scale * float(factor.value if isinstance(factor, Typed) else factor)
    return inspection._unit(model.get, ref), 1.


def _normalize(model, value, ref):
    """Retain the dimension, convert explicit and project units to their base unit."""
    if isinstance(value, Typed):
        return _normalize(model, value.value, ref)
    if isinstance(value, list):
        return tuple(_normalize(model, item, ref) for item in value)
    if isinstance(value, Ref):
        return inspection._value(value)
    if isinstance(value, (float, int)):
        dimension, scale = _unit(model, ref)
        return dimension, round(value * scale, 9)
    return value


def _map_origin(model, scale):
    offsets = [i for i, (kind, _) in model.small.items() if kind == "IFCMAPCONVERSION"]
    if len(offsets) != 1:
        return np.zeros(3)
    args = model.get(offsets[0])[1]
    crs = model.get(args[1])
    if crs and len(crs[1]) > 6 and crs[1][6]:
        scale = _unit(model, crs[1][6])[1]
    return np.array(args[2:5], dtype=float) * scale


def _properties(data, obj):
    fields = {k: obj.get(k) for k in ("name", "cls", "description", "tag", "building", "storey", "type")}
    if fields["type"] == f"#{obj['type_id']}":
        fields["type"] = ""
    grouped = defaultdict(list)
    for _, (name, members) in inspection.property_sets(data, obj):
        for key, value in members.items():
            grouped[f"{name}.{key}"].append(value)
    fields.update({key: sorted(values, key=repr) for key, values in grouped.items()})
    return fields


def _surface(triangles, anchor, rotation):
    """Exact surface integrals on planar triangles, independent of diagonals, winding and subdivision.

    Compare extents, area, first and second moments and normal distribution in the product frame.
    A signature is a geometric test, not a proof of solid equality.
    """
    local = (triangles.reshape(-1, 3) - anchor) @ rotation
    low, high = local.min(axis=0), local.max(axis=0)
    centre = (low + high) / 2
    local -= centre
    a, b, c = local.reshape(-1, 3, 3).transpose(1, 0, 2)
    normals = np.cross(b - a, c - a)
    weights = np.linalg.norm(normals, axis=1)
    area = weights.sum()
    if not area:
        return None, None
    normals /= np.where(weights > 0, weights, 1)[:, None]
    weights /= area
    total = a + b + c

    def moment(v):
        return (v.T * weights) @ v

    covariance = (moment(total) + moment(a) + moment(b) + moment(c)) / 12
    return anchor + rotation @ centre, np.concatenate((
        high - low, [area / 2], weights @ total / 3, covariance.ravel(), moment(normals).ravel()
    ))


class _Progress:
    def __init__(self, context, side):
        self.context, self.side = context, side

    def progress(self, value, total):
        self.checkpoint()
        self.context.progress(self.side + value / total, 2.1)

    def checkpoint(self):
        self.context.checkpoint()


def _read(path, progress):
    scan, before = stream.scan_source(path, progress)
    model = scan._model
    data = stream.catalogue(scan, before, normalize=partial(_normalize, model))
    origin = _map_origin(model, scan.unit_m)
    products, cache = defaultdict(list), {}
    omitted = scan.omitted_products
    for i, element in enumerate(scan.elements):
        if progress and i % 64 == 0:
            progress.progress(.8 + .2 * i / len(scan.elements), 1)
        step = element.id
        triangles, _, skipped = model.element_triangles(step, cache)
        if skipped or not len(triangles):
            omitted += 1
            continue
        placement = model.placement(model.get(step)[1][5], cache)
        anchor, rotation = placement[:3, 3] * scan.unit_m, placement[:3, :3]
        centre, shape = _surface(triangles * scan.unit_m, anchor, rotation)
        if shape is None:
            omitted += 1
            continue
        fields = _properties(data, data["objects"][str(step)])
        products[element.guid].append(_Product(step, element.name, element.cls, fields, anchor + origin,
                                               rotation, centre + origin, shape))
    if progress:
        progress.progress(1, 1)
    return products, len(scan.elements), scan.missing_geometry_references, omitted


def _same(a, b):
    return np.allclose(a, b, atol=TOLERANCE, rtol=0)


def _offset(pairs):
    """Report a common coordinate shift separately. A lone move is never an anchor."""
    shifts = [pair[-1] for pair in pairs]
    if len(shifts) >= 2:
        median = np.median(shifts, axis=0)
        if not _same(median, 0) and sum(_same(d, median) for d in shifts) * 2 > len(shifts):
            return tuple(map(float, median))
    return ()


def compare(previous, current, *, context=None):
    """Keep only signatures between reads. Never infer a removal from an unreadable model."""
    old, n0, m0, o0 = _read(previous, _Progress(context, 0) if context else None)
    new, n1, m1, o1 = _read(current, _Progress(context, 1) if context else None)
    changes = []
    report = Report((n0, n1), (m0, m1), (o0, o1), changes)
    if report.incomplete:
        return report
    pairs = []
    for i, guid in enumerate(sorted(old.keys() | new.keys())):
        if context and i % 256 == 0:
            context.checkpoint()
        a, b = old.get(guid, ()), new.get(guid, ())
        ambiguous = not guid or len(a) > 1 or len(b) > 1
        # If a product on the other side could not be read, absence is not evidence.
        uncertain = (not a and o0) or (not b and o1)
        if ambiguous or not a or not b:
            for prior, group in ((True, a), (False, b)):
                kind = "ambiguous" if ambiguous or uncertain else "removed" if prior else "added"
                for product in group:
                    changes.append(Change(kind, guid, product.name, product.cls,
                                          product.step if prior else None, None if prior else product.step,
                                          "omitted" if uncertain and not ambiguous else ""))
        else:
            pairs.append((guid, a[0], b[0], *_placement(a[0], b[0])))
    report.offset = _offset(pairs)
    for i, pair in enumerate(pairs):
        if context and i % 256 == 0:
            context.checkpoint()
            context.progress(2 + .1 * i / len(pairs), 2.1)
        _compare_pair(changes, report.offset, *pair)
    if context:
        context.progress(1, 1)
    return report


def _placement(a, b):
    geometry = not np.allclose(a.shape, b.shape, atol=1e-7, rtol=1e-7)
    rotated = not np.allclose(a.rotation, b.rotation, atol=1e-8, rtol=0)
    # A resize can move the centre without changing placement. For identical
    # shapes the centre also catches translations baked into the vertices.
    delta = b.anchor - a.anchor if geometry or rotated else b.centre - a.centre
    return geometry, rotated, delta


def _compare_pair(changes, offset, guid, a, b, geometry, rotated, delta):
    def add(kind, detail=""):
        changes.append(Change(kind, guid, b.name, b.cls, a.step, b.step, detail))

    delta = delta - (offset or 0)
    if rotated or not _same(delta, 0):
        add("moved", " · ".join(f"{x:.6g}" for x in delta) + " m" + (" ↻" if rotated else ""))
    if geometry:
        add("geometry")
    fields = sorted(k for k in a.properties.keys() | b.properties.keys()
                    if a.properties.get(k) != b.properties.get(k))
    if fields:
        add("properties", ", ".join(fields))
