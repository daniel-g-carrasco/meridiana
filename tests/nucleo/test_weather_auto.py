"""The site's weather fetched through the jobs' center and reported to the current session."""
import os
import tempfile
import threading
import time
import unittest
from pathlib import Path
from unittest.mock import patch

import _setup  # noqa: F401

from _fixtures import FakePvgis, capannone
from meridiana.app import weather_auto
from meridiana.app.session import ProjectSession
from meridiana.app.work.center import Center

POLL = 0.01


class WeatherByItself(unittest.TestCase):
    def setUp(self):
        self.posted = threading.Event()
        self.center = Center(self.posted.set)
        self.addCleanup(self.center.close)
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.cache = Path(folder.name)
        self.session = ProjectSession(capannone())
        self.fetched = []
        self.arrivals = []
        self.session.subscribe(self.center.changed, at_once=True)
        self.session.subscribe(self.weather_arrived)
        off = os.environ.pop(weather_auto.OFF, None)
        if off is not None:
            self.addCleanup(os.environ.__setitem__, weather_auto.OFF, off)

    def until(self, condition, seconds=20.0) -> bool:
        end = time.monotonic() + seconds
        while time.monotonic() < end:
            self.posted.clear()
            self.center.pump()
            if condition():
                return True
            self.posted.wait(POLL)
        return condition()

    def weather_arrived(self, topics):
        if "weather" in topics:
            self.arrivals.append(self.session.project.site.lat)

    def pvgis(self, works=True):
        """The weather's functions of the year, on a cache of the test's own: what is fetched is at hand after."""
        def at_hand(project, cache, refresh=False):
            return bool(self.fetched)

        def fetch(project, cache, refresh=False):
            if not works:
                from meridiana.core.energy import meteo
                raise meteo.MeteoError("PVGIS does not answer")
            self.fetched.append((project.site.lat, project.site.lon))
        return (patch('meridiana.app.pipeline.weather_at_hand', side_effect=at_hand),
                patch('meridiana.app.pipeline.weather_of', side_effect=fetch),
                patch('meridiana.app.weather_job.horizon_missing', return_value=False))

    def auto(self, network=True):
        auto = weather_auto.Auto(self.session, self.center, self.cache, lambda: network)
        self.addCleanup(auto.close)
        return auto

    def test_missing_weather_is_fetched_with_its_row_and_the_session_is_told(self):
        a, b, c = self.pvgis()
        with a, b, c:
            auto = self.auto()
            rows = self.center.rows()
            self.assertEqual([r['slot'] for r in rows], [weather_auto.SLOT], 'the row in the one bar, at once')
            self.assertTrue(rows[0]['cancellable'])
            self.assertTrue(self.until(lambda: auto.handle is None))
        self.assertEqual(len(self.fetched), 1)
        self.assertEqual(self.arrivals, [self.session.project.site.lat])

    def test_weather_at_hand_fetches_nothing(self):
        self.fetched.append('already')
        a, b, c = self.pvgis()
        with a, b, c:
            auto = self.auto()
            self.assertIsNone(auto.handle)
            self.assertEqual(self.center.rows(), [])

    def test_without_the_network_nothing_is_asked(self):
        a, b, c = self.pvgis()
        with a, b, c:
            auto = self.auto(network=False)
            self.assertIsNone(auto.handle)

    def test_pvgis_that_does_not_answer_is_said_and_nothing_waits(self):
        told = []
        self.center.tell = told.append
        a, b, c = self.pvgis(works=False)
        with a, b, c:
            auto = self.auto()
            self.assertTrue(self.until(lambda: auto.handle is None))
        self.assertEqual(self.arrivals, [])
        self.assertTrue(told and 'PVGIS' in told[0], told)
        self.assertEqual(self.center.failed_slot, weather_auto.SLOT, 'the status bar offers its retry (work.RETRY_COMMANDS)')

    def test_the_tests_windows_fetch_nothing(self):
        os.environ[weather_auto.OFF] = '1'
        self.addCleanup(os.environ.pop, weather_auto.OFF, None)
        a, b, c = self.pvgis()
        with a, b, c:
            self.assertIsNone(self.auto().handle)

    def test_a_late_response_does_not_announce_weather_for_the_new_project(self):
        old_lat = self.session.project.site.lat
        new = capannone()
        new.site.lat += .1
        with FakePvgis() as service:
            service.hold(old_lat)
            auto = self.auto()
            self.assertTrue(self.until(service.waiting.is_set))
            self.session.take(new, None, saved=True)
            service.release()
            self.assertTrue(self.until(lambda: auto.handle is None))
        self.assertEqual(self.arrivals, [new.site.lat])



class NearSite(unittest.TestCase):
    """R734: a site moved by a few metres keeps the typical year already in the cache (MOVE_M, as R196 for the
    project's own); farther, it is another site."""

    def test_a_site_moved_a_little_finds_the_year_in_the_cache(self):
        from meridiana.core.energy import meteo
        with tempfile.TemporaryDirectory() as folder:
            cache = Path(folder)
            path = meteo._cache_file(cache, "tmy", 45.5300, 9.0400)
            path.parent.mkdir(parents=True)
            path.write_text("{}", encoding="utf-8")
            self.assertTrue(meteo.cached(45.5300, 9.0400, cache))
            self.assertTrue(meteo.cached(45.5310, 9.0405, cache), "about 120 m away: the same weather")
            self.assertFalse(meteo.cached(45.5400, 9.0400, cache), "about 1,1 km away: another site")
            self.assertEqual(meteo._cached_path(cache, "tmy", 45.5310, 9.0405), path)


if __name__ == '__main__':
    unittest.main()
