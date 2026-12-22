"""Synthetic EPW samples: no weather network, external files or application profile."""
import csv
import json
import tempfile
import unittest
from datetime import datetime, timedelta
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import _setup  # noqa: F401
import numpy as np
import pandas as pd

from _fixtures import capannone, clear_sky_meteo, write_cache
from meridiana.app import weather as weather_api
from meridiana.app.report import energy_register
from meridiana.core.energy import economics, meteo
from meridiana.core.energy.components import ModuleSpec
from meridiana.core.energy.dependencies import load_pvlib
from meridiana.core.energy.simulate import ArraySpec, Losses, simulate
from meridiana.data import atomic


def write_epw(path, *, zone=5.5, period=("1/1", "12/31"), mutate=None, rows=8760):
    with Path(path).open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["LOCATION", "private station text", "", "", "test", "123456", 20, 75, zone, 200])
        for head in ("DESIGN CONDITIONS", "TYPICAL/EXTREME PERIODS", "GROUND TEMPERATURES",
                     "HOLIDAYS/DAYLIGHT SAVINGS", "COMMENTS 1", "COMMENTS 2"):
            writer.writerow([head])
        writer.writerow(["DATA PERIODS", 1, 1, "Data", "Monday", *period])
        local = datetime(1990, 1, 1)
        for i in range(rows):
            row = [2001, local.month, local.day, local.hour + 1, 60, "", 20, 10, 70, 100000,
                   0, 0, 0, i % 1000, 20, 10, 0, 0, 0, 0, 180, 3, *([0] * 13)]
            if mutate is not None and i == 7:
                mutate(row)
            writer.writerow(row)
            local += timedelta(hours=1)


