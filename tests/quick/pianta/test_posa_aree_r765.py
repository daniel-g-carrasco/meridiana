"""R765 (Daniel 28/11/2026) through the plan's editor and its preview, as the window commands them: the row beside an
area drawn as modules joins it (the preview says where), the area drawn as modules inside an empty area goes into it,
modules pasted on a free roof make their area. The rule: nucleo.test_posa_aree.

    python -m unittest quick.pianta.test_posa_aree_r765
"""
import unittest
from copy import deepcopy

import _setup  # noqa: F401
from meridiana.app import jobs
from meridiana.app.session import ProjectSession
from meridiana.core.model import model
from meridiana.gui.backend.plan_edit import PlanEditor
from meridiana.gui.backend.plan_tools import DrawingMachine


def roof():
    p = model.Project(name="Aree")
    p.site = model.Site(lat=45.5226, lon=9.03, address="Rho")
    p.buildings.append(model.Building(id="b1", name="Tetto", footprint=[[0, 0], [40, 0], [40, 20], [0, 20]], height=8.0))
    p.subfields.append(model.SubField(id="sE", name="E", ring=[[24, 4], [38, 4], [38, 16], [24, 16]], building="b1",
                                      pitch=0, params={"mounting": "coplanar"}, filled=False))
    s = ProjectSession(p)
    e = PlanEditor(s)
    e.apply_command(dict(type="row", start=[2, 2], end=[10, 2], tool="row"))
    s.edit("defaults", lambda q: setattr(q, "layout_defaults", {"params": {"mounting": "east_west"}}))
    return s, e


def laid(s, sid):
    return len(jobs.layout_of(s.project)[0][sid].modules)


class Gestures(unittest.TestCase):
    def test_explicit_new_area_uses_the_next_module_and_leaves_the_neighbour_alone(self):
        s, e = roof()
        p = s.project
        original = p.subfields[-1]
        before = deepcopy(original)
        count = laid(s, original.id)
        s.edit("defaults", lambda q: q.layout_defaults.update(module="generic-550", params={"mounting": "coplanar"}))
        drawing = DrawingMachine(p)
        points = [(2, 5), (10, 5)]
        drawing.set_tool("row")
        self.assertNotIn("new", drawing.row_values(points))
        drawing.set_tool("row", new_area=True)
        drawing.click(points[0])
        drawing.move(points[1])
        self.assertTrue(drawing.preview["row"]["new"])
        self.assertGreater(drawing.preview["row"]["count"], 0)
        e.apply_command(drawing.click(points[1])[0])
        self.assertEqual(len(p.subfields), 3)
        self.assertEqual((original.module, p.subfields[-1].module), ("generic-450", "generic-550"))
        self.assertEqual(laid(s, original.id), count)
        self.assertEqual(original, before)
        s.undo.undo()
        self.assertEqual(len(s.project.subfields), 2)
        self.assertEqual(s.project.subfields[-1], before)

    def test_explicit_new_area_refuses_an_occupied_start_and_a_crossing(self):
        s, e = roof()
        drawing = DrawingMachine(s.project)
        drawing.set_tool("row", new_area=True)
        for start, end in (((28, 8), (34, 8)), ((20, 10), (28, 10))):
            with self.subTest(start=start):
                preview = drawing.row_values([start, end])
                self.assertTrue(preview["bad"])
                response = e.apply_command(dict(type="row", tool="row", start=start, end=end, new_area=True))
                self.assertEqual(response[0]["type"], "error")
                self.assertEqual(len(s.project.subfields), 2)

    def test_a_row_beside_an_area_drawn_as_modules_joins_it(self):
        s, e = roof()
        a = s.project.subfields[-1].id
        before = laid(s, a)
        drawing = DrawingMachine(s.project)
        drawing.set_tool("row")
        drawing.click((16, 3.5))
        drawing.move((9.4, 3.5))
        self.assertIn("in «", drawing.preview["card"]["lines"][2])
        e.apply_command(dict(type="row", start=[16, 3.5], end=[9.4, 3.5], tool="row"))
        self.assertEqual(len(s.project.subfields), 2)
        self.assertGreater(laid(s, a), before)

    def test_drawn_as_modules_inside_an_empty_area_they_go_into_it(self):
        s, e = roof()
        e.apply_command(dict(type="polygon", tool="subfield", ring=[[26, 6], [34, 6], [34, 12], [26, 12]],
                             spec={"fill": "modules"}))
        self.assertEqual(len(s.project.subfields), 2)
        self.assertEqual(s.project.fill_params(s.project.subfields[0]).mounting, "east_west")
        self.assertGreater(laid(s, "sE"), 0)

    def test_a_row_starting_off_any_roof_is_refused_with_the_reason(self):
        s, e = roof()
        out = e.apply_command(dict(type="row", start=[60, 5], end=[66, 5], tool="row"))
        self.assertEqual(out[0]["type"], "error")
        self.assertEqual(len(s.project.subfields), 2)


if __name__ == "__main__":
    unittest.main()
