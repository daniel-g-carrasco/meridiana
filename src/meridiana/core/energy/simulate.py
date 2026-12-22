"""The hourly production of the system over a typical year, with every loss on the way, as PVsyst lays
it out: from the sun on the horizontal plane to the energy delivered at the meter.

The chain, hour by hour, for each array (a sub-field: one orientation, one module, one mounting):
1. the sun's position at the representative instant of the weather data (NREL SPA);
2. the irradiance on the plane of the modules (transposition, Perez 1990 by default);
3. the far shading of the horizon on the direct and circumsolar parts; then, for tilted rows, the shade of
   each row on the next (pvlib.shading.shaded_fraction1d, Anderson and Jensen 2024) and the sky the row in
   front hides (Passias and Källbäck 1984), the first row excepted; then the shadows of the obstacles of
   the scene, cast on the planes of the modules (nearshade.py);
4. the reflection on the module's glass (incidence angle modifier, ASHRAE, b0 = 0.05);
5. the soiling;
6. the cell temperature (the PVsyst thermal model, Uc and Uv by mounting, with the module's efficiency at
   its working point: two passes with the module's power, as PVsyst iterates);
7. the module's power: one-diode model at 25 °C for the irradiance, the datasheet's gamma for the
   temperature (components.py);
8. the losses of the array: module quality, light-induced degradation, mismatch, the electrical effect of
   the shade on the strings (switched and scaled as PVsyst's "fraction for electrical effect"), with power
   optimizers (task 22) their conversion and the power a string of them carries, DC wiring (ohmic: given at STC
   and scaled with the square of the array's current);
then, for all the arrays together, the inverter (PVWatts efficiency curve, Dobos 2014) and its clipping
at the nominal AC power, the AC wiring (ohmic too, scaled with the square of the AC power) and the
unavailability.

The typical year is placed on a real calendar (REFERENCE_YEAR) in local time, keeping the start
of each production interval. The balance distributes its energy over the load's hours.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

import numpy as np

from meridiana.core.model.settings import LID_FALLBACK, Losses as LossDefaults
from meridiana.i18n import _, number

if TYPE_CHECKING:
    import pandas as pd             # imported where it is used: 0,4 s at the window's start otherwise (task 18c)
from .year_progress import QUIET
from . import nearshade
from .components import InverterSpec, ModuleSpec
from .meteo import Horizon, Meteo
from . import worked
from .pedigree import Quantity, Record, Source, Step, computed

REFERENCE_YEAR = 2026
from meridiana.core.rules import registry


# the PVsyst thermal model, Uc (W/m²K) and Uv (W/m²K per m/s), by how the back of the module is cooled
THERMAL = {"open": (29.0, 0.0), "semi": (20.0, 0.0), "integrated": (15.0, 0.0)}
TYPICAL_EFFICIENCY = 0.20          # for the heat balance of a module whose size is unknown
# from the mounting of a sub-field (layout.MOUNTINGS) to its thermal case
MOUNTING_THERMAL = {"coplanar": "semi", "integrated": "integrated", "tilted_anchored": "open",
                    "tilted_ballasted": "open", "east_west": "open", "ground": "open", "canopy": "open"}


def thermal_names() -> dict:
    return {"open": _("free-standing, air all round (Uc 29)"), "semi": _("parallel to the roof, air duct behind (Uc 20)"),
            "integrated": _("integrated, insulated back (Uc 15)")}


@dataclass
class Losses(LossDefaults):
    """The designer's settings of the loss chain; every one has a default that is said to be one."""

    @classmethod
    def from_dict(cls, data: dict | None) -> Losses:
        out = cls()
        for k, v in (data or {}).items():
            if hasattr(out, k):
                setattr(out, k, v)
        return out


def lid_pct(losses: Losses, module=None) -> float:
    """The light-induced degradation the chain applies, in %: the designer's figure, else the module's
    first-year loss from its datasheet, else 1%. PVGIS's loss figure is built with the same value."""
    if losses.lid is not None:
        return float(losses.lid)
    first = getattr(module, "first_year_loss", None)
    return float(first) if first is not None else LID_FALLBACK


@dataclass
class ArraySpec:
    key: str
    name: str
    tilt: float                     # degrees
    azimuth: float                  # CEI 82-25/1: from South, + towards West
    modules: int
    module: ModuleSpec
    thermal: str = "open"
    rows: int = 0                   # tilted rows: how many, their pitch and the slant height of a row (m)
    pitch: float = 0.0
    slant: float = 0.0
    upright: bool = True            # modules with their long side up the slope (portrait)
    stack: int = 1                  # modules across a table
    stand_off: float = 0.15         # m, the lowest edge of a row above the roof or the ground
    placed: list = field(default_factory=list, repr=False)       # its layout.PlacedModule, for the shadows
    obstacles: list = field(default_factory=list, repr=False)    # nearshade.Solid that can shade it
    connected: frozenset | None = field(default=None, repr=False)  # placed keys wired to a real input; None: potential

    panels: list | None = field(default=None, repr=False)  # all placed faces in the scene

    reflectors: list | None = field(default=None, repr=False)  # roofs and supports below this receiver

    def casters(self, obstacles=True):
        return (self.panels or []) + (self.obstacles if obstacles else [])

    @property
    def p_stc(self) -> float:
        return self.modules * self.module.pmax

    @property
    def generating_modules(self) -> int:
        return self.modules if self.connected is None else sum(pm.key in self.connected for pm in self.placed)

    @property
    def p_connected(self) -> float:
        return self.generating_modules * self.module.pmax


@dataclass
class ArrayOptimizers:
    """The power optimizers on an array's modules (task 22, energy/optimizers.py): the share of its modules in a
    string of optimizers, the share of them alone on their optimizer (each its own MPPT: no mismatch with the
    others), the optimizers' weighted efficiency, the inverter's fixed string voltage."""
    share: float                    # 0-1 of the array's modules
    single: float                   # 0-1 of the array's modules alone on an optimizer
    eta: float                      # 0-1
    v_string: float                 # V
    name: str                       # the optimizer, "SolarEdge S440"
    source: Source


@dataclass
class Optimizers:
    """The optimizers of the year: by array, and the strings of optimizers with the most power each carries,
    as ({array key: modules of the string in it}, W)."""
    arrays: dict = field(default_factory=dict)
    strings: list = field(default_factory=list)


@dataclass
class ChainStep:
    key: str
    label: str
    kind: str                       # "irradiance" (kWh/m²) or "energy" (kWh)
    value: float
    change: float | None = None     # % against the previous value of the same kind; None for a start


@dataclass
class Simulation:
    hourly: pd.DataFrame            # local time of REFERENCE_YEAR; powers in W, energies in kWh
    monthly: pd.DataFrame
    chain: list[ChainStep]
    record: Record
    arrays: list[dict]
    p_stc_kw: float
    p_ac_kw: float
    energy_kwh: float
    specific_yield: float           # kWh/kWp
    pr: float                       # 0-1
    notes: list[str] = field(default_factory=list)
    # the first pass (steps 1-7 of every array), kept so that the year with the strings (with_strings) applies
    # only the array step and the system's again
    parts: object = field(default=None, repr=False, compare=False)
    inverters: list = field(default_factory=list)   # individually converted/clipped hourly and annual results
    # the powers of step 8 by array, hour by hour, and the plant's hour of most irradiance with its inverter's
    # powers: what the steps' lines with the numbers show (energy/worked.py, R479)
    stages: dict = field(default_factory=dict, repr=False, compare=False)
    example: dict = field(default_factory=dict, repr=False, compare=False)

    @property
    def weather_source(self) -> Source | None:
        """The weather used for this year, kept with the calculation record."""
        sun = self.record.find("sun")
        return sun.inputs[0].source if sun is not None and sun.inputs else None


@dataclass
class _ArrayPass:
    """What steps 1-7 gave for one array: the irradiances along the chain, the shadings, the cell temperature,
    the module's power and current. The array step (8) and the system's are applied on these, once without
    the strings and again with them (with_strings), without the sun, the transposition and the temperature
    computed twice (task 18c, step 3)."""
    a: ArraySpec
    g_inc: np.ndarray
    g_far: np.ndarray
    g_rows: np.ndarray
    g_near: np.ndarray
    g_iam: np.ndarray
    g_eff: np.ndarray
    beam_left: np.ndarray           # the direct part after the shadings, before the glass
    iam_b: np.ndarray
    p_nom: np.ndarray
    p_25: np.ndarray
    p_t: np.ndarray
    t_cell: np.ndarray
    i_ratio: np.ndarray             # the array's current over its STC current, before the losses of the array
    shaded: np.ndarray              # the rows' linear shade
    extra_rows: np.ndarray          # and their electrical effect
    f_obst: np.ndarray              # the obstacles' linear shade
    near: object                    # nearshade.Shading, or None
    layout: tuple
    lid: float
    u_c: float
    u_v: float
    eta_mean: float
    dome: float
    alb: float
    sky_mask: float
    ground_lost: float
    beam_clear: np.ndarray | None = None           # effective direct irradiance before row/obstacle shading
    diffuse_eff: np.ndarray | None = None
    row_share: np.ndarray | None = None            # one shaded row, before the front-row fraction
    # the three parts of the light on the plane after the horizon and the rows, before the obstacles (W/m²):
    # direct with circumsolar, sky, ground. Without the modules' own geometry g_rows is their sum, in this order; with
    # it the direct and sky parts stay the free plane's (the map applies each module's shadow), the ground part is
    # the reflected light, and g_rows is the parts with the modules' mean shadow (tests/calcoli/test_plane_light.py)
    beam_rows: np.ndarray | None = None
    sky_rows: np.ndarray | None = None
    ground_rows: np.ndarray | None = None
    sky_eff_clear: np.ndarray | None = None
    module_ground_year: np.ndarray | None = None
    module_ground_eff: np.ndarray | None = None
    example: dict = field(default_factory=dict)    # the values of its hour of most irradiance, as computed (R479)


@dataclass
class _Pass:
    """The first pass of simulate: the weather, the sun and steps 1-7 of every array."""
    meteo: Meteo
    arrays: list
    inverter: InverterSpec
    losses: Losses
    hor: Horizon | None
    index: object                   # local time at the start of each production interval
    hours: int
    p_stc: float
    weights: np.ndarray
    ghi: np.ndarray
    dhi: np.ndarray
    temp_air: np.ndarray
    sun_az: np.ndarray
    sun_el: np.ndarray
    per_array: list
    profile_id: str = "it"


# The seconds of the year's steps on the reference PC (i7-12700H, 20 threads), measured on a plant of 1249
# modules in 4 arrays and 1313 obstacles (docs/prestazioni/2026-12-11-ombre-vicine.md). Only their proportions
# matter: on a slower machine every step grows about alike, and the bar reads the pace as it goes.
REFLECTION_S = 0.14             # a module's reflected light, its transfer terms made
REFLECTION_KEPT_S = 0.009       # the same with the terms kept: the connected-modules pass
CAST_S = 0.0025                 # one obstacle's shadows on one plane, in one process
CAST_SPEEDUP = 5.0              # how much faster many planes go on the processes
MEASURE_S = 0.007               # a module's shares under the shadows, on the processes
NETWORK_S = 0.0005              # a module in the electrical network
REST_S = 1.0                    # the checks, PVGIS's stored estimate, economics and sizing


