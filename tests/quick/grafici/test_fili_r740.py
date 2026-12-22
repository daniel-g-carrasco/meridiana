"""R740 (Daniel 22/11/2026: «hanno tutti margini diversi, poco simmetrici, linee, testi»): in the results everything
stands on its two lines, ControlMetrics.cardMargin from the card's border; an empty chart draws no axis and shows the
kit's empty state with the command that gives what is missing. Daniel 18/12/2026 (the results as the Checks): the
charts' section meets the card's sides, its head (the tabs, the switch) between two lines that cross it from edge to
edge, the tabs as far from the one above as from the one under them, the chart's title a margin under the second."""
import unittest

from PySide6.QtCore import QPointF
from PySide6.QtQuick import QQuickItem

import _setup
from quick.grafici import test_pages as base
from meridiana.gui.backend import charts_data

setUpModule = _setup.keep_global_state


def edges(item):
    left = item.mapToScene(QPointF(0, 0))
    right = item.mapToScene(QPointF(item.width(), item.height()))
    return left.x(), right.x(), left.y(), right.y()


class ResultCardLines(unittest.TestCase):
    setUpClass = classmethod(base.ResultPages.setUpClass.__func__)
    host = base.ResultPages.host
    dispose = base.ResultPages.dispose
    named = base.ResultPages.named
    wait = base.ResultPages.wait

    def card_lines(self):
        card = self.named("result-chart-card")
        margin = card.property("bodyMargin")
        left, right, top, _bottom = edges(card)
        return card, left + margin, right - margin, top, margin

    def check_lines(self, chart_id):
        self.wait(lambda: self.named("chart-" + chart_id) is not None)
        chart = self.named("chart-" + chart_id)
        self.wait(lambda: chart.property("readyForDisplay"))
        card, left, right, _top, margin = self.card_lines()
        page = self.subject
        self.assertAlmostEqual(edges(card)[0], edges(page)[0], delta=.5, msg="the section meets the page's left side")
        self.assertAlmostEqual(edges(card)[1], edges(page)[1], delta=.5, msg="the section meets the page's right side")
        tabs, line, head = self.named("result-tabs"), self.named("result-tabs-line"), self.named("result-head")
        for name, rule in (("under the head", line),):
            self.assertAlmostEqual(edges(rule)[0], edges(card)[0], delta=.5, msg=f"the line {name} from the left edge")
            self.assertAlmostEqual(edges(rule)[1], edges(card)[1], delta=.5, msg=f"the line {name} to the right edge")
        title = chart.findChild(QQuickItem, "chartTitle")
        # the head is a title bar (Daniel 19/12/2026 (margini_R02, «ci sta!»: the title bars 44 high, every thing in them 8 from the sides and 8 from the next)): its tabs and its switch
        # headInset from the section's edges; the chart under it keeps the card's margin
        inset = head.property("headInset")
        lefts = {"tabs": (edges(tabs)[0], edges(card)[0] + inset), "title": (edges(title)[0], left)}
        for name, (x, want) in lefts.items():
            self.assertAlmostEqual(x, want, delta=1, msg=f"{name} off the left line")
        self.assertEqual(chart.findChild(QQuickItem, "chartSwitch"), None, "one switch, the section's")
        rights = {}
        switch = self.named("chartSwitch")
        if switch is not None and switch.isVisible():
            rights["switch"] = (edges(switch)[1], edges(card)[1] - inset)
            plot = chart.findChild(QQuickItem, "plotArea")
            if plot.isVisible():
                rights["axis"] = (edges(plot)[1], right)
        for name, (x, want) in rights.items():
            self.assertAlmostEqual(x, want, delta=1, msg=f"{name} off the right line")
        above = edges(tabs)[2] - edges(head)[2]
        under = edges(line)[2] - edges(tabs)[3]
        self.assertAlmostEqual(above, under, delta=1, msg="the tabs in the middle of the head")
        self.assertAlmostEqual(edges(title)[2] - edges(line)[3], margin, delta=1, msg="the title a margin under the line")
        return chart

    def test_each_chart_and_its_table_share_the_title_and_the_column_edges(self):
        self.host(base.sample_page(), width=900, height=920)
        for key in ("first", "second"):
            self.wait(lambda key=key: self.named("chart-" + key) is not None)
            chart = self.named("chart-" + key)
            with self.subTest(key=key):
                base.ResultPages.check_chart_table(self, chart)

    def test_a_card_with_data_stands_on_its_two_lines(self):
        self.host(base.sample_page(), width=900, height=700)
        chart = self.check_lines("first")
        self.assertTrue(chart.findChild(QQuickItem, "chartDrawing").isVisible())
        self.assertFalse(chart.findChild(QQuickItem, "chartEmpty").isVisible())

    def empty(self, page, chart_id, command):
        self.host(page, width=900, height=700)
        chart = self.check_lines(chart_id)
        self.assertFalse(chart.findChild(QQuickItem, "chartDrawing").isVisible(), "an empty chart draws no axis")
        switch = self.named("chartSwitch")
        self.assertFalse(switch is not None and switch.isVisible(), "no switch over an empty chart")
        empty = chart.findChild(QQuickItem, "chartEmpty")
        self.assertTrue(empty.isVisible())
        self.assertTrue(empty.property("title"))
        detail = empty.property("description")
        if page["kind"] == "production":
            self.assertFalse(detail, "The production page has a single explanation")
        else:
            self.assertTrue(detail)
        self.assertEqual(empty.property("actionText"), command)
        return str(detail or empty.property("title"))

    def test_without_the_weather_the_empty_chart_asks_for_the_weather(self):
        error = "The weather of the site has not been fetched yet: the production is computed on it."
        page = charts_data.production(None, error=error, missing="weather")
        description = self.empty(page, "monthly", "Fetch the weather")
        self.assertNotIn("button above", description)
        self.assertEqual(page["tabs"][0]["charts"][0]["action"], "fetch_pvgis")

    def test_without_the_computation_the_empty_chart_asks_to_compute(self):
        page = charts_data.production(None)
        self.assertIn("connected", self.empty(page, "monthly", "Compute"))
        self.assertEqual(page["tabs"][0]["charts"][0]["action"], "compute")

    def test_running_year_replaces_the_empty_prompt_and_keeps_previous_results_readable(self):
        page = charts_data.production(None)
        view = self.host(page, width=900, height=700)
        self.check_lines("monthly")
        def showing_prompt():
            chart = self.named("chart-monthly")
            return chart is not None and chart.findChild(QQuickItem, "chartEmpty").isVisible()
        current = self.named("results-production-job")
        self.assertTrue(showing_prompt())
        self.assertFalse(current.isVisible())
        view.setProperty("productionJob", {"id": 7, "title": "Production", "phase": "Array 2 of 5"})
        self.wait(current.isVisible)
        self.assertFalse(showing_prompt())
        view.setProperty("productionJob", {})
        self.wait(showing_prompt)
        view.setProperty("pageData", {**base.sample_page(), "kind": "production", "empty": False})
        view.setProperty("productionJob", {"id": 8, "title": "Production", "phase": "Array 3 of 5"})
        self.wait(lambda: current.isVisible() and self.named("chart-first") is not None)
        self.assertTrue(self.named("chart-first").isVisible())

    def test_every_result_page_empty_has_no_drawing_and_a_command(self):
        for page in (charts_data.consumption(None), charts_data.economics(None, missing="weather")):
            with self.subTest(page["kind"]):
                first = page["tabs"][0]["charts"][0]
                self.assertEqual(first["kind"], "message")
                command = {"compute": "Compute", "fetch_pvgis": "Fetch the weather"}[first["action"]]
                self.empty(page, first["id"], command)
                self.assertIsNone(self.named("results-production-job"))
                self.doCleanups()


