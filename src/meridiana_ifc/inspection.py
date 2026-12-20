"""IFC object references, property sets and ray queries on the displayed indexed triangles."""
from __future__ import annotations

import hashlib
import json
import os
import uuid
from collections import Counter
from pathlib import Path

import numpy as np

from .ifc_scan import Ref, ScanError, Typed, parse_args


def source_id(path):
    return str(uuid.uuid5(uuid.NAMESPACE_URL, os.path.normcase(str(Path(path).resolve()))))


def _value(value):
    if isinstance(value, Typed):
        return _value(value.value)
    if isinstance(value, Ref):
        return f"#{value}"
    if isinstance(value, list):
        return ", ".join(str(_value(v)) for v in value)
    return value


_PREFIX = dict(EXA="E", PETA="P", TERA="T", GIGA="G", MEGA="M", KILO="k", HECTO="h",
               DECA="da", DECI="d", CENTI="c", MILLI="m", MICRO="µ", NANO="n", PICO="p",
               FEMTO="f", ATTO="a")
_SYMBOL = dict(METRE="m", SQUARE_METRE="m²", CUBIC_METRE="m³", GRAM="g", SECOND="s",
               WATT="W", JOULE="J", RADIAN="rad", DEGREE_CELSIUS="°C", PASCAL="Pa",
               VOLT="V", AMPERE="A", HERTZ="Hz", KELVIN="K", NEWTON="N")


_NAMED_UNITS = ("IFCCONVERSIONBASEDUNIT", "IFCCONVERSIONBASEDUNITWITHOFFSET", "IFCCONTEXTDEPENDENTUNIT")


def _unit(attributes, rid):
    kind, args = attributes(rid)
    if kind == "IFCSIUNIT" and len(args) >= 4:
        prefix, name = (str(a or "").strip(".") for a in args[2:4])
        return _PREFIX.get(prefix, prefix) + _SYMBOL.get(name, name)
    if kind in _NAMED_UNITS and len(args) > 2:
        return str(args[2])
    if kind == "IFCMONETARYUNIT" and args:
        return str(args[0]).strip(".")
    return f"#{rid}"


def _defaults(model, attributes):
    assignments = [rid for rid, (kind, _) in model.small.items() if kind == "IFCUNITASSIGNMENT"]
    for rid, (kind, _) in model.small.items():
        if kind == "IFCPROJECT":
            project = attributes(rid)[1]
            if len(project) > 8 and project[8] in assignments:
                assignments = [project[8]]
                break
    units = {}
    if len(assignments) == 1:
        args = attributes(assignments[0])[1]
        for ref in args[0] if args and isinstance(args[0], list) else ():
            if isinstance(ref, Ref):
                kind, unit = attributes(ref)
                if len(unit) > 1:
                    units[str(unit[1]).strip(".")] = ref
                elif kind == "IFCMONETARYUNIT":
                    units["MONETARYUNIT"] = ref
    return units


def _member(attributes, defaults, member, normalize=None):
    cls, fields = attributes(member)
    if cls in ("IFCPROPERTYSINGLEVALUE", "IFCPROPERTYLISTVALUE", "IFCPROPERTYENUMERATEDVALUE") and len(fields) >= 3:
        value = fields[2]
        explicit = fields[3] if len(fields) > 3 and cls != "IFCPROPERTYENUMERATEDVALUE" else None
        first = value[0] if isinstance(value, list) and value else value
        kind = first.name.removeprefix("IFC").removesuffix("MEASURE") if isinstance(first, Typed) else ""
        kind = kind.removeprefix("POSITIVE").removeprefix("NONNEGATIVE")
    elif cls.startswith("IFCQUANTITY") and len(fields) >= 4:
        value, explicit = fields[3], fields[2]
        kind = cls.removeprefix("IFCQUANTITY")
    else:
        return None
    if value is None:
        return None
    ref = explicit if isinstance(explicit, Ref) else defaults.get(("MASS" if kind == "WEIGHT" else kind) + "UNIT")
    if normalize:
        return str(fields[0]), normalize(value, ref), None
    unit = _unit(attributes, ref) if ref else ""
    return str(fields[0]), _value(value), [int(member), unit, int(ref) if ref else None]


def _attributes(records, rid):
    raw = records.get(rid)
    if raw is None:
        return "", []
    try:
        return raw[0], parse_args(raw[1])
    except (ScanError, ValueError):
        return raw[0], []


def _properties(kind, args, attributes, defaults, normalize=None):
    props, origins = {}, {}
    if len(args) >= 5:
        members = args[4] if kind == "IFCPROPERTYSET" else (args[5] if len(args) > 5 else [])
        for member in members if isinstance(members, list) else ():
            item = _member(attributes, defaults, member, normalize) if isinstance(member, Ref) else None
            if item:
                name, value, origin = item
                props[name], origins[name] = value, origin
    return props, origins


