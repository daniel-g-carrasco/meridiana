"""R752: the diagnostic log of scrolling, off unless MERIDIANA_SCROLL_LOG names a file.

One JSON line per record, times in ms on the monotonic clock (time.perf_counter):
- ``event``: a wheel or touchpad event as the window receives it (phase, pixelDelta, angleDelta, device, source,
  Qt's own timestamp); the one meridiana_ifc_qt/touchpad.TouchpadPace
  sends again scaled comes as a second event with the same qt_ms;
- ``take``: what an area of Controls/Scrolling.qml did with it (area, delta, from, to, how: set, glide, outer, edge);
- ``coast``: the coast after the fingers left (speed, reach, duration) or why there was none;
- ``frame``: at each frame of a window (afterAnimating, on the GUI thread, the values about to be drawn): the time
  since the previous one and, for every area that moved or is moving, contentY, contentHeight, height, motion;
- ``swap``: the frame shown (frameSwapped as the GUI thread receives it);
- ``page``: the page in the middle of the Relazione (the contents' lit row follows it);
- ``render`` / ``rendered``: a page of the Relazione asked of QPdfPageRenderer and handed back;
- ``stall``: for a frame later than 20 ms, where the window's thread was in the meantime, sampled every 2 ms by a
  thread of the log (the innermost Python function, or the function that runs Qt's loop when it was in Qt: QML,
  bindings, the scene's sync), the CPU time the window's thread and Qt's render threads took meanwhile (Linux,
  /proc: a thread late but without CPU was waiting), and the collections of Python's garbage collector that took more
  than 1 ms (``gc``).
When the variable is not set nothing is installed: every hook is one test of a module global.
"""
import collections
import gc
import json
import os
import sys
import threading
import time

from PySide6.QtCore import Q_ARG, QCoreApplication, QEvent, QObject, Qt, QTimer, Slot
from PySide6.QtGui import QWindow

LOG = None


def now():
    return round(time.perf_counter() * 1000, 3)


def note(record, **fields):
    """Write a record when the log is on (the hooks of the backends call this)."""
    if LOG is not None:
        LOG.add(record, **fields)


def install(engine):
    """Expose `scrollLog` (None when off) to the QML of `engine`; open the log once per program."""
    global LOG
    path = os.environ.get('MERIDIANA_SCROLL_LOG')
    if path and LOG is None:
        try:
            LOG = ScrollLog(path)
        except OSError as error:
            from meridiana.app.platform import log
            log.note(f'scroll log could not open {path}: {error}')
    engine.rootContext().setContextProperty('scrollLog', LOG)


def _name(item):
    """The first objectName up the item's parents, with the type of the item."""
    kind = type(item).__name__ if item is not None else ''
    meta = item.metaObject().className() if item is not None else ''
    p = item
    while p is not None:
        if p.objectName():
            return f'{p.objectName()}:{meta or kind}'
        p = p.parentItem() if hasattr(p, 'parentItem') else None
    return meta or kind


