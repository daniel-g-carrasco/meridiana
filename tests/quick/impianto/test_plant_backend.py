"""Real session edits, immutable workers and electrical observations."""
import copy
import time
import unittest

import _setup  # noqa: F401  isolate the user's profile before loading Qt
from _fixtures import capannone, inverter_record
from PySide6.QtCore import QThreadPool
from PySide6.QtWidgets import QApplication

from meridiana.app import jobs
from meridiana.app.session import ProjectSession
from meridiana.core.energy import plant, system
from meridiana.gui.backend.plant import PlantBackend


class PlantBackendTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])
        cls.project = capannone()
        cls.results, cls.keys, _ = jobs.layout_of(cls.project)

    def setUp(self):
        self.session = ProjectSession(copy.deepcopy(self.project))
        self.session.results, self.session.layout_keys = self.results, self.keys
        self.backend = PlantBackend(self.session)
        self.addCleanup(self.backend.close)
        self.wait()

    def wait(self):
        until = time.monotonic() + 30
        while self.backend.busy and time.monotonic() < until:
            self.app.processEvents()
            time.sleep(.005)  # wait: a breath between two looks at the condition, so the workers' threads run
        self.app.processEvents()
        self.assertFalse(self.backend.busy, self.backend.message)

    def wired(self):
        self.backend.addInverter(inverter_record())
        self.wait()
        keys = [f's1/{m.key}' for m in self.results['s1'].modules][:20]
        self.backend.commitString(1, 1, keys, -1)
        self.wait()
        return keys

    def test_r118_add_never_proposes_and_same_model_increments(self):
        self.backend.addInverter(inverter_record())
        self.backend.addInverter(inverter_record())
        self.wait()
        self.assertEqual(self.session.project.energy['inverters'][0]['count'], 2)
        self.assertEqual(self.backend.runs(), [])
        self.assertEqual(len(self.backend.units), 2)

    def test_r298_card_lines_and_electrical_bars_match_widgets(self):
        # the bars and the lines the Widgets drew for the same plant (recorded on 10/11/2026)
        from quick.aiuti import riferimenti
        self.wired()
        bars = self.backend.strings[0]['bars']
        riferimenti.check(self, {'bars': [(b['label'], b['text'], b['low'], b['high'], b['state']) for b in bars],
                                 'lines': self.backend.units[0]['lines']})

    def test_r297_move_rename_remove_keep_physical_strings_and_undo(self):
        keys = self.wired()
        self.backend.addInverter(inverter_record(model='Second'))
        self.wait()
        self.backend.assignSubfield('s1', 1, 2)
        self.backend.renameUnit(1, 'Roof')
        self.backend.moveUnit(1, 1)
        self.wait()
        self.assertEqual(self.backend.runs()[0]['inverter'], 2)
        self.assertEqual(self.backend.runs()[0]['modules'], keys)
        def target():
            sf = self.backend.subfields[0]
            return sf['inverter'], sf['mppt']
        self.assertEqual(target(), (2, 2))
        self.backend.removeUnit(2, False)
        self.wait()
        self.assertEqual(self.backend.runs()[0]['inverter'], 0)
        self.assertEqual(target(), (0, 0))
        self.backend.undo()
        self.wait()
        self.assertEqual(self.backend.units[1]['name'], 'Roof')
        self.assertEqual(target(), (2, 2))
        self.backend.setCount(0, 2)
        self.wait()
        self.assertEqual(target(), (3, 2))
        self.assertEqual(self.backend.runs()[0]['inverter'], 3)

    def test_panel_title_after_disconnecting_a_string_and_selecting_two_subfields(self):
        from meridiana.gui.backend.plant_part import PlantPanels
        from meridiana.i18n import _
        panels = PlantPanels(self.backend, None)
        self.addCleanup(panels.close)
        self.wired()
        self.backend.removeUnit(1, False)
        self.wait()
        self.backend.selectString(0)
        self.assertEqual(panels.heading, _('String {name}').format(name='?.1') + ' · ' + _('Without an input'))
        self.backend.selectString(-1)
        self.session.edit('Second sub-field', lambda p: p.add_subfield(
            p.new_subfield('s2', 'East', [[1, 1], [4, 1], [4, 4], [1, 4]], 'b1', None)))
        self.session.select_many('subfield', ['s1', 's2'])
        self.assertEqual(panels.heading, _('{n} sub-fields selected').format(n=2))

    def test_r115_moves_reverses_deletes_and_restores_string(self):
        keys = self.wired()
        self.backend.reverseString(0)
        self.backend.moveString(0, 1, 2)
        self.wait()
        self.assertEqual(self.backend.runs()[0]['modules'], keys[::-1])
        self.assertEqual(self.backend.runs()[0]['mppt'], 2)
        self.backend.deleteString(0)
        self.wait()
        self.assertEqual(self.backend.runs(), [])
        self.backend.undo()
        self.wait()
        self.assertEqual(self.backend.runs()[0]['modules'], keys[::-1])

    def test_checks_match_core_including_voltage_current_sources(self):
        self.wired()
        expected = plant.build(self.session.project, self.results)
        got = self.backend.strings[0]
        self.assertEqual(got['state'], expected.strings[0].state)
        self.assertEqual(got['voltages'], plant.voltages(expected.strings[0]))
        self.assertEqual(got['checks'], [dict(key=c.key, label=c.label, detail=c.detail,
                                           level=c.level, source=c.source)
                                        for c in expected.strings[0].plan.checks])

    def test_invalid_connection_cannot_change_project(self):
        self.wired()
        before = self.session.snapshot()
        self.assertFalse(self.backend.moveString(0, 99, 99))
        self.assertEqual(before, self.session.snapshot())
        self.assertTrue(self.backend.message)

    def test_r396_no_dot_without_previous_result_and_certain_stale_only(self):
        self.assertFalse(self.backend.calculateDirty)
        self.assertFalse(self.backend.layoutDirty)
        generation = self.session.energy_asked()
        self.session.energy_done(generation, {'fixture': True})
        self.assertFalse(self.backend.calculateDirty)
        self.backend.setEnergy('dc_ac_ratio', 1.2)
        self.assertTrue(self.backend.calculateDirty)
        self.backend.undo()
        self.assertFalse(self.backend.calculateDirty)
        self.session.edit('Tilt', lambda p: p.subfields[0].params.update(tilt=17))
        self.assertTrue(self.backend.layoutDirty)
        self.assertTrue(self.backend.calculateDirty)
        self.backend.undo()
        self.assertFalse(self.backend.layoutDirty)
        self.assertFalse(self.backend.calculateDirty)

    def test_storage_apply_is_atomic_and_invalid_keeps_old(self):
        patch = {'battery': {'manufacturer': 'Fixture', 'model': 'AC', 'coupling': 'ac',
                            'usable_energy_kwh': 10, 'max_charge_power_w': 5000,
                            'max_discharge_power_w': 5000, 'round_trip_efficiency_pct': 90,
                            'efficiency_basis': 'ac_round_trip'},
                 'battery_units': 1, 'storage_coupling': 'ac', 'storage_inverter': {},
                 'storage_efficiency_pct': None}
        self.assertTrue(self.backend.applyStorage(patch))
        before = self.session.snapshot()
        self.assertFalse(self.backend.applyStorage(dict(patch, battery_units=0)))
        self.assertEqual(before, self.session.snapshot())
        self.backend.removeStorage()
        self.assertFalse(self.session.project.economics['battery'])
        self.backend.undo()
        self.assertEqual(self.session.project.economics['battery'], patch['battery'])

    def test_no_catalogue_inverter_explains_the_missing_limits_and_preserves_the_layout(self):
        before = self.session.snapshot()
        self.backend.propose({'strategy': 'serpentine', 'replace': True})
        self.wait()
        self.assertIn('MPPT', self.backend.message)
        self.assertFalse(self.backend.runs())
        self.assertEqual(before, self.session.snapshot())

    def test_not_enough_inputs_does_not_replace_the_design_with_a_partial_result(self):
        self.wired()
        before = self.session.snapshot()
        expected = plant.proposal(self.session.project, self.results, strategy='serpentine')
        self.assertTrue(expected.left and expected.strings and expected.search_reason)
        self.backend.propose({'strategy': 'serpentine', 'replace': True})
        self.wait()
        self.assertEqual(self.backend.message, expected.search_reason)
        self.assertEqual(before, self.session.snapshot())

    def enough_inputs(self):
        # 128 generic modules, at most two parallels per tracker without a known series fuse.
        self.backend.addInverter(inverter_record(ac_power_nominal_w=60000, mppt_count=4,
                                                 dc_current_max_per_mppt_a=[30]*4,
                                                 dc_isc_max_per_mppt_a=[40]*4))

    def test_async_proposal_matches_core_and_preserves_snapshot(self):
        self.enough_inputs()
        self.wait()
        before = self.session.snapshot()
        expected = plant.proposal(self.session.project, self.results, strategy='serpentine')
        self.backend.propose({'strategy': 'serpentine', 'replace': True})
        self.assertEqual(before, self.session.snapshot())
        self.wait()
        self.assertTrue(expected.search_complete)
        self.assertFalse(expected.search_reason)
        self.assertEqual(self.backend.runs(), plant.runs_of(expected))
        self.backend.undo()
        self.wait()
        self.assertEqual(self.session.snapshot(), before)

    def test_r598_meridianas_strings_written_down_only_for_the_project_they_were_made_of(self):
        # the plant comes from its job (app/plant_job.py) and is taken in pieces of the window's turns: the last one
        # writes Meridiana's strings down (amend), and only when the project is still the one the plant was made of
        self.enough_inputs()
        self.wait()
        asks = []
        ask, self.backend.builds.ask = self.backend.builds.ask, lambda: asks.append(True)    # no job meanwhile
        self.addCleanup(setattr, self.backend.builds, 'ask', ask)
        self.session.edit('auto', lambda p: p.energy.__setitem__('strings', {'auto': True}))

        def made():
            s = self.session
            return s.photo(), dict(s.layout_keys), s.energy, s.state_key()
        state = plant.build(self.session.project, self.session.good_results())
        self.assertTrue(state.auto and state.search_complete and state.strings)
        stale = made()
        self.session.edit('Rename', lambda p: setattr(p, 'name', p.name + ' moved on'))
        self.wait()
        before, count = self.session.snapshot(), len(asks)
        self.backend._adopt(state, stale)
        self.assertEqual(self.session.snapshot(), before, 'an answer of before writes nothing')
        self.assertTrue(self.backend.busy, 'the plant of the project now is asked instead')
        self.wait()
        self.assertGreater(len(asks), count)
        self.assertEqual(self.backend.runs(), [])
        self.backend._adopt(state, made())
        self.assertEqual(self.backend.runs(), plant.runs_of(state), "of the project in hand: Meridiana's strings")

    def test_cancelled_search_cannot_apply_late_result(self):
        self.wired()
        before = self.session.snapshot()
        self.backend.propose({'strategy': 'rows', 'replace': True})
        self.backend.cancelSearch()
        QThreadPool.globalInstance().waitForDone(30000)
        self.app.processEvents()
        self.assertEqual(self.session.snapshot(), before)

    def test_stale_sizing_and_proposal_return_after_project_edit_without_applying(self):
        """R731: the search runs in the layout's process (app/plant_search_job.py), its row in the one bar at once; a
        result that comes after an edit of the project is not applied. The result reaches the page only on the window's
        turn (Center.pump), so the edit made right after the start always comes before it."""
        for kind in ('sizing', 'proposal'):
            with self.subTest(kind=kind):
                self.wired()
                if kind == 'sizing':
                    self.backend.startSizing('Acme', [inverter_record()])
                else:
                    self.backend.propose({'replace': True})
                self.assertTrue(self.backend.searching)
                rows = self.backend.builds.center.rows()
                title = 'Choice of the inverters' if kind == 'sizing' else 'Proposal of the strings'
                self.assertIn(title, [r['title'] for r in rows], "the sign in the bar, at once")
                self.assertEqual(self.backend.builds.center.find(rows[-1]['id']).kind.where, 'process')
                self.session.edit('Rename', lambda p: setattr(p, 'name', p.name + ' changed'))
                expected = self.session.snapshot()
                self.wait()
                self.assertEqual(expected, self.session.snapshot())
                self.assertIn('changed', self.backend.message)
                self.assertNotIn(title, [r['title'] for r in self.backend.builds.center.rows()])

    def test_r731_cancel_from_the_bar_ends_the_search(self):
        self.wired()
        before = self.session.snapshot()
        self.backend.startSizing('Acme', [inverter_record()])
        center = self.backend.builds.center
        row = next(r for r in center.rows() if r['title'] == 'Choice of the inverters')
        self.assertTrue(row['cancellable'])
        center.cancel(center.find(row['id']))
        self.assertFalse(self.backend.searching)
        self.wait()
        self.assertEqual(self.session.snapshot(), before)

    def test_optimizer_edit_and_explicit_groups_have_checks_and_one_undo(self):
        from meridiana.data import catalog
        inv = next(r for r in catalog.search('inverters', manufacturer='SolarEdge', limit=None) if r['model'] == 'SE50K')
        self.backend.addInverter(inv)
        self.wait()
        # With no module ratings in this fixture an automatic choice would be unsafe.
        opt = next(r for r in catalog.search('optimizers', manufacturer='SolarEdge', limit=None) if r['model'] == 'S1000')
        self.backend.setOptimizer(0, opt, 2)
        self.wait()
        self.assertTrue(self.backend.units[0]['optimized'])
        keys = [f's1/{m.key}' for m in self.results['s1'].modules][:40]
        self.backend.commitString(1, 1, keys, -1)
        self.wait()
        before = self.session.snapshot()
        self.assertTrue(self.backend.setOptimizerGroups(0, [1] * 40))
        self.wait()
        self.assertEqual(self.backend.runs()[0]['optimizer_group_sizes'], [1] * 40)
        self.assertFalse(self.backend.setOptimizerGroups(0, [3] * 13 + [1]))
        self.backend.undo()
        self.wait()
        self.assertEqual(before, self.session.snapshot())

    def test_a_change_of_the_optimizers_is_a_job_with_its_row_and_its_sentence(self):
        # R731, action 14 (form B): from the change to the plant in hand the optimizers are in progress (the row of the
        # plant's job under the inverter's optimizers and in the status bar, slot plant_optimizers), not changed again,
        # and at the end one sentence in the status bar
        from meridiana.data import catalog
        from meridiana.gui.backend.plant import OPTIMIZERS_SLOT
        inv = next(r for r in catalog.search('inverters', manufacturer='SolarEdge', limit=None) if r['model'] == 'SE50K')
        self.backend.addInverter(inv)
        self.wait()
        told = []
        self.backend.builds.center.tell = told.append
        self.assertEqual(self.backend.optimizing, -1)
        before = self.session.snapshot()
        self.backend.setOptimizerPer(0, 2)
        self.assertEqual(self.backend.optimizing, 0)
        self.backend.setOptimizerPer(0, 1)                  # not again while the first is in progress
        self.app.processEvents()
        self.assertIn(OPTIMIZERS_SLOT, {r['slot'] for r in self.backend.builds.center.rows()})
        self.wait()
        self.assertEqual(self.backend.optimizing, -1)
        self.assertEqual(system.inverter_entries(self.session.project.energy)[0]['per_optimizer'], 2)
        self.assertEqual(len(told), 1)
        self.assertTrue(told[0].startswith('Inverter 1. '), told)
        self.assertNotEqual(before, self.session.snapshot())
        self.backend.setOptimizerPer(0, 2)                  # no change, no job: nothing stays in progress
        self.assertEqual(self.backend.optimizing, -1)

    def test_sweep_complete_and_each_strategy_preserve_existing_strings(self):
        keys = self.wired()
        before = copy.deepcopy(self.backend.runs()[0])
        for strategy in plant.strategy_names():
            with self.subTest(strategy=strategy):
                self.backend.propose({'strategy': strategy, 'replace': False, 'only': keys})
                self.wait()
                self.assertEqual(self.backend.runs()[0], before)

    def test_empty_redraw_deletes_and_overlapping_draw_remaps_selection(self):
        keys = self.wired()
        self.backend.commitString(1, 2, keys, -1)
        self.wait()
        self.assertEqual(len(self.backend.runs()), 1)
        self.assertEqual(self.backend.selected, 0)
        self.backend.commitString(1, 2, [], 0)
        self.wait()
        self.assertEqual(self.backend.runs(), [])


