"""Daniel's reports of 27/11/2026 on laying and editing the modules in the plan, on the commands themselves.

1. An area drawn as modules (the «Layout» tool, R445, R729) at a corner of 90 degrees left its first place empty: the
   outline is kept to 0,1 mm, so a side drawn at an angle moves by some micrometres from the corner the grid starts
   at, and the first column was lost for 3 um (layout.GRID_TOLERANCE). The 07 photo is the same: 2 modules where 3
   fit, the empty place on the side of the first point.
4. «Row of modules»: 3,43 m and 0 modules with no reason (the row starts outside a sub-field; the click then refused
   it), and a row drawn inside a sub-field already full was laid over its modules.
5. The arrows moved a module along North and East: diagonally on a turned plan.
6. Ctrl and Shift with a click add sub-fields to the selection, as they do modules (R529).
8. «Between modules» on a sub-field by hand moves nothing: the panel says which layout it acts on.

    python -m unittest quick.pianta.test_posa_segnalazioni_r20261127
"""
import math
import unittest

import _setup
from shapely.geometry import Polygon

from meridiana.app import jobs
from meridiana.app.session import ProjectSession
from meridiana.core.layout import manual
from meridiana.core.model import model, move
from meridiana.gui.backend.plan_edit import PlanEditor
from meridiana.gui.backend.plan_tools import DrawingMachine

setUpModule = _setup.keep_global_state

WIDTH, LENGTH, GAP = 1.134, 2.278, 0.02          # the generic module, portrait, and the gap of the defaults
THREE = 3 * WIDTH + 2 * GAP                     # 3,442 m: three modules side by side


def project():
    p = model.Project(name='Prova posa')
    p.site = model.Site(lat=45.52, lon=9.04, address='Rho (MI)')
    p.buildings.append(model.Building(id='b1', name='Capannone', height=8.0,
                                      footprint=[[-20, -20], [20, -20], [20, 20], [-20, 20]]))
    return p


def rectangle(width, depth, bearing, reverse=False):
    """A rectangle drawn as the plan draws it: the first side `width` long towards `bearing` (degrees from North),
    then square to it, the pointer's floats left as they are. `reverse`: the same rectangle from the other end."""
    a, b = math.radians(bearing), math.radians(bearing + 90)
    u, v = (math.sin(a), math.cos(a)), (math.sin(b), math.cos(b))
    p0 = (1.2345678, -3.3333331)
    ring = [p0, (p0[0] + width * u[0], p0[1] + width * u[1])]
    ring.append((ring[1][0] + depth * v[0], ring[1][1] + depth * v[1]))
    ring.append((p0[0] + depth * v[0], p0[1] + depth * v[1]))
    if reverse:
        ring = [ring[1], ring[0], ring[3], ring[2]]
    return ring


def preview_and_laid(ring):
    drawing = DrawingMachine(project())
    drawing.set_tool('subfield')
    shown = drawing.grid_values(ring)
    editor = PlanEditor(ProjectSession(project()))
    editor.apply_command(dict(type='polygon', tool='subfield', ring=[list(q) for q in ring], spec={}))
    p = editor.project
    sf = p.subfields[-1]
    rows = manual.rows_now(p, sf, None)
    return shown, manual.corners(p, sf, rows), p, sf, rows


