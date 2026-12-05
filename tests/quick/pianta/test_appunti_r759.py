"""Daniel 27/11/2026, point 7: Ctrl+C, Ctrl+X and Ctrl+V on one module, on several, on sub-fields with their modules,
on several sub-fields and on a sub-field with one of its modules; through the plan's keys (PlanEditor.key) and clicks.

Modules go into the sub-field under the pointer, keeping their places to each other and their facing; with no
sub-field there the paste is refused with the reason, and no sub-field is made. A sub-field pasted where it would lie
over another (the place it was copied from) is refused with the reason. A cut and its undo lose nothing.

    python -m unittest quick.pianta.test_appunti_r759
"""
import unittest

import _setup
from shapely.geometry import Polygon

from meridiana.app import jobs
from meridiana.app.session import ProjectSession
from meridiana.core.layout import manual
from meridiana.core.model import model
from meridiana.gui.backend.plan_edit import PlanEditor

setUpModule = _setup.keep_global_state


def project():
    p = model.Project(name='Prova appunti')
    p.site = model.Site(lat=45.52, lon=9.04, address='Rho (MI)')
    p.buildings.append(model.Building(id='b1', name='Capannone', height=8.0,
                                      footprint=[[0, 0], [60, 0], [60, 60], [0, 60]]))
    a = p.new_subfield('s1', 'Est', [[2, 2], [12, 2], [12, 10], [2, 10]], 'b1', None)
    p.add_subfield(a)
    manual.make_flush(p, a, drawn=True)
    p.subfields.append(p.new_subfield('s2', 'Ovest', [[30, 2], [50, 2], [50, 20], [30, 20]], 'b1', None))
    return p


