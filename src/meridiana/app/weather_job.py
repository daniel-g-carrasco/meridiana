"""Shared job for fetching the site's weather, without Qt."""

from __future__ import annotations

from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory

from meridiana.app import pipeline
from meridiana.app.session import project_from
from meridiana.app.work.job import Kind, Refused
from meridiana.core.compute.context import Cancelled
from meridiana.core.energy import meteo, system
from meridiana.data import atomic
from meridiana.i18n import N_, _

TYPICAL = N_("typical year")
HORIZON = N_("horizon")
NETWORK_TOPIC = "settings:network_pvgis"
PERMISSION_TOPICS = {"project:privacy", NETWORK_TOPIC}
KIND = Kind(name="weather", title=N_("Weather of the site"), run="meridiana.app.weather_job:run", where="thread",
            on_change="discard", topics=("project:site", "file"))

# Auto checks the actual coordinates, not unrelated project:site changes (e.g. the sun window).
MANAGED = replace(KIND, topics=("file",))
RECOVERY = replace(MANAGED, name="weather_return", run="meridiana.app.weather_job:recover", in_bar=False)

IMPORT_EPW = Kind(name="import_epw", title=N_("Import weather from EPW"), run="meridiana.app.weather_job:read_epw",
                  where="thread", on_change="discard", topics=KIND.topics)


def read_epw(request, ctx):
    """The selected file never enters a service request, a project path or a diagnostic."""
    from meridiana.core.energy import epw

    ctx.checkpoint()
    try:
        raw = epw.read(Path(request["path"]), *request["site"])
    except meteo.MeteoError as error:
        raise Refused(str(error)) from None
    ctx.checkpoint()
    return raw


ACTIONS = {
    "dns": N_("Check DNS and try again."),
    "proxy": N_("Check the proxy settings and try again."),
    "tls": N_("Check the network and its certificates, then try again."),
    "connection": N_("Check the network connection and try again."),
    "timeout": N_("PVGIS did not respond in time. Try again later."),
    "maintenance": N_("PVGIS is down for maintenance. Try again later or import a local EPW file."),
    "temporary": N_("PVGIS is temporarily unavailable. Try again later."),
    "http": N_("PVGIS rejected the request. Check the site or try again later."),
    "response": N_("PVGIS returned incompatible or incomplete data. Try again later."),
}


def request_of(photo: dict, cache: Path | str, network: bool, *, refresh=False) -> dict:
    return {"photo": photo, "cache": str(cache), "network": bool(network), "refresh": refresh}


def refusal(project, network: bool, local=False) -> str:
    if project.online_allowed("pvgis", network):
        return ""
    if not network:
        if local:
            return _("PVGIS is off in Settings > Privacy: computing with the weather already in the cache.")
        return _("The weather of the site is not on this PC and PVGIS is off in Settings > Privacy: turn it on there "
                 "to fetch it.")
    if local:
        return _("Allow PVGIS weather in this project's Properties to download weather.")
    return _("The weather of the site is not on this PC and this project is reserved: allow PVGIS weather in its "
             "Properties to fetch it.")


def local_status(project, cache, local, kind="tmy"):
    if local:
        return _("Local weather data are available.")
    if meteo.cached(project.site.lat, project.site.lon, cache, kind):
        return _("The cached PVGIS data are damaged.")
    return ""


def with_local(message, project, cache, local, kind="tmy"):
    return " ".join(filter(None, (message, local_status(project, cache, local, kind))))


def _failure(error):
    reason = error.attempts[-1][1]
    if reason.startswith("HTTP "):
        status = int(reason.split()[1])
        reason = "temporary" if status in (408, 425, 429) or 500 <= status <= 599 else "http"
    return _(ACTIONS[reason])


def horizon_missing(project, cache: Path) -> bool:
    return system.losses_of(project).use_horizon and pipeline.horizon_of(project, cache, fetch=False) is None


