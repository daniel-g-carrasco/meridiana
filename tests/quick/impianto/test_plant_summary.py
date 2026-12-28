"""R419: the summary in the Plant's bar follows the gestures, says what the plant says, and shows the selection without
moving. Only the words and counts of the backend: the QML computes nothing."""
import statistics
import os
import tempfile
import time
import unittest
from pathlib import Path

import _setup
from meridiana import i18n
from meridiana.app import jobs
from meridiana.gui.application import QuickWindow, create_app
from meridiana.gui.backend import plant_summary as summary
from quick import confini
from quick.gestures import item, pump, wait_for
from quick.aiuti.differential import connected_fixture
from quick.aiuti.finestra_libera import settled

setUpModule = _setup.keep_global_state

# Offscreen, Qt Quick's threaded render loop dies with an access violation while a job imports pvlib or fits a module
# (8 runs out of 8; 0 out of 8 with the basic loop; real windows not seen to: docs/quick/r14-impianto-esito.md).
if os.environ.get('QT_QPA_PLATFORM') == 'offscreen':
    os.environ.setdefault('QSG_RENDER_LOOP', 'basic')


def values(columns):
    return {r['label']: r['value'] for c in columns for r in c['rows']}


class ModuleTips(unittest.TestCase):
    def test_an_unrated_unit_is_shown_without_a_partial_ac_total(self):
        from meridiana.core.model import model
        from meridiana.gui.backend import plant_presenter

        project = model.Project(name="Lab")
        project.energy = {"inverters": [{"record": {"model": "DS3", "ac_power_max_va": 880}},
                                        {"record": {"model": "Lab 6", "ac_power_nominal_w": 6000}}]}
        state = summary.core.build(project, groups=[])
        view = plant_presenter.present(state, project)
        self.assertEqual(view["ratio"], "?")
        self.assertFalse(view["offTarget"])
        self.assertNotIn("kW AC", view["total"])
        self.assertIn("DS3", view["totalTip"])
        self.assertEqual([u["card"] for u in view["units"]], [True, True])
        self.assertEqual(view["units"][1]["power"], "?")
        figures = {r["key"]: r for r in summary.totals(project, {}, state, summary.Connected(state, project))}
        self.assertEqual(figures["inverters"]["figure"], "?")
        self.assertFalse(figures["ratio"]["figure"])

    def test_incomplete_ac_rating_preserves_wired_inputs_and_dc_power(self):
        from meridiana.gui.backend import plant_presenter

        project = connected_fixture()
        results, _, _ = jobs.layout_of(project)
        before = summary.core.build(project, results)
        previous = plant_presenter.present(before, project)
        project.energy['inverters'].insert(0, {'record': {'model': 'DS3', 'ac_power_max_va': 880}})
        state = summary.core.build(project, results)
        view = plant_presenter.present(state, project)
        self.assertEqual(sum(slot.used for slot in state.inputs.values()), 4)
        self.assertEqual([slot.power_w for slot in state.inputs.values() if slot.used],
                         [slot.power_w for slot in before.inputs.values() if slot.used])
        self.assertEqual(view['units'][0]['lines'][1], previous['units'][0]['lines'][1])
        self.assertEqual(view['ratio'], '?')
        self.assertTrue(any(c.key == 'pac_missing' for c in state.checks[3]))

    def test_module_tip_identifies_wired_and_unwired_instances(self):
        _setup.qt_or_skip()
        from meridiana.app.session import ProjectSession
        from meridiana.core.energy.plant import Plant, String
        from meridiana.gui.backend.plan import PlanController
        i18n.setup("it")
        project = connected_fixture()
        plan = PlanController(ProjectSession(project), manage_layout=False)
        self.addCleanup(plan.close)
        results, _, _ = jobs.layout_of(project)
        wired, unwired = results["s1"].modules[:2]
        string = String(1, 2, [("s1", wired.key, wired.centre)], index=3)
        state = Plant(strings=[string], left=[("s1", unwired.key, unwired.centre)])
        plan.set_string_details(*summary.module_words(state))
        for module in (wired, unwired):
            with self.subTest(key=module.key):
                words = plan.moduleTip("s1", module.key)
                self.assertIn(project.subfields[0].name, words)
                self.assertIn("Generico", words)
                self.assertIn("450 Wp", words)
                if module == wired:
                    self.assertIn("1.2.3", words)
                    self.assertIn("inverter 1", words.lower())
                else:
                    self.assertIn("Fuori stringa", words)
                    self.assertIn(module.key, words)


