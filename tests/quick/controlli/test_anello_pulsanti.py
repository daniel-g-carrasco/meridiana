"""R731, sketch S1 in the small buttons of the panels and of the cells (Daniel 22/11/2026: «da fare bene esteticamente,
gestito bene anche considerando contesto, scheda, spazi in cui si trova»): a button of its sign only whose job is in
progress (`busyTip`) wears the job's ring round its sign, M.BusyRing, the same component as the bar of the commands.
The ring is the sign and its air, never more than the button, centred on the sign; nothing moves; the sign is greyed,
the tooltip says the job, a click does not start it again; light and dark.

    python -m unittest quick.controlli.test_anello_pulsanti
"""
import unittest

import _setup
from PySide6.QtCore import QPoint, QUrl, Qt
from PySide6.QtGui import QColor
from PySide6.QtQml import QQmlComponent, QQmlEngine
from PySide6.QtQuick import QQuickItem, QQuickWindow
from PySide6.QtTest import QTest
from shiboken6 import delete

from meridiana.gui.backend.controls import install_controls
from meridiana.gui.capture import grab

setUpModule = _setup.keep_global_state

# the sizes the small buttons have in the panels and the cells: the theme's control, the inverter card's menu (27),
# the plan's view buttons (compact), a cell's smaller one
SIZES = ('Theme.size.CONTROL', '27', 'M.ControlMetrics.viewButton', '20')


def differs(before, after, x0, x1, height):
    """Whether two grabs differ between the logical x0 and x1, over `height`."""
    ratio = after.devicePixelRatio()
    return any(before.pixelColor(x, y) != after.pixelColor(x, y)
               for x in range(round(x0 * ratio), round(x1 * ratio)) for y in range(round(height * ratio)))


class RingInSmallButtons(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = _setup.qt_or_skip()

    def scene(self, side, dark):
        engine = QQmlEngine()
        theme = install_controls(engine, dict(theme='dark' if dark else 'light', reducedMotion=True))
        component = QQmlComponent(engine)
        component.setData(('import QtQuick\nimport Meridiana.Theme\nimport Meridiana.Controls as M\n'
                           'Row { property int clicks: 0; property alias busyTip: b.busyTip\n'
                           f'  M.Button {{ id: b; objectName: "small"; flat: true; padding: 0; iconName: "trash"; width: {side}; height: width\n'
                           '    tip: "Delete"; onClicked: parent.clicks++ }\n'
                           '  M.Button { objectName: "beside"; flat: true; padding: 0; iconName: "plus"; width: 24; height: 24 } }').encode(), QUrl())
        self.assertFalse(component.isError(), '\n'.join(e.toString() for e in component.errors()))
        root = component.create()
        root.setParent(engine)
        window = QQuickWindow()
        window.setColor(QColor(theme.colors['panel']))
        window.resize(120, 60)
        root.setParentItem(window.contentItem())
        window.show()
        self.assertTrue(QTest.qWaitForWindowExposed(window))
        self.addCleanup(lambda: (window.close(), delete(root), delete(window), delete(engine)))
        return root, window, theme

    def test_the_ring_stands_round_the_sign_inside_the_button_and_moves_nothing(self):
        for dark in (False, True):
            for side in SIZES:
                with self.subTest(dark=dark, side=side):
                    root, window, theme = self.scene(side, dark)
                    button = root.findChild(QQuickItem, 'small')
                    beside = root.findChild(QQuickItem, 'beside')
                    place = (button.width(), button.height(), beside.x())
                    self.assertIsNone(root.findChild(QQuickItem, 'buttonRing'), 'no ring made while no job runs')
                    idle = grab(window)
                    root.setProperty('busyTip', 'Changing the optimizers')
                    _setup.wait_until(self.app, lambda root=root: root.findChild(QQuickItem, "buttonRing") is not None, 2)
                    ring = root.findChild(QQuickItem, 'buttonRing')
                    self.assertIsNotNone(ring)
                    self.assertTrue(button.property('ringed'))
                    self.assertEqual((button.width(), button.height(), beside.x()), place, 'nothing moves')
                    corner = ring.mapToItem(button, 0, 0)
                    self.assertGreaterEqual(min(corner.x(), corner.y()), 0)
                    self.assertLessEqual(corner.x() + ring.width(), button.width())
                    self.assertLessEqual(corner.y() + ring.height(), button.height())
                    self.assertAlmostEqual(corner.x() + ring.width() / 2, button.width() / 2, delta=0.5)
                    self.assertGreater(ring.width(), 16, 'round the sign of 16, with its air')
                    self.assertEqual(button.property('shownTip'), 'Changing the optimizers')
                    # the ring is drawn: the pixels round the sign change, those of the button beside do not
                    busy = grab(window)
                    self.assertTrue(differs(idle, busy, 0, button.width(), button.height()))
                    self.assertFalse(differs(idle, busy, beside.x(), beside.x() + beside.width(), button.height()))
                    # a click does not start the job again
                    QTest.mouseClick(window, Qt.MouseButton.LeftButton, pos=QPoint(round(button.width() / 2),
                                                                                    round(button.height() / 2)))
                    self.assertEqual(root.property('clicks'), 0)
                    root.setProperty('busyTip', '')
                    _setup.wait_until(self.app, lambda button=button: not button.property("busy"), 2)
                    QTest.mouseClick(window, Qt.MouseButton.LeftButton, pos=QPoint(round(button.width() / 2),
                                                                                    round(button.height() / 2)))
                    self.assertEqual(root.property('clicks'), 1)
                    self.doCleanups()

    def test_a_button_with_words_keeps_its_words(self):
        root, _window, _theme = self.scene('Theme.size.CONTROL', False)
        button = root.findChild(QQuickItem, 'small')
        button.setProperty('text', 'Optimizers…')
        root.setProperty('busyTip', 'Changing the optimizers')
        self.app.processEvents()
        self.assertFalse(button.property('ringed'), 'the ring is for a button of its sign only')
        self.assertIsNone(root.findChild(QQuickItem, 'buttonRing'))


if __name__ == '__main__':
    unittest.main()
