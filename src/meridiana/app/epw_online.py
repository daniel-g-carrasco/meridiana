"""Select a public OneBuilding TMYx station locally and read its EPW in memory."""

from __future__ import annotations

import io
import json
import re
import time
import xml.etree.ElementTree as ET
import zlib
from pathlib import Path
from typing import NamedTuple
from zipfile import BadZipFile, ZipFile

from meridiana.core.energy import epw, meteo
from meridiana.data import atomic
from meridiana.i18n import _
from . import weather

_ORIGIN = "https://climate.onebuilding.org"
_INDEX = _ORIGIN + "/sources/Region6_Europe_TMYx_EPW_Processing_locations.kml"
_INDEX_LIMIT = 32 * 1024 * 1024
_ZIP_LIMIT = 8 * 1024 * 1024
_CACHE_LIMIT = 2 * 1024 * 1024
_CACHE_TTL = 30 * 24 * 60 * 60
_TIMEOUT = 30
_MAX_DISTANCE_M = 30_000
# EPW headers can round station coordinates more coarsely than the catalog.
_STATION_TOLERANCE_M = 2_000
_LINK = re.compile(r"\bURL\s+([^\s<]+)")
_ARCHIVE_PATH = re.compile(
    r"(?P<station>/WMO_Region_6_Europe/(?:[A-Za-z0-9][A-Za-z0-9._-]*/){1,2}"
    r"[A-Za-z0-9][A-Za-z0-9._-]*\.(?P<id>[A-Za-z0-9]{6}))"
    r"_TMYx\.(?P<start>[0-9]{4})-(?P<end>[0-9]{4})\.zip"
)


class _Station(NamedTuple):
    path: str
    latitude: float
    longitude: float
    station_id: str
    period: tuple[int, int]


def _fetch(url, limit, checkpoint):
    try:
        # The shared transport rejects redirects and enforces the time and body limits.
        return weather.download_bytes(url, limit, checkpoint, timeout=_TIMEOUT)
    except meteo.MeteoError:
        raise meteo.MeteoError(_("The OneBuilding service is unavailable or did not return a usable file.")) from None


def _catalog_rows(content):
    # The published catalog is UTF-8. Reject DOCTYPE and other XML encodings before parsing.
    if b"\x00" in content or b"<!DOCTYPE" in content:
        raise ValueError
    parser = ET.XMLParser(encoding="utf-8")
    for _event, mark in ET.iterparse(io.BytesIO(content), events=("end",), parser=parser):
        if not mark.tag.endswith("}Placemark") and mark.tag != "Placemark":
            continue
        link = _LINK.search(mark.findtext("{*}description") or "")
        point = (mark.findtext("{*}Point/{*}coordinates") or "").split(",")
        if link and link[1].startswith(_ORIGIN + "/") and len(point) in (2, 3):
            lon, lat = point[:2]
            yield link[1].removeprefix(_ORIGIN), lat, lon
        mark.clear()


def _stations(rows, checkpoint):
    stations = {}
    for i, row in enumerate(rows):
        if i % 128 == 0:
            checkpoint()
        try:
            path, lat, lon = row
            match = _ARCHIVE_PATH.fullmatch(path)
            if match is None:
                continue
            start, end = int(match["start"]), int(match["end"])
            if not 1900 <= start <= end:
                continue
            lat, lon = meteo._coordinates(lat, lon)
        except (TypeError, ValueError, OverflowError):
            continue
        station = _Station(path, lat, lon, match["id"].upper(), (start, end))
        key = match["station"]
        previous = stations.get(key)
        if previous is None or (end, start) > previous.period[::-1]:
            stations[key] = station
    return list(stations.values())


def _catalog(cache, checkpoint):
    path = Path(cache) / "onebuilding-europe-v1.json"
    try:
        if 0 <= time.time() - path.stat().st_mtime < _CACHE_TTL:
            with path.open("rb") as stream:
                content = stream.read(_CACHE_LIMIT + 1)
            if len(content) <= _CACHE_LIMIT:
                stations = _stations(json.loads(content), checkpoint)
                if stations:
                    return stations
    except (OSError, ValueError, TypeError, RecursionError):
        # A missing or unreadable cache can be replaced by the official catalog.
        pass

    content = _fetch(_INDEX, _INDEX_LIMIT, checkpoint)
    try:
        stations = _stations(_catalog_rows(content), checkpoint)
        if not stations:
            raise ValueError
    except (ET.ParseError, ValueError):
        raise meteo.MeteoError(_("The OneBuilding station catalog is invalid.")) from None

    encoded = json.dumps([station[:3] for station in stations], separators=(",", ":")).encode("utf-8")
    checkpoint()
    if len(encoded) <= _CACHE_LIMIT:
        try:
            atomic.write_bytes(path, encoded, durable=False)
        except OSError:
            # The cache is optional: this catalog remains usable for the current request.
            return stations
    return stations


def _station_epw(station, site, checkpoint):
    content = _fetch(_ORIGIN + station.path, _ZIP_LIMIT, checkpoint)
    filename = station.path.rsplit("/", 1)[-1].removesuffix(".zip") + ".epw"
    checkpoint()
    try:
        with ZipFile(io.BytesIO(content)) as zipped:
            epws = [member for member in zipped.infolist() if member.filename.lower().endswith(".epw")]
            member, = epws
            if (member.filename != filename or member.orig_filename != filename
                    or not 0 < member.file_size <= epw.MAX_BYTES):
                raise ValueError
            with zipped.open(member) as stream:
                data = stream.read(epw.MAX_BYTES + 1)
            if len(data) != member.file_size:
                raise ValueError
        checkpoint()
        raw = epw.parse(data, *site)
        meta = raw["meta"]
        place = meta["inputs"]["location"]
        coords = place["latitude"], place["longitude"]
        numeric_id = meteo._public_station_id(station.station_id)
        if ((numeric_id and meta["station_id"] != numeric_id)
                or meteo.distance_m(*coords, station.latitude, station.longitude) > _STATION_TOLERANCE_M
                or meteo.distance_m(*coords, *site) > _MAX_DISTANCE_M):
            raise ValueError
    except (BadZipFile, EOFError, OSError, OverflowError, RuntimeError, ValueError, zlib.error, meteo.MeteoError):
        raise meteo.MeteoError(_("The downloaded archive does not contain a valid OneBuilding EPW file.")) from None
    meta.update(provider="OneBuilding", catalog_station=station.station_id, period=list(station.period))
    checkpoint()
    return raw


def download(lat: float, lon: float, cache: Path, checkpoint) -> dict:
    """Get the closest station with a named TMYx period, within 30 km of the site."""
    checkpoint()
    try:
        site = meteo._coordinates(lat, lon)
    except (TypeError, ValueError, OverflowError):
        raise meteo.MeteoError(_("The site coordinates are invalid.")) from None

    stations = _catalog(cache, checkpoint)
    distance, _end, _start, _path, station = min(
        (meteo.distance_m(*site, s.latitude, s.longitude), -s.period[1], -s.period[0], s.path, s)
        for s in stations
    )
    checkpoint()
    if distance > _MAX_DISTANCE_M:
        raise meteo.MeteoError(_("OneBuilding has no weather station with a verified period within 30 km."))

    return _station_epw(station, site, checkpoint)
