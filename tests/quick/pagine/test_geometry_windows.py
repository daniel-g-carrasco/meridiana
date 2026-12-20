"""Geometry dialogs in the real workbench, including the screen and input constraints."""
import tempfile
import unittest
from pathlib import Path

import _setup
from PySide6.QtCore import QPointF, Qt
from PySide6.QtTest import QTest

from meridiana.core.model import model
from meridiana.data import catalog
from meridiana.gui.application import QuickWindow, create_app
from meridiana.gui.backend.dialogs_preview import DialogPreview
from quick.gestures import pump, wait_for


setUpModule = _setup.keep_global_state


class GeometryWindowsTest(unittest.TestCase):
    def test_layout_height_hover_and_group_option(self):
        create_app()
        with tempfile.TemporaryDirectory() as temporary:
            host = QuickWindow(model.Project(), Path(temporary), real_views=True)
            try:
                win = host.window
                _setup.show_fixture(win, (1260, 960))
                part = host.parts.controllers["filePart"]
                backend = part.dialogs

                def visible_item(name):
                    pending = [win.contentItem()]
                    while pending:
                        node = pending.pop()
                        if node.isVisible() and node.objectName() == name:
                            return node
                        pending.extend(node.childItems())
                    raise AssertionError(name)

                for kind in ("template", "canopy", "fixed-rack"):
                    with self.subTest(kind=kind):
                        part.openDialog(kind)
                        pump(180)
                        form = visible_item("dialogFormColumn")
                        preview = visible_item("dialogPreviewColumn")
                        view = visible_item("dialogView")
                        self.assertGreaterEqual(preview.x(), form.x() + form.width())
                        self.assertLessEqual(view.property("contentHeight"), view.height() + 1)
                        if kind == "fixed-rack":
                            pitch = visible_item("dialog_pitch")
                            self.assertFalse(pitch.isEnabled())
                            backend.setValue("repeats", 2)
                            self.assertTrue(pitch.isEnabled())
                            backend.setValue("repeats", 1)
                            self.assertFalse(pitch.isEnabled())
                            clearance = visible_item("dialog_clearance")
                            at = clearance.mapToScene(QPointF(clearance.width() / 2, clearance.height() / 2))
                            QTest.mouseMove(win, at.toPoint())
                            drawing = next(d for d in win.findChildren(DialogPreview) if d.isVisible())
                            wait_for(lambda drawing=drawing: "clearance" in drawing.highlight, seconds=2)
                            for name, key in (("columns", "1"), ("stack", "2"), ("tilt", "high")):
                                field = visible_item("dialog_" + name)
                                QTest.mouseMove(win, field.mapToScene(QPointF(field.width()/2, field.height()/2)).toPoint())
                                wait_for(lambda key=key, drawing=drawing: any(p["lit"] and p["key"] == key for p in drawing.pills), seconds=2)
                            backend.setValue("stack", 7)
                            self.assertEqual(len(backend.state["moduleFaces"]), 21)
                            choose = visible_item("previewChooseModule")
                            QTest.mouseClick(win, Qt.LeftButton, Qt.NoModifier, choose.mapToScene(
                                QPointF(choose.width() / 2, choose.height() / 2)).toPoint())
                            wait_for(lambda: part.catalogVisible, seconds=3)
                            self.assertFalse(view.isVisible())
                            # Drive the catalogue's normal choice signal with a known product.
                            record = dict(model.GENERIC_MODULES["generic-450"], id="test-panel",
                                          manufacturer="Test", model="Compact", length=1.8, width=1.0,
                                          pmax=400)
                            before = list(backend.state["ring"])
                            part.catalog.chosen.emit("modules", record)
                            self.assertFalse(part.catalogVisible)
                            self.assertTrue(part.dialogVisible)
                            wait_for(view.isVisible, seconds=3)
                            self.assertEqual(backend.state["module"], "test-panel")
                            self.assertNotEqual(before, backend.state["ring"])
                            self.assertTrue(backend.accept())
                            host.plan.click(10, 12, 0)
                            project = backend.session.project
                            rack, = project.subfields
                            self.assertEqual((rack.module, len(rack.rows)), ("test-panel", 1))
                            self.assertEqual(project.modules[rack.module], catalog.for_project(record))
                            original = rack.hand_rows()[0]
                            part.edit_rack(rack.id)
                            self.assertEqual(backend.state["module"], "test-panel")
                            self.assertTrue(backend.editMeasure("clearance", "2 m"))
                            self.assertTrue(backend.accept())
                            saved = model.Project.from_json(project.to_json())
                            edited, = saved.subfields
                            self.assertEqual(edited.id, rack.id)
                            self.assertEqual(edited.hand_rows()[0], original)
                            self.assertEqual(edited.layout_params().stand_off, 2)
                            backend.session.undo.undo()
                            self.assertEqual(backend.session.project.subfields[0].layout_params().stand_off, 0.9)
                        backend.cancel()
                        pump(60)
                _setup.fixed_viewport(win, 900, 410)
                part.openDialog("fixed-rack")
                pump(150)
                view = visible_item("dialogView")
                self.assertGreater(view.property("contentHeight"), view.height())
                self.assertGreater(visible_item("dialogPreviewColumn").x(), visible_item("dialogFormColumn").x())
            finally:
                host.close()
