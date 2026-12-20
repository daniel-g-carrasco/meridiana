"""Synthetic Qt events only: these helpers never move the system pointer."""
import sys
import time

from PySide6.QtCore import QEvent, QEventLoop, QObject, QPoint, QPointF, Qt, QTimer
from PySide6.QtGui import QKeyEvent, QMouseEvent, QWheelEvent


from meridiana_ifc_qt.touchpad import GTK_SCROLL_FACTOR

# Expected logical travel per pixel of native touchpad input in Casa controls.
TOUCHPAD_PACE = GTK_SCROLL_FACTOR if sys.platform.startswith("linux") else 1


def pump(milliseconds=16):
    loop = QEventLoop()
    QTimer.singleShot(milliseconds, loop.quit)
    loop.exec()


def wait_for(predicate, seconds=30):
    end = time.perf_counter()+seconds
    while not predicate() and time.perf_counter()<end:
        pump(10)
    if not predicate():
        raise AssertionError('Timed out waiting for the Quick state')


def wait_for_layout(window):
    """Wait for a rendered frame after a resize or delegate change before measuring item geometry."""
    from PySide6.QtTest import QSignalSpy
    frames = QSignalSpy(window.frameSwapped)
    window.update()
    wait_for(lambda: frames.count() > 0, 5)


def item(window, name, *, required=True):
    found = window.findChild(QObject, name)
    if found is None:
        pending = [window.contentItem()]
        while pending:
            obj = pending.pop()
            if obj.objectName() == name:
                return obj
            pending.extend(obj.childItems())
    if found is None and required:
        raise AssertionError('Missing Quick item: ' + name)
    return found


def in_current_phase(window, node):
    """A fading body's visibility is not its phase: inspect the retained owner's phase id."""
    phase = window.property('phase')
    while node is not None:
        phase_id = node.property('phaseId')
        if isinstance(phase_id, str) and phase_id:
            return phase_id == phase
        name = node.objectName()
        if name.startswith('phasePageLoader-'):
            return name.removeprefix('phasePageLoader-') == phase
        node = node.parentItem()
    return True


def point(obj, x=None, y=None):
    return obj.mapToScene(QPointF(obj.width()/2 if x is None else x, obj.height()/2 if y is None else y))


def mouse(app, window, kind, pos, button, buttons):
    app.sendEvent(window, QMouseEvent(kind, pos, pos, QPointF(window.mapToGlobal(pos.toPoint())),
                                     button, buttons, Qt.KeyboardModifier.NoModifier))


def click(app, window, pos):
    mouse(app, window, QEvent.Type.MouseButtonPress, pos, Qt.MouseButton.LeftButton, Qt.MouseButton.LeftButton)
    mouse(app, window, QEvent.Type.MouseButtonRelease, pos, Qt.MouseButton.LeftButton, Qt.MouseButton.NoButton)


def drag(app, window, start, end, steps=40, button=Qt.MouseButton.LeftButton, pause=16):
    mouse(app, window, QEvent.Type.MouseButtonPress, start, button, button)
    for i in range(1, steps+1):
        mouse(app, window, QEvent.Type.MouseMove, start+(end-start)*(i/steps), Qt.MouseButton.NoButton, button)
        pump(pause)
    mouse(app, window, QEvent.Type.MouseButtonRelease, end, button, Qt.MouseButton.NoButton)


def wheel(app, window, pos, notches=10, dy=-120):
    for _ in range(notches):
        app.sendEvent(window, QWheelEvent(pos, QPointF(window.mapToGlobal(pos.toPoint())), QPoint(), QPoint(0, dy),
                                         Qt.MouseButton.NoButton, Qt.KeyboardModifier.NoModifier,
                                         Qt.ScrollPhase.NoScrollPhase, False))
        pump()


def key(app, window, keycode, text='', modifiers=Qt.KeyboardModifier.NoModifier):
    app.sendEvent(window, QKeyEvent(QEvent.Type.KeyPress, keycode, modifiers, text))
    app.sendEvent(window, QKeyEvent(QEvent.Type.KeyRelease, keycode, modifiers, text))