class PlantCardLines(unittest.TestCase):
    """The Plant inspector and the Checks title keep the card margin. The table fills its card to the edges."""
    @classmethod
    def setUpClass(cls):
        import tempfile
        from pathlib import Path
        from meridiana.app import jobs
        from meridiana.gui.application import QuickWindow, create_app
        from quick.aiuti.differential import connected_fixture
        from quick.gestures import pump, wait_for
        from meridiana import i18n
        cls.addClassCleanup(i18n.setup, i18n.language())      # the next class's language is its own
        cls.app = _setup.qt_or_skip()
        create_app()
        project = connected_fixture()
        results, keys, _ = jobs.layout_of(project)
        cls.folder = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        cls.host = QuickWindow(project, Path(cls.folder.name), real_views=True,
                               theme={"theme": "light", "reducedMotion": True})
        cls.host.bridge.accept_layout(cls.host.bridge.session.generation, results, keys)
        cls.win = cls.host.window
        # The offscreen screen may be smaller than one panel at DPR 2.
        if cls.app.platformName() == "offscreen":
            cls.host.keep_on_screen = lambda: None
            cls.host._placement.timeout.disconnect()
        _setup.fixed_viewport(cls.win, 1600, 960)
        cls.win.show()
        cls.host.shell.trigger("phase_plant")
        plant = cls.host.parts.controllers["plant"]
        wait_for(lambda: not plant.busy and plant.units, 60)
        cls.host.parts.controllers["plantActions"].toggleSection("inverter")
        pump(800)

    @classmethod
    def tearDownClass(cls):
        cls.host.close()
        cls.folder.cleanup()

    def named(self, name):
        found = [i for i in self.items(self.win.contentItem()) if i.objectName() == name and i.isVisible()]
        self.assertEqual(len(found), 1, name)
        return found[0]

    def lines(self, card):
        margin = card.property("bodyMargin")
        left, right, top, _bottom = edges(card)
        return left + margin, right - margin, margin

    def on_lines(self, card, left_items, right_items):
        left, right, _margin = self.lines(card)
        for item in left_items:
            self.assertAlmostEqual(edges(item)[0], left, delta=1, msg=f"{item.objectName()} off the left line")
        for item in right_items:
            self.assertAlmostEqual(edges(item)[1], right, delta=1, msg=f"{item.objectName()} off the right line")

    def test_visible_action_faces_in_every_phase(self):
        from meridiana.gui.package_check import PHASES
        from meridiana.gui.style.design import Size
        from quick._command_geometry import command_records, sample
        from quick.gestures import pump, wait_for
        self.addCleanup(self.win.showPhase, "plant")
        for phase in PHASES:
            self.win.showPhase(phase)
            wait_for(lambda phase=phase: self.win.property("phase") == phase)
            pump(550)
            self.win.runCommand("focus_checks")
            pump(400)
            wait_for(lambda: any(i.objectName() == "checks-notes" and i.isVisible()
                                 for i in self.items(self.win.contentItem())))
            seen = set()
            records = []
            for button in self.items(self.win.contentItem()):
                if not button.isVisible() or not button.inherits("QQuickAbstractButton"):
                    continue
                name = button.objectName()
                side = None
                if name.startswith("checks-filter-"):
                    records.append(sample(self.win, button, "counter", [button.height()], [Size.CONTROL]))
                elif name in {"cardClose", "checks-notes"}:
                    side = Size.CONTROL         # a thing of a title bar, a control high (Daniel 19/12/2026 (margini_R02, «ci sta!»: the title bars 44 high, every thing in them 8 from the sides and 8 from the next))
                elif name in {"variantAdd", "plant-strings-view"} or name.startswith(
                        ("checks-eye-", "tree-variant-rename-", "tree-variant-delete-")):
                    side = Size.CHIP
                elif (name.startswith(("statusPanel", "planView-", "scene", "section")) and button.property("iconName")
                      and not name.endswith("Arrow")) or name in {
                        "statusHelp", "statusMeridio", "sunPlay", "sunDesign"}:
                    side = Size.CONTROL
                elif button.property("iconName") and not button.property("text") and button.property("compact"):
                    side = Size.CONTROL if button.property("mode") is not None else Size.CHIP
                elif button.property("iconName") and not button.property("text"):
                    side = Size.CONTROL
                elif not button.property("iconName"):
                    continue
                seen.add(name)
                records.extend(command_records(self.win, button, side))
            with self.subTest(phase=phase):
                self.assertTrue({"cardClose", "checks-notes", "checks-filter-ok"} <= seen, seen)
                self.assertEqual([r for r in records if not r["ok"]], [])

    def test_checks_table_fills_the_card_and_shades_only_hidden_rows(self):
        from quick.gestures import wait_for
        # The adaptive layout may initially fold the Checks card on a short desktop.
        self.win.runCommand("focus_checks")
        self.host.bridge.request_checks()
        wait_for(lambda: not self.host.bridge.checks_feed.busy())
        card, table, view = self.named("checksPanel"), self.named("checks-list"), self.named("checks-view")
        wait_for(lambda: table.property("count") > 0, 30)
        listed = [i for i in view.property("contentItem").childItems() if i.objectName().startswith("checks-row-")]
        self.assertTrue(listed)
        left, right, _, bottom = edges(card)
        self.assertAlmostEqual(edges(table)[0], left, delta=.5)
        self.assertAlmostEqual(edges(table)[1], right, delta=.5)
        self.assertAlmostEqual(edges(table)[3], bottom, delta=.5)
        for row in listed:
            self.assertAlmostEqual(edges(row)[0], left, delta=.5)
        self.assertTrue(card.property("needsMask"))
        # the title in the bar, headInset from the card's side (Daniel 19/12/2026 (margini_R02, «ci sta!»: the title bars 44 high, every thing in them 8 from the sides and 8 from the next))
        self.assertAlmostEqual(card.property("titleX"), card.property("headInset"))

        parts = {obj.objectName(): obj for obj in self.items(table)}
        top, foot = parts["topUndershoot"], parts["bottomUndershoot"]
        self.assertAlmostEqual(edges(top)[2], edges(parts["tableHeader"])[3], delta=.5)
        self.assertAlmostEqual(edges(foot)[3], edges(view)[3], delta=.5)
        start = view.property("originY")
        travel = view.property("contentHeight") - view.height()
        self.assertGreater(travel, 0)
        self.addCleanup(view.setProperty, "contentY", start)
        for fraction, above, below in ((0, False, True), (.5, True, True), (1, True, False)):
            view.setProperty("contentY", start + fraction * travel)
            wait_for(lambda expected=(above, below): (top.isVisible(), foot.isVisible()) == expected, 3)

    def test_the_plant_card_and_its_strings_stand_on_their_lines(self):
        card = self.named("rightPanel")
        frames = [i for i in self.items(card) if i.property("sectionControl") is True
                  and str(i.property("headName")).startswith("plant-section-") and i.isVisible()]
        self.assertEqual({f.property("headName") for f in frames},
                         {"plant-section-products", "plant-section-panels", "plant-section-inverter", "plant-section-storage"})
        self.on_lines(card, frames, frames)
        strings = self.named("plant-strings")
        from quick.gestures import wait_for

        def cards():
            return [i for i in self.items(strings) if i.objectName().startswith("plant-input-") and i.isVisible()
                    and i.objectName().count("-") == 3]
        # The two delegates of this two-MPPT fixture incubate on successive frames.
        wait_for(lambda: len({edges(i)[0] for i in cards() if i.width() > 0}) == 2, 15)
        inputs = cards()
        self.assertTrue(inputs, "the strings' inputs as cards")
        left, right = edges(strings)[0], edges(strings)[1]
        self.assertAlmostEqual(min(edges(i)[0] for i in inputs), left, delta=1, msg="the first input on the left line")
        self.assertAlmostEqual(max(edges(i)[1] for i in inputs), right, delta=1, msg="the last input on the right line")
        for name in ("plant-working-inverter", "plant-strings-auto", "plant-totals", "plant-inverter-auto"):
            self.assertAlmostEqual(edges(self.named(name))[0], left, delta=1, msg=name)     # the summary too

    @staticmethod
    def items(root):
        out, pending = [], [root]
        while pending:
            node = pending.pop()
            out.append(node)
            pending.extend(node.childItems())
        return out


if __name__ == "__main__":
    unittest.main()
