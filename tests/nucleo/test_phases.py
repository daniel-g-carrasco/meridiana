"""The six phases described once in the core (task 17b, step 1; design document 2.1 and 3.3): numbered 1-6 in
order, each with its groups of commands, its inspector, its areas of the checks and its three questions; the
commands exist in shortcuts.py unless a later task brings them; the deliverables of the Report phase with their
state. No Qt."""

import unittest

import _setup  # noqa: F401

from meridiana.app import assistant
from meridiana.app.interface import phases, shortcuts
from meridiana.core.rules import checks


class ThePhases(unittest.TestCase):
    def test_six_phases_numbered_in_order_with_their_titles(self):
        ps = phases.phases()
        self.assertEqual([p.number for p in ps], [1, 2, 3, 4, 5, 6])
        self.assertEqual([p.id for p in ps], ["model", "plant", "production", "consumption", "economics", "report"])
        self.assertEqual([p.label for p in ps][:2], ["1 Modelling", "2 Plant"])
        self.assertEqual(phases.by_number(6).id, "report")
        self.assertEqual(phases.by_id("consumption").number, 4)
        self.assertEqual(phases.index_of("production"), 2)
        with self.assertRaises(KeyError):
            phases.by_id("checks")

    def test_the_groups_are_those_of_the_design_without_the_sun_and_the_background(self):
        groups = {p.id: [g.title for g in p.groups] for p in phases.phases()}
        self.assertEqual(groups["model"], ["Edit", "Draw", "Obstacles", "Precision"])         # R277
        self.assertEqual(groups["plant"], ["Edit", "Modules", "Products", "Inverter", "Storage", "Strings"])     # R295; modules, Daniel 14/11/2026
        self.assertEqual(groups["production"], ["Computation", "Comparison"])
        self.assertEqual(groups["consumption"], ["Data"])
        self.assertEqual(groups["economics"], ["Computation", "Comparison"])
        self.assertEqual(groups["report"], ["Comparison", "Signature", "Export"])     # R331
        for p in phases.phases():
            commands = [t.command for t in p.tools(every=True)]
            self.assertEqual(len(commands), len(set(commands)), p.id)
            for g in p.groups:
                self.assertNotIn(g.title, ("Sun", "Background"))            # they stay in the views (C5)
                # R564: the Panels of the Plant are one button, «Layout», with the others in its menu
                minimum = {("plant", "storage"): 1, ("economics", "compute"): 1, ("model", "obstacles"): 1,
                           ("plant", "modules"): 1, ("plant", "products"): 1, ("plant", "inverter"): 1}.get(
                    (p.id, g.id), 2)                # the obstacles come with the 3D objects (study 22, question 10)
                # the Export of the Report six: the DXF was planned in it by the design, and came (R513)
                most = 6 if (p.id, g.id) == ("report", "export") else 5
                self.assertTrue(minimum <= len([t for t in g.tools if not t.planned]) <= most, (p.id, g.id))
        for pid in ("production", "economics", "report"):
            self.assertIn("new_variant", [t.command for t in phases.by_id(pid).tools()])
        self.assertNotIn("refill", [t.command for t in phases.by_id("model").tools()])
        self.assertIn("strings_clear", [t.command for t in phases.by_id("plant").tools(every=True)])

    def test_small_bar_labels_the_catalogue_in_its_plant_group(self):
        groups = phases.by_id("plant").groups
        catalogue_group, = [g for g in groups if any(t.command == "inverter_catalog" for t in g.tools)]
        self.assertIn("inverter_catalog", phases.small_bar(catalogue_group.id).get("labels", []))

    def test_every_command_cited_exists_unless_a_later_task_brings_it(self):
        known = {c.id for c in shortcuts.commands()}
        for p in phases.phases():
            for t in p.tools(planned=True):
                with self.subTest(p.id, command=t.command):
                    if t.planned:
                        # a task or a request brings it; once its command exists the bar shows it by itself
                        # (R277: «Su pensilina» with the canopy's task), and `planned` may go
                        self.assertRegex(t.planned, r"^(1[67][a-g]|relazione|R\d+|oggetti-3d)$")
                    else:
                        self.assertIn(t.command, known)
        model, plant = phases.by_id("model"), phases.by_id("plant")
        modules = [t.command for g in plant.groups if g.id == "modules" for t in g.every()]
        # R564 (Daniel 14/11/2026): Layout (S), Row of modules (L), Area with automatic layout, Fill, Empty, in one
        # button; East-west and «On a canopy» are not on the bar (the canopy's own menu has the second)
        self.assertEqual(modules, ["tool_subfield", "tool_row", "row_new_area", "fill_area", "fill", "empty"])
        self.assertEqual([t.command for g in plant.groups if g.id == "modules" for t in g.tools], ["tool_subfield"])
        self.assertNotIn("layout_east_west", {c.id for c in shortcuts.commands()})
        self.assertEqual([t.command for t in plant.tools(planned=True) if t.planned], [])
        self.assertEqual([t.command for t in model.tools(planned=True) if t.planned], [])    # R269: «3D object»
        edit = [t.command for g in model.groups if g.id == "edit" for t in g.tools]
        self.assertEqual(edit, ["tool_select", "tool_move", "tool_rotate"])
        precision = [t.command for g in model.groups if g.id == "precision" for t in g.tools]
        self.assertEqual(precision, ["tool_measure", "square", "rectangle"])
        # study 46: Measure's menu chooses the mode; its 15° guides are the plan's Ortho (Daniel 14/11/2026), no entry
        measure = next(t for g in model.groups if g.id == "precision" for t in g.tools if t.command == "tool_measure")
        self.assertEqual([t.command for t in measure.more], ["measure_distance", "measure_height", "measure_clear"])

    def test_one_button_full_of_accent_at_most_per_phase_and_one_line_labels(self):
        for p in phases.phases():
            with self.subTest(p.id):
                self.assertLessEqual(sum(t.primary for t in p.tools(planned=True)), 1)
                for t in p.tools(planned=True):
                    self.assertNotIn("\n", t.label)
                    self.assertLess(len(t.label), 16, t.label)
        self.assertEqual([t.command for t in phases.by_id("model").tools() if t.primary], [])     # R277: drawing
        self.assertEqual([t.command for t in phases.by_id("plant").tools() if t.primary], [])     # R564: «Fill» left
        self.assertEqual([t.command for t in phases.by_id("production").tools() if t.primary], ["compute"])

    def test_every_phase_has_an_inspector_an_area_of_checks_and_three_questions(self):
        areas = checks.area_names()
        for p in phases.phases():
            with self.subTest(p.id):
                self.assertIn(p.inspector, phases.INSPECTORS)
                self.assertTrue(p.areas)
                for a in p.areas:
                    self.assertIn(a, areas)
        self.assertEqual([p.inspector for p in phases.phases()],
                         ["properties", "plant", "results", "results", "results", "deliverables"])   # C10
        self.assertEqual(assistant.TABS, tuple(phases.ids()))

    def test_the_module_layout_is_called_posa_in_italian(self):
        from meridiana import i18n
        before = i18n._translation
        self.addCleanup(lambda: setattr(i18n, "_translation", before))
        i18n.setup("it")
        model, plant = phases.by_id("model"), phases.by_id("plant")
        self.assertEqual(model.title, "Modellazione")                                   # R277, decision 1
        self.assertEqual([g.title for g in plant.groups][:5], ["Modifica", "Moduli", "Prodotti", "Inverter", "Accumulo"])     # R295; modules, Daniel 14/11/2026
        self.assertEqual(checks.area_names()["layout"], "Posa")
        self.assertEqual(i18n._("Orientation"), "Disposizione")
        self.assertEqual(i18n._("Restore the default layout"), "Ripristina la disposizione predefinita")

    def test_r277_no_command_of_the_bars_is_lost_moving_the_layout_to_the_plant(self):
        """Every command of the bars of before (HEAD 5b80772, written here as it was) is still on a bar, the
        layout's in the Plant before the inverters; the Modelling has the model alone."""
        before = {
            "model": ["tool_select", "tool_move", "tool_rotate", "tool_building", "building_template", "carport",
                      "tool_pitch", "tool_exclusion", "tool_subfield", "tool_row", "layout_east_west", "fill",
                      "empty", "tool_measure", "square", "rectangle"],
            "plant": ["inverter_catalog", "inverter_auto", "battery_catalog", "strings_auto", "strings_complete",
                      "strings_manual", "strings_clear"],
            "production": ["compute", "fetch_pvgis", "new_variant", "compare_variants"],
            "consumption": ["consumption_base", "import_curve"],
            "economics": ["compute", "new_variant", "compare_variants"],
            "report": ["new_variant", "compare_variants", "export_report", "export_ifc", "export_csv",
                       "save_revision", "copy_notes"]}
        now = {p.id: [t.command for t in p.tools(every=True)] for p in phases.phases()}     # R306: their menus too
        lost = {c for cs in before.values() for c in cs} - {c for cs in now.values() for c in cs}
        self.assertEqual(lost, {"layout_east_west"})        # R564: Daniel took it off (its tool stays in the code)
        before["model"].remove("layout_east_west")
        added = ["tool_ridge", "object_3d", "import_ifc",          # R275, R269, R315: new on the bars (R281's
                 "export_dxf", "fill_area"]                         # canopy went to its menu, R564); R513; R564
        erase = ["tool_erase_string", "tool_erase_inverter_strings", "tool_erase_inverter"]      # R299
        added += ["report_logo", "report_profile"]                       # R331: the signature, from the Report
        menu = ["measure_distance", "measure_height", "measure_clear"]   # study 46: Measure's menu
        added += menu + ["fixed_rack", "row_new_area"]
        added += erase + ["tool_select", "tool_move", "tool_rotate"]     # R295: Edit in the Plant as well
        self.assertEqual(sorted([c for cs in before.values() for c in cs] + added),
                         sorted(c for cs in now.values() for c in cs))
        layout = ["tool_subfield", "tool_row", "row_new_area", "fill_area", "fill", "empty"]
        model = [c for c in before["model"] if c not in layout and c != "tool_exclusion"]
        model.insert(model.index("building_template") + 1, "import_ifc")      # R315: in Building's menu
        model.insert(model.index("carport") + 1, "fixed_rack")
        model.insert(model.index("tool_pitch") + 1, "tool_ridge")
        model.insert(model.index("tool_ridge") + 1, "tool_exclusion")     # in the Obstacles group
        model.insert(model.index("tool_exclusion") + 1, "object_3d")      # R269, beside it
        model[model.index("tool_measure") + 1:model.index("tool_measure") + 1] = menu
        self.assertEqual(now["model"], model)
        self.assertEqual(now["plant"], added[-3:] + layout + before["plant"][:-1] + erase + before["plant"][-1:])
        for pid in ("production", "consumption", "economics"):
            self.assertEqual(now[pid], before[pid])
        report = before["report"][:2] + ["report_logo", "report_profile"] + before["report"][2:]
        report.insert(report.index("export_report") + 1, "export_dxf")              # R513: at its planned place
        self.assertEqual(now["report"], report)

    def test_r277_a_tool_of_the_plan_works_in_the_phase_whose_bar_has_it(self):
        self.assertEqual(phases.home("tool_subfield", "model"), "plant")
        self.assertEqual(phases.home("tool_row", "production"), "plant")
        self.assertEqual(phases.home("fill_area", "model"), "plant")         # R564: in Layout's menu
        self.assertEqual(phases.home("tool_building", "plant"), "model")
        self.assertEqual(phases.home("tool_pitch", "report"), "model")
        for tool in ("tool_move", "tool_rotate"):               # R295: they work on what moves in the Plant
            self.assertEqual(phases.home(tool, "plant"), "plant")
            self.assertEqual(phases.home(tool, "model"), "model")
            self.assertEqual(phases.home(tool, "report"), "model")
        for tool in ("tool_select", "tool_measure"):                # shared by the two phases of the plan
            self.assertEqual(phases.home(tool, "plant"), "plant")
            self.assertEqual(phases.home(tool, "model"), "model")
            self.assertEqual(phases.home(tool, "economics"), "model")
        self.assertEqual(phases.home("unknown", "plant"), "model")

    def test_next_and_previous_go_round(self):
        self.assertEqual(phases.next("model"), "plant")
        self.assertEqual(phases.next("report"), "model")
        self.assertEqual(phases.previous("model"), "report")
        self.assertEqual(phases.previous("production"), "plant")

    def test_the_keys_of_the_phases(self):
        b = shortcuts.bindings({})
        self.assertEqual(b["next_phase"], ["Ctrl+Tab", "Ctrl+PgDown"])
        self.assertEqual(b["previous_phase"], ["Ctrl+Shift+Backtab", "Ctrl+PgUp"])
        self.assertEqual(b["compute"], ["F5"])
        # the phases by their numbers, Ctrl+1 to Ctrl+6 (Daniel, 24/10/2026, past C8)
        for n, pid in enumerate(("model", "plant", "production", "consumption", "economics", "report"), 1):
            self.assertEqual(b[f"phase_{pid}"], [f"Ctrl+{n}"])
        self.assertEqual(b["panel_properties"], ["Ctrl+P"])

    def test_the_checks_lead_to_a_phase_by_its_id(self):
        import inspect
        source = inspect.getsource(checks)
        self.assertNotIn('("tab", 1)', source)
        for pid in ("production", "consumption", "economics"):
            self.assertIn(f'("phase", "{pid}")', source)


