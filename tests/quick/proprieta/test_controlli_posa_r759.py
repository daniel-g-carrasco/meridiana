"""Daniel 27/11/2026, point 8: every control of the layout, gaps and pitch, from the panel (PropertiesBackend.commit,
the call of Enter and of leaving the field), with a measure that only the control can explain; and the cases where a
control cannot act, said as such. The calculations behind them have their own tests in nucleo (test_layout,
test_placement, test_target_r22): here the panel's way to them, and the geometry after.

A rectangle on a flat roof, rows facing South (the rows run East, x along, y across).

    python -m unittest quick.proprieta.test_controlli_posa_r759
"""
import math
import unittest

import _setup

from meridiana.app import jobs
from meridiana.app.session import ProjectSession
from meridiana.core.model import model

setUpModule = _setup.keep_global_state

RING = [[2, 2], [20, 2], [20, 14], [2, 14]]


def project():
    p = model.Project(name='Controlli di posa')
    p.site = model.Site(lat=45.52, lon=9.04, address='Rho (MI)')
    p.buildings.append(model.Building(id='b1', name='Capannone', height=8.0,
                                      footprint=[[0, 0], [40, 0], [40, 30], [0, 30]]))
    sf = model.SubField(id='s1', name='Sud', building='b1', filled=True, ring=[list(q) for q in RING],
                        params={'mounting': 'tilted_anchored', 'alignment': 'aligned', 'azimuth': 0.0})
    p.subfields.append(sf)
    return p


