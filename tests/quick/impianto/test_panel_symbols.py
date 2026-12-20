"""The shared icon is rasterized and placed on whole device pixels."""
import unittest

import _setup
from PySide6.QtCore import QPointF, QRectF, QSize, QUrl
from PySide6.QtGui import QColor, QImage, QPainter
from PySide6.QtQml import QQmlComponent, QQmlEngine, QQmlExpression
from PySide6.QtQuick import QQuickWindow
from meridiana.gui.backend.controls import install_controls
from meridiana.gui.capture import grab
from meridiana.gui.style import symbols
from quick.gestures import pump

setUpModule = _setup.keep_global_state


class Symbols(unittest.TestCase):
    def test_fractional_layout_does_not_resample_the_icon(self):
        _setup.qt_or_skip()
        engine = QQmlEngine()
        theme = install_controls(engine, {'theme': 'light'})
        component = QQmlComponent(engine)
        component.setData(b'''import QtQuick
import Meridiana.Controls as M
Item { width: 100; height: 100
    M.Icon { x: 10.25; y: 11.5; width: 14.4; height: 14.4; name: "symbol:ok" }
    M.ColorSwatch { x: 30.5; y: 40.25; width: 11; height: 11; color: "red" }
}''', QUrl())
        root = component.create()
        self.assertIsNotNone(root, [e.toString() for e in component.errors()])
        window = QQuickWindow()
        root.setParentItem(window.contentItem())
        window.resize(100, 100)
        window.show()
        try:
            pump(100)
            icon = root.childItems()[0]
            drawing = icon.childItems()[0]
            ratio = window.devicePixelRatio()
            position = drawing.mapToScene(QPointF(0, 0))
            for value in (position.x()*ratio, position.y()*ratio,
                          drawing.width()*ratio, drawing.height()*ratio):
                self.assertAlmostEqual(value, round(value), places=5)
            provider = engine._meridiana_icons
            # Icon encodes the physical extent in its URL. Qt's requestedSize
            # may be unspecified, so check the raster returned by the provider.
            extent = int(14.4 * ratio + .5)
            size = QSize(extent, extent)
            self.assertEqual(round(drawing.width() * ratio), extent)
            self.assertEqual(round(drawing.height() * ratio), extent)
            self.assertFalse(drawing.property('smooth'))
            for mode in ('light', 'dark'):
                with self.subTest(theme=mode, ratio=ratio):
                    theme.configure({'theme': mode})
                    background = QColor(theme.colors['panel'])
                    window.setColor(background)
                    pump(20)
                    self.assertEqual(drawing.property('sourceSize'), size)
                    source = drawing.property('source').toString().removeprefix('image://meridiana/')
                    self.assertTrue(source.startswith('symbol:ok/'))
                    self.assertEqual(source.split('/')[2], mode)
                    # the provider keeps the drawing under the seven drawing fields, the size apart (the kit, 11/12/2026)
                    drawing_key = source.rsplit('/', 1)[0]
                    raster, = [image for key, (image, _) in provider._rendered.items()
                               if key[0] == drawing_key and (key[1], key[2]) == (extent, extent)]
                    self.assertEqual(raster.size(), size)

                    # Draw the approved symbol directly at the physical extent
                    # and compare it with the pixels displayed by Qt Quick.
                    expected = QImage(size, QImage.Format.Format_ARGB32_Premultiplied)
                    expected.fill(background)
                    painter = QPainter(expected)
                    symbols.paint(painter, QRectF(0, 0, extent, extent), 'check', dark=mode == 'dark')
                    painter.end()
                    actual = grab(window)
                    x, y = round(position.x() * ratio), round(position.y() * ratio)
                    difference = max(abs(a - b)
                                     for dy in range(extent) for dx in range(extent)
                                     for a, b in zip(actual.pixelColor(x + dx, y + dy).getRgb()[:3],
                                                     expected.pixelColor(dx, dy).getRgb()[:3], strict=True))
                    self.assertLessEqual(difference, 1)
            for name in ('plus', 'ellipsis', 'control:grip', 'sign:check'):
                icon.setProperty('name', name)
                pump(20)
                self.assertTrue(any(key[0].startswith(name+'/') for key in provider._rendered), name)
                if name == 'control:grip':
                    raster = next(image for key, (image, _) in provider._rendered.items()
                                  if key[0].startswith('control:grip/'))
                    self.assertEqual(max(raster.pixelColor(x, y).alpha() for x in range(raster.width())
                                         for y in range(raster.height())), 255, 'Grip dots must keep opaque centres')
            swatch = root.childItems()[1].childItems()[0]
            position = swatch.mapToScene(QPointF(0, 0))
            stroke, _ = QQmlExpression(engine.rootContext(), swatch, 'border.width').evaluate()
            for value in (position.x()*ratio, position.y()*ratio, swatch.width()*ratio,
                          swatch.height()*ratio, stroke*ratio):
                self.assertAlmostEqual(value, round(value), places=5)
        finally:
            window.close()
            root.setParentItem(None)
            from shiboken6 import delete
            delete(root)
            delete(window)
            delete(engine)