def year_plan(arrays: list[ArraySpec], losses: Losses) -> list:
    """The steps of the hourly year and their estimated seconds (year_progress.Meter), in the order the pipeline
    runs them: the pass of the laid modules, the one of the connected modules when it is made (its shadows are
    kept), the electrical network and the rest. The keys are those _first_pass reports on."""
    arrays = [a for a in arrays if a.modules > 0]
    plan = []
    for turn in (1, 2):
        for i, a in enumerate(arrays):
            placed = len(a.placed)
            if a.reflectors is not None and a.panels is not None and placed and losses.albedo:
                per_module = REFLECTION_S if turn == 1 else REFLECTION_KEPT_S
                plan.append(((turn, i, "reflection"), per_module * placed))
            casters = len(a.casters(losses.use_near))
            if turn == 1 and casters and placed:
                planes = len(nearshade.module_planes(a.placed, a.tilt, a.azimuth))
                plan.append(((turn, i, "cast"), CAST_S * casters * max(1.0, planes / CAST_SPEEDUP)))
                plan.append(((turn, i, "measure"), MEASURE_S * placed))
    modules = sum(len(a.placed) for a in arrays)
    plan += [(("network",), NETWORK_S * modules), (("rest",), REST_S)]
    return plan


def _local_index(*, timezone: str | None = None) -> pd.DatetimeIndex:
    import pandas as pd
    utc = pd.date_range(f"{REFERENCE_YEAR}-01-01 00:00", periods=8760, freq="h", tz="UTC")
    return utc.tz_convert(timezone or registry.get("it").calendar().default_timezone)


def profile_iam(aoi, theta: list[float], iam: list[float]) -> np.ndarray:
    """A module's own IAM profile between its points, joined as PVsyst joins them (its staff on PVsyst's forum):
    a straight line up to the first point below 1, then a cubic through the four points around the angle.
    Never above 1, and 0 from 90 degrees on."""
    x = np.abs(np.asarray(aoi, dtype=float))
    t, v = np.asarray(theta, dtype=float), np.asarray(iam, dtype=float)
    if t[-1] < 90.0:
        t, v = np.append(t, 90.0), np.append(v, 0.0)
    if v[0] > 0:
        v = v / v[0]
    out = np.interp(x, t, v)
    n, below = len(t), np.flatnonzero(v < 1.0)
    if n >= 4 and below.size:
        k = np.clip(np.searchsorted(t, x, side="right") - 1, 0, n - 2)      # the segment [t_k, t_k+1]
        j = np.clip(k - 1, 0, n - 4)                                         # its four points j .. j+3
        cubic = np.zeros_like(x)
        for i in range(4):
            w = np.ones_like(x)
            for m in range(4):
                if m != i:
                    w = w * (x - t[j + m]) / (t[j + i] - t[j + m])
            cubic = cubic + w * v[j + i]
        out = np.where(k >= below[0], cubic, out)
    return np.where(x >= 90.0, 0.0, np.clip(out, 0.0, 1.0))


def profile_terms(x: float, theta: list[float], iam: list[float]) -> dict:
    """The points profile_iam joins at the angle `x`: the straight line between two points, or the cubic through
    four with the weight of each point (Lagrange's), as the line with the numbers writes them (R479)."""
    t, v = np.asarray(theta, dtype=float), np.asarray(iam, dtype=float)
    if t[-1] < 90.0:
        t, v = np.append(t, 90.0), np.append(v, 0.0)
    if v[0] > 0:
        v = v / v[0]
    n, below = len(t), np.flatnonzero(v < 1.0)
    k = int(np.clip(np.searchsorted(t, abs(x), side="right") - 1, 0, n - 2))
    if n >= 4 and below.size and k >= below[0]:
        j = int(np.clip(k - 1, 0, n - 4))
        weights = [float(np.prod([(abs(x) - t[j + m]) / (t[j + i] - t[j + m]) for m in range(4) if m != i]))
                   for i in range(4)]
        return {"kind": "cubic", "t": [float(t[j + i]) for i in range(4)], "v": [float(v[j + i]) for i in range(4)],
                "l": weights}
    return {"kind": "linear", "t": [float(t[k]), float(t[k + 1])], "v": [float(v[k]), float(v[k + 1])]}


def _pvwatts_inverter(pdc: np.ndarray, pac_nom: float, eta_nom: float) -> tuple[np.ndarray, np.ndarray]:
    """AC power before and after clipping. The PVWatts v5 curve (Dobos 2014, as pvlib.inverter.pvwatts):
    eta = eta_nom / 0.9637 (-0.0162 z - 0.0059 / z + 0.9858), z = Pdc / Pdc0, Pdc0 = Pac,nom / eta_nom."""
    pdc0 = pac_nom / eta_nom
    z = np.divide(pdc, pdc0, out=np.zeros_like(pdc), where=pdc > 0)
    curve = -0.0162 * z - np.divide(0.0059, z, out=np.zeros_like(z), where=z > 0) + 0.9858
    eta = np.where(z > 0, eta_nom / 0.9637 * curve, 0.0)
    unclipped = np.clip(eta * pdc, 0.0, None)
    return unclipped, np.minimum(unclipped, pac_nom)


def simulate(meteo: Meteo, arrays: list[ArraySpec], inverter: InverterSpec | None = None,
             losses: Losses | None = None, horizon: Horizon | None = None, strings: dict | None = None,
             optimizers: Optimizers | None = None, *, timezone: str | None = None, profile_id: str = "it", detail=QUIET) -> Simulation:
    """`strings` maps an array's key to its strings (lists of module keys): with them the shade of the
    obstacles also has its electrical effect. `optimizers`: the power optimizers on the modules (task 22)."""
    first = _first_pass(meteo, arrays, inverter, losses, horizon, timezone=timezone, profile_id=profile_id, detail=detail)
    detail.report(_("Combining hourly production"))
    return _finish(first, strings, optimizers)


def _network_ac(network, losses, hours):
    """Convert each inverter separately: spare capacity never absorbs another unit's clipping."""
    unclipped, clipped, delivered = (np.zeros(hours) for _ in range(3))
    details = []
    for n, pdc in network.dc.items():
        spec = network.specs[n]
        before, limited = _pvwatts_inverter(pdc, spec.pac, spec.eta)
        after = limited * (1 - losses.ac_wiring / 100 * limited / spec.pac)
        unclipped += before
        clipped += limited
        delivered += after
        grid = after * (1 - losses.unavailability / 100)
        details.append({'number': n, 'name': f'{spec.manufacturer} {spec.model}',
                        'p_ac_kw': spec.pac / 1000, 'dc_kwh': float(pdc.sum() / 1000),
                        'clipping_kwh': float((before - limited).sum() / 1000),
                        'ac_kwh': float(grid.sum() / 1000), 'p_dc': pdc, 'p_ac': grid,
                        'p_raw': before, 'p_clip': limited, 'pac': spec.pac, 'eta': spec.eta})
    return unclipped, clipped, delivered, details


def with_strings(sim: Simulation, strings: dict | None, optimizers: Optimizers | None = None) -> Simulation:
    """The year of `sim` again with the strings laid on the modules (the electrical effect of the obstacles'
    shade) and the power optimizers on them: the sun, the transposition, the shadings, the temperature and the
    module's power of the first pass are kept, only the array step and the system's are applied again. The same
    numbers as simulate(..., strings=strings, optimizers=optimizers), at a fraction of its time."""
    return _finish(sim.parts, strings, optimizers)


def with_network(sim: Simulation, plant, optimizers: Optimizers | None = None, *, progress=None, detail=QUIET) -> Simulation:
    """Recombine the actual cells, strings and MPPTs, and convert each inverter separately."""
    from .electrical_network import solve
    network = solve(sim.parts, plant, progress, detail=detail)
    detail.report(_("Combining hourly production"))
    return _finish(sim.parts, None, optimizers, network=network)


@dataclass
class SunPath:
    """Step 1 for the hours of a weather: the sun at the representative instant of each hour (NREL SPA), what the
    transposition needs with it, and the hours the horizon hides the sun. The same for every plane."""
    zenith: np.ndarray              # apparent zenith, degrees
    azimuth: np.ndarray             # degrees from North, clockwise
    elevation: np.ndarray           # 90 - zenith
    dni_extra: np.ndarray
    airmass: np.ndarray
    blocked: np.ndarray             # the sun up and behind the horizon


@dataclass
class PlaneLight:
    """Steps 2-3 on one plane, hour by hour, in W/m²: the light after the far horizon, before the rows and the
    obstacles, in its three parts (`beam`, `sky`, `ground`; their sum in this order is the irradiance after the far
    shading), and what the transposition gave before the horizon (`poa_*`, `circum`; the direct without the
    circumsolar, the sky with it)."""
    beam: np.ndarray                # direct and circumsolar, zero where the horizon hides the sun
    sky: np.ndarray                 # the sky without the circumsolar, times the dome the horizon leaves
    ground: np.ndarray              # reflected by the ground, times what the horizon leaves of its light
    aoi: np.ndarray                 # the sun's angle of incidence on the plane, degrees
    poa_beam: np.ndarray
    poa_sky: np.ndarray
    poa_ground: np.ndarray
    circum: np.ndarray
    dome: float                     # the share of the sky's diffuse the horizon leaves
    alb: float                      # the share of the ground's light the horizon leaves


def _active_horizon(horizon: Horizon | None, losses: Losses) -> Horizon | None:
    return horizon if (horizon is not None and losses.use_horizon) else None


def sun_path(meteo: Meteo, horizon: Horizon | None = None) -> SunPath:
    """Step 1: the sun's position at the weather's hours; `blocked` against `horizon` (None: no hour is)."""
    import pandas as pd
    from .dependencies import load_pvlib
    pvlib = load_pvlib()
    d = meteo.data
    t_sun = d.index + pd.Timedelta(hours=meteo.time_offset_h)
    sp = pvlib.solarposition.get_solarposition(t_sun, meteo.latitude, meteo.longitude, altitude=meteo.elevation,
                                               pressure=d.pressure.to_numpy(), temperature=d.temp_air.to_numpy())
    zenith = sp.apparent_zenith.to_numpy()
    sun_az = sp.azimuth.to_numpy()
    sun_el = 90.0 - zenith
    dni_extra = pvlib.irradiance.get_extra_radiation(t_sun).to_numpy()
    airmass = pvlib.atmosphere.get_relative_airmass(zenith)
    blocked = (horizon.at(sun_az) > sun_el) & (sun_el > 0) if horizon is not None else np.zeros(len(d), dtype=bool)
    return SunPath(zenith, sun_az, sun_el, dni_extra, airmass, blocked)


def plane_light(meteo: Meteo, tilt: float, azimuth: float, losses: Losses | None = None,
                horizon: Horizon | None = None, *, sun: SunPath | None = None) -> PlaneLight:
    """Steps 2-3 of the year on a plane without modules (a pitch, a placement surface): the transposition of the
    weather on the plane (`tilt` in degrees, `azimuth` as ArraySpec's, from South, + towards West, with the albedo
    and the model of `losses`) and the far shading of `horizon` when `losses` uses it. `sun`: step 1 already made
    for this weather with the same horizon, to share it between planes. The year's arrays take their light here
    (_first_pass), so the plane's light is the year's, to the last bit."""
    from .dependencies import load_pvlib
    pvlib = load_pvlib()
    losses = losses or Losses()
    hor = _active_horizon(horizon, losses)
    if sun is None:
        sun = sun_path(meteo, hor)
    d = meteo.data
    hours = len(d)
    ghi, dni, dhi = d.ghi.to_numpy(), d.dni.to_numpy(), d.dhi.to_numpy()
    # 2. the transposition
    surface_az = (180.0 + azimuth) % 360.0
    aoi = pvlib.irradiance.aoi(tilt, surface_az, sun.zenith, sun.azimuth)
    poa = pvlib.irradiance.get_total_irradiance(tilt, surface_az, sun.zenith, sun.azimuth, dni, ghi, dhi,
                                                dni_extra=sun.dni_extra, airmass=sun.airmass, albedo=losses.albedo,
                                                model=losses.transposition, diffuse_components=True)
    sky, ground, beam, circum = (np.nan_to_num(np.asarray(poa[name], dtype=float)) if name in poa
                                 else np.zeros(hours)
                                 for name in ("poa_sky_diffuse", "poa_ground_diffuse", "poa_direct",
                                              "poa_circumsolar"))
    # 3. far shading: the direct part and the circumsolar part come from the sun's direction, the
    # mountains hide part of the rest of the sky, and the ground in front loses its light behind them
    dome = hor.diffuse_factor(tilt, surface_az) if hor is not None else 1.0
    alb = _albedo_factor(hor, tilt, surface_az) if hor is not None else 1.0
    return PlaneLight(beam=np.where(sun.blocked, 0.0, beam + circum), sky=(sky - circum) * dome, ground=ground * alb,
                      aoi=np.asarray(aoi, dtype=float), poa_beam=beam, poa_sky=sky, poa_ground=ground, circum=circum,
                      dome=dome, alb=alb)


