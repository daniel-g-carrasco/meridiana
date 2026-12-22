"""Calculated weather provenance in reports, exports and calculation records."""

import json
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import _setup  # noqa: F401
from _fixtures import clear_sky_meteo

from meridiana.app import pipeline
from meridiana.app.assistant import tools
from meridiana.app.exchange.pvsyst import mapping
from meridiana.app.exchange.pvsyst.project import ProjectFile
from meridiana.app.report import chapters
from meridiana.app.report.register import Register
from meridiana.core.energy import meteo
from meridiana.core.energy.pedigree import Source, limits
from meridiana.core.energy.simulate import ArraySpec, ModuleSpec, simulate
from meridiana.core.model.model import Project


class WeatherProvenance(unittest.TestCase):
    def presentations(self, weather):
        project = Project()
        with tempfile.TemporaryDirectory() as folder, \
                patch.object(pipeline, "weather_of", return_value=weather), \
                patch.object(pipeline, "horizon_of", return_value=None):
            return pipeline.compute(project, {}, Path(folder), fetch=True)

    def test_presentations_keep_the_full_source_and_do_not_invent_a_download(self):
        for source, fetched in (
                (Source("data", "Synthetic hourly weather"), False),
                (Source("data", "EPW, Example Station, 2004–2020, 38 km"), False),
                (Source("data", "PVGIS TMY, 2005–2023", meteo.PVGIS_URL + "tmy"), True)):
            with self.subTest(source=source.label):
                out = self.presentations(replace(clear_sky_meteo(), source=source))
                for text in (out.meteo_text, out.meteo_brief[0]):
                    self.assertIn(source.label, text)
                    self.assertEqual("fetched" in text, fetched)

    def test_report_and_register_show_the_source_period_and_distance_from_calculation(self):
        from meridiana.gui.paper.report import write_register_csv

        label = "EPW, Example Station, 2004–2020, 38 km"
        weather = replace(clear_sky_meteo(), source=Source("data", label))
        module = ModuleSpec.from_record({"power_kw": .45, "length": 2.278, "width": 1.134})
        sim = simulate(weather, [ArraySpec("a", "Test array", 30, 0, 12, module)])
        self.assertNotIn("PVGIS", sim.record.find("sun").explanation)
        project = Project(name="Example")
        energy = {"sim": sim, "meteo_text": self.presentations(weather).meteo_text}
        ctx = chapters.Context(project, energy, lambda name, make: "", {}, Register(False, []))
        for chapter in (chapters.site, chapters.parameters, chapters.summary):
            with self.subTest(chapter=chapter.__name__):
                text = json.dumps(chapter(ctx), ensure_ascii=False)
                self.assertIn(label, text)
                self.assertNotIn("fetched", text)
        with tempfile.TemporaryDirectory() as folder:
            csv = Path(folder) / "register.csv"
            write_register_csv(project, energy, csv)
            text = csv.read_text(encoding="utf-8-sig")
            self.assertIn(f"# Weather: {label}", text)
            self.assertNotIn("fetched", text)
        host = SimpleNamespace(energy=lambda: energy)
        outcome = tools.read_results(host, tools.State(), "production")
        self.assertEqual(json.loads(outcome.content)["weather_source"], label)

    def test_notes_do_not_attribute_imported_weather_to_pvgis(self):
        self.assertFalse(any("PVGIS typical year only" in note for note in limits()))
        _, notes = mapping.to_project(ProjectFile(Path("Example.PRJ"), met_file="Example.MET"), [])
        self.assertTrue(any("Example.MET" in note for note in notes.approximated))
        self.assertFalse(any("PVGIS" in note for note in notes.approximated))
