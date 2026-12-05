"""A real File dialog and overlapping modals in two offscreen owners."""

import tempfile
import unittest
from pathlib import Path

import _setup
from PySide6.QtCore import QMetaObject, QObject, QPoint, Qt
from PySide6.QtGui import QColor
from PySide6.QtQml import QQmlApplicationEngine
from PySide6.QtQuick import QQuickWindow
from PySide6.QtTest import QTest
from shiboken6 import delete

from meridiana.core.model.model import Project
from meridiana.gui.application import QuickWindow, create_app
from meridiana.gui.backend.controls import install_controls
from meridiana.gui.backend.window_frame import veiled
from meridiana.gui.capture import grab

setUpModule = _setup.keep_global_state


class FileDialogReveal(unittest.TestCase):
    def test_shortcuts_from_the_menu_has_focus_and_fades_with_its_veil(self):
        app = _setup.qt_or_skip()
        create_app()
        folder = self.enterContext(tempfile.TemporaryDirectory(ignore_cleanup_errors=True))
        host = QuickWindow(Project(), Path(folder), real_views=True, theme={'theme': 'light', 'reducedMotion': False})
        self.addCleanup(app.processEvents)
        self.addCleanup(host.close)
        window = host.window
        window.resize(860, 580)
        window.show()
        self.assertTrue(QTest.qWaitForWindowExposed(window))
        dialog = window.findChild(QObject, 'fileDialogOverlay')
        self.assertIsNotNone(dialog)

        def open_shortcuts():
            self.assertTrue(host.shell.trigger('shortcuts'))
            self.assertEqual(dialog.property('kind'), 'shortcuts')
            self.assertTrue(dialog.property('opened'))
            self.assertTrue(dialog.property('modal'))
            self.assertEqual(window.activeFocusItem().objectName(), 'dialogAccept')
            self.assertEqual(dialog.property('opacity'), 0)
            self.assertIsNone(host.theme.veil_colour(window))

        open_shortcuts()
        QTest.keyClick(window, Qt.Key.Key_Escape)
        self.assertFalse(dialog.property('visible'))
        self.assertIsNone(host.theme.veil_colour(window))

        samples = []

        def sample():
            if dialog.property('visible'):
                shade = host.theme.veil_colour(window)
                samples.append((dialog.property('opacity'), shade.alphaF() if shade is not None else 0))

        window.frameSwapped.connect(sample, Qt.ConnectionType.QueuedConnection)
        try:
            open_shortcuts()
            self.assertTrue(_setup.wait_for(lambda: samples and samples[-1][0] == 1))
        finally:
            window.frameSwapped.disconnect(sample)
        self.assertTrue(any(0 < progress < 1 for progress, _ in samples), samples)
        full = QColor(host.theme.colors['press']).alphaF()
        for progress, alpha in samples:
            self.assertAlmostEqual(alpha, full * progress, delta=0.005)
        QTest.keyClick(window, Qt.Key.Key_Escape)
        self.assertIsNone(host.theme.veil_colour(window))

        interrupted = []

        def reduce_in_motion():
            progress = dialog.property('opacity')
            if not interrupted and 0 < progress < 1:
                interrupted.append(progress)
                host.theme.configure({'reducedMotion': True})

        dialog.opacityChanged.connect(reduce_in_motion, Qt.ConnectionType.QueuedConnection)
        try:
            open_shortcuts()
            self.assertTrue(_setup.wait_for(lambda: bool(interrupted)))
        finally:
            dialog.opacityChanged.disconnect(reduce_in_motion)
        self.assertEqual(dialog.property('opacity'), 1)
        self.assertAlmostEqual(host.theme.veil_colour(window).alphaF(), full, delta=0.005)
        QTest.keyClick(window, Qt.Key.Key_Escape)
        self.assertIsNone(host.theme.veil_colour(window))


class ModalOwners(unittest.TestCase):
    def test_stacked_modals_draw_one_veil_and_only_on_their_owner(self):
        _setup.qt_or_skip()
        engine = QQmlApplicationEngine()
        theme = install_controls(engine, {'theme': 'light', 'reducedMotion': False})
        self.addCleanup(delete, engine)
        engine.loadData(b'''import QtQuick
import Meridiana.Controls as M
import Meridiana.Theme
Window {
    width: 420; height: 310; visible: true; color: Theme.colors.window
    property int presses: 0
    M.Button { x: 20; y: 25; width: 80; text: "Behind"; onClicked: presses++ }
    M.Dialog { objectName: "first"; title: "First"; implicitWidth: 180
        M.Label { text: "A dialog" }
    }
    M.Popup { objectName: "second"; modal: true; focus: true; centered: true; width: 140; height: 85 }
    Window {
        objectName: "otherOwner"
        width: 380; height: 290; visible: true; color: Theme.colors.window
        M.Dialog { objectName: "otherDialog"; title: "Other"; implicitWidth: 180
            M.Label { text: "Another dialog" }
        }
    }
}''')
        self.assertTrue(engine.rootObjects())
        window = engine.rootObjects()[0]
        other = window.findChild(QQuickWindow, 'otherOwner')
        self.assertIsNotNone(other)
        first = window.findChild(QObject, 'first')
        second = window.findChild(QObject, 'second')
        other_dialog = other.findChild(QObject, 'otherDialog')
        for owner in (window, other):
            self.assertTrue(QTest.qWaitForWindowExposed(owner))

        def pixel(owner):
            image = grab(owner)
            scaled = round(10 * image.devicePixelRatio())
            return image.pixelColor(scaled, scaled)

        base, other_base = pixel(window), pixel(other)
        self.assertTrue(QMetaObject.invokeMethod(first, 'open'))
        self.assertEqual(first.property('opacity'), 0)
        self.assertEqual(pixel(window), base)
        QTest.mouseClick(window, Qt.MouseButton.LeftButton, pos=QPoint(48, 40))
        self.assertEqual(window.property('presses'), 0)
        theme.configure({'reducedMotion': True})
        self.assertEqual(first.property('opacity'), 1)
        once = pixel(window)
        self.assertNotEqual(once, base)
        expected = veiled(base, QColor(theme.colors['press']))
        for observed, wanted in zip(once.getRgb()[:3], expected.getRgb()[:3], strict=True):
            self.assertAlmostEqual(observed, wanted, delta=1)
        self.assertEqual(pixel(other), other_base)
        self.assertTrue(QMetaObject.invokeMethod(second, 'open'))
        self.assertEqual(second.property('opacity'), 1)
        self.assertEqual(pixel(window), once)
        self.assertTrue(QMetaObject.invokeMethod(other_dialog, 'open'))
        self.assertNotEqual(pixel(other), other_base)
        self.assertEqual(pixel(window), once)
        self.assertTrue(QMetaObject.invokeMethod(first, 'close'))
        self.assertEqual(pixel(window), once)
        delete(second)
        self.assertIsNone(theme.veil_colour(window))
        self.assertEqual(pixel(window), base)
        self.assertIsNotNone(theme.veil_colour(other))
        delete(other)
        self.assertIsNone(theme.veil_colour(other))
        self.assertEqual(pixel(window), base)
