"""An offline snapshot of the climate inputs used by an energy year."""
from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path

from meridiana.core.energy import meteo, system
from meridiana.data import atomic


def embedded(project, refresh=False):
    climate = getattr(project, "climate", {}) or (getattr(project, "resources", {}) or {}).get("weather") or {}
    lat, lon = project.site.lat, project.site.lon
    tmy = climate.get("tmy")
    return climate, tmy if not refresh and meteo.usable(tmy, lat, lon) else None


@dataclass(frozen=True)
class Input:
    raw: dict
    mark: str


def _input(raw):
    if not isinstance(raw, dict):
        return None
    text = json.dumps(raw, sort_keys=True, separators=(",", ":"))
    return Input(raw, sha256(text.encode("utf-8")).hexdigest())


@lru_cache(maxsize=8)
def _read(path, stamp, kind):
    try:
        raw, _notice = atomic.read_json(path)
        valid = meteo.tmy_usable if kind == "tmy" else meteo.horizon_usable
        return _input(raw) if valid(raw) else None
    except (OSError, ValueError):
        return None


def _cached(project, cache, kind):
    if cache is None:
        return None
    path = meteo._cached_path(Path(cache), kind, project.site.lat, project.site.lon)
    if path is not None:
        try:
            stat = path.stat()
        except OSError:
            return None
        return _read(path, (stat.st_mtime_ns, stat.st_ctime_ns, stat.st_size, stat.st_ino), kind)
    return None


class Weather:
    """Use the same source selection for a worker's snapshot and the window's validity checks."""

    def __init__(self):
        self._embedded = {}

    def _from_project(self, kind, raw):
        if raw is None:
            return None
        previous = self._embedded.get(kind)
        if previous is None or previous.raw is not raw:
            valid = meteo.tmy_usable if kind == "tmy" else meteo.horizon_usable
            previous = self._embedded[kind] = _input(raw) if valid(raw) else None
        return previous

    def typical(self, project, cache):
        _climate, tmy = embedded(project)
        from_project = self._from_project("tmy", tmy)
        if from_project is not None:
            return from_project
        local = _cached(project, cache, "tmy")
        return local if local and meteo.usable(local.raw, project.site.lat, project.site.lon) else None

    def inputs(self, project, cache):
        climate, tmy = embedded(project)
        typical = self.typical(project, cache)
        far = None
        if typical is not None and system.losses_of(project).use_horizon:
            far = self._horizon(project, cache, climate if tmy is not None else {})
        return typical, far

    def horizon(self, project, cache):
        climate, tmy = embedded(project)
        return self._horizon(project, cache, climate if tmy is not None else {})

    def _horizon(self, project, cache, climate):
        far = self._from_project("horizon", climate.get("horizon"))
        return far or _cached(project, cache, "horizon")


def capture(project, cache):
    """Use exactly the offline inputs the computation would select, including an optional valid horizon."""
    reader = Weather()
    typical = reader.typical(project, cache)
    far = reader.horizon(project, cache)
    return {name: item.raw for name, item in (("tmy", typical), ("horizon", far)) if item is not None}


def mark(typical, horizon):
    return (typical.mark if typical else "", horizon.mark if horizon else "")
