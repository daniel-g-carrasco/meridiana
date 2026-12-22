"""Weather model, solar time offsets, validation and provenance for local and PVGIS data.

The application handles downloads in meridiana.app.weather. Timestamps are UTC.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING

import numpy as np

from meridiana.i18n import _, number
from .pedigree import Source

if TYPE_CHECKING:
    import pandas as pd             # imported where it is used: 0,4 s at the window's start otherwise (task 18c)

PVGIS_URL = "https://re.jrc.ec.europa.eu/api/v5_3/"
PVGIS6_URL = "https://photovoltaic-geographic-information-system.ec.europa.eu/api/v6/"
EPW_VERSION = "epw"
TMY_YEAR = 1990
YEAR_HOURS = 8760
COLUMNS = ("ghi", "dni", "dhi", "temp_air", "wind_speed", "pressure", "relative_humidity")
MOVE_M = 250.0                    # below PVGIS's meaningful spatial resolution, no new download (R196)
PVGIS_DATABASES = {"SARAH-3", "SARAH-2", "ERA5", "PVGIS-SARAH3", "PVGIS-SARAH2", "PVGIS-ERA5"}
DATABASES = PVGIS_DATABASES | {"synthetic"}


def distance_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    a, b = math.radians(lat1), math.radians(lat2)
    h = math.sin((b - a) / 2) ** 2 + math.cos(a) * math.cos(b) * math.sin(math.radians(lon2 - lon1) / 2) ** 2
    return 6371000.0 * 2 * math.asin(min(1.0, math.sqrt(h)))


def _coordinates(lat, lon) -> tuple[float, float]:
    lat, lon = float(lat), float(lon)
    if not (-90 <= lat <= 90 and -180 <= lon <= 180):
        raise ValueError
    return lat, lon


def _epw_site(meta) -> tuple[float, float]:
    site = meta["site"]
    if not isinstance(site, (list, tuple)) or len(site) != 2:
        raise ValueError
    return _coordinates(*site)


def _public_station_id(value) -> str:
    """Only numeric station identifiers are carried over, never free text from the file."""
    if (isinstance(value, str) and len(value) in (5, 6) and value.isascii() and value.isdecimal()
            and value not in {"00000", "000000", "99999", "999999"}):
        return value
    return ""


def is_epw(raw: dict | None) -> bool:
    """Identify an embedded EPW record; use usable() to check its selected site."""
    meta = raw.get("meta") if isinstance(raw, dict) else None
    return isinstance(meta, dict) and meta.get("version") == EPW_VERSION


def station_backup(raw: dict | None) -> bool:
    """A downloaded station year is temporary. An imported file is a deliberate choice."""
    return is_epw(raw) and raw["meta"].get("provider") == "OneBuilding"


def usable(raw: dict | None, lat: float, lon: float, kind: str = "tmy") -> bool:
    """Whether embedded or cached data still belong to this site and a database Meridiana knows."""
    if not isinstance(raw, dict):
        return False
    try:
        if kind == "tmy":
            meta = raw["meta"]
            inputs = meta["inputs"]
            place = inputs["location"]
            station = _coordinates(place["latitude"], place["longitude"])
            site = _coordinates(lat, lon)
            if is_epw(raw):
                return _epw_site(meta) == site
            metadata = inputs.get("meteo_data", {})
            if not isinstance(metadata, dict):
                return False
            databases = {metadata.get("radiation_db"), metadata.get("meteo_db")} - {None}
            return distance_m(*station, *site) <= MOVE_M and bool(databases) and databases <= DATABASES
        return True
    except (KeyError, TypeError, ValueError, OverflowError):
        return False


class MeteoError(Exception):
    """The weather could not be had: no network, the service refused, a damaged cache."""


class ServiceUnavailable(MeteoError):
    """The service is behind the Commission's maintenance page."""


class RedirectRejected(MeteoError):
    """An unexpected redirect stops the attempt without another request."""

    def __init__(self, status):
        super().__init__(f"HTTP {status}")


class CacheWriteError(MeteoError):
    """A validated response could not be stored."""


class FetchError(MeteoError):
    """Safe diagnostics only: never retain the request or the service's reply."""

    def __init__(self, *attempts):
        self.attempts = attempts
        self.redirect_rejected = any(reason.startswith("HTTP 3") for _, reason in attempts)
        super().__init__("; ".join(f"PVGIS {version}: {reason.upper()}" for version, reason in attempts))


