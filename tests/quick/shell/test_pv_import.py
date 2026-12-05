"""The actual File menu, preview and copy confirmation in Qt Quick."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from PySide6.QtCore import QCoreApplication, QMetaObject, QObject, QSizeF, Qt, QUrl

import _setup
from meridiana.app.exchange import pv_export
from meridiana.core.model import fixed_tables, model
from meridiana.data import pv_json
from meridiana.gui.application import QuickWindow, create_app
from quick.gestures import click, item, point, pump, wait_for


class PvImportWindow(unittest.TestCase):
    def test_file_menu_conflict_then_copy(self):
        app = _setup.qt_or_skip()
        create_app()
        # We supply the result to the Qt picker below, without interacting with an OS dialog thread.
        attribute = Qt.ApplicationAttribute.AA_DontUseNativeDialogs
        self.addCleanup(QCoreApplication.setAttribute, attribute, QCoreApplication.testAttribute(attribute))
        QCoreApplication.setAttribute(attribute, True)
        with TemporaryDirectory(ignore_cleanup_errors=True) as folder:
            folder = Path(folder)
            project = model.Project(name="PV field")
            sid = fixed_tables.put(project, fixed_tables.Spec(repeats=1), (0, 0), "generic-450")
            project.energy = {"inverters": [{"count": 1, "record": {
                "manufacturer": "Demo", "model": "A", "ac_power_nominal_w": 3000, "mppt_count": 2}}],
                "strings": {"runs": [{"inverter": 1, "mppt": 1, "modules": [f"{sid}/r1:0", f"{sid}/r1:0:1"]}]}}
            source, exchange = folder / "field.mer", folder / "proposal.json"
            project.save(source)
            original = source.read_bytes()
            project, _ = model.Project.load(source)
            host = QuickWindow(project, folder / "cache", theme={"theme": "light"}, real_views=True, path=source)
            self.addCleanup(host.close)
            win = host.window
            win.resize(1180, 700)
            win.show()
            registry = host.paths.data / "pv-export-identities"
            pv_export.export_project(project, exchange, registry)
            proposal = pv_json.loads(exchange.read_bytes())
            string = next(iter(proposal["strings"].values()))
            other = next(key for key in proposal["mppts"] if key != string["mppt"])
            picker = item(win, "pvImportPicker")
            preview = item(win, "pvImportPreview")
            save = item(win, "pvImportSavePicker")
            actions = host.engine.rootContext().contextProperty("filesActions")

            def choose(dialog, path):
                self.assertTrue(dialog.setProperty("selectedFile", QUrl.fromLocalFile(str(path))))
                QMetaObject.invokeMethod(dialog, "accepted")
                QMetaObject.invokeMethod(dialog, "close")
                wait_for(lambda: not dialog.property("visible"))

            def review(mppt):
                string["mppt"] = mppt
                exchange.write_text(pv_json.dumps(proposal), encoding="utf-8")
                win.setProperty("menuOpen", True)
                pump(220)
                click(app, win, point(item(win, "mainMenu_0")))
                wait_for(lambda: item(win, "mainMenu_0").property("menuOpened"))
                pump(160)
                click(app, win, point(item(win, "mainMenuCommand_import_pv_connections")))
                wait_for(lambda: picker.property("visible"))
                choose(picker, exchange)
                wait_for(lambda: preview.property("opened"))

            review("missing")
            self.assertIn("missing", actions.pvImportPreview)
            self.assertFalse(actions.pvImportCanSave)
            QMetaObject.invokeMethod(preview, "reject")
            wait_for(lambda: not preview.property("visible"))

            character = item(win, "assistantCharacter")
            assistant = item(win, "assistantLayer")
            home = tuple(assistant.property(axis) for axis in ("avatarX", "avatarY"))
            native_before = deepcopy(project.to_json())
            for window_width, dialog_width in ((800, 475), (1280, 740)):
                win.resize(window_width, 854)
                pump(250)
                review(other)
                self.assertTrue(actions.pvImportCanSave)
                preview.setProperty("chosen", QSizeF(dialog_width, preview.property("height")))
                pump(250)
                self.assertEqual(preview.property("width"), dialog_width)
                cancel = preview.findChild(QObject, "dialogReject")
                self.assertTrue(cancel.isVisible() and cancel.isEnabled())
                self.assertEqual(cancel.property("text"), actions.labels["cancel"])
                at = assistant.mapFromScene(point(cancel))
                assistant.setProperty("avatarX", at.x() - character.width() / 2)
                assistant.setProperty("avatarY", at.y() - character.height() / 2)
                pump(250)
                self.assertTrue(character.isVisible())
                self.assertTrue(character.contains(character.mapFromScene(point(cancel))))
                click(app, win, point(cancel))
                pump(400)
                self.assertFalse(preview.property("visible"), f"Cancel at preview width {dialog_width}")
                self.assertFalse(actions.pvImportCanSave)
                self.assertFalse(save.property("visible"))
                self.assertEqual(project.to_json(), native_before)
                self.assertEqual(source.read_bytes(), original)
                self.assertEqual(list(folder.glob("*.mer")), [source])
            for axis, value in zip(("avatarX", "avatarY"), home, strict=True):
                assistant.setProperty(axis, value)

            review(other)
            self.assertTrue(actions.pvImportCanSave)
            self.assertIn("MPPT 1", actions.pvImportPreview)
            self.assertIn("MPPT 2", actions.pvImportPreview)
            button = preview.findChild(QObject, "dialogAccept")
            pump(250)  # Let the file picker's modal transition release pointer input.
            click(app, win, point(button))
            wait_for(lambda: save.property("visible"))
            copy = folder / "field_R01.mer"
            choose(save, copy)
            wait_for(copy.exists)
            reopened, _ = model.Project.load(copy)
            self.assertEqual(reopened.energy["strings"]["runs"][0]["mppt"], 2)
            self.assertEqual(project.energy["strings"]["runs"][0]["mppt"], 1)
            self.assertEqual(source.read_bytes(), original)
            host.close()