def _first_pass(meteo: Meteo, arrays: list[ArraySpec], inverter: InverterSpec | None, losses: Losses | None,
                horizon: Horizon | None, *, timezone: str | None = None, profile_id: str = "it", map_only=False, detail=QUIET) -> _Pass:
    from .dependencies import load_pvlib
    pvlib = load_pvlib()

    losses = losses or Losses()
    arrays = [a for a in arrays if a.modules > 0]
    if not arrays:
        raise ValueError(_("no modules laid: lay the modules of a sub-field first"))
    p_stc = sum(a.p_stc for a in arrays)
    if inverter is None:
        inverter = InverterSpec.sized_for(p_stc)
    d = meteo.data
    index = _local_index(timezone=timezone or registry.get(profile_id).calendar().default_timezone)
    start = d.index[0]
    if start.tz is not None:
        start = start.tz_convert("UTC")
    phase = start - start.floor("h")
    if phase:
        index += phase
    hours = len(d)

    # 1. the sun, once for all the arrays
    hor = _active_horizon(horizon, losses)
    detail.report(_("Calculating the hourly sun path"))
    sun = sun_path(meteo, hor)
    zenith, sun_az, sun_el = sun.zenith, sun.azimuth, sun.elevation
    ghi, dni, dhi = d.ghi.to_numpy(), d.dni.to_numpy(), d.dhi.to_numpy()
    temp_air, wind = d.temp_air.to_numpy(), d.wind_speed.to_numpy()
    iam_d = pvlib.iam.marion_diffuse("ashrae", np.array([a.tilt for a in arrays]), b=losses.iam_b0)

    needed = None                   # the cells of the shading table the sun's path reads, once for all arrays
    per_array: list[_ArrayPass] = []
    weights = np.array([a.p_stc for a in arrays]) / p_stc
    for i, a in enumerate(arrays):
        array_detail = detail.within(_("Array {n} of {total}").format(n=i + 1, total=len(arrays))).stage(i)
        array_detail.report(_("Irradiance on the module plane"))
        surface_az = (180.0 + a.azimuth) % 360.0
        # 2. the transposition and 3. the far shading, as on a plane without modules
        light = plane_light(meteo, a.tilt, a.azimuth, losses, hor, sun=sun)
        aoi, sky, ground, beam, circum = light.aoi, light.poa_sky, light.poa_ground, light.poa_beam, light.circum
        g_inc = beam + sky + ground
        h = int(np.argmax(g_inc))
        ex = {"hour": h, "aoi": float(aoi[h]), "dni": float(dni[h]), "ghi": float(ghi[h]),
              "sky": float(sky[h]), "ground": float(ground[h]), "beam": float(beam[h]), "circum": float(circum[h]),
              "albedo": losses.albedo, "zenith": float(zenith[h]), "sun_az": float(sun_az[h]),
              "sun_el": float(sun_el[h]), "blocked": bool(sun.blocked[h]),
              "horizon": float(np.atleast_1d(hor.at(np.array([sun_az[h]])))[0]) if hor is not None else None}
        dome, alb = light.dome, light.alb
        ground, sky_left, beam_left = light.ground, light.sky, light.beam
        beam_clear = beam_left.copy()
        g_far = beam_left + sky_left + ground
        ex.update(beam_far=float(beam_left[h]), sky_far=float(sky_left[h]), ground_far=float(ground[h]))
        # 3b. near shading of tilted rows: every row but the first is shaded by the one in front
        shaded = np.zeros(hours)
        row_share = np.zeros(hours)
        extra_rows = np.zeros(hours)
        sky_mask = 0.0
        ground_lost = 0.0
        layout = nearshade.blocks_of(a.module.cells, a.module.diodes, a.module.twin)
        finite_ground = a.reflectors is not None and a.panels is not None and bool(a.placed)
        if not finite_ground and a.rows > 1 and a.pitch > 0 and a.slant > 0:
            behind = (a.rows - 1) / a.rows
            gcr = min(0.99, a.slant / a.pitch)
            if a.panels is None:
                sf = pvlib.shading.shaded_fraction1d(zenith, sun_az, (surface_az - 90.0) % 360.0, a.tilt,
                                                     collector_width=a.slant, pitch=a.pitch)
                row_share = np.where(sun_el > 0, np.clip(np.nan_to_num(np.asarray(sf, dtype=float)), 0.0, 1.0), 0.0)
                shaded = row_share * behind
                extra_rows = behind * nearshade.rows_electrical(row_share, a.stack, a.upright, layout)
                # the sky the row in front hides: the row's view factor of the sky, integrated over its height,
                # against a free plane's (infinite rows, isotropic sky; Marion et al. 2017)
                free = (1.0 + math.cos(math.radians(a.tilt))) / 2.0
                seen = float(np.atleast_1d(pvlib.bifacial.utils.vf_row_sky_2d_integ(a.tilt, gcr, 0.0, 1.0))[0])
                sky_mask = max(0.0, 1.0 - seen / free) * behind
            # the ground in front of a row: partly hidden by the row in front, partly in the rows' shade and
            # under less sky (Mikofski et al. 2019, pvlib's infinite sheds), against the free plane's
            height = a.stand_off + a.slant / 2.0 * math.sin(math.radians(a.tilt))
            sheds = pvlib.bifacial.infinite_sheds.get_irradiance_poa(
                a.tilt, surface_az, zenith, sun_az, gcr, height, a.pitch, ghi, dhi, dni, losses.albedo)
            between = np.nan_to_num(np.asarray(sheds["poa_ground_diffuse"], dtype=float))
            kept = np.clip(np.divide(between, ground, out=np.ones(hours), where=ground > 1e-6), 0.0, 1.0)
            before = ground.sum()
            ground = ground * ((1.0 - behind) + behind * kept)
            ground_lost = float(1.0 - ground.sum() / before) if before > 0 else 0.0
        reflected_iam = module_ground_year = module_ground_eff = None
        illuminated = [pm for pm in a.placed if pm.key in a.connected] if a.connected else a.placed
        if finite_ground and losses.albedo:
            from . import reflection
            array_detail.report(_("Preparing the reflection geometry"))
            optical_scene = reflection.cached_scene(a.casters(losses.use_near) + a.reflectors)
            retained = sum(ap.module_ground_eff.nbytes for ap in per_array if ap.module_ground_eff is not None)
            # A map worker shares its quota with every child. Keep its cohorts in this process:
            # even closing the pool after the arrays left a 1.1 GiB peak on the example.
            ground, reflected_iam, module_ground_year, module_ground_eff = reflection.modules(
                optical_scene, illuminated, a.tilt, a.azimuth, meteo, sun, losses, hor, a.module,
                electrical=not map_only and a.generating_modules > 0, reserved=retained,
                workers=1 if map_only else None,
                detail=array_detail.stage("reflection"))
            before = light.ground.sum()
            ground_lost = float(1 - ground.sum() / before) if before else 0.
        near = None
        f_obst = np.zeros(hours)
        casters = a.casters(losses.use_near)
        if casters and a.placed and not map_only:
            if needed is None:
                needed = nearshade.needed_cells(sun_az, sun_el)
            array_detail.report(_("Looking up module shadows"))
            near = nearshade.cached_shading(illuminated, casters, a.tilt, a.azimuth, needed, layout, a.module.cells,
                                            detail=array_detail)
            f_obst = nearshade.at(near.table, sun_az, sun_el)
        if near is not None and near.panels is not None:
            panel_table = near.panels.mean(axis=0, dtype=np.float64)
            shaded = nearshade.at(panel_table, sun_az, sun_el)
            sky_mask = 1 - nearshade.diffuse_factor(panel_table, a.tilt, a.azimuth, coarse=True)
        array_detail.report(_("Calculating hourly module power"))
        beam_rows, sky_rows, ground_rows = beam_left * (1 - shaded), sky_left * (1 - sky_mask), ground
        g_rows = beam_rows + sky_rows + ground
        ex.update(f_s=float(shaded[h]), row_share=float(row_share[h]), beam_rows=float(beam_rows[h]),
                  sky_rows=float(sky_rows[h]),
                  ground_rows_lost=1.0 - float(ground[h]) / ex["ground_far"] if ex["ground_far"] > 0 else 0.0)
        if a.panels is None:
            beam_left, sky_left = beam_rows, sky_rows
        else:
            row_share = None
            # Map readers apply each module's union to unmasked light, including the circumsolar component.
            beam_rows, sky_rows = beam_left, sky_left
        sky_clear = sky_left
        relative_obstacle = f_obst[h]
        if near is not None:
            if near.panels is not None:
                relative_obstacle = (1 - (1 - f_obst[h]) / (1 - shaded[h])) if shaded[h] < 1 else 0
            beam_left = beam_left * (1 - f_obst)
            sky_left = sky_left * near.sky
        g_near = beam_left + sky_left + ground
        ex.update(f_o=float(relative_obstacle), beam_near=float(beam_left[h]), sky_near=float(sky_left[h]),
                  ground_near=float(ground[h]), year_far=float(g_far.sum() / 1000.0),
                  year_rows_lost=float(((beam_clear + sky_clear + ground if finite_ground else g_far) - g_rows).sum() / 1000.0),
                  reflected_year=float(ground.sum() / 1000),
                  reflection_change=float((ground - light.ground).sum() / 1000),
                  year_near_lost=float((g_rows - g_near).sum() / 1000.0))
        # 4. glass reflection
        profile = a.module.iam_profile
        if profile:
            # the module's own profile, read from its PVsyst file, for the beam and integrated for the diffuse
            iam_b = np.nan_to_num(profile_iam(aoi, profile["theta"], profile["iam"]))

            def own(x, p=profile):
                return profile_iam(x, p["theta"], p["iam"])

            iam_sky, iam_ground = (float(np.atleast_1d(pvlib.iam.marion_integrate(own, a.tilt, region))[0])
                                   for region in ("sky", "ground"))
        else:
            iam_b = np.nan_to_num(np.asarray(pvlib.iam.ashrae(aoi, b=losses.iam_b0), dtype=float))
            iam_sky, iam_ground = float(np.atleast_1d(iam_d["sky"])[i]), float(np.atleast_1d(iam_d["ground"])[i])
        ground_eff = ground * iam_ground if reflected_iam is None else reflected_iam
        iam_ground = ground_eff[h] / ground[h] if ground[h] > 0 else iam_ground
        g_iam = beam_left * iam_b + sky_left * iam_sky + ground_eff
        ex.update(iam_sky=iam_sky, iam_ground=iam_ground, b0=losses.iam_b0,
                  iam_terms=profile_terms(ex["aoi"], profile["theta"], profile["iam"]) if profile else None)
        # 5. soiling
        g_eff = g_iam * (1.0 - losses.soiling / 100.0)
        # 6. cell temperature, 7. the module: the heat balance needs the module's efficiency at its working
        # point, which needs the cell temperature; two passes, as PVsyst iterates (study 18, B-pvsyst 6.2:
        # with the STC efficiency the temperature step came out 0.16-0.57 points too kind)
        u_c, u_v = THERMAL.get(a.thermal, THERMAL["open"])
        n = a.modules
        eta_stc = a.module.efficiency if math.isfinite(a.module.efficiency) and a.module.efficiency > 0 else TYPICAL_EFFICIENCY
        area = a.module.area if a.module.area > 0 else a.module.pmax / (1000.0 * eta_stc)
        p_nom = a.p_stc * g_eff / 1000.0
        p_25 = n * a.module.power_at_25(g_eff)
        gamma = a.module.gamma_pmax / 100.0
        eta_op = np.full(hours, eta_stc)
        for _pass in range(2):
            eta_used = eta_op
            t_cell = np.asarray(pvlib.temperature.pvsyst_cell(g_far, temp_air, wind, u_c=u_c, u_v=u_v,
                                                              module_efficiency=eta_op, alpha_absorption=0.9), dtype=float)
            p_t = p_25 * (1.0 + gamma * (t_cell - 25.0))
            lit = g_far > 1.0
            eta_op = np.where(lit, np.clip(np.divide(p_t, n * area * g_far, out=np.zeros(hours), where=lit),
                                           0.0, 1.5 * eta_stc), eta_stc)
        ex.update(eta=float(eta_used[h]), temp_air=float(temp_air[h]), wind=float(wind[h]),
                  p25_module=float(p_25[h] / n))
        sunny = g_far > 50.0
        eta_mean = float(eta_op[sunny].mean()) if sunny.any() else eta_stc
        # the array's current over its STC current (the module model's current at the maximum power point,
        # with the temperature coefficient of Isc), for the DC wiring of the array step
        i_ratio = np.divide(a.module.current_at_25(g_eff), float(a.module.current_at_25(1000.0)) or 1.0)
        i_ratio = i_ratio * (1.0 + a.module.alpha_isc / 100.0 * (t_cell - 25.0))
        # Installed panels still define the physical rows and their temperature, but only a real electrical
        # connection transfers their power. Apply this before array losses and inverter clipping, never after AC.
        share = a.generating_modules / a.modules
        p_nom, p_25, p_t = p_nom * share, p_25 * share, p_t * share
        per_array.append(_ArrayPass(a, g_inc, g_far, g_rows, g_near, g_iam, g_eff, beam_left, iam_b, p_nom, p_25, p_t,
                                    t_cell, i_ratio, shaded, extra_rows, f_obst, near, layout, lid_pct(losses, a.module),
                                    u_c, u_v, eta_mean, dome, alb, sky_mask, ground_lost,
                                    beam_clear * iam_b * (1 - losses.soiling / 100),
                                    (sky_left * iam_sky + ground_eff) * (1 - losses.soiling / 100), row_share,
                                    beam_rows=beam_rows, sky_rows=sky_rows, ground_rows=ground_rows,
                                    sky_eff_clear=sky_clear * iam_sky * (1 - losses.soiling / 100),
                                    module_ground_year=module_ground_year, module_ground_eff=module_ground_eff, example=ex))
    return _Pass(meteo, arrays, inverter, losses, hor, index, hours, p_stc, weights, ghi, dhi, temp_air, sun_az, sun_el,
                 per_array, profile_id=profile_id)