class FirstPlaceAtTheCorner(unittest.TestCase):
    """Point 1 and photo 07."""

    def test_the_photographed_corner_lays_three_modules(self):
        # 01: 4,19 m along a side drawn at 50,1 degrees, 5,5 m deep (one row: tilted 10 degrees, the pitch of the sun)
        shown, made, p, sf, rows = preview_and_laid(rectangle(4.19, 5.5, 50.1))
        self.assertEqual(shown['count'], 3)
        self.assertEqual(len(made), 3)
        self.assertFalse(manual.trouble(p, sf, rows))
        # the first module starts at the first corner drawn (to the outline's 0,1 mm)
        first = min(made, key=lambda q: math.dist(q[0], sf.ring[0]))
        self.assertLess(min(math.dist(c, sf.ring[0]) for c in first), 1e-3)
        # saved and opened again: the same modules
        again = model.Project.from_json(p.to_json())
        sf2 = again.subfields[-1]
        self.assertEqual(len(manual.corners(again, sf2, manual.rows_now(again, sf2, None))), 3)

    def test_no_place_is_lost_at_any_direction_or_way_round(self):
        lost = []
        for tenth in range(0, 3600, 13):
            for reverse in (False, True):
                ring = rectangle(4.19, 5.5, tenth / 10, reverse)
                shown, made, p, sf, rows = preview_and_laid(ring)
                wider = DrawingMachine(project())
                wider.set_tool('subfield')
                more = wider.grid_values(rectangle(4.195, 5.5, tenth / 10, reverse))['count']
                if shown['count'] != len(made) or shown['count'] < more or manual.trouble(p, sf, rows):
                    lost.append((tenth / 10, reverse, shown['count'], len(made), more))
        self.assertEqual(lost, [])

    def test_the_threshold_of_three_modules_either_way_round(self):
        # photo 07: the third place on the side of the first point; just under and just over 3,442 m
        for bearing in (50.1, 230.1):
            for reverse in (False, True):
                for width, count in ((THREE - 0.002, 2), (THREE + 0.002, 3), (3.80, 3)):
                    with self.subTest(bearing=bearing, reverse=reverse, width=width):
                        shown, made, *_rest = preview_and_laid(rectangle(width, 2.7, bearing, reverse))
                        self.assertEqual((shown['count'], len(made)), (count, count))

    def test_a_second_row_comes_when_its_pitch_fits(self):
        # tilted 10 degrees on a flat roof, the pitch of the sun: the second row needs the pitch plus a row's depth
        _shown, _made, p, sf, rows = preview_and_laid(rectangle(4.19, 8.0, 50.1))
        self.assertEqual(len(rows), 2)
        f, size, _p = manual.frame(p, sf, rows)
        vs = sorted(f.to_work(r.x, r.y)[1] for r in rows)
        need = vs[1] - vs[0] + size.depth
        for depth, count in ((need - 0.01, 3), (need + 0.01, 6)):
            with self.subTest(depth=depth):
                shown, made, *_rest = preview_and_laid(rectangle(4.19, depth, 50.1))
                self.assertEqual((shown['count'], len(made)), (count, count))


def with_subfield(kind):
    p = project()
    if kind == 'empty':
        p.subfields.append(p.new_subfield('s1', 'S1', [[1, 1], [19, 1], [19, 11], [1, 11]], 'b1', None))
    elif kind == 'flush':
        sf = p.new_subfield('s1', 'S1', [[1, 1], [19, 1], [19, 11], [1, 11]], 'b1', None)
        p.add_subfield(sf)
        manual.make_flush(p, sf, drawn=True)
    return p


def draw_row(p, start, end):
    """The «Row of modules» tool: first click, the pointer, the last click; the commands go to the editor."""
    session = ProjectSession(p)
    editor = PlanEditor(session)
    drawing = DrawingMachine(p)
    drawing.set_tool('row')
    drawing.click(start)
    drawing.move(end)
    preview = drawing.preview
    answers = [editor.apply_command(c) for c in drawing.click(end)]
    return preview, answers, editor


