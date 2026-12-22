"""Read one hourly, non-leap EPW year from a local file."""
from __future__ import annotations

import csv
import io
import math
from datetime import date, datetime, timedelta
from itertools import islice
from pathlib import Path

from meridiana.i18n import _
from . import meteo

MAX_BYTES = 16 * 1024 * 1024
# EPW fields used by Meridiana. Irradiation in Wh/m? over one hour is numerically average irradiance in W/m?.
FIELDS = {
    "ghi": (13, 0, 9998), "dni": (14, 0, 9998), "dhi": (15, 0, 9998),
    "temp_air": (6, -70, 70), "wind_speed": (21, 0, 40),
    "pressure": (9, 31000, 120000), "relative_humidity": (8, 0, 100),
}


def _header(rows):
    headers = list(islice(rows, 8))
    if len(headers) != 8:
        raise ValueError
    location, period = headers[0], headers[-1]
    if len(location) != 10 or location[0].strip().upper() != "LOCATION":
        raise ValueError
    lat, lon = meteo._coordinates(location[6], location[7])
    elevation = float(location[9])
    offset = float(location[8]) * 60
    if not (-1000 <= elevation <= 9999 and -12 * 60 <= offset <= 14 * 60 and offset.is_integer()):
        raise ValueError
    if len(period) != 7 or period[0].strip().upper() != "DATA PERIODS" or [int(v) for v in period[1:3]] != [1, 1]:
        raise ValueError
    start, end = ([int(part) for part in field.split("/")] for field in period[5:7])
    if (start[:2] != [1, 1] or end[:2] != [12, 31] or start[2:] != end[2:]
            or len(start) not in (2, 3) or (len(start) == 3 and not 1 <= start[2] <= 9999)):
        raise ValueError
    station = {"latitude": lat, "longitude": lon, "elevation": elevation, "irradiance_time_offset": 0.5}
    return station, int(offset), meteo._public_station_id(location[5].strip()), start[2] if len(start) == 3 else None


def _columns(rows):
    columns = {key: [] for key in meteo.COLUMNS}
    stamp = datetime(meteo.TMY_YEAR, 1, 1)
    minute = None
    for _hour in range(meteo.YEAR_HOURS):
        try:
            row = next(rows)
            year, month, day, hour, minute_now = map(int, row[:5])
            if (not 0 <= year <= 9999 or (month, day, hour) != (stamp.month, stamp.day, stamp.hour + 1)
                    or minute_now not in (0, 60) or (minute is not None and minute_now != minute)):
                raise ValueError
        except (StopIteration, ValueError):
            raise meteo.MeteoError(_("The EPW file must contain one complete hourly year in calendar order.")) from None
        minute = minute_now
        try:
            if len(row) != 35:
                raise ValueError
            for key, (position, minimum, maximum) in FIELDS.items():
                value = float(row[position])
                if not minimum <= value <= maximum:
                    raise ValueError
                columns[key].append(value)
        except (ValueError, IndexError):
            raise meteo.MeteoError(_("The EPW file contains missing or invalid weather values.")) from None
        stamp += timedelta(hours=1)
    if any(row for row in rows):
        raise meteo.MeteoError(_("The EPW file must contain one complete hourly year in calendar order."))
    return columns


def read(path: Path | str, lat: float, lon: float) -> dict:
    """Return embedded TMY data bound to the exact project site, with station metadata kept separately."""
    try:
        with Path(path).open("rb") as stream:
            content = stream.read(MAX_BYTES + 1)
    except (OSError, TypeError, ValueError):
        raise meteo.MeteoError(_("The EPW file could not be read.")) from None
    return parse(content, lat, lon)


def parse(content: bytes, lat: float, lon: float) -> dict:
    """Validate an hourly year identically for a local file or a station download."""
    try:
        site = meteo._coordinates(lat, lon)
    except (TypeError, ValueError, OverflowError):
        raise meteo.MeteoError(_("The site coordinates are invalid.")) from None
    if len(content) > MAX_BYTES:
        raise meteo.MeteoError(_("The EPW file is too large."))
    try:
        text = content.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = content.decode("latin-1")
    rows = csv.reader(io.StringIO(text, newline=""), strict=True)
    try:
        station, offset, station_id, period_year = _header(rows)
    except (ValueError, csv.Error):
        raise meteo.MeteoError(_("The EPW header must describe one hourly period from January to December.")) from None
    try:
        columns = _columns(rows)
    except csv.Error:
        raise meteo.MeteoError(_("The EPW file contains invalid rows.")) from None

    # Start at the first interval beginning in the UTC calendar year. A fractional UTC minute is retained
    # by meteo when it reconstructs the index; the 30-minute solar offset is relative to the interval start.
    roll = math.ceil(offset / 60) % meteo.YEAR_HOURS
    columns = {key: values[roll:] + values[:roll] for key, values in columns.items()}
    return {"meta": {"version": meteo.EPW_VERSION, "site": list(site), "station_id": station_id, "period_year": period_year,
                     "utc_offset_minutes": offset, "inputs": {"location": station}},
            "fetched": date.today().isoformat(), "columns": columns}
