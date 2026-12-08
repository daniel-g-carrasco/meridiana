"""R740 (Daniel 22/11/2026: «hanno tutti margini diversi, poco simmetrici, linee, testi»): inside a result card
everything stands on its two lines, ControlMetrics.cardMargin from the card's border; one step above and under the
line under the tabs; an empty chart draws no axis and shows the kit's empty state with the command that gives what
is missing."""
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
        contents = self.named("result-card-contents")
        card = contents.parentItem()
        margin = contents.x()
        left, right, top, _bottom = edges(card)
        return contents, left + margin, right - margin, top, margin

    def check_lines(self, chart_id):
        self.wait(lambda: self.named("chart-" + chart_id) is not None)
        chart = self.named("chart-" + chart_id)
        self.wait(lambda: chart.property("readyForDisplay"))
        contents, left, right, top, margin = self.card_lines()
        tabs, line = self.named("result-tabs"), self.named("result-tabs-line")
        self.assertAlmostEqual(edges(tabs)[2] - top, margin, delta=1, msg="tabs from the card's top")
        lefts = {"tabs": edges(tabs)[0], "line": edges(line)[0], "chart": edges(chart)[0],
                 "title": edges(chart.findChild(QQuickItem, "chartTitle"))[0]}
        for name, x in lefts.items():
            self.assertAlmostEqual(x, left, delta=1, msg=f"{name} off the left line")
        switch = chart.findChild(QQuickItem, "chartSwitch")
        rights = {"line": edges(line)[1], "chart": edges(chart)[1]}
        if switch.isVisible():
            rights["switch"] = edges(switch)[1]
            plot = chart.findChild(QQuickItem, "plotArea")
            if plot.isVisible():
                rights["axis"] = edges(plot)[1]
        for name, x in rights.items():
            self.assertAlmostEqual(x, right, delta=1, msg=f"{name} off the right line")
        above = edges(line)[2] - edges(tabs)[3]
        under = edges(chart)[2] - edges(line)[3]
        self.assertAlmostEqual(above, under, delta=1, msg="the steps above and under the line")
        self.assertAlmostEqual(above, margin, delta=1)
        return chart

    def test_a_card_with_data_stands_on_its_two_lines(self):
        self.host(base.sample_page(), width=900, height=700)
        chart = self.check_lines("first")
        self.assertTrue(chart.findChild(QQuickItem, "chartDrawing").isVisible())
        self.assertFalse(chart.findChild(QQuickItem, "chartEmpty").isVisible())

    def empty(self, page, chart_id, command):
        self.host(page, width=900, height=700)
        chart = self.check_lines(chart_id)
        self.assertFalse(chart.findChild(QQuickItem, "chartDrawing").isVisible(), "an empty chart draws no axis")
        self.assertFalse(chart.findChild(QQuickItem, "chartSwitch").isVisible())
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
    """R740 on the Plant phase (r45): the Checks card and the Plant card (its Inverter section with the strings) stand
    on their two lines too, cardMargin from the card's border: the head's title and tools, the list and its rows, the
    sections and, inside the open section, what the strings part holds on that section's own lines."""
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

    def test_the_checks_card_stands_on_its_two_lines(self):
        from quick.gestures import wait_for
        # The adaptive layout may initially fold the Checks card on a short desktop.
        self.win.runCommand("focus_checks")
        self.host.bridge.request_checks()
        wait_for(lambda: not self.host.bridge.checks_feed.busy())
        card, rows = self.named("checksPanel"), self.named("checks-list")
        wait_for(lambda: rows.property("count") > 0, 30)
        listed = [i for i in rows.property("contentItem").childItems() if i.objectName().startswith("checks-")]
        self.assertTrue(listed)
        self.on_lines(card, [self.named("checks-tools"), rows] + listed, [rows] + listed)
        self.assertAlmostEqual(card.property("titleX"), card.property("bodyMargin"), msg="the head's title on the line")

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
