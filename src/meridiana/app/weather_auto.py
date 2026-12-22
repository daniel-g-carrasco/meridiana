"""One weather request per current site and permission state, with explicit retries."""
from __future__ import annotations

import os
from pathlib import Path
from threading import Event

from meridiana.app import pipeline, weather_job, year_weather
from meridiana.core.energy import meteo
from meridiana.i18n import _

SLOT = "weather_auto"
FAILED_TOPIC = "pvgis:failed"
OFF = "MERIDIANA_NO_NETWORK"


class Auto:
    def __init__(self, session, center, cache, network, recompute=None, notice=None):
        self.session, self.center, self.cache = session, center, Path(cache)
        self.network, self.recompute = network, recompute
        self.notice = notice or (lambda text, action: None)
        self.probe = self.candidate = None
        self.offer_pending = False
        self._location = self._site()
        self._station_allowed = self._online_allowed("epw")
        self._stop_station = Event()
        self.handle = None
        self.error = ""
        self._attempt = None
        self._closed = False
        self._allowed = self._online_allowed()
        session.subscribe(self._changed, at_once=True)
        self.look()
        self.check_return()

    def _site(self):
        site = self.session.project.site
        return float(site.lat), float(site.lon)

    def _online_allowed(self, service="pvgis"):
        return self.session.project.online_allowed(service, self.network())

    def _backup(self):
        return meteo.station_backup(year_weather.embedded(self.session.project)[1])

    def check_return(self):
        """A low-frequency check for an automatically selected station, never for a manual file."""
        if (self._closed or os.environ.get(OFF) or self.candidate or self.probe or (self.handle and self.handle.active)
                or not self._online_allowed("epw") or not self._backup()):
            return
        self.probe = self.center.submit(
            weather_job.RECOVERY, weather_job.request_of(self.session.photo(), self.cache, self.network()),
            on_done=self._checked, on_failed=lambda *_: self._clear_probe())

    def _clear_probe(self):
        if self.probe is not None and self.probe.active:
            self.probe.cancel()
        self.probe = self.candidate = None
        self.offer_pending = False

    def _checked(self, result, stale):
        self.probe = None
        if (result and not stale and not self._closed and result["site"] == self._site()
                and self._online_allowed("epw") and self._backup()):
            self._offer(result)

    def _offer(self, result):
        self.candidate = result
        self.offer_pending = True
        self.remind()

    def remind(self):
        if self.offer_pending and self.candidate:
            self.notice(_("PVGIS is available again. Keep the EPW or switch and recalculate."), "use_pvgis")

    def keep_epw(self):
        # A manual refresh can bring the choice back without another network transfer.
        self.offer_pending = False

    def accept_pvgis(self):
        """Apply only the validated result that was offered for these exact inputs."""
        result = self.candidate
        if (result and not self._closed and result["site"] == self._site() and self._online_allowed()
                and meteo.is_epw(year_weather.embedded(self.session.project)[1])):
            self._apply_climate(_("Weather from PVGIS"), result["climate"])
            self.notice(_("PVGIS has replaced the EPW. Undo restores the previous weather."), "")
            self._warn_horizon(result)

    def _warn_horizon(self, result):
        if result.get("warning"):
            self._failed(None, result["warning"])
            self.center.warn(SLOT, self.error)

    def wanted(self) -> bool:
        project = self.session.project
        # A local year is an explicit choice. Do not fetch a missing horizon just because a file was opened.
        return (not os.environ.get(OFF) and any(self._site()) and not meteo.is_epw(year_weather.embedded(project)[1])
                and self._online_allowed()
                and (not pipeline.weather_at_hand(project, self.cache)
                     or weather_job.horizon_missing(project, self.cache)))

    def look(self, *, settle=False, interactive=False):
        if self._closed or (self.handle is not None and self.handle.active):
            return self.handle
        if self._attempt == self._site() and not interactive:
            return None
        if self.wanted() or (interactive and self._online_allowed()):
            return self._submit(refresh=False, settle=settle)
        return None

    def fetch(self) -> str:
        """Explicit refresh, or the action to take before a request is allowed."""
        project = self.session.project
        network = self.network()
        if not project.online_allowed("pvgis", network):
            local = pipeline.weather_at_hand(project, self.cache)
            why = weather_job.refusal(project, network, local)
            return weather_job.with_local(why, project, self.cache, local)
        if self.candidate:
            self._offer(self.candidate)
        elif self.handle is None or not self.handle.active:
            self._submit(refresh=True)
        return ""

    def import_epw(self, path, accepted):
        """Keep the previous year until a complete local year for this project has passed validation."""
        site = self._site()

        def apply(raw, stale):
            if stale or self._closed or self._site() != site:
                return
            self._cancel()
            self.error = ""
            self._attempt = site
            self._apply_climate(_("Import weather from EPW"), {"tmy": raw})
            accepted(meteo._tmy_source(raw["meta"]).label)

        return self.center.submit(weather_job.IMPORT_EPW, {"path": str(path), "site": site}, on_done=apply)

    def _apply_climate(self, title, climate):
        previous, valid = year_weather.embedded(self.session.project)
        if "horizon" not in climate and valid is not None and meteo.horizon_usable(previous.get("horizon")):
            climate = dict(climate, horizon=previous["horizon"])
        topics = self.session.edit(title, lambda p: setattr(p, "climate", climate))
        if "weather" not in topics:
            self.session.changed("weather")
        if self.recompute is not None:
            self.recompute()

    def _submit(self, *, refresh, settle=False):
        self._clear_probe()
        self._attempt = self._site()
        self.error = ""
        self._stop_station = Event()
        self.handle = self.center.submit(
            weather_job.MANAGED, build=lambda: dict(weather_job.request_of(
                self.session.photo(), self.cache, self.network(), refresh=refresh),
                preview=refresh and meteo.is_epw(year_weather.embedded(self.session.project)[1]),
                allow_station=not os.environ.get(OFF), stop_station=self._stop_station),
            slot=SLOT, on_done=self._done, on_failed=self._failed, settle=settle)
        return self.handle

    def _cancel(self):
        self._clear_probe()
        if self.handle is not None and self.handle.active:
            self.handle.cancel()
        self.handle = None

    def close(self) -> None:
        self._closed = True
        if self._changed in self.session.listeners:
            self.session.listeners.remove(self._changed)
        self._cancel()

    def _changed(self, topics) -> None:
        if "weather" in topics:
            self.error = ""
            self._cancel()
        if self._closed or not (weather_job.KIND.follows(topics) or weather_job.PERMISSION_TOPICS.intersection(topics)):
            return
        allowed = self._online_allowed()
        station = self._online_allowed("epw")
        moved = "file" in topics or self._site() != self._location
        if not moved and (allowed, station) == (self._allowed, self._station_allowed):
            return
        start = moved or (allowed and not self._allowed) or (station and not self._station_allowed)
        self._location = self._site()
        self._allowed, self._station_allowed = allowed, station
        if not moved and allowed and not station and not start:
            # Only the backup was revoked. Do not lose or repeat an authorized PVGIS download.
            self._stop_station.set()
            self._clear_probe()
            return
        self._cancel()
        if start or not allowed:
            self._attempt = None
            self.error = ""
        if start:
            self.look(settle=True)
            self.check_return()

    def _done(self, result, stale) -> None:
        self.handle = None
        project = self.session.project
        if (self._closed or stale or result["site"] != self._site()
                or not project.online_allowed("pvgis", self.network())):
            return
        if result.get("station"):
            if self._online_allowed("epw"):
                self._apply_climate(_("EPW backup from OneBuilding"), result["climate"])
                self.notice(_("PVGIS is unavailable. Using the OneBuilding EPW until you choose to switch."), "")
            return
        if result.get("climate") and meteo.is_epw(year_weather.embedded(project)[1]):
            self._offer(result)
            return
        if result.get("climate"):
            self._apply_climate(_("Weather from PVGIS"), result["climate"])
        elif result["fetched"]:
            self.session.changed("weather")
        self._warn_horizon(result)

    def _failed(self, _kind, sentence) -> None:
        self.handle = None
        self.error = sentence
        self.session.changed(FAILED_TOPIC)
