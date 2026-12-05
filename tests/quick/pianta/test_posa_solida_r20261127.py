"""Daniel's reports of 27/11/2026 (evening) on the laying of the modules: «queste cose devono essere gestite in modo
molto solido». Red tests of the plan PIANO_POSA_R00 (phase 1): each states an invariant the laying must keep
whatever the gesture, and fails on the code of today with the numbers of the report.

2. A sub-field converted to east-west in the panel laid its pairs on the places of the old rows: the pairs, twice as
   deep, lie on the next row (photo 01, 18 pairs over each other, up to 1,98 m2 each).
3. A module of other sizes on rows by hand moves the modules along the rows only: a deeper module lies on the next
   row, the outline of a sub-field drawn as modules no longer follows them, a module of one sub-field lies on the one
   beside it. «Choose the module of the project» does the same to every sub-field that follows it, without asking.
   The other sizes of what stands on a place (orientation, modules across) do the same.
   Modules moved by hand (the arrows) and sub-fields drawn over others lay modules on modules, unsaid.

The invariants (PIANO_POSA_R00, section 4): I1 no module on another, in its sub-field or another one; I2 every module
inside its room (the outline of a sub-field drawn as modules flush with them); I6 nothing lost without saying it.
Measured by the tests on their own (_fixtures). Each test waits for its package of the plan (P1, P2, P3), marked as
an expected failure until it is done: when one passes, the run says so («unexpected success») and its mark goes.

    python -m unittest quick.pianta.test_posa_solida_r20261127
"""
import math
import unittest

import _setup
from _fixtures import modules_on_modules, modules_out, outline_drift
from shapely.geometry import Polygon

from meridiana.app import jobs
from meridiana.app.session import ProjectSession
from meridiana.core.layout import manual
from meridiana.core.model import model
from meridiana.gui.backend.plan_edit import PlanEditor

setUpModule = _setup.keep_global_state

BIG = {"manufacturer": "Prova", "model": "2384 x 1303", "length": 2.384, "width": 1.303, "power_kw": 0.62}
SMALL = {"manufacturer": "Prova", "model": "1722 x 1134", "length": 1.722, "width": 1.134, "power_kw": 0.43}
SIX = 6 * 1.154 - 0.01          # six generic modules in portrait side by side, the gaps of the defaults


def project():
    """A gable house at 30 degrees (eaves on the long sides, the southern pitch from y 0 to 8) and a flat shed."""
    p = model.Project(name='Posa solida')
    p.site = model.Site(lat=45.52, lon=9.04, address='Rho (MI)')
    p.buildings.append(model.Building(id='b1', name='Casa', height=6.0,
                                      footprint=[[0, 0], [24, 0], [24, 16], [0, 16]],
                                      roof=model.Roof(type='gable', tilt=30.0)))
    p.buildings.append(model.Building(id='b2', name='Capannone', height=8.0,
                                      footprint=[[30, 0], [60, 0], [60, 20], [30, 20]]))
    p.modules['big'], p.modules['small'] = dict(BIG), dict(SMALL)
    return p


