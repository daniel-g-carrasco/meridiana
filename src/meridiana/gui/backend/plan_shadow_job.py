"""The plan's shadows, the last asked for: a job of the window's center (app/shadow_job.py, R731), computed at once
when the plan has no center (a plan on its own, the tests)."""
from __future__ import annotations

from PySide6.QtCore import QObject, QTimer, Signal

from meridiana.app import shadow_job
from meridiana.app.session import project_from
from meridiana.app.view.plan_shadows import shadow_paths


class ShadowScheduler(QObject):
    ready = Signal(object)
    failed = Signal(str)

    def __init__(self, session, parent=None, center=None):
        super().__init__(parent)
        self.session, self.serial, self.closed = session, 0, False
        self.center = center                    # the window's jobs' center, or a callable that gives it (or None)
        self.options, self.handle = None, None
        self.timer = QTimer(self, singleShot=True, interval=60)
        self.timer.timeout.connect(self.launch)

    def _center(self):
        return self.center() if callable(self.center) else self.center

    def request(self, options):
        self.serial += 1
        self.options = dict(options) if options is not None else None
        self.timer.stop()
        if self.options is None:
            self._drop()
            self.ready.emit([])
        else:
            self.timer.start()

    def launch(self):
        if self.closed or self.options is None:
            return
        center, serial = self._center(), self.serial
        if center is None:
            try:
                paths, error = shadow_paths(project_from(self.session.photo()), **self.options), ''
            except ValueError as refused:       # the sun's angles refused: said as the job's failure is
                paths, error = [], str(refused)
            self.accept(serial, paths, error)
            return
        self.handle = center.submit(shadow_job.KIND, shadow_job.request(self.session.photo(), self.options),
                                    on_done=lambda paths, _stale: self.accept(serial, paths, ''),
                                    on_failed=lambda _kind, message: self.accept(serial, [], message))

    def accept(self, serial, paths, error):
        if not self.closed and serial == self.serial:
            self.handle = None
            if error:
                self.failed.emit(error)
            else:
                self.ready.emit(paths)

    def _drop(self):
        handle, self.handle = self.handle, None
        center = self._center()
        if handle is not None and handle.active and center is not None:
            center.cancel(handle)

    def close(self):
        self.closed = True
        self.timer.stop()
        self._drop()