def _finish(first: _Pass, strings: dict | None, optimizers: Optimizers | None = None, network=None) -> Simulation:
    """Step 8 of every array (its losses, the electrical effect of the shade with the `strings` given, the power
    optimizers), then the inverter and the AC side, the chain, the months and the record: the whole year from the
    first pass."""
    import pandas as pd
    meteo, inverter, losses, hor = first.meteo, first.inverter, first.losses, first.hor
    index, hours, p_stc, weights = first.index, first.hours, first.p_stc, first.weights
    ghi, dhi, temp_air, sun_az, sun_el = first.ghi, first.dhi, first.temp_air, first.sun_az, first.sun_el
    src_meteo = meteo.source
    rec = Record(_("Production of the system"))
    notes: list[str] = []
    if network is not None:
        notes.extend(network.notes)
    rec.add(Step("sun", _("Position of the sun"), r"\theta_z,\ \gamma_s = \mathrm{SPA}(t + \Delta t,\ \varphi,\ \lambda,\ h)",
                 _("Every hour of the typical year, at the instant its irradiance represents (the hour plus the "
                   "weather data's time offset), with refraction."),
                 [Quantity(r"\varphi", _("latitude"), meteo.latitude, "°", src_meteo, 4),
                  Quantity(r"\lambda", _("longitude"), meteo.longitude, "°", src_meteo, 4),
                  Quantity("h", _("elevation"), meteo.elevation, "m", src_meteo, 0),
                  Quantity(r"\Delta t", _("time offset of the data"), meteo.time_offset_h, "h", src_meteo, 3)],
                 None, _("NREL Solar Position Algorithm, Reda and Andreas 2004 (pvlib.solarposition)")))

    per_array = []
    tot = {k: np.zeros(hours) for k in ("poa", "poa_far", "poa_near", "poa_iam", "poa_eff", "p_nom", "p_25", "p_t",
                                        "p_q", "p_lid", "p_mm", "p_el", "p_opt", "p_cut", "p_dc")}
    any_electrical = False
    opts = optimizers.arrays if optimizers is not None else {}
    stage = []                      # what the first half of step 8 gave each array: for the strings' limit, the rest
    stages = {}                     # what step 8 gave each array, hour by hour: for the lines with the numbers
    for ap in first.per_array:
        a = ap.a
        opt = opts.get(a.key)
        p_t = ap.p_t if network is None else network.reference[a.key]
        shaded, extra_rows, f_obst, near = ap.shaded, ap.extra_rows, ap.f_obst, ap.near
        # 8. the array
        p_q = p_t * (1.0 - losses.quality / 100.0)
        p_lid = p_q * (1.0 - ap.lid / 100.0)
        # with an optimizer each, the modules no longer drag one another: no mismatch among them (task 22)
        mismatch = losses.mismatch * (1.0 - (opt.single if opt is not None else 0.0))
        p_mm = p_lid * (1.0 - mismatch / 100.0)
        # the electrical effect of the shade: the direct light the shaded strings lose beyond the linear shade,
        # of the rows on the next and of the obstacles; PVsyst's switch (linear shadings or by strings) and its
        # fraction for the electrical effect
        f_el = losses.electrical_fraction / 100.0 if losses.electrical_shading else 0.0
        beam_part = np.divide(ap.beam_left * ap.iam_b, ap.g_iam, out=np.zeros(hours), where=ap.g_iam > 0)
        cut_rows = f_el * beam_part * np.divide(extra_rows, 1.0 - shaded, out=np.zeros(hours), where=shaded < 0.999)
        extra = None
        cut_obst = np.zeros(hours)
        if f_el > 0 and near is not None and strings and strings.get(a.key):
            extra = nearshade.electrical(near, strings[a.key], sun_az, sun_el)
            cut_obst = f_el * beam_part * np.divide(extra, 1.0 - f_obst, out=np.zeros(hours), where=f_obst < 0.999)
        p_el = p_mm * (1.0 - np.clip(cut_rows + cut_obst, 0.0, 1.0))
        rows_electrical = f_el > 0 and bool(extra_rows.any())
        if rows_electrical or extra is not None:
            any_electrical = True
        # the optimizers convert the share of the modules behind them with their weighted efficiency
        p_opt = p_el * (1.0 - opt.share * (1.0 - opt.eta)) if opt is not None else p_el
        if network is not None:
            p_el, p_opt = (network.stages[a.key][k] for k in ('p_el', 'p_opt'))
            extra, rows_electrical = None, False
            any_electrical = True
        stage.append({"p_q": p_q, "p_lid": p_lid, "p_mm": p_mm, "p_el": p_el, "p_opt": p_opt, "cut_rows": cut_rows,
                      "cut_obst": cut_obst, "extra": extra, "rows_electrical": rows_electrical, "mismatch": mismatch})
    cuts = _string_cuts(first.per_array, stage, optimizers, hours) if network is None else {}
    for i, ap in enumerate(first.per_array):
        a = ap.a
        opt = opts.get(a.key)
        st = stage[i]
        g_inc, g_far, g_rows, g_near, g_iam, g_eff = ap.g_inc, ap.g_far, ap.g_rows, ap.g_near, ap.g_iam, ap.g_eff
        p_nom, p_25, p_t, t_cell, near, layout = ap.p_nom, ap.p_25, ap.p_t, ap.t_cell, ap.near, ap.layout
        if network is not None:
            p_t = network.reference[a.key]
            p_nom, p_25 = network.nominal[a.key], network.at25[a.key]
        lid, u_c, u_v, eta_mean, dome, alb = ap.lid, ap.u_c, ap.u_v, ap.eta_mean, ap.dome, ap.alb
        n = a.modules
        p_mm, p_el, p_opt, extra = st["p_mm"], st["p_el"], st["p_opt"], st["extra"]
        p_cut = np.clip(p_opt - cuts.get(a.key, 0.0), 0.0, None)
        # the DC wiring: an ohmic loss, R I², given as a share of the STC power at STC and scaled with the square
        # of the array's current (the module model's current at the maximum power point, with the temperature
        # coefficient of Isc, reduced as the power is by the losses before the wiring), as PVsyst computes it; on
        # a string of optimizers the inverter holds the voltage, so the current goes with the power
        i_ratio = ap.i_ratio * np.divide(p_el, p_t, out=np.ones(hours), where=p_t > 0)
        squares = np.clip(i_ratio, 0.0, None) ** 2
        if opt is not None:
            relative_power = np.divide(p_cut, a.p_connected, out=np.zeros(hours), where=a.p_connected > 0)
            squares = (1.0 - opt.share) * squares + opt.share * np.clip(relative_power, 0.0, None) ** 2
        p_dc = np.clip(p_cut - losses.dc_wiring / 100.0 * a.p_connected * squares, 0.0, None)
        if network is not None:
            p_cut, p_dc = (network.stages[a.key][k] for k in ('p_cut', 'p_dc'))
        stages[a.key] = {"p_t": p_t, "p_mm": p_mm, "p_el": p_el, "p_opt": p_opt, "p_cut": p_cut, "p_dc": p_dc,
                         "cut_rows": st["cut_rows"], "cut_obst": st["cut_obst"], "mismatch": st["mismatch"],
                         "network": network is not None}
        for key, val in (("poa", g_inc), ("poa_far", g_far), ("poa_near", g_near), ("poa_iam", g_iam),
                         ("poa_eff", g_eff)):
            tot[key] += weights[i] * val
        for key, val in (("p_nom", p_nom), ("p_25", p_25), ("p_t", p_t), ("p_q", st["p_q"]), ("p_lid", st["p_lid"]),
                         ("p_mm", p_mm), ("p_el", p_el), ("p_opt", p_opt), ("p_cut", p_cut), ("p_dc", p_dc)):
            tot[key] += val
        per_array.append({"key": a.key, "name": a.name, "tilt": a.tilt, "azimuth": a.azimuth, "modules": n,
                          "connected_modules": a.generating_modules, "connected_p_stc_kw": a.p_connected / 1000.0,
                          "p_stc_kw": a.p_stc / 1000.0, "poa_kwh_m2": float(g_inc.sum() / 1000.0),
                          "dc_kwh": float(p_dc.sum() / 1000.0), "t_cell_max": float(np.nanmax(t_cell)),
                          "lid": float(lid), "thermal": a.thermal, "eta_operating": eta_mean})
        per_array[-1]["sky_seen"] = dome
        far_sum = g_far.sum()
        per_array[-1]["row_shading"] = float(ap.example["year_rows_lost"] * 1000 / far_sum) if far_sum > 0 else 0.0
        per_array[-1]["obstacle_shading"] = float((g_rows - g_near).sum() / far_sum) if far_sum > 0 else 0.0
        per_array[-1]["albedo_seen"] = alb
        _array_steps(rec, a, losses, lid, u_c, u_v, src_meteo, hor, dome, alb, eta_mean,
                     network=network is not None, ex=ap.example, profile_id=first.profile_id)
        if a.panels is not None or (a.rows > 1 and a.pitch > 0 and a.slant > 0):
            _rows_step(rec, a, per_array[-1]["row_shading"], ap.sky_mask, ap.ground_lost, losses, ap.example)
        mm = p_mm.sum()
        if st["rows_electrical"]:
            lost = float((p_mm * np.clip(st["cut_rows"], 0.0, 1.0)).sum() / mm) if mm > 0 else 0.0
            per_array[-1]["rows_electrical"] = lost
            _rows_electrical_step(rec, a, layout, lost, losses)
        if near is not None and losses.use_near and a.obstacles:
            _obstacles_step(rec, a, near, per_array[-1]["obstacle_shading"], ap.sky_mask)
        # the shadings of the rows and of the obstacles come in the light's order, after the horizon and before the
        # glass: the line with the numbers of the glass uses the light they leave
        _move_after(rec, (f"{a.key}.rows", f"{a.key}.obstacles"), (f"{a.key}.far", f"{a.key}.poa"))
        if extra is not None:
            per_array[-1]["electrical_shading"] = (float((p_mm * np.clip(st["cut_obst"], 0.0, 1.0)).sum() / mm)
                                                   if mm > 0 else 0.0)
            _electrical_step(rec, a, near, len(strings[a.key]), per_array[-1]["electrical_shading"], losses,
                             opt is not None)
        if opt is not None:
            el = p_el.sum()
            per_array[-1]["optimizers"] = {"share": opt.share, "single": opt.single, "eta": opt.eta,
                                           "mismatch": st["mismatch"], "name": opt.name,
                                           "loss": float(1.0 - p_opt.sum() / el) if el > 0 else 0.0,
                                           "cut": float(1.0 - p_cut.sum() / p_opt.sum()) if p_opt.sum() > 0 else 0.0}
            _optimizers_step(rec, a, opt, losses, per_array[-1]["optimizers"], network=network is not None)
    if optimizers is not None and tot["p_opt"].sum() > 0:
        share_cut = 1.0 - tot["p_cut"].sum() / tot["p_opt"].sum()
        if share_cut > 0.005:
            notes.append(_("The strings of optimizers cut {pct} of the energy at the power they carry: more strings, "
                           "shorter, keep it (SolarEdge's single string guidelines).").format(
                pct=f"{number(100 * share_cut, 1)}%"))

    # inverter and AC side
    pac_nom = inverter.pac_total
    per_inverter = []
    if network is None:
        ac_unclipped, ac = _pvwatts_inverter(tot["p_dc"], pac_nom, inverter.eta)
        frac_ac = losses.ac_wiring / 100.0 * np.clip(ac / pac_nom, 0.0, None)
        p_ac = ac * (1.0 - frac_ac)
    else:
        # Keep the design's nominal rating when nothing is connected; an empty production network does
        # not remove the installed hardware. Conversion below still uses only each connected unit.
        ac_unclipped, ac, p_ac, per_inverter = _network_ac(network, losses, hours)
    p_grid = p_ac * (1.0 - losses.unavailability / 100.0)
    if (ac_unclipped - ac).sum() > 0.005 * ac_unclipped.sum():
        notes.append(_("The inverter clips {pct} of the energy, with this DC/AC ratio.").format(
            pct=f"{number(100 * (ac_unclipped - ac).sum() / ac_unclipped.sum(), 1)}%"))   # the decimal comma (24/10/2026)

    hourly = pd.DataFrame({
        "ghi": ghi, "dhi": dhi, "temp_air": temp_air, "poa": tot["poa"], "poa_eff": tot["poa_eff"],
        "p_dc": tot["p_dc"], "p_ac": p_grid, "e_kwh": p_grid / 1000.0}, index=index)
    energy = float(p_grid.sum() / 1000.0)
    h_poa = float(tot["poa"].sum() / 1000.0)
    p0 = p_stc / 1000.0
    pr = energy / (p0 * h_poa) if h_poa > 0 else float("nan")

    def kwh(x):
        return float(np.sum(x) / 1000.0)

    chain = [ChainStep("ghi", _("Global horizontal irradiation"), "irradiance", kwh(ghi))]
    for key, label, val in (("poa", _("Global incident on the plane"), tot["poa"]),
                            ("far", _("Far shading, horizon"), tot["poa_far"]),
                            ("near", _("Near shading: rows and obstacles"), tot["poa_near"]),
                            ("iam", _("Reflection on the glass (IAM)"), tot["poa_iam"]),
                            ("soiling", _("Soiling"), tot["poa_eff"])):
        chain.append(ChainStep(key, label, "irradiance", kwh(val)))
    connection_limited = any(a.generating_modules != a.modules for a in first.arrays)
    chain.append(ChainStep("nominal", (_("Connected modules' nominal energy at STC efficiency") if connection_limited
                                      else _("Array nominal energy at STC efficiency")), "energy", kwh(tot["p_nom"])))
    for key, label, val in (("irradiance_level", _("Loss for the irradiance level"), tot["p_25"]),
                            ("temperature", _("Loss for the temperature"), tot["p_t"]),
                            ("quality", _("Module quality"), tot["p_q"]),
                            ("lid", _("Light-induced degradation (LID)"), tot["p_lid"]),
                            ("mismatch", _("Mismatch"), tot["p_mm"]),
                            *((("electrical", _("Electrical effect of the shading, by string"), tot["p_el"]),)
                              if any_electrical else ()),
                            *((("optimizers", _("Power optimizers"), tot["p_opt"]),) if opts else ()),
                            *((("string_limit", (_("DC operating limits") if network is not None else
                                                  _("Strings of optimizers beyond their continuous power")),
                                tot["p_cut"]),) if (opts or network is not None)
                               and (tot["p_opt"] - tot["p_cut"]).sum() > 0 else ()),
                            ("dc_wiring", _("DC wiring"), tot["p_dc"]),
                            ("inverter", _("Inverter efficiency"), ac_unclipped),
                            ("clipping", _("Inverter clipping over its nominal power"), ac),
                            ("ac_wiring", _("AC wiring"), p_ac),
                            ("unavailability", _("Unavailability"), p_grid)):
        chain.append(ChainStep(key, label, "energy", kwh(val)))
    last = {}
    for s in chain:
        prev = last.get(s.kind)
        s.change = None if prev in (None, 0) else 100.0 * (s.value / prev - 1.0)
        if s.key == "nominal":
            s.change = None
        last[s.kind] = s.value

    months = index.month
    monthly = pd.DataFrame({
        "ghi": pd.Series(ghi, index=index).groupby(months).sum() / 1000.0,
        "dhi": pd.Series(dhi, index=index).groupby(months).sum() / 1000.0,
        "temp_air": pd.Series(temp_air, index=index).groupby(months).mean(),
        "poa": pd.Series(tot["poa"], index=index).groupby(months).sum() / 1000.0,
        "poa_eff": pd.Series(tot["poa_eff"], index=index).groupby(months).sum() / 1000.0,
        "e_dc": pd.Series(tot["p_dc"], index=index).groupby(months).sum() / 1000.0,
        "e_ac": pd.Series(p_grid, index=index).groupby(months).sum() / 1000.0})
    monthly["pr"] = monthly.e_ac / (p0 * monthly.poa)

    _system_steps(rec, inverter, losses, p_stc, energy, h_poa, pr, separate=network is not None)
    h0 = int(np.argmax(tot["poa"]))
    if network is None:
        unit = {"p_dc": tot["p_dc"], "pac": pac_nom, "eta": inverter.eta, "p_raw": ac_unclipped, "p_clip": ac,
                "p_grid": p_grid, "subject": ""}
    elif per_inverter:
        best = max(per_inverter, key=lambda d: d["p_dc"][h0])
        unit = {"p_dc": best["p_dc"], "pac": best["pac"], "eta": best["eta"], "p_raw": best["p_raw"],
                "p_clip": best["p_clip"], "p_grid": best["p_ac"],
                "subject": _("Inverter {n}: {name}.").format(n=best["number"], name=best["name"])}
    else:
        unit = None
    example = {"hour": h0, "inverter": unit, "energy": energy, "pr": pr, "p_stc": p_stc, "h_poa": h_poa}
    if network is not None:
        rec.add(Step('electrical_network', _("Cell cohorts, bypass diodes and the connected electrical network"),
                     r"V_s(I)=\sum_j V_j(I),\quad I_p(V)=\sum_s I_s(V),\quad P_{MPP}=\max_V V I_p(V)",
                     _("The actual connected modules are recombined by series current and parallel voltage, with "
                       "a global maximum over the sampled curves. Cell-shadow cohorts preserve concentrated and "
                       "distributed shade separately. Tracker voltage/current windows constrain the operating "
                       "point. Each inverter has its own efficiency, clipping and AC wiring loss. The unconnected "
                       "modules contribute zero. Cell diagrams are inferred where absent; reverse circulating "
                       "currents, cell avalanche and hot spots are not calculated."),
                     [], Quantity('', _("Individually converted inverters"), len(per_inverter), '', computed(''), 0),
                     'pvlib single-diode equations; PVsyst Module Layout I/V combination'))
    worked.annotate(rec, first, stages, per_array, example)
    return Simulation(hourly=hourly, monthly=monthly, chain=chain, record=rec, arrays=per_array,
                      p_stc_kw=p0, p_ac_kw=pac_nom / 1000.0, energy_kwh=energy, specific_yield=energy / p0,
                      pr=pr, notes=notes, parts=first, inverters=per_inverter, stages=stages, example=example)


