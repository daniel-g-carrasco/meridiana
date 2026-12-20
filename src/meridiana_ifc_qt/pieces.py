"""Stable model roles and indexed buffers for the IFC scene."""
import numpy as np
from PySide6.QtCore import QAbstractListModel, QByteArray, QModelIndex, Qt
from PySide6.QtGui import QVector3D
from PySide6.QtQuick3D import QQuick3DGeometry, QQuick3DInstancing


class Translations(QQuick3DInstancing):
    """Qt instance rows: 3 x 4 affine transform, white tint, custom data."""
    def __init__(self, owner, offsets):
        super().__init__()
        self.setParent(owner)
        table = np.zeros((len(offsets), 20), "<f4")
        table[:, [0, 5, 10]] = 1
        table[:, 3:12:4] = offsets
        table[:, 12:16] = 1
        self.storage = QByteArray(table.tobytes())
        self.count = len(offsets)
        self.instancePosition(0)  # populate Qt's cache before the render thread asks for the table

    def getInstanceBuffer(self):
        return self.storage, self.count


class ContextGeometry(QQuick3DGeometry):
    """Positions and 32 bit indices only: the normals come from the screen derivatives in Scene3D/context.frag, so a
    vertex is shared by all its faces and nothing is doubled."""

    def set_indexed(self, positions: np.ndarray, faces: np.ndarray) -> None:
        self.set_bytes(*bytes_of(positions, faces))

    def set_bytes(self, vertices: QByteArray, faces: QByteArray, low, high) -> None:
        """The data as `bytes_of` gives it (R548: made ahead in a thread, Qt only takes the arrays here)."""
        self.clear()
        self.setVertexData(vertices)
        self.setIndexData(faces)
        self.setStride(12)
        self.setPrimitiveType(self.PrimitiveType.Triangles)
        a = self.Attribute
        self.addAttribute(a.Semantic.PositionSemantic, 0, a.ComponentType.F32Type)
        self.addAttribute(a.Semantic.IndexSemantic, 0, a.ComponentType.U32Type)
        self.setBounds(QVector3D(*map(float, low)), QVector3D(*map(float, high)))
        self.update()


def bytes_of(positions, faces):
    """(vertices, faces, low, high): float32 positions and uint32 indices as Qt's arrays, and the box. No Qt object:
    it runs in any thread."""
    p = np.ascontiguousarray(positions, dtype='<f4')
    f = np.ascontiguousarray(faces, dtype='<u4')
    low, high = (p.min(0), p.max(0)) if len(p) else (np.zeros(3), np.zeros(3))
    return QByteArray(p.tobytes()), QByteArray(f.tobytes()), low, high


PIECE_NAME, PIECE_GEOMETRY, PIECE_COLOUR, PIECE_POSITION, PIECE_TURN, PIECE_SHOWN, PIECE_COPIES, PIECE_DETAIL, PIECE_SPHERE, PIECE_SELECTED = range(
    Qt.ItemDataRole.UserRole + 1, Qt.ItemDataRole.UserRole + 11)
PIECE_FIELDS = {PIECE_NAME: 'name', PIECE_GEOMETRY: 'geometry', PIECE_COLOUR: 'colour', PIECE_POSITION: 'position',
                PIECE_TURN: 'turn', PIECE_SHOWN: 'shown', PIECE_COPIES: 'copies', PIECE_DETAIL: 'detail',
                PIECE_SPHERE: 'sphere', PIECE_SELECTED: 'selected'}