class RowOfModules(unittest.TestCase):
    """Point 4."""

    def count(self, editor):
        p = editor.project
        sf = p.subfields[0]
        return len(manual.corners(p, sf, manual.rows_now(p, sf, None))) if sf.manual else 0

    def test_off_any_roof_the_card_says_why(self):
        preview, answers, editor = draw_row(with_subfield(None), (25, 3), (28.43, 3))
        self.assertEqual(preview['card']['lines'][:2], ['3.43 m', '0 modules'])
        self.assertIn('sub-field', preview['card']['lines'][2])
        self.assertEqual(answers[0][0]['type'], 'error')
        self.assertEqual(editor.session.undo.count(), 0)

    def test_in_a_free_sub_field_two_modules_either_way_and_one_when_short(self):
        for start, end, count in (((2, 3), (5.43, 3), 2), ((5.43, 3), (2, 3), 2), ((2, 3), (2 + THREE + .002, 3), 3),
                                  ((2, 3), (2.8, 3), 1)):
            with self.subTest(start=start, end=end):
                preview, answers, editor = draw_row(with_subfield('empty'), start, end)
                self.assertEqual(preview['row']['count'], count)
                self.assertEqual(answers[0][0]['type'], 'changed')
                self.assertEqual(self.count(editor), count)
                again = model.Project.from_json(editor.project.to_json())
                sf = again.subfields[0]
                self.assertEqual(len(manual.corners(again, sf, manual.rows_now(again, sf, None))), count)

    def test_a_row_over_the_modules_of_a_full_sub_field_is_refused_with_the_reason(self):
        p = with_subfield('flush')
        before = self.count(PlanEditor(ProjectSession(p)))
        preview, answers, editor = draw_row(p, (2, 3), (5.43, 3))
        self.assertTrue(preview['row']['bad'])
        self.assertIn('over modules already laid', preview['card']['lines'][-1])
        self.assertEqual(answers[0][0]['type'], 'error')
        self.assertEqual(self.count(editor), before)
        quads = manual.corners(editor.project, editor.project.subfields[0],
                               manual.rows_now(editor.project, editor.project.subfields[0], None))
        polys = [Polygon(q) for q in quads]
        self.assertLess(sum(polys[i].intersection(polys[j]).area
                            for i in range(len(polys)) for j in range(i + 1, len(polys))), 1e-3)


