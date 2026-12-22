"""Weather input for the app: local caches and a single cancellable weather transport.

Read typical years, horizon profiles and the independent PVcalc estimate. The model
and simulation only need the records, validation and attribution in core.energy.
"""
from __future__ import annotations

import io
import json
import time
from contextlib import contextmanager
from datetime import date
from html.parser import HTMLParser
from pathlib import Path
from socket import SHUT_RDWR
from threading import Event, Thread
from typing import TYPE_CHECKING
from urllib.parse import urlsplit, urlencode

import numpy as np

from meridiana.core.energy.meteo import (
    COLUMNS, PVGIS_URL, PVGIS6_URL, TMY_YEAR, YEAR_HOURS, CacheWriteError, FetchError, Horizon, Meteo, MeteoError,
    RedirectRejected, ServiceUnavailable, _cache_file, _cached_path, _from_cache, _horizon_angles, horizon_usable, usable,
)
from meridiana.core.energy.pedigree import Source
from meridiana.core.energy.pvgis import PVGISEstimate, params_of
from meridiana.data import atomic
from meridiana.i18n import _

if TYPE_CHECKING:
    import pandas as pd


def _reason(error):
    import requests

    if isinstance(error, RedirectRejected):
        return str(error)
    if isinstance(error, ServiceUnavailable):
        return "maintenance"
    if isinstance(error, requests.exceptions.ProxyError):
        return "proxy"
    if isinstance(error, requests.exceptions.SSLError):
        return "tls"
    if isinstance(error, requests.exceptions.Timeout):
        return "timeout"
    if isinstance(error, requests.HTTPError):
        status = error.response.status_code if error.response is not None else None
        return f"HTTP {status}" if isinstance(status, int) and 100 <= status <= 599 else "http"
    if isinstance(error, requests.ConnectionError):
        pending, seen = [error], set()
        while pending:
            cause = pending.pop()
            # Older versions of the transport may expose the underlying socket error directly.
            cls = type(cause)
            if (isinstance(cause, requests.packages.urllib3.exceptions.NameResolutionError)
                    or (cls.__module__, cls.__name__) == ("socket", "gaierror")):
                return "dns"
            if isinstance(cause, requests.packages.urllib3.exceptions.ReadTimeoutError):
                return "timeout"
            if isinstance(cause, BaseException) and id(cause) not in seen:
                seen.add(id(cause))
                pending.extend((*cause.args, cause.__cause__, cause.__context__, getattr(cause, "reason", None)))
        return "connection"
    return "response"


def _download(first, fallback, checkpoint):
    import requests
    attempts = []
    for version, fetch in (("5.3", first), ("6", fallback)):
        checkpoint()
        try:
            return fetch()
        except RedirectRejected as error:
            attempts.append((version, _reason(error)))
            break
        except (requests.RequestException, MeteoError, KeyError, TypeError, ValueError, OverflowError) as error:
            attempts.append((version, _reason(error)))
    checkpoint()
    raise FetchError(*attempts)


def _checkpoint():
    """Default for callers that do not manage cancellation."""


def _store(path, raw, checkpoint):
    checkpoint()
    try:
        atomic.write_json(path, raw, keep_backup=False)
    except (OSError, ValueError):
        raise CacheWriteError(_("The PVGIS cache could not be saved. Check access to the cache and try again.")) from None


