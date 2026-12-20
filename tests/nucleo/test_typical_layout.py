"""The typical drawing of the Plant's «Modules» (piano dei ritocchi 10/12/2026, point 6): a plan and a section of two
rows whatever the size of the field, in scale where it says so, with the measures that write the form's fields."""

import math
import unittest
from dataclasses import replace

import _setup  # noqa: F401

from meridiana import i18n
from meridiana.app.view import typical_layout as typical
from meridiana.core.geometry import geo, mesh
from meridiana.core.layout import layout

MODULE = layout.Module(length=2.278, width=1.134)
WIDTH = 260
ALL = frozenset(typical.FIELDS)


def drawn(width=WIDTH, editable=ALL, azimuth=0., **values):
    params = layout.Params(**{'mounting': 'tilted_anchored', 'table_modules': 2, **values})
    tilt = layout.mount_tilt(layout.Surface(), params)
    spacing = layout.spacing(layout.Sizes.of(MODULE, params, tilt), params, azimuth, 45.5, 9.0)
    return params, spacing, typical.scheme(params, MODULE, azimuth, spacing, width, editable, lat=45.5, lon=9.)


def keys(d):
    return {m['key'] for m in d['measures']}


def measure(d, key):
    return next(m for m in d['measures'] if m['key'] == key)