class Bar(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(i18n.setup, i18n.language())      # the next module's language is its own
        cls.app = _setup.qt_or_skip()
        create_app()
        i18n.setup('it')
        project = connected_fixture()
        results, keys, _laid = jobs.layout_of(project)
        cls.folder = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        cls.host = QuickWindow(project, Path(cls.folder.name), real_views=True, theme={'theme': 'light'})
        cls.session = cls.host.bridge.session
        cls.host.bridge.accept_layout(cls.session.generation, results, keys)
        cls.win = cls.host.window
        cls.win.resize(1600, 960)
        cls.win.show()
        controllers = cls.host.parts.controllers
        cls.plant, cls.actions, cls.summary = controllers['plant'], controllers['plantActions'], controllers['plantSummary']
        cls.host.shell.trigger('phase_plant')
        wait_for(lambda: not cls.plant.busy and cls.plant.units, 60)
        pump(100)

    @classmethod
    def tearDownClass(cls):
        cls.host.close()
        cls.folder.cleanup()

    def setUp(self):
        self.host.plan.editor.swept = []
        self.plant.selectString(-1)
        self.plant.clear_choice()
        self.session.select('', '')
        self.win.resize(1600, 960)
        # the bar's mode follows the window's size after a short wait (Workbench's arrangeTimer) and its motion: a
        # fixed 700 ms was too short with the machine loaded, after a module that left the window low, and R419 took
        # the bar of the low window (44 px) for where the summary stands, the arrangement then came during the test
        # (67 px) and «something moved»: the selection moves nothing (its tools and the bar's needs stay the same)
        self.assertTrue(settled(self.win), 'the window kept drawing')

    def test_the_totals_are_the_plants_figures(self):
        said = values(self.summary.totals)
        state = self.plant.state
        laid = sum(len(g.modules) for g in self.session.good_results().values())
        connected = sum(len(s.modules) for s in state.strings)
        self.assertTrue(said['Moduli posati'].startswith(i18n.number(laid, 0)))
        self.assertIn(i18n.number(state.p_stc_w / 1000, 1), said['Moduli posati'])
        self.assertTrue(said['Collegati'].startswith(i18n.number(connected, 0)))
        self.assertTrue(said['Scollegati'].startswith(i18n.number(len(state.left), 0)))
        self.assertEqual(said['Stringhe'], i18n.number(len(state.strings), 0))
        used = sum(1 for slot in state.inputs.values() if slot.strings)
        self.assertIn(f'{used} usati', said['Ingressi'])
        self.assertIn('AC', said['Potenza'])

    def test_r794_three_figures_and_a_line_only_for_what_is_wrong(self):
        # Daniel 10/12/2026, the plan of the touches, point 5, variant A: the kWp laid, the kW AC and the DC/AC large,
        # with what they are under them; a line more only for what is wrong
        figures = {c['key']: c for c in self.summary.totals}
        state = self.plant.state
        self.assertEqual(list(figures), ['modules', 'inverters', 'ratio'])
        self.assertEqual(figures['modules']['figure'], i18n.number(state.p_stc_w / 1000, 1))
        self.assertEqual((figures['modules']['unit'], figures['inverters']['unit'], figures['ratio']['unit']),
                         ('kWp', 'kW AC', 'DC/AC'))
        ac = sum(u.spec.pac for u in state.units if u.entry >= 0 and u.spec.pac > 0)
        self.assertEqual(figures['inverters']['figure'], i18n.number(ac / 1000, 1))
        self.assertEqual(figures['ratio']['figure'], i18n.number(state.p_stc_w / ac, 2))
        self.assertIn('ingressi su', figures['ratio']['caption'])
        self.assertEqual(bool(figures['modules']['alarm']), bool(state.left), figures['modules'])
        if state.left:
            self.assertTrue(figures['modules']['alarm'].startswith('Scollegati ' + i18n.number(len(state.left), 0)))
        for key in ('modules', 'inverters'):        # the tooltip still says all of it, the figure too
            self.assertIn(figures[key]['figure'], figures[key]['tip'], key)

    def test_r794_the_figures_stay_in_their_places_whatever_is_selected(self):
        box = item(self.win, 'plant-summary')

        def places():
            out, pending = [], [box]
            while pending:
                o = pending.pop()
                if o.objectName() == 'info-figure-value' and o.isVisible():
                    p = o.mapToScene(o.boundingRect().topLeft())
                    out.append((round(p.x(), 1), round(p.y(), 1)))
                pending.extend(o.childItems())
            return sorted(out)
        before = places()
        self.assertGreaterEqual(len(before), 2)
        for select in (lambda: self.plant.selectString(0), lambda: self.plant.selectUnit(self.plant.units[0]['number']),
                       self.plant.clear_choice):
            self.plant.selectString(-1)
            select()
            pump(120)
            now = places()
            self.assertEqual(now[:2], before[:2], "the totals' figures never move")
            self.assertEqual(len(now), len(before) + (1 if box.width() >= 590 and self.summary.selection else 0))

    def test_it_follows_a_string_deleted_and_taken_back(self):
        before = values(self.summary.totals)
        self.plant.deleteString(0)
        # the count of strings and the modules connected can come one after the other (on Linux, in the whole group)
        wait_for(lambda: values(self.summary.totals)['Stringhe'] != before['Stringhe']
                 and values(self.summary.totals)['Collegati'] != before['Collegati'], 20)
        after = values(self.summary.totals)
        self.assertNotEqual(after['Collegati'], before['Collegati'])
        self.assertEqual(after['Moduli posati'], before['Moduli posati'])
        self.plant.undo()
        wait_for(lambda: values(self.summary.totals) == before, 20)

    def test_it_follows_a_module_taken_off_the_layout(self):
        before = values(self.summary.totals)['Moduli posati']
        sfid, result = next(iter(self.session.good_results().items()))
        key = result.modules[-1].key
        self.session.edit('togli', lambda p: next(s for s in p.subfields if s.id == sfid).removed.append(key))
        results, keys, _laid = jobs.layout_of(self.session.project)     # what the layout's job brings back
        self.host.bridge.accept_layout(self.session.generation, results, keys)
        wait_for(lambda: values(self.summary.totals)['Moduli posati'] != before, 10)
        self.plant.undo()
        results, keys, _laid = jobs.layout_of(self.session.project)
        self.host.bridge.accept_layout(self.session.generation, results, keys)
        wait_for(lambda: values(self.summary.totals)['Moduli posati'] == before, 10)

    def test_r419_the_selection_shows_apart_and_nothing_moves(self):
        box = item(self.win, 'plant-summary')
        where = (box.x(), box.y(), box.width(), box.height())
        self.assertEqual(self.summary.selection, {})
        self.plant.selectString(0)
        pump(80)
        self.assertEqual(self.summary.selection['title'], f"Stringa {self.plant.strings[0]['label']}")
        self.plant.selectString(-1)
        self.plant.selectUnit(self.plant.units[0]['number'])
        pump(80)
        self.assertEqual(self.summary.selection['title'], self.plant.units[0]['label'])
        self.plant.selectInput(self.plant.units[0]['number'], 1)
        pump(80)
        self.assertEqual(self.summary.selection['title'], self.plant.inputs[0]['place'])
        self.plant.clear_choice()
        pump(80)
        self.assertEqual(self.summary.selection, {})
        keys = [(sfid, m.key) for sfid, r in self.session.good_results().items() for m in r.modules][:3]
        self.host.plan.editor.swept = keys
        self.host.plan.overlayChanged.emit()
        pump(80)
        self.assertEqual(values([self.summary.selection])['Moduli'].split(' ')[0], '3')
        self.assertEqual((box.x(), box.y(), box.width(), box.height()), where)

    def test_r181_the_string_being_drawn_shows_in_the_selections_place(self):
        unit = self.plant.units[0]['number']
        self.plant.draw(unit, 1, -1)
        pump(200)
        self.assertIn(f'{unit}.1', self.summary.selection['title'])
        self.host.plan.editor.draft = self.host.plan.editor.draft_target = None
        self.host.plan._overlays()
        pump(120)

    def test_r419_thousands_of_modules_selected_cost_no_turn(self):
        keys = [(sfid, f'{i}') for sfid in self.session.good_results() for i in range(8000)]
        connected = summary.Connected(self.plant.state, self.session.project)
        times = []
        for _i in range(5):
            start = time.perf_counter()
            column = summary.of_modules('x', keys, connected)
            times.append(time.perf_counter() - start)
        self.assertEqual(column['rows'][0]['value'].split(' ')[0], i18n.number(len(keys), 0))
        self.assertLess(statistics.median(times), .030, times)

    def test_r419_it_stays_in_bounds_and_moves_above_the_plan_when_the_bar_has_no_room(self):
        trailing = item(self.win, 'phaseTrailing')
        self.assertTrue(trailing.isVisible())
        self.assertEqual([str(f) for f in confini.audit(self.win) if 'plant-s' in f.where or 'info-' in f.where], [])
        seen = set()
        for size, text in (((1000, 640), 'medium'), ((800, 560), 'medium'), ((800, 560), 'large')):
            self.host.theme.configure({'textSize': text})
            self.addCleanup(self.host.theme.configure, {'textSize': 'medium'})
            self.win.resize(*size)
            pump(800)
            above = item(self.win, 'viewsTrailing')
            self.assertNotEqual(trailing.isVisible(), above.property('active'), (size, text))
            seen.add(above.property('active'))
            self.plant.selectString(0)
            pump(150)
            self.assertEqual([str(f) for f in confini.audit(self.win) if 'plant-s' in f.where or 'info-' in f.where], [], size)
            self.plant.selectString(-1)
        self.assertIn(True, seen, 'at 800 wide there is no room in the bar')


class Optimizers(unittest.TestCase):
    """R424: on a plant with optimizers the string runs from unit to unit, a square for each, thin cables to the modules."""

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(i18n.setup, i18n.language())      # the next module's language is its own
        cls.app = _setup.qt_or_skip()
        create_app()
        i18n.setup('it')
        from meridiana.data import catalog
        from meridiana.core.energy import plant as core
        record = next(r for r in catalog.search('inverters', manufacturer='SolarEdge', limit=None) if r['model'] == 'SE50K')
        from _fixtures import choose_60_cell_module
        project = connected_fixture()
        choose_60_cell_module(project)
        results, keys, _laid = jobs.layout_of(project)
        refs = [f'{sfid}/{m.key}' for sfid, r in results.items() for m in r.modules]
        cls.pairs = refs[:40]
        project.energy['inverters'] = [dict(record=record, count=1, name='')]
        project.energy['strings'] = core.touched(project.energy.get('strings'), [dict(inverter=1, mppt=1, modules=cls.pairs)])
        cls.folder = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        cls.host = QuickWindow(project, Path(cls.folder.name), real_views=True, theme={'theme': 'light'})
        cls.host.bridge.accept_layout(cls.host.bridge.session.generation, results, keys)
        cls.win = cls.host.window
        cls.win.resize(1600, 960)
        cls.win.show()
        cls.plant = cls.host.parts.controllers['plant']
        cls.host.shell.trigger('phase_plant')
        wait_for(lambda: not cls.plant.busy and cls.plant.strings, 60)
        # the units' squares are drawn by the plan's overlays after the plant's answer, a turn of events later or more
        # on a loaded machine: a fixed 200 ms found none (0 != 20, on Linux and once in three on Windows)
        wait_for(lambda: any(b['fill'] != 'transparent' for b in cls.host.plan.optimizerPaths), 30)

    @classmethod
    def tearDownClass(cls):
        cls.host.close()
        cls.folder.cleanup()

    def batches(self):
        return self.host.plan.optimizerPaths

    def test_a_square_for_each_unit_and_a_cable_for_each_module_in_few_native_paths(self):
        unit = self.plant.units[0]
        per = self.host.plan.editor.string_optimizers[unit['number']]
        self.assertEqual(per, unit['per'])
        squares = [b for b in self.batches() if b['fill'] != 'transparent']
        cables = [b for b in self.batches() if b['fill'] == 'transparent']
        self.assertEqual(sum(b['path'].count('Z') for b in squares), 40 // per)
        self.assertEqual(sum(b['path'].count('M') for b in cables), 40)
        self.assertLessEqual(len(self.batches()), 4)
        self.assertTrue(item(self.win, 'optimizerLegend').isVisible())

    def test_the_string_runs_through_the_units_not_the_modules(self):
        lines = [w for w in self.host.plan.wires if w['kind'] == 'string_line']
        self.assertEqual(len(lines), 1)
        self.assertEqual(len(lines[0]['points']), 40 // self.plant.units[0]['per'])

    def test_a_pair_of_one_module_stands_off_the_module_with_its_cable(self):
        from meridiana.core.geometry import string_paths
        import numpy as np
        quad = np.array([[[0, 0], [2, 0], [2, 1], [0, 1]], [[2, 0], [4, 0], [4, 1], [2, 1]]], dtype=float)
        (alone, ) = string_paths.optimizer_units(quad, [[0]])
        self.assertNotEqual((alone[0], alone[1]), (1.0, .5))
        (pair, ) = string_paths.optimizer_units(quad, [[0, 1]])
        self.assertEqual((pair[0], pair[1]), (2.0, .5))
        self.assertAlmostEqual(pair[4], 1 / 3)

    def test_zoomed_out_the_line_alone(self):
        plan = self.host.plan
        before = plan._mpp
        self.addCleanup(setattr, plan, '_mpp', before)
        self.addCleanup(plan._overlays)
        plan._mpp = 50.0
        plan._overlays()
        self.assertEqual(self.batches(), [])
        self.assertTrue([w for w in plan.wires if w['kind'] == 'string_line'])

    def test_r425_the_words_of_a_module_say_its_optimizer(self):
        sfid, key = self.pairs[2].split('/', 1)
        words = self.host.plan.moduleTip(sfid, key)
        self.assertIn('Modulo 3 di 40', words)
        self.assertIn('ottimizzatore', words)


if __name__ == '__main__':
    unittest.main()
