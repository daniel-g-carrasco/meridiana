"""The two viewers share staging, rollback, buffer ownership and registration in scene coordinates."""
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from PySide6.QtCore import QByteArray, QTimer

from meridiana_ifc.stream import boxes
from meridiana_ifc.viewer_mesh import NoGeometry, Scene, matching, product_sets, step_array
from meridiana_ifc.scene import bounds, placement, render_origin
from .pieces import ContextGeometry, Translations, bytes_of


class Federation:
    def __init__(self, owner):
        self.owner = owner
        from .ruler import SceneRuler
        self.scene = Scene(ground=True)
        self.ruler = SceneRuler(self.scene)
        self.entries = []
        self._subsets = {}
        self._order = {}
        self.pending = []
        self._staged = 0
        self.parts = []
        self.preview = None
        self.folder = None

    def start(self, path):
        # The host owns the temporary file, even if it has to terminate the reader.
        if Path(path).suffix.lower() == ".ifczip":
            self.folder = TemporaryDirectory(prefix="viewer-ifc-")
        return path, True, self.folder.name if self.folder else None

    def _release(self):
        if self.folder:
            folder, self.folder = self.folder, None
            try:
                folder.cleanup()
            except PermissionError:
                # A cancelled Windows reader may still have the member open during its grace period.
                QTimer.singleShot(3000, folder.cleanup)

    def stage(self, slots):
        """Create hidden delegates while geometry streams. Selection remains on committed layers."""
        start = self._staged or int(self.preview is not None)
        if len(self.pending) - start >= 12:
            slots.append([dict(entry, shown=False, position=(0, 0, 0)) for entry in self.pending[start:]])
            self._staged = len(self.pending)

    def discard(self):
        for row in self.pending:
            row["geometry"].deleteLater()
        shown = self.preview is not None
        staged, self._staged = self._staged, 0
        self.pending, self.parts, self.preview = [], [], None
        if shown:
            self.scene.clear()
        self._release()
        return shown or bool(staged)

    def take(self, key, data):
        if key == "start":
            self.instance, self.centre, self.file = data
            return False
        motion = key.startswith("motion")
        if motion:
            vertices, faces = boxes(data)
            colour = (.72, .74, .77, 1.)
            lo, hi = vertices.min(0), vertices.max(0)
            index = None
        else:
            index, colour, lo, hi = data
            vertices, faces = index.vertices, index.faces
        geometry = ContextGeometry()
        geometry.setParent(self.owner)
        v, f = QByteArray(vertices.tobytes()), QByteArray(faces.tobytes())
        geometry.set_bytes(v, f, lo, hi)
        if index is not None:
            base = getattr(index, "base", index)
            # Ray queries keep views of the same storage given to Quick 3D.
            base.vertices = np.frombuffer(v, "<f4").reshape(-1, 3)
            base.faces = np.frombuffer(f, "<u4").reshape(-1, 3)
            if hasattr(index, "offsets"):
                geometry.translations = Translations(geometry, index.offsets)
            self.parts.append(data)
        geometry.ifc_index = index
        name = self.instance + "-" + key
        entry = dict(name=name, instance=self.instance, centre=self.centre, cache="", file=self.file,
                     geometry=geometry, colour=colour, turn=0., motion=motion, bounds=[lo, hi])
        if motion:
            entry.update(products=data, excluded=frozenset(), shown=True)
        self.pending.append(entry)
        if len(self.pending) == 1 and not self.scene.layers:
            # Show the first real chunk. Keep earlier layers, camera and section untouched on an addition.
            origin = render_origin(self.centre, lo[1])
            pos = placement(self.centre, origin)
            entry.update(position=pos, bounds=np.asarray([lo, hi]) + pos)
            geometry.ifc_data = {}
            geometry.ifc_index = None
            self.preview = entry
            self.scene.focus, self.scene.radius, _ = bounds(*entry["bounds"])
            return True
        return False

    def finish(self, model):
        if isinstance(model, NoGeometry):
            self.discard()
            return False
        if len(self.parts) != model.piece_count or self.instance != model.instance:
            raise ValueError("Incomplete IFC transfer")
        model.pieces = self.parts
        layer = self.scene.add(model)
        coarse = any(e["motion"] for e in self.pending)
        for row in self.pending:
            row["geometry"].ifc_data = model.catalogue
            row.update(position=layer.position, file=layer.label, detailed=coarse and not row["motion"])
            if row is self.preview:
                row["bounds"] = self.parts[0][2:]
                row["geometry"].ifc_index = self.parts[0][0]
            row["bounds"] = np.asarray(row["bounds"]) + layer.position
        self.entries.extend(self.pending)
        self._staged = 0
        self.pending, self.parts, self.preview = [], [], None
        self._release()
        return True

    def visible(self):
        return [self.preview] if self.preview else self.entries

    def render(self, selection=None, *, selected=None):
        """Keep all original GPU slots attached. Split only mixed batches, sharing vertex data.

        A layer owns one motion buffer. Never draw the unfiltered buffer after a hide.
        """
        selection = product_sets(selection, selected) or {}
        picks = {key: step_array(ids) for key, ids in selection.items() if ids}
        hidden = {layer.model.instance: layer.hidden for layer in self.scene.layers}
        off = {layer.model.instance for layer in self.scene.layers if layer.all_hidden}
        omit = {key: step_array(ids) for key, ids in hidden.items() if ids and key not in off}
        rows, extra, subsets = [], [], {}
        for entry in self.visible():
            instance = entry["instance"]
            if instance in off:
                # The original buffers, including motion geometry, remain attached.
                rows.append(dict(entry, shown=False, selected=False))
                continue
            excluded = hidden.get(instance)
            steps = picks.get(instance)
            if entry["motion"]:
                if excluded != entry["excluded"]:
                    mesh = boxes(entry["products"], excluded)
                    if mesh is not None:
                        entry["geometry"].set_bytes(*bytes_of(*mesh))
                    entry.update(excluded=frozenset(excluded), shown=mesh is not None)
                rows.append(entry)
                continue
            if (not excluded and steps is None) or entry is self.preview:
                rows.append(entry)
                continue
            row = dict(entry)
            rows.append(row)
            index = entry["geometry"].ifc_index
            picked = matching(index.ids, steps) if steps is not None else np.zeros(len(index.ids), bool)
            if not excluded and not picked.any():
                continue
            visible = ~matching(index.ids, omit[instance]) if excluded else np.ones(len(index.ids), bool)
            picked &= visible
            if visible.all() and (picked.all() or not picked.any()):
                row["selected"] = bool(picked.all())
                continue
            row["shown"] = False
            for highlight, mask in ((False, visible & ~picked), (True, picked)):
                if mask.any():
                    key = (entry["name"], highlight, mask.tobytes())
                    geometry = self._subsets.get(key)
                    if geometry is None:
                        geometry = self._subset(entry["geometry"], mask)
                    subsets[key] = geometry
                    extra.append(dict(row, name=entry["name"] + ("+" if highlight else "-"),
                                     geometry=geometry, shown=True, selected=highlight))
        for key in self._subsets.keys() - subsets.keys():
            self._subsets[key].deleteLater()
        self._subsets = subsets
        # No surviving slot may move across a newly inserted slot (GPU buffer ownership).
        rows.extend(extra)
        rows.sort(key=lambda row: self._order.get(row["geometry"], len(self._order)))
        self._order = {row["geometry"]: i for i, row in enumerate(rows)}
        return rows

    def _subset(self, source, mask):
        index = source.ifc_index
        geometry = ContextGeometry()
        geometry.setParent(self.owner)
        if hasattr(index, "offsets"):
            geometry.translations = Translations(geometry, index.offsets[mask])
            faces = source.indexData()
        else:
            counts = np.diff(index.ends, prepend=0)
            faces = QByteArray(index.faces[np.repeat(mask, counts.astype(np.intp))].tobytes())
        geometry.set_bytes(source.vertexData(), faces, index.low.min(0), index.high.max(0))
        return geometry

    def remove(self, index):
        self.ruler.reset()
        removed = self.scene.remove(index).model.instance
        keep = []
        for row in self.entries:
            if row["instance"] == removed:
                row["geometry"].deleteLater()
            else:
                keep.append(row)
        self.entries = keep
        return removed