class Typical(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(i18n.setup, i18n.language())
        i18n.setup('it')

    def test_always_two_rows_of_two_tables_whatever_the_field(self):
        for table_modules, per in ((1, 1), (2, 2), (3, 3), (40, 3)):
            for stack in (1, 2, 3):
                _p, _s, d = drawn(table_modules=table_modules, stack=stack)
                self.assertEqual(len(d['plan']['modules']), 2 * 2 * per * stack, (table_modules, stack))
        _p, _s, d = drawn(table_modules=0)          # continuous rows: one run of modules, no gap between tables
        self.assertEqual(len(d['plan']['modules']), 2 * typical.CONTINUOUS)
        self.assertNotIn('params.table_gap', keys(d))
        _p, _s, d = drawn(mounting='east_west', stack=2)
        self.assertEqual(len(d['plan']['modules']), 2 * 2 * 2 * 2 * 2)     # rows, tables, modules, halves, stack

    def test_one_laid_row_has_no_second_foot_or_shadow(self):
        params = layout.Params(tilt=10., pitch_mode='value', pitch=3.)
        d = typical.drawing(params, MODULE, {}, 45.5, 9., 374, single=True)
        self.assertEqual(len(d['plan']['modules']), typical.CONTINUOUS)
        self.assertEqual(len(d['section']['tables']), 1)
        self.assertIsNone(d['section']['sun'])
        self.assertEqual(keys(d), {'params.gap', 'params.edge', 'params.azimuth', 'params.tilt'})

    def test_downhill_on_the_first_module_of_each_table_and_both_halves(self):
        for width in (239, 314, 374, 434, 446):
            for mounting, tilt, per, count in (('east_west', 58, 0, 4), ('tilted_anchored', 30, 2, 4),
                                               ('tilted_anchored', 0, 2, 0)):
                with self.subTest(width=width, mounting=mounting, tilt=tilt):
                    d = drawn(width=width, mounting=mounting, tilt=tilt, table_modules=per, portrait=not per)[2]
                    plan, side = d['plan'], d['section']
                    self.assertEqual(len(plan['arrows']), count)
                    self.assertEqual(any('lip' in m for m in plan['modules']), bool(tilt))
                    self.assertEqual(len(side['arrows']), len(side['tables']) if tilt else 0)
                    for i, (shaft, head) in enumerate(plan['arrows']):
                        tail, tip = shaft
                        self.assertEqual(tip, head[1])
                        self.assertEqual(tip[1] > tail[1], bool(per or i % 2 == 0))
                        box = next(r for r in plan['modules'] if r['x'] < tip[0] < r['x'] + r['width']
                                   and r['y'] < tip[1] < r['y'] + r['height'])
                        for x, y in shaft + head:
                            self.assertTrue(box['x'] < x < box['x'] + box['width'])
                            self.assertTrue(box['y'] < y < box['y'] + box['height'])
                    for (shaft, _), (foot, high) in zip(side['arrows'], side['tables'], strict=False):
                        self.assertLess(shaft[0][1], shaft[1][1])
                        self.assertLess(shaft[0][1] + shaft[1][1], foot[1] + high[1])
                        self.assertAlmostEqual(math.atan2(shaft[1][1]-shaft[0][1], shaft[1][0]-shaft[0][0]),
                                               math.atan2(foot[1]-high[1], foot[0]-high[0]))

    def test_dimensions_end_at_the_measured_edges(self):
        for width in (314, 374, 434):
            d = drawn(width=width, tilt=30, portrait=False, pitch_mode='value', pitch=2.2, azimuth=20.)[2]
            boxes, side = d['plan']['modules'], d['section']
            gap, joint = (measure(d, 'params.' + k) for k in ('gap', 'table_gap'))
            self.assertLess(gap['a'][1], boxes[0]['y'])
            self.assertGreater(joint['a'][1], boxes[-1]['y'] + boxes[-1]['height'])
            for dim, i in ((gap, 0), (joint, 5)):
                self.assertAlmostEqual(dim['a'][0], boxes[i]['x'] + boxes[i]['width'])
                self.assertAlmostEqual(dim['b'][0], boxes[i+1]['x'])
            first, second = side['tables']
            for key, start in (('params.pitch', first[0]), ('clearance', first[1])):
                dim = measure(d, key)
                self.assertAlmostEqual(dim['a'][0], start[0])
                self.assertEqual(dim['b'][0], second[0][0])
                self.assertGreater(dim['a'][1], side['ground'][0][1])
            self.assertEqual(measure(d, 'limit_angle')['text'], '25,0°')
            for m in d['measures']:
                self.assertNotEqual(m['a'], m['b'], m['key'])

    def test_portrait_stands_up_and_landscape_lies_down(self):
        tall = drawn(mounting='coplanar', portrait=True)[2]['plan']['modules'][0]
        wide = drawn(mounting='coplanar', portrait=False)[2]['plan']['modules'][0]
        self.assertAlmostEqual(tall['height'] / tall['width'], MODULE.length / MODULE.width, places=6)
        self.assertAlmostEqual(wide['width'] / wide['height'], MODULE.length / MODULE.width, places=6)
        # a tilted table is seen foreshortened from above
        tilted = drawn(portrait=True, tilt=30.)[2]['plan']['modules'][0]
        self.assertAlmostEqual(tilted['height'] / tilted['width'],
                               MODULE.length * math.cos(math.radians(30)) / MODULE.width, places=6)

    def test_tilting_never_zooms_the_plan(self):
        for mounting in ('east_west', 'tilted_anchored', 'canopy'):
            for portrait, stack, width in ((True, 1, 446), (True, 2, 220), (False, 1, 360)):
                options = dict(mounting=mounting, portrait=portrait, stack=stack, width=width, table_modules=0)
                flat = drawn(tilt=0, **options)[2]['plan']['modules'][0]
                for angle in (15, 58, 60):
                    with self.subTest(mounting=mounting, portrait=portrait, stack=stack, tilt=angle):
                        tilted = drawn(tilt=angle, **options)[2]['plan']['modules'][0]
                        self.assertAlmostEqual(tilted['width'], flat['width'])
                        self.assertAlmostEqual(tilted['height'], flat['height'] * math.cos(math.radians(angle)))

    def test_pair_at_58_degrees_has_the_same_pitch_in_both_views(self):
        params, spacing, d = drawn(width=446, mounting='east_west', table_modules=0, tilt=58.)
        modules = d['plan']['modules']
        scale = modules[0]['width'] / MODULE.width
        self.assertAlmostEqual((modules[8]['y'] - modules[0]['y']) / scale, spacing[1])
        self.assertEqual(measure(d, 'pitch')['text'], '2,76')
        self.assertEqual(measure(d, 'clearance')['text'], '0,30')
        self.assertIsNone(d['section']['sun'])
        first, back, second, _ = d['section']['tables']
        side_scale = math.dist(*first) / MODULE.length
        self.assertAlmostEqual((second[0][0] - first[0][0]) / side_scale, spacing[1])
        self.assertAlmostEqual((second[0][0] - back[0][0]) / side_scale, params.ew_aisle)

    def test_shadow_joins_the_actual_edges_and_matches_the_design_angle(self):
        for mode in ('sun', 'value', 'gcr'):
            _p, (clearance, pitch, angle), d = drawn(tilt=58., pitch_mode=mode, pitch=4.)
            first, second = d['section']['tables']
            self.assertEqual(d['section']['sun'], [first[1], second[0]])
            scale = math.dist(*first) / MODULE.length
            self.assertAlmostEqual((second[0][0] - first[1][0]) / scale, clearance)
            self.assertAlmostEqual((second[0][0] - first[0][0]) / scale, pitch)
            self.assertEqual(measure(d, 'limit_angle')['text'], i18n.number(angle, 1) + '°')

    def test_the_section_has_the_tilt_and_the_pitch_in_scale(self):
        for tilt in (5., 15., 35.):
            params, spacing, d = drawn(tilt=tilt, stack=2, stack_gap=0.)
            tables = d['section']['tables']
            (ax, ay), (bx, by) = tables[0][0], tables[1][1]
            self.assertAlmostEqual(math.degrees(math.atan2(ay - by, bx - ax)), tilt, places=6)
            scale = math.hypot(bx - ax, by - ay) / (2 * MODULE.length)          # px per m, from the table
            pitch = measure(d, 'pitch')
            self.assertAlmostEqual((pitch['b'][0] - pitch['a'][0]) / scale, spacing[1], places=6)
            self.assertEqual(pitch['value'], i18n.number(spacing[1], 2))

    def test_the_measures_of_each_mounting(self):
        tilted = keys(drawn()[2])
        self.assertTrue({'params.gap', 'params.table_gap', 'params.edge', 'params.azimuth', 'params.tilt', 'pitch',
                         'clearance', 'limit_angle'} <= tilted, tilted)
        self.assertNotIn('params.stack_gap', tilted)
        self.assertIn('params.stack_gap', keys(drawn(stack=2)[2]))
        self.assertIn('params.pitch', keys(drawn(pitch_mode='value', pitch=4.)[2]))
        coplanar = keys(drawn(mounting='coplanar')[2])
        self.assertIn('params.flush_row_gap', coplanar)
        self.assertFalse({'params.tilt', 'pitch', 'clearance', 'limit_angle'} & coplanar)
        canopy = keys(drawn(mounting='canopy')[2])
        self.assertTrue({'params.flush_row_gap', 'params.tilt'} <= canopy)
        east_west = keys(drawn(mounting='east_west', pitch_mode='value', pitch=4.)[2])
        # of the pairs the aisle makes the pitch, whatever the mode: a result, not the field
        self.assertTrue({'pitch', 'clearance', 'params.tilt'} <= east_west)
        self.assertNotIn('params.pitch', east_west)
        self.assertNotIn('limit_angle', east_west)

    def test_only_the_fields_open_to_writing_are_written_and_never_a_result(self):
        _p, _s, d = drawn(editable=frozenset({'params.gap'}))
        self.assertEqual({m['key'] for m in d['measures'] if m['editable']}, {'params.gap'})
        _p, _s, d = drawn(editable=ALL | {'pitch', 'clearance', 'limit_angle'})
        for key in ('pitch', 'clearance', 'limit_angle'):
            self.assertFalse(measure(d, key)['editable'], key)

    def test_the_drawing_stays_inside_its_box(self):
        for mounting in sorted(layout.MOUNTINGS):
            for portrait in (True, False):
                for stack in (1, 2, 4):
                    for width in (220, 260, 400):
                        _p, _s, d = drawn(width=width, mounting=mounting, portrait=portrait, stack=stack, tilt=30.)
                        points = [(r['x'], r['y']) for r in d['plan']['modules']]
                        points += [(r['x'] + r['width'], r['y'] + r['height']) for r in d['plan']['modules']]
                        points += [p for s in d['section']['tables'] + d['section']['posts'] for p in s]
                        points += [p for m in d['measures'] for p in (m['a'], m['b'])]
                        for x, y in points:
                            self.assertTrue(0 <= x <= width and 0 <= y <= d['height'],
                                            (mounting, portrait, stack, width, x, y))

    def test_the_azimuth_turns_the_compass_and_is_written_with_its_sign(self):
        _p, _s, d = drawn(azimuth=-12.)
        self.assertEqual(d['plan']['north']['angle'], 12.)
        self.assertEqual(measure(d, 'params.azimuth')['text'], '-12,0°')
        self.assertEqual(measure(d, 'params.azimuth')['value'], '-12,0')
        self.assertEqual(measure(d, 'params.gap')['text'], '0,02')

    def test_a_flush_table_follows_the_roof(self):
        params = layout.Params(mounting='coplanar', flush_row_gap=.3)
        roof = layout.Surface(tilt=30., azimuth=40.)
        d = typical.drawing(params, MODULE, {}, 45.5, 9.0, WIDTH, roof, azimuth=roof.azimuth)
        module = d['plan']['modules'][0]
        self.assertAlmostEqual(module['height'] / module['width'], MODULE.length * math.cos(math.pi/6) / MODULE.width)
        first, second = d['section']['tables']
        self.assertAlmostEqual(math.dist(first[1], second[0]) / math.dist(*first), params.flush_row_gap / MODULE.length)

    def test_oblique_flush_section_reports_the_inherited_roof_tilt(self):
        params = layout.Params(mounting='coplanar', flush_row_gap=.3)
        surface = layout.Surface(tilt=30., azimuth=40.)
        drawing = typical.drawing(params, MODULE, {}, 45.5, 9.0, WIDTH, surface, azimuth=0.)
        tilt = measure(drawing, 'surface_tilt')
        self.assertEqual(tilt['text'], '30,0°')
        self.assertFalse(tilt['editable'])
        self.assertIsNone(drawing['section']['arc'])
        self.assertIsNone(drawing['section']['sun'])

    def test_preview_matches_layout_and_3d_for_each_mounting_orientation_and_surface(self):
        ring = [(0., 0.), (32., 0.), (32., 30.), (0., 30.)]
        surfaces = (layout.Surface(), layout.Surface(8., 37.), layout.Surface(32., -62.))
        for mounting in sorted(layout.MOUNTINGS):
            for portrait in (True, False):
                for surface in surfaces:
                    for mode in ('sun', 'value', 'gcr'):
                        with self.subTest(mounting=mounting, portrait=portrait, surface=surface.tilt, mode=mode):
                            params = layout.Params(mounting=mounting, portrait=portrait, stack=2, tilt=18.,
                                                   azimuth=0., pitch_mode=mode, pitch=7., flush_row_gap=.23)
                            result = layout.compute(ring, surface, MODULE, params, lat=45.5, lon=9.)
                            self.assertGreater(len(result.rows), 1)
                            size = layout.Sizes.of(MODULE, params, result.tilt, surface=surface)
                            drawing = typical.drawing(params, MODULE, {}, 45.5, 9., 446, surface,
                                                      azimuth=result.azimuth)
                            side = drawing['section']
                            count = 2 if size.east_west else 1
                            # The 3D instance matrix gives each module's physical up-slope vector.
                            first_placed = result.modules[0]
                            slot = first_placed.slot // count * count
                            representative = [part for part in result.modules if part.rid == first_placed.rid
                                              and slot <= part.slot < slot + count and part.level == 0]
                            self.assertEqual(len(representative), count)
                            table = mesh.module_table(representative, size.along, size.across)
                            ex, ey = geo.facing_vector(result.azimuth)
                            for half, transform in enumerate(table):
                                back = 100 * (ex * transform[2] - ey * transform[10])
                                rise = -100 * transform[6]
                                (x0, y0), (x1, y1) = side['tables'][half * params.stack]
                                scale = math.dist((x0, y0), (x1, y1)) / math.hypot(back, rise)
                                self.assertAlmostEqual((x1 - x0) / scale, back, places=5)
                                self.assertAlmostEqual((y0 - y1) / scale, rise, places=5)
                            if size.flush:
                                self.assertIsNone(side['sun'])
                                self.assertEqual(measure(drawing, 'params.flush_row_gap')['text'],
                                                 i18n.number(result.clearance, 2))
                                self.assertEqual(bool(side['posts']), mounting == 'canopy')
                                if mounting != 'canopy' and surface.tilt:
                                    self.assertEqual(measure(drawing, 'surface_tilt')['text'],
                                                     i18n.number(surface.tilt, 1) + '°')
                            else:
                                self.assertEqual(measure(drawing, 'clearance')['text'],
                                                 i18n.number(result.clearance, 2))
                                pitch = 'params.pitch' if mode == 'value' and not size.east_west else 'pitch'
                                self.assertEqual(measure(drawing, pitch)['text'], i18n.number(result.pitch, 2))
                            frame = layout.row_frame(result.azimuth, size)
                            dx, dy = frame.to_plan(0., result.pitch)
                            first = side['tables'][0][0]
                            next_row = side['tables'][count * params.stack][0]
                            self.assertAlmostEqual((next_row[0] - first[0]) / scale, -(ex * dx + ey * dy), delta=.00051)
                            self.assertAlmostEqual((first[1] - next_row[1]) / scale, surface.z(dx, dy), delta=.00051)

    def test_pitch_shows_the_actual_span_and_edits_the_field(self):
        # The form suggests 3 m before the first write. The rows still meet at their edges.
        params = layout.Params(mounting='tilted_anchored', pitch_mode='value', pitch=0.)
        fields = {'params.pitch': dict(value=3., enabled=True), 'params.azimuth': dict(value=7.5, enabled=False),
                  'params.gap': dict(value=.02, enabled=True)}
        d = typical.drawing(params, MODULE, fields, 45.5, 9.0, WIDTH)
        self.assertEqual(measure(d, 'params.pitch')['value'], '3,00')
        depth = layout.Sizes.of(MODULE, params, params.tilt).depth
        self.assertEqual(measure(d, 'params.pitch')['text'], i18n.number(depth, 2))
        self.assertEqual(measure(d, 'params.azimuth')['text'], '+7,5°')
        self.assertFalse(measure(d, 'params.azimuth')['editable'])
        self.assertTrue(measure(d, 'params.gap')['editable'])
        self.assertFalse(measure(d, 'params.tilt')['editable'])     # not a field of this form

    def test_the_pitch_is_the_layouts_rule(self):
        params = replace(layout.Params(mounting='tilted_anchored', tilt=20.), pitch_mode='gcr', gcr=.4)
        d = typical.drawing(params, MODULE, {}, 45.5, 9.0, WIDTH)
        size = layout.Sizes.of(MODULE, params, 20.)
        self.assertEqual(measure(d, 'pitch')['value'], i18n.number(layout.spacing(size, params, 0., 45.5, 9.0)[1], 2))


if __name__ == '__main__':
    unittest.main()