class RowOnAFreePitch(unittest.TestCase):
    """Point 4, Daniel's decision: «Row of modules» on a pitch with no sub-field draws the row and makes its sub-field
    at the click, in one undoable change; the preview is that row; a row that cannot be is refused and nothing is
    made; inside a sub-field the row goes in it."""

    def draw(self, p, start, end, tool='row'):
        session = ProjectSession(p)
        editor = PlanEditor(session)
        editor.set_phase('plant')
        drawing = DrawingMachine(p)
        drawing.set_tool(tool)
        drawing.click(start)
        drawing.move(end)
        preview = drawing.preview
        answers = [editor.apply_command(c) for c in drawing.click(end)]
        return preview, answers, editor, session

    def modules(self, p, sf):
        return manual.corners(p, sf, manual.rows_now(p, sf, None))

    def test_on_a_flat_roof_with_no_sub_field(self):
        p = with_subfield(None)
        self.assertEqual(p.subfields, [])
        preview, answers, editor, session = self.draw(p, (2, 3), (5.43, 3))
        self.assertEqual(preview['card']['lines'][:2], ['3.43 m', '2 modules'])
        self.assertFalse(preview['row']['bad'])
        self.assertEqual(answers[0][0]['type'], 'changed')
        q = editor.project
        self.assertEqual(len(q.subfields), 1)
        sf = q.subfields[0]
        self.assertEqual((sf.building, sf.flush, sf.manual), ('b1', True, True))
        made = self.modules(q, sf)
        self.assertEqual(len(made), 2)
        for shown, laid in zip(sorted(preview['row']['quads']), sorted(made), strict=True):
            for a, b in zip(shown, laid, strict=True):
                self.assertAlmostEqual(math.dist(a, b), 0, places=3)
        self.assertEqual(editor.selection, ('subfield', sf.id))
        self.assertEqual(session.undo.count(), 1)
        again = model.Project.from_json(q.to_json())
        self.assertEqual(len(self.modules(again, again.subfields[0])), 2)
        self.assertEqual(again.subfields[0].building, 'b1')
        session.undo.undo()
        self.assertEqual(editor.project.subfields, [], 'one undo takes the row and its sub-field')
        session.undo.redo()
        self.assertEqual(len(self.modules(editor.project, editor.project.subfields[0])), 2)

    def test_on_a_pitch_the_sub_field_is_that_pitch(self):
        p = project()
        p.buildings[0].roof = model.Roof(type='gable', tilt=15.0)
        b = p.buildings[0]
        south = next(i for i, q in enumerate(b.pitches()) if Polygon(q.ring).centroid.y < 0)
        preview, answers, editor, _s = self.draw(p, (-6, -15), (0, -15))
        self.assertEqual(answers[0][0]['type'], 'changed', preview)
        sf = editor.project.subfields[0]
        self.assertEqual(sf.pitch, b.pitch_ref(south))
        self.assertEqual(editor.project.fill_params(sf).mounting, 'coplanar')
        self.assertEqual(len(self.modules(editor.project, sf)), preview['row']['count'])

    def test_refused_off_the_roof_over_its_edge_or_on_an_obstacle_and_nothing_is_made(self):
        p = with_subfield(None)
        p.exclusions.append(model.ExclusionItem(id='e1', ring=[[8, 2], [9, 2], [9, 5], [8, 5]], kind='skylight',
                                                building='b1', clearance=0.5))
        for start, end, why in (((25, 3), (28, 3), 'roof or in a sub-field'),
                                ((17, 3), (23, 3), 'leave the roof'),
                                ((5, 3), (12, 3), 'obstacle')):
            with self.subTest(why=why):
                preview, answers, editor, session = self.draw(p, start, end)
                self.assertIn(why, preview['card']['lines'][-1])
                self.assertEqual(answers[0][0]['type'], 'error')
                self.assertEqual(editor.project.subfields, [])
                self.assertEqual(session.undo.count(), 0)

    def test_escape_before_the_click_makes_nothing(self):
        p = with_subfield(None)
        drawing = DrawingMachine(p)
        drawing.set_tool('row')
        drawing.click((2, 3))
        drawing.move((5.43, 3))
        self.assertEqual(drawing.key('Escape'), [])
        self.assertEqual(drawing.points, [])
        self.assertEqual(p.subfields, [])

    def test_inside_a_sub_field_the_row_goes_in_it_no_second_one(self):
        preview, answers, editor, _s = self.draw(with_subfield('empty'), (2, 3), (5.43, 3))
        self.assertEqual(len(editor.project.subfields), 1)
        self.assertEqual(len(self.modules(editor.project, editor.project.subfields[0])), 2)

    def test_over_another_sub_field_is_refused(self):
        p = with_subfield(None)
        p.subfields.append(p.new_subfield('s1', 'S1', [[8, 1], [19, 1], [19, 11], [8, 11]], 'b1', None))
        preview, answers, editor, _s = self.draw(p, (2, 3), (12, 3))
        self.assertIn('another sub-field', preview['card']['lines'][-1])
        self.assertEqual(len(editor.project.subfields), 1)