class Laying(unittest.TestCase):
    def setUp(self):
        self.session = ProjectSession(project())
        self.editor = PlanEditor(self.session)

    # the gestures, through the window's own backends

    def do(self, command):
        out = self.editor.apply_command(command)
        errors = [r['message'] for r in out or [] if r.get('type') == 'error']
        if errors:
            raise ValueError('; '.join(errors))
        return out

    def lay(self):
        self.session.results, self.session.layout_keys = jobs.layout_of(self.session.project)[:2]
        return self.session.results

    def drawn(self, ring):
        """A sub-field drawn as modules (the «Layout» tool, R445)."""
        self.do(dict(type='polygon', tool='subfield', ring=[list(q) for q in ring], spec={}))
        self.lay()
        return self.session.project.subfields[-1].id

    def on_pitch(self, rows=3):
        depth = rows * (2.278 + 0.02) * math.cos(math.radians(30)) - 0.01
        return self.drawn([[1, 0.5], [1 + SIX, 0.5], [1 + SIX, 0.5 + depth], [1, 0.5 + depth]])

    def on_flat(self, x0=33.0, depth=9.0):
        return self.drawn([[x0, 2], [x0 + SIX, 2], [x0 + SIX, 2 + depth], [x0, 2 + depth]])

    def by_hand(self):
        """An area laid automatically, then taken by hand."""
        self.do(dict(type='polygon', tool='subfield', ring=[[33, 2], [45, 2], [45, 14], [33, 14]],
                     spec={'fill': 'area'}))
        sfid = self.session.project.subfields[-1].id
        self.session.edit('fill', manual.fill(self.session.project, sfid, True))
        self.lay()
        self.session.edit('take', manual.take(self.session.project, sfid, self.session.results.get(sfid)))
        self.lay()
        return sfid

    def panel(self, sfid, key, value, answer='adapt'):
        """A field of the sub-field's panel (the Plant's, R523), the question about the rows answered."""
        from meridiana.gui.backend.properties import PropertiesBackend
        panel = PropertiesBackend(self.session, None, defaults=True)
        self.addCleanup(panel.close)
        self.notices = []
        panel.notice.connect(self.notices.append)
        self.session.select('subfield', sfid)
        panel.refresh()
        if key == 'module':
            panel.set_modules([sfid], value, {})
        else:
            panel.commit(key, value)
        if panel._confirmation:
            panel.confirm('accept' if panel._confirmation.get('action') == 'convert' else answer)
        self.lay()

    # the invariants, measured by the tests on their own (_fixtures)

    def assert_none_on_another(self):
        """I1: no module on another, in its sub-field or in another one."""
        over = modules_on_modules(self.session.project, self.session.results)
        self.assertEqual([], over, f'{len(over)} pairs of modules on each other')

    def assert_inside(self, sfid):
        """I2, I3: the modules in their room; drawn as modules, the outline of the sub-field flush with them."""
        p = self.session.project
        sf = next(s for s in p.subfields if s.id == sfid)
        self.assertEqual([], modules_out(p, sf, self.session.results[sfid]), 'modules out of their room')
        self.assertLess(outline_drift(p, sf), 0.01, 'the outline of a sub-field drawn as modules no longer follows them')

    def assert_solid(self, *sfids):
        self.assert_none_on_another()
        for sfid in sfids:
            self.assert_inside(sfid)


class ConvertedToEastWest(Laying):
    """Report 2, photo 01."""

    def test_a_sub_field_drawn_on_a_pitch_converted_lays_no_pair_on_another(self):
        # the house's pitch slopes 30°, more than the slope limit of east-west pairs (Daniel 28/11/2026, D5, 10° by
        # default): refused with the reason, nothing changed; with the limit raised, converted inside its outline
        sfid = self.on_pitch()
        before = len(self.session.results[sfid].modules)
        self.panel(sfid, 'params.mounting', 'east_west')
        self.assertEqual('coplanar', self.session.project.fill_params(self.session.project.subfields[-1]).mounting)
        self.assertEqual(len(self.session.results[sfid].modules), before)
        self.session.edit('limit', lambda p: p.layout_defaults.update(slope_limit=35.0))
        self.panel(sfid, 'params.mounting', 'east_west')
        self.assertEqual('east_west', self.session.project.fill_params(self.session.project.subfields[-1]).mounting)
        self.assert_solid(sfid)

    def test_a_sub_field_drawn_on_a_flat_roof_converted_lays_no_pair_on_another(self):
        sfid = self.on_flat()
        self.panel(sfid, 'params.mounting', 'east_west')
        self.assert_solid(sfid)

    def test_rows_by_hand_converted_lay_no_pair_on_another(self):
        sfid = self.by_hand()
        self.panel(sfid, 'params.mounting', 'east_west')
        self.assert_solid(sfid)

    def test_the_east_west_tool_in_a_laid_sub_field_loses_nothing_unsaid(self):
        # I6: one east-west row drawn in a sub-field of 18 coplanar modules took the 18 away with no word
        sfid = self.on_pitch()
        before = len(self.session.results[sfid].modules)
        sf = self.session.project.subfields[-1]
        x0, y0, _x1, _y1 = Polygon(sf.ring).bounds
        try:
            self.do(dict(type='row', start=[x0 + 0.1, y0 + 0.05], end=[x0 + 4, y0 + 0.05], tool='east_west'))
        except ValueError:
            return                      # refused, with the reason: nothing lost
        self.lay()
        self.assertGreaterEqual(len(self.session.results[sfid].modules), before)
        self.assert_solid(sfid)


