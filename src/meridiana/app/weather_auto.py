"""Fetch missing weather when the project allows it, with a cancellable row in the jobs' bar.

A year requested while this job is active waits for the whole attempt (R670). Completion tells the
session that the available climate changed. Cancelling the year leaves no request for this job to restart.
The data are kept in the site's cache, and the manual fetch command remains available."""

from __future__ import annotations

import os
from pathlib import Path

from meridiana.app import pipeline, weather_job

SLOT = "weather_auto"
TOPICS = ("project:site", "project:privacy", "file")
OFF = "MERIDIANA_NO_NETWORK"        # set by the tests' common base (tests/_setup.quick_isolation): nothing fetched


class Auto:
    def __init__(self, session, center, cache, network):
        """`network()`: the settings' switch of PVGIS."""
        self.session, self.center, self.cache = session, center, Path(cache)
        self.network = network
        self.handle = None
        self._closed = False
        session.subscribe(self._changed)
        self.look()

    def wanted(self) -> bool:
        """Whether weather used by the year is missing and may be fetched now."""
        if os.environ.get(OFF):
            return False
        project = self.session.project
        site = getattr(project, "site", None)
        if site is None or (not site.lat and not site.lon):
            return False
        if weather_job.refusal(project, bool(self.network())):
            return False
        return not pipeline.weather_at_hand(project, self.cache) or weather_job.horizon_missing(project, self.cache)

    def look(self) -> None:
        """The job started when the weather is missing and none is on its way (a change of the site restarts the one on
        its way by itself: the kind follows project:site)."""
        if self._closed or (self.handle is not None and self.handle.active):
            return
        if not self.wanted():
            return
        self.handle = self.center.submit(
            weather_job.KIND, build=lambda: weather_job.request_of(self.session.photo(), self.cache, self.network()),
            slot=SLOT, on_done=self._done, on_failed=self._failed)

    def close(self) -> None:
        self._closed = True
        if self._changed in self.session.listeners:
            self.session.listeners.remove(self._changed)
        if self.handle is not None and self.handle.active:
            self.handle.cancel()

    # inside

    def _changed(self, topics) -> None:
        if any(t in TOPICS or t.startswith("project:site") for t in topics):
            self.look()

    def _done(self, result, stale) -> None:
        self.handle = None
        site = self.session.project.site
        if (self._closed or stale or not result.get("fetched")
                or result.get("site") != (float(site.lat), float(site.lon))):
            return
        self.session.changed("weather")

    def _failed(self, _kind, _sentence) -> None:
        """The sentence is in the status bar already (Center.tell); the manual command fetches again."""
        self.handle = None