class ArrowsAlongTheScreen(unittest.TestCase):
    """Point 5: Plan.qml's world() maps the screen's right to (cos b, sin b) and its up to (-sin b, cos b)."""

    def test_nudge_follows_the_plan_turn(self):
        for bearing in (0.0, 30.0, -50.1, 90.0, 230.1):
            a = math.radians(bearing)
            right, up = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
            for key, (sx, sy) in (('right', (1, 0)), ('left', (-1, 0)), ('up', (0, 1)), ('down', (0, -1))):
                with self.subTest(bearing=bearing, key=key):
                    dx, dy = move.nudge(key, set(), bearing)
                    self.assertAlmostEqual(dx, 0.1 * (sx * right[0] + sy * up[0]), places=6)
                    self.assertAlmostEqual(dy, 0.1 * (sx * right[1] + sy * up[1]), places=6)

    def test_one_press_one_step_on_a_turned_plan_and_undo(self):
        p = project()
        p.subfields.append(model.SubField(id='s1', name='Sud', building='b1', filled=True,
                                          ring=[[2, 2], [18, 2], [18, 12], [2, 12]]))
        session = ProjectSession(p)
        session.results = jobs.layout_of(p)[0]
        editor = PlanEditor(session)
        editor.set_results(session.results)
        editor.set_phase('plant')
        editor.select('subfield', 's1')
        editor.view_bearing = 30.0
        editor.set_tool('move')
        before = [list(q) for q in session.project.subfields[0].ring]
        editor.key('Right')
        after = session.project.subfields[0].ring
        dx, dy = after[0][0] - before[0][0], after[0][1] - before[0][1]
        self.assertAlmostEqual(dx, 0.1 * math.cos(math.radians(30)), places=4)
        self.assertAlmostEqual(dy, 0.1 * math.sin(math.radians(30)), places=4)
        self.assertEqual(session.undo.count(), 1)
        session.undo.undo()
        self.assertEqual(session.project.subfields[0].ring, before)


class SubFieldsWithCtrlAndShift(unittest.TestCase):
    """Point 6."""

    def setUp(self):
        p = project()
        for i, x in enumerate((0, 10)):
            p.subfields.append(model.SubField(id=f's{i + 1}', name=f'S{i + 1}', building='b1',
                                              ring=[[x - 8, -8], [x - 1, -8], [x - 1, 8], [x - 8, 8]]))
        p.subfields.append(model.SubField(id='s3', name='S3', building='b1', ring=[[12, -8], [19, -8], [19, 8], [12, 8]]))
        self.session = ProjectSession(p)
        self.editor = PlanEditor(self.session)
        self.editor.set_phase('plant')

    def test_click_replaces_shift_adds_ctrl_toggles(self):
        e = self.editor
        e.click((-4, 0))
        self.assertEqual(e.selection, ('subfield', 's1'))
        e.click((5, 0), {'shift'})
        self.assertEqual(self.session.selected_many(), ['s1', 's2'])
        e.click((15, 0), {'ctrl'})
        self.assertEqual(self.session.selected_many(), ['s1', 's2', 's3'])
        e.click((5, 0), {'ctrl'})
        self.assertEqual(self.session.selected_many(), ['s1', 's3'])
        e.click((5, 0), {'shift'})
        e.click((5, 0), {'shift'})            # Shift on one already there keeps it
        self.assertEqual(self.session.selected_many(), ['s1', 's3', 's2'])
        e.click((15, 0))
        self.assertEqual((e.selection, self.session.selected_many()), (('subfield', 's3'), []))

    def test_the_modules_of_a_sub_field_drawn_as_modules_still_take_the_click(self):
        p = self.session.project
        sf = p.new_subfield('s4', 'S4', [[-8, 10], [8, 10], [8, 19], [-8, 19]], 'b1', None)
        p.add_subfield(sf)
        manual.make_flush(p, sf, drawn=True)
        self.session.results = jobs.layout_of(p)[0]
        self.editor.set_results(self.session.results)
        module = self.session.results['s4'].modules[0]
        e = self.editor
        e.click(module.centre)
        self.assertEqual(e.selected_module, ('s4', module.key))
        other = self.session.results['s4'].modules[1]
        e.click(other.centre, {'shift'})            # a module selected: Shift collects modules (R529)
        self.assertEqual(e.swept, [('s4', module.key), ('s4', other.key)])
        e.click((-4, 0))
        e.click(module.centre, {'shift'})           # a whole sub-field selected: Shift adds the one of the module
        self.assertEqual(self.session.selected_many(), ['s1', 's4'])


