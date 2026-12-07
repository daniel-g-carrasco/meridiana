"""The storage dialog uses one scrollbar and the frame's own content margins."""
import tempfile
import unittest
from pathlib import Path

import _setup
from PySide6.QtCore import QObject, QPointF, Qt
from PySide6.QtTest import QTest

from _fixtures import capannone
from meridiana.gui.application import QuickWindow, create_app
from quick.gestures import item, point, pump, wait_for, wheel

setUpModule = _setup.keep_global_state


class StorageMargins(unittest.TestCase):
    def test_storage_dialog_keeps_symmetric_margins_with_and_without_scroll(self):
        app = create_app()
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
            host = QuickWindow(capannone(), Path(folder), real_views=True, theme={'reducedMotion': True})
            host.bridge.configure_background(enabled=False)
            host.keep_on_screen = lambda: None
            win = host.window
            try:
                win.show()
                win.resize(1350, 850)
                win.setProperty('viewMode', 'plan')
                host.shell.trigger('phase_plant')
                wait_for(lambda: win.findNamed('plant-inspector') is not None, 5)
                inspector = win.findNamed('plant-inspector')
                self.assertIsNone(inspector.findChild(QObject, 'plant-storage-dialog'))
                host.shell.trigger('battery_catalog')
                wait_for(lambda: inspector.findChild(QObject, 'plant-storage-dialog') is not None, 3)
                dialog = inspector.findChild(QObject, 'plant-storage-dialog')
                wait_for(lambda: dialog.property('opened'), 3)
                form = item(win, 'plant-storage-form')
                wait_for(lambda: form.width() > 0 and form.height() > 0 and form.property('contentHeight') > 0, 3)
                body = dialog.property('contentItem')
                scroll = item(body, 'dialogView')
                bar = next(child for child in form.childItems() if child.property('inMargin') is not None)
                flick = next(child for child in form.childItems() if child.property('contentHeight') is not None)

                def assert_margins():
                    column = next(child for child in flick.property('contentItem').childItems()
                                 if child.property('spacing') is not None)
                    fields = next(child for child in column.childItems() if child.property('spacing') is not None)
                    left = fields.mapToItem(form, QPointF()).x()
                    right = form.width() - fields.mapToItem(form, QPointF(fields.width(), 0)).x()
                    self.assertAlmostEqual(left, right, delta=.01)
                    self.assertAlmostEqual(fields.width(), form.width(), delta=.01)
                    self.assertFalse(bar.property('visible'))

                wait_for(lambda: scroll.property('contentHeight') <= scroll.height(), 3)
                assert_margins()
                win.resize(1350, 560)
                wait_for(lambda: scroll.property('contentHeight') > scroll.height(), 3)
                assert_margins()
                wheel(app, win, point(body), notches=3)
                wait_for(lambda: scroll.property('contentY') > 0, 3)
                self.assertEqual(form.property('contentY'), 0)
                before = host.bridge.session.snapshot()
                original = form.property('units')
                form.setProperty('units', original + 1)
                QTest.keyClick(win, Qt.Key.Key_Escape)
                wait_for(lambda: not dialog.property('opened'), 3)
                self.assertEqual(host.bridge.session.snapshot(), before)
                host.shell.trigger('battery_catalog')
                wait_for(lambda: dialog.property('opened'), 3)
                self.assertEqual(form.property('units'), original)
            finally:
                host.close()
                pump(100)