class ScrollLog(QObject):
    def __init__(self, path):
        app = QCoreApplication.instance()
        super().__init__(app)
        self.stream = open(path, 'a', encoding='utf8', newline='\n')
        self.lock = threading.Lock()
        self.rows = []
        self.areas = []                    # [handler, flickable, name, last contentY, last contentHeight]
        self.windows = set()
        self.last_frame = {}
        app.installEventFilter(self)
        self.timer = QTimer(self)
        self.timer.setInterval(250)
        self.timer.timeout.connect(self.flush)
        self.timer.start()
        app.aboutToQuit.connect(self.flush)
        self.main = threading.get_ident()
        self.samples = collections.deque(maxlen=400)
        self.sampling = threading.Thread(target=self._sample, name='scroll-log-sampler', daemon=True)
        self.sampling.start()
        self._gc_start = None
        gc.callbacks.append(self._gc)
        self.add('session', clock='perf_counter ms', platform=getattr(app, 'platformName', lambda: '')())

    def _cpu(self):
        """ms of CPU of the window's thread and of the render threads (Linux; None elsewhere)."""
        def run(tid):
            try:
                with open(f'/proc/self/task/{tid}/schedstat') as f:
                    return int(f.read().split()[0]) / 1e6
            except (OSError, ValueError, IndexError):
                return None
        if not hasattr(self, '_render_tids'):
            self._render_tids = []
            try:
                for tid in os.listdir('/proc/self/task'):
                    with open(f'/proc/self/task/{tid}/comm') as f:
                        if 'QSGRender' in f.read():
                            self._render_tids.append(tid)
            except OSError:
                pass
        gui = run(threading.main_thread().native_id)
        renders = [r for r in (run(t) for t in self._render_tids) if r is not None]
        return gui, sum(renders) if renders else None

    def _sample(self):
        while True:
            time.sleep(0.002)
            frame = sys._current_frames().get(self.main)
            if frame is not None:
                code = frame.f_code
                self.samples.append((now(), f'{os.path.basename(code.co_filename)}:{code.co_name}:{frame.f_lineno}'))

    def _gc(self, phase, info):
        if threading.get_ident() != self.main:
            return
        if phase == 'start':
            self._gc_start = now()
        elif self._gc_start is not None:
            took = now() - self._gc_start
            if took > 1:
                self.add('gc', generation=info.get('generation'), ms=round(took, 2), collected=info.get('collected'))
            self._gc_start = None

    def add(self, record, **fields):
        row = {'t': now(), 'r': record}
        row.update(fields)
        with self.lock:
            self.rows.append(row)

    @Slot()
    def flush(self):
        with self.lock:
            rows, self.rows = self.rows, []
        if rows:
            self.stream.write(''.join(json.dumps(r, separators=(',', ':')) + '\n' for r in rows))
            self.stream.flush()

    def eventFilter(self, watched, event):
        if event.type() == QEvent.Wheel and isinstance(watched, QWindow):
            device = event.pointingDevice()
            self.add('event', phase=event.phase().name, px=[event.pixelDelta().x(), event.pixelDelta().y()],
                     ad=[event.angleDelta().x(), event.angleDelta().y()], qt_ms=event.timestamp(),
                     device=device.name() if device else '', dtype=device.type().name if device else '',
                     source=event.source().name, inverted=event.inverted(),
                     pos=[round(event.position().x()), round(event.position().y())])
        return False

    def _window(self, window):
        if window is None or id(window) in self.windows:
            return
        self.windows.add(id(window))
        key = id(window)
        window.afterAnimating.connect(lambda w=window, k=key: self.frame(w, k), Qt.DirectConnection)
        window.frameSwapped.connect(lambda k=key: self.add('swap', w=k), Qt.QueuedConnection)

    def frame(self, window, key):
        t = now()
        before = self.last_frame.get(key)
        self.last_frame[key] = t
        moved = []
        for area in self.areas:
            handler, view, name = area[0], area[1], area[2]
            try:
                if view.window() is not window or not view.isVisible():
                    continue
                y, h = round(view.property('contentY'), 2), round(view.property('contentHeight'), 1)
                motion = handler.property('motion') or ''
                flicking = bool(view.property('flicking'))
            except RuntimeError:          # an area gone with its page
                continue
            if y != area[3] or h != area[4] or motion or flicking:
                moved.append({'a': name, 'y': y, 'ch': h, 'h': round(view.height(), 1), 'm': motion,
                              'fl': flicking})
                area[3], area[4] = y, h
        self.add('frame', w=key, dt=round(t - before, 3) if before is not None else None, areas=moved)
        cpu, last = self._cpu(), getattr(self, '_last_cpu', {}).get(key)
        self._last_cpu = {**getattr(self, '_last_cpu', {}), key: cpu}
        if before is not None and 20 < t - before < 1000:
            where = collections.Counter(label for at, label in list(self.samples) if before <= at <= t)
            spent = [round(a - b, 1) if a is not None and b is not None else None for a, b in zip(cpu, last or (None, None), strict=True)]
            self.add('stall', dt=round(t - before, 1), where=dict(where.most_common(6)), gui_cpu=spent[0],
                     render_cpu=spent[1])

    @Slot(QObject, QObject)
    def watch(self, handler, view):
        """An area of Scrolling.qml, from its attach()."""
        name = _name(view)
        self.areas = [a for a in self.areas if a[1] is not view] + [[handler, view, name, None, None]]
        self._window(view.window())
        view.windowChanged.connect(lambda w: self._window(w))

    @Slot(QObject, 'QVariant')
    def take(self, view, fields):
        """What an area did with an event (Scrolling.take)."""
        fields = fields.toVariant() if hasattr(fields, 'toVariant') else dict(fields or {})
        self.add('take', a=next((a[2] for a in self.areas if a[1] is view), _name(view)), **fields)

    @Slot(QObject, 'QVariant')
    def coast(self, view, fields):
        fields = fields.toVariant() if hasattr(fields, 'toVariant') else dict(fields or {})
        self.add('coast', a=next((a[2] for a in self.areas if a[1] is view), _name(view)), **fields)


def scene(window, plan):
    """MERIDIANA_SCROLL_PHASE, for a recording without clicks: «report;plant@45» opens the Relazione, and 45 s
    later the Plant phase with its Inverter section open (phases as Workbench.showPhase takes them)."""
    for step in filter(None, (s.strip() for s in plan.split(';'))):
        phase, _sep, at = step.partition('@')
        QTimer.singleShot(int(float(at or 0) * 1000), window, lambda p=phase: _show(window, p))


def _show(window, phase):
    window.metaObject().invokeMethod(window, 'showPhase', Qt.AutoConnection, Q_ARG('QVariant', phase))
    note('phase', phase=phase)
    if phase == 'plant':
        QTimer.singleShot(1500, window, lambda: _open_inverters(window, 10))


def _open_inverters(window, tries):
    pending = [window.contentItem()]
    while pending:
        item = pending.pop()
        if item.property('headName') == 'plant-section-inverter':
            if not item.property('expanded'):
                item.metaObject().invokeMethod(item, 'toggled', Qt.AutoConnection, Q_ARG(bool, True))
            note('inverters', found=True, expanded=bool(item.property('expanded')))
            return
        pending.extend(item.childItems())
    if tries > 1:                         # the panel is lent to the page when it is shown (ui/plant_page)
        QTimer.singleShot(1000, window, lambda: _open_inverters(window, tries - 1))
    else:
        note('inverters', found=False)