def _move_after(rec: Record, keys: tuple, anchors: tuple) -> None:
    """Put the steps `keys` (those there) right after the first of `anchors` there, in their order."""
    moving = [s for k in keys for s in rec.steps if s.key == k]
    anchor = next((a for a in anchors if rec.find(a) is not None), None)
    if not moving or anchor is None:
        return
    rest = [s for s in rec.steps if s not in moving]
    at = next(i for i, s in enumerate(rest) if s.key == anchor) + 1
    rec.steps[:] = rest[:at] + moving + rest[at:]


IAM_SUM = r"G_{IAM} = G'_{b}\,IAM(\theta) + G'_{d}\,IAM_d + G'_{r}\,IAM_r"
ALBEDO_VANISH_DEG = 20.0           # PVsyst: the far albedo vanishes behind a horizon this high (advanced parameter)


def _albedo_factor(hor: Horizon, tilt: float, surface_azimuth: float) -> float:
    """PVsyst's "albedo factor" of the horizon: the light reflected by the ground in front of the plane is
    reduced linearly with the height of the horizon in that direction and vanishes at ALBEDO_VANISH_DEG
    (PVsyst help, project settings, advanced parameters; study 06, section 3). The reduction is averaged
    over the directions below the horizontal the plane sees, weighted by its view of the ground (cos of the
    angle to the normal times cos of the elevation); a horizontal plane sees no ground and keeps 1."""
    b, g = math.radians(tilt), math.radians(surface_azimuth)
    n = np.array([math.sin(b) * math.sin(g), math.sin(b) * math.cos(g), math.cos(b)])
    az = np.arange(0.5, 360.0, 1.0)
    el = -np.radians(np.arange(0.25, 90.0, 0.5))
    aa, ee = np.meshgrid(np.radians(az), el)
    cos_t = np.cos(ee) * np.sin(aa) * n[0] + np.cos(ee) * np.cos(aa) * n[1] + np.sin(ee) * n[2]
    weight = (np.clip(cos_t, 0.0, None) * np.cos(ee)).sum(axis=0)
    if weight.sum() <= 0:
        return 1.0
    kept = np.clip(1.0 - np.asarray(hor.at(az), dtype=float) / ALBEDO_VANISH_DEG, 0.0, 1.0)
    return float((weight * kept).sum() / weight.sum())