class Controls(unittest.TestCase):
    def setUp(self):
        from meridiana.gui.backend.properties import PropertiesBackend
        self.session = ProjectSession(project())
        self.panel = PropertiesBackend(self.session)
        self.addCleanup(self.panel.close)
        self.lay()
        self.session.select('subfield', 's1')
        self.panel.refresh()

    def lay(self):
        self.session.results, self.session.layout_keys = jobs.layout_of(self.session.project)[:2]

    def commit(self, key, value):
        self.panel.refresh()
        done = self.panel.commit(key, value)
        self.lay()
        return done

    @property
    def result(self):
        return self.session.results['s1']

    def boxes(self):
        out = []
        for m in self.result.modules:
            xs, ys = [c[0] for c in m.corners], [c[1] for c in m.corners]
            out.append((min(xs), max(xs), min(ys), max(ys)))
        return sorted(out, key=lambda b: (round(b[2], 2), b[0]))

    def lines(self):
        found = {}
        for b in self.boxes():
            found.setdefault(round(b[2], 2), []).append(b)
        return [found[k] for k in sorted(found)]

    def gaps_in_line(self):
        return sorted({round(n[0] - p[1], 3) for line in self.lines() for p, n in zip(line, line[1:], strict=False)})

    def test_between_modules(self):
        self.assertEqual(self.gaps_in_line(), [0.02])
        self.assertTrue(self.commit('params.gap', 0.5))
        self.assertEqual(self.gaps_in_line(), [0.5])

    def test_from_the_edge_of_the_area(self):
        def margin():
            return round(min(min(b[0] - 2, 20 - b[1], b[2] - 2, 14 - b[3]) for b in self.boxes()), 3)
        self.assertGreaterEqual(margin(), 0.5 - 1e-3)        # the default, 0,50 m
        self.assertTrue(self.commit('params.edge', 1.5))
        self.assertGreaterEqual(margin(), 1.5 - 1e-3)
        self.assertLess(margin(), 1.5 + 1.2, 'no more than the room a module leaves')

    def test_tables_and_between_tables(self):
        before = [m.corners for m in self.result.modules]
        self.assertTrue(self.commit('params.table_gap', 0.8))
        self.assertEqual([m.corners for m in self.result.modules], before,
                         'with continuous rows the gap between tables cannot act')
        self.assertTrue(self.commit('params.table_modules', 3))
        self.assertEqual(self.gaps_in_line(), [0.02, 0.8])
        for line in self.lines():
            wide = [i for i, (p, n) in enumerate(zip(line, line[1:], strict=False)) if n[0] - p[1] > 0.5]
            self.assertTrue(all((i + 1) % 3 == 0 for i in wide), 'a table of three, then the gap')

    def test_pitch_as_a_value_and_as_a_ratio(self):
        self.assertTrue(self.commit('params.pitch_mode', 'value'))
        self.assertTrue(self.commit('params.pitch', 4.0))
        fronts = sorted({round(b[2], 3) for b in self.boxes()})
        self.assertAlmostEqual(fronts[1] - fronts[0], 4.0, places=2)
        self.assertTrue(self.commit('params.pitch_mode', 'gcr'))
        self.assertTrue(self.commit('params.gcr', 0.6))
        fronts = sorted({round(b[2], 3) for b in self.boxes()})
        across = self.project_module().length            # portrait: the module's length across the row
        self.assertAlmostEqual(across / (fronts[1] - fronts[0]), 0.6, places=2)

    def project_module(self):
        p = self.session.project
        return p.module_of(p.subfields[0])

    def test_pitch_from_the_sun_follows_the_tilt(self):
        fronts = sorted({round(b[2], 3) for b in self.boxes()})
        low = fronts[1] - fronts[0]
        self.assertTrue(self.commit('params.tilt', 25.0))
        fronts = sorted({round(b[2], 3) for b in self.boxes()})
        self.assertGreater(fronts[1] - fronts[0], low + 0.5, 'a steeper module casts a longer shadow')

    def test_power_asked(self):
        power = self.project_module().power_kw
        self.assertTrue(self.commit('params.target_kwp', 10 * power))
        self.assertEqual(self.result.count, 10)

    def test_alignment_on_a_shape_that_tells_them_apart(self):
        # nucleo.test_placement's trapezoid, whose rows have free lengths only one origin serves at once
        self.session.edit('trapezoid', lambda p: setattr(p.subfields[0], 'ring', [
            [x + 2, y + 2] for x, y in ((0, 2.6), (16.2, 0), (20.0, 21.2), (0.6, 22.0))]))
        self.lay()
        step = self.project_module().width + 0.02

        def residues():
            return {round(round((b[0] - 2) % step, 3) % round(step, 3), 2) for b in self.boxes()}
        self.assertEqual(len(residues()), 1, 'aligned: one grid of columns')
        aligned = self.result.count
        for way in ('staggered', 'free'):
            with self.subTest(way=way):
                self.assertTrue(self.commit('params.alignment', way))
                self.assertGreater(len(residues()), 1, 'the columns no longer one grid')
                self.assertGreaterEqual(self.result.count, aligned)

    def test_out_of_the_obstacles_shadows(self):
        self.session.edit('chimney', lambda p: p.exclusions.append(model.ExclusionItem(
            id='e1', ring=[[10, 0.2], [12, 0.2], [12, 1.8], [10, 1.8]], kind='plant', building='b1', height=4.0)))
        self.lay()
        count = self.result.count
        self.assertTrue(self.commit('params.shade_free', True))
        self.assertLess(self.result.count, count, 'the modules in the chimney shadow go')

    def test_gap_along_the_slope_shows_only_with_a_table_of_two(self):
        self.panel.refresh()
        self.assertIsNone(self.panel.field('params.stack_gap'))
        self.assertTrue(self.commit('params.stack', 2))
        self.assertIsNotNone(self.panel.field('params.stack_gap'))
        self.assertTrue(self.commit('params.stack_gap', 0.3))
        ys = sorted({round(c, 3) for m in self.result.modules if m.rid == self.result.modules[0].rid
                     for c in (min(q[1] for q in m.corners), max(q[1] for q in m.corners))})
        tilt = math.radians(self.session.project.fill_params(self.session.project.subfields[0]).tilt)
        self.assertTrue(any(abs((b - a) - 0.3 * math.cos(tilt)) < 2e-3 for a, b in zip(ys, ys[1:], strict=False)),
                        ys)

    def test_the_defaults_move_no_sub_field(self):
        from meridiana.gui.backend.properties import PropertiesBackend
        before = self.session.snapshot()
        defaults = PropertiesBackend(self.session, defaults=True)
        self.addCleanup(defaults.close)
        self.session.select('site', '')
        defaults.refresh()
        self.assertTrue(defaults.commit('params.gap', 0.4))
        self.assertEqual(self.session.project.layout_defaults['params']['gap'], 0.4)
        after = model.Project.from_json(self.session.snapshot())
        self.assertEqual(after.subfields[0].params, model.Project.from_json(before).subfields[0].params)


if __name__ == '__main__':
    unittest.main()