def typical_year(lat: float, lon: float, cache_dir: Path, refresh: bool = False, timeout: float = 60,
                 embedded: dict | None = None, *, network: bool = True, checkpoint=_checkpoint) -> Meteo:
    """The PVGIS typical year of the site, from the project, the cache or the service."""
    if embedded is not None:
        return _from_cache(embedded)
    path = _cache_file(cache_dir, "tmy", lat, lon)
    near = None if refresh else _cached_path(cache_dir, "tmy", lat, lon)
    if near is not None:
        try:
            raw, _notice = atomic.read_json(near)
            if usable(raw, lat, lon):
                return _from_cache(raw)
        except (OSError, ValueError, MeteoError):
            pass
    if not network:
        raise MeteoError(_("The cached PVGIS data are damaged.") if near else _("Not fetched yet."))
    from meridiana.core.energy.dependencies import load_pvlib

    def v53():
        reply = _get_json(PVGIS_URL + "tmy", {"lat": lat, "lon": lon, "outputformat": "json", "usehorizon": 0},
                          timeout, checkpoint=checkpoint)
        data, meta = load_pvlib().iotools.read_pvgis_tmy(io.StringIO(json.dumps(reply)), pvgis_format="json")
        return data, dict(meta, version="5.3")

    def validated(fetch):
        data, meta = fetch()
        dates = data.index.strftime("%m%d%H")
        if (len(data) != YEAR_HOURS or not dates.is_unique or not dates.is_monotonic_increasing
                or any(c not in data.columns for c in COLUMNS)):
            raise ValueError
        raw = {"meta": meta, "fetched": date.today().isoformat(),
               "columns": {c: [round(float(v), 3) for v in data[c].to_numpy()] for c in COLUMNS}}
        if not usable(raw, lat, lon):
            raise ValueError
        return raw, _from_cache(raw)

    raw, result = _download(lambda: validated(v53), lambda: validated(lambda: _tmy_v6(lat, lon, timeout, checkpoint)),
                            checkpoint)
    _store(path, raw, checkpoint)
    return result

_MAINTENANCE_PAGE = (
    "https", "joint-research-centre.ec.europa.eu", "/temporary-unavailability-services_en",
)
_HTML_TYPES = ("text/html", "application/xhtml+xml")
_HTML_PROBE_BYTES = 64 * 1024
_MAX_PVGIS_BYTES = 16 * 1024 * 1024


def _endpoint(url):
    """Compare final and requested endpoints without retaining query data."""
    try:
        parts = urlsplit(url)
    except ValueError:
        return None
    return parts.scheme, parts.netloc.lower(), parts.path


class _MaintenanceHTML(HTMLParser):
    def __init__(self):
        super().__init__()
        self.html = False
        self.hidden = None
        self.text = []

    def handle_starttag(self, tag, attrs):
        if tag == "html":
            self.html = True
        if tag in ("script", "style", "template") and self.hidden is None:
            self.hidden = tag

    def handle_endtag(self, tag):
        if tag == self.hidden:
            self.hidden = None

    def handle_data(self, data):
        if self.hidden is None:
            self.text.append(data)

    def matches(self, body):
        try:
            self.feed(body.decode("utf-8-sig", errors="replace"))
            self.close()
        except AssertionError:
            # HTMLParser can reject malformed marked sections in a non-HTML error page.
            return False
        text = " ".join(" ".join(self.text).casefold().split())
        return self.html and (
            "temporary unavailability of services" in text
            or ("maintenance" in text and "temporarily unavailable" in text
                and ("pvgis" in text or "joint research centre" in text))
        )


def _response_socket(raw):
    from urllib3.response import HTTPResponse

    if not isinstance(raw, HTTPResponse):
        return None
    sock = getattr(raw.connection, "sock", None)
    if sock is not None:
        return sock
    # For a response delimited by connection close, http.client owns the live SocketIO.
    stream = getattr(getattr(raw, "_fp", None), "fp", None)
    return getattr(getattr(stream, "raw", None), "_sock", None)


@contextmanager
def _watch_socket(sock, check):
    """Interrupt a live transport even while it is blocked inside a read."""
    shutdown = getattr(sock, "shutdown", None)
    if shutdown is None:
        # urllib3 wraps the proxy socket for TLS-in-TLS without exposing shutdown.
        shutdown = getattr(getattr(sock, "socket", None), "shutdown", None)
    if shutdown is None:
        yield
        return
    done = Event()
    interrupted = []

    def watch():
        while not done.wait(0.1):
            try:
                check()
            except Exception as error:
                interrupted.append(error)
                try:
                    shutdown(SHUT_RDWR)
                except OSError:
                    # The reader or the peer may have already closed the socket.
                    return
                return

    watcher = Thread(target=watch, name="weather socket watchdog", daemon=True)
    watcher.start()
    try:
        yield
    finally:
        done.set()
        watcher.join()
        if interrupted:
            raise interrupted[0] from None


def _read_body(response, check, limit, *, prefix=False):
    body = bytearray()
    with _watch_socket(_response_socket(response.raw), check):
        for chunk in response.iter_content(chunk_size=4096):
            check()
            remaining = limit - len(body)
            if prefix and len(chunk) >= remaining:
                body.extend(chunk[:remaining])
                break
            if len(chunk) > remaining:
                raise MeteoError()
            body.extend(chunk)
        check()
    return body


