# SPDX-License-Identifier: GPL-3.0-or-later
"""Alpha-preserving raster compositor for the Qt Quick Software backend."""
from functools import partial

from PySide6.QtCore import Property, QObject, QRectF, QTimer, Signal, Slot
from PySide6.QtGui import QColor, QImage, QPainter, QPainterPath
from PySide6.QtQuick import QQuickItem, QQuickPaintedItem
from shiboken6 import invalidate, isValid


def release_when_destroyed(obj):
    """PySide 6.12 keeps the Python object of a type the QML engine made (qmlRegisterType) after the engine destroyed
    it: the garbage collector never frees it, one per element of every window closed (Quotario P10c: 92 a window,
    more at each window, then QML errors or a crash in the next window of the same process). The kit cannot give that
    object back, but after the destruction it lets go of what the object holds (timers, watched items, images, models),
    so only the empty Python object stays. Not during the destruction: letting go there of what Qt is still destroying
    made the process fall (one run in two of the shell's tests); at the next turn of the events the window is gone.
    Called in the __init__ of every type registered in controls.py."""
    obj.destroyed.connect(partial(_release, obj.__dict__))


def _release(attributes, *_args):
    QTimer.singleShot(0, attributes.clear)


def release_meta_object(meta):
    """Let go of the Python object of a meta-object QML made, once read. Such a meta-object (class name with "_QML":
    one element's, or one component's) is freed by Qt with its element or its component, while PySide keeps its
    Python object registered at its address: that object then answers for whatever Qt builds there next ('QMetaObject'
    object has no attribute 'objectName', 'metaObject', 'isVisible': the workflow's runner, 27-28/11/2026). A
    class's own meta-object (QQuickItem.staticMetaObject) lives as long as the process and its Python object is the
    one every caller shares: invalidated, it would be dead for all of them, so it is left alone.
    tests/casa/test_meta_objects.py"""
    if '_QML' in meta.className():
        invalidate(meta)


def read_meta_object(obj, read):
    """What read(meta) answers of obj's meta-object, with no Python object of a meta-object QML made left behind. The
    one way the kit asks an object for its meta-object: tests/casa/test_meta_objects.py forbids obj.metaObject()
    anywhere else in the kit and in its tests."""
    meta = obj.metaObject()
    try:
        return read(meta)
    finally:
        release_meta_object(meta)


def class_names(obj):
    """obj's class names, its own first, then those it inherits from, read as read_meta_object() reads."""
    names = []
    meta = obj.metaObject()
    while meta is not None:
        names.append(meta.className())
        inherited = meta.superClass()
        release_meta_object(meta)
        meta = inherited
    return names


def class_name(obj):
    """obj's own class name, read as read_meta_object() reads."""
    return read_meta_object(obj, lambda meta: meta.className())


_NOTIFY_INDICES = {}


def _notify_indices(meta):
    """Keep only integer indices. A QML class and its QMetaMethods may die with the component."""
    key = (meta.className(), meta.propertyCount(), meta.methodCount())
    indices = _NOTIFY_INDICES.get(key)
    if indices is None:
        indices = tuple(dict.fromkeys(i for p in range(meta.propertyCount())
                                      if (i := meta.property(p).notifySignalIndex()) >= 0))
        if len(_NOTIFY_INDICES) > 4096:
            _NOTIFY_INDICES.clear()
        _NOTIFY_INDICES[key] = indices
    return indices


def parent_item(item):
    """item's parent item, without item.parentItem(): the parent would become a child of item for PySide, and be
    declared dead with it (see window_of). Read as the property QML reads."""
    return item.property('parent')


def window_of(item):
    """The window that shows item, or None, without item.window(): PySide takes what a function returns as a pointer
    for a child of the object asked, so the window would become a child of the item, and when QML destroys the item
    every Python reference to the window's own children, the root item first, is declared dead while they live
    (tests/casa/test_surface_window.py). The windows are asked to the application instead."""
    from PySide6.QtGui import QGuiApplication
    from PySide6.QtQuick import QQuickWindow
    for window in QGuiApplication.topLevelWindows():
        if isinstance(window, QQuickWindow):
            root = window.contentItem()
            if root is not None and (root == item or root.isAncestorOf(item)):
                return window
    return None


