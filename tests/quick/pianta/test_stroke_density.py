"""R35/R389: cosmetic plan pens have Widgets' physical width on dense screens."""
import unittest

from PySide6.QtCore import QPointF, QUrl
from PySide6.QtGui import QColor, QImage, QPainter, QPen
from PySide6.QtQml import QQmlComponent
from PySide6.QtTest import QTest

from quick.pianta import test_window as window_tests
from quick.aiuti.view_grab import grab_item
from meridiana.gui.style.design import Annotation

setUpModule = window_tests.setUpModule


class StrokeDensity(unittest.TestCase):
    setUp = window_tests.WindowTest.setUp
    tearDown = window_tests.WindowTest.tearDown

    def test_native_outline_integrated_coverage_matches_a_cosmetic_qpainter_pen(self):
        component = QQmlComponent(self.engine)
        component.setData(b'''import QtQuick
import Meridiana.Plan
import Meridiana.Theme
Rectangle {
    anchors.fill: parent; color: "white"; z: 900
    property real penWidth: 2.6
    Item {
        id: geometry
        anchors.fill: parent
        PolygonLayer {
            objects: [{kind:"building", points:[Qt.point(50,100),Qt.point(450,100)],
                       stroke:"red",fill:"transparent",closed:false,width:geometry.parent.penWidth}]
        }
    }
    // Plan renders its geometry through a multisampled texture on RHI.
    ShaderEffectSource {
        anchors.fill: parent
        visible: GraphicsInfo.api !== GraphicsInfo.Software
        sourceItem: geometry
        hideSource: visible
        samples: Theme.annotation.SAMPLES
    }
}''', QUrl())
        cover = component.create()
        self.assertIsNotNone(cover, component.errors())
        cover.setParent(self.plan)
        cover.setParentItem(self.plan)
        for width in (1.5,):
            cover.setProperty('penWidth', width)
            QTest.qWait(30)
            actual = grab_item(cover)
            dpr = actual.devicePixelRatio()
            expected = QImage(actual.size(), QImage.Format_ARGB32_Premultiplied)
            expected.setDevicePixelRatio(dpr)
            expected.fill(QColor('white'))
            painter = QPainter(expected)
            painter.setRenderHint(QPainter.Antialiasing)
            halo = QPen(QColor(0, 0, 0, round(255*Annotation.HALO_ALPHA)), width+Annotation.HALO_EXTRA)
            halo.setCosmetic(True)
            painter.setPen(halo)
            painter.drawLine(QPointF(50, 100), QPointF(450, 100))
            pen = QPen(QColor('red'), width)
            pen.setCosmetic(True)
            painter.setPen(pen)
            painter.drawLine(QPointF(50, 100), QPointF(450, 100))
            painter.end()

            def coverage(image, dpr=dpr):
                return sum(1-image.pixelColor(round(200*dpr), y).greenF()
                           for y in range(round(90*dpr), round(110*dpr)))

            self.assertAlmostEqual(coverage(actual), coverage(expected), delta=.15,
                                   msg=f'pen {width}, DPR {dpr}')
        self.assertFalse(self.warnings, self.warnings)
        cover.deleteLater()
