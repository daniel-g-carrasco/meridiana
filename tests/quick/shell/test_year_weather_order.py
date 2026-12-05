"""Weather arrival, year validity and cancellation without a real network."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import _setup
from _fixtures import FakePvgis, capannone
from meridiana.app import pipeline, weather_auto
from meridiana.core.energy import meteo
from meridiana.data import year_store
from meridiana.gui.backend.shell_compute import ShellBridge

setUpModule = _setup.keep_global_state


class YearWeatherOrder(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(folder.cleanup)
        self.cache = Path(folder.name)
        self.project = capannone()
        self.bridge = ShellBridge(self.project, self.cache)
        self.addCleanup(self.bridge.close)

    def test_the_result_before_the_horizon_cannot_answer_for_both(self):
        session = self.bridge.session
        with FakePvgis() as service:
            pipeline.weather_of(self.project, self.cache)
            self.assertIsNone(pipeline.horizon_of(self.project, self.cache, fetch=False))
            generation = session.energy_asked(session.expected_layout_keys())
            before = session.year_fingerprint()
            used = session.weather_mark()
            # The typical year is available, so the old application can begin the year here.
            session.energy_done(generation, {"sim": object()})
            self.assertFalse(session.year_outdated())
            year_store.write(self.cache, before, session.energy_key_computed, {"sim": object()}, {}, {})
            pipeline.horizon_of(self.project, self.cache, fetch=True)
        self.assertEqual([url.rsplit("/", 1)[-1] for url, _ in service.asked], ["tmy", "printhorizon"])
        self.assertTrue(session.year_outdated())
        self.assertNotEqual(session.year_fingerprint(), before)
        self.assertFalse(self.bridge._from_store())
        # A result delivered after the horizon arrived must carry the inputs it actually used.
        self.assertTrue(session.energy_done(generation, {"sim": object(), "weather_key": used}))
        self.assertTrue(session.year_outdated())
        self.assertEqual(session.year_changes(), ["the weather"])

    def test_year_waits_for_weather_and_cancel_drops_the_request(self):
        weather = self.bridge.work.center.adopt("Weather", slot=weather_auto.SLOT)
        with patch.object(self.bridge, "_compute") as compute:
            self.bridge._force = True
            self.bridge._launch()
            compute.assert_not_called()
            self.assertTrue(self.bridge.timer.isActive())
            self.bridge.cancelCompute()
            self.assertFalse(self.bridge.timer.isActive())
            self.assertFalse(self.bridge.computing)
            self.assertFalse(self.bridge._force)
            weather.end()
            compute.assert_not_called()

    def test_finished_weather_leaves_the_requested_offline_fallback_available(self):
        with FakePvgis() as service:
            pipeline.weather_of(self.project, self.cache)
        weather = self.bridge.work.center.adopt("Weather", slot=weather_auto.SLOT)
        with FakePvgis(fail=True) as offline, patch.object(self.bridge, "_compute") as compute:
            self.bridge._launch()
            compute.assert_not_called()
            weather.end()
            self.bridge.timer.stop()
            self.bridge._launch()
            compute.assert_called_once()
            self.assertIsNone(pipeline.horizon_of(self.project, self.cache, fetch=False))
        self.assertEqual(len(service.asked), 1)
        self.assertEqual(offline.asked, [])

    def test_disabled_horizon_is_ignored_by_the_year_key(self):
        self.project.energy["losses"] = {"use_horizon": False}
        with FakePvgis():
            pipeline.weather_of(self.project, self.cache)
            mark = self.bridge.session.weather_mark()
            pipeline.horizon_of(self.project, self.cache, fetch=True)
        self.assertEqual(mark[1], "")
        self.assertEqual(self.bridge.session.weather_mark(), mark)

    def test_corrupt_horizon_needs_no_network_in_offline_mode(self):
        with FakePvgis():
            pipeline.weather_of(self.project, self.cache)
        path = meteo._cache_file(self.cache, "horizon", self.project.site.lat, self.project.site.lon)
        path.write_text('{"azimuth":[0,180],"elevation":[0],"fetched":"2026-11-26"}', encoding="utf-8")
        with FakePvgis(fail=True) as offline:
            self.assertIsNone(pipeline.horizon_of(self.project, self.cache, fetch=False))
            self.assertEqual(self.bridge.session.weather_mark()[1], "")
        self.assertEqual(offline.asked, [])

    def test_late_inputs_and_results_of_a_different_project_are_ignored(self):
        session = self.bridge.session
        generation = session.energy_asked(session.expected_layout_keys())
        old_project = self.project
        new = capannone()
        new.site.lat += .1
        session.take(new, None, saved=True)
        with FakePvgis():
            pipeline.weather_of(old_project, self.cache)
            pipeline.horizon_of(old_project, self.cache, fetch=True)
        seen = []
        session.subscribe(seen.append)
        auto = weather_auto.Auto(session, self.bridge.work.center, self.cache, lambda: False)
        self.addCleanup(auto.close)
        auto._done({"site": (old_project.site.lat, old_project.site.lon), "fetched": ["horizon"]}, False)
        self.assertEqual(session.weather_mark(), ("", ""))
        self.assertFalse(session.energy_done(generation, {"sim": object()}))
        self.assertEqual(session.energy, {})
        self.assertEqual(seen, [])
