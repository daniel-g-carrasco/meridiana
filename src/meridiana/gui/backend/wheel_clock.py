"""R752: the time of the wheel event being delivered, as the system stamped it, for Controls/Scrolling.qml.

QML's WheelEvent has no time, and the time of delivery is not the time of the fingers: a window that stops 50 ms gets
the events of those 50 ms together (recorded on lucciola, 22/11/2026), and a speed measured on their delivery came out
double, with a coast twice as long. `time` is the event's timestamp (ms, the system's clock), 0 for an event without
one (made by a program), for which Scrolling.qml reads its own clock."""
from PySide6.QtCore import Property, QCoreApplication, QEvent, QObject, Signal
from PySide6.QtGui import QWindow

_CLOCK = None


class WheelClock(QObject):
    changed = Signal()                  # never sent: `time` is read as an event comes, never bound

    def __init__(self, app):
        super().__init__(app)
        self._time = 0.
        app.installEventFilter(self)

    def eventFilter(self, watched, event):
        if event.type() == QEvent.Type.Wheel and isinstance(watched, QWindow):
            self._time = float(event.timestamp())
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