def _station(site, cache, ctx, stop):
    from meridiana.app import epw_online

    def checkpoint():
        ctx.checkpoint()
        if stop is not None and stop.is_set():
            raise Cancelled

    ctx.progress(0, 1, N_("EPW station"))
    checkpoint()
    raw = epw_online.download(*site, cache, checkpoint)
    checkpoint()
    return raw


def recover(request, ctx):
    """Background check, without reporting the same outage on every timer tick."""
    try:
        return run(dict(request, preview=True), ctx)
    except (Refused, OSError):
        # The current EPW still works. A routine check should never repeat a failure notice.
        return None


def run(request: dict, ctx) -> dict:
    if request.get("preview"):
        # Never populate the shared year or horizon cache before the designer chooses PVGIS.
        try:
            with TemporaryDirectory() as folder:
                return _fetch(dict(request, cache=folder, refresh=True, allow_station=False), ctx)
        except OSError:
            raise Refused(_("The PVGIS cache could not be saved. Check access to the cache and try again.")) from None
    return _fetch(request, ctx)


def _fetch(request: dict, ctx) -> dict:
    project = project_from(request["photo"])
    cache = Path(request["cache"])
    site = (float(project.site.lat), float(project.site.lon))
    refresh = request.get("refresh", False)
    local = pipeline.weather_at_hand(project, cache)
    why = refusal(project, request["network"], local)
    if why:
        if refresh or not local:
            raise Refused(with_local(why, project, cache, local))
        return {"site": site, "fetched": []}
    wants = ([] if local and not refresh else ["tmy"]) + (
        ["horizon"] if refresh or horizon_missing(project, cache) else [])
    fetched = []
    climate = {}
    for kind in wants:
        ctx.checkpoint()
        ctx.progress(len(fetched), len(wants), TYPICAL if kind == "tmy" else HORIZON)
        try:
            if kind == "tmy":
                pipeline.weather_of(project, cache, refresh=refresh, checkpoint=ctx.checkpoint)
            else:
                pipeline.horizon_of(project, cache, fetch=True, refresh=refresh, checkpoint=ctx.checkpoint)
            if refresh:
                climate[kind], _notice = atomic.read_json(meteo._cache_file(cache, kind, *site))
        except Cancelled:
            raise
        except Exception as error:
            ctx.checkpoint()
            lead = (_("Could not download PVGIS weather.") if kind == "tmy" else
                    _("Could not download the PVGIS horizon."))
            if isinstance(error, meteo.FetchError):
                if kind == "tmy" and error.attempts[-1][1] == "connection":
                    lead = _("The weather of the site could not be fetched from PVGIS: check the network and try "
                             "again.")
                    detail = ""
                else:
                    detail = _failure(error)
            elif isinstance(error, meteo.CacheWriteError):
                detail = str(error)
            else:
                detail = _("Try again.")
            message = with_local(f"{lead} {detail}".strip(), project, cache, local or "tmy" in fetched)
            if kind == "horizon" and meteo.cached(*site, cache, kind) and horizon_missing(project, cache):
                message += " " + _("The cached PVGIS data are damaged.")
            if isinstance(error, meteo.FetchError):
                # Only the window can adopt an alternate source and tell the designer.
                if (kind == "tmy" and not local and not error.redirect_rejected and request.get("allow_station")
                        and project.online_allowed("epw", request["network"])):
                    try:
                        raw = _station(site, cache, ctx, request.get("stop_station"))
                        return {"site": site, "fetched": ["tmy"], "climate": {"tmy": raw}, "station": True}
                    except Cancelled:
                        # If only the backup was stopped, preserve the original PVGIS diagnostic.
                        ctx.checkpoint()
                    except meteo.MeteoError as station_error:
                        message += " " + str(station_error)
                message += f"\n{error}"
            if kind == "horizon" and "tmy" in fetched:
                return {"site": site, "fetched": fetched, "climate": climate, "warning": message}
            raise Refused(message) from None
        fetched.append(kind)
    ctx.checkpoint()
    if fetched:
        ctx.progress(len(fetched), len(fetched), HORIZON if "horizon" in fetched else TYPICAL)
    return {"site": site, "fetched": fetched, "climate": climate}
