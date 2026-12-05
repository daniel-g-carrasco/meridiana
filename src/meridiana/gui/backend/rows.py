"""R732: a list of rows for a Repeater or a ListView, changed in place.

A JS array as a view's `model` makes the view destroy and make again every delegate at each change of the list, also
when one word of one row changed: at the end of «Choose automatically» on 2000 modules the Plant panel destroyed 1144
items and made 783 (the inverters' cards and the inputs' cards), 0,7 s with the window held, whether it was seen or
not. `RowsModel.show(rows)` keeps the delegate of every row whose key stays, tells only the rows whose content changed
and adds, moves or removes only the rows that came, moved or went. The delegate reads its row as `modelData` (the
model's only role), as it did from the array."""
from __future__ import annotations

from collections.abc import Callable, Iterable
from time import perf_counter

from PySide6.QtCore import Property, QAbstractListModel, QByteArray, QModelIndex, Qt, Signal

ROW = Qt.ItemDataRole.UserRole + 1
TOP = QModelIndex()             # a list has no parent row


class RowsModel(QAbstractListModel):
    countChanged = Signal()
    pendingChanged = Signal()

    def __init__(self, key: Callable[[dict], object], parent=None):
        super().__init__(parent)
        self._key = key
        self._rows: list[dict] = []
        self._changes = None

    def roleNames(self):
        return {ROW: QByteArray(b'row')}

    def rowCount(self, parent=TOP):
        return 0 if parent.isValid() else len(self._rows)

    def data(self, index, role=ROW):
        if role != ROW or not index.isValid() or not 0 <= index.row() < len(self._rows):
            return None
        return self._rows[index.row()]

    count = Property(int, lambda self: len(self._rows), notify=countChanged)
    pending = Property(bool, lambda self: self._changes is not None, notify=pendingChanged)

    def rows(self) -> list[dict]:
        return list(self._rows)

    def show(self, rows: Iterable[dict]) -> None:
        self.cancel_pending()
        self._apply(self._update(list(rows)), float('inf'))

    def cancel_pending(self) -> None:
        if self._changes is not None:
            self._changes = None
            self.pendingChanged.emit()

    def show_in_pieces(self, rows: Iterable[dict], piece, name: str, *, budget: float = .004) -> None:
        """Apply the latest target through Center.piece, yielding after expensive delegate updates."""
        changes = self._update(list(rows))
        pending = self.pending
        self._changes = changes
        if not pending:
            self.pendingChanged.emit()

        def turn():
            if self._changes is not changes:
                return
            more = self._apply(changes, budget)
            if self._changes is changes:
                if more:
                    piece(name, turn)
                else:
                    self.cancel_pending()

        piece(name, turn)

    def _apply(self, changes, budget):
        before = len(self._rows)
        deadline = perf_counter() + budget
        more = False
        for _ in changes:
            if perf_counter() >= deadline:
                more = True
                break
        if len(self._rows) != before:
            self.countChanged.emit()
        return more

    def _update(self, rows):
        keys = [self._key(row) for row in rows]
        wanted = set(keys)
        for at in range(len(self._rows) - 1, -1, -1):          # the rows that went, from the last
            if self._key(self._rows[at]) not in wanted:
                self.beginRemoveRows(QModelIndex(), at, at)
                del self._rows[at]
                self.endRemoveRows()
                yield
        for place, (key, row) in enumerate(zip(keys, rows, strict=True)):     # the rows in their new order
            at = next((j for j in range(place, len(self._rows)) if self._key(self._rows[j]) == key), None)
            if at is None:
                self.beginInsertRows(QModelIndex(), place, place)
                self._rows.insert(place, row)
                self.endInsertRows()
                yield
                continue
            if at != place:
                self.beginMoveRows(QModelIndex(), at, at, QModelIndex(), place)
                self._rows.insert(place, self._rows.pop(at))
                self.endMoveRows()
                yield
            if self._rows[place] != row:
                self._rows[place] = row
                self.dataChanged.emit(self.index(place), self.index(place), [ROW])
                yield
        while len(self._rows) > len(rows):                    # a key that was there twice
            at = len(self._rows) - 1
            self.beginRemoveRows(QModelIndex(), at, at)
            self._rows.pop()
            self.endRemoveRows()
            yield
