# SPDX-License-Identifier: GPL-3.0-or-later
"""Normalise Wayland pixel deltas and Windows angle-only precision scrolling before Qt dispatch."""

from __future__ import annotations

from PySide6.QtCore import QCoreApplication, QEvent, QObject, QPoint, Qt
from PySide6.QtGui import QGuiApplication, QWheelEvent

GTK_SCROLL_FACTOR = 2.5         # gtk/gtkscrolledwindow.c, MAGIC_SCROLL_FACTOR: what the other windows do with a pixel


class TouchpadPace(QObject):
    """Multiplies the pixels of touchpad scrolls by `factor` in the windows it watches; `active` False lets every
    event through untouched (other platforms than Wayland)."""

    def __init__(self, parent=None, *, factor: float = GTK_SCROLL_FACTOR, active: bool | None = None):
        super().__init__(parent)
        self.factor = factor
        self.active = QGuiApplication.platformName() == "wayland" if active is None else active
        self.carry = [0.0, 0.0]
        self.sending = False
        self.watched: set[int] = set()

    def watch(self, window) -> None:
        if window is None or id(window) in self.watched:
            return
        self.watched.add(id(window))
        window.installEventFilter(self)
        window.destroyed.connect(lambda *_: self.watched.discard(id(window)))

    def follow(self, app) -> None:
        """Every top-level window of the program, the dialogs of their own included, as they get the focus."""
        app.focusWindowChanged.connect(self.watch)
        for window in app.topLevelWindows():
            self.watch(window)

    def scaled(self, event: QWheelEvent) -> QWheelEvent | None:
        """The event with its pixels multiplied, or None when it is to go as it is."""
        phase = event.phase()
        if phase in (Qt.ScrollPhase.ScrollBegin, Qt.ScrollPhase.ScrollEnd):
            self.carry = [0.0, 0.0]
        if not self.active or phase == Qt.ScrollPhase.NoScrollPhase or event.pixelDelta().isNull():
            return None
        moved = []
        for axis, value in enumerate((event.pixelDelta().x(), event.pixelDelta().y())):
            exact = value * self.factor + self.carry[axis]
            whole = round(exact)
            self.carry[axis] = exact - whole
            moved.append(whole)
        angle = event.angleDelta()
        return QWheelEvent(event.position(), event.globalPosition(), QPoint(*moved),
                           QPoint(round(angle.x() * self.factor), round(angle.y() * self.factor)),
                           event.buttons(), event.modifiers(), phase, event.inverted(), event.source(),
                           event.pointingDevice())

    def eventFilter(self, obj, event) -> bool:
        if self.sending or event.type() != QEvent.Type.Wheel:
            return False
        scaled = self.scaled(event)
        if scaled is None:
            return False
        scaled.setTimestamp(event.timestamp())
        self.sending = True
        try:
            QCoreApplication.sendEvent(obj, scaled)
        finally:
            self.sending = False
        event.setAccepted(scaled.isAccepted())
        return True


# Windows sends precision scrolling and wheel rotation as WM_MOUSEWHEEL.
# Trust the hardware source first, including high-resolution mice. When
# unavailable, infer a touchpad from partial notches and nearby events.
# Ctrl remains a zoom gesture. Keep subpixel movement across updates.
WINDOWS_PIXELS_PER_UNIT = 100 / 120     # 120 (a notch) = 100 px, as Edge and Chrome scroll a page for a notch
WINDOWS_STREAM_MS = 250                 # two fingers give an event every 8-16 ms: a longer quiet ends the gesture
WHEEL_DELTA = 120


def input_source() -> str | None:
    """'touchpad', 'mouse' or None: what Windows says sent the input message being handled, when it is hardware."""
    import sys
    if sys.platform != 'win32':
        return None
    try:
        import ctypes

        class Source(ctypes.Structure):
            _fields_ = [('deviceType', ctypes.c_int), ('originId', ctypes.c_int)]
        source = Source()
        if not ctypes.windll.user32.GetCurrentInputMessageSource(ctypes.byref(source)):
            return None
    except (OSError, AttributeError):
        return None
    if source.originId != 1:            # IMO_HARDWARE
        return None
    return {0x10: 'touchpad', 0x02: 'mouse'}.get(source.deviceType)    # IMDT_TOUCHPAD, IMDT_MOUSE