def _check_data(raw):
    values = {column: np.asarray(raw["columns"][column], dtype=float) for column in COLUMNS}
    if any(v.shape != (YEAR_HOURS,) or not np.isfinite(v).all() for v in values.values()):
        raise ValueError
    meta = raw["meta"]
    location = meta["inputs"]["location"]
    if (not all(math.isfinite(float(location[key])) for key in ("latitude", "longitude", "elevation"))
            or not math.isfinite(float(location.get("irradiance_time_offset", 0.0)))
            or not isinstance(meta["inputs"].get("meteo_data", {}), dict)
            or not isinstance(raw["fetched"], str)):
        raise ValueError
    if is_epw(raw):
        _epw_site(meta)
        _coordinates(location["latitude"], location["longitude"])
        minutes = meta["utc_offset_minutes"]
        if type(minutes) is not int or not -720 <= minutes <= 840:
            raise ValueError
    return values


def tmy_usable(raw):
    try:
        _check_data(raw)
    except (KeyError, TypeError, ValueError, OverflowError):
        return False
    return True


@dataclass
class Meteo:
    data: pd.DataFrame          # 8760 hours, UTC, of a non-leap year; COLUMNS
    latitude: float
    longitude: float
    elevation: float
    time_offset_h: float
    source: Source
    fetched: str                # ISO date of the download

    @property
    def summary(self) -> dict:
        d = self.data
        return {"ghi_kwh_m2": float(d.ghi.sum() / 1000), "t_mean": float(d.temp_air.mean()),
                "t_min": float(d.temp_air.min()), "t_max": float(d.temp_air.max())}


@dataclass
class Horizon:
    azimuth: np.ndarray         # degrees from North, clockwise
    elevation: np.ndarray       # degrees above the horizontal
    source: Source

    def at(self, azimuth) -> np.ndarray:
        """The horizon's height in the direction(s) given, interpolated round the circle."""
        az = np.asarray(self.azimuth, dtype=float)
        el = np.asarray(self.elevation, dtype=float)
        order = np.argsort(az)
        az, el = az[order], el[order]
        az = np.concatenate([az - 360, az, az + 360])
        el = np.concatenate([el, el, el])
        return np.interp(np.mod(azimuth, 360.0), az, el)

    def diffuse_factor(self, tilt: float, surface_azimuth: float) -> float:
        """The share of the isotropic sky a tilted plane still sees with this horizon (1: nothing hidden).
        The sky's radiance is taken uniform: the diffuse on the plane is the integral of cos(theta) over the
        visible dome (solid angle cos(el) del daz), and the mountains take the part below their profile."""
        b, g = np.radians(tilt), np.radians(surface_azimuth)
        n = np.array([np.sin(b) * np.sin(g), np.sin(b) * np.cos(g), np.cos(b)])
        az = np.radians(np.arange(0.5, 360.0, 1.0))
        el = np.radians(np.arange(0.25, 90.0, 0.5))
        aa, ee = np.meshgrid(az, el)
        cos_t = np.cos(ee) * np.sin(aa) * n[0] + np.cos(ee) * np.cos(aa) * n[1] + np.sin(ee) * n[2]
        w = np.clip(cos_t, 0.0, None) * np.cos(ee)
        hidden = np.radians(self.at(np.degrees(aa))) > ee
        total = w.sum()
        return float(1.0 - w[hidden].sum() / total) if total > 0 else 1.0

    @classmethod
    def flat(cls) -> Horizon:
        return cls(np.array([0.0, 180.0]), np.array([0.0, 0.0]), Source("default", _("horizon not considered")))


def _cache_file(cache_dir: Path, kind: str, lat: float, lon: float) -> Path:
    return Path(cache_dir) / "pvgis" / f"{kind}_{lat:.4f}_{lon:.4f}.json"


def cached(lat: float, lon: float, cache_dir: Path, kind: str = "tmy") -> bool:
    return _cached_path(cache_dir, kind, lat, lon) is not None


def _cached_path(cache_dir: Path, kind: str, lat: float, lon: float) -> Path | None:
    """The cache's file of the site, or the nearest one within MOVE_M (R734: a site moved by a few metres keeps the
    weather already fetched, as the project's own does, R196); None when there is none."""
    path = _cache_file(cache_dir, kind, lat, lon)
    if path.exists():
        return path
    best = None
    for other in (Path(cache_dir) / "pvgis").glob(f"{kind}_*_*.json"):
        try:
            olat, olon = (float(v) for v in other.stem.split("_")[1:3])
        except ValueError:
            continue
        far = distance_m(olat, olon, lat, lon)
        if far <= MOVE_M and (best is None or far < best[0]):
            best = (far, other)
    return best[1] if best else None


