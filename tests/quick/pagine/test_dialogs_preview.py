"""The native Quick preview keeps the geometry, the projection and the clickable measures of the Widgets' preview
(recorded on 10/11/2026, quick/aiuti/riferimenti.py)."""
import unittest
from math import dist

from PySide6.QtGui import QImage, QPainter
import _setup
from meridiana.app.session import ProjectSession
from meridiana.core.model import fixed_tables
from meridiana.gui.backend.dialogs import DialogsBackend
from meridiana.gui.backend.dialogs_preview import DialogPreview
from meridiana.gui.style import design
from quick.aiuti import riferimenti

setUpModule = _setup.keep_global_state


class DialogPreviewTest(unittest.TestCase):
    def test_widgets_geometry_projection_and_pills_match_and_measure_edits(self):
        _setup.qt_or_skip()
        backend = DialogsBackend(ProjectSession())
        self.addCleanup(backend.close)
        preview = DialogPreview()
        preview.setWidth(400)
        preview.setHeight(300)
        preview.backend = backend
        for kind in ('template', 'canopy'):
            with self.subTest(kind=kind):
                backend.open(kind)
                # The recorded 400 x 300 preview had a 257 px drawing area. Reserve that same
                # area above the actual font's wrapped hint and compare every projected point.
                preview.setHeight(257 + preview.hint_rect().height() + design.Space.S)
                riferimenti.check(self, {'faces': preview.faces, 'guides': preview.guides, 'pills': preview._pills,
                                         'view': (preview.azimuth, preview.elevation),
                                         'projected': [(q.x(), q.y()) for q in map(preview.project, preview._all_points())]})
                for q in map(preview.project, preview._all_points()):
                    self.assertTrue(0 <= q.x() <= preview.width() and 0 <= q.y() < preview.hint_rect().top(), (q.x(), q.y()))
                backend.highlightField('bay_width' if kind == 'canopy' else 'width')
                self.assertEqual({1, 3}, preview.highlight)
                backend.highlightField('')
                self.assertFalse(preview.highlight)
                image = QImage(400, 300, QImage.Format.Format_ARGB32_Premultiplied)
                painter = QPainter(image)
                preview.paint(painter)
                painter.end()
                self.assertTrue(preview._rects)
                for key, rect in preview._rects.items():
                    self.assertEqual(key, preview.key_at(rect.center()))
                before = backend.state['ring']
                self.assertTrue(backend.editMeasure('1', '24 m'))
                self.assertNotEqual(before, backend.state['ring'])


    def test_one_rack_from_five_to_twenty_rows_and_edit_both_heights(self):
        _setup.qt_or_skip()
        backend = DialogsBackend(ProjectSession())
        self.addCleanup(backend.close)
        preview = DialogPreview()
        preview.setWidth(440)
        preview.setHeight(360)
        preview.backend = backend
        backend.open("fixed-rack")
        self.assertEqual(backend.state["repeats"], 1)
        self.assertIn("repeats", {f["key"] for f in backend.fields})
        self.assertFalse(backend.state["multipleRacks"])
        for key, value in (("tilt", 33), ("clearance", 1.15), ("columns", 5)):
            backend.setValue(key, value)
        for rows in (5, 6, 7, 12, 20):
            backend.setValue("stack", rows)
            self.assertTrue(backend.state["valid"], backend.status)
            self.assertEqual(sum(f.kind == "module" for f in preview.faces), rows * 5)
        for key, height in (("clearance", "1.5 m"), ("high", "5 m")):
            pill = preview.pill(key)
            self.assertTrue(pill.editable)
            self.assertTrue(backend.editMeasure(key, height))
        self.assertAlmostEqual(preview.pill("high").value, 5)
        self.assertAlmostEqual(preview.pill("clearance").value, 1.5)
        ring = backend.state["ring"]
        self.assertAlmostEqual(dist(ring[0], ring[1]), 11.47)
        self.assertFalse(preview.pill(1).editable)
        self.assertFalse(preview.pill(2).editable)

    def test_overlapping_saved_racks_keep_modules_and_recover_after_correcting_pitch(self):
        _setup.qt_or_skip()
        session = ProjectSession()
        spec = fixed_tables.Spec(columns=5, stack=5, repeats=2, pitch=5, clearance=1.15, tilt=33)
        rack_id = fixed_tables.put(session.project, spec, (0, 0), session.project.default_module())
        backend = DialogsBackend(session)
        self.addCleanup(backend.close)
        preview = DialogPreview()
        preview.backend = backend
        backend.preferred_rack = rack_id
        backend.open("fixed-rack")
        self.assertEqual(len(backend.state["moduleFaces"]), 50)
        faces = list(preview.faces)
        backend.setValue("stack", 6)
        self.assertFalse(backend.state["valid"])
        self.assertFalse(backend.accept())
        self.assertEqual(faces, preview.faces)
        self.assertIn("5.80", backend.status.replace(",", "."))
        backend.setValue("pitch", 5.80)
        self.assertTrue(backend.state["valid"], backend.status)
        self.assertEqual(sum(f.kind == "module" for f in preview.faces), 60)
        self.assertTrue(backend.accept())
        self.assertEqual(session.project.fill(session.project.subfields[0]).count, 60)
        session.undo.undo()
        self.assertEqual(session.project.fill(session.project.subfields[0]).count, 50)
