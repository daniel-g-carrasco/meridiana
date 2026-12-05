"""The ordinary settings workflow, exclusively offscreen and in a temporary profile."""
import tempfile
import unittest
from importlib.util import find_spec
from pathlib import Path
import os

import _setup  # noqa: F401  isolate test profiles

from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QUrl
from PySide6.QtQml import QQmlEngine, QQmlComponent
from PySide6.QtQuick import QQuickWindow
from PySide6.QtTest import QTest
from shiboken6 import delete
from meridiana.app.platform import config
from meridiana.gui.backend.settings import SettingsBackend
from meridiana.gui.backend import settings_schema


class McpSettingsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def test_choice_persistence_and_warning(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "config.json"
            cfg = config.Config()
            backend = SettingsBackend(cfg, path)
            try:
                self.assertEqual(set(settings_schema.choices(cfg)["mcp_reserved_policy"]), {"ask", "block", "allow"})
                self.assertTrue(backend.setValue("mcp_reserved_policy", "allow"))
                backend.flushPending()
                self.assertEqual(config.load(path).mcp_reserved_policy, "allow")
                row = next(f for f in settings_schema.fields_for("privacy", cfg) if f["key"] == "mcp_reserved_policy")
                self.assertIn("cloud", row["description"])
                self.assertRegex(row["description"].lower(), r"registr|logged")
            finally:
                backend.close()

    def test_warning_wraps_in_narrow_large_text(self):
        from meridiana.gui.backend.controls import install_controls
        cfg = config.Config(mcp_reserved_policy="allow", text_size="large")
        backend = SettingsBackend(cfg)
        engine = QQmlEngine()
        tokens = install_controls(engine)
        tokens.configure({"textSize": "large"})
        engine.rootContext().setContextProperty("settings", backend)
        component = QQmlComponent(engine)
        component.setData(b'''import QtQuick
import Meridiana.Settings
Item {
 width: 300; height: 400
 SettingField {
  id: row; objectName: "mcpRow"; width: parent.width
  backend: settings; section: "privacy"; values: settings.values
  field: settings.allFields.privacy.find(f => f.key === "mcp_reserved_policy")
 }
}''', QUrl())
        self.assertFalse(component.isError(), [e.toString() for e in component.errors()])
        root = component.create()
        window = QQuickWindow()
        try:
            self.assertIsNotNone(root, [e.toString() for e in component.errors()])
            root.setParentItem(window.contentItem())
            window.resize(300, 400)
            window.show()
            self.assertTrue(QTest.qWaitForWindowExposed(window))
            row = root.findChild(type(root), "mcpRow")
            self.assertIsNotNone(row)
            self.assertGreater(row.height(), 100)
            self.assertLessEqual(row.height(), 400)
            output = os.environ.get("MERIDIANA_MCP_CAPTURE")
            if output:
                self.assertTrue(_setup.wait_for(lambda: not window.grabWindow().isNull(), 1000))
                image = window.grabWindow()
                self.assertFalse(image.isNull())
                self.assertTrue(image.save(output))
        finally:
            backend.close()
            window.close()
            if root:
                delete(root)
            delete(window)
            delete(engine)

    @unittest.skipIf(os.name == "nt" and find_spec("win32file") is None, "MCP Windows extra is not installed")
    def test_worker_reads_the_same_profile_file_as_gui(self):
        from meridiana.app.mcp.policy import Policy
        with tempfile.TemporaryDirectory() as directory:
            profile = Path(directory)
            path = profile / "quick-profile" / "config" / "config.json"
            path.parent.mkdir(parents=True)
            backend = SettingsBackend(config.Config(), path)
            try:
                self.assertTrue(backend.setValue("mcp_reserved_policy", "block"))
                self.assertEqual(Policy(profile, None).state()[0], "block")
            finally:
                backend.close()