def _checked_adapter(check):
    from requests.adapters import HTTPAdapter

    class CheckedConnection:
        def send(self, data):
            if self.sock is None and self.auto_open:
                check()
                self.connect()
            # DNS, TCP and TLS can have completed after the request was revoked.
            check()
            return super().send(data)

        def getresponse(self):
            check()
            with _watch_socket(self.sock, check):
                return super().getresponse()

        def _tunnel(self):
            check()
            with _watch_socket(self.sock, check):
                return super()._tunnel()

    def guard(manager):
        # Extend each manager's actual pools, including proxy-specific connection
        # classes. TLS, CA trust and proxy authentication stay with requests/urllib3.
        pools = {}
        for scheme, pool in manager.pool_classes_by_scheme.items():
            connection = type("PVGIS" + pool.ConnectionCls.__name__, (CheckedConnection, pool.ConnectionCls), {})
            pools[scheme] = type("PVGIS" + pool.__name__, (pool,), {"ConnectionCls": connection})
        manager.pool_classes_by_scheme = pools
        return manager

    class CheckedAdapter(HTTPAdapter):
        def init_poolmanager(self, *args, **kwargs):
            super().init_poolmanager(*args, **kwargs)
            guard(self.poolmanager)

        def proxy_manager_for(self, proxy, **proxy_kwargs):
            if proxy in self.proxy_manager:
                return self.proxy_manager[proxy]
            return guard(super().proxy_manager_for(proxy, **proxy_kwargs))

    return CheckedAdapter()


@contextmanager
def _checked_get(url, check):
    import requests

    # An injected transport (including recorded responses) owns its own connection.
    if requests.get is not requests.api.get:
        yield requests.get
        return
    with requests.Session() as session:
        session.mount(urlsplit(url).scheme + "://", _checked_adapter(check))
        try:
            yield session.get
        except requests.ConnectionError:
            # urllib3 may wrap a shutdown during headers as a protocol error.
            # Cancellation and the deadline take precedence over that symptom.
            check()
            raise


@contextmanager
def _response(url, params, timeout, checkpoint, *, pvgis):
    """Connect, handle redirects and track cancellation once for all weather sources."""
    import requests

    deadline = time.monotonic() + timeout

    def check():
        checkpoint()
        if time.monotonic() >= deadline:
            raise requests.Timeout

    requested = _endpoint(url)

    def validate_headers(response):
        check()
        if 300 <= response.status_code < 400:
            location = _endpoint(response.headers.get("Location", ""))
            if (pvgis and response.status_code in (301, 302, 303, 307, 308) and location == _MAINTENANCE_PAGE
                    and _endpoint(response.url or url) == requested):
                raise ServiceUnavailable
            raise RedirectRejected(response.status_code)

    def on_headers(response, **_):
        # Even with redirects disabled, requests can drain a redirect body to prepare Response.next.
        try:
            validate_headers(response)
        except BaseException:
            response.close()
            raise

    check()
    socket_timeout = min(timeout, 10.0)
    with (_checked_get(url, check) as get,
          get(url, params=params, timeout=(socket_timeout, socket_timeout), allow_redirects=False,
              stream=True, hooks={"response": on_headers},
              headers={"User-Agent": "Meridiana (PV design; https://github.com/daniel-g-carrasco/meridiana)"}) as r):
        validate_headers(r)
        yield r, check


def download_bytes(url, limit, checkpoint, timeout=60):
    """Read the selected public file, without query parameters or server text in errors."""
    import requests

    endpoint = _endpoint(url)
    if endpoint is None or endpoint[:2] != ("https", "climate.onebuilding.org") or urlsplit(url).query:
        raise MeteoError()
    try:
        with _response(url, {}, timeout, checkpoint, pvgis=False) as (r, check):
            if r.status_code != 200 or _endpoint(r.url or url) != _endpoint(requests.utils.requote_uri(url)):
                raise MeteoError()
            return bytes(_read_body(r, check, limit))
    except (requests.RequestException, MeteoError):
        raise MeteoError() from None