def _tmy_source(meta: dict) -> Source:
    version = meta.get("version")
    inputs = meta.get("inputs", {})
    if version == EPW_VERSION:
        station = inputs["location"]
        distance = distance_m(*_coordinates(station["latitude"], station["longitude"]), *_epw_site(meta))
        station_id = _public_station_id(meta.get("station_id"))
        if station_backup({"meta": meta}):
            # The public catalogue also assigns alphanumeric codes. Never echo an arbitrary file label.
            code = meta.get("catalog_station", station_id)
            name = "EPW OneBuilding TMYx"
            if _public_station_id(code) or (
                    isinstance(code, str) and len(code) == 6 and code.isascii() and code.isalnum()
                    and code.isupper() and any(c.isdigit() for c in code)):
                name += " " + code
        else:
            name = _("EPW station {id}").format(id=station_id) if station_id else _("EPW weather station")
        year = meta.get("period_year")
        span = meta.get("period")
        if (isinstance(span, list) and len(span) == 2 and all(type(n) is int for n in span)
                and 1 <= span[0] <= span[1] <= 9999):
            period = f"{span[0]}-{span[1]}"
        elif type(year) is int and 1 <= year <= 9999:
            period = _("January to December {year}, as declared in the file").format(year=year)
        else:
            period = _("January to December, source years unspecified")
        label = _("{station}, {period}, {distance} km from the site").format(
            station=name, period=period, distance=number(distance / 1000, 1))
        return Source("data", label)
    md = inputs.get("meteo_data", {})
    databases = {md.get("radiation_db"), md.get("meteo_db")} - {None}
    if version == "synthetic" or "synthetic" in databases:
        return Source("data", _("synthetic typical weather year"))
    legacy_pvgis = (version is None and bool(databases) and databases <= PVGIS_DATABASES
                    and (bool(meta.get("months_selected")) or databases != {"ERA5"}))
    if version not in ("5.3", "6") and not legacy_pvgis:
        return Source("data", _("Local typical weather year"))
    years = f"{md.get('year_min', '?')}-{md.get('year_max', '?')}"
    if version == "6":
        label = _("PVGIS 6 (beta), typical year from {radiation} + {weather}, months of {years}").format(
            radiation=md.get("radiation_db", "?"), weather=md.get("meteo_db", "?"), years=years)
        return Source("data", label, PVGIS6_URL + "meteorological/typical-meteorological-year")
    label = _("PVGIS 5.3, typical year from {radiation} + {weather}, {years}").format(
        radiation=md.get("radiation_db", "?"), weather=md.get("meteo_db", "?"), years=years)
    return Source("data", label, PVGIS_URL + "tmy")


def _from_cache(raw: dict) -> Meteo:
    import pandas as pd
    try:
        values = _check_data(raw)
        meta = raw["meta"]
        loc = meta["inputs"]["location"]
        origin = pd.Timestamp(year=TMY_YEAR, month=1, day=1, tz="UTC")
        lat, lon = float(loc["latitude"]), float(loc["longitude"])
        if is_epw(raw):
            lat, lon = _epw_site(meta)
            origin += pd.Timedelta(minutes=(-meta["utc_offset_minutes"]) % 60)
        index = pd.date_range(origin, periods=YEAR_HOURS, freq="h")
        data = pd.DataFrame(values, index=index)
        return Meteo(data=data, latitude=lat, longitude=lon,
                     elevation=float(loc["elevation"]), time_offset_h=float(loc.get("irradiance_time_offset", 0.0)),
                     source=_tmy_source(meta), fetched=raw["fetched"])
    except (KeyError, TypeError, ValueError, OverflowError):
        raise MeteoError(_("The cached PVGIS data are damaged.")) from None


def _horizon_angles(raw):
    try:
        az, el = np.asarray(raw["azimuth"], float), np.asarray(raw["elevation"], float)
    except (KeyError, TypeError, ValueError, OverflowError):
        raise MeteoError(_("damaged horizon profile")) from None
    if ("fetched" not in raw or az.ndim != 1 or az.shape != el.shape or az.size < 2
            or not (np.isfinite(az).all() and np.isfinite(el).all())):
        raise MeteoError(_("damaged horizon profile"))
    return az, el


def horizon_usable(raw):
    try:
        _horizon_angles(raw)
    except MeteoError:
        return False
    return True
