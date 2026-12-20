"""R752: the time of the wheel event being delivered, as the system stamped it, for Controls/Scrolling.qml.

QML's WheelEvent has no time, and the time of delivery is not the time of the fingers: a window that stops 50 ms gets
the events of those 50 ms together (recorded on lucciola, 22/11/2026), and a speed measured on their delivery came out
double, with a coast twice as long. `time` is the event's timestamp (ms, the system's clock), 0 for an event without
one (made by a program), for which Scrolling.qml reads its own clock."""
import sys

from PySide6.QtCore import Property, QCoreApplication, QEvent, QObject, Qt, Signal, Slot
from PySide6.QtGui import QGuiApplication, QInputDevice, QWindow

LINUX = sys.platform.startswith("linux")
_CLOCK = None


class WheelClock(QObject):
    changed = Signal()                  # never sent: `time` is read as an event comes, never bound

    inputChanged = Signal()
    linux = Property(bool, lambda self: LINUX, constant=True)
    touchpad = Property(bool, lambda self: self._touchpad, notify=inputChanged)
    horizontal = Property(bool, lambda self: self._horizontal, notify=inputChanged)

    def __init__(self, app):
        super().__init__(app)
        self._time = 0.
        self._touchpad = self._horizontal = False

    @Slot(QObject)
    def watch(self, window):
        """Install once per window that owns a scrollable control. Qt deduplicates filters."""
        if isinstance(window, QWindow):
            window.installEventFilter(self)

    def eventFilter(self, watched, event):
        if event.type() == QEvent.Type.Wheel and isinstance(watched, QWindow):
            self._time = float(event.timestamp())
            if LINUX:
                # A Wayland mouse wheel can have pixels too. Finger events have phases,
                # including zero-pixel updates. A pixel-only backend may omit phases.
                pixels, angle = event.pixelDelta(), event.angleDelta()
                # XCB also sends raw pixels without phases for some XI2 drivers.
                touchpad = event.phase() != Qt.ScrollPhase.NoScrollPhase
                if not touchpad and not pixels.isNull():
                    # A seat's default device may be the touchpad even for a mouse detent.
                    detent = not angle.isNull() and not (angle.x() % 120 or angle.y() % 120)
                    touchpad = not detent and (
                        angle.isNull() or event.deviceType() == QInputDevice.DeviceType.TouchPad
                        or event.source() == Qt.MouseEventSource.MouseEventSynthesizedBySystem
                        or QGuiApplication.platformName() == "xcb"
                    )
                # WheelHandler filters an inactive handler by axis before emitting wheel.
                horizontal = touchpad and not (pixels.y() or angle.y()) and bool(pixels.x() or angle.x())
                if (touchpad, horizontal) != (self._touchpad, self._horizontal):
                    self._touchpad, self._horizontal = touchpad, horizontal
                    self.inputChanged.emit()
        return False

    def _get_time(self):
        return self._time

    time = Property(float, _get_time, notify=changed)


def install(engine):
    """Idempotently give the QML of `engine` the clock of the wheel's events (`wheelClock`)."""
    global _CLOCK
    if _CLOCK is None:
        _CLOCK = WheelClock(QCoreApplication.instance())
    engine.rootContext().setContextProperty('wheelClock', _CLOCK)
