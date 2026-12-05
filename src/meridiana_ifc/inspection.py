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


def catalogue(scan):
    """Keep shared sets once. IFC quantity values are in the file's declared units."""
    model = scan._model
    sets, attached, type_sets = {}, {}, {}

    def attributes(rid):
        raw = model.small.get(rid)
        if raw is None:
            return "", []
        try:
            return raw[0], parse_args(raw[1])
        except (ScanError, ValueError):
            return raw[0], []


    for rid, (kind, _) in model.small.items():
        if kind not in ("IFCPROPERTYSET", "IFCELEMENTQUANTITY", "IFCRELDEFINESBYTYPE", "IFCRELDEFINESBYPROPERTIES"):
            continue
        args = attributes(rid)[1]
        if len(args) < 5:
            continue
        if kind.startswith("IFCREL"):
            if len(args) > 5 and isinstance(args[4], list):
                ids = args[5] if isinstance(args[5], list) else [args[5]]
                for product in args[4]:
                    attached.setdefault(product, []).extend(x for x in ids if isinstance(x, Ref))
                if kind == "IFCRELDEFINESBYTYPE" and isinstance(args[5], Ref):
                    record = attributes(args[5])
                    if record and len(record[1]) > 5 and isinstance(record[1][5], list):
                        type_sets[args[5]] = record[1][5]
            continue
        members = args[4] if kind == "IFCPROPERTYSET" else (args[5] if len(args) > 5 else [])
        props = {}
        for member in members if isinstance(members, list) else ():
            if not isinstance(member, Ref):
                continue
            cls, fields = attributes(member)
            if cls in ("IFCPROPERTYSINGLEVALUE", "IFCPROPERTYLISTVALUE", "IFCPROPERTYENUMERATEDVALUE"):
                at = 2
            elif cls.startswith("IFCQUANTITY"):
                at = 3
            else:
                continue
            if len(fields) > at and fields[at] is not None:
                props[str(fields[0])] = _value(fields[at])
        if props:
            sets[str(rid)] = [args[2] or kind, props]
    objects = {}
    counts = Counter(e.guid for e in scan.elements if e.guid)
    for e in scan.elements:
        record = attributes(e.id)[1]
        links = [s for link in attached.get(e.id, ()) for s in type_sets.get(link, [link])]
        objects[str(e.id)] = dict(name=e.name, cls=e.cls, guid=e.guid,
                                  unique=bool(e.guid and counts[e.guid] == 1), storey=e.storey,
                                  description=record[3] if len(record) > 3 else None,
                                  tag=record[7] if len(record) > 7 else None,
                                  sets=[str(s) for s in dict.fromkeys(links) if str(s) in sets])
    with open(scan.path, "rb") as stream:
        revision = hashlib.file_digest(stream, "sha256").hexdigest()
    return dict(source=source_id(scan.path), file=Path(scan.path).name, revision=revision,
                schema=scan.schema, unit_m=scan.unit_m, objects=objects, sets=sets,
                missing_geometry_references=scan.missing_geometry_references)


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
            triangles = vertices[faces[first:first + self.block * 128]]
            starts = np.arange(0, len(triangles), self.block)
            lows.append(np.minimum.reduceat(triangles.min(axis=1), starts, axis=0))
            highs.append(np.maximum.reduceat(triangles.max(axis=1), starts, axis=0))
        self.low, self.high = np.concatenate(lows), np.concatenate(highs)

    def cast(self, origin, direction, near, far, *, with_normal=False):
        """Nearest (distance, STEP id) in the ray interval, with the triangle normal if requested."""
        enter, leave = np.full(len(self.low), float(near)), np.full(len(self.low), float(far))
        for axis, component in enumerate(direction):
            lo, hi = self.low[:, axis], self.high[:, axis]
            if abs(component) < 1e-12:
                leave[(origin[axis] < lo) | (origin[axis] > hi)] = -np.inf
            else:
                a = (lo.astype(float) - origin[axis]) / component
                b = (hi.astype(float) - origin[axis]) / component
                enter = np.maximum(enter, np.minimum(a, b))
                leave = np.minimum(leave, np.maximum(a, b))
        candidates = np.flatnonzero(enter <= leave)
        hit = None
        for block in candidates[np.argsort(enter[candidates], kind="stable")]:
            if enter[block] > far:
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
            if valid.any():
                i = int(np.argmin(np.where(valid, t, np.inf)))
                far = float(t[i])
                hit = far, int(self.ids[np.searchsorted(self.ends, start+i, side="right")])
                if with_normal:
                    normal = np.cross(u[i], v[i])
                    normal /= np.linalg.norm(normal)
                    hit += (normal if normal @ direction < 0 else -normal,)
        return hit