class EPW(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.path = self.folder / "private-name.epw"
        self.site = (45.5226, 9.03)

    def read(self):
        from meridiana.core.energy import epw

        with patch("requests.get") as request:
            raw = epw.read(self.path, *self.site)
        request.assert_not_called()
        return raw

    def test_fractional_zone_keeps_utc_intervals_and_solar_time(self):
        for zone, minute, first in ((5.5, 30, 6), (-3.5, 30, 8757), (1, 0, 1)):
            with self.subTest(zone=zone):
                write_epw(self.path, zone=zone)
                raw = self.read()
                self.assertTrue(meteo.is_epw(raw))
                self.assertEqual(raw["meta"]["version"], "epw")
                self.assertEqual(raw["meta"]["site"], list(self.site))
                station = raw["meta"]["inputs"]["location"]
                self.assertEqual((station["latitude"], station["longitude"]), (20, 75))
                restored = weather_api.typical_year(*self.site, self.folder, embedded=raw, network=False)
                self.assertEqual(len(restored.data), 8760)
                self.assertEqual(str(restored.data.index.tz), "UTC")
                self.assertEqual(restored.data.index[0].minute, minute)
                self.assertEqual(restored.data.index[-1] - restored.data.index[0], timedelta(hours=8759))
                self.assertEqual(restored.time_offset_h, 0.5)
                self.assertEqual((restored.latitude, restored.longitude), self.site)
                self.assertEqual((restored.data.ghi.iloc[0], restored.data.ghi.iloc[-1]),
                                 (first % 1000, ((first - 1) % 8760) % 1000))

    def test_production_and_hourly_balance_keep_the_fractional_epw_phase(self):
        module = ModuleSpec.from_record({"power_kw": 0.45, "length": 2.278, "width": 1.134})
        array = ArraySpec("epw", "EPW trial", 30.0, 0.0, 12, module)
        utc = pd.date_range("2026-01-01", periods=8760, freq="h", tz="UTC")
        load = pd.Series(1.0, index=utc.tz_convert("Europe/Rome"))
        day = pd.date_range("2026-06-21", periods=24, freq="h", tz="UTC")
        for zone, minutes in ((5.5, 30), (-3.5, 30), (-3.75, 45), (1, 0)):
            with self.subTest(zone=zone):
                write_epw(self.path, zone=zone)
                raw = self.read()
                weather = weather_api.typical_year(*self.site, self.folder, embedded=raw, network=False)
                solarposition = load_pvlib().solarposition
                with patch.object(solarposition, "get_solarposition", wraps=solarposition.get_solarposition) as sun:
                    result = simulate(weather, [array], losses=Losses(albedo=0.0), timezone="Europe/Rome")
                pd.testing.assert_index_equal(sun.call_args.args[0], weather.data.index + timedelta(minutes=30))
                production = result.hourly.e_kwh
                self.assertGreater(result.energy_kwh, 0)
                offset = timedelta(minutes=minutes)
                self.assertEqual(production.index[0].tz_convert("UTC"), utc[0] + offset)

                balance = economics.balance(production, load)
                self.assertTrue(balance.index.equals(load.index))
                self.assertAlmostEqual(balance.production.sum(), result.energy_kwh, places=9)
                register = energy_register.frame(result, econ=SimpleNamespace(hourly=balance))
                self.assertAlmostEqual(register.consumption.sum(), load.sum(), places=9)
                self.assertTrue(register.index.equals(load.index))
                for key in ("production", "consumption", "self", "export", "import"):
                    np.testing.assert_allclose(register[key], balance[key], rtol=0, atol=1e-12)
                without_bill = energy_register.frame(result, load=SimpleNamespace(hourly=load))
                self.assertAlmostEqual(without_bill.consumption.sum(), load.sum(), places=9)
                np.testing.assert_allclose(without_bill.production, balance.production, rtol=0, atol=1e-12)

                native = production.tz_convert("UTC")
                after = native.reindex(day + offset).to_numpy()
                before = native.reindex(day + offset - timedelta(hours=1)).to_numpy()
                expected = after * (60 - minutes) / 60 + before * minutes / 60
                observed = balance.production.tz_convert("UTC").reindex(day).to_numpy()
                np.testing.assert_allclose(observed, expected, rtol=0, atol=1e-12)
                np.testing.assert_allclose(balance["self"].tz_convert("UTC").reindex(day), np.minimum(expected, 1))
                if minutes:
                    self.assertFalse(np.allclose(after, observed, rtol=0, atol=1e-12))
                    first = (native.iloc[0] * (60 - minutes) + native.iloc[-1] * minutes) / 60
                    self.assertAlmostEqual(balance.production.iloc[0], first, places=12)
                else:
                    np.testing.assert_array_equal(balance.production.to_numpy(), production.to_numpy())
                sample = ", ".join(f"{a:.3f} to {b:.3f}" for a, b in zip(after[10:13], observed[10:13], strict=True))
                print(f"EPW UTC{zone:+g}, 21 June 10:00-12:00 UTC, native to balance (kWh): {sample}")

    def test_station_source_and_capture_keep_the_import_at_the_chosen_site(self):
        write_epw(self.path)
        raw = self.read()
        self.assertTrue(meteo.usable(raw, *self.site))
        self.assertFalse(meteo.usable(raw, self.site[0] + 0.0001, self.site[1]))
        self.assertFalse(meteo.usable(raw, 20, 75))
        climate = weather_api.typical_year(*self.site, self.folder, embedded=raw, network=False)
        self.assertIn("123456", climate.source.label)
        self.assertIn("km", climate.source.label)
        self.assertIn("January", climate.source.label)
        self.assertNotIn("2001", climate.source.label)
        self.assertEqual(climate.source.ref, "")
        for private in ("private station text", "private-name.epw"):
            self.assertNotIn(private, json.dumps(raw))
            self.assertNotIn(private, climate.source.label)
        project = capannone()
        project.climate = {"tmy": raw}
        write_cache(clear_sky_meteo(), self.folder)
        atomic.write_json(meteo._cache_file(self.folder, "horizon", *self.site),
                          {"fetched": "2026-01-01", "azimuth": [0, 180], "elevation": [0, 0]})
        from meridiana.app import year_weather
        project.climate = year_weather.capture(project, self.folder)
        self.assertIs(project.climate["tmy"], raw)
        self.assertTrue("horizon" in project.climate)

    def test_explicit_header_period_is_distinct_from_the_typical_index_year(self):
        write_epw(self.path, period=("1/1/2001", "12/31/2001"))
        raw = self.read()
        climate = weather_api.typical_year(*self.site, self.folder, embedded=raw, network=False)
        self.assertIn("2001", climate.source.label)
        self.assertNotIn("1990", climate.source.label)

    def test_rejects_bad_rows_and_missing_values_without_leaking_inputs(self):
        for changes in ({3: 7}, {4: 15}, {6: "nan"}, {8: 999}, {9: 999999},
                        {13: 9999}, {14: -1}, {15: "inf"}, {21: 999}, {6: "secret value"}):
            with self.subTest(changes=changes):
                def mutate(row, changes=changes):
                    for key, value in changes.items():
                        row[key] = value

                write_epw(self.path, mutate=mutate)
                with self.assertRaises(meteo.MeteoError) as caught:
                    self.read()
                self.assertNotIn("secret", str(caught.exception))
                self.assertNotIn(self.path.name, str(caught.exception))
        write_epw(self.path, rows=8759)
        with self.assertRaises(meteo.MeteoError):
            self.read()

    def test_truncated_header_unreadable_file_and_invalid_site_raise_meteo_error(self):
        from meridiana.core.energy import epw

        with self.assertRaises(meteo.MeteoError):
            self.read()
        self.path.write_text("LOCATION,private station", encoding="utf-8")
        with self.assertRaises(meteo.MeteoError) as caught:
            self.read()
        self.assertNotIn("private", str(caught.exception))
        with self.assertRaises(meteo.MeteoError):
            epw.read(self.path, 91, 9.03)
        with patch.object(epw, "MAX_BYTES", 4), self.assertRaises(meteo.MeteoError):
            self.read()

    def test_synthetic_and_unidentified_records_have_no_pvgis_attribution(self):
        for raw in (None, {}, {"meta": []}, {"meta": {"version": "6"}}):
            self.assertFalse(meteo.is_epw(raw))
        for metadata, label in (({"radiation_db": "synthetic"}, "synthetic"),
                                ({"radiation_db": "ERA5"}, "local"), ({}, "local")):
            source = meteo._tmy_source({"inputs": {"meteo_data": metadata}})
            self.assertIn(label, source.label.lower())
            self.assertNotIn("PVGIS", source.label)
            self.assertEqual(source.ref, "")

    def test_identified_pvgis_sources_keep_their_versions(self):
        inputs = {"meteo_data": {"radiation_db": "PVGIS-SARAH3", "meteo_db": "ERA5"}}
        for version in (None, "5.3", "6"):
            source = meteo._tmy_source({"inputs": inputs} | ({"version": version} if version else {}))
            self.assertIn(f"PVGIS {version or '5.3'}", source.label)
            self.assertTrue(source.ref)
