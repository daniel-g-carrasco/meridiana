# SPDX-License-Identifier: GPL-3.0-or-later
"""Incubation for a page scheduler, including engines that already have a controller."""

from PySide6.QtCore import QObject, Qt, Slot


class PageIncubation(QObject):
    def __init__(self, engine):
        super().__init__(engine)
        self._page_incubation = None

    @Slot(result=bool)
    def preparePreload(self):
        from PySide6.QtQml import QQmlEngine

        return isinstance(self.parent(), QQmlEngine)

    @Slot(result=bool)
    def resumePreload(self):
        if not self.preparePreload():
            return False
        engine = self.parent()
        if self._page_incubation is None and engine.incubationController() is None:
            self._page_incubation = _PageIncubation(engine, self)
        if self._page_incubation is not None:
            self._page_incubation.resume()
        return True

    @Slot(result=bool)
    def pausePreload(self):
        # Only Casa's controller can park the engine queue. A shared
        # controller must keep serving the host's other incubators.
        return self._page_incubation is not None and self._page_incubation.pause()

    @property
    def preload_steps(self):
        return self._page_incubation.steps if self._page_incubation else 0

    @property
    def longest_preload_step_ms(self):
        return self._page_incubation.longest_step_ns / 1_000_000 if self._page_incubation else 0


class _PageIncubation:
    """Give hidden page construction short turns on the GUI thread."""

    def __init__(self, engine, parent):
        from PySide6.QtCore import QTimer
        from PySide6.QtQml import QQmlIncubationController

        self.engine = engine
        self.controller = QQmlIncubationController()
        self.timer = QTimer(parent, interval=4, timerType=Qt.TimerType.PreciseTimer)
        self.timer.timeout.connect(self._step)
        self.steps = self.longest_step_ns = 0

    def resume(self):
        current = self.engine.incubationController()
        if current is None:
            self.engine.setIncubationController(self.controller)
        elif current is not self.controller:
            self.timer.stop()
            return
        if not self.timer.isActive():
            self.timer.start()

    def pause(self):
        self.timer.stop()
        # A detached controller leaves the queue in the engine, ready to resume.
        # Foreground loaders started by the gesture can use their normal path.
        current = self.engine.incubationController()
        if current is self.controller:
            self.engine.setIncubationController(None)
        return current is None or current is self.controller

    def _step(self):
        from time import perf_counter_ns

        if self.controller.incubatingObjectCount():
            started = perf_counter_ns()
            self.controller.incubateFor(1)
            self.longest_step_ns = max(self.longest_step_ns, perf_counter_ns() - started)
            self.steps += 1
