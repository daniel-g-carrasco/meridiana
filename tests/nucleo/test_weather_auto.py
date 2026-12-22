"""The site's weather fetched through the jobs' center and reported to the current session."""
import os
import tempfile
import threading
import time
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import _setup  # noqa: F401

from _fixtures import FakePvgis, capannone
from meridiana.core.energy import meteo
from meridiana.app import irradiance_job, weather_auto, weather_job
from meridiana.app.sun_map import SunMap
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

        def fetch(project, cache, refresh=False, **options):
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

    def test_corrupt_cache_is_not_weather_at_hand(self):
        from meridiana.app import pipeline
        from meridiana.core.energy import meteo

        site = self.session.project.site
        path = meteo._cache_file(self.cache, "tmy", site.lat, site.lon)
        path.parent.mkdir()
        path.write_text('{"columns": {}}', encoding="utf-8")
        self.assertFalse(pipeline.weather_at_hand(self.session.project, self.cache))

    def test_disabling_pvgis_cancels_the_active_row(self):
        enabled = True
        a, b, c = self.pvgis()
        with a, b, c:
            auto = weather_auto.Auto(self.session, self.center, self.cache, lambda: enabled)
            self.addCleanup(auto.close)
            self.assertTrue(auto.handle.active)
            enabled = False
            self.session.changed("settings:network_pvgis")
            self.assertEqual(self.center.rows(), [])

    def test_independent_privacy_changes_keep_the_pvgis_attempt(self):
        for reserved in (False, True):
            with self.subTest(reserved=reserved):
                def reserve(project, reserved=reserved):
                    project.reserved = reserved
                    project.network_consent = {"pvgis": reserved, "tiles": True}
                self.session.edit("Privacy", reserve)
                a, b, c = self.pvgis(works=False)
                with a, b, c:
                    auto = self.auto()
                    handle = auto.handle
                    self.session.edit("Tiles", lambda p: p.network_consent.update(tiles=False))
                    self.assertIs(auto.handle, handle)
                    self.assertTrue(handle.active)
                    auto.close()
                    self.assertFalse(self.center.rows())

    def test_reserved_project_revocation_stops_weather_and_requires_pvgis_consent(self):
        def reserve(project):
            project.reserved = True
            project.network_consent = {"pvgis": True, "tiles": True}
        self.session.edit("Privacy", reserve)
        a, b, c = self.pvgis(works=False)
        with a, b, c:
            auto = self.auto()
            handle = auto.handle
            self.session.edit("Revoke PVGIS", lambda p: p.network_consent.update(pvgis=False))
            self.assertEqual(handle.state, "cancelled")
            self.assertEqual(self.center.rows(), [])
            self.assertIn("Properties", auto.fetch())
            self.session.edit("Allow PVGIS", lambda p: p.network_consent.update(pvgis=True))
            self.assertTrue(auto.handle.active)

    def test_independent_privacy_changes_do_not_retry_a_failure(self):
        told = []
        self.center.tell = told.append
        a, b, c = self.pvgis(works=False)
        with a, b, c:
            auto = self.auto()
            self.assertTrue(self.until(lambda: auto.handle is None))
            self.session.edit("Tiles", lambda p: p.network_consent.update(tiles=True))
            self.assertIsNone(auto.handle)
            self.assertEqual(len(told), 1)

    def test_revocation_prevents_the_fallback_and_reenabling_fetches_once(self):
        enabled = True
        site = self.session.project.site
        with FakePvgis(fail=True) as service:
            service.hold(site.lat)
            auto = weather_auto.Auto(self.session, self.center, self.cache, lambda: enabled)
            self.addCleanup(auto.close)
            self.assertTrue(self.until(service.waiting.is_set))
            enabled = False
            self.session.changed("settings:network_pvgis")
            self.assertEqual(self.center.rows(), [])
            service.release()
            enabled = True
            service.fail = False
            self.session.changed("settings:network_pvgis")
            self.assertTrue(self.until(lambda: auto.handle is None))
            self.assertEqual(self.arrivals, [site.lat])
            self.assertFalse(any(url.startswith("https://photovoltaic-") for url, _ in service.asked))

    def test_failure_is_not_repeated_until_the_user_retries(self):
        told = []
        self.center.tell = told.append
        with FakePvgis(fail=True) as service:
            auto = self.auto()
            self.assertTrue(self.until(lambda: auto.handle is None))
            auto.look()
            self.assertFalse(self.center.rows())
            self.assertEqual(len(told), 1)
            service.fail = False
            self.assertEqual(auto.fetch(), "")
            self.assertTrue(self.until(lambda: auto.handle is None))
            self.assertIn("tmy", self.session.project.climate)
            self.assertEqual(len(told), 1)

    def station(self):
        from calcoli.test_epw import write_epw
        from meridiana.core.energy import epw

        project = self.session.project
        project.network_consent = project.consent_for("epw", True)
        path = self.cache / "example.epw"
        write_epw(path)
        raw = epw.read(path, project.site.lat, project.site.lon)
        raw["meta"].update(provider="OneBuilding", period=[2011, 2025])
        return raw

    def test_backup_is_announced_and_the_return_of_pvgis_requires_a_choice(self):
        from meridiana.app import pipeline

        raw, notices = self.station(), []
        with FakePvgis(fail=True) as service, patch.object(weather_job, "_station", return_value=raw) as backup:
            auto = weather_auto.Auto(self.session, self.center, self.cache, lambda: True,
                                     notice=lambda *args: notices.append(args))
            self.addCleanup(auto.close)
            self.assertTrue(self.until(lambda: auto.handle is None))
            self.assertEqual(len(service.asked), 2)
            backup.assert_called_once()
            self.assertIn("EPW", notices[-1][0])
            self.assertFalse(auto.error)
            label = pipeline.weather_of(self.session.project, self.cache, network=False).source.label
            self.assertIn("OneBuilding", label)
            self.assertIn("2011-2025", label)
            auto.check_return()
            self.assertTrue(self.until(lambda: auto.probe is None))
            self.assertEqual(len(notices), 1)
            service.fail = False
            auto.check_return()
            self.assertTrue(self.until(lambda: auto.probe is None))
            self.assertEqual(notices[-1][1], "use_pvgis")
            self.assertEqual(pipeline.weather_of(self.session.project, self.cache, network=False).source.label, label)
            calls = len(service.asked)
            auto.check_return()
            self.assertEqual(len(service.asked), calls)
            auto.accept_pvgis()
            self.assertIn("PVGIS 5.3", pipeline.weather_of(self.session.project, self.cache, network=False).source.label)
            self.session.undo.undo()
            self.assertEqual(pipeline.weather_of(self.session.project, self.cache, network=False).source.label, label)
            self.session.undo.redo()
            self.assertIn("PVGIS 5.3", pipeline.weather_of(self.session.project, self.cache, network=False).source.label)

    def test_refusal_protects_the_station_and_manual_epw_is_never_probed(self):
        raw = self.station()
        del raw["meta"]["provider"]
        self.session.project.network_consent = {}
        with FakePvgis(fail=True) as service, patch.object(weather_job, "_station") as backup:
            auto = self.auto()
            self.assertTrue(self.until(lambda: auto.handle is None))
            self.assertTrue(auto.error)
            backup.assert_not_called()
            self.session.edit("Import", lambda p: setattr(p, "climate", {"tmy": raw}))
            self.session.edit("Allow backup", lambda p: setattr(p, "network_consent", p.consent_for("epw", True)))
            auto.check_return()
            auto.look()
            self.assertEqual(len(service.asked), 2)
            self.assertIsNone(auto.probe)
            backup.assert_not_called()

    def test_explicit_pvgis_offer_does_not_change_the_epw_or_the_horizon_cache(self):
        from meridiana.app import year_weather

        raw, notices = self.station(), []
        del raw["meta"]["provider"]
        self.session.project.climate = {"tmy": raw}
        original = year_weather.capture(self.session.project, self.cache)
        with FakePvgis() as network:
            auto = weather_auto.Auto(self.session, self.center, self.cache, lambda: True,
                                     notice=lambda *args: notices.append(args))
            self.addCleanup(auto.close)
            self.assertFalse(network.asked)
            auto.fetch()
            self.assertTrue(self.until(lambda: auto.handle is None))
            self.assertIsNotNone(auto.candidate)
            self.assertEqual(year_weather.capture(self.session.project, self.cache), original)
            self.assertFalse(list(self.cache.rglob("*.json")), "no preview data in the shared cache")
            auto.keep_epw()
            self.session.changed("project:site")
            self.assertIsNotNone(auto.candidate)
            self.assertEqual(len(notices), 1)
            auto.fetch()
            self.assertEqual(len(notices), 2)
            auto.accept_pvgis()
            self.assertEqual(self.session.project.climate["tmy"]["meta"]["version"], "5.3")

    def test_unrelated_site_events_and_removing_a_backup_permission_do_not_retry(self):
        self.station()
        with FakePvgis(fail=True) as service, patch.object(weather_job, "_station", side_effect=meteo.MeteoError("Offline")):
            auto = self.auto()
            self.assertTrue(self.until(lambda: auto.handle is None))
            attempts = len(service.asked)
            self.session.changed("project:site")
            self.session.edit("Revoke", lambda p: setattr(p, "network_consent", {}))
            self.assertIsNone(auto.handle)
            self.assertIsNone(auto.probe)
            self.assertEqual(len(service.asked), attempts)

    def test_revoking_only_the_station_keeps_the_primary_download(self):
        self.station()
        with FakePvgis() as service, patch.object(weather_job, "_station") as backup:
            service.hold(self.session.project.site.lat)
            auto = self.auto()
            self.assertTrue(self.until(service.waiting.is_set))
            handle = auto.handle
            self.session.edit("Revoke fallback", lambda p: setattr(p, "network_consent", {}))
            service.release()
            self.assertIs(auto.handle, handle)
            self.assertTrue(self.until(lambda: auto.handle is None))
            self.assertTrue(self.arrivals)
            backup.assert_not_called()

    def test_revoking_the_station_interrupts_its_transfer(self):
        raw = self.station()
        entered, release, completed = threading.Event(), threading.Event(), threading.Event()

        def transfer(lat, lon, cache, checkpoint):
            entered.set()
            release.wait(5)
            checkpoint()
            completed.set()
            return raw

        with FakePvgis(fail=True), patch("meridiana.app.epw_online.download", side_effect=transfer):
            auto = self.auto()
            self.assertTrue(self.until(entered.is_set))
            self.session.edit("Revoke fallback", lambda p: setattr(p, "network_consent", {}))
            release.set()
            self.assertTrue(self.until(lambda: auto.handle is None))
            self.assertFalse(completed.is_set())
            self.assertFalse(self.session.project.climate)
            self.assertIn("PVGIS", auto.error)

    def test_revocation_and_switch_forget_any_pending_replacement(self):
        raw = self.station()
        self.session.project.climate = {"tmy": raw}
        with FakePvgis() as service:
            auto = self.auto()
            self.assertTrue(self.until(lambda: auto.candidate is not None))
            self.session.edit("Revoke", lambda p: setattr(p, "network_consent", {}))
            self.assertIsNone(auto.candidate)
            auto.accept_pvgis()
            self.assertEqual(self.session.project.climate["tmy"], raw)
            service.hold(self.session.project.site.lat)
            self.session.undo.undo()
            self.assertTrue(self.until(service.waiting.is_set))
            new = capannone()
            new.reserved = True
            self.session.take(new, None, saved=True)
            service.release()
            self.assertIsNone(auto.probe)
            self.assertIsNone(auto.candidate)
            auto.accept_pvgis()
            self.assertFalse(new.climate)

    def map_with_simulated_calculation(self, auto):
        sun = SunMap(self.center, self.session, self.cache, settings=SimpleNamespace(network_pvgis=True))
        sun.weather_auto = auto
        self.addCleanup(sun.close)
        submit = self.center.submit
        asked = []

        def simulate(kind, *args, **kwargs):
            if kind is irradiance_job.KIND:
                asked.append(kwargs["on_done"])
                return SimpleNamespace(active=False)
            return submit(kind, *args, **kwargs)

        mocks = patch.object(self.center, "submit", side_effect=simulate)
        mocks.start()
        self.addCleanup(mocks.stop)
        site = self.session.project.site
        return sun, asked, {"missing": irradiance_job.WEATHER, "site": (site.lat, site.lon)}

    def test_map_can_retry_once_for_a_new_explicit_gesture(self):
        with FakePvgis(fail=True) as service:
            auto = self.auto()
            self.assertTrue(self.until(lambda: auto.handle is None))
            self.assertEqual(len(service.asked), 2)
            sun, asked, missing = self.map_with_simulated_calculation(auto)
            sun.set_on(True)
            asked.pop(0)(missing, False)
            self.assertIsNotNone(auto.handle)
            self.assertTrue(self.until(lambda: auto.handle is None))
            self.assertEqual(len(service.asked), 4)
            self.session.changed("weather")
            asked.pop(0)(missing, False)
            self.assertIsNone(auto.handle)
            sun.set_on(False)
            sun.set_on(True)
            asked.pop(0)(missing, False)
            self.assertTrue(self.until(lambda: auto.handle is None))
            self.assertEqual(len(service.asked), 6)

    def test_a_manual_refresh_keeps_the_year_and_reports_only_the_missing_horizon(self):
        import requests

        from _fixtures import clear_sky_meteo, write_cache
        from meridiana.app import year_weather

        old = {"fetched": "2026-01-01", "azimuth": [0.0, 180.0], "elevation": [1.0, 2.0]}
        write_cache(clear_sky_meteo(), self.cache)
        raw = year_weather.Weather().typical(self.session.project, self.cache).raw
        self.session.edit("Previous year", lambda p: setattr(p, "climate", {"tmy": raw, "horizon": old}))
        self.arrivals.clear()
        told, recomputed = [], []
        self.center.tell = told.append
        with FakePvgis() as service:
            def get(url, *args, **kwargs):
                if url.endswith(("printhorizon", "horizon-profile")):
                    raise requests.Timeout
                return service.get(url, *args, **kwargs)

            with patch.object(requests, "get", side_effect=get), patch.dict(os.environ, {weather_auto.OFF: "1"}):
                auto = self.auto()
                auto.recompute = lambda: recomputed.append(True)
                self.assertEqual(auto.fetch(), "")
                self.assertTrue(self.until(lambda: auto.handle is None))
                self.assertIn("tmy", self.session.project.climate)
                self.assertEqual(len(self.arrivals), 1)
                self.assertEqual(recomputed, [True])
                self.assertEqual(self.session.project.climate.get("horizon"), old)
                self.assertIn("horizon", auto.error)
                self.assertEqual(told, [auto.error])

    def test_map_reuses_typical_year_when_horizon_fails_without_retrying(self):
        import requests

        told = []
        self.center.tell = told.append
        with FakePvgis() as service, patch.object(weather_job, "horizon_missing", return_value=True):
            def get(url, *args, **kwargs):
                if url.endswith(("printhorizon", "horizon-profile")):
                    raise requests.Timeout
                return service.get(url, *args, **kwargs)

            with patch.object(requests, "get", side_effect=get) as transport:
                auto = self.auto()
                sun, asked, missing = self.map_with_simulated_calculation(auto)
                sun.set_on(True)
                asked.pop(0)(missing, False)
                self.assertTrue(self.until(lambda: auto.handle is None))
                self.assertIn("Local weather data", auto.error)
                self.assertEqual(len(asked), 1)
                asked.pop(0)(missing, False)
                self.assertIsNone(auto.handle, "even an inconsistent map result must not loop")
                self.assertEqual(transport.call_count, 3)
                self.assertEqual(told, [auto.error])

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
