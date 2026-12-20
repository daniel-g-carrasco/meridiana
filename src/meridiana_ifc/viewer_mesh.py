"""Cancellable viewer job and federation. The PV import keeps its independent editable mesh cache."""
from dataclasses import dataclass, field
from pathlib import Path
from uuid import uuid4

import numpy as np

from . import stream
from .directory import Directory


@dataclass
class Model:
    instance: str
    catalogue: dict
    pieces: list
    centre: np.ndarray
    low: np.ndarray
    high: np.ndarray
    piece_count: int = 0
    directory: Directory | None = None

    @property
    def token(self):
        return [self.instance, self.catalogue["revision"]]

    def inspect(self, step):
        from meridiana_ifc.inspection import reference

        return reference(self.catalogue, self.instance, step), self.catalogue["objects"][str(step)]


@dataclass(frozen=True)
class NoGeometry:
    missing_references: bool


def product_sets(reference, selected):
    """Adapt a single pick to the same per-instance sets as a group selection."""
    if selected is not None:
        return selected
    if reference:
        return {reference["instance"]: {reference["step"]}}
    return None


def step_array(steps):
    """Build the query once per layer, even when it contains many pieces."""
    return np.fromiter(steps, dtype=np.int64, count=len(steps))


def matching(ids, steps):
    """Vectorize ownership across both instanced and triangle-indexed pieces."""
    if len(steps) == 1:
        return ids == steps[0]
    return np.isin(ids, steps)


@dataclass(eq=False)
class Layer:
    model: Model
    position: np.ndarray
    label: str
    hidden: set[int] = field(default_factory=set)


    def __post_init__(self):
        # Keep bounds local, just like the second-stage ray tests.
        self.low = np.asarray([lo for _, _, lo, _ in self.model.pieces])
        self.high = np.asarray([hi for _, _, _, hi in self.model.pieces])

    @property
    def all_hidden(self):
        # Hidden IDs are always local to a model. Check membership too,
        # since an older saved view can mention missing products.
        if not self.hidden:
            return False
        objects = self.model.catalogue["objects"]
        return len(self.hidden) == len(objects) and all(str(step) in objects for step in self.hidden)

    def intersecting(self, origin, direction, near, far):
        from .inspection import candidates

        if not len(self.low):
            return
        selected = candidates(self.low, self.high, np.asarray(origin) - self.position, direction, near, far)
        # Keep source order for coincident faces.
        for i in sorted(i for i, _ in selected):
            yield self.model.pieces[i]


