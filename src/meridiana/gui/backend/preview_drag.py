"""Mouse rotation for a Qt Quick preview inside a Flickable, with optional clickable targets."""

import math

from PySide6.QtCore import QEvent, QObject, Qt, Signal, Slot
from PySide6.QtQuick import QQuickItem

from .surface import window_of


class DragGrip(QObject):
    """Keep the original Qt Quick grab. Only intercept hover and cursor hit tests."""

    def __init__(self, parent):
        super().__init__(parent)
        self.owner = self.cover = None

    @Slot(QObject, bool)
    @Slot(QObject, bool, int)
    def track(self, item, active, shape=-1):
        if not active:
            if item is self.owner:
                self.clear()
            return
        window = window_of(item)
        if not window or item is self.owner:
            return
        self.clear()
        self.owner = item
        item.destroyed.connect(self.clear)
        window.installEventFilter(self)
        # One non-interactive hover surface per window. Keeping it alive also
        # avoids destroying an item during Qt Quick's mouse release dispatch.
        cover = getattr(window, "_drag_cover", None)
        if cover is None:
            cover = window._drag_cover = QQuickItem(window.contentItem())
            cover.setObjectName("dragGripCover")
            cover.setZ(1e9)
            cover.setAcceptHoverEvents(True)
        self.cover = cover
        # Include the desktop on either side of the window, even while the
        # implicit grab delivers negative coordinates.
        size = window.screen().virtualSize().expandedTo(window.size())
        cover.setX(-size.width())
        cover.setY(-size.height())
        cover.setWidth(3 * size.width())
        cover.setHeight(3 * size.height())
        cover.setVisible(True)
        # The shape goes through Qt Quick, never onto the window: Qt keeps the
        # item it last gave the window's shape to, and gives the shape again
        # only when that item changes. An item that gains a cursor makes Qt
        # look under the pointer at once, so the cover becomes that item now.
        cover.unsetCursor()
        cover.setCursor(item.cursor() if shape < 0 else Qt.CursorShape(shape))

    def eventFilter(self, window, event):
        if event.type() in (QEvent.WindowDeactivate, QEvent.Hide, QEvent.UngrabMouse):
            self.clear()
        return False

    @Slot()
    def clear(self):
        if self.owner is None:
            return
        from shiboken6 import isValid
        owner, cover = self.owner, self.cover
        self.owner = self.cover = None
        if isValid(owner):
            owner.destroyed.disconnect(self.clear)
        if isValid(cover):
            if window := window_of(cover):
                window.removeEventFilter(self)
            # Hidden, then without a cursor: Qt looks again under the pointer
            # that has not moved and gives the window the shape of what lies
            # there (Daniel 18/12/2026: after a click on the bill's arrow the
            # hand came back as an arrow until the pointer moved).
            cover.setVisible(False)
            cover.unsetCursor()


def install(engine):
    engine.rootContext().setContextProperty("dragGrip", DragGrip(engine))


class PreviewDragItem(QQuickItem):
    """Override editable_key_at for hit testing. Rotation offsets are local pixels since the press."""

    rotationStarted = Signal()
    rotationMoved = Signal(float, float)
    targetClicked = Signal(object)
    hoveredKeyChanged = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._grip = DragGrip(self)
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
        self._grip.track(self, True, Qt.CursorShape.ClosedHandCursor.value)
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
        self._grip.clear()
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