class RasterSurface(QQuickPaintedItem):
    """Capture only on content changes, preserving the live item's input tree.

    grabToImage ignores the source's own opacity. Its descendants retain their
    opacity and input geometry. No guessed background is painted at the corners.
    """
    sourceChanged = Signal()
    revisionChanged = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        release_when_destroyed(self)
        self._source = None
        self._image = QImage()
        self._grab = None
        self._revision = 0
        self._watched = set()
        self._dirty = False
        self._timer = QTimer(self)
        self._timer.setSingleShot(True)
        self._timer.timeout.connect(self._capture)
        self.widthChanged.connect(self.invalidate)
        self.heightChanged.connect(self.invalidate)
        self.visibleChanged.connect(self.invalidate)
        self._window = None
        self._window_connection = None
        self.windowChanged.connect(self._window_changed)

    def _window_changed(self, window):
        if self._window_connection:
            QObject.disconnect(self._window_connection)
        # The window is kept as it comes with the signal, never asked with self.window(): PySide takes what a
        # function returns as a pointer for a child of the object asked, so the window would become a child of this
        # item, and when QML destroys the item (a delegate, a page) every Python reference to the window's own
        # children, the root item first, is declared dead while the object lives. tests/casa/test_surface_window.py
        self._window = window
        self._window_connection = window.visibleChanged.connect(self.invalidate) if window else None
        self.invalidate()

    @Property(QQuickItem, notify=sourceChanged)
    def source(self):
        return self._source

    @source.setter
    def source(self, value):
        self._source = value
        self.sourceChanged.emit()
        self.invalidate()

    @Property(int, notify=revisionChanged)
    def revision(self):
        return self._revision

    @Property(bool, notify=revisionChanged)
    def settled(self):
        return self._revision > 0 and not self._dirty and self._grab is None

    @Slot()
    def invalidate(self, *args):
        if not isValid(self):
            return
        self._dirty = True
        self.revisionChanged.emit()
        if self._grab is None and not self._timer.isActive():
            self._timer.start(0)

    def _watch(self, item):
        if item not in self._watched:
            self._watched.add(item)
            # the meta-object's Python object is let go once read («'QMetaObject' object has no attribute
            # 'objectName'», one run in three of the workbench's tests on Linux: one was kept for every element
            # watched). tests/casa/test_surface_window.py
            # Let Qt connect the notify signals straight to the zero-argument slot. No Python
            # callback per property, and Qt disconnects them when either endpoint goes away.
            def connect_changes(meta):
                for index in _notify_indices(meta):
                    QObject.connect(item, meta.method(index), self, _INVALIDATE)
            read_meta_object(item, connect_changes)
            watched = self._watched     # not through self: after its destruction the surface holds nothing
            item.destroyed.connect(lambda: watched.discard(item))
        # A flush virtual table shares this raster. Its revision signal already
        # covers delegate changes, just as when the table owned the raster.
        if item.property('edgeToEdge') and (revision := item.property('revisionSource')) is not None:
            if revision not in self._watched:
                self._watched.add(revision)
                revision.changed.connect(self.invalidate)
            return
        children = item.childItems()
        # A nested compositor publishes its new image through revisionChanged.
        # Watch it and its surroundings, but leave its source to that compositor.
        composited = {child.source for child in children if isinstance(child, RasterSurface)}
        for child in children:
            # PySide may return a stale QMetaObject wrapper at a reused item address.
            if isinstance(child, QQuickItem) and child not in composited:
                self._watch(child)

    def _capture(self):
        source = self._source
        if (source is None or self._window is None or not self._window.isVisible() or not self.isVisible()
                or not source.isVisible() or source.width() <= 0 or source.height() <= 0):
            return
        revision_source = parent_item(self).property('revisionSource')
        if revision_source is None:
            self._watch(source)
        elif revision_source not in self._watched:
            self._watched.add(revision_source)
            revision_source.changed.connect(self.invalidate)
        # Surface's parameters (theme, insets and scrolling) also invalidate it.
        self._watch_parameters()
        self._dirty = False
        self._grab = source.grabToImage()
        if self._grab:
            self._grab.ready.connect(self._ready)
        else:
            self._grab = None

    def _watch_parameters(self):
        owner = parent_item(self)
        if owner not in self._watched:
            self._watched.add(owner)
            for name in ('radiusChanged', 'fadeChanged', 'topBandChanged', 'bottomBandChanged',
                         'topInsetChanged', 'bottomInsetChanged', 'fadeRectChanged'):
                getattr(owner, name).connect(self.invalidate)

    def _ready(self):
        if not isValid(self):
            return
        self._image = self._grab.image()
        self._grab = None
        self._revision += 1
        self.revisionChanged.emit()
        self.update()
        if self._dirty:
            self._timer.start(0)

    def paint(self, painter):
        if self._image.isNull():
            return
        owner = parent_item(self)
        radius = owner.property('radius')
        rect = QRectF(0, 0, self.width(), self.height())
        path = QPainterPath()
        path.addRoundedRect(rect, radius, radius)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setClipPath(path)
        image = self._image
        fade = owner.property('fade')
        if fade is not None:
            # The same smoothstep alpha as surface.frag, in physical pixels.
            image = image.copy()
            scale = image.width() / max(1, self.width())
            area = owner.property('fadeRect')
            top = float(owner.property('topBand'))
            bottom = float(owner.property('bottomBand'))
            ti = float(owner.property('topInset'))
            bi = float(owner.property('bottomInset'))
            room = float(fade.property('barRoom'))
            p = QPainter(image)
            p.setCompositionMode(QPainter.CompositionMode.CompositionMode_DestinationIn)
            left = round(area.x() * scale)
            width = round(max(0, area.width() - room) * scale)
            for row in range(round(area.y()*scale), round((area.y()+area.height())*scale)):
                y = (row + .5) / scale - area.y()
                a, b = y - ti, area.height() - bi - y
                # HeldHeads has already painted these bands above the viewport.
                # Its own head pixels must survive the viewport's dissolve.
                if a < 0 or b < 0:
                    continue
                k = 1
                for band, distance in ((top, a), (bottom, b)):
                    if band > 0:
                        t = max(0, min(1, distance / band))
                        k *= t*t*(3-2*t)
                p.fillRect(left, row, width, 1, QColor(0, 0, 0, round(255*k)))
            p.end()
        painter.drawImage(rect, image)


_INVALIDATE = RasterSurface.staticMetaObject.method(RasterSurface.staticMetaObject.indexOfSlot('invalidate()'))