def _estimate_shade() -> str:
    return _("This step is an estimate: Martinez-Moreno's model has no check against PVsyst or measurements here, "
             "and with two modules up a table it is an upper bound of the effect.")


def _array_steps(rec: Record, a: ArraySpec, losses: Losses, lid: float, u_c: float, u_v: float, src_meteo: Source,
                 hor: Horizon | None, dome: float, alb: float, eta_mean: float, *, network=False,
                 ex: dict | None = None, profile_id: str = "it") -> None:
    ex = ex or {}
    designer = Source("input", _("drawn by the designer"))
    default = Source("default", _("default value of the calculation, can be changed in the losses"))
    m = a.module
    head = f"{a.name}: "
    names = {"perez": "Perez 1990", "haydavies": "Hay and Davies 1980", "isotropic": "Liu and Jordan 1963"}
    rec.add(Step(f"{a.key}.poa", head + _("Irradiance on the plane of the modules"),
                 r"G_{inc} = G_{b}\cos\theta + G_{d,cielo}(\beta) + G_{h}\,\rho\,\frac{1-\cos\beta}{2}",
                 _("Direct part on the plane, diffuse sky part by the transposition model, part reflected by the "
                   "ground. Hourly global, direct and diffuse irradiance from the typical year."),
                 [Quantity(r"\beta", _("tilt"), a.tilt, "°", designer, 1),
                  Quantity(r"\alpha", registry.get(profile_id).text("azimuth_label"), a.azimuth, "°", designer, 1),
                  Quantity(r"\rho", _("ground reflectance (albedo)"), losses.albedo, "", default, 2),
                  Quantity("", _("weather"), src_meteo.label, "", src_meteo)],
                 None, registry.get(profile_id).text("transposition_reference").format(model=names.get(losses.transposition, losses.transposition))))
    if hor is not None:
        rec.add(Step(f"{a.key}.far", head + _("Far shading of the horizon"),
                     r"G'_{b} = 0\ \mathrm{if}\ \alpha_s < h_{oriz}(\gamma_s),\quad "
                     r"f_{cielo} = 1 - \frac{\int_{\alpha < h_{oriz}} \cos\theta\,d\Omega}{\int_{cielo} \cos\theta\,d\Omega},"
                     r"\quad f_{alb} = \overline{\max\left(0,\ 1 - \frac{h_{oriz}(\gamma)}{20°}\right)},"
                     r"\quad G_{far} = G'_{b} + G'_{cs} + (G_{d,cielo} - G_{cs})\,f_{cielo} + G_{r}\,f_{alb}",
                     _("When the sun is below the horizon line in its direction, the direct and circumsolar parts are "
                       "lost. Of the rest of the sky, taken as uniform, the plane loses the part hidden by the horizon. "
                       "The light reflected by the ground in front is reduced as PVsyst reduces it: linearly with the "
                       "height of the horizon in each direction the plane sees the ground, to nothing at 20°."),
                     [Quantity("", _("horizon profile"), hor.source.label, "", hor.source),
                      Quantity(r"f_{cielo}", _("share of the diffuse sky still seen"), 100 * dome, "%", computed(""), 1),
                      Quantity(r"f_{alb}", _("share of the light reflected by the ground kept"), 100 * alb, "%",
                               Source("model", _("PVsyst's albedo factor of the horizon, vanishing at 20°")), 1)],
                     None, hor.source.ref))
    marion = Source("model", _("the module's law integrated over the sky and over the ground (Marion 2017)"))
    iam_diffuse = [Quantity(r"IAM_d", _("reflection factor of the diffuse light of the sky"), ex["iam_sky"], "",
                            marion, 3),
                   Quantity(r"IAM_r", _("reflection factor of the light reflected by the ground"), ex["iam_ground"], "",
                            marion, 3)] if "iam_sky" in ex else []
    if m.iam_profile:
        prof = m.iam_profile
        points = "; ".join(f"{number(t, 0 if t == int(t) else 1)}°: {number(v, 2 if round(v, 2) == v else 3)}"
                           for t, v in zip(prof["theta"], prof["iam"], strict=True))
        rec.add(Step(f"{a.key}.iam", head + _("Reflection on the glass"),
                     r"IAM(\theta) = \sum_{i=0}^{3} IAM_{j+i} \prod_{m \neq i} "
                     r"\frac{\theta - \theta_{j+m}}{\theta_{j+i} - \theta_{j+m}},\quad " + IAM_SUM,
                     _("Part of the light is reflected by the glass, more at grazing angles, as the module's own profile "
                       "says. Between its points the profile is joined as PVsyst joins it: a straight line up to the "
                       "first point below 1, then a cubic through the four points around the angle (the formula). The "
                       "diffuse parts use the same profile integrated over the sky and the ground (Marion 2017)."),
                     [Quantity("", _("profile of the module"), points, "", m.source), *iam_diffuse], None,
                     _("PVsyst forum, staff replies in «IAM Profile - only 9 points?» and «IAM change in "
                       "PVsyst versions»; pvlib.iam.marion_integrate")))
    else:
        rec.add(Step(f"{a.key}.iam", head + _("Reflection on the glass"),
                     r"IAM(\theta) = 1 - b_0\left(\frac{1}{\cos\theta} - 1\right),\quad " + IAM_SUM,
                     _("Part of the light is reflected by the glass, more at grazing angles. The diffuse parts use the "
                       "same law integrated over the sky and the ground (Marion 2017)."),
                     [Quantity("b_0", _("ASHRAE coefficient"), losses.iam_b0, "", default, 3), *iam_diffuse], None,
                     _("ASHRAE incidence angle modifier (pvlib.iam.ashrae, pvlib.iam.marion_diffuse)")))
    rec.add(Step(f"{a.key}.soiling", head + _("Soiling"), r"G_{eff} = G_{IAM}\,(1 - s)",
                 _("Dust, pollen, bird droppings on the glass, as a share of the light."),
                 [Quantity("s", _("soiling loss"), losses.soiling, "%", default, 1)], None, ""))
    rec.add(Step(f"{a.key}.temperature", head + _("Temperature of the cells"),
                 r"T_c = T_a + \frac{\alpha\," + ("G_{far}" if hor is not None else "G_{inc}") +
                 r"\,(1 - \eta(T_c))}{U_c + U_v\,v}",
                 _("The heat balance of the module: what the module absorbs and does not turn into electricity "
                   "warms it; the air carries it away, more where the back is open. The efficiency is the module's "
                   "at its working point of the hour (its power over the incident irradiance), not the STC one: a "
                   "first pass at the STC efficiency, then the balance again with the efficiency the model gives, as "
                   "PVsyst iterates it."),
                 [Quantity(r"U_c", _("constant heat loss factor"), u_c, "W/m²K", Source("model", _("PVsyst thermal "
                                                                                                "model, by mounting"))),
                  Quantity(r"U_v", _("wind heat loss factor"), u_v, "W/m²K·s/m", Source("model", _("PVsyst thermal model"))),
                  Quantity(r"\alpha", _("absorption"), 0.9, "", Source("model", _("PVsyst thermal model"))),
                  Quantity(r"\eta_m", _("module efficiency at STC, first pass"), 100 * m.efficiency, "%", m.source, 2),
                  Quantity(r"\bar{\eta}", _("mean efficiency at the working point, hours above 50 W/m²"), 100 * eta_mean,
                           "%", computed(""), 2)],
                 None, _("PVsyst thermal model (pvlib.temperature.pvsyst_cell); PVsyst help, «Array thermal losses»: "
                         "the efficiency at the operating point")))
    sdm = m.sdm()
    estimate = _("The step «loss for the irradiance level» that follows from this model is an estimate: it rests on "
                 "parameters fitted to a few points of the datasheet, not on measurements at low light.")
    if sdm.get("linear"):
        formula, expl = r"P = N\,P_{STC}\,\frac{G_{eff}}{1000}\,[1 + \gamma\,(T_c - 25)]", _(
            "The one-diode model could not be fitted to this datasheet: the power is taken proportional to the "
            "irradiance (the behaviour at low light is not modelled, the step «loss for the irradiance level» is "
            "zero by construction).")
        params = []
        reference = ""
    elif sdm.get("form") == "pvsyst":
        formula = (r"I = I_L - I_0\left[e^{\frac{V + I R_s}{\gamma_d N_s V_t}} - 1\right] - \frac{V + I R_s}{R_{sh}(G)},"
                   r"\quad R_{sh}(G) = R_{sh} + (R_{sh,0} - R_{sh})\,e^{-5.5\,G/G_{ref}}"
                   r",\quad P = N\,P_{mp,25}(G_{eff})\,[1 + \gamma\,(T_c - 25)]")
        if sdm.get("origin") == "pan":
            src = Source("data", _("one-diode parameters of the module's PVsyst file"), m.source.label)
            expl = _("PVsyst's one-diode model with the parameters of the module's PVsyst file: the shunt resistance "
                     "grows at low light as the file says, which sets the behaviour at low irradiance as PVsyst "
                     "computes it; the light and saturation currents follow from Isc and Voc. It gives the power at "
                     "25 °C for the irradiance of the hour; the temperature acts through the datasheet's coefficient "
                     "of the maximum power.")
            low = []
        else:
            src = Source("computed", _("fitted to the datasheet: Isc, Voc and the maximum power at STC, the relative "
                                       "efficiency at 200 W/m²"))
            expl = _("PVsyst's one-diode model fitted to the datasheet: Isc, Voc and the maximum power at STC, and "
                     "the relative efficiency at 200 W/m², which sets the series resistance and the diode factor "
                     "(the shunt resistance is conventional, 1% of the current at the maximum power point). It gives "
                     "the power at 25 °C for the irradiance of the hour; the temperature acts through the "
                     "datasheet's coefficient of the maximum power.") + " " + estimate
            if sdm.get("low_light_from") == "datasheet":
                low_src = Source("data", _("datasheet, relative efficiency at 200 W/m² (IEC 61853-1)"), m.source.ref)
            else:
                low_src = Source("default", _("conventional value of the calculation: the datasheet gives no low-light datum "
                                              "(recent crystalline modules measure 96-99% to IEC 61853-1)"))
            low = [Quantity(r"\eta_{200}/\eta_{STC}", _("relative efficiency at 200 W/m², 25 °C"),
                            sdm["low_light_200"], "%", low_src, 1)]
            if abs(sdm.get("low_light_got", sdm["low_light_200"]) - sdm["low_light_200"]) > 0.05:
                low.append(Quantity("", _("relative efficiency at 200 W/m² the model could reach"),
                                    sdm["low_light_got"], "%", computed(""), 1))
        params = low + [Quantity("I_L", _("light current"), sdm["I_L_ref"], "A", src, 3),
                        Quantity("I_0", _("saturation current"), f"{sdm['I_o_ref']:.3e} A", "", src),
                        Quantity("R_s", _("series resistance"), sdm["R_s"], "Ω", src, 3),
                        Quantity("R_{sh}", _("shunt resistance at STC"), sdm["R_sh_ref"], "Ω", src, 1),
                        Quantity("R_{sh,0}", _("shunt resistance at zero irradiance"), sdm["R_sh_0"], "Ω", src, 1),
                        Quantity(r"\gamma_d", _("diode factor"), sdm["gamma_ref"], "", src, 3)]
        reference = _("Mermoud and Lejeune, 25th EU PVSEC (2010), PVsyst's one-diode model "
                      "(pvlib.pvsystem.calcparams_pvsyst)")
    else:
        formula = (r"I = I_L - I_0\left[e^{\frac{V + I R_s}{a}} - 1\right] - \frac{V + I R_s}{R_{sh}}"
                   r",\quad P = N\,P_{mp,25}(G_{eff})\,[1 + \gamma\,(T_c - 25)]")
        expl = _("Single-diode model of De Soto with the five parameters the CEC list gives for this module (fitted by "
                 "NREL's SAM to the datasheet): it gives the power at 25 °C for the irradiance of the hour. The "
                 "temperature acts through the datasheet's coefficient of the maximum power.") + " " + estimate
        fit = Source("data", _("CEC list of the module (NREL SAM library)"), m.source.ref)
        params = [Quantity("I_L", _("light current"), sdm["I_L_ref"], "A", fit, 3),
                  Quantity("I_0", _("saturation current"), f"{sdm['I_o_ref']:.3e} A", "", fit),
                  Quantity("R_s", _("series resistance"), sdm["R_s"], "Ω", fit, 3),
                  Quantity("R_{sh}", _("shunt resistance"), sdm["R_sh_ref"], "Ω", fit, 1),
                  Quantity("a", _("modified ideality factor"), sdm["a_ref"], "V", fit, 3)]
        reference = _("De Soto, Klein, Beckman, Solar Energy 80 (2006) 78-88 (pvlib.pvsystem.calcparams_desoto)")
    if network:
        formula = r"P_{ref}=\sum_j \max_V\{V I_j(V,G_{mean,j},T_c)\}"
        expl = _("The ledger reference sums each connected module's uniform-irradiance maximum power at its "
                 "mean irradiance and the hour's cell temperature. The one-diode parameters vary with irradiance "
                 "and temperature; no additional gamma power correction is applied. The electrical-network step "
                 "then applies the actual cell irradiance distribution and shared operating points. Missing diode "
                 "parameters use an explicitly reported three-point datasheet curve. Per-array network losses "
                 "are allocated in proportion to independent module power; the plant total is the circuit result.")
    rec.add(Step(f"{a.key}.module", head + _("Power of the modules"), formula, expl,
                 [Quantity("N", _("connected modules") if a.connected is not None else _("modules"),
                           a.generating_modules, "", designer, 0),
                  Quantity(r"P_{STC}", _("maximum power at STC"), m.pmax, "W", m.source, 1),
                  Quantity(r"\gamma", _("temperature coefficient of the maximum power"), m.gamma_pmax, "%/K", m.source, 3),
                  Quantity("N_s", _("cells in series"), m.cells_in_series, "", computed(_("from the Voc and the count of "
                                                                                          "the datasheet")), 0),
                  *params], Quantity(r"P_{STC,campo}", _("array power at STC"), a.p_connected / 1000.0, "kWp", computed(""), 2),
                 reference))
    lid_src = (Source("input", _("set by the designer")) if losses.lid is not None else
               (Source("data", _("first-year degradation of the datasheet"), m.source.ref) if m.first_year_loss is not None
                else default))
    rec.add(Step(f"{a.key}.array", head + _("Losses of the array"),
                 r"P_{DC} = P\,(1-q)(1-LID)(1-m) - r\,P_{STC}\left(\frac{I_{mp}}{I_{mp,STC}}\right)^2",
                 _("Module quality, light-induced degradation, mismatch between modules; the DC wiring loss is ohmic, "
                   "R I²: given as a share of the STC power at STC, it is scaled hour by hour with the square of the "
                   "array's current (the current at the maximum power point of the module model, with the temperature "
                   "coefficient of Isc, reduced as the power is by the losses before the wiring), as PVsyst computes "
                   "it; scaled with the power instead, it came out 0.2-0.3 points too small (study 18)."),
                 [Quantity("q", _("module quality"), losses.quality, "%", default, 1),
                  Quantity("LID", _("light-induced degradation"), lid, "%", lid_src, 1),
                  Quantity("m", _("mismatch"), losses.mismatch, "%", default, 1),
                  Quantity("r", _("DC wiring loss at STC"), losses.dc_wiring, "%", default, 1)], None,
                 _("PVsyst help, «Array ohmic wiring loss»: loss fraction at STC, R I² in the simulation")))
    if network:
        rec.find(f'{a.key}.array').formula = (r"P_{mm} = P\,(1-q)(1-LID)(1-m),\quad P_{DC} = P_{MPP} - "
                                              r"r\,P_{STC}\left(\frac{I_{mp}}{I_{mp,STC}}\right)^2")
        rec.find(f'{a.key}.array').explanation = _(
            "Quality, LID and residual module mismatch scale the module currents. One module per optimizer "
            "removes the residual mismatch allowance. DC wiring is estimated from the actual string operating "
            "current squared, referred to its module STC current; fixed-voltage optimizer strings use power "
            "squared relative to their connected STC power. Cable lengths and resistances are not available.")