def _get_json(url: str, params: dict, timeout: float, *, checkpoint=_checkpoint):
    requested = _endpoint(url)
    with _response(url, params, timeout, checkpoint, pvgis=True) as (r, check):
        final = _endpoint(r.url or url)
        media_type = r.headers.get("Content-Type", "").partition(";")[0].strip().lower()
        at_pvgis = final is not None and final == requested and final[:2] in (
            _endpoint(PVGIS_URL)[:2], _endpoint(PVGIS6_URL)[:2],
        )
        if media_type in _HTML_TYPES and (final == _MAINTENANCE_PAGE or at_pvgis):
            html = _read_body(r, check, _HTML_PROBE_BYTES, prefix=True)
            if _MaintenanceHTML().matches(html):
                raise ServiceUnavailable

        r.raise_for_status()
        is_json = (not media_type or media_type in ("application/json", "text/json")
                   or (media_type.startswith("application/") and media_type.endswith("+json")))
        if final is None or final != requested or not is_json:
            raise MeteoError()
        body = _read_body(r, check, _MAX_PVGIS_BYTES)

    if not body.removeprefix(b"\xef\xbb\xbf").lstrip().startswith(b"{"):
        raise MeteoError()
    result = json.loads(body)
    check()
    return result


def _tmy_v6(lat: float, lon: float, timeout: float, checkpoint=_checkpoint) -> tuple[pd.DataFrame, dict]:
    """The typical year from PVGIS 6, as PVGIS 5.3 gives it: 8760 hours of 1990 in UTC, the columns of
    COLUMNS, and metadata saying where it came from and that the sun belongs half an hour later."""
    import pandas as pd
    from meridiana.core.energy.dependencies import load_pvlib
    pvlib = load_pvlib()
    raw = _get_json(PVGIS6_URL + "meteorological/typical-meteorological-year",
                    {"latitude": lat, "longitude": lon}, timeout, checkpoint=checkpoint)
    tmy = raw["typical_meteorological_year"]
    names = {"ghi": "mean_global_horizontal_irradiance", "dni": "mean_direct_normal_irradiance",
             "temp_air": "mean_dry_bulb_temperature", "wind_speed": "mean_wind_velocity",
             "pressure": "mean_surface_pressure", "relative_humidity": "mean_relative_humidity"}
    stamps = pd.to_datetime(tmy[names["ghi"]]["time"])
    frame = pd.DataFrame({c: np.asarray(tmy[k]["values"], dtype=float) for c, k in names.items()})
    frame["month"], frame["day"], frame["hour"] = stamps.month, stamps.day, stamps.hour
    frame = frame[~((frame.month == 2) & (frame.day == 29))].sort_values(["month", "day", "hour"])
    index = pd.date_range(pd.Timestamp(year=TMY_YEAR, month=1, day=1, tz="UTC"), periods=YEAR_HOURS, freq="h")
    if len(frame) != YEAR_HOURS or frame.duplicated(["month", "day", "hour"]).any():
        raise ValueError
    data = frame[list(names)].set_axis(index).interpolate(limit=3, limit_area="inside")
    if not np.isfinite(data.to_numpy()).all():
        raise ValueError
    checkpoint()
    elevation = float(_get_json(PVGIS6_URL + "topography/elevation", {"latitude": lat, "longitude": lon},
                                timeout, checkpoint=checkpoint)["elevation"])
    sun = pvlib.solarposition.get_solarposition(index + pd.Timedelta(minutes=30), lat, lon, altitude=elevation)
    cos_z = np.clip(np.cos(np.radians(sun.zenith.to_numpy())), 0.0, None)
    data["dni"] = np.clip(data.dni.to_numpy(), 0.0, None)
    data["ghi"] = np.clip(data.ghi.to_numpy(), 0.0, None)
    data["dhi"] = np.clip(data.ghi.to_numpy() - data.dni.to_numpy() * cos_z, 0.0, data.ghi.to_numpy())
    years = [int(y) for y in (raw.get("source_years") or {}).values()] or [0]
    meta = {"version": "6", "inputs": {
        "location": {"latitude": lat, "longitude": lon, "elevation": elevation, "irradiance_time_offset": 0.5},
        "meteo_data": {"radiation_db": "SARAH-3", "meteo_db": "ERA5", "year_min": min(years), "year_max": max(years)}}}
    return data[list(COLUMNS)], meta