def catalogue(scan, *, deferred=False, normalize=None):
    """Viewer jobs keep raw property records, independent of the lifetime of the input file."""
    model = scan._model
    sets, attached, types, sources = {}, {}, {}, {}
    records = {}

    def attributes(rid):
        return model.parsed.get(rid) or _attributes(model.small, rid)

    defaults = _defaults(model, attributes)
    for rid, (kind, raw) in model.small.items():
        if deferred and (kind.startswith(("IFCPROPERTY", "IFCQUANTITY")) or
                         kind in _NAMED_UNITS or kind in ("IFCELEMENTQUANTITY", "IFCSIUNIT", "IFCMONETARYUNIT")):
            records[rid] = (kind, raw)
            if kind in ("IFCPROPERTYSET", "IFCELEMENTQUANTITY"):
                sets[str(rid)] = None
            continue
        if kind not in ("IFCPROPERTYSET", "IFCELEMENTQUANTITY", "IFCRELDEFINESBYPROPERTIES"):
            continue
        args = attributes(rid)[1]
        if len(args) < 5:
            continue
        if kind == "IFCRELDEFINESBYPROPERTIES":
            if len(args) > 5 and isinstance(args[4], list):
                ids = args[5] if isinstance(args[5], list) else [args[5]]
                for product in args[4]:
                    if isinstance(product, Ref):
                        attached.setdefault(product, []).extend(str(x) for x in ids if isinstance(x, Ref))
            continue
        props, origins = _properties(kind, args, attributes, defaults, normalize)
        if props:
            sets[str(rid)] = [args[2] or kind, props]
            sources[str(rid)] = origins
    objects = {}
    counts = Counter(e.guid for e in scan.elements if e.guid)
    for e in scan.elements:
        record = attributes(e.id)[1]
        type_id = int(e.type_id) if isinstance(e.type_id, Ref) else None
        if type_id and type_id not in types:
            fields = attributes(type_id)[1]
            inherited = fields[5] if len(fields) > 5 and isinstance(fields[5], list) else []
            types[type_id] = (fields[2] if len(fields) > 2 else "", [str(x) for x in inherited if isinstance(x, Ref)])
        type_name, inherited = types.get(type_id, ("", []))
        direct = attached.get(e.id, [])
        objects[str(e.id)] = dict(name=e.name, cls=e.cls, guid=e.guid,
                                  unique=bool(e.guid and counts[e.guid] == 1), storey=e.storey,
                                  building=scan.buildings.get(e.building, ""), building_id=e.building,
                                  storey_id=e.storey_id, type_id=type_id,
                                  type=type_name or (f"#{type_id}" if type_id else
                                                     (record[4] if len(record) > 4 and isinstance(record[4], str) else "")),
                                  description=record[3] if len(record) > 3 else None,
                                  tag=record[7] if len(record) > 7 else None,
                                  inherited=[s for s in inherited if s not in direct and s in sets],
                                  sets=[s for s in dict.fromkeys(direct + inherited) if s in sets])
    with open(scan.path, "rb") as stream:
        revision = hashlib.file_digest(stream, "sha256").hexdigest()
    data = dict(source=source_id(scan.path), file=Path(scan.path).name, revision=revision,
                schema=scan.schema, unit_m=scan.unit_m, objects=objects, sets=sets, sources=sources,
                missing_geometry_references=scan.missing_geometry_references)
    if deferred:
        data["pending"] = records, defaults
    return data


def _resolve_set(data, key):
    records, defaults = data["pending"]

    def attributes(rid):
        return _attributes(records, rid)

    kind, args = attributes(int(key))
    props, origins = _properties(kind, args, attributes, defaults)
    data["sets"][key] = [args[2] if props and args[2] else kind, props]
    data["sources"][key] = origins


def identity(data, obj, label, step, translate):
    """Shared display order, also for project caches made before spatial and type metadata."""
    rows = [(translate("Model"), label), ("STEP", f"#{step}"), ("GlobalId", obj.get("guid")),
            (translate("Class"), obj.get("cls")), (translate("Building"), obj.get("building")),
            (translate("Storey"), obj.get("storey")), (translate("Type"), obj.get("type")),
            (translate("Description"), obj.get("description")), ("Tag", obj.get("tag")), ("IFC", data.get("schema"))]
    return [[key, str(value)] for key, value in rows if value not in (None, "")]


def property_sets(data, obj):
    """Resolve the same lazy sets for the viewer and for document clients."""
    for key in obj.get("sets", ()):
        if data["sets"][key] is None:
            _resolve_set(data, key)
        yield key, data["sets"][key]


def values(data, obj):
    """Set and member, literal value in source units, then the STEP chain including any defining type."""
    for key, (name, props) in property_sets(data, obj):
        origins = data.get("sources", {}).get(key, {})
        for prop, value in props.items():
            source = [f"#{key}"]
            if key in obj.get("inherited", ()):
                source.insert(0, f"{obj['type']} #{obj['type_id']}")
            if prop in origins:
                member, unit, ref = origins[prop]
                source.append(f"#{member}")
                if unit:
                    value = f"{value} {unit}"
                    source.append(f"{unit} #{ref}" if unit != f"#{ref}" else unit)
            yield f"{name} · {prop}", str(value), " · ".join(source)