def _electrical_quantities(losses: Losses) -> list[Quantity]:
    """The fraction of the electrical effect applied, with its default explained."""
    return [Quantity("f_{el}", _("share of the electrical effect applied"), losses.electrical_fraction, "%",
                     Source("default", _("default value of the calculation: the whole effect of Martinez-Moreno's model, an upper "
                                         "bound (two modules up a table, the strings along the rows); PVsyst's "
                                         "«fraction for electrical effect» is the designer's choice, 100% or less "
                                         "(50% in some public reports)")), 0)]


def _rows_step(rec: Record, a: ArraySpec, loss: float, sky_mask: float, ground_lost: float, losses: Losses, example: dict) -> None:
    geometry = Source("computed", _("from the layout of the sub-field"))
    if a.panels is not None:
        rec.add(Step(f"{a.key}.rows", a.name + ": " + _("Shading from installed modules"),
                     r"f_s = A_{shadow}/A_{PV},\quad G'_{b} = G_b(1-f_s)",
                     _("The projected union of all installed module faces shades the direct and circumsolar light. "
                       "The isotropic sky is integrated over the visible directions."),
                     [Quantity(r"\Delta_d", _("Hidden share of the diffuse sky"), 100 * sky_mask, "%", geometry, 2),
                      Quantity(r"H_r", _("Irradiation reflected by visible surfaces"), example["reflected_year"],
                               "kWh/m²", Source("model", _("One diffuse reflection. Terrain, roofs and obstructions "
                               "use the project albedo. Module faces are opaque and absorb incident light.")), 2),
                      Quantity(r"\Delta H_r", _("Change from unobstructed ground reflection"), example["reflection_change"],
                               "kWh/m²", geometry, 2)],
                     Quantity(r"\Delta H", _("irradiance lost to the rows over the year"),
                              100 * loss, "%", computed(""), 2), ""))
        return
    tail = (_("This is the linear loss; the electrical effect of the shade comes in the energy part.")
            if losses.electrical_shading else
            _("This is the linear loss, and the only one: the electrical effect of the shade is switched off in the "
              "losses (PVsyst's «linear shadings»)."))
    rec.add(Step(f"{a.key}.rows", a.name + ": " + _("Shading between the rows"),
                 r"f_s = f(\theta_z,\ \gamma_s,\ \beta,\ w,\ p)\cdot\frac{n-1}{n},\quad "
                 r"G'_{b} = G_b\,(1 - f_s),\quad G'_{d} = G_d\,(1 - \Delta_d),\quad G'_{r} = G_r\,(1 - \Delta_r)",
                 _("Each row but the first is shaded by the one in front when the sun is low: the shaded share of the "
                   "row's height, hour by hour, takes the direct light. The row in front also hides part of the sky, "
                   "as the row's view factor of the sky says, and most of the ground, whose light between the rows "
                   "is partly in their shade.") + " " + tail,
                 [Quantity("n", _("rows"), a.rows, "", geometry, 0),
                  Quantity("p", _("row pitch"), a.pitch, "m", geometry, 2),
                  Quantity("w", _("height of a row along its slope"), a.slant, "m", geometry, 2),
                  Quantity(r"GCR", _("ground cover ratio"), a.slant / a.pitch, "", computed(""), 2),
                  Quantity(r"\Delta_d", _("share of the sky hidden by the row in front"), 100 * sky_mask, "%",
                           Source("model", _("view factors of infinite rows, Marion et al. 2017")), 1),
                  Quantity(r"\Delta_r", _("share of the light reflected by the ground lost over the year"),
                           100 * ground_lost, "%", Source("model", "Mikofski et al. 2019"), 1)],
                 Quantity(r"\bar{f_s}", _("irradiance lost to the rows over the year"), 100 * loss, "%", computed(""), 2),
                 _("Anderson and Jensen 2024 (pvlib.shading.shaded_fraction1d); Marion et al. 2017 "
                   "(pvlib.bifacial.utils.vf_row_sky_2d_integ); Mikofski et al. 2019 "
                   "(pvlib.bifacial.infinite_sheds)")))


def _rows_electrical_step(rec: Record, a: ArraySpec, layout: tuple[int, int], loss: float, losses: Losses) -> None:
    geometry = Source("computed", _("from the layout of the sub-field"))
    rec.add(Step(f"{a.key}.rows_electrical", a.name + ": " + _("Electrical effect of the shading between the rows"),
                 r"(1 - F_{ES}) = (1 - f_s)\left(1 - f_{el}\,\frac{N_{SB}}{N_{TB}}\right)",
                 _("The row in front shades the next from below, the lowest module of a table first. With the strings "
                   "along the rows, all the modules of a string are shaded alike: an upright module touched has all "
                   "its strips of cells touched (with half cells, the lower half first), one lying down has its "
                   "strips touched from the lowest. The direct light of the shaded rows is cut again by the share of "
                   "blocks touched, as Martinez-Moreno's model puts it, for the share f_el of the effect chosen in "
                   "the losses.") + " " + _estimate_shade(),
                 [Quantity("", _("modules"), _("upright") if a.upright else _("lying down"), "", geometry),
                  Quantity("", _("modules across a table"), a.stack, "", geometry, 0),
                  Quantity(r"n_b", _("blocks of a module"), layout[0] * layout[1], "", computed(""), 0),
                  *_electrical_quantities(losses)],
                 Quantity(r"\Delta E", _("energy lost to the electrical effect of the rows over the year"), 100 * loss,
                          "%", computed(""), 2),
                 _("Martinez-Moreno, Munoz, Lorenzo, Solar Energy Materials and Solar Cells 94 (2010) 2298-2303, "
                   "eq. 6 (pvlib.shading.direct_martinez)")))


def _obstacles_step(rec: Record, a: ArraySpec, near: nearshade.Shading, loss: float, panel_sky_mask: float) -> None:
    scene = Source("computed", _("from the scene as drawn: obstacles with their height, modules laid"))
    names = near.obstacles
    shown = ", ".join(names[:8]) + (_(" and {n} more").format(n=len(names) - 8) if len(names) > 8 else "")
    rec.add(Step(f"{a.key}.obstacles", a.name + ": " + _("Shading of the obstacles"),
                 r"f_o(\gamma_s,\ \alpha_s) = \frac{A_{ombra}}{A_{moduli}},\quad G'_{b} = G_b\,(1 - f_o),\quad "
                 r"G'_{d} = G_d\,f_{cielo,o}",
                 _("The obstacles of the scene (exclusions with a height, parapets, the other buildings) cast their "
                   "shadows along the sun's rays on the plane of the modules, row by row. The shaded share of the "
                   "modules' area is computed for the sun's positions every 5° of azimuth and 4° of elevation along "
                   "its path, then read hour by hour; the diffuse light loses the share of the sky the obstacles hide, "
                   "weighted as for the horizon (every 10° and 8°). This step records the irradiance loss. "
                   "The connected electrical network separately evaluates cell irradiance, bypass sections "
                   "and the common string/MPPT operating point."),
                 [Quantity("", _("obstacles"), shown, "", scene),
                  Quantity(r"f_{cielo,o}", _("share of the diffuse sky still seen"), 100 * (near.sky / (1 - panel_sky_mask) if near.panels is not None and panel_sky_mask < 1 else near.sky),
                           "%", computed(""), 1)],
                 Quantity(r"\bar{f_o}", _("irradiance lost to the obstacles over the year"), 100 * loss, "%",
                          computed(""), 2),
                 _("Table of shading factors on the sun's positions, as PVsyst's near shadings; geometry: shadows of "
                   "convex solids cast on the plane of the modules")))