class ContextSlots(QAbstractListModel):
    """R575 D3: the pieces of the IFC model's true geometry as rows that stay, one for each piece of the file shown.

    The 3D view drew them with a Repeater3D over scene_context.IfcContext.entries, a list made again at every change
    of the geometry, the sub-fields or a layout: every change made the 29 Models of a real model again on the same
    meshes, and the meshes left the scene with their last Models and came back empty (seen on a real screen: after
    one change 0.1 % of the model was drawn, R575). Here a piece keeps its row, and its Model, while the same file is
    shown: a change writes only its position, turn and whether it is shown. Another file (or other storeys left out)
    gives other pieces: the rows are made again then, once.
    Rows {name, geometry, colour, position, turn, shown}: Viewport.qml binds pieceName, pieceGeometry, pieceColour,
    piecePosition, pieceTurn, pieceShown."""

    def __init__(self, parent):
        super().__init__(parent)
        self._rows: list[dict] = []

    def roleNames(self):
        return {PIECE_NAME: QByteArray(b'pieceName'), PIECE_GEOMETRY: QByteArray(b'pieceGeometry'),
                PIECE_COLOUR: QByteArray(b'pieceColour'), PIECE_POSITION: QByteArray(b'piecePosition'),
                PIECE_TURN: QByteArray(b'pieceTurn'), PIECE_SHOWN: QByteArray(b'pieceShown'),
                PIECE_COPIES: QByteArray(b'pieceCopies'), PIECE_DETAIL: QByteArray(b'pieceDetail'),
                PIECE_SPHERE: QByteArray(b'pieceSphere'), PIECE_SELECTED: QByteArray(b'pieceSelected')}

    def rowCount(self, parent=QModelIndex()):     # noqa: B008 - the invalid index, never changed: Qt's own default
        return 0 if parent.isValid() else len(self._rows)

    def data(self, index, role=Qt.ItemDataRole.DisplayRole):
        if not index.isValid() or not 0 <= index.row() < len(self._rows) or role not in PIECE_FIELDS:
            return None
        return self._rows[index.row()][PIECE_FIELDS[role]]

    def names(self) -> list[str]:
        return [row['name'] for row in self._rows]

    def shown(self) -> bool:
        """A piece of the model is shown (the measuring tool's probe then gives no point through it to the ground)."""
        return any(row['shown'] for row in self._rows)

    def append(self, entries):
        """Append a layer without recreating the delegates of the earlier ones."""
        rows = [self._row(entry) for entry in entries]
        if rows:
            first = len(self._rows)
            self.beginInsertRows(QModelIndex(), first, first + len(rows) - 1)
            self._rows.extend(rows)
            self.endInsertRows()

    def retain(self, entries):
        """Remove only departing delegates. Surviving GPU buffers stay attached."""
        keep = {id(entry["geometry"]) for entry in entries}
        end = len(self._rows)
        while end:
            if id(self._rows[end-1]["geometry"]) in keep:
                end -= 1
                continue
            start = end - 1
            while start and id(self._rows[start-1]["geometry"]) not in keep:
                start -= 1
            self.beginRemoveRows(QModelIndex(), start, end-1)
            del self._rows[start:end]
            self.endRemoveRows()
            end = start

    def show(self, entries: list[dict], *, appearance_only=False) -> None:
        """The pieces as IfcContext.entries gives them now; [] when there is nothing to show (no model, the frame
        lost): the rows stay, hidden."""
        # A federation grows at the tail. Resetting it detaches the existing buffers from Quick 3D.
        count = len(self._rows)
        if entries:
            self.retain(entries)
            count = len(self._rows)
            if len(entries) < count or any(
                entry['name'] != row['name'] or entry['geometry'] is not row['geometry']
                for entry, row in zip(entries, self._rows, strict=False)
            ):
                self.beginResetModel()
                self._rows = [self._row(e) for e in entries]
                self.endResetModel()
                return
            self.append(entries[count:])
        for i in range(count):
            row = self._rows[i]
            # A pick or filter cannot move retained geometry. A split or
            # replacement already passed through append or the reset above.
            if appearance_only and entries:
                entry = entries[i]
                shown, selected = entry.get("shown", True), entry.get("selected", False)
                if (shown, selected) == (row["shown"], row["selected"]):
                    continue
                new = {**row, "shown": shown, "selected": selected}
            else:
                new = self._row(entries[i]) if entries else {**row, 'shown': False}
            roles = [role for role, key in PIECE_FIELDS.items() if role != PIECE_GEOMETRY and new[key] != row[key]]
            if roles:
                self._rows[i] = new
                here = self.index(i)
                self.dataChanged.emit(here, here, roles)

    @staticmethod
    def _row(entry: dict) -> dict:
        x, y, z = (float(v) for v in entry['position'])
        sphere = None
        if entry.get("bounds") is not None:
            box = np.asarray(entry["bounds"])
            lo, hi = box.min(0), box.max(0)
            sphere = [*((lo + hi) / 2).tolist(), float(np.linalg.norm(hi - lo) / 2)]
        return {'sphere': sphere, 'name': entry['name'], 'geometry': entry['geometry'], 'colour': [float(c) for c in entry['colour']],
                'position': QVector3D(x, y, z), 'turn': float(entry['turn']), 'shown': entry.get('shown', True),
                'selected': entry.get('selected', False),
                'copies': getattr(entry['geometry'], 'translations', None),
                'detail': -1 if entry.get('motion') else int(entry.get('detailed', False))}
