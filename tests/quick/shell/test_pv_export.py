"""File menu, confirmation, picker and worker on the normal Quick window."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from PySide6.QtCore import QMetaObject, QObject, QUrl

import _setup
from meridiana.gui.application import QuickWindow, create_app
from meridiana.core.model import fixed_tables, model
from quick.gestures import pump, wait_for


class PvExportWindow(unittest.TestCase):
    def test_menu_cancel_then_export_the_active_variant(self):
        _setup.qt_or_skip()
        _setup.use_qt_file_dialogs(self)
        create_app()
        with TemporaryDirectory(ignore_cleanup_errors=True) as folder:
            folder = Path(folder)
            project = model.Project(name="PV field")
            project.add_variant("Candidate")
            fixed_tables.put(project, fixed_tables.Spec(repeats=1), (0, 0), "generic-450")
            source = folder / "source.mer"
            project.save(source)
            original = source.read_bytes()
            project, notice = model.Project.load(source)
            self.assertIsNone(notice)
            host = QuickWindow(project, folder / "cache", theme={"theme": "light"}, real_views=True, path=source)
            self.addCleanup(host.close)
            host.window.show()
            menu = next(menu for menu in host.shell.menus if menu["id"] == "file")
            self.assertIn("export_pv_variant", [command["id"] for command in menu["commands"] if command["enabled"]])
            confirmation = host.window.findChild(QObject, "pvExportConfirmation")
            picker = host.window.findChild(QObject, "pvExportPicker")
            self.assertTrue(host.shell.trigger("export_pv_variant"))
            wait_for(lambda: confirmation.property("opened"))
            QMetaObject.invokeMethod(confirmation, "reject")
            self.assertFalse(picker.property("visible"))
            self.assertFalse((host.paths.data / "pv-export-identities").exists())

            self.assertTrue(host.shell.trigger("export_pv_variant"))
            wait_for(lambda: confirmation.property("opened"))
            self.assertTrue(picker.setProperty("currentFolder", QUrl.fromLocalFile(str(folder))))
            QMetaObject.invokeMethod(confirmation, "accept")
            wait_for(lambda: picker.property("visible"))
            QMetaObject.invokeMethod(picker, "reject")
            self.assertFalse((host.paths.data / "pv-export-identities").exists())

            def choose(target):
                self.assertTrue(host.shell.trigger("export_pv_variant"))
                wait_for(lambda: confirmation.property("opened"))
                self.assertTrue(picker.setProperty("currentFolder", QUrl.fromLocalFile(str(folder))))
                QMetaObject.invokeMethod(confirmation, "accept")
                wait_for(lambda: picker.property("visible"))
                # Supply the platform picker's result to the actual QML acceptance handler.
                self.assertTrue(picker.setProperty("selectedFile", QUrl.fromLocalFile(str(target))))
                self.assertEqual(picker.property("selectedFile"), QUrl.fromLocalFile(str(target)))
                QMetaObject.invokeMethod(picker, "accepted")
                QMetaObject.invokeMethod(picker, "close")

            target = folder / "field.json"
            choose(target)
            actions = host.engine.rootContext().contextProperty("filesActions")
            self.assertTrue(actions.busy)
            host.work.center.cancel(actions.job.handle)
            wait_for(lambda: not actions.busy)
            pump()
            self.assertFalse(target.exists())

            choose(target)
            wait_for(target.exists, seconds=30)
            exported = json.loads(target.read_text(encoding="utf-8"))
            self.assertEqual(exported["label"], "PV field / Candidate")
            self.assertEqual(exported["projectId"], project.bim_id)
            self.assertEqual(len(exported["modules"]), 6)
            self.assertEqual(source.read_bytes(), original)
            wait_for(lambda: str(target) in host.shell.notice)
            host.close()
