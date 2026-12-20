"""Portable IFC view documents. Only already opened models can be bound to a view."""
from __future__ import annotations

import json
import math
from dataclasses import dataclass

from .ruler import SPECS, Probe, reading

MAX_BYTES = 16 * 1024 * 1024
VERSION = "ifc-view/1"


class Mismatch(ValueError):
    """The saved federation and the currently loaded one cannot be matched safely."""


@dataclass
class Restore:
    viewport: dict
    visibility: list
    selection: tuple
    measurements: list


def _check(condition):
    if not condition:
        raise ValueError("Invalid IFC view")


def _number(value):
    return type(value) in (int, float) and abs(value) <= 1e12


def _vector(value, length=3):
    _check(isinstance(value, list) and len(value) == length and all(map(_number, value)))
    return value


def _unit(value, length=3):
    _check(abs(math.hypot(*_vector(value, length)) - 1) < 1e-6)


def viewport(data, origin):
    camera, section = data["camera"], data["section"]
    _check(set(camera) == {"position", "target", "rotation", "fov", "ortho"})
    _check(_number(camera["fov"]) and 0 < camera["fov"] < 180 and type(camera["ortho"]) is bool)
    _unit(camera["rotation"], 4)
    _check(math.dist(_vector(camera["position"]), _vector(camera["target"])) > 0)
    _check(set(section) == {"frame", "limits", "active", "oriented"})
    _check(type(section["active"]) is bool and type(section["oriented"]) is bool)
    limits = _vector(section["limits"], 6)
    _check(all(limits[i] < limits[i+3] for i in range(3)))
    frame = section["frame"]
    _check(set(frame) == {"origin", "axes"})
    a, b, c = frame["axes"]
    for axis in (a, b, c):
        _unit(axis)
    cross = [a[i-2]*b[i-1] - a[i-1]*b[i-2] for i in range(3)]
    _check(math.dist(cross, c) < 1e-6)
    # Scene coordinates are east, up, south. The first loaded file sets the floating origin.
    x, y, z = (u-v for u, v in zip(_vector(data["origin"]), origin, strict=True))
    for point in (camera["position"], camera["target"], _vector(frame["origin"])):
        point[:] = [point[0]+x, point[1]+z, point[2]-y]
    return {"camera": camera, "section": section}


def _measurements(rows):
    _check(isinstance(rows, list) and len(rows) <= 10000)
    for row in rows:
        mode = row["mode"]
        _check(mode in SPECS and 0 < len(row["points"]) <= 4096)
        points = []
        for point, kind in zip(row["points"], row["kinds"], strict=True):
            _check(kind in ("vertex", "edge", "midpoint", "face", "free"))
            points.append(Probe(tuple(_vector(point)), kind))
        result = reading(mode, points)
        _check(result is not None)
        yield mode, points, result


def _match(records, layers):
    """Reserve exact sources before considering unique renames. Never infer a revision by STEP or GUID."""
    if not records or len(records) != len(layers):
        raise Mismatch
    free = list(layers)
    bound = {}
    for i, record in enumerate(records):
        for layer in free:
            data = layer.model.catalogue
            if data["source"] == record["source"] and data["revision"] == record["revision"]:
                bound[i] = layer
                free.remove(layer)
                break
    for i, record in enumerate(records):
        if i not in bound:
            options = [layer for layer in free if layer.model.catalogue["revision"] == record["revision"]]
            if len(options) != 1:
                raise Mismatch
            bound[i] = options[0]
            free.remove(options[0])
    return [bound[i] for i in range(len(records))]


def _step(layer, step):
    _check(type(step) is int and str(step) in layer.model.catalogue["objects"])
    return step


def decode(raw, scene):
    """Prepare everything before mutating any live state."""
    _check(len(raw) <= MAX_BYTES)
    try:
        data = json.loads(raw)
        _check(data["format"] == VERSION and isinstance(data["models"], list))
        layers = _match(data["models"], scene.layers)
        visibility = []
        for layer, record in zip(layers, data["models"], strict=True):
            hidden = record["hidden"]
            _check(isinstance(hidden, list))
            visibility.append((layer, {_step(layer, step) for step in hidden}))
        selection = (None, None)
        if data["selection"] is not None:
            index, step = data["selection"]
            _check(type(index) is int and 0 <= index < len(layers))
            selection = layers[index], _step(layers[index], step)
        return Restore(viewport(data, scene.origin), visibility, selection, list(_measurements(data["measures"])))
    except (TypeError, KeyError, IndexError, RecursionError, OverflowError) as error:
        raise ValueError("Invalid IFC view") from error


def encode(scene, viewport, reference, ruler):
    records, selection = [], None
    for index, layer in enumerate(scene.layers):
        data = layer.model.catalogue
        records.append(dict(source=data["source"], revision=data["revision"], file=data["file"],
                            hidden=sorted(layer.hidden)))
        if reference and reference["instance"] == layer.model.instance:
            _check(reference["revision"] == data["revision"])
            selection = [index, reference["step"]]
    _check(not reference or selection is not None)
    measures = [dict(mode=m.mode, points=[p.point for p in m.points], kinds=[p.kind for p in m.points])
                for m in ruler.measures]
    payload = dict(format=VERSION, origin=scene.origin.tolist(), models=records,
                   selection=selection, measures=measures, **viewport)
    raw = json.dumps(payload, allow_nan=False, separators=(",", ":")).encode()
    decode(raw, scene)
    return raw
