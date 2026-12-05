"""Mouse rotation for a Qt Quick preview inside a Flickable, with optional clickable targets."""

import math

from PySide6.QtCore import Qt, Signal
from PySide6.QtQuick import QQuickItem


class PreviewDragItem(QQuickItem):
    """Override editable_key_at for hit testing. Rotation offsets are local pixels since the press."""

    rotationStarted = Signal()
    rotationMoved = Signal(float, float)
    targetClicked = Signal(object)
    hoveredKeyChanged = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._press = None
        self._dragging = False
        self.hover = None
        self.setAcceptedMouseButtons(Qt.MouseButton.LeftButton)
        self.setAcceptHoverEvents(True)
        self.setCursor(Qt.CursorShape.OpenHandCursor)

    def editable_key_at(self, position):
        return None

    def mousePressEvent(self, event):
        self.setKeepMouseGrab(True)
        self.setCursor(Qt.CursorShape.ClosedHandCursor)
        self._press = event.position()
        self._dragging = False
        self.rotationStarted.emit()
        event.accept()

    def mouseMoveEvent(self, event):
        if self._press is not None:
            moved = event.position() - self._press
            if self._dragging or math.hypot(moved.x(), moved.y()) > 4:
                self._dragging = True
                self.rotationMoved.emit(moved.x(), moved.y())
        event.accept()

    def mouseReleaseEvent(self, event):
        key = self.editable_key_at(event.position()) if self.contains(event.position()) else None
        clicked = self._press is not None and not self._dragging
        self._end_gesture(key)
        if clicked and key is not None:
            self.targetClicked.emit(key)
        event.accept()

    def mouseUngrabEvent(self):
        if self._press is not None:
            self._end_gesture(None)
        super().mouseUngrabEvent()

    def _end_gesture(self, hover):
        self._press = None
        self._dragging = False
        self.setKeepMouseGrab(False)
        self._set_hover(hover)

    def _set_hover(self, hover):
        if self._press is None:
            cursor = Qt.CursorShape.PointingHandCursor if hover is not None else Qt.CursorShape.OpenHandCursor
            if self.cursor().shape() != cursor:
                self.setCursor(cursor)
        if hover != self.hover:
            self.hover = hover
            self.hoveredKeyChanged.emit()

    def hoverMoveEvent(self, event):
        if self._press is None:
            self._set_hover(self.editable_key_at(event.position()))

    def hoverLeaveEvent(self, event):
        self._set_hover(None)