class OtherModule(Laying):
    """Report 3."""

    def test_a_bigger_module_on_a_sub_field_drawn_on_a_pitch(self):
        sfid = self.on_pitch()
        self.panel(sfid, 'module', 'big', 'adapt')
        self.assert_solid(sfid)

    def test_a_bigger_module_on_a_sub_field_drawn_on_a_flat_roof(self):
        sfid = self.on_flat()
        self.panel(sfid, 'module', 'big', 'adapt')
        self.assert_solid(sfid)

    def test_what_a_bigger_module_takes_out_is_said_with_its_number(self):
        # D3 (Daniel 28/11/2026): what no longer fits goes, and the status bar says how many
        sfid = self.on_flat(x0=60.0 - SIX - 0.001)                  # against the shed's East edge
        before = len(self.session.results[sfid].modules)
        self.panel(sfid, 'module', 'big', 'adapt')
        gone = before - len(self.session.results[sfid].modules)
        self.assertGreater(gone, 0)
        self.assertEqual(len(self.notices), 1)
        self.assertIn(str(gone), self.notices[0])
        self.assert_solid(sfid)

    def test_a_smaller_module_keeps_the_outline_on_the_modules(self):
        sfid = self.on_pitch()
        self.panel(sfid, 'module', 'small', 'adapt')
        self.assert_solid(sfid)

    def test_laid_again_a_sub_field_drawn_as_modules_stays_its_modules(self):
        # «Lay the sub-field again» in the question: the sub-field drawn as modules became an area laid with an edge
        # band inside its own outline: 18 modules became 10 on the pitch
        sfid = self.on_pitch()
        self.panel(sfid, 'module', 'big', 'again')
        sf = self.session.project.subfields[-1]
        self.assertTrue(sf.flush and sf.manual, 'a sub-field drawn as modules is gridded again, as «Lay again»')
        self.assert_solid(sfid)

    def test_the_project_module_changes_every_following_sub_field_soundly(self):
        a, b = self.on_pitch(), self.on_flat()
        self.session.edit('module', lambda p: manual.project_module(p, 'big', p.modules['big']))
        self.lay()
        self.assert_solid(a, b)

    def test_a_bigger_module_does_not_reach_the_sub_field_beside(self):
        a = self.on_flat(depth=3.0)
        self.on_flat(33.0 + SIX + 0.05, depth=3.0)
        self.panel(a, 'module', 'big', 'adapt')
        self.assert_none_on_another()


class OtherSizesOnAPlace(Laying):
    """What stands on a place changes with the orientation and the modules across, as with the module."""

    def test_landscape(self):
        sfid = self.on_flat()
        self.panel(sfid, 'params.portrait', False)
        self.assert_solid(sfid)

    def test_two_modules_across(self):
        sfid = self.on_flat()
        self.panel(sfid, 'params.stack', 2)
        self.assert_solid(sfid)


class ModulesOnModules(Laying):
    """By hand: a module moved, a sub-field drawn."""

    def test_a_module_moved_onto_its_neighbour_is_refused(self):
        sfid = self.by_hand()
        r = self.session.results[sfid]
        with self.assertRaises(ValueError):
            self.session.edit('move', manual.move_module(self.session.project, sfid, r.modules[0].key, 0.6, 0.0, r))

    def test_a_sub_field_drawn_over_another_lays_no_module_on_its_modules(self):
        self.on_flat(depth=6.0)
        try:
            self.drawn([[36, 4], [36 + SIX, 4], [36 + SIX, 10], [36, 10]])
        except ValueError:
            return                      # refused with the reason
        self.assert_none_on_another()


if __name__ == '__main__':
    unittest.main()