def encode(scan):
    return np.frombuffer(json.dumps(catalogue(scan), separators=(",", ":")).encode(), dtype=np.uint8)


def bind_revision(previous, replacement):
    """The host explicitly replaced one source document with this new file at the same placement."""
    return {**replacement, "source": previous["source"]}


def reference(data, instance, step):
    obj = data["objects"].get(str(step), {})
    return dict(source=data["source"], instance=instance, revision=data["revision"], step=int(step),
                globalId=obj.get("guid") if obj.get("unique") else "")


def resolve(ref, data, instance):
    """Restore an anchor after re-opening the same source/placement. STEP is revision-local."""
    if ref["source"] != data["source"] or ref["instance"] != instance:
        return None
    if ref["revision"] == data["revision"]:
        return ref["step"] if str(ref["step"]) in data["objects"] else None
    guid = ref.get("globalId")
    if guid:
        return next((int(step) for step, obj in data["objects"].items()
                     if obj.get("unique") and obj.get("guid") == guid), None)
    return None


def candidates(lower, upper, origin, direction, near, far):
    """Intervals of the ray crossing each box, nearest first."""
    enter, leave = np.full(len(lower), float(near)), np.full(len(lower), float(far))
    for axis, component in enumerate(direction):
        lo, hi = lower[:, axis], upper[:, axis]
        if abs(component) < 1e-12:
            leave[(origin[axis] < lo) | (origin[axis] > hi)] = -np.inf
        else:
            a = (lo.astype(float) - origin[axis]) / component
            b = (hi.astype(float) - origin[axis]) / component
            enter = np.maximum(enter, np.minimum(a, b))
            leave = np.minimum(leave, np.maximum(a, b))
    candidates = np.flatnonzero(enter <= leave)
    for i in candidates[np.argsort(enter[candidates], kind="stable")]:
        yield i, enter[i]


class PieceIndex:
    """Bounding boxes for small face blocks, plus compact intervals for original STEP owners."""
    block = 256

    def __init__(self, vertices, faces, ranges):
        self.vertices, self.faces = vertices, faces
        self.ids = ranges[:, 0]
        self.ends = np.cumsum(ranges[:, 2])
        if not len(self.ends) or self.ends[-1] != len(faces):
            raise ValueError("IFC face ownership does not cover the displayed geometry")
        lows, highs = [], []
        for first in range(0, len(faces), self.block * 128):
            points = vertices[faces[first:first + self.block * 128].reshape(-1)]
            starts = np.arange(0, len(points), self.block * 3)
            lows.append(np.minimum.reduceat(points, starts, axis=0))
            highs.append(np.maximum.reduceat(points, starts, axis=0))
        self.low, self.high = np.concatenate(lows), np.concatenate(highs)

    def cast(self, origin, direction, near, far, *, with_normal=False, hidden=()):
        """Nearest (distance, STEP id) in the ray interval, with the triangle normal if requested."""
        hit = None
        for block, start_distance in candidates(self.low, self.high, origin, direction, near, far):
            if start_distance > far:
                break
            start = int(block) * self.block
            tri = self.vertices[self.faces[start:start + self.block]].astype(float)
            u, v = tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]
            p = np.cross(direction, v)
            det = np.einsum("ij,ij->i", u, p)
            valid = abs(det) > 1e-14
            inv = np.divide(1., det, out=np.zeros_like(det), where=valid)
            w = origin - tri[:, 0]
            b = np.einsum("ij,ij->i", w, p) * inv
            q = np.cross(w, u)
            c = (q @ direction) * inv
            t = np.einsum("ij,ij->i", v, q) * inv
            valid &= (b >= -1e-10) & (c >= -1e-10) & (b+c <= 1+1e-10) & (t >= near) & (t <= far)
            if hidden:
                hits = np.flatnonzero(valid)
                owners = self.ids[np.searchsorted(self.ends, start + hits, side="right")]
                valid[hits] = [step not in hidden for step in owners]
            if valid.any():
                i = int(np.argmin(np.where(valid, t, np.inf)))
                far = float(t[i])
                hit = far, int(self.ids[np.searchsorted(self.ends, start+i, side="right")])
                if with_normal:
                    normal = np.cross(u[i], v[i])
                    normal /= np.linalg.norm(normal)
                    hit += (normal if normal @ direction < 0 else -normal, tri[i])
        return hit

    def adjacent(self, step, triangle):
        """Triangles of the same product that might share an edge, including duplicate vertices."""
        if not np.any(self.ids == step):
            return
        blocks = np.flatnonzero(((self.low <= triangle.max(0)) & (self.high >= triangle.min(0))).all(1))
        for block in blocks:
            start = int(block) * self.block
            faces = self.faces[start:start + self.block]
            owners = self.ids[np.searchsorted(self.ends, start + np.arange(len(faces)), side="right")]
            yield self.vertices[faces[owners == step]].astype(float)