if __name__ == '__main__':
    unittest.main()


class PlantSignalsTest(PlantBackendTest):
    """The signals of the backend by family (06/11/2026, the Quick's slowness): one edit gives one `dataChanged` for
    the lists of the strings and one `changed` after it, not four or five, and a selection gives none of them."""

    def setUp(self):
        super().setUp()
        self.counts = {}
        for name in ('changed', 'dataChanged', 'stateChanged', 'projectChanged', 'selectionChanged'):
            getattr(self.backend, name).connect(lambda name=name: self.counts.__setitem__(name, self.counts.get(name, 0) + 1))

    def test_one_data_signal_for_one_edit_and_one_changed_after_it(self):
        self.backend.addInverter(inverter_record())
        self.wait()
        self.assertEqual(self.counts.get('dataChanged'), 1, self.counts)
        self.assertEqual(self.counts.get('changed'), self.counts.get('stateChanged'), self.counts)
        self.assertLessEqual(self.counts.get('changed'), 3, self.counts)
        self.assertEqual(len(self.backend.units), 1)

    def test_a_selection_moves_no_list(self):
        self.session.select('subfield', 's1')
        self.app.processEvents()
        self.app.processEvents()
        self.assertNotIn('dataChanged', self.counts)
        self.assertNotIn('changed', self.counts)