class TheDeliverables(unittest.TestCase):
    def test_the_report_is_unavailable_then_to_make_then_done_then_stale(self):
        d = {x.id: x for x in phases.deliverables(False, {}, "k1")}
        self.assertEqual((d["report"].state, d["report"].command), ("unavailable", "export_report"))
        self.assertEqual(phases.deliverables(True, {}, "k1")[0].state, "todo")
        made = {"report": ("Prova.pdf", "23/10/2026 18:00", "k1")}
        self.assertEqual(phases.deliverables(True, made, "k1")[0].state, "done")
        self.assertIn("Prova.pdf", phases.deliverables(True, made, "k1")[0].note)
        stale = phases.deliverables(True, made, "k2")[0]
        self.assertEqual(stale.state, "stale")
        self.assertIn("18:00", stale.note)

    def test_the_hourly_series_goes_as_the_report_does(self):
        d = {x.id: x for x in phases.deliverables(False, {}, "k1")}
        self.assertEqual((d["csv"].state, d["csv"].command), ("unavailable", "export_csv"))
        self.assertEqual(phases.deliverables(True, {}, "k1")[1].state, "todo")
        made = {"csv": ("Prova - registro dei calcoli.csv", "25/10/2026 10:00", "k1")}
        self.assertEqual([x.state for x in phases.deliverables(True, made, "k1")[:2]], ["todo", "done"])
        self.assertEqual(phases.deliverables(True, made, "k2")[1].state, "stale")

    def test_the_ifc_model_needs_no_year_and_is_to_make_then_done_then_stale(self):
        d = {x.id: x for x in phases.deliverables(False, {}, "k1")}
        self.assertEqual((d["ifc"].state, d["ifc"].command), ("todo", "export_ifc"))
        made = {"ifc": ("Prova.ifc", "25/10/2026 10:00", "k1")}
        d = {x.id: x for x in phases.deliverables(False, made, "k1")}
        self.assertEqual(d["ifc"].state, "done")
        self.assertIn("Prova.ifc", d["ifc"].note)
        d = {x.id: x for x in phases.deliverables(False, made, "k2")}
        self.assertEqual(d["ifc"].state, "stale")

    def test_the_plan_as_dxf_needs_no_year_either(self):
        # R513: made, and made before the project changed, as the IFC
        d = {x.id: x for x in phases.deliverables(False, {}, "k1")}
        self.assertEqual((d["dxf"].state, d["dxf"].command), ("todo", "export_dxf"))
        made = {"dxf": ("Prova.dxf", "07/11/2026 02:00", "k1")}
        self.assertEqual({x.id: x for x in phases.deliverables(False, made, "k1")}["dxf"].state, "done")
        self.assertEqual({x.id: x for x in phases.deliverables(False, made, "k2")}["dxf"].state, "stale")

    def test_the_other_deliverables_name_the_task_that_brings_them(self):
        others = [x for x in phases.deliverables(True, {}, "k") if x.id not in ("report", "csv", "ifc", "dxf")]
        self.assertEqual([x.id for x in others], ["strings"])
        for x in others:
            self.assertEqual((x.state, x.command), ("planned", ""))
            self.assertIn("task", x.note)
        self.assertEqual(set(phases.state_names()), {"done", "stale", "todo", "unavailable", "planned"})


if __name__ == "__main__":
    unittest.main()