def _string_cuts(per_array: list, stage: list, optimizers: Optimizers | None, hours: int) -> dict:
    """What each array loses, hour by hour, to the strings of optimizers that would carry more than their continuous
    power (their optimizers' output current at the inverter's fixed voltage, SolarEdge's «potenza troncata»): a
    string's power is its modules' share of each array's power after the optimizers, the cut shared back in
    proportion. The module-by-module shade is not followed here: each module is its array's mean."""
    out: dict = {}
    if optimizers is None or not optimizers.strings:
        return out
    each = {ap.a.key: st["p_opt"] / max(1, ap.a.generating_modules) for ap, st in zip(per_array, stage, strict=True)}
    for counts, p_max in optimizers.strings:
        parts = {k: n * each[k] for k, n in counts.items() if k in each and n > 0}
        if not parts or not p_max:
            continue
        total = sum(parts.values())
        over = np.clip(total - float(p_max), 0.0, None)
        if not over.any():
            continue
        for k, part in parts.items():
            out[k] = out.get(k, np.zeros(hours)) + over * np.divide(part, total, out=np.zeros(hours), where=total > 0)
    return out


def _optimizers_step(rec: Record, a: ArraySpec, opt: ArrayOptimizers, losses: Losses, got: dict, *, network=False) -> None:
    rec.add(Step(f"{a.key}.optimizers", a.name + ": " + _("Power optimizers"),
                 r"m' = m\,(1 - s_1),\quad P_{opt} = P_{el}\,[1 - s\,(1 - \eta_{opt})],\quad "
                 r"P_{string} \leq I_{out,max}\,U_{string},\quad I_{DC} = P / U_{string}",
                 _("Each optimizer follows the maximum power point of its module, so the modules alone on one no "
                   "longer drag one another: the mismatch between modules is not applied to them (two modules on one "
                   "optimizer keep it). The electrical effect of a shadow is counted optimizer by optimizer, each "
                   "with its modules as a string of its own. The optimizer converts with its weighted efficiency; "
                   "the inverter holds the string at its fixed voltage, so the string's current goes with its power "
                   "(the DC wiring loss with the square of the power) and a string carries at most its optimizers' "
                   "output current at that voltage: what is above is cut. A string's power hour by hour is its "
                   "modules' share of the array's power."),
                 [Quantity("s", _("modules on optimizers"), 100 * opt.share, "%", computed(_("from the strings")), 0),
                  Quantity("s_1", _("modules alone on an optimizer"), 100 * opt.single, "%",
                           computed(_("from the strings")), 0),
                  Quantity(r"\eta_{opt}", _("weighted efficiency of the optimizer"), 100 * opt.eta, "%", opt.source, 1),
                  Quantity(r"U_{string}", _("inverter's fixed string voltage"), opt.v_string, "V",
                           Source("data", _("the inverter's datasheet and SolarEdge's tables"))),
                  Quantity("m'", _("mismatch applied"), got["mismatch"], "%", computed(""), 2)],
                 Quantity(r"\Delta E", _("energy lost to the optimizers and to the strings' limit over the year"),
                          100 * (1.0 - (1.0 - got["loss"]) * (1.0 - got["cut"])), "%", computed(""), 2),
                 _("{datasheet}, p. 1-2 (module-level MPPT, weighted efficiency); SolarEdge, Single String Design "
                   "Guidelines v1.1, p. 4 (the power cut)").format(datasheet=opt.source.ref or opt.source.label)))
    if not opt.v_string:
        # optimizers on an inverter with MPPT (R456): no fixed voltage, the inverter's MPPT chooses it
        step = rec.find(f'{a.key}.optimizers')
        step.formula = (r"U_j = \min\left(\eta\,P_j(I)/I,\ U_{out,max}\right),\quad I \geq I_{in,j},\quad "
                        r"U_{MPPT,min} \leq \sum_j U_j \leq U_{MPPT,max},\quad I \leq I_{out,max}")
        step.inputs = [q for q in step.inputs if q.symbol != r"U_{string}"]
        step.explanation = _(
            "Each optimizer follows the maximum power point of its module (or of its two modules) within its input's "
            "voltage and current, and gives that power times its weighted efficiency at the string's one current: it "
            "only lowers the voltage, so its output current is at least the module's. The inverter's MPPT chooses "
            "the string's voltage within its window: with every optimizer at its maximum power the program takes the "
            "highest voltage that keeps it, the least current; where the window or the currents do not allow it, "
            "the modules whose current the string cannot reach move above their maximum power point, solved exactly. "
            "On a long string the optimizers hold the voltage within the inverter's. The DC wiring loss goes with the "
            "square of the string's current. Optimizers on some modules of a string only are not represented: the "
            "whole string has them.")
        step.reference = _("{datasheet} (module-level MPPT, weighted efficiency, output voltage and current); Huawei, "
                           "optimizer guides DE 10/11/2025 p. 9 and FR 15/07/2026 p. 8 (long strings)").format(
            datasheet=opt.source.ref or opt.source.label)
        return
    if network:
        step = rec.find(f'{a.key}.optimizers')
        step.formula = r"\sum_j \min(P_j/I,V_{out,max,j})\geq U_{string},\quad I\leq I_{out,max}"
        step.explanation = _(
            "Each actual optimizer group shares its own operating point, with series or parallel input topology "
            "and documented input voltage/current limits. Its efficiency is fixed at the catalogue value. The "
            "string must reach the inverter's fixed voltage using each optimizer's available power and maximum "
            "output voltage at one common current. Output current and continuous string power are enforced. "
            "Rated module input power is a compatibility rating, not an assumed instantaneous clipping limit. "
            "Missing limits are listed in the notes; optional branch cables and firmware are not inferred.")


def _electrical_step(rec: Record, a: ArraySpec, near: nearshade.Shading, n_strings: int, loss: float,
                     losses: Losses, optimized: bool = False) -> None:
    rec.add(Step(f"{a.key}.electrical", a.name + ": " + _("Electrical effect of the shading"),
                 r"(1 - F_{ES}) = (1 - F_{GS})\left(1 - f_{el}\,\frac{N_{SB}}{N_{TB} + 1}\right),\quad "
                 r"N_{TB} = n_b\,N_s",
                 _("The modules of a string carry one current: the shadow costs more than its area. For each string "
                   "the direct light is cut by its shaded share and again by the share of its blocks (the cells "
                   "behind one bypass diode) the shadow touches, N_SB, counted on each module for every position "
                   "of the sun. A module has three strips of cells along its long side, one per diode, split in two "
                   "halves when its cells are half cells: upright and shaded from below, all its blocks are "
                   "touched, or the lower three of six. What goes beyond the linear shade already counted is taken "
                   "from the direct part of the power, for the share f_el of the effect chosen in the losses; the "
                   "diffuse light is taken as even, without electrical effect.") + " " + (
                     _("With power optimizers each optimizer's modules are a string of their own: the shadow costs "
                       "only the modules it touches.") + " " if optimized else "") + _estimate_shade(),
                 [Quantity(r"n_b", _("blocks of a module"), near.per_module, "",
                           Source("data", _("bypass diodes and half cells of the module's PVsyst file")) if a.module.diodes
                           else Source("model", _("three bypass diodes, in two halves for half cells (from the module's "
                                                  "cells)")), 0),
                  Quantity("", _("optimizers") if optimized else _("strings"), n_strings, "", computed(""), 0),
                  *_electrical_quantities(losses)],
                 Quantity(r"\Delta E", _("energy lost to the electrical effect over the year"), 100 * loss, "%",
                          computed(""), 2),
                 _("Martinez-Moreno, Munoz, Lorenzo, Solar Energy Materials and Solar Cells 94 (2010) 2298-2303, "
                   "eq. 6 (pvlib.shading.direct_martinez)")))


def _system_steps(rec: Record, inv: InverterSpec, losses: Losses, p_stc: float, energy: float, h_poa: float,
                  pr: float, separate: bool = False) -> None:
    default = Source("default", _("default value of the calculation, can be changed in the losses"))
    rec.add(Step("inverter", _("Inverter"),
                 r"\eta = \frac{\eta_{nom}}{0.9637}\left(-0.0162\,\zeta - \frac{0.0059}{\zeta} + 0.9858\right),"
                 r"\quad P_{AC} = \min(\eta\,P_{DC},\ P_{AC,nom})",
                 (_("The PVWatts efficiency curve and nominal AC clipping are applied separately to each connected "
                    "inverter, then summed; spare capacity on another inverter cannot absorb its clipping.") if separate else
                  _("The efficiency curve of PVWatts scaled to the weighted efficiency of the inverter; above its "
                    "nominal AC power the inverter clips.")),
                 [Quantity(r"P_{AC,nom}", _("nominal AC power, all inverters"), inv.pac_total / 1000.0, "kW", inv.source, 2),
                  Quantity(r"\eta_{nom}", _("weighted efficiency"), 100 * inv.eta, "%", inv.source, 1),
                  Quantity(r"P_{STC}/P_{AC,nom}", _("DC/AC ratio"), p_stc / inv.pac_total, "", computed(""), 2)],
                 None, _("Dobos, PVWatts Version 5 Manual, NREL/TP-6A20-62641, 2014 (pvlib.inverter.pvwatts)")))
    rec.add(Step("ac", _("AC side"), r"E_{AC} = \sum_h P_{AC}\left(1 - r_{AC}\frac{P_{AC}}{P_{AC,nom}}\right)(1-u)\,\Delta t",
                 _("AC wiring loss: ohmic, so it grows with the square of the current, that is of the power at the "
                   "grid's voltage; given at the nominal AC power of the inverters, it is r_AC (P/P_nom)² of P_nom each "
                   "hour (PVsyst refers its AC loss fraction to the array's STC power instead: with DC/AC above 1 "
                   "the same percentage means a larger loss here). Then the hours the system is out of service."),
                 [Quantity(r"r_{AC}", _("AC wiring loss at nominal power"), losses.ac_wiring, "%", default, 1),
                  Quantity("u", _("unavailability"), losses.unavailability, "%", default, 1)],
                 Quantity(r"E_{AC}", _("energy produced in a typical year"), energy, "kWh", computed(""), 0), ""))
    rec.add(Step("pr", _("Performance ratio"), r"PR = \frac{E_{AC} / P_0}{H_i / G_{ref}}",
                 _("The final yield over the reference yield: the energy produced per kWp over the hours of sun at "
                   "1 kW/m² on the plane of the modules."),
                 [Quantity(r"E_{AC}", _("energy produced"), energy, "kWh", computed(""), 0),
                  Quantity(r"P_0", _("power at STC"), p_stc / 1000.0, "kWp", computed(""), 2),
                  Quantity(r"H_i", _("irradiation on the plane (weighted on the arrays' power)"), h_poa, "kWh/m²",
                           computed(""), 1),
                  Quantity(r"G_{ref}", _("reference irradiance"), 1, "kW/m²", Source("norm", "IEC 61724-1:2021"), 0)],
                 Quantity("PR", _("performance ratio"), 100 * pr, "%", computed(""), 1),
                 _("IEC 61724-1:2021, performance ratio (the standard is not in the local archive)")))


def __getattr__(name):
    if name == "TIMEZONE":
        return registry.get("it").calendar().default_timezone
    raise AttributeError(name)