def horizon(lat: float, lon: float, cache_dir: Path, refresh: bool = False, timeout: float = 30,
            embedded: dict | None = None, *, network: bool = True, checkpoint=_checkpoint) -> Horizon:
    """The far horizon seen from the site, from the project, the cache or PVGIS."""
    path = _cache_file(cache_dir, "horizon", lat, lon)
    raw = embedded
    near = None if refresh or raw is not None else _cached_path(cache_dir, "horizon", lat, lon)
    if raw is None and near is not None:
        try:
            candidate, _notice = atomic.read_json(near)
            if horizon_usable(candidate):
                raw = candidate
        except (OSError, ValueError):
            pass
    if raw is None:
        if not network:
            raise MeteoError(_("damaged horizon profile") if near else _("Not fetched yet."))

        def v53():
            rows = _get_json(PVGIS_URL + "printhorizon", {"lat": lat, "lon": lon, "outputformat": "json"},
                             timeout, checkpoint=checkpoint)["outputs"]["horizon_profile"]
            pairs = [(float(row["A"]) + 180, float(row["H_hor"])) for row in rows]
            pairs = [pair for pair in pairs if 0 <= pair[0] < 360]
            return profile("5.3", [a for a, _ in pairs], [h for _, h in pairs])

        def v6():
            raw = _get_json(PVGIS6_URL + "topography/horizon-profile",
                            {"latitude": lat, "longitude": lon, "angle_output_units": "Degrees"},
                            timeout, checkpoint=checkpoint)["horizon_profile"]
            return profile("6", raw["azimuth"], raw["horizon_height"])

        def profile(version, azimuth, elevation):
            raw = {"fetched": date.today().isoformat(), "version": version,
                   "azimuth": azimuth, "elevation": elevation}
            _horizon_angles(raw)
            return raw

        raw = _download(v53, v6, checkpoint)
        _store(path, raw, checkpoint)
    az, el = _horizon_angles(raw)
    if raw.get("version") == "6":
        return Horizon(az, el, Source("data", _("PVGIS 6 (beta), horizon from the terrain model, fetched {date}").format(
            date=raw["fetched"]), PVGIS6_URL + "topography/horizon-profile"))
    return Horizon(az, el, Source("data", _("PVGIS 5.3, horizon from the terrain model, fetched {date}").format(
        date=raw["fetched"]), PVGIS_URL + "printhorizon"))


def pvcalc(lat: float, lon: float, peak_kw: float, tilt: float, azimuth: float, loss_pct: float, cache_dir: Path,
           building: bool = False, timeout: float = 60, network: bool = True, horizon: bool = True) -> PVGISEstimate:
    params = params_of(lat, lon, peak_kw, tilt, azimuth, loss_pct, building, horizon)
    path = Path(cache_dir) / "pvgis" / ("pvcalc_" + "_".join(str(v) for v in params.values()) + ".json")
    raw = None
    if path.exists():
        try:
            raw, _notice = atomic.read_json(path)
        except (OSError, ValueError):
            raw = None
    if raw is None and not network:
        raise MeteoError(_("PVGIS's estimate is not in the cache yet"))
    if raw is None:
        import requests
        try:
            answer = _get_json(PVGIS_URL + "PVcalc?" + urlencode(params), {}, timeout)
            raw = {"answer": answer, "fetched": date.today().isoformat()}
        except (requests.RequestException, MeteoError, ValueError) as error:
            reason = _reason(error)
        else:
            reason = None
        if reason is not None:
            raise FetchError(("5.3", reason))
        downloaded = True
    else:
        downloaded = False
    try:
        out = raw["answer"]["outputs"]
        monthly = [float(m["E_m"]) for m in out["monthly"]["fixed"]]
        yearly = float(out["totals"]["fixed"]["E_y"])
        db = raw["answer"]["inputs"]["meteo_data"]["radiation_db"]
    except (KeyError, TypeError, ValueError, OverflowError):
        raise FetchError(("5.3", "response")) from None
    if downloaded:
        _store(path, raw, _checkpoint)
    label = _("PVGIS 5.3 PVcalc ({db}), system losses {loss}%, fetched {date}").format(
        db=db, loss=f"{loss_pct:g}", date=raw["fetched"])
    return PVGISEstimate(yearly, monthly, loss_pct, Source("data", label, PVGIS_URL + "PVcalc"))