class Clipboard(unittest.TestCase):
    def setUp(self):
        self.session = ProjectSession(project())
        self.editor = PlanEditor(self.session)
        self.editor.set_phase('plant')
        self.lay()

    def lay(self):
        self.session.results = jobs.layout_of(self.session.project)[0]
        self.editor.set_results(self.session.results)

    def modules(self, sfid):
        return self.session.results[sfid].modules

    def centres(self, sfid):
        return sorted((round(m.centre[0], 3), round(m.centre[1], 3)) for m in self.modules(sfid))

    def ctrl(self, key):
        return self.editor.key(key, '', {'ctrl'})

    def paste_at(self, point):
        self.editor.pointer = point
        self.ctrl('V')
        self.assertEqual(self.editor.tool, 'paste')
        self.editor.move(point)
        preview = dict(self.editor.preview)
        answer = self.editor.click(point)
        self.lay()
        return preview, answer

    def overlap(self, sfid):
        polys = [Polygon(m.corners) for m in self.modules(sfid)]
        return sum(polys[i].intersection(polys[j]).area for i in range(len(polys)) for j in range(i + 1, len(polys)))

    def test_one_module_into_the_sub_field_under_the_pointer(self):
        m = self.modules('s1')[0]
        self.editor.click(m.centre)
        self.assertEqual(self.editor.selected_module, ('s1', m.key))
        self.ctrl('C')
        before = len(self.modules('s1'))
        preview, answer = self.paste_at((40.0, 11.0))
        self.assertEqual(preview['type'], 'paste')
        self.assertEqual(preview['refused'], '')
        self.assertIn('Ovest', preview['where'])
        self.assertEqual(len(preview['rings']), 1)
        self.assertEqual(answer[0]['type'], 'changed')
        self.assertEqual(len(self.modules('s1')), before)
        mine = self.modules('s2')
        self.assertEqual(len(mine), 1)
        self.assertAlmostEqual(mine[0].centre[0], 40.0, places=3)
        self.assertAlmostEqual(mine[0].centre[1], 11.0, places=3)
        self.assertAlmostEqual(Polygon(mine[0].corners).area, Polygon(m.corners).area, places=4)
        again = model.Project.from_json(self.session.project.to_json())
        self.assertEqual(next(s for s in again.subfields if s.id == 's2').rows,
                         next(s for s in self.session.project.subfields if s.id == 's2').rows)

    def test_several_modules_keep_their_places_to_each_other(self):
        taken = self.modules('s1')[:3]
        self.editor.click(taken[0].centre)
        for m in taken[1:]:
            self.editor.click(m.centre, {'shift'})
        self.assertEqual(len(self.editor.swept), 3)
        self.ctrl('C')
        cx = sum(m.centre[0] for m in taken) / 3
        cy = sum(m.centre[1] for m in taken) / 3
        self.paste_at((40.0, 11.0))
        got = sorted((round(m.centre[0] - 40.0, 3), round(m.centre[1] - 11.0, 3)) for m in self.modules('s2'))
        want = sorted((round(m.centre[0] - cx, 3), round(m.centre[1] - cy, 3)) for m in taken)
        self.assertEqual(got, want)
        self.assertLess(self.overlap('s2'), 1e-4)

    def test_without_a_sub_field_under_the_pointer_its_area_is_made(self):
        # R765 (Daniel 28/11/2026): on a roof with no area, the modules pasted make theirs, drawn as modules, with the
        # defaults; off any roof the paste is refused with the reason, nothing made
        m = self.modules('s1')[0]
        self.editor.click(m.centre)
        self.ctrl('C')
        before = self.session.snapshot()
        preview, answer = self.paste_at((80.0, 80.0))
        self.assertIn('roof', preview['refused'])
        self.assertEqual(answer[0]['type'], 'error')
        self.assertEqual(self.session.snapshot(), before)
        self.assertEqual(self.editor.tool, 'paste', 'the paste stays in hand for a valid point')
        preview, answer = self.paste_at((20.0, 25.0))
        self.assertFalse(preview.get('refused'))
        self.assertEqual(len(self.session.project.subfields), 3)
        made = self.session.project.subfields[-1]
        self.assertTrue(made.flush and made.manual)
        self.assertEqual(len(self.modules(made.id)), 1)
        self.editor.key('Escape')

    def test_onto_modules_already_there_is_refused(self):
        m = self.modules('s1')[0]
        self.editor.click(m.centre)
        self.ctrl('C')
        before = self.session.snapshot()
        preview, answer = self.paste_at(m.centre)
        self.assertIn('no room', preview['refused'])
        self.assertEqual(self.session.snapshot(), before)

    def test_cut_paste_and_undo_lose_nothing(self):
        before = self.session.snapshot()
        count = len(self.modules('s1'))
        taken = self.modules('s1')[:2]
        self.editor.click(taken[0].centre)
        self.editor.click(taken[1].centre, {'shift'})
        self.ctrl('X')
        self.lay()
        self.assertEqual(len(self.modules('s1')), count - 2)
        self.paste_at((40.0, 11.0))
        self.assertEqual(len(self.modules('s2')), 2)
        self.session.undo.undo()                 # the paste joins the cut: one step
        self.assertEqual(self.session.snapshot(), before)
        self.session.undo.redo()
        self.lay()
        self.assertEqual((len(self.modules('s1')), len(self.modules('s2'))), (count - 2, 2))

    def test_a_sub_field_at_the_place_it_was_copied_is_refused_then_pasted_apart(self):
        e = self.editor
        e.click((7.0, 15.0))                      # nothing: the roof
        e.select('subfield', 's1')
        self.ctrl('C')
        before = self.session.snapshot()
        preview, answer = self.paste_at((7.0, 6.0))
        self.assertIn('would lie over', preview['refused'])
        self.assertEqual(self.session.snapshot(), before)
        e.key('Escape')
        count = len(self.modules('s1'))
        preview, answer = self.paste_at((7.0, 24.0))
        self.assertEqual(preview['refused'], '')
        new = e.selection[1]
        self.assertEqual(len(self.modules(new)), count, 'its rows by hand come with it')

    def test_several_sub_fields_and_a_mixed_selection_each_once(self):
        e = self.editor
        e.select('subfield', 's1')
        e.click((40.0, 11.0), {'shift'})          # s2 has no modules: a click on the sub-field
        self.assertEqual(self.session.selected_many(), ['s1', 's2'])
        self.ctrl('C')
        self.assertEqual(sorted(s.id for s in e.clip.subfields), ['s1', 's2'])
        preview, answer = self.paste_at((40.0, 42.0))
        self.assertEqual(preview['refused'], '', preview)
        self.assertEqual(len(self.session.project.subfields), 4)
        self.assertEqual(len(self.session.selected_many()), 2)
        self.assertEqual([s.group for s in self.session.project.subfields[2:]], ['', ''])
        # a sub-field with one of its modules: the sub-field once
        m = self.modules('s1')[0]
        e.click(m.centre)
        self.assertEqual(e.selected_module, ('s1', m.key))
        e.swept = []
        self.session.select_many('subfield', ['s1', 's2'])
        e.swept = [('s1', m.key)]
        self.ctrl('C')
        self.assertEqual(e.clip.kind, 'subfield')
        self.assertEqual(sorted(s.id for s in e.clip.subfields), ['s1', 's2'])

    def test_with_a_text_field_the_plan_keys_are_not_taken(self):
        # the plan's Ctrl+C is the editor's only while the plan has the focus (Plan.qml, Keys.onShortcutOverride);
        # here the editor with no selection refuses, and nothing changes
        before = self.session.snapshot()
        self.editor.select('site', '')
        answer = self.ctrl('C')
        self.assertEqual(answer[0]['type'], 'error')
        self.assertEqual(self.session.snapshot(), before)


if __name__ == '__main__':
    unittest.main()