class GapsOnModulesLaid(unittest.TestCase):
    """Point 8, the requirement made precise: from the panel (Enter and leaving the field both reach `commit`), the
    distances move the modules already laid (by hand, drawn as modules), edge to edge; no room is said and nothing
    changes; undo, redo and the file follow."""

    def setUp(self):
        from meridiana.gui.backend.properties import PropertiesBackend
        self.session = ProjectSession(project())
        self.editor = PlanEditor(self.session)
        self.editor.set_phase('plant')
        self.panel = PropertiesBackend(self.session)
        self.addCleanup(self.panel.close)

    def draw(self, ring):
        self.editor.apply_command(dict(type='polygon', tool='subfield', ring=ring, spec={}))
        self.sfid = self.session.project.subfields[-1].id
        self.lay()

    def lay(self):
        self.session.results, self.session.layout_keys = jobs.layout_of(self.session.project)[:2]
        self.editor.set_results(self.session.results)

    def commit(self, key, value):
        if tuple(self.session.selection) != ('subfield', self.sfid):      # a module picked stays picked
            self.session.select('subfield', self.sfid)
        self.panel.refresh()
        done = self.panel.commit(key, value)
        self.lay()
        return done

    def boxes(self):
        """(x0, x1, y0, y1) of each module, sorted: the rows of these fixtures run East, a line by y."""
        out = []
        for m in self.session.results[self.sfid].modules:
            xs, ys = [c[0] for c in m.corners], [c[1] for c in m.corners]
            out.append((round(min(xs), 4), round(max(xs), 4), round(min(ys), 4), round(max(ys), 4)))
        return sorted(out, key=lambda b: (b[2], b[0]))

    def gaps(self, boxes):
        lines = {}
        for b in boxes:
            lines.setdefault(round(b[2], 2), []).append(b)
        return {y: [round(n[0] - p[1], 4) for p, n in zip(row, row[1:], strict=False)] for y, row in lines.items()}

    def test_three_modules_both_gaps_and_back(self):
        self.draw([[2, 2], [5.45, 2], [5.45, 4.35], [2, 4.35]])
        before, keys = self.boxes(), [m.key for m in self.session.results[self.sfid].modules]
        self.assertEqual(list(self.gaps(before).values()), [[0.02, 0.02]])
        self.assertTrue(self.commit('params.gap', 0.8))
        self.assertEqual(self.panel.field('params.gap').data['value'], 0.8, 'the value shown is the one applied')
        after = self.boxes()
        self.assertEqual(len(after), 3)
        for gap in list(self.gaps(after).values())[0]:
            self.assertAlmostEqual(gap, 0.8, places=3)
        self.assertEqual(after[0][:2], before[0][:2], 'the first module stays where it was')
        self.assertEqual([m.key for m in self.session.results[self.sfid].modules], keys, 'the same modules')
        reopened = model.Project.from_json(self.session.project.to_json())
        sf = next(s for s in reopened.subfields if s.id == self.sfid)
        self.assertEqual(sf.rows, next(s for s in self.session.project.subfields if s.id == self.sfid).rows)
        self.session.undo.undo()
        self.lay()
        self.assertEqual(self.boxes(), before)
        self.session.undo.redo()
        self.lay()
        self.assertEqual(self.boxes(), after)

    def test_flush_rows_between_rows_edge_to_edge_keeps_the_gaps_inside(self):
        self.session.project.buildings[0].roof = model.Roof(type='gable', tilt=15.0)
        self.draw([[2, -18], [8, -18], [8, -9], [2, -9]])        # the south pitch
        sf = self.session.project.subfields[-1]
        self.assertIn(self.session.project.fill_params(sf).mounting, ('coplanar', 'integrated'))
        self.assertTrue(self.commit('params.gap', 0.4), self.panel.property('error'))

        def work():
            sf = next(s for s in self.session.project.subfields if s.id == self.sfid)
            rows = sf.hand_rows()
            _f, size, _p = manual.frame(self.session.project, sf, rows)
            own = manual.layout.row_frame(rows[0].azimuth, size)
            return sorted({round(own.to_work(r.x, r.y)[1], 4) for r in rows}), size, rows
        vs, size, rows = work()
        self.assertGreaterEqual(len(vs), 2)
        inside = sorted(tuple(r.places) for r in rows)
        self.assertTrue(self.commit('params.flush_row_gap', 0.6), self.panel.property('error'))
        vs, size, rows = work()
        for a, b in zip(vs, vs[1:], strict=False):
            self.assertAlmostEqual(b - a - size.depth, 0.6, places=3)
        self.assertEqual(sorted(tuple(r.places) for r in rows), inside, 'the gaps inside the rows stay')

    def test_no_room_by_an_obstacle_or_the_roof_edge_is_said_and_nothing_moves(self):
        self.draw([[2, 2], [5.45, 2], [5.45, 4.35], [2, 4.35]])
        self.session.edit('obstacle', lambda q: q.exclusions.append(model.ExclusionItem(
            id='e1', ring=[[6.6, 2], [7.6, 2], [7.6, 4], [6.6, 4]], kind='skylight', building='b1', clearance=0.3)))
        self.lay()
        before = self.session.snapshot()
        self.assertFalse(self.commit('params.gap', 0.8))
        self.assertIn('obstacle', self.panel.property('error'))
        self.assertEqual(self.session.snapshot(), before)
        # the building's own outline, not the sub-field's: a roof that ends 0,6 m past the modules
        self.session.edit('roof', lambda q: (q.exclusions.clear(), setattr(
            q.buildings[0], 'footprint', [[-20, -20], [6.0, -20], [6.0, 20], [-20, 20]])))
        self.lay()
        before = self.session.snapshot()
        self.assertFalse(self.commit('params.gap', 0.8))
        self.assertIn('roof', self.panel.property('error'))
        self.assertEqual(self.session.snapshot(), before)
        self.assertTrue(self.commit('params.gap', 0.2), 'with room it goes')

    def test_only_the_lines_of_the_modules_picked(self):
        self.draw([[2, 2], [5.45, 2], [5.45, 9.0], [2, 9.0]])
        lines = sorted({b[2] for b in self.boxes()})
        self.assertEqual(len(lines), 2)
        first = next(m for m in self.session.results[self.sfid].modules
                     if round(min(c[1] for c in m.corners), 4) == lines[0])
        self.editor.click(first.centre)
        self.assertEqual(self.editor.selected_module, (self.sfid, first.key))
        self.assertTrue(self.commit('params.gap', 0.3))
        gaps = self.gaps(self.boxes())
        self.assertEqual([round(g, 3) for g in gaps[round(lines[0], 2)]], [0.3, 0.3])
        self.assertEqual(gaps[round(lines[1], 2)], [0.02, 0.02], 'the other line is not touched')

    def test_a_partly_retouched_field_keeps_its_retouches(self):
        self.draw([[2, 2], [5.45, 2], [5.45, 7.0], [2, 7.0]])
        gone = self.session.results[self.sfid].modules[-1].key
        self.session.edit('out', manual.delete_module(self.session.project, self.sfid, gone,
                                                      self.session.results[self.sfid]))
        self.lay()
        count = len(self.session.results[self.sfid].modules)
        self.assertTrue(self.commit('params.gap', 0.3))
        self.assertEqual(len(self.session.results[self.sfid].modules), count)
        self.assertNotIn(gone, [m.key for m in self.session.results[self.sfid].modules])

    def test_an_automatic_layout_lays_again_with_the_gap(self):
        p = self.session.project
        p.subfields.append(p.new_subfield('s9', 'Auto', [[2, 2], [9, 2], [9, 5], [2, 5]], 'b1', None))
        p.subfields[-1].filled = True
        self.sfid = 's9'
        self.lay()
        self.assertFalse(self.session.project.subfields[-1].manual)
        self.assertTrue(self.commit('params.gap', 0.8))
        for gaps in self.gaps(self.boxes()).values():
            for gap in gaps:
                self.assertAlmostEqual(gap, 0.8, places=3)


if __name__ == '__main__':
    unittest.main()