class Scene:
    """Place IFC layers relative to the first model while keeping their source catalogues."""

    def __init__(self, *, ground=False):
        self.layers = []
        self.ground = ground
        self.clear()

    def clear(self):
        self.layers.clear()
        self.focus = np.zeros(3)
        self.radius = 1.0
        self._low = np.full(3, np.inf)
        self._high = np.full(3, -np.inf)
        self.bounds = []
        self.origin = None

    def add(self, model):
        from meridiana_ifc.scene import bounds, placement, render_origin

        origin = self.origin
        if origin is None:
            origin = render_origin(model.centre, model.low[1] if self.ground else 0.)
        position = placement(model.centre, origin)
        low = np.minimum(self._low, model.low + position)
        high = np.maximum(self._high, model.high + position)
        layer = Layer(model, position, self.label_for(model.catalogue["file"]))

        self._low, self._high = low, high
        self.origin = origin
        self.focus, self.radius, self.bounds = bounds(low, high)
        self.layers.append(layer)
        return layer

    def navigation_bounds(self, reference=None, *, selected=None):
        """Bounds in render metres. Restrict work to matching ownership ranges on a filter change."""
        from .scene import bounds

        low, high = np.full(3, np.inf), np.full(3, -np.inf)
        selection = product_sets(reference, selected)
        for layer in self.layers:
            if layer.all_hidden:
                continue
            if selection is not None:
                steps = step_array(selection.get(layer.model.instance, set()) - layer.hidden)
                if not len(steps):
                    continue
            elif layer.hidden:
                steps = step_array(layer.hidden)
            else:
                low = np.minimum(low, layer.model.low + layer.position)
                high = np.maximum(high, layer.model.high + layer.position)
                continue
            for index, _, lo, hi in layer.model.pieces:
                mask = matching(index.ids, steps)
                if selection is None:
                    mask = ~mask
                if not mask.any():
                    continue
                if mask.all():
                    a, b = lo, hi
                elif isinstance(index, stream.Instances):
                    a, b = index.low[mask].min(0), index.high[mask].max(0)
                else:
                    # Triangle ranges can span several materials and stream chunks.
                    faces = index.faces[np.repeat(mask, np.diff(index.ends, prepend=0))]
                    points = index.vertices[np.unique(faces)]
                    a, b = points.min(0), points.max(0)
                low = np.minimum(low, layer.position + a)
                high = np.maximum(high, layer.position + b)
        if not np.isfinite(low).all():
            return {}
        centre, radius, _ = bounds(low, high)
        return dict(centre=centre.tolist(), radius=radius)

    def label_for(self, file):
        used = {layer.label for layer in self.layers}
        label = file
        n = 1
        while label in used:
            n += 1
            label = f"{file} ({n})"
        return label

    def remove(self, index):
        """Keep the original coordinates and surviving instance tokens until the last layer leaves."""
        layer = self.layers.pop(index)
        if self.layers:
            from .scene import bounds

            self._low = np.min([x.model.low + x.position for x in self.layers], axis=0)
            self._high = np.max([x.model.high + x.position for x in self.layers], axis=0)
            self.focus, self.radius, self.bounds = bounds(self._low, self._high)
        else:
            self.clear()
        return layer

    def cast(self, origin, direction, near, far, *, with_normal=False):
        from meridiana_ifc.scene import hit

        entries = (
            {"name": layer.model.instance, "index": index, "turn": 0, "position": layer.position,
             "centre": layer.model.centre, "token": layer.model.token, "hidden": layer.hidden}
            for layer in self.layers for index, *_ in layer.intersecting(origin, direction, near, far)
        )
        return hit(entries, origin, direction, near, far, with_normal=with_normal,
                   neighbours=lambda token: (piece[0] for layer in self.layers if layer.model.token == token
                                             for piece in layer.model.pieces))

    def resolve(self, result):
        return next((layer for layer in self.layers if layer.model.instance == result.get("name")
                     and result.get("token") == layer.model.token), None)

    def pick(self, origin, direction, near, far):
        result = self.cast(origin, direction, near, far)
        return (self.resolve(result), result["index"]) if result else None

    def face(self, origin, direction, near, far):
        return self.cast(origin, direction, near, far, with_normal=True)


def open_model(path, publish=False, folder=None, *, context, browse=False, motion_boxes=True):
    """Publish numbered parts (the work centre coalesces equal keys), then commit the catalogue."""
    instance = uuid4().hex
    routes = None

    def outline(locations):
        nonlocal routes
        routes = locations
        context.partial("structure", (instance, Path(path).name, Directory({}, routes)))

    scan, before = stream.scan_source(path, context, folder, on_structure=outline if publish and browse else None)
    if not scan.elements:
        return NoGeometry(bool(scan.missing_geometry_references))
    low = np.min([e.lo for e in scan.elements], axis=0)
    high = np.max([e.hi for e in scan.elements], axis=0)
    centre = (low + high) / 2
    if not np.isfinite(centre).all():
        raise ValueError("Invalid IFC model centre")
    model = Model(instance, {}, [], centre, np.full(3, np.inf), np.full(3, -np.inf))
    count = 0
    geometry_bytes = 0
    for part in stream.pieces(scan, centre, context):
        context.checkpoint()
        index, _, lo, hi = part
        geometry_bytes += sum(a.nbytes for a in (index.vertices, index.faces, index.low, index.high, index.ids))
        if geometry_bytes > stream.MAX_GEOMETRY_BYTES:
            raise ValueError("IFC geometry exceeds memory budget")
        model.low = np.minimum(model.low, lo)
        model.high = np.maximum(model.high, hi)
        if publish:
            if not count:
                context.partial("start", (model.instance, centre, Path(path).name))
            context.partial(f"piece{count}", part)
        else:
            model.pieces.append(part)
        count += 1
    if not count:
        return NoGeometry(bool(scan.missing_geometry_references))
    if publish and motion_boxes and sum(e.triangles for e in scan.elements) >= stream.MOTION_THRESHOLD:
        context.partial("motion", stream.motion_data(scan, centre))
    model.piece_count = count
    context.progress(.98, 1)
    model.catalogue = stream.catalogue(scan, before, deferred=publish)
    if routes is not None:
        context.checkpoint()
        model.directory = Directory(model.catalogue["objects"], routes)
    return model
