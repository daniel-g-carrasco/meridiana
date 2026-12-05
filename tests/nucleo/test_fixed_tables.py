import math
import unittest
from dataclasses import replace

from meridiana.app.session import ProjectSession
from meridiana.core.energy.nearshade import modules_corners
from meridiana.core.energy.system import arrays_of
from meridiana.core.model import canopies, fixed_tables, model
from pvlib.shading import shaded_fraction1d


class FixedTablesTest(unittest.TestCase):
    def test_ground_rows_roundtrip_and_undo(self):
        session = ProjectSession(model.Project())
        spec = fixed_tables.Spec(stack=2, columns=3, repeats=2, pitch=5,
                                 clearance=0.9, tilt=15, portrait=False)
        session.edit("Place", lambda p: fixed_tables.put(p, spec, (1, 2), p.default_module()))
        p = session.project
        sf = p.subfields[0]
        result = p.fill(sf)
        self.assertEqual(result.count, 12)
        self.assertAlmostEqual(result.pitch, 5)
        corners = modules_corners(result.modules)
        self.assertAlmostEqual(corners[:, :, 2].min(), 0.9)
        self.assertAlmostEqual(corners[:, :, 2].max(),
                               0.9 + (2 * p.module_of(sf).width + 0.02) * math.sin(math.radians(15)))
        self.assertEqual(len(p.obstacle_prisms()), 12)
        self.assertFalse(p.buildings)
        array, = arrays_of(p, {sf.id: result})
        self.assertEqual((array.modules, array.rows, array.stack), (12, 2, 2))
        self.assertGreater(shaded_fraction1d(81, 155, 90, 15, collector_width=array.slant, pitch=array.pitch), 0)
        self.assertEqual(shaded_fraction1d(25, 180, 90, 15, collector_width=array.slant, pitch=array.pitch), 0)
        reopened = model.Project.from_json(p.to_json())
        self.assertEqual(reopened.fill(reopened.subfields[0]).modules, result.modules)
        session.undo.undo()
        self.assertFalse(session.project.subfields)
        session.undo.redo()
        self.assertEqual(session.project.subfields[0].rows, sf.rows)

    def test_edit_layout_changes_extent_and_can_leave_only_supports(self):
        p = model.Project()
        spec = fixed_tables.Spec(stack=1, repeats=2)
        sid = fixed_tables.put(p, spec, (0, 0), p.default_module())
        self.assertEqual(p.fill(p.subfields[0]).count, 6)
        before = p.subfields[0].ring
        record = model.GENERIC_MODULES["generic-450"] | {"length": 2.0, "width": 1.0}
        spec = replace(spec, stack=3, portrait=True, pitch=7, modules=False)
        fixed_tables.put(p, spec, (0, 0), "alternative", record, sid)
        sf = model.Project.from_json(p.to_json()).subfields[0]
        self.assertEqual((sf.id, sf.module), (sid, "alternative"))
        self.assertFalse(sf.filled)
        self.assertNotEqual(sf.ring, before)
        self.assertEqual(len(p.obstacle_prisms()), 12)
        with self.assertRaisesRegex(ValueError, "row pitch"):
            fixed_tables.draft(p, replace(spec, pitch=3), (0, 0), "alternative")

    def test_canopy_grid_and_bare_roof(self):
        p = model.Project()
        bid = canopies.add(p, canopies.Spec(), (0, 0))
        self.assertFalse(p.subfields)
        self.assertTrue(model.Project.from_json(p.to_json()).buildings[0].canopy)
        ids = canopies.lay_grid(p, bid, p.default_module(), 3, 3, False)
        self.assertEqual(p.fill(next(sf for sf in p.subfields if sf.id == ids[0])).count, 9)
        with self.assertRaises(ValueError):
            canopies.lay_grid(p, bid, p.default_module(), 3, 3, True)