class WheelKind:
    """Tells a touchpad's step from a mouse wheel's notch; `last` is the time of the last touchpad
    step, in the events' milliseconds."""

    def __init__(self):
        self.last = None

    def touchpad(self, angle_x: int, angle_y: int, timestamp: int, source: str | None = None) -> bool:
        if source == 'mouse':
            found = False
        elif source == 'touchpad' or angle_x % WHEEL_DELTA or angle_y % WHEEL_DELTA:
            found = True
        else:
            found = self.last is not None and 0 <= timestamp - self.last <= WINDOWS_STREAM_MS
        if found:
            self.last = timestamp
        return found


class WindowsTouchpad(QObject):
    """Two fingers on a precision touchpad under Windows given to Qt Quick as on Linux: pixels in scroll phases.
    `active` False lets every event through (other platforms)."""

    def __init__(self, parent=None, *, active: bool | None = None, source=input_source):
        super().__init__(parent)
        self.active = QGuiApplication.platformName() == "windows" if active is None else active
        self.kind = WheelKind()
        self.source = source
        self.carry = [0.0, 0.0]
        self.sending = False
        self.watched: set[int] = set()
        self.gesture = None                     # (window, position, global position, buttons, modifiers) of the last step
        from PySide6.QtCore import QTimer
        self.quiet = QTimer(self)
        self.quiet.setSingleShot(True)
        self.quiet.setInterval(WINDOWS_STREAM_MS)
        self.quiet.timeout.connect(self.end)

    watch = TouchpadPace.watch
    follow = TouchpadPace.follow

    def _send(self, obj, event, phase, pixels, angle) -> bool:
        # Report the pixels said to come from the system, as a touchpad's on Linux and on the Mac. Qt 6.12's Flickable
        # takes the pixels of an event «not synthesized» (Windows' source for every WM_MOUSEWHEEL) for a mouse wheel's
        # and moves its content a sixth of them, measured on the real screen: 30 steps of 8-16 (295 px) moved a page,
        # the report or a list 21-52 px. Given as the system's, they move it one to one.
        made = QWheelEvent(event.position(), event.globalPosition(), QPoint(*pixels), QPoint(*angle),
                           event.buttons(), event.modifiers(), phase, event.inverted(),
                           Qt.MouseEventSource.MouseEventSynthesizedBySystem, event.pointingDevice())
        made.setTimestamp(event.timestamp())
        self.sending = True
        try:
            QCoreApplication.sendEvent(obj, made)
        finally:
            self.sending = False
        return made.isAccepted()

    def end(self) -> None:
        """The gesture over: its end said where it was (a WheelHandler leaves its active state)."""
        gesture, self.gesture = self.gesture, None
        self.carry = [0.0, 0.0]
        if gesture is None:
            return
        window, event = gesture
        try:
            self._send(window, event, Qt.ScrollPhase.ScrollEnd, (0, 0), (0, 0))
        except RuntimeError:                    # the window is gone
            pass

    def eventFilter(self, obj, event) -> bool:
        if self.sending or not self.active or event.type() != QEvent.Type.Wheel:
            return False
        if event.phase() != Qt.ScrollPhase.NoScrollPhase or not event.pixelDelta().isNull():
            return False                        # a device that already says what it is
        angle = event.angleDelta()
        if event.modifiers() & Qt.KeyboardModifier.ControlModifier:
            self.end()
            return False                        # the pinch, or Ctrl + wheel: zoom, as it is
        if not self.kind.touchpad(angle.x(), angle.y(), event.timestamp(), self.source()):
            self.end()
            return False
        if self.gesture is not None and self.gesture[0] is not obj:
            self.end()
        if self.gesture is None:
            self._send(obj, event, Qt.ScrollPhase.ScrollBegin, (0, 0), (0, 0))
        pixels = []
        for axis, value in enumerate((angle.x(), angle.y())):
            exact = value * WINDOWS_PIXELS_PER_UNIT + self.carry[axis]
            whole = round(exact)
            self.carry[axis] = exact - whole
            pixels.append(whole)
        accepted = self._send(obj, event, Qt.ScrollPhase.ScrollUpdate, pixels, (angle.x(), angle.y()))
        # the copy kept for the end: the event itself is Qt's and goes when this returns
        self.gesture = (obj, QWheelEvent(event.position(), event.globalPosition(), QPoint(), QPoint(), event.buttons(),
                                         event.modifiers(), Qt.ScrollPhase.NoScrollPhase, event.inverted(),
                                         event.source(), event.pointingDevice()))
        self.quiet.start()
        event.setAccepted(accepted)
        return True


def install(window, *, follow=False):
    """Keep both filters alive with the host and watch each target window once."""
    filters = TouchpadPace(window), WindowsTouchpad(window)
    for adapter in filters:
        if adapter.active:
            if follow:
                adapter.follow(QGuiApplication.instance())
            else:
                adapter.watch(window)
    return filters
