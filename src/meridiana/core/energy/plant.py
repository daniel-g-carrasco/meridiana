"""The plant (task 16d; study 16, D.5-D.7): the inverters as units with their inputs (MPPT), the strings on the
modules laid and on the inputs, and the checks of every string, input and inverter, made again at each change in a
few milliseconds. No Qt here: the window draws and edits what `build` gives, the energy job lays the same strings
on the modules for the electrical effect of the shade.

- The strings are the designer's (energy["strings"]["runs"]): each module by its id, "sub-field/row:slot" with the
  row's id (task 16c: it stays while the row does, moved or exploded); a key no longer laid is said lost, with its
  string. Nothing makes or changes them by itself (R114, R118, Daniel 25/10/2026): an inverter, a module or a
  sub-field added or changed leaves the modules it brings in no string, and the checks say so.
- Meridiana proposes them only when asked (`propose`, «Propose the strings», once): the modules of each array (one
  sub-field, one orientation) in strings by the strategy chosen, the strings of an array spread over the inputs as
  PVsyst spreads them (identical strings on an input; 10 strings on 3 MPPT, 3 + 3 + 4); a sub-field whose params
  name an inverter, or an inverter and an input, goes there. «Complete» proposes only the modules in no string,
  around the designer's strings.
- A project of before format 14 kept the proposal live (energy["strings"]["auto"], the default then): `build` still
  proposes for it, and the window writes that proposal down as the designer's strings at the first layout, so that
  nothing changes under him (format 14 says «auto» only for those).
- The checks: stringing.plan for each input with its strings (CEI 64-8/7, as stringing.py cites it), the MPP voltage
  at the hottest cell of the typical year once it is computed, before it at PVsyst's design conditions (60, 20 and
  -10 °C: Daniel's choice of 23/10/2026, a program's choice, not a standard); for each inverter the DC/AC ratio, the
  loss for overload once the year is there and the inputs loaded alike; the modules in no string, by inverter.

An inverter at a fixed string voltage (SolarEdge, task 22) has power optimizers on its modules: its inputs are its
Synergy units (one for the others), its strings are of optimizers, of any length within SolarEdge's range and of
different lengths or orientations side by side; Meridiana proposes them balanced and as few as SolarEdge's limits of
power allow, and checks them by SolarEdge's tables (energy/optimizers.py) instead of the voltages.

The year is computed on all the inverters together (system.combined): an inverter for each input in the simulation
is task 18d, step 3."""

from __future__ import annotations

import dataclasses
import threading
import copy
import itertools
import math
from collections import defaultdict
from dataclasses import dataclass, field

from meridiana.core.model import settings as schema
from meridiana.core.rules import registry
from meridiana.i18n import _, ngettext, number
from . import faces, optimizer_strings, optimizers, stringing, system
from .components import InverterSpec, ModuleSpec
from .pedigree import Source

DESIGN_HOT = 60.0               # °C of the cell: the lowest MPP voltage (PVsyst's design conditions)
DESIGN_WARM = 20.0              # °C of the cell: the highest MPP voltage within the window
DESIGN_COLD = schema.DESIGN_COLD     # °C: the open-circuit voltage, when the designer gave no lowest temperature


def strategy_names() -> dict:
    """The strategies of the proposal (settings.STRATEGIES), as the window names them (PVsyst's «Auto
    Attribution»)."""
    return {"serpentine": _("Back and forth along the rows"), "rows": _("One row per string"),
            "u": _("U on two rows"), "row_per_mppt": _("One row per MPPT")}


def state_names() -> dict:
    """The traffic light of a string, a word for each colour (never the colour alone)."""
    return {"ok": _("correct"), "check": _("to be checked"), "fail": _("out of the window or without input")}


# Warnings that state a condition of the order, not a fault of the string: the S1400 is valid only on an inverter
# variant without integrated DC fuses (DS-000205-EU p. 2, note 4). A proposal may use it; the string stays yellow
# so that the condition is read, and the sizing says it.
CONDITIONS = frozenset({"opt_fuses", "mlpe_energy", "mlpe_rules",   # warnings that leave a proposal valid (R456)
                        "full_power_low", "full_power_high", faces.KEY})
PARTIAL = "optimized"           # energy["strings"][PARTIAL]: "sf/key" of the modules with an optimizer when only some
                                # have one (R456, answer 6); written only when it has some: optional, no new format
ACROSS = "across_faces"         # energy["strings"][ACROSS]: the designer lets the proposal go over faces without
                                # optimizers (R433); written only when true


def acceptable(s) -> bool:
    """Whether a string may be part of an automatic proposal: every check passed, or only CONDITIONS warned."""
    if s.state == "ok":
        return True
    if s.state != "check" or s.lost or s.plan is None:
        return False
    checks = s.plan.checks
    warns = [c for c in checks if c.level == "warn"]
    return (bool(warns) and all(c.key in CONDITIONS for c in warns)
            and not any(c.level == "fail" or not c.ok for c in checks))


def blocks_proposal(check) -> bool:
    """A manual loss warning or an unverified optimizer cannot justify an automatic proposal."""
    return check.level == "fail" or (check.level == "warn" and (
        check.key == "imp_total" or (check.key == "mlpe_rules" and not check.ok)))


def proposal_error(out) -> str:
    """The first electrical rejection, shared by the search, sizing and the window."""
    for run in out.strings:
        if not acceptable(run):
            # For an incomplete datasheet, name the first missing rating. The checklist
            # retains every detail, including how to supply the missing information.
            why = run.why
            if run.state == "check" and run.plan and not run.lost:
                why = next((c.label for c in run.plan.checks if c.level == "warn" and "_missing" in c.key), why)
            return f"{_('string')} {run.label}: {why}"
    return next((f"{c.label}: {c.detail}" for checks in out.checks.values()
                 for c in checks if blocks_proposal(c)), "")


def unused(out, offset=0):
    return [k for k, ratio in unit_ratios(out).items() if k > offset and not ratio]


def conditions_of(strings: list) -> list[str]:
    """The CONDITIONS the strings carry, each said once, with its source."""
    out = []
    for s in strings:
        for c in (s.plan.checks if s.plan is not None else []):
            if c.key in CONDITIONS and c.level == "warn":
                text = f"{c.label}: {c.detail} ({c.source})" if c.source else f"{c.label}: {c.detail}"
                if text not in out:
                    out.append(text)
    return out


@dataclass
class Unit:
    """One inverter of the plant: its number over the whole plant (from 1), the entry of energy["inverters"] it
    comes from (-1: sized by itself), its model as one unit, the name the designer gave or the model's; for an inverter
    at a fixed string voltage (SolarEdge) what it is for the optimizers' rules and the optimizers on its modules
    (chosen, or proposed by Meridiana; None when none fits the module)."""
    number: int
    entry: int
    spec: InverterSpec
    name: str
    fixed: optimizers.FixedVoltage | None = None
    choice: optimizers.Choice | None = None
    mlpe: optimizer_strings.Setup | None = None      # optimizers on an inverter with MPPT (Huawei, Tigo, Sungrow: R456)
    partial: tuple | None = None                     # R456: the modules with an optimizer, when only some have one

    @property
    def optimized(self) -> bool:
        return self.fixed is not None

    @property
    def inputs(self) -> int:
        """Its inputs: the MPPT, or the Synergy units of an inverter at a fixed string voltage (one for the others)."""
        if self.fixed is not None:
            return max(1, self.fixed.units)
        return max(1, int(self.spec.mppt_count or 1))

    @property
    def checkable(self) -> bool:
        """With an MPPT window to check the strings against (a record of the catalogue), or with optimizers whose
        rules SolarEdge's tables give for this inverter."""
        if self.fixed is not None:
            return self.choice is not None and self.choice.rules is not None
        return bool(self.spec.vmppt_min and self.spec.vmppt_max)


@dataclass
class Group:
    """The modules of one sub-field with one orientation (system.arrays_of's arrays, with the same keys), the
    module they are, and where the sub-field sends its strings: (unit, input), 0 for «automatic»."""
    key: str
    sfid: str
    name: str
    module: ModuleSpec
    placed: list
    target: tuple = (0, 0)


@dataclass
class String:
    """A string on the modules: the inverter (unit from 1) and the input (from 1) it goes to, 0 when none; its
    modules as (sub-field id, module key, (x, y)) in the order it runs; its place on its input (from 1); its state
    for the plan's traffic light: "ok" (green, every check passed), "check" (yellow: connected, to be checked or
    with a warning), "fail" (red: out of the window, a current too high, or no input); why, in words."""
    inverter: int
    mppt: int
    modules: list
    index: int = 0
    state: str = "check"
    why: str = ""
    lost: list = field(default_factory=list)            # module keys of the designer's string no longer laid
    run: int = -1                                       # its place in energy["strings"]["runs"] (by hand)
    plan: object = None                                 # stringing.StringPlan its state comes from
    optimizer_group_sizes: list = field(default_factory=list)
    optimized: tuple | None = None                      # R456: its modules on an optimizer, when only some have one

    @property
    def label(self) -> str:
        """As Sunny Design and the report name it: inverter.input.string."""
        if not (self.inverter and self.mppt):
            return f"?.{self.index or 0}"
        return f"{self.inverter}.{self.mppt}.{self.index}"

    @property
    def keys(self) -> list[str]:
        return [f"{sf}/{key}" for sf, key, _c in self.modules]


@dataclass
class Input:
    """An input (MPPT) of a unit: the strings on it, how many it takes (by the short-circuit current), the modules
    in series it takes, the plan of its checks."""
    unit: int
    mppt: int
    strings: list = field(default_factory=list)          # indices into Plant.strings
    allowed: int = 0
    series: tuple = (0, 0)
    plan: stringing.StringPlan | None = None
    level: str = "ok"                                    # the worst of its checks: "ok", "warn", "fail"
    power_w: float = 0.0                                 # its DC power at STC
    why: str = ""                                        # why its parallel strings are not uniform

    @property
    def used(self) -> bool:
        return bool(self.strings)


@dataclass
class Plant:
    units: list = field(default_factory=list)           # Unit
    strings: list = field(default_factory=list)         # String
    inputs: dict = field(default_factory=dict)          # (unit, mppt) -> Input
    left: list = field(default_factory=list)            # modules in no string, as String.modules
    left_by_unit: dict = field(default_factory=dict)    # unit (0: none) -> how many modules in no string
    checks: dict = field(default_factory=dict)          # unit -> [stringing.Check] of the inverter
    notes: list = field(default_factory=list)           # what keeps the strings from being proposed or checked
    corrections: list = field(default_factory=list)     # smallest module-count or input correction for what is left
    auto: bool = False                                  # a proposal of before format 14, to be written down
    strategy: str = schema.Strings.strategy
    year: bool = False                                  # the conditions of the typical year, or PVsyst's design ones
    t_cell_max: float | None = DESIGN_HOT
    t_cell_cold: float | None = DESIGN_WARM
    t_min: float | None = DESIGN_COLD
    p_stc_w: float = 0.0
    lost: list = field(default_factory=list)            # (label, [keys]) of the designer's strings, modules gone
    clipping: dict = field(default_factory=dict)        # unit -> % of the year's energy cut by the inverter (R62)
    search_complete: bool = True
    search_reason: str = ""
    search_nodes: int = 0
    entries: list | None = None                        # None preserves hardware; a list explicitly replaces it
    shortest: int = 0                                  # proposal on chosen modules: the fewest in series that make a
                                                       # string on these inverters; 0 when it cannot be said (R300)
    exposure: dict | None = None                       # the year's planes for the estimate of faces.py (R433)
    crossings: list = field(default_factory=list)      # faces.Crossing of the strings over more than one face

    @property
    def temperatures(self):
        return self.t_min, self.t_cell_cold, self.t_cell_max

    def string_of(self, sfid: str, key: str) -> int:
        """The index of the string a module is in, -1 when in none."""
        for i, s in enumerate(self.strings):
            if any(sf == sfid and k == key for sf, k, _c in s.modules):
                return i
        return -1

    def unit(self, number: int) -> Unit | None:
        return self.units[number - 1] if 0 < number <= len(self.units) else None

    @property
    def optimized(self) -> bool:
        """Whether an inverter of the plant has power optimizers (SolarEdge)."""
        return any(u.optimized for u in self.units)


# the modules of a project, as groups

_MODULES: dict = {}
_LOCK = threading.Lock()


def _module(rec: dict) -> ModuleSpec:
    """The module of a record, kept: its single-diode model is fitted once (components.py caches the fit too)."""
    import json
    key = json.dumps(rec, sort_keys=True, default=str)
    with _LOCK:
        found = _MODULES.get(key)
    if found is None:
        found = ModuleSpec.from_record(rec)
        with _LOCK:
            if len(_MODULES) > 64:
                _MODULES.clear()
            _MODULES[key] = found
    return found


def _target(sf) -> tuple:
    def whole(v):
        return v if v.__class__ is int and v > 0 else 0
    return whole(sf.params.get("inverter")), whole(sf.params.get("mppt"))


def groups_of(project, results: dict) -> list[Group]:
    """The modules laid, by sub-field and orientation, in the order and with the keys of system.arrays_of (without
    what the year needs: the obstacles, the thermal case)."""
    out = []
    from meridiana.core.model import imported
    names = imported.namer(project)
    for sf in project.subfields:
        r = results.get(sf.id)
        if not sf.filled or r is None or isinstance(r, Exception) or not r.modules:
            continue
        by: dict = defaultdict(list)
        for pm in r.modules:
            by[(round(pm.tilt, 1), round(pm.azimuth, 1))].append(pm)
        module = _module(project.modules.get(sf.module) or {"power_kw": project.module_of(sf).power_kw})
        for i, (_k, placed) in enumerate(sorted(by.items(), key=lambda kv: kv[0][1])):
            out.append(Group(f"{sf.id}.{i}", sf.id, names.subfield(sf), module, placed, _target(sf)))
    return out


def groups_from_arrays(project, arrays: list) -> list[Group]:
    """The groups of the energy job's arrays (simulate.ArraySpec, from system.arrays_of): the same keys."""
    targets = {sf.id: _target(sf) for sf in project.subfields}
    out = []
    for a in arrays:
        sfid = a.key.split(".")[0]
        out.append(Group(a.key, sfid, a.name, a.module, a.placed, targets.get(sfid, (0, 0))))
    return out


def unit_label(u: Unit) -> str:
    return _("Inverter {n}").format(n=u.number)


def _numbered_entries(energy):
    """Previous files numbered only rated units. Keep all their numbers, then list any unrated ones."""
    return sorted(enumerate(system.inverter_entries(energy)),
                  key=lambda pair: not InverterSpec.nominal_w(pair[1]["record"]))


def units_of(project, p_stc_w: float, module: ModuleSpec | None = None, t_min: float | None = None) -> list[Unit]:
    """Every inverter of the plant one by one (an entry of 3 is three units), numbered from 1 in the order of the
    list (unrated units last); none chosen, one sized at the DC/AC ratio, without the data to check strings. An
    inverter at a fixed string voltage takes its optimizers: the entry's, or the ones Meridiana proposes for `module`
    at the lowest temperature `t_min`."""
    out: list[Unit] = []
    for i, item in _numbered_entries(project.energy):
        spec = InverterSpec.from_record(item["record"], count=1)
        name = item["name"] or f"{spec.manufacturer} {spec.model}".strip()
        fixed = optimizers.fixed_voltage(item["record"])
        chosen = optimizers.choice(item, module, fixed, t_min, profile_id=project.regulatory_profile) if fixed is not None else None
        mlpe = optimizer_strings.setup(item, item["record"]) if fixed is None else None
        for _n in range(item["count"]):
            out.append(Unit(len(out) + 1, i, spec, name, fixed, chosen, mlpe))
    if not out:
        (spec,) = system.inverters_of(project, p_stc_w)
        out.append(Unit(1, -1, spec, spec.model))
    return out


# the modules of a group in strings: the strategies

def _rows(placed: list) -> list[list]:
    """The rows of a group (a table of two counts as two rows, lower and upper), each along its row in the order
    the row faces, the rows in their order."""
    from meridiana.core.geometry import geo
    rows: dict = {}
    for pm in placed:
        rows.setdefault((pm.row, getattr(pm, "level", 0)), []).append(pm)
    out = []
    for key in sorted(rows):
        fx, fy = geo.facing_vector(rows[key][0].azimuth)
        out.append(sorted(rows[key], key=lambda pm: -fy * pm.centre[0] + fx * pm.centre[1]))
    return out


def order(placed: list, n: int, strategy: str = schema.Strings.strategy) -> tuple[list, list, list]:
    """The modules of one group in strings of `n`: (strings, the modules left out, the row each string starts on).

    - "serpentine" (PVsyst's «going back and forth»): along a row and back along the next, the strings cut along
      that path: the ends stay close and the cables short (what Meridiana did before task 16d);
    - "rows" (one row per string, «left to right»): each row on its own, strings within it; what does not fill a
      string at the end of a row stays out;
    - "u" (PVsyst's «U-connexion»): two rows at a time, a string out along the first for half its modules and back
      along the second, so that both ends are at the same side; a row left alone goes as "rows";
    - "row_per_mppt" («same row per MPPT»): the strings as "rows", and those of one row on one input (spread).
    """
    n = max(1, int(n))
    rows = _rows(placed)
    strings: list = []
    starts: list = []
    left: list = []
    if strategy in ("rows", "row_per_mppt"):
        for r, row in enumerate(rows):
            whole = len(row) // n
            for j in range(whole):
                strings.append(row[j * n:(j + 1) * n])
                starts.append(r)
            left += row[whole * n:]
        return strings, left, starts
    if strategy == "u":
        half = n // 2
        r = 0
        while r < len(rows):
            if r + 1 < len(rows) and half > 0 and n % 2 == 0:
                a, b = rows[r], rows[r + 1]
                pairs = min(len(a), len(b)) // half
                for j in range(pairs):
                    strings.append(a[j * half:(j + 1) * half] + b[j * half:(j + 1) * half][::-1])
                    starts.append(r)
                left += a[pairs * half:] + b[pairs * half:]
                r += 2
            else:
                row = rows[r]
                whole = len(row) // n
                for j in range(whole):
                    strings.append(row[j * n:(j + 1) * n])
                    starts.append(r)
                left += row[whole * n:]
                r += 1
        return strings, left, starts
    path: list = []
    first_row: list = []
    for r, row in enumerate(rows):
        path += row if r % 2 == 0 else row[::-1]
        first_row += [r] * len(row)
    whole = len(path) // n
    for j in range(whole):
        strings.append(path[j * n:(j + 1) * n])
        starts.append(first_row[j * n])
    left = path[whole * n:]
    return strings, left, starts


# the conditions of the checks

@dataclass
class Conditions:
    t_cell_max: float | None
    t_cell_cold: float | None
    t_min: float | None
    year: bool
    cell_source: Source
    t_min_source: Source


def year_temperatures(sim) -> tuple[float | None, float | None]:
    """Keep the weather minimum distinct from any site override when rebuilding the plant."""
    air = getattr(sim.hourly, "temp_air", None)
    cold = float(air.min()) if air is not None else None
    hot = max((a["t_cell_max"] for a in sim.arrays), default=None)
    return hot, cold if cold is not None and math.isfinite(cold) else None


def conditions(project, t_cell_max_year: float | None = None, t_min_year: float | None = None) -> Conditions:
    """The temperatures the strings are checked at: the hottest cell of the typical year when it is computed (the
    MPP voltage at the coldest then at the lowest temperature, as before task 16d), else PVsyst's design conditions;
    the lowest temperature of the site the designer gave, or -10 °C."""
    if registry.for_project(project).electrical().voc_fallback is None:
        given = (project.energy or {}).get("t_min")
        cold = float(given) if given is not None else t_min_year
        source = Source("input" if given is not None else "computed", _("given by the designer") if given is not None else _("the typical year computed"))
        return Conditions(t_cell_max_year, cold, cold, t_cell_max_year is not None, source, source)
    from meridiana.i18n import number
    e = project.energy or {}
    given = e.get("t_min")
    if given is not None:
        t_min, t_src = float(given), Source("input", _("given by the designer"))
    else:
        t_min = DESIGN_COLD
        seen = (_("; the typical year's is {t} °C").format(t=number(t_min_year, 1)) if t_min_year is not None else "")
        t_src = Source("default", _("prudent default of the calculation for a minimum temperature, as PVsyst's design "
                                    "conditions; the standard asks for the lowest temperature of the site") + seen)
    if t_cell_max_year is not None:
        return Conditions(float(t_cell_max_year), t_min, t_min, True,
                          Source("computed", _("the typical year computed: its hottest cell")), t_src)
    return Conditions(DESIGN_HOT, DESIGN_WARM, t_min, False,
                      Source("default", _("PVsyst's design conditions, 60 and 20 °C of cell, until the production "
                                          "is computed (Daniel's choice of 23/10/2026, a program's choice)")), t_src)


# the plant

def _capacity(module: ModuleSpec, unit: Unit, k: int, asked: list, *, profile_id: str = "it") -> int:
    allowed = max(0, stringing.strings_allowed(module, unit.spec, k, profile_id=profile_id))
    if unit.mlpe is not None and unit.mlpe.max_strings_per_input:
        allowed = min(allowed, unit.mlpe.max_strings_per_input)        # MERC: one string an MPPT
    if asked:
        return min(allowed, max(0, int(asked[min(k, len(asked) - 1)])))
    return allowed


def _series_range(module: ModuleSpec, unit: Unit, cond: Conditions, *, profile_id: str = "it") -> tuple[int, int]:
    """The fewest and the most modules in series an input of `unit` takes: its MPPT window and voltage
    (stringing.series_range), or with optimizers on an inverter with MPPT the length their maker's rules give
    (optimizer_strings.length_range: Huawei's long strings, never above the power per string)."""
    window = stringing.series_range(module, unit.spec, cond.t_min, cond.t_cell_max, cond.t_cell_cold, profile_id=profile_id)
    if unit.mlpe is None:
        return window
    return optimizer_strings.length_range(unit.mlpe, module, cond.t_min, window, profile_id=profile_id)


def _length_allowed(unit: Unit, n: int) -> bool:
    return unit.mlpe is None or optimizer_strings.length_allowed(unit.mlpe, n)


def _best_series(group: Group, units: list[Unit], cond: Conditions, strategy: str, *, profile_id: str = "it") -> int:
    """The length that leaves fewest modules of a group out, considering only the inverters whose window takes
    that length and the strings their inputs can carry. At a tie the longer string wins: fewer strings, less current."""
    ranges = [_series_range(group.module, u, cond, profile_id=profile_id)
              for u in units]
    rows = [len(r) for r in _rows(group.placed)]
    best = None
    for n in range(max((hi for _lo, hi in ranges), default=0),
                   min((lo for lo, _hi in ranges if _hi), default=1) - 1, -1):
        compatible = [u for u, (lo, hi) in zip(units, ranges, strict=True) if lo <= n <= hi and _length_allowed(u, n)]
        if not compatible:
            continue
        remainder = _left_out(rows, n, strategy)
        whole = (sum(rows) - remainder) // n
        capacity = sum(_capacity(group.module, u, k, [], profile_id=profile_id) for u in compatible for k in range(u.inputs))
        left = remainder + max(0, whole - capacity) * n
        if best is None or left < best[0]:
            best = (left, n)
    return best[1] if best else 0


def _left_out(rows: list[int], n: int, strategy: str) -> int:
    """How many modules `order` leaves out, from the rows' lengths alone (a few operations for each n)."""
    if strategy in ("rows", "row_per_mppt"):
        return sum(r % n for r in rows)
    if strategy == "u":
        half, left, r = n // 2, 0, 0
        while r < len(rows):
            if r + 1 < len(rows) and half > 0 and n % 2 == 0:
                pairs = min(rows[r], rows[r + 1]) // half
                left += rows[r] + rows[r + 1] - 2 * pairs * half
                r += 2
            else:
                left += rows[r] % n
                r += 1
        return left
    return sum(rows) % n


def _corrections(units: list[Unit], groups: list[Group], cond: Conditions, strategy: str,
                 left: list, *, profile_id: str = "it") -> list[str]:
    """The smallest change that makes each group left out stringable: adding modules is preferred to taking them
    away at the same distance. Changing inverter or input is always the alternative, with the limiting reason."""
    out = []
    for g in groups:
        if not any(sfid == g.sfid for sfid, _key, _centre in left):
            continue
        unit = units_by_number(units, g.target[0])
        destinations = [unit] if unit is not None else [u for u in units if not u.optimized and u.checkable]
        ranges = [_series_range(g.module, u, cond, profile_id=profile_id)
                  for u in destinations]
        original = [len(r) for r in _rows(g.placed)]
        total = len(g.placed)
        found = None
        for delta in range(1, max(41, total + 1)):
            for sign in (1, -1):
                changed = total + sign * delta
                if changed <= 0:
                    continue
                rows = [changed] if strategy == "serpentine" else list(original)
                if strategy != "serpentine":
                    if sign > 0:
                        rows[-1] += delta
                    else:
                        left_out = delta
                        for i in range(len(rows) - 1, -1, -1):
                            take = min(rows[i], left_out)
                            rows[i] -= take
                            left_out -= take
                for n in range(max((hi for _lo, hi in ranges), default=0),
                               min((lo for lo, _hi in ranges if _hi), default=1) - 1, -1):
                    if _left_out(rows, n, strategy):
                        continue
                    compatible = [u for u, (lo, hi) in zip(destinations, ranges, strict=True) if lo <= n <= hi]
                    capacity = sum(_capacity(g.module, u, k, [], profile_id=profile_id) for u in compatible for k in range(u.inputs))
                    if compatible and 0 < changed // n <= capacity:
                        found = (sign, delta, changed, changed // n, n)
                        break
                if found is not None:
                    break
            if found is not None:
                break
        if found is not None:
            sign, delta, changed, strings, n = found
            template = (ngettext("Add {delta} module to {name}: {total} = {strings} strings of {series}.",
                                 "Add {delta} modules to {name}: {total} = {strings} strings of {series}.", delta)
                        if sign > 0 else
                        ngettext("Take {delta} module from {name}: {total} = {strings} strings of {series}.",
                                 "Take {delta} modules from {name}: {total} = {strings} strings of {series}.", delta))
            out.append(template.format(delta=delta, name=g.name, total=changed, strings=strings, series=n)
                       + " " + _("Or change the inverter or the input."))
        elif any(hi for _lo, hi in ranges):
            out.append(_insufficient_inputs(g))
        else:
            out.append(_("{name}: no number of modules fits the MPPT window. Change the inverter or the input."
                         ).format(name=g.name))
    return out


def _allot(sizes: list[int], need: list[int], free: int) -> list[int]:
    """How many inputs each part gets out of `free`: at least what it needs while they last, the inputs to spare
    shared in proportion to its strings (never more inputs than strings)."""
    got = []
    left = free
    for want in need:
        take = min(want, left)
        got.append(take)
        left -= take
    while left > 0:
        room = [i for i, s in enumerate(sizes) if got[i] < s and got[i] > 0]
        if not room:
            break
        i = max(room, key=lambda j: (sizes[j] / got[j], -j))
        got[i] += 1
        left -= 1
    return got


def _path(placed: list, strategy: str) -> list:
    """The modules of a group in the order the strategy runs along them, for strings of any length (the optimizers):
    back and forth along the rows ("serpentine", and "u", whose turn at the end of two rows is the same path), or each
    row the same way ("rows", "row_per_mppt")."""
    rows = _rows(placed)
    if strategy in ("rows", "row_per_mppt"):
        return [pm for row in rows for pm in row]
    return [pm for r, row in enumerate(rows) for pm in (row if r % 2 == 0 else row[::-1])]


def _optimized_sizes(modules: int, unit: Unit, pmax: float, slots: int = 1) -> list[int]:
    """The modules of each string for `modules` modules on the optimizers of `unit`, spread over `slots` inputs
    (Synergy units): as few strings as SolarEdge's limits allow, as alike as they go (strings of different lengths
    are allowed, every table: «Stringhe parallele di lunghezze o orientamenti diversi: Sì»). The limits: the fewest
    and the most optimizers (and modules), the power a string may have connected with the strings each input gets.
    First within what a string carries continuously when the inverter's AC power is above it, so that nothing is
    cut at the peaks (SolarEdge advises it for the residential optimizers: Single String Design Guidelines v1.1,
    p. 5; the commercial tables allow more connected than carried, which is kept for when the fewest optimizers ask
    for it), then within the table's limit alone; the fewest optimizers are never given up for the peaks. A single
    module on the last optimizer of two. Since 06/11/2026 never above what a string carries continuously on the
    residential inverters (Daniel: the automatic proposals never above the continuous power; by hand allowed, with the
    warning and its source); on the commercial ones within it first, then within the power the table allows connected
    (Daniel, 06/11/2026, R456 answer 1; optimizers.proposal_tiers): [] when no string fits it."""
    ch = unit.choice
    r, per = ch.rules, ch.per
    n_opt = optimizers.optimizer_count(modules, per)
    if n_opt <= 0:
        return []

    def sizes_of(count: int) -> list[int]:
        mods = [per * n for n in stringing.spread(n_opt, count)]
        mods[-1] -= per * n_opt - modules
        return mods

    def fits(count: int, cap_advised: bool, shortest: bool) -> bool:
        sizes = stringing.spread(n_opt, count)
        mods = sizes_of(count)
        if max(sizes) > r.opt_max or (r.mod_max and max(mods) > r.mod_max):
            return False
        if shortest and (min(sizes) < r.opt_min or (r.mod_min and min(mods) < r.mod_min)):
            return False
        powers = [m * pmax for m in mods]
        on_each = max(1, count // max(1, slots))
        cap = optimizers.connected_limit(r, on_each, max(powers) - min(powers))[0]
        if cap_advised:
            cap = min(cap, r.p_cont)
        return max(powers) <= cap + 1e-6

    tiers = optimizers.proposal_tiers(r)
    for cap_advised in tiers:
        for count in range(1, n_opt + 1):
            if fits(count, cap_advised, True):
                return sizes_of(count)
    # not every module within what the proposals allow: the most modules that are, the rest stays out (said by the
    # caller)
    least = max(r.opt_min * per - (per - 1), r.mod_min, 1)
    if least * pmax > optimizers.proposal_ceiling(r) + 1e-6:
        return []
    for fewer in range(modules - 1, least - 1, -1):
        # modules spread alike, each string with at most one optimizer on a single module (DS-000105-IT p. 3, note 2)
        for count in range(max(1, -(-fewer // max(1, r.mod_max or r.opt_max * per))), fewer // least + 1):
            mods = stringing.spread(fewer, count)
            sizes = [optimizers.optimizer_count(x, per) for x in mods]
            if (min(sizes) < r.opt_min or max(sizes) > r.opt_max or (r.mod_min and min(mods) < r.mod_min)
                    or (r.mod_max and max(mods) > r.mod_max)):
                continue
            powers = [x * pmax for x in mods]
            cap = optimizers.connected_limit(r, max(1, count // max(1, slots)), max(powers) - min(powers))[0]
            if tiers == (True,):
                cap = min(r.p_cont, cap)
            if max(powers) <= cap + 1e-6:
                return mods
    return []


def _unit_options(unit: Unit, modules: int, pmax: float) -> dict:
    """For each count of modules up to `modules`, how `unit` would take it: {count: (0 within what a string carries or 1
    within the table's limit alone, the modules of each string)}, as few strings as the limits allow. Only what SolarEdge's
    table allows: a count no strings can make is not there (R428: 95 modules on two SE20K with S1400 can be 54 + 41, not
    47 + 48: one string up to 20.25 kW, two of at least 27 modules)."""
    ch, inv = unit.choice, unit.fixed
    r, per = ch.rules, ch.per
    inputs = max(1, unit.inputs)
    out: dict = {0: (0, [])}
    for m in range(1, modules + 1):
        if inv.p_dc_max and m * pmax > inv.p_dc_max + 1e-6:
            break
        # residential: never above the continuous power (Daniel, 06/11/2026); commercial: within it first, then within
        # the table's connected power (R456 answer 1)
        for tier, advised in enumerate(optimizers.proposal_tiers(r)):
            taken = None
            for count in range(1, optimizers.optimizer_count(m, per) + 1):
                # modules, not optimizers: 54 modules are 27 + 27, each string with its one optimizer on a single module
                # (DS-000105-IT p. 3, note 2; DS-000205-EU p. 3, note 9)
                mods = stringing.spread(m, count)
                sizes = [optimizers.optimizer_count(x, per) for x in mods]
                if min(sizes) < r.opt_min or (r.mod_min and min(mods) < r.mod_min) or (inv.pairs and count > inv.pairs * inputs):
                    break
                if max(sizes) > r.opt_max or (r.mod_max and max(mods) > r.mod_max):
                    continue
                powers = [x * pmax for x in mods]
                cap = optimizers.connected_limit(r, max(1, count // inputs), max(powers) - min(powers))[0]
                if advised:
                    cap = min(cap, r.p_cont)
                if max(powers) <= cap + 1e-6:
                    taken = (tier, mods)
                    break
            if taken is not None:
                out[m] = taken
                break
    return out


BALANCE_STEPS = 40000       # a few tenths of a second; past them the best share found so far is kept


def _balanced_shares(candidates: list[Unit], modules: int, pmax: float, loads: dict) -> list | None:
    """The modules of one group shared among inverters with the same optimizers, in strings: of the shares the limits
    allow, the one with the DC/AC ratios closest to each other, then the strings most alike, then the fewest strings
    (R428). [(unit, modules of each string)], or None when no share uses every module."""
    cached: dict = {}
    options = []
    for u in candidates:
        key = (u.spec.pac, u.inputs, u.fixed.p_dc_max, u.fixed.pairs, u.fixed.unit_pac, u.choice.rules, u.choice.per)
        options.append(cached.setdefault(key, _unit_options(u, modules, pmax)))
    pac = [max(1.0, u.spec.pac) for u in candidates]
    held = [sum(v for (n, _k), v in loads.items() if n == u.number) for u in candidates]
    target = (sum(held) + modules * pmax) / sum(pac)
    alike = [i > 0 and options[i] is options[i - 1] and held[i] == held[i - 1] for i in range(len(candidates))]
    best: list = [None, None]
    steps = [0]
    chosen = [0] * len(candidates)

    def score():
        ratios = [(held[i] + chosen[i] * pmax) / pac[i] for i in range(len(pac))]
        sizes = [x for i, m in enumerate(chosen) for x in options[i][m][1]]
        return (round(max(ratios) - min(ratios), 3), max(sizes) - min(sizes) if sizes else 0,
                sum(options[i][m][0] for i, m in enumerate(chosen)), len(sizes))

    def visit(i: int, left: int) -> None:
        if steps[0] > BALANCE_STEPS:
            return
        steps[0] += 1
        if i == len(candidates) - 1:
            if left not in options[i] or (alike[i] and left > chosen[i - 1]):
                return
            chosen[i] = left
            found = score()
            if best[0] is None or found < best[0]:
                best[0], best[1] = found, list(chosen)
            return
        wanted = (target * pac[i] - held[i]) / max(1e-9, pmax)
        counts = [m for m in options[i] if m <= left and not (alike[i] and m > chosen[i - 1])]
        for m in sorted(counts, key=lambda c: (abs(c - wanted), c))[:24]:
            chosen[i] = m
            ratio = (held[i] + m * pmax) / pac[i]
            if best[0] is not None and abs(ratio - target) > best[0][0] + 1e-9:
                continue
            visit(i + 1, left - m)

    visit(0, modules)
    if best[1] is None:
        return None
    return [(u, options[i][m][1]) for i, (u, m) in enumerate(zip(candidates, best[1], strict=True)) if m]


BALANCE_FAMILIES = 4        # valid choices of optimizers compared for the share of the power


def _ratio_spread(plant: Plant) -> float:
    ratios = unit_ratios(plant)
    return max(ratios.values()) - min(ratios.values()) if ratios else 0.0


def unit_ratios(plant: Plant) -> dict:
    """The DC/AC ratio of each inverter with its strings: {unit number: ratio}."""
    power: dict = defaultdict(float)
    for (number_, _k), slot in plant.inputs.items():
        power[number_] += slot.power_w
    return {u.number: power[u.number] / u.spec.pac for u in plant.units if u.spec.pac}


def wiring_length(plant: Plant) -> float:
    """The metres from module to module along the strings: the measure of the shorter wiring between valid proposals."""
    total = 0.0
    for s in plant.strings:
        centres = [ref[2] for ref in s.modules if len(ref) > 2]
        total += sum(math.dist(a[:2], b[:2]) for a, b in zip(centres, centres[1:], strict=False))
    return total


def _orientation(pm) -> tuple:
    """Canonical plane at the layout's 0.1 degree precision, not an engineering tolerance."""
    tilt = round(pm.tilt, 1)
    return tilt, round((pm.azimuth + 180.0) % 360.0 - 180.0, 1) if tilt else 0.0


def _group_signature(g: Group) -> tuple:
    return (_module_key(g.module), *_orientation(g.placed[0]))


def _propose_optimized(units: list[Unit], groups: list[Group], s: dict, out: Plant, cond: Conditions,
                       loaded: dict | None = None, *, profile_id: str = "it") -> None:
    """Meridiana's strings on the inverters with optimizers: each sub-field's modules along the strategy's path in
    strings as few and as alike as SolarEdge's limits allow; small sub-fields join only with the same module and
    plane. Multi-facet strings remain a manual choice (SolarEdge's Single String Design Guidelines v1.1, p. 1
    warns of additional loss); the strings spread over the inverters and their Synergy
    units, the least loaded first for its AC power (with the power of the designer's strings already on them,
    `loaded`, when completing). An inverter whose optimizers are not known lays nothing: its modules stay out, said."""
    strategy = s.get("strategy") or schema.Strings.strategy
    usable = [u for u in units if u.checkable]
    if not usable:
        for g in groups:
            out.left += [(g.sfid, pm.key, tuple(pm.centre)) for pm in g.placed]
        return
    by_target: dict = defaultdict(list)                 # (unit number or 0, input or 0) -> groups
    for g in groups:
        unit_no, mppt = g.target
        u = units_by_number(units, unit_no)
        if u is None or not u.checkable:
            unit_no, mppt = 0, 0
        elif not 0 < mppt <= u.inputs:
            mppt = 0
        by_target[(unit_no, mppt, _group_signature(g))].append(g)
    loads: dict = defaultdict(float, loaded or {})     # (unit, input) -> W at STC already on it
    for (unit_no, mppt, _signature), mine in by_target.items():
        candidates = [u for u in usable if (not unit_no or u.number == unit_no)
                      and not any(c.level == "fail" for c in optimizers.module_checks(
                          mine[0].module, u.choice.optimizer, u.choice.per, cond.t_min, u.fixed, profile_id=profile_id))]
        if not candidates:
            out.left += [(g.sfid, pm.key, tuple(pm.centre)) for g in mine for pm in g.placed]
            continue
        unit = min(candidates, key=lambda u: sum(loads[(u.number, k + 1)] for k in range(u.inputs)) / max(1, u.spec.pac))
        # A string sized for one optimizer/inverter family cannot be sent to a different one just because its
        # input is empty. Global optimization across different architectures is a separate design problem.
        compatible = [u for u in candidates if u.choice.optimizer == unit.choice.optimizer
                      and u.choice.per == unit.choice.per and u.choice.rules == unit.choice.rules
                      and u.fixed.v_string == unit.fixed.v_string]
        need = unit.choice.rules.opt_min * unit.choice.per
        pieces = [(g, _path(g.placed, strategy)) for g in mine if len(g.placed) >= need]
        small = [(g, _path(g.placed, strategy)) for g in mine if len(g.placed) < need]
        if small:
            pieces.append((None, [(g, pm) for g, path in small for pm in path]))
        slots = ([(unit.number, mppt)] if unit_no and mppt else
                 [(unit.number, k + 1) for k in range(unit.inputs)] if unit_no else
                 [(u.number, k + 1) for u in compatible for k in range(u.inputs)])
        for g, path in pieces:
            pairs = [(g, pm) for pm in path] if g is not None else path
            if (optimizers.optimizer_count(len(pairs), unit.choice.per) < unit.choice.rules.opt_min
                    or len(pairs) < unit.choice.rules.mod_min):
                out.left += [(gg.sfid, pm.key, tuple(pm.centre)) for gg, pm in pairs]
                continue
            pmax = pairs[0][0].module.pmax if pairs else 0.0
            # each inverter takes its share by its own table: different models can share a group
            shares = (_balanced_shares(candidates, len(pairs), pmax, loads)
                      if not unit_no and not mppt and len(candidates) > 1 and not s.get("_unbalanced") else None)
            if shares:
                # along the path: the strings of an inverter next to each other, which is also the shortest wiring
                at = 0
                for owner, sizes in shares:
                    mine_slots = [(owner.number, k + 1) for k in range(owner.inputs)]
                    for n in sizes:
                        chunk = pairs[at:at + n]
                        at += n
                        slot = min(mine_slots, key=lambda sl: (loads[sl], sl[1]))
                        loads[slot] += sum(gg.module.pmax for gg, _pm in chunk)
                        out.strings.append(String(slot[0], slot[1], [(gg.sfid, pm.key, tuple(pm.centre)) for gg, pm in chunk]))
                continue
            sizes = _optimized_sizes(len(pairs), unit, pmax, len(slots))
            if not sizes:
                out.left += [(gg.sfid, pm.key, tuple(pm.centre)) for gg, pm in pairs]
                continue
            at = 0
            for n in sizes:
                chunk = pairs[at:at + n]
                at += n
                slot = min(slots, key=lambda sl: (loads[sl] / max(1.0, units_by_number(units, sl[0]).fixed.unit_pac),
                                                  slots.index(sl)))
                loads[slot] += sum(gg.module.pmax for gg, _pm in chunk)
                out.strings.append(String(slot[0], slot[1], [(gg.sfid, pm.key, tuple(pm.centre)) for gg, pm in chunk]))
            out.left += [(gg.sfid, pm.key, tuple(pm.centre)) for gg, pm in pairs[at:]]


def units_by_number(units: list[Unit], number: int) -> Unit | None:
    return next((u for u in units if u.number == number), None)


def _propose_greedy(units: list[Unit], groups: list[Group], s: dict, cond: Conditions, out: Plant, busy: dict | None = None,
             loaded: dict | None = None, lengths: dict | None = None, owners: dict | None = None, *, profile_id: str = "it") -> None:
    """Meridiana's strings: each group in strings by the strategy, on the inputs its sub-field names or on the free
    ones in order, spread as PVsyst spreads them; what does not fit stays out, said. The groups going to an inverter
    with optimizers (or to any, when every inverter has them) are strung by _propose_optimized. `busy` are the strings
    the designer has on each input already (completing): an input with none comes first, then those with room for
    more strings as long as his (`lengths`, the modules of his strings on each input: PVsyst's identical strings on
    an MPPT, so that completing adds no warning); `loaded` their power, for the optimizers."""
    busy = busy or {}
    lengths = lengths or {}

    def alike(slot, n) -> bool:
        return not busy.get(slot) or lengths.get(slot) == {n}
    strategy = s.get("strategy") or schema.Strings.strategy
    asked_n = int(s.get("n_series") or 0)
    asked_per = [int(x) for x in (s.get("per_mppt") or [])]
    if any(u.optimized for u in units):
        plain = [u for u in units if not u.optimized]
        mine = [g for g in groups if (u := units_by_number(units, g.target[0])) is not None and u.optimized
                or (units_by_number(units, g.target[0]) is None and not plain)]
        _propose_optimized([u for u in units if u.optimized], mine, s, out, cond, loaded, profile_id=profile_id)
        groups = [g for g in groups if g not in mine]
        if not groups:
            return
    inputs = [(u.number, k + 1) for u in units if not u.optimized for k in range(u.inputs)]
    used: dict = defaultdict(int, busy)                 # (unit, mppt) -> strings on it
    taken: set = set()                                  # inputs given to a group
    parts = []                                          # (group, strings, starts, n)
    first_plain = next((u for u in units if not u.optimized), units[0])
    for g in groups:
        targeted = 0 < g.target[0] <= len(units)
        unit = units[g.target[0] - 1] if targeted else first_plain
        destinations = [unit] if targeted else [u for u in units if not u.optimized and u.checkable]
        if not unit.checkable and not asked_n:
            out.left += [(g.sfid, pm.key, tuple(pm.centre)) for pm in g.placed]
            continue
        n = asked_n or _best_series(g, destinations, cond, strategy, profile_id=profile_id)
        if n <= 0:
            out.left += [(g.sfid, pm.key, tuple(pm.centre)) for pm in g.placed]
            continue
        strings, left, starts = order(g.placed, n, strategy)
        out.left += [(g.sfid, pm.key, tuple(pm.centre)) for pm in left]
        parts.append((g, strings, starts, n))

    owners = dict(owners or {})

    def signature(g, n):
        return (*_group_signature(g), n)

    def compatible(g, n, slot):
        unit = units[slot[0] - 1]
        lo, hi = _series_range(g.module, unit, cond, profile_id=profile_id)
        return ((lo <= n <= hi or asked_n) and alike(slot, n) and _length_allowed(unit, n)
                and (slot not in owners or owners[slot] == signature(g, n)))

    def place(g, n, chunk, slot):
        owners.setdefault(slot, signature(g, n))
        for pms in chunk:
            used[slot] += 1
            out.strings.append(String(slot[0], slot[1], [(g.sfid, pm.key, tuple(pm.centre)) for pm in pms],
                                      used[slot]))

    automatic = []
    for g, strings, starts, n in parts:
        unit_no, mppt = g.target
        if unit_no and 0 < unit_no <= len(units):
            mine = [(unit_no, mppt)] if 0 < mppt <= units[unit_no - 1].inputs else \
                [(unit_no, k + 1) for k in range(units[unit_no - 1].inputs)]
            taken.update(mine)
            for slot, count in zip(mine, stringing.spread(len(strings), len(mine)), strict=True):
                room = max(0, _capacity(g.module, units[slot[0] - 1], slot[1] - 1, asked_per, profile_id=profile_id) - used[slot])
                count = min(count, room) if compatible(g, n, slot) else 0
                place(g, n, strings[:count], slot)
                strings = strings[count:]
            out.left += [(g.sfid, pm.key, tuple(pm.centre)) for pms in strings for pm in pms]
            continue
        if strategy == "row_per_mppt":
            by_row: dict = defaultdict(list)
            for pms, r in zip(strings, starts, strict=True):
                by_row[r].append(pms)
            automatic += [(g, rows, n) for _r, rows in sorted(by_row.items())]
        else:
            automatic.append((g, strings, n))
    if not automatic:
        return
    free = ([slot for slot in inputs if slot not in taken and not busy.get(slot)]
            + [slot for slot in inputs if slot not in taken and busy.get(slot)])
    if asked_per and len(units) == 1:
        # Preserve the explicit per-input order of a single inverter.
        k = 0
        for g, strings, n in automatic:
            for pms in strings:
                while k < len(free) and (used[free[k]] >= _capacity(g.module, units[free[k][0] - 1], free[k][1] - 1,
                                                                     asked_per, profile_id=profile_id) or not compatible(g, n, free[k])):
                    k += 1
                if k >= len(free):
                    out.left += [(g.sfid, pm.key, tuple(pm.centre)) for pm in pms]
                    continue
                place(g, n, [pms], free[k])
        return
    held: dict = defaultdict(float)
    for (number_, _input), power in (loaded or {}).items():
        held[number_] += power
    specs = {g.sfid: g.module for g in groups}
    for run in out.strings:
        if run.run < 0 and run.modules and not units[run.inverter - 1].optimized:
            held[run.inverter] += _string_power(run, specs)

    def on_inputs(g, n, strings, slots):
        """Spread before paralleling. Keep a row on one tracker when the strategy asks for it."""
        slots = sorted(slots, key=lambda slot: used[slot])
        room = [max(0, _capacity(g.module, units[u - 1], k - 1, asked_per, profile_id=profile_id) - used[(u, k)]) for u, k in slots]
        needed = 1 if strategy == "row_per_mppt" else min(len(strings), len(slots))
        slots, room = slots[:needed], room[:needed]
        counts = stringing.spread(min(len(strings), sum(room)), len(slots))
        for i in range(len(counts)):
            if counts[i] > room[i]:
                spare = counts[i] - room[i]
                counts[i] = room[i]
                for j in range(len(counts)):
                    if spare and counts[j] < room[j] and j != i:
                        add = min(spare, room[j] - counts[j])
                        counts[j] += add
                        spare -= add
        for slot, count in zip(slots, counts, strict=True):
            place(g, n, strings[:count], slot)
            strings = strings[count:]
        return strings

    for g, strings, n in automatic:
        if not strings:
            continue
        slots = [slot for slot in free if compatible(g, n, slot)
                 and (strategy != "row_per_mppt" or slot not in owners)
                 and _capacity(g.module, units[slot[0] - 1], slot[1] - 1, asked_per, profile_id=profile_id) > used[slot]]
        if not slots:
            out.left += [(g.sfid, pm.key, tuple(pm.centre)) for pms in strings for pm in pms]
            continue
        watts = n * g.module.pmax
        share = lambda u: (held[u] + watts) / max(1.0, units[u - 1].spec.pac)  # noqa: E731, B023
        if len({u for u, _k in slots}) > 1:
            # R428: as many strings on each inverter as keep their DC/AC ratios closest, next to each other along the path
            if strategy == "row_per_mppt":
                slots = sorted(slots, key=lambda sl: (share(sl[0]), sl))
                held[slots[0][0]] += watts * len(strings)
            else:
                rooms = defaultdict(int)
                for u, k in slots:
                    rooms[u] += max(0, _capacity(g.module, units[u - 1], k - 1, asked_per, profile_id=profile_id) - used[(u, k)])
                shares = defaultdict(int)
                for _string in strings:
                    open_units = [u for u in rooms if shares[u] < rooms[u]]
                    if not open_units:
                        break
                    u = min(open_units, key=lambda x: (share(x), x))
                    shares[u] += 1
                    held[u] += watts
                rest = list(strings)
                for u in sorted(u for u in shares if shares[u]):
                    mine = rest[:shares[u]]
                    rest = rest[shares[u]:]
                    left_here = on_inputs(g, n, mine, [sl for sl in slots if sl[0] == u])
                    out.left += [(g.sfid, pm.key, tuple(pm.centre)) for pms in left_here for pm in pms]
                out.left += [(g.sfid, pm.key, tuple(pm.centre)) for pms in rest for pm in pms]
                continue
        if strategy != "row_per_mppt":
            held[slots[0][0]] += watts * len(strings)
        strings = on_inputs(g, n, strings, slots)
        out.left += [(g.sfid, pm.key, tuple(pm.centre)) for pms in strings for pm in pms]


def _assignment_buckets(groups, strategy):
    """Homogeneous electrical pools, retaining row boundaries and paired U geometry where requested."""
    buckets = []
    merged = {}
    for g in sorted(groups, key=lambda g: (g.sfid, g.key)):
        if not g.placed:
            continue
        signature = _group_signature(g)
        if strategy == "serpentine":
            key = (signature, g.target)
            if key not in merged:
                merged[key] = len(buckets)
                buckets.append((g, [], False))
            buckets[merged[key]][1].extend((g, pm) for pm in _path(g.placed, strategy))
            continue
        rows = _rows(g.placed)
        i = 0
        while i < len(rows):
            if strategy == "u" and i + 1 < len(rows):
                a, b = rows[i], rows[i + 1]
                columns = min(len(a), len(b))
                buckets.append((g, [(g, pm) for pm in a[:columns] + b[:columns]], True))
                for tail in (a[columns:], b[columns:]):
                    if tail:
                        buckets.append((g, [(g, pm) for pm in tail], False))
                i += 2
            else:
                buckets.append((g, [(g, pm) for pm in rows[i]], False))
                i += 1
    return buckets


def _optimizer_group_choices(module, unit, n, cond, *, profile_id: str = "it"):
    """All homogeneous physical occupancies, ordered with the fewest optimizers first."""
    ch, rules = unit.choice, unit.choice.rules
    allowed = {per for per in range(1, ch.per + 1)
               if not any(c.level in ("fail", "warn") for c in optimizers.module_checks(
                   module, ch.optimizer, per, cond.t_min, unit.fixed, profile_id=profile_id))}
    for count in range(max(rules.opt_min, -(-n // ch.per)), min(n, rules.opt_max) + 1):
        sizes = ((2,) * (n - count) + (1,) * (2 * count - n)) if ch.per == 2 else (1,) * n
        if ch.per == 2 and 1 < sizes.count(1) < len(sizes):
            continue                    # one single module per string at most, or all (optimizers.string_plan)
        if set(sizes) <= allowed:
            yield sizes


def _representable(total: int, lengths: set) -> bool:
    """Whether `total` modules split into strings whose lengths are all in `lengths` (any number of each)."""
    reach = [True] + [False] * total
    for t in range(1, total + 1):
        reach[t] = any(n <= t and reach[t - n] for n in lengths)
    return reach[total]


def _closest_loads(possible, total, shares, budget):
    """Integer proportional shares can fall in gaps (e.g. two equal parallels cannot take an odd
    load). Find the smallest feasible deviation in modules from the ideal, keeping all units in use.
    A bit in a unit's mask marks an attainable total over its trackers, subject to the DC ceiling.
    """
    if not all(possible) or len(possible) == 1:
        return None
    choices = []
    for bits, goal in zip(possible, shares, strict=True):
        budget.step()
        choices.append(sorted((abs(n - goal), n) for n in range(1, bits.bit_length()) if bits >> n & 1))
    gaps = sorted({gap for row in choices for gap, _ in row})
    low, high = 0, len(gaps)
    best = None
    while low < high:
        mid = (low + high) // 2
        suffix = 1
        tails = []
        for row in reversed(choices):
            budget.step()
            tails.append(suffix)
            suffix = 0
            for gap, n in row:
                if gap > gaps[mid]:
                    break
                suffix |= tails[-1] << n
        if suffix >> total & 1:
            high = mid
            best = tails
        else:
            low = mid + 1
    if best is None:
        return None
    result = []
    for row, tail in zip(choices, reversed(best), strict=True):
        take = next(n for gap, n in row if gap <= gaps[low] and n <= total and tail >> (total - n) & 1)
        result.append(take)
        total -= take
    return result


def _search_assignment(project, units, groups, settings, cond, out, budget, all_groups=None):
    """Exhaustive electrical assignment of homogeneous strings, bounded by explicit visited states.

    A plain tracker owns one signature and one series length. Fixed-voltage slots permit several lengths/facings,
    but each proposed string and optimizer remains homogeneous. Every terminal assignment uses the ordinary checks.
    Counts, not permutations of identical panels, define the search states; routing is materialized only at a leaf.
    """
    all_groups = all_groups or groups
    strategy = settings.get("strategy") or schema.Strings.strategy
    buckets = _assignment_buckets(groups, strategy)
    slots = [(u, k) for u in units if u.checkable for k in range(1, u.inputs + 1)]
    lookup = {f"{g.sfid}/{pm.key}": (g, pm) for g in all_groups for pm in g.placed}
    initial = list(out.strings)
    counts = [0] * len(slots)
    owners = [None] * len(slots)
    currents = [0.0] * len(units)
    powers = [0.0] * len(units)
    slot_powers = [0.0] * len(slots)                    # W at STC on each input (a Synergy unit's own limit)
    for j, (u, k) in enumerate(slots):
        mine = [s for s in initial if (s.inverter, s.mppt) == (u.number, k)]
        counts[j] = len(mine)
        sigs = {(*_group_signature(lookup[s.keys[0]][0]), len(s.modules))
                for s in mine if s.keys and s.keys[0] in lookup}
        owners[j] = next(iter(sigs)) if len(sigs) == 1 else ("incompatible",) if mine else None
        for s in mine:
            specs = [lookup[key][0].module for key in s.keys if key in lookup]
            currents[u.number - 1] += max((m.imp for m in specs), default=0)
            powers[u.number - 1] += sum(m.pmax for m in specs)
            slot_powers[j] += sum(m.pmax for m in specs)
    asked_n = int(settings.get("n_series") or 0)
    asked_per = list(settings.get("per_mppt") or [])
    domains = {}
    physical = {}
    for i, (g, pairs, paired) in enumerate(buckets):
        for j, (u, k) in enumerate(slots):
            if (g.target[0] and g.target[0] != u.number) or (g.target[1] and g.target[1] != k):
                continue
            pool = (sum(len(other) for gg, other, _paired in buckets
                        if _group_signature(gg) == _group_signature(g)
                        and (not gg.target[0] or gg.target[0] == u.number)
                        and (not gg.target[1] or gg.target[1] == k)) if strategy == "serpentine" else len(pairs))
            if u.optimized:
                ch, rules = u.choice, u.choice.rules
                lo = max(1, rules.opt_min, rules.mod_min)
                hi = min(pool, rules.opt_max * ch.per, rules.mod_max or pool)
                # No count of strings lets a string carry more than the table's highest limit
                # (optimizers.connected_limit never exceeds it): longer strings are never valid leaves.
                ceiling = optimizers.proposal_ceiling(rules)     # optimizers.proposal_tiers (06/11/2026, R456)
                if g.module.pmax > 0 and ceiling < float("inf"):
                    hi = min(hi, int(ceiling / g.module.pmax + 1e-9))
                cap = u.fixed.pairs or pool // max(1, lo)
            else:
                lo, hi = _series_range(g.module, u, cond, profile_id=project.regulatory_profile)
                cap = _capacity(g.module, u, k - 1, asked_per, profile_id=project.regulatory_profile)
            if asked_n:
                lo, hi = max(lo, asked_n), min(hi, asked_n)
            if hi < lo or not lo or not cap:
                continue
            lengths = tuple(n for n in range(min(hi, pool), lo - 1, -1)
                            if (not paired or n % 2 == 0) and _length_allowed(u, n))
            if u.optimized:
                for n in lengths:
                    budget.step()
                    physical[i, j, n] = tuple(_optimizer_group_choices(g.module, u, n, cond, profile_id=project.regulatory_profile))
                lengths = tuple(n for n in lengths if physical[i, j, n])
            if lengths:
                domains[i, j] = (lengths, cap)
    remaining = [len(pairs) for _g, pairs, _paired in buckets]
    # A necessary condition, cheap and exact: every pool of modules (one signature along the serpentine, one bucket
    # otherwise) is a sum of string lengths some input allows it; without it no search can succeed (R267: one
    # optimizer family that cannot string a plane used the whole search before the next family was tried).
    pools = defaultdict(list)
    for i, (g, _pairs, _paired) in enumerate(buckets):
        pools[_group_signature(g) if strategy == "serpentine" else i].append(i)
    for indices in pools.values():
        total = sum(remaining[i] for i in indices)
        lengths = {n for i in indices for j in range(len(slots)) if (i, j) in domains for n in domains[i, j][0]}
        if total and not _representable(total, lengths):
            out.search_nodes = budget.nodes
            return False
    chosen = []
    failed = set()
    # Existing manual hardware may be redundant. Keep a valid fallback but prefer using every unit.
    spare = None
    minimum = {}
    for (_i, j), (ns, _cap) in domains.items():
        key = slots[j][0].number
        minimum[key] = min(ns[-1], minimum.get(key, ns[-1]))

    by_signature = defaultdict(list)
    freedom = []
    for i, (g, _pairs, _paired) in enumerate(buckets):
        by_signature[_group_signature(g)].append(i)
        # For the same trackers, place a short face with one legal length before a flexible roof.
        options = [len(domains[i, j][0]) for j in range(len(slots)) if (i, j) in domains]
        freedom.append((len(options), sum(options)))

    def tracker_bound():
        if any(u.optimized for u in units):
            return True
        needed = 0
        for signature, indices in by_signature.items():
            total = sum(remaining[i] for i in indices)
            if not total:
                continue
            capacity = []
            for j, (_u, _k) in enumerate(slots):
                room = max((n * (cap - counts[j]) for i in indices if remaining[i] and (i, j) in domains
                            for lengths, cap in [domains[i, j]] for n in lengths
                            if owners[j] is None or owners[j] == (*signature, n)
                            or strategy == "row_per_mppt" and owners[j] == ("row", i)), default=0)
                capacity.append(max(0, room))
            for room in sorted(capacity, reverse=True):
                if total <= 0:
                    break
                total -= room
                needed += bool(room)
            if total > 0:
                return False
        return needed <= len(slots)

    def materialize():
        used = [0] * len(buckets)
        found = list(initial)
        for i, j, n, q, group_sizes, allocation in chosen:
            g, pairs, paired = buckets[i]
            u, k = slots[j]
            pool = []
            if not paired:
                for source, take in allocation:
                    path = buckets[source][1]
                    pool.extend(path[used[source]:used[source] + take])
                    used[source] += take
            for _part in range(q):
                at = used[i]
                if paired:
                    half, columns = n // 2, len(pairs) // 2
                    chunk = pairs[at // 2:at // 2 + half] + pairs[columns + at // 2:columns + at // 2 + half][::-1]
                else:
                    chunk = pool[_part * n:(_part + 1) * n]
                if paired:
                    used[i] += n
                found.append(String(u.number, k, [(gg.sfid, pm.key, tuple(pm.centre)) for gg, pm in chunk],
                                    optimizer_group_sizes=list(group_sizes)))
        trial = Plant(units=units, strings=found)
        _number_strings(trial)
        _check(project, all_groups, cond, trial, None)
        return None if proposal_error(trial) else found

    # Apportion whole modules before choosing string lengths. A single long string can fit the
    # voltage window while leaving half the plant idle. Largest remainders preserve the total.
    pac = sum(u.spec.pac for u in units)
    watts = sum(powers) + sum(len(pairs) * g.module.pmax for g, pairs, _ in buckets)
    common = watts / max(1.0, pac)
    goals = [common * u.spec.pac for u in units]
    whole = []
    if len(buckets) == 1 and not initial and pac:
        shares = [remaining[0] * u.spec.pac / pac for u in units]
        whole = [math.floor(x) for x in shares]
        for x in sorted(range(len(units)), key=lambda x: whole[x] - shares[x])[:remaining[0] - sum(whole)]:
            whole[x] += 1
        goals = [n * buckets[0][0].module.pmax for n in whole]
    trackers = defaultdict(list)
    for j, (u, _k) in enumerate(slots):
        trackers[u.number].append(j)

    def even():
        """One homogeneous pool: try the proportional shares exactly, before backtracking.
        Bit t of a suffix means its remaining independent trackers can carry t modules.
        A tracker takes a batch of q equal strings. Prefer the batch closest to its share
        that still lets the other trackers finish. The usual leaf checks have the last word.
        """
        if not whole or not all(whole) or strategy != "serpentine" or any(u.optimized for u in units):
            return None
        module = buckets[0][0].module
        plans = []
        possible = []
        for u in units:
            total = remaining[0]
            if u.spec.dc_max_w and module.pmax:
                total = min(total, int((u.spec.dc_max_w + 1e-6) / module.pmax))
            suffix = 1
            rows = []
            for j in reversed(trackers[u.number]):
                budget.step()
                if (0, j) not in domains:
                    continue
                lengths, cap = domains[0, j]
                limit = u.spec._limit(u.spec.dc_max_per_mppt_w, slots[j][1] - 1)
                options = {0: (0, 0)}
                for n in lengths:
                    for q in range(1, min(cap, total // n) + 1):
                        if not limit or q * n * module.pmax <= limit + 1e-6:
                            options.setdefault(n * q, (n, q))
                rows.append((j, options, suffix))
                following = suffix
                for m in options:
                    suffix |= following << m
            plans.append(rows)
            possible.append(suffix & ((1 << (total + 1)) - 2))  # require at least one string per unit
        totals = whole
        if not all(bits >> n & 1 for bits, n in zip(possible, totals, strict=True)):
            totals = _closest_loads(possible, remaining[0], shares, budget)
            if not totals:
                return None
        for rows, total in zip(plans, totals, strict=True):
            while rows:
                count = len(rows)
                j, options, following = rows.pop()
                choices = [m for m in options if m <= total and (following >> (total - m)) & 1]
                take = min(choices, key=lambda m: (abs(m * count - total), not m, options[m][1], -m))
                if take:
                    n, q = options[take]
                    chosen.append((0, j, n, q, (), ((0, take),)))
                    total -= take
        budget.step()
        return materialize()

    def visit(depth=0):
        nonlocal spare
        budget.step(depth)
        if not any(remaining):
            result = materialize()
            if result and any(not powers[x - 1] for x in minimum):
                if spare is None:
                    spare = result
                return None
            return result
        if spare and sum(remaining) < sum(minimum[x] for x in minimum if not powers[x - 1]):
            return None
        state = (tuple(remaining), tuple(counts), tuple(owners),
                 tuple((i, j, n, q, sizes) for i, j, n, q, sizes, _allocation in chosen if slots[j][0].optimized))
        if state in failed:
            return None
        if not tracker_bound():
            failed.add(state)
            return None
        # First the pool with least electrical freedom. Never commit the scarce input to a flexible pool first.
        active = [i for i, n in enumerate(remaining) if n]
        i = min(active, key=lambda i: (freedom[i], -remaining[i], i))
        g = buckets[i][0]
        signature = _group_signature(g)
        seen_slots = set()
        # Prefer an idle unit, then a free tracker. Keep all other choices for backtracking.
        ordered = sorted(range(len(slots)), key=lambda x: (
            powers[slots[x][0].number - 1] / max(1.0, slots[x][0].spec.pac), slot_powers[x], x))
        for j in ordered:
            u, k = slots[j]
            if (i, j) not in domains:
                continue
            lengths, cap = domains[i, j]
            if strategy == "row_per_mppt" and counts[j] and owners[j] != ("row", i):
                continue
            # Equivalent empty trackers on the same unit need only one branch, unless explicitly targeted.
            equivalent = (u.number, tuple(lengths), cap, counts[j], owners[j],
                          tuple(u.spec.current_limit(k - 1, q) for q in range(1, cap + 1)),
                          tuple(domains.get((other, j)) for other in active),
                          u.spec.connector_current_limit(k - 1), u.spec.connector_isc_limit(k - 1),
                          u.spec._limit(u.spec.dc_max_per_mppt_w, k - 1))
            if not u.optimized and not g.target[1] and equivalent in seen_slots:
                continue
            seen_slots.add(equivalent)
            goal = goals[u.number - 1] - powers[u.number - 1]
            if not u.optimized and g.module.pmax and strategy != "row_per_mppt":
                # Share the remaining power among usable trackers. Try equal lengths first,
                # leaving enough modules for the shortest legal string on each of them.
                target = min(remaining[i], max(0, goal / g.module.pmax))
                free = sum(not counts[x] and (i, x) in domains for x in trackers[u.number])
                parallel = max(1, math.ceil(target / lengths[0]))
                strings = max(parallel, min(free, int(target / lengths[-1])))
                lengths = sorted(lengths, key=lambda n: abs(n * strings - target))
            for n in lengths:
                owner = ("row", i) if strategy == "row_per_mppt" else (*signature, n)
                if not u.optimized and owners[j] is not None and owners[j] != owner:
                    continue
                sources = ([i] + [other for other in active if other != i and (other, j) in domains
                                  and _group_signature(buckets[other][0]) == signature
                                  and n in domains[other, j][0]]) if strategy == "serpentine" else [i]
                room = min(cap - counts[j], sum(remaining[source] for source in sources) // n)
                counts_of = range(1, room + 1)
                if u.optimized or strategy == "row_per_mppt":
                    counts_of = sorted(counts_of, key=lambda c: abs(c * n * g.module.pmax - goal))
                for q in counts_of:
                    budget.step(depth)
                    if strategy == "row_per_mppt" and q * n != remaining[i]:
                        continue
                    current = q * g.module.imp
                    power = q * n * g.module.pmax
                    if not u.optimized and u.spec.imax_total and currents[u.number - 1] + current > u.spec.imax_total + 1e-9:
                        continue
                    limit = u.fixed.p_dc_max if u.optimized else u.spec.dc_max_w
                    if limit and powers[u.number - 1] + power > limit + 1e-6:
                        continue
                    limit = u.spec._limit(u.spec.dc_max_per_mppt_w, k - 1)
                    if limit and slot_powers[j] + power > limit + 1e-6:
                        continue
                    if (u.optimized and u.fixed.units > 1 and u.fixed.p_dc_max_unit
                            and slot_powers[j] + power > u.fixed.p_dc_max_unit + 1e-9):
                        continue
                    old_owner = owners[j]
                    owners[j] = owner
                    counts[j] += q
                    currents[u.number - 1] += current
                    powers[u.number - 1] += power
                    slot_powers[j] += power
                    result = None
                    for allocation in allocations(sources, q * n, depth):
                        for source, take in allocation:
                            remaining[source] -= take
                        for sizes in physical.get((i, j, n), ((),)):
                            budget.step(depth)
                            chosen.append((i, j, n, q, sizes, allocation))
                            result = visit(depth + 1)
                            chosen.pop()
                            if result is not None:
                                break
                        for source, take in allocation:
                            remaining[source] += take
                        if result is not None:
                            break
                    powers[u.number - 1] -= power
                    slot_powers[j] -= power
                    currents[u.number - 1] -= current
                    counts[j] -= q
                    owners[j] = old_owner
                    if result is not None:
                        return result
        failed.add(state)
        return None

    def allocations(sources, total, depth, prefix=()):
        """All ways to draw a homogeneous string batch from compatible destination pools.

        At least one module comes from the selected pool. Every full solution has such a first string, so
        this ordering removes permutations without forbidding a partly targeted string.
        """
        source = sources[0]
        rest = sources[1:]
        low = max(1 if not prefix else 0, total - sum(remaining[k] for k in rest))
        high = min(remaining[source], total)
        for take in range(high, low - 1, -1):
            budget.step(depth + len(prefix))
            allocation = prefix + ((source, take),)
            if not rest:
                if take == total:
                    yield allocation
            else:
                yield from allocations(rest, total - take, depth, allocation)

    try:
        result = even()
        if result is None:
            chosen.clear()
            result = visit() or spare
    except stringing.SearchStopped:
        out.search_complete = False
        out.search_reason = budget.reason
        result = None
    out.search_nodes = budget.nodes
    if result is not None:
        out.strings = result
        return True
    return False


def _optimizer_entry_variants(project, groups, cond, budget):
    """All compatible catalogue optimizer choices per unit; explicit hardware is a fixed constraint."""
    from meridiana.data import catalog
    entries = system.inverter_entries(project.energy)
    if not any(optimizers.fixed_voltage(e["record"]) and not e.get("optimizer") for e in entries):
        yield entries
        return
    records = catalog.search("optimizers", manufacturer="SolarEdge", limit=None)
    alternatives = []
    entry_indices = []
    for entry_index, entry in enumerate(entries):
        fixed = optimizers.fixed_voltage(entry["record"])
        options = [dict(entry, count=1)]
        if fixed is not None and not entry.get("optimizer"):
            options = []
            preferred = optimizers.suggest(groups[0].module, fixed, cond.t_min, profile_id=project.regulatory_profile) if groups else None
            for rec in records:
                opt = optimizers.Optimizer.from_record(rec)
                rules, _why = optimizers.rules_for(opt, fixed, profile_id=project.regulatory_profile)
                if rules is None:
                    continue
                for per in range(1, opt.per_unit + 1):
                    budget.step()
                    if any(all(c.ok for c in optimizers.module_checks(
                            g.module, opt, per, cond.t_min, fixed, profile_id=project.regulatory_profile)) for g in groups):
                        options.append(dict(entry, count=1, optimizer=rec, per_optimizer=per))
            options.sort(key=lambda item: (not (preferred and item["optimizer"] == preferred[0]
                                                and item["per_optimizer"] == preferred[1]),
                                           item["optimizer"].get("model", ""), item["per_optimizer"]))
            options = options or [dict(entry, count=1)]
        alternatives.extend([options] * entry["count"])
        entry_indices.extend([entry_index] * entry["count"])
    targeted = any(g.target[0] for g in groups)

    def built(indices):
        chosen = []
        for i, option in enumerate(indices):
            item = alternatives[i][option]
            if chosen and entry_indices[i] == entry_indices[i - 1] and \
                    {k: v for k, v in chosen[-1].items() if k != "count"} == \
                    {k: v for k, v in item.items() if k != "count"}:
                chosen[-1]["count"] += 1
            else:
                chosen.append(dict(item))
        return chosen

    # the same optimizers on every inverter first: mixing them comes only when none of those does it (R428)
    def key_of(item):
        return (item.get("optimizer") or {}).get("model"), item.get("per_optimizer")

    seen = set()
    for wanted in dict.fromkeys(key_of(item) for options in alternatives for item in options):
        budget.step()
        indices = []
        for options in alternatives:
            at = next((n for n, item in enumerate(options) if key_of(item) == wanted), None)
            if at is None:
                break
            indices.append(at)
        if len(indices) == len(alternatives):
            seen.add(tuple(indices))
            yield built(indices)
    for indices in itertools.product(*(range(len(options)) for options in alternatives)):
        budget.step()
        if indices in seen or (not targeted and any(entry_indices[i] == entry_indices[i - 1] and indices[i] < indices[i - 1]
                                                    for i in range(1, len(indices)))):
            continue
        yield built(indices)


def _needs_balance(preview, groups, settings):
    if unused(preview):
        return True
    if any(u.optimized for u in preview.units):
        return False
    series = int(settings.get("n_series") or 0)
    step = max(g.module.pmax for g in groups) * max(series, 1)
    if _ratio_spread(preview) > step / min(u.spec.pac for u in preview.units) + 1e-9:
        return True
    for u in preview.units:
        inputs = [preview.inputs[u.number, k] for k in range(1, u.inputs + 1)]
        used = [slot.power_w for slot in inputs if slot.used]
        if not series and len(groups) == 1 and any(
                not slot.used and slot.allowed and slot.series[0] and sum(used) >= (len(used) + 1) * slot.series[0] * step
                for slot in inputs):
            return True
        if used and max(used) - min(used) > step + 1e-6:
            return True
    return False


def _propose(units, groups, settings, cond, out, busy=None, loaded=None, lengths=None, owners=None,
             *, project=None, search=None, all_groups=None, families=True):
    budget = search if search is not None else stringing.SearchBudget()
    try:
        budget.step()
    except stringing.SearchStopped:
        out.search_complete, out.search_reason, out.search_nodes = False, budget.reason, budget.nodes
        out.left = [(g.sfid, pm.key, tuple(pm.centre)) for g in groups for pm in g.placed]
        out.notes.append(out.search_reason)
        return
    if families and project is not None and not out.strings and any(u.optimized for u in units):
        best = None
        best_valid, best_spread, tried_valid = False, 0.0, 0
        try:
            for entries in _optimizer_entry_variants(project, groups, cond, budget):
                candidate = copy.copy(project)
                candidate.energy = {**project.energy, "inverters": entries}
                choices = units_of(candidate, sum(len(g.placed) * g.module.pmax for g in groups),
                                   groups[0].module if groups else None, cond.t_min)
                for u, before in zip(choices, units, strict=True):
                    if u.choice is not None and before.choice is not None and before.choice.suggested:
                        u.choice.suggested = True
                trial = Plant(units=choices, entries=entries)
                # with a valid proposal at hand the others get a small share of the search: they only refine it
                share = budget.part(3000) if best_valid else budget
                _propose(choices, groups, settings, cond, trial, busy, loaded, lengths, owners,
                         project=candidate, search=share, all_groups=all_groups, families=False)
                if share is not budget:
                    budget.nodes += share.nodes
                if not trial.search_complete:
                    if best_valid:
                        break
                    if best is None or len(trial.left) < len(best.left):
                        best = trial
                    out.search_complete, out.search_reason = False, trial.search_reason
                    break
                valid = not trial.left and all(acceptable(s) for s in trial.strings)
                if valid and len(units) > 1:
                    # R428: the optimizers that let the power be shared best, the preferred ones on a tie; a few are enough
                    _check(candidate, all_groups or groups, cond, trial, None)
                    spread = _ratio_spread(trial)
                    if best is None or not best_valid or spread < best_spread - 1e-3:
                        best, best_valid, best_spread = trial, True, spread
                    tried_valid += 1
                    if tried_valid >= BALANCE_FAMILIES:
                        break
                elif valid:
                    best = trial
                    break
                elif not best_valid and (best is None or len(trial.left) < len(best.left)):
                    best = trial
        except stringing.SearchStopped:
            if not best_valid:
                out.search_complete, out.search_reason = False, budget.reason
        if best is not None:
            out.units, out.strings, out.left, out.entries = best.units, best.strings, best.left, best.entries
        else:
            out.left = [(g.sfid, pm.key, tuple(pm.centre)) for g in groups for pm in g.placed]
        out.search_nodes = budget.nodes
        if out.search_reason:
            out.notes.append(out.search_reason)
        return
    initial = list(out.strings)
    targets = {(g.sfid, pm.key): g.target for g in groups for pm in g.placed}

    def target_mismatch(run):
        if run.run >= 0:
            return False                 # Complete preserves the designer's existing connections.
        return any((target[0] and target[0] != run.inverter) or (target[1] and target[1] != run.mppt)
                   for sf, key, _centre in run.modules if (target := targets.get((sf, key))) is not None)

    # A uniform series length is only a shortcut. A valid but uneven preview is a fallback,
    # never a reason to skip the search for different lengths on independent trackers.
    best = None
    tries = ((settings, {**settings, "_unbalanced": True})
             if len(units) > 1 and any(u.optimized for u in units) else (settings,))
    for attempt in tries:
        preview = Plant(units=units, strings=list(initial))
        _propose_greedy(units, groups, attempt, cond, preview, busy, loaded, lengths, owners, profile_id=project.regulatory_profile)
        if project is not None and not preview.left and preview.strings:
            _number_strings(preview)
            _check(project, all_groups or groups, cond, preview, None)
            if not proposal_error(preview) and not any(map(target_mismatch, preview.strings)):
                if best is None or _ratio_spread(preview) < _ratio_spread(best):
                    best = preview
                if _needs_balance(preview, groups, settings):
                    continue
                try:
                    budget.step()
                except stringing.SearchStopped:
                    out.search_complete, out.search_reason = False, budget.reason
                else:
                    out.strings, out.search_nodes = preview.strings, budget.nodes
                    return
    try:
        if project is not None and _search_assignment(project, units, groups, settings, cond, out, budget, all_groups):
            return
    except stringing.SearchStopped:
        out.search_complete, out.search_reason, out.search_nodes = False, budget.reason, budget.nodes
    if best is not None:
        # A node limit on the optional balancing pass does not invalidate a complete,
        # checked solution. A user cancellation or a time limit still takes precedence.
        if (not out.search_complete and budget.nodes >= budget.limit and not unused(best)
                and not budget.expired() and not (budget.cancelled and budget.cancelled())):
            out.search_complete, out.search_reason = True, ""
        if out.search_complete:
            out.strings, out.search_nodes = best.strings, budget.nodes
            return
    # Keep the best-effort preview for an infeasible or interrupted request; it never proves a sizing candidate.
    out.strings = [s for s in preview.strings if not target_mismatch(s)]
    out.left = preview.left + [ref for s in preview.strings if target_mismatch(s) for ref in s.modules]
    if out.search_reason:
        out.notes.append(out.search_reason)


def _number_strings(out: Plant) -> None:
    """Each string's place on its input, from 1, in the order of the list."""
    seen: dict = defaultdict(int)
    for s in out.strings:
        if s.inverter and s.mppt:
            seen[(s.inverter, s.mppt)] += 1
            s.index = seen[(s.inverter, s.mppt)]
        else:
            seen[(0, 0)] += 1
            s.index = seen[(0, 0)]


def _missing_rating(out: Plant) -> bool:
    """Keep incomplete units in place so saved string assignments cannot move to another unit."""
    for unit in out.units:
        if unit.entry >= 0 and not unit.spec.pac:
            reason = InverterSpec.missing_power(unit.spec.model)
            source = unit.spec.source
            out.checks[unit.number] = [stringing.Check("pac_missing", unit_label(unit), False, reason,
                                                       source=source.ref or source.label)]
            out.notes.append(reason)
            out.search_complete = False
            out.search_reason = reason
    return not out.search_complete


def build(project, results: dict | None = None, groups: list | None = None, t_cell_max_year: float | None = None,
          t_min_year: float | None = None, p_dc_hourly=None, check: bool = True, p_dc_connected: bool = False,
          *, search=None, p_dc_by_inverter=None, exposure=None) -> Plant:
    """The plant of `project` on its layouts (`results`: sub-field id -> layout.Result) or on the energy job's
    groups (groups_from_arrays): the units, the strings (proposed, or the designer's), the modules in no string, and
    with `check` the checks at the conditions of the year (when given: its hottest cell, its lowest temperature, the
    DC power of each hour for the overload) or at the design ones. The corrections (a search on the IV curve for each
    group of modules in no string) come with the checks: without them nobody reads them (study 41, 08/11/2026)."""
    out, groups, s, cond = _skeleton(project, results, groups, t_cell_max_year, t_min_year, exposure)
    missing_rating = _missing_rating(out)
    if not groups or (missing_rating and out.auto):
        return out
    if out.auto:
        _propose(out.units, groups, s, cond, out, project=project, search=search)
    else:
        _runs(groups, s.get("runs") or [], out)
    _number_strings(out)
    apply_partial(project, out)
    if not any(u.checkable or u.optimized for u in out.units):
        out.notes.append(_missing_inverter())
    seen_entries: set = set()
    for u in out.units:
        if u.optimized and not u.checkable and u.entry not in seen_entries:
            seen_entries.add(u.entry)
            out.notes.append(u.choice.why if u.choice is not None else
                             _("{name}: none of SolarEdge's optimizers in the catalogue takes this module; choose one "
                               "in the Plant").format(name=u.name))
    _by_unit(groups, out)
    if missing_rating:
        _connect_inputs(out, {g.sfid: g.module for g in groups})
        return out
    if check:
        if out.left and registry.for_project(project).electrical().allow_auto:
            out.corrections = _corrections(out.units, groups, cond, out.strategy, out.left, profile_id=project.regulatory_profile)
        _check(project, groups, cond, out, p_dc_hourly, p_dc_connected, p_dc_by_inverter)
        if out.auto:
            _explain_proposal(project, groups, out, cond)
    return out


def _skeleton(project, results, groups, t_cell_max_year, t_min_year, exposure) -> tuple:
    """The plant before its strings: the groups, the units at the conditions, the settings of the strings."""
    if groups is None:
        groups = groups_of(project, results or {})
    p_stc = sum(len(g.placed) * g.module.pmax for g in groups)
    e = project.energy or {}
    s = e.get("strings") if (e.get("strings") or {}).__class__ is dict else {}
    s = s or {}
    cond = conditions(project, t_cell_max_year, t_min_year)
    module = groups[0].module if groups else None
    out = Plant(units=units_of(project, p_stc, module, cond.t_min), auto=bool(s.get("auto", False)) and registry.for_project(project).electrical().allow_auto,
                strategy=s.get("strategy") or schema.Strings.strategy, year=cond.year, t_cell_max=cond.t_cell_max,
                t_cell_cold=cond.t_cell_cold, t_min=cond.t_min, p_stc_w=p_stc, exposure=exposure)
    return out, groups, s, cond


def wired(project, results: dict | None = None, *, keep_empty: bool = False) -> Plant:
    """The units and the designer's strings on the layouts as `build` makes them, and nothing else: no notes, no
    modules sorted by unit, no corrections, no checks. What the 3D view needs to draw the strings and the optimizers
    (viewaids.string_segments: `build` cost it 93 ms a gesture, study 41). Strings proposed by Meridiana (`auto`) are
    `build`'s own."""
    out, groups, s, _cond = _skeleton(project, results, None, None, None, None)
    # A connection schedule must still show which inputs the designer
    # assigned when the last roof or all its modules have been removed.
    if not groups and (not keep_empty or out.auto):
        return out
    if out.auto:
        return build(project, results, groups=groups, check=False)
    _runs(groups, s.get("runs") or [], out)
    _number_strings(out)
    apply_partial(project, out)
    return out


# the designer's strings: the edits of the stringing by hand, as plain data (energy["strings"]["runs"])

def runs_of(plant: Plant) -> list[dict]:
    """The strings of a plant as the file keeps them."""
    return [{"inverter": s.inverter, "mppt": s.mppt, "modules": s.keys,
             **({"optimizer_group_sizes": list(s.optimizer_group_sizes)} if s.optimizer_group_sizes else {})}
            for s in plant.strings]


def input_reason(g, n, where, spec, cond, *, profile_id):
    """Minimum series length and first static obstacle for this module and inverter."""
    lo, hi = stringing.series_range(g.module, spec, cond.t_min, cond.t_cell_max, cond.t_cell_cold, profile_id=profile_id)
    if not lo:
        return lo, _("no series length of {module} fits the MPPT window {vmin} to {vmax} V within {vdc} V "
                  "(cell from {cold} to {hot} °C, lowest {tmin} °C)").format(
            module=g.module.model or where, vmin=number(spec.vmppt_min or 0, 0),
            vmax=number(spec.vmppt_max or 0, 0), vdc=number(stringing.voltage_limit(g.module, spec, profile_id=profile_id), 0),
            cold=number(cond.t_cell_cold, 0), hot=number(cond.t_cell_max, 0), tmin=number(cond.t_min, 0))
    elif n < lo:
        return lo, _("{group}: {n} modules, a string needs {lo} to {hi} in series (MPPT from {vmin} V, module "
                  "Vmp {vmp} V at {hot} °C of cell)").format(
            group=where, n=n, lo=lo, hi=hi, vmin=number(spec.vmppt_min or 0, 0),
            vmp=number(stringing.vmp_at(g.module, cond.t_cell_max), 1), hot=number(cond.t_cell_max, 0))
    elif not any(stringing.strings_allowed(g.module, spec, k, profile_id=profile_id) for k in range(spec.mppt_count or 1)):
        limits = [(spec.current_limit(k, 1), spec._limit(spec.iscmax_per_mppt, k))
                  for k in range(spec.mppt_count or 1)]
        return lo, _("{module}: no input takes even one string: the input current limits ({limits}) are below "
                  "the module's Imp {imp} A or Isc x 1.25 = {i} A").format(
            module=g.module.model or where, i=number(registry.get(profile_id).electrical().ki_default * g.module.isc, 2), imp=number(g.module.imp, 2),
            limits=", ".join(sorted({f"{number(a, 1) if a else '?'} / {number(b, 1) if b else '?'} A"
                                     for a, b in limits})))
    return lo, ""


def _explain_proposal(project, groups, out, cond):
    if out.search_complete:
        out.search_reason = proposal_error(out)
        if out.left and not out.search_reason:
            out.search_reason = _left_reason(project, groups, out, cond)


def _left_reason(project, groups, out, cond):
    if not any(u.checkable or u.optimized for u in out.units):
        return _missing_inverter()
    profile_id = project.regulatory_profile
    left = {(sf, key) for sf, key, _centre in out.left}
    for g in groups:
        if not any((g.sfid, pm.key) in left for pm in g.placed):
            continue
        candidates = [u for u in out.units if not g.target[0] or u.number == g.target[0]]
        causes = []
        for u in candidates:
            if u.optimized:
                causes.append(u.choice.why if u.choice else _("No SolarEdge optimizer takes this module on this inverter."))
            elif not u.checkable:
                causes.append(_missing_inverter())
            else:
                count = sum(len(other.placed) for other in groups if _group_signature(g) == _group_signature(other))
                causes.append(input_reason(g, count, g.name, u.spec, cond, profile_id=profile_id)[1])
        if causes and all(causes):
            return causes[0]
        return _insufficient_inputs(g)
    return _("No complete string proposal was found within the voltage, current and input limits.")


def _insufficient_inputs(g):
    return _("{name}: the compatible inputs cannot carry all its strings. Change the inverter or the "
             "input.").format(name=g.name)


def _missing_inverter():
    return _("Choose an inverter from the catalogue to check the strings: its MPPT window and currents are needed.")


def proposal(project, results: dict | None = None, groups: list | None = None, strategy: str = "",
             keep: list[dict] | None = None, t_cell_max_year: float | None = None, search=None,
             only: set | None = None) -> Plant:
    """Meridiana's strings as the file keeps them, made once when the designer asks («Propose the strings», PVsyst's
    «Auto Attribution»): every module laid in strings by `strategy` (the project's when ""), on the inputs as `build`
    spread them when the proposal was live. With `keep` (the designer's strings, «Complete») those stay as they are,
    first in the list, and only the modules in none of them are proposed: on the inputs that have no string first,
    then on those that take more; what does not fit stays out, and the checks say so. With `only` (R300, "<sub-field>/
    <key>" of the modules selected on the plan) the strings are made of those modules alone."""
    if not registry.for_project(project).electrical().allow_auto:
        reason = registry.for_project(project).text("auto_unavailable")
        return Plant(notes=[reason], search_complete=False, search_reason=reason)
    import dataclasses
    if groups is None:
        groups = groups_of(project, results or {})
    all_groups = groups
    e = project.energy or {}
    s = dict(e.get("strings") or {}) if (e.get("strings") or {}).__class__ is dict else {}
    if strategy:
        s["strategy"] = strategy
    cond = conditions(project, t_cell_max_year)
    p_stc = sum(len(g.placed) * g.module.pmax for g in groups)
    units = units_of(project, p_stc, groups[0].module if groups else None, cond.t_min)
    initial = Plant(units=units)
    if _missing_rating(initial):
        return initial
    if not all_groups:
        reason = _("No laid modules are available for string assignment.")
        return Plant(units=units, search_complete=False, search_reason=reason, notes=[reason])
    kept = [dict(r, modules=list(r.get("modules") or [])) for r in keep or [] if r.__class__ is dict]
    taken = {k for r in kept for k in r["modules"]}
    busy: dict = defaultdict(int)
    loaded: dict = defaultdict(float)
    lengths: dict = defaultdict(set)
    power = {f"{g.sfid}/{pm.key}": g.module.pmax for g in groups for pm in g.placed}
    signatures = {f"{g.sfid}/{pm.key}": (_module_key(g.module), *_orientation(pm))
                  for g in groups for pm in g.placed}
    owners = {}
    for r in kept:
        slot = (r.get("inverter", 0), r.get("mppt", 0))
        busy[slot] += 1
        loaded[slot] += sum(power.get(k, 0.0) for k in r["modules"])
        lengths[slot].add(len(r["modules"]))
        own = {signatures.get(key) for key in r["modules"]}
        sig = (*next(iter(own)), len(r["modules"])) if len(own) == 1 and None not in own else None
        owners[slot] = sig if slot not in owners or owners[slot] == sig else None
    if taken:
        groups = [dataclasses.replace(g, placed=[pm for pm in g.placed if f"{g.sfid}/{pm.key}" not in taken])
                  for g in groups]
        groups = [g for g in groups if g.placed]
    if only is not None:
        groups = [dataclasses.replace(g, placed=[pm for pm in g.placed if f"{g.sfid}/{pm.key}" in only]) for g in groups]
        groups = [g for g in groups if g.placed]
    out = Plant(units=units, strategy=s.get("strategy") or schema.Strings.strategy, year=cond.year,
                t_cell_max=cond.t_cell_max, t_cell_cold=cond.t_cell_cold, t_min=cond.t_min, p_stc_w=p_stc)
    if only is not None and groups and not any(u.optimized for u in units):
        ranges = [_series_range(g.module, u, cond, profile_id=project.regulatory_profile)
                  for g in groups for u in units if u.checkable]
        out.shortest = min((lo for lo, hi in ranges if hi), default=0)
    _runs(all_groups, kept, out)
    out.left = []
    if groups:
        _propose(units, groups, s, cond, out, dict(busy), dict(loaded), dict(lengths), owners,
                 project=project, search=search, all_groups=all_groups)
        _continue_on_faces(project, units, groups, all_groups, s, cond, out)
    _number_strings(out)
    apply_partial(project, out)
    _by_unit(all_groups, out)
    _check(project, all_groups, cond, out, None)
    _explain_proposal(project, groups, out, cond)
    return out


def propose(project, results: dict | None = None, groups: list | None = None, strategy: str = "",
            keep: list[dict] | None = None, t_cell_max_year: float | None = None) -> list[dict]:
    """Compatibility wrapper; asynchronous callers use proposal() to retain search diagnostics."""
    return runs_of(proposal(project, results, groups, strategy, keep, t_cell_max_year))


def unit_keys(energy: dict | None) -> list[tuple[int, int]]:
    """Each unit of the plant as (its entry in energy["inverters"], which one of the entry's count), in the order
    units_of numbers them."""
    return [(i, k) for i, item in _numbered_entries(energy) for k in range(item["count"])]


def renumber(runs: list[dict], before: list, after: list, moved: dict, *, subfields=()) -> list[dict]:
    """The strings' inverters after the list of the inverters changed (R118: the strings stay where they are):
    `before` and `after` the units as unit_keys gives them, `moved` an entry's place before -> after. A string keeps
    its inverter, the same one of the same entry, under its new number; one whose inverter is gone is on none (the
    checks say so). With no inverter chosen before or after (one sized by itself) nothing is renumbered."""
    if not before or not after:
        return [dict(r) for r in runs]
    number = {key: n + 1 for n, key in enumerate(after)}
    mapping = {n: number.get((moved.get(e, -1), k), 0) for n, (e, k) in enumerate(before, 1)}
    remap_targets(subfields, mapping)
    return renumber_runs(runs, mapping)


def assign_target(sf, inverter, mppt):
    """Keep the MPPT only while the sub-field has a destination inverter."""
    for key, value in (("inverter", inverter), ("mppt", mppt if inverter else 0)):
        if value:
            sf.params[key] = int(value)
        else:
            sf.params.pop(key, None)


def remap_targets(subfields, mapping):
    for sf in subfields:
        unit, mppt = _target(sf)
        if unit in mapping and mapping[unit] != unit:
            assign_target(sf, mapping[unit], mppt)


def _after_removal(number, removed):
    if number == removed:
        return 0
    return number - 1 if number > removed else number


def apply_removal(project, unit, entries, runs):
    """Apply the same deletion from the plan or the Plant panel, including sub-field assignments."""
    if entries is not None:
        numbers = {_target(sf)[0] for sf in project.subfields}
        remap_targets(project.subfields, {n: _after_removal(n, unit) for n in numbers})
        project.energy.pop("inverter", None)
        project.energy.pop("inverter_count", None)
        if entries:
            project.energy["inverters"] = entries
        else:
            project.energy.pop("inverters", None)
    project.energy["strings"] = touched(project.energy.get("strings"), runs)


def remove_unit(energy: dict | None, runs: list[dict], unit: int, strings: bool) -> tuple[list[dict] | None, list[dict]]:
    """The list of the inverters and the strings without inverter `unit` (R299): (the entries as format 8 writes them,
    the strings). The one of an entry of more goes by one, those after it take the number before. Its strings go with it
    with `strings`; without, they stay where they are on the roof, on no inverter (0: the checks say so, as for an
    inverter taken out of the list, R118) and their modules stay in them: the designer gives them another inverter, or
    Undo. With no inverter chosen (Meridiana's, sized by itself) there is none to take out: entries None."""
    keys = unit_keys(energy)
    entries = None
    if 0 < unit <= len(keys):
        entries = system.inverter_entries(energy)
        where = keys[unit - 1][0]
        if entries[where]["count"] > 1:
            entries[where]["count"] -= 1
        else:
            entries.pop(where)
    out = []
    for r in runs:
        r = dict(r, modules=list(r.get("modules") or []))
        inv = r.get("inverter", 0)
        if strings and inv == unit:
            continue
        if entries is not None and inv.__class__ is int and inv >= unit:
            r["inverter"] = _after_removal(inv, unit)
            if not r["inverter"]:
                r["mppt"] = 0
        out.append(r)
    return entries, out


def split_entries(energy: dict | None, unit: int) -> tuple[list[dict], int]:
    """The list of the inverters with the entry of unit `unit` split into entries of one each (R297: an inverter is
    named and ordered one by one, the file keeps entries of a model with a count): (the entries, the index of the
    unit's own entry; -1 when there is no such unit). The units keep their numbers: a split keeps the order."""
    keys = unit_keys(energy)
    entries = system.inverter_entries(energy)
    if not 0 < unit <= len(keys):
        return entries, -1
    where, k = keys[unit - 1]
    item = entries[where]
    if item["count"] <= 1:
        return entries, where
    parts = [dict(item, count=1) for _n in range(item["count"])]
    return entries[:where] + parts + entries[where + 1:], where + k


def rename_unit(energy: dict | None, unit: int, name: str) -> list[dict] | None:
    """The entries with unit `unit` called `name` (R297); None when there is no such unit. The strings keep their
    names: a name is a label, the number is the place."""
    entries, at = split_entries(energy, unit)
    if at < 0:
        return None
    entries[at] = dict(entries[at], name=str(name).strip())
    return entries


def move_unit(energy: dict | None, unit: int, position: int) -> tuple[list[dict] | None, dict]:
    """The entries with unit `unit` moved to `position` (from 0) among the units, and the map of every unit's number
    before -> after (R297, R308: the number of a string is its inverter's place, so the strings of the inverters moved
    are renumbered, `renumber_runs`). (None, {}) when there is no such unit or nothing moves."""
    keys = unit_keys(energy)
    if not 0 < unit <= len(keys):
        return None, {}
    entries = system.inverter_entries(energy)
    singles = [dict(entries[i], count=1) for i, _ in keys]
    order = list(range(len(singles)))
    position = max(0, min(int(position), len(singles) - 1))
    # A move across the rated/unrated boundary would be undone on reload.
    if bool(InverterSpec.nominal_w(singles[position]["record"])) != bool(InverterSpec.nominal_w(singles[unit - 1]["record"])):
        return None, {}
    if position == unit - 1:
        return None, {}
    order.pop(unit - 1)
    order.insert(position, unit - 1)
    mapping = {old + 1: new + 1 for new, old in enumerate(order)}
    return [singles[old] for old in order], mapping


def renumber_runs(runs: list[dict], mapping: dict) -> list[dict]:
    """The strings with their inverters' numbers changed by `mapping` (before -> after); a string on an inverter
    the map does not name stays as it is."""
    out = []
    for r in runs:
        r = dict(r, modules=list(r.get("modules") or []))
        inv = r.get("inverter", 0)
        if inv.__class__ is int and inv in mapping:
            r["inverter"] = mapping[inv]
            if not r["inverter"]:
                r["mppt"] = 0
        out.append(r)
    return out


def delete_run(runs: list[dict], index: int) -> list[dict]:
    """The strings without string `index`: its modules in no string."""
    return [dict(r, modules=list(r.get("modules") or [])) for i, r in enumerate(runs) if i != index]


def set_run(runs: list[dict], index: int, keys: list[str]) -> tuple[list[dict], list[int]]:
    """String `index` made of the modules `keys`, in their order (a string drawn again by hand); a module of another
    string is taken from it: the new runs and the indices of the strings that lost one."""
    out = [dict(r, modules=list(r.get("modules") or [])) for r in runs]
    grouping = None
    if out[index].get("optimizer_group_sizes"):
        keys = list(dict.fromkeys(keys))
        positions = {key: i for i, key in enumerate(keys)}
        physical = optimizers.module_groups(out[index]["modules"], max(out[index]["optimizer_group_sizes"]),
                                            out[index]["optimizer_group_sizes"])
        retained = [[key for key in group if key in positions] for group in physical]
        for group in retained:
            if len(group) > 1 and max(positions[k] for k in group) - min(positions[k] for k in group) != len(group) - 1:
                raise ValueError(_("The new string order separates modules of one physical optimizer. "
                                   "Keep each optimizer's modules together or edit its groups first."))
        membership = {key: group for group in retained for key in group}
        grouping = []
        at = 0
        while at < len(keys):
            size = len(membership.get(keys[at], [keys[at]]))
            grouping.append(size)
            at += size
    out[index]["modules"] = []
    if "optimizer_group_sizes" in out[index]:
        out[index]["optimizer_group_sizes"] = []
    out, robbed = add_modules(out, index, keys)
    if grouping is not None:
        out[index]["optimizer_group_sizes"] = grouping
    return out, robbed


def run_label(runs: list[dict], index: int) -> str:
    """The name of run `index` as String.label gives it once laid: inverter.input.place on the input."""
    if not 0 <= index < len(runs):
        return "?"
    inv, mppt = runs[index].get("inverter", 0), runs[index].get("mppt", 0)
    place = sum(1 for r in runs[:index + 1] if (r.get("inverter", 0), r.get("mppt", 0)) == (inv, mppt))
    return f"{inv}.{mppt}.{place}" if inv and mppt else f"?.{place}"


def touched(strings: dict | None, runs: list[dict]) -> dict:
    """energy["strings"] with the strings `runs` (the empty ones left out), the designer's: a proposal of before
    format 14 is no longer to be written down; the rest kept (the strategy and the modules in series of the next
    proposal). Optimizer groups that no longer split their string are made again (R442)."""
    out = {k: v for k, v in (strings or {}).items() if k != "auto"}
    out["runs"] = [regrouped(r) for r in runs if r.get("modules")]
    return out


def regrouped(run: dict) -> dict:
    """`run` with optimizer groups that split all its modules (R442): groups that do not (a string changed without
    them, «Optimizer groups must partition the string») are made again, in order, as large as the old largest."""
    sizes = run.get("optimizer_group_sizes")
    if not sizes:
        return run
    n = len(run.get("modules") or [])
    per = max((k for k in sizes if type(k) is int and k in (1, 2)), default=1)
    if all(type(k) is int and 1 <= k <= per for k in sizes) and sum(sizes) == n:
        return run
    return dict(run, optimizer_group_sizes=[min(per, n - i) for i in range(0, n, per)])


def laid_of(subfields, results: dict) -> tuple[set, set]:
    """What `realign` takes from a layout: the keys of the modules laid ("<sub-field>/<module>") in `results`
    (sub-field id -> its layout), less those the designer took out (`removed`), and the ids of the sub-fields whose
    layout is not in hand (none, or one that failed), whose keys stay."""
    laid, kept = set(), set()
    for sf in subfields:
        result = results.get(sf.id)
        if result is None or isinstance(result, Exception):
            kept.add(sf.id)
            continue
        removed = set(sf.removed)
        laid.update(f"{sf.id}/{m.key}" for m in result.modules if m.key not in removed)
    return laid, kept


def realign(runs: list[dict], laid: set, kept: set = frozenset()) -> tuple[list[dict], list[tuple[str, int, list]]]:
    """The strings on the modules laid (R442): each key not in `laid` taken out, the optimizer groups following
    (each physical optimizer keeps the modules left on it), a string left empty dropped. The keys of the sub-fields
    in `kept` (whose layout is not in hand) stay. The new runs and, for each string that lost modules, its label,
    how many and the sub-fields they were on."""
    out, gone = [], []
    for i, run in enumerate(runs):
        if run.__class__ is not dict:
            out.append(run)
            continue
        mods = list(run.get("modules") or [])
        keep = {k for k in mods if k in laid or str(k).partition("/")[0] in kept}
        lost = [k for k in mods if k not in keep]
        if not lost:
            out.append(run)
            continue
        new = dict(run, modules=mods)
        try:
            _filter_run_groups(new, keep)
        except ValueError:          # groups that did not split the string before: made again below
            new["modules"] = [k for k in mods if k in keep]
        new = regrouped(new)
        gone.append((run_label(runs, i), len(lost), sorted({str(k).partition("/")[0] for k in lost})))
        if new["modules"]:
            out.append(new)
    return out, gone


def materialize_optimizer_groups(runs: list[dict], state: Plant) -> list[dict]:
    """Make legacy implicit memberships explicit before a gesture can remove or reorder a module."""
    out = [dict(r, modules=list(r.get("modules") or [])) for r in runs]
    for r in out:
        unit = state.unit(r.get("inverter", 0))
        if unit is not None and unit.optimized and unit.choice is not None and not r.get("optimizer_group_sizes"):
            r["optimizer_group_sizes"] = [len(g) for g in optimizers.module_groups(r["modules"], unit.choice.per)]
    return out


def _filter_run_groups(run, keep):
    """Filter modules while retaining each occupied physical optimizer, never pairing formerly separate ones."""
    before = run["modules"]
    sizes = run.get("optimizer_group_sizes")
    if sizes:
        groups = optimizers.module_groups(before, max(sizes), sizes)
        run["optimizer_group_sizes"] = [n for g in groups if (n := sum(k in keep for k in g))]
    run["modules"] = [k for k in before if k in keep]


def add_modules(runs: list[dict], index: int, keys: list[str]) -> tuple[list[dict], list[int]]:
    """The modules `keys` at the end of string `index`, in their order; a module of another string is taken
    from it (said: the indices of the strings that lost one). A module already in string `index` stays where it
    is. Returns the new runs and those indices."""
    out = [dict(r, modules=list(r.get("modules") or [])) for r in runs]
    mine = out[index]["modules"]
    robbed: list[int] = []
    for key in keys:
        if key in mine:
            continue
        for i, r in enumerate(out):
            if i != index and key in r["modules"]:
                _filter_run_groups(r, set(r["modules"]) - {key})
                if i not in robbed:
                    robbed.append(i)
        mine.append(key)
        if "optimizer_group_sizes" in out[index]:
            out[index]["optimizer_group_sizes"] = [*out[index]["optimizer_group_sizes"], 1]
    return out, robbed


def remove_module(runs: list[dict], key: str) -> tuple[list[dict], int]:
    """The module `key` out of the string it is in: the new runs and that string's index (-1: in none)."""
    out = [dict(r, modules=list(r.get("modules") or [])) for r in runs]
    for i, r in enumerate(out):
        if key in r["modules"]:
            _filter_run_groups(r, set(r["modules"]) - {key})
            return out, i
    return out, -1


def cut_run(runs: list[dict], key: str, keep: str) -> tuple[list[dict], int]:
    """The string with module `key` made to start there (`keep` "from") or to end there ("to"): the modules cut off
    are left in no string. The new runs and that string's index (-1: `key` in none)."""
    out = [dict(r, modules=list(r.get("modules") or [])) for r in runs]
    for i, r in enumerate(out):
        mods = r["modules"]
        if key in mods:
            at = mods.index(key)
            _filter_run_groups(r, set(mods[at:] if keep == "from" else mods[:at + 1]))
            return out, i
    return out, -1


def optimizer_per(plant: Plant, s: String) -> int:
    """The modules on each optimizer of string `s` (1 or 2), 0 when its inverter has none."""
    u = plant.unit(s.inverter)
    return u.choice.per if u is not None and u.optimized and u.choice is not None else 0


def optimizers_of(plant: Plant, arrays: list):
    """The power optimizers of the year (simulate.Optimizers) from the plant's strings on the energy job's arrays: for
    each array the share of its modules in a string of optimizers and of those alone on one, the optimizers'
    efficiency (weighted by the modules) and the inverter's string voltage; each string of optimizers with its
    modules by array and the power it carries at most. None without optimizers. The optimizers on an inverter with
    MPPT (Huawei, Sungrow, Tigo TS4-A-O: R456) count by array as SolarEdge's, without a fixed string voltage (0) and
    without a power carried at most: the year's network computes them optimizer by optimizer."""
    from .simulate import ArrayOptimizers, Optimizers
    tracked = {u.number for u in (plant.units if plant is not None else [])
               if u.mlpe is not None and u.mlpe.family.function == "optimizer"}
    if plant is None or not (plant.optimized or tracked):
        return None
    where = {}
    for a in arrays:
        sfid = a.key.split(".")[0]
        for pm in a.placed:
            where[(sfid, pm.key)] = a.key
    count: dict = defaultdict(int)
    single: dict = defaultdict(int)
    eta: dict = defaultdict(float)
    about: dict = {}
    strings = []
    for s in plant.strings:
        u = plant.unit(s.inverter)
        if u is not None and u.number in tracked and s.modules:
            _count_mppt_optimizers(s, u, where, count, single, eta, about)
            continue
        if u is None or not u.optimized or u.choice is None or not s.modules:
            continue
        ch = u.choice
        try:
            physical = optimizers.module_groups(s.modules, ch.per, s.optimizer_group_sizes)
        except ValueError:
            continue
        counts: dict = defaultdict(int)
        for sf, k, _c in s.modules:
            key = where.get((sf, k))
            if key is not None:
                counts[key] += 1
        label = _("datasheet of {name}").format(name=ch.optimizer.name)
        if ch.suggested:
            label += " " + _("(proposed automatically)")
        for key, n in counts.items():
            count[key] += n
            eta[key] += n * ch.optimizer.eta
            about[key] = (u.fixed.v_string, ch.optimizer.name, Source("data", label, ch.optimizer.datasheet))
            if ch.per == 1:
                single[key] += n
        if ch.per > 1:
            for physical_group in physical:
                if len(physical_group) == 1:
                    key = where.get(physical_group[0][:2])
                    if key is not None:
                        single[key] += 1
        p_cont = s.plan.continuous_w if isinstance(s.plan, optimizers.OptimizedPlan) else (
            ch.rules.p_cont if ch.rules is not None else 0.0)
        strings.append((dict(counts), p_cont))
    out = Optimizers(strings=strings)
    for a in arrays:
        n = count.get(a.key, 0)
        if n and a.modules:
            v, name, source = about[a.key]
            out.arrays[a.key] = ArrayOptimizers(share=min(1.0, n / a.modules), single=min(1.0, single[a.key] / a.modules),
                                                eta=eta[a.key] / n, v_string=v, name=name, source=source)
    return out if out.arrays else None


def _count_mppt_optimizers(s: String, u: Unit, where: dict, count: dict, single: dict, eta: dict, about: dict) -> None:
    """optimizers_of for a string of optimizers on an inverter with MPPT: its modules by array, those alone on one; on
    part of the modules (R456) only those with one."""
    setup = u.mlpe
    mods = s.modules if s.optimized is None else [r for r in s.modules if f"{r[0]}/{r[1]}" in set(s.optimized)]
    try:
        physical = optimizers.module_groups(mods, setup.per, s.optimizer_group_sizes if s.optimized is None else None)
    except ValueError:
        return
    label = _("datasheet of {name}").format(name=setup.optimizer.name)
    for group in physical:
        for sf, k, _c in group:
            key = where.get((sf, k))
            if key is None:
                continue
            count[key] += 1
            eta[key] += setup.optimizer.eta
            about[key] = (0.0, setup.optimizer.name, Source("data", label, setup.family.datasheet))
            if len(group) == 1:
                single[key] += 1


def rated_power(units):
    """An incomplete list cannot establish the total AC rating or a DC/AC ratio."""
    return sum(u.spec.pac for u in units) if all(u.spec.pac for u in units) else 0.0


def dcac(plant: Plant) -> tuple[float, float | None]:
    """The plant's DC/AC ratio and the share of the year's energy its inverters cut, weighted by their DC power
    (None before the year is computed)."""
    ac = rated_power(plant.units)
    ratio = plant.p_stc_w / ac if ac else 0.0
    if not plant.clipping:
        return ratio, None
    dc: dict = {}
    for (n, _k), slot in plant.inputs.items():
        dc[n] = dc.get(n, 0.0) + slot.power_w
    total = sum(dc.get(n, 0.0) for n in plant.clipping)
    if total <= 0:
        return ratio, max(plant.clipping.values())
    return ratio, sum(loss * dc.get(n, 0.0) for n, loss in plant.clipping.items()) / total


def voltages(s: String) -> str:
    """What a string reaches against its limits (R57), in one line: its modules against the fewest and the most
    the input takes, the open-circuit voltage on the coldest morning against the maximum, the MPP voltage at the
    hottest and the coldest cell against the MPPT window."""
    p = s.plan
    n = len(s.modules)
    if p is None:
        return ngettext("{n} module", "{n} modules", n).format(n=n)
    if isinstance(p, optimizers.OptimizedPlan):
        return optimized_line(p)
    parts = []
    lo, hi = p.n_series_min, p.n_series_max
    if lo and n < lo:
        parts.append(_("{n} modules: {k} short of the {lo} the input needs").format(n=n, k=lo - n, lo=lo))
    elif hi and n > hi:
        parts.append(_("{n} modules: {k} over the {hi} the input takes").format(n=n, k=n - hi, hi=hi))
    elif lo and hi:
        parts.append(_("{n} modules (from {lo} to {hi})").format(n=n, lo=lo, hi=hi))
    else:
        parts.append(ngettext("{n} module", "{n} modules", n).format(n=n))
    v = stringing.voltage_readings(p)
    if v.uoc and v.limit:
        parts.append(_("Uoc cold {u} V of {lim} V").format(u=number(v.uoc, 0), lim=number(v.limit, 0)))
    if v.complete_mpp:
        parts.append(_("Umpp {hot}-{cold} V, window {lo}-{hi} V").format(
            hot=number(v.hot, 0), cold=number(v.cold, 0), lo=number(v.low, 0), hi=number(v.high, 0)))
    return " · ".join(parts)


def optimized_line(p: optimizers.OptimizedPlan) -> str:
    """What a string of optimizers reaches against SolarEdge's limits, in one line (the voltages' place, R57): its
    optimizers against the fewest and the most, its modules with two on an optimizer, its power against what may be
    connected and what it carries, the inverter's fixed string voltage."""
    from meridiana.i18n import number
    n, (lo, hi) = p.optimizers, p.opt_range
    if lo and n < lo:
        parts = [_("{n} optimizers: {k} short of the {lo} SolarEdge asks").format(n=n, k=lo - n, lo=lo)]
    elif hi and n > hi:
        parts = [_("{n} optimizers: {k} over the {hi} SolarEdge allows").format(n=n, k=n - hi, hi=hi)]
    else:
        parts = [_("{n} optimizers (from {lo} to {hi})").format(n=n, lo=lo, hi=hi)]
    if p.per > 1:
        parts.append(ngettext("{n} module", "{n} modules", p.n_series).format(n=p.n_series))
    limit = number(p.limit_w / 1000.0, 1) if p.limit_w != float("inf") else "∞"
    parts.append(_("{p} kW of {lim} kW, {c} kW carried").format(
        p=number(p.power_w / 1000.0, 1), lim=limit, c=number(p.continuous_w / 1000.0, 1)))
    parts.append(f"{number(p.v_string, 0)} V")
    return " · ".join(parts)


def new_run(runs: list[dict], inverter: int, mppt: int, keys: list[str]) -> tuple[list[dict], int]:
    """A new string on input `mppt` of inverter `inverter` with the modules `keys` (taken from the strings they
    were in): the new runs and its index."""
    out = [dict(r, modules=list(r.get("modules") or [])) for r in runs] + [
        {"inverter": int(inverter), "mppt": int(mppt), "modules": []}]
    out, _robbed = add_modules(out, len(out) - 1, keys)
    return out, len(out) - 1


def reversed_run(runs: list[dict], index: int) -> list[dict]:
    """String `index` the other way round: its first module becomes its end, where the drag goes on."""
    out = [dict(r, modules=list(r.get("modules") or [])) for r in runs]
    out[index]["modules"].reverse()
    if out[index].get("optimizer_group_sizes"):
        out[index]["optimizer_group_sizes"] = list(reversed(out[index]["optimizer_group_sizes"]))
    return out


def _runs(groups: list[Group], runs: list, out: Plant) -> None:
    """The designer's strings on today's layout: each key found among the modules laid, or lost."""
    laid = {}
    for g in groups:
        for pm in g.placed:
            laid[f"{g.sfid}/{pm.key}"] = (g.sfid, pm.key, tuple(pm.centre))
    seen: set = set()
    for i, run in enumerate(runs):
        if run.__class__ is not dict:
            continue
        mods, lost = [], []
        for key in run.get("modules") or []:
            if key in laid and key not in seen:
                mods.append(laid[key])
                seen.add(key)
            elif key not in laid:
                lost.append(key)
        inv, mppt = run.get("inverter", 0), run.get("mppt", 0)
        s = String(inv if inv.__class__ is int else 0, mppt if mppt.__class__ is int else 0, mods, run=i, lost=lost)
        s.optimizer_group_sizes = _kept_sizes(list(run.get("modules") or []), list(run.get("optimizer_group_sizes") or []),
                                              [f"{sf}/{k}" for sf, k, _c in mods])
        out.strings.append(s)
    out.left += [v for k, v in laid.items() if k not in seen]


def _kept_sizes(keys: list, sizes: list, taken: list) -> list:
    """The optimizer groups of a string whose modules `taken` are those of `keys` still laid (R442): each physical
    optimizer keeps the modules left on it; groups that did not split the string give way to the plain ones."""
    if not sizes or len(taken) == len(keys):
        return sizes if sum(sizes) == len(taken) else []
    try:
        groups = optimizers.module_groups(keys, max(sizes), sizes)
    except ValueError:
        return []
    left, out = set(taken), []
    for group in groups:
        n = 0
        for key in group:
            if key in left:
                left.discard(key)
                n += 1
        if n:
            out.append(n)
    return out


def _by_unit(groups: list[Group], out: Plant) -> None:
    """The modules in no string, by the inverter their sub-field sends them to, or the one the other strings of
    their sub-field went to; 0 when none."""
    of_sf: dict = {}
    for s in out.strings:
        if s.inverter and s.modules:
            of_sf.setdefault(s.modules[0][0], s.inverter)
    targets = {g.sfid: g.target[0] for g in groups}
    counts: dict = defaultdict(int)
    for sfid, _k, _c in out.left:
        unit = targets.get(sfid) or of_sf.get(sfid, 0)
        counts[unit if out.unit(unit) is not None else 0] += 1
    out.left_by_unit = dict(counts)


def _module_key(m: ModuleSpec) -> tuple:
    return (m.manufacturer, m.model, m.pmax, m.voc, m.isc, m.vmp, m.imp,
            m.beta_voc, m.max_system_voltage, m.max_series_fuse, m.parallel_protection_source)


_PLANS: dict = {}               # the checks of an input, kept by what they are made of (task 16d, step 7)
PLANS_KEPT = 512


def _plan(module: ModuleSpec, unit: Unit, k: int, n: int, strings: int, cond: Conditions, *, profile_id: str = "it") -> stringing.StringPlan:
    """stringing.plan for `strings` strings of `n` modules on input `k` of `unit`, kept by everything it reads:
    a change of the strings computes again only the inputs it touched (a few milliseconds each, four single-diode
    solutions), every other input takes the plan it had."""
    spec = unit.spec
    profile = registry.get(profile_id)
    declared = (module.declared_inputs, module.gamma_pmax, module.alpha_isc) if not profile.electrical().allow_auto else None
    key = ((profile.id, profile.revision, declared),
           (_module_key(module), module.beta_voc, module.max_series_fuse, module.max_system_voltage, module.imp),
           (spec.manufacturer, spec.model, spec.vdc_max, spec.vmppt_min, spec.vmppt_max, unit.inputs, spec.full_power_min, spec.full_power_max,
            tuple(spec.inputs_per_mppt or []),
            tuple(tuple(sorted(rule.items())) if isinstance(rule, dict) else () for rule in spec.imax_by_strings or []),
            tuple(spec.imax_per_input or []), tuple(spec.iscmax_per_input or []),
            tuple(spec.imax_per_mppt or ()), tuple(spec.iscmax_per_mppt or ())),
           k, n, strings, cond.t_min, cond.t_cell_max, cond.t_cell_cold, cond.cell_source.label,
           cond.t_min_source.label)
    with _LOCK:
        found = _PLANS.get(key)
    if found is not None:
        return found
    per = [0] * unit.inputs
    per[k - 1] = strings
    out = stringing.plan(module, spec, n, per, cond.t_min, cond.t_cell_max, t_min_source=cond.t_min_source,
                         t_cell_cold=cond.t_cell_cold, t_cell_source=cond.cell_source, profile_id=profile_id)
    with _LOCK:
        if len(_PLANS) >= PLANS_KEPT:
            _PLANS.clear()
        _PLANS[key] = out
    return out


def _connect_inputs(out, modules):
    """Index the saved wiring and its DC power even when an AC rating prevents a calculation."""
    for u in out.units:
        for k in range(u.inputs):
            out.inputs[(u.number, k + 1)] = Input(u.number, k + 1)
    for i, s in enumerate(out.strings):
        if s.lost:
            out.lost.append((s.label, list(s.lost)))
        slot = out.inputs.get((s.inverter, s.mppt))
        if slot is None:
            s.state, s.why = "fail", _("no input: choose an inverter's input for it")
            continue
        slot.strings.append(i)
        slot.power_w += _string_power(s, modules)


def _check(project, groups: list[Group], cond: Conditions, out: Plant, p_dc_hourly, p_dc_connected: bool = False,
           p_dc_by_inverter=None) -> None:
    modules = {g.sfid: g.module for g in groups}
    plans: dict = {}
    _connect_inputs(out, modules)
    for u in out.units:
        if u.optimized:
            _check_optimized(u, out, modules, cond, groups, profile_id=project.regulatory_profile)
    orientations = {(g.sfid, pm.key): _orientation(pm) for g in groups for pm in g.placed}
    for (unit_no, k), slot in out.inputs.items():
        unit = out.unit(unit_no)
        if unit.optimized:
            continue
        first = next((modules.get(out.strings[i].modules[0][0]) for i in slot.strings if out.strings[i].modules), None)
        module = first or next(iter(modules.values()))
        slot.allowed = _capacity(module, unit, k - 1, [], profile_id=project.regulatory_profile)
        if unit.checkable:
            slot.series = _series_range(module, unit, cond, profile_id=project.regulatory_profile)
        if not slot.strings:
            continue
        mine = [out.strings[i] for i in slot.strings]
        if not unit.checkable:
            slot.level = "warn"
            slot.why = _("to be checked: the inverter has no MPPT window (choose one from the catalogue)")
            for x in mine:
                x.state, x.why = "check", slot.why
            continue
        facings = [tuple(sorted({orientations[(sf, key)] for sf, key, _c in x.modules})) for x in mine if x.modules]
        # one string over more exposures is the check of faces.py (R433); this rule is of the parallel strings
        orientation_ok = bool(facings) and (len(facings) == 1 or all(len(f) == 1 and f == facings[0] for f in facings))
        module_types = {_module_key(modules[sf]) for x in mine for sf, _key, _c in x.modules}
        alike = len({len(x.modules) for x in mine}) <= 1 and len(module_types) <= 1 and orientation_ok
        extra: list = []
        if unit.mlpe is not None:
            # the optimizers' maker settles the parallel strings: lengths, count, orientations (R456)
            extra, settled = optimizer_strings.input_checks(unit.mlpe, [len(x.modules) for x in mine if x.modules],
                                                            facings, profile_id=project.regulatory_profile)
            if settled:
                orientation_ok = bool(facings)
                alike = len(module_types) <= 1 and not any(c.level == "fail" for c in extra)
        if not orientation_ok:
            slot.why = _("parallel strings must have the same orientation: this input mixes different orientations")
        elif not alike:
            slot.why = _("parallel strings must have the same length and module type")
        worst_input = "ok"
        for x in mine:
            if not x.modules:
                x.state, x.why = "fail", _("no module left in it")
                worst_input = "fail"
                continue
            m = modules[x.modules[0][0]]
            n = len(x.modules)
            key = (unit_no, k, n, _module_key(m), len(mine))
            if key not in plans:
                plans[key] = _plan(m, unit, k, n, len(mine), cond, profile_id=project.regulatory_profile)
            p = plans[key]
            mixed = x.optimized is not None and len(x.optimized) < n
            if unit.mlpe is not None and not mixed:
                window = stringing.series_range(m, unit.spec, cond.t_min, cond.t_cell_max, cond.t_cell_cold, profile_id=project.regulatory_profile)
                p = optimizer_strings.adapt_plan(p, unit.mlpe, m, n, x.optimizer_group_sizes or None, cond.t_min,
                                                 window, extra, _string_power(x, modules), profile_id=project.regulatory_profile)
            elif unit.mlpe is not None and x.optimized:
                # R456: optimizers on some of its modules, sized as without them, by the maker's rules of partial use
                planes = {orientations[(sf, key)] for sf, key, _c in x.modules}
                p = dataclasses.replace(p, checks=list(p.checks)
                                        + optimizer_strings.module_checks(unit.mlpe, m, unit.mlpe.per, cond.t_min, profile_id=project.regulatory_profile)
                                        + optimizer_strings.pairing_checks(unit.mlpe)
                                        + optimizer_strings.partial_checks(unit.mlpe, n, len(x.optimized), len(planes),
                                                                           len(mine)))
            slot.plan = slot.plan or p
            x.plan = p
            bad = [c for c in p.checks if c.level == "fail"]
            warn = [c for c in p.checks if c.level == "warn" or (c.level == "info" and not c.ok)]
            if bad:
                x.state, x.why = "fail", "; ".join(f"{c.label}: {c.detail}" for c in bad)
            elif warn or not alike or x.lost:
                x.state = "check"
                x.why = "; ".join([f"{c.label}: {c.detail}" for c in warn]
                                  + ([slot.why] if slot.why else [])
                                  + ([_("{n} of its modules are no longer laid").format(n=len(x.lost))] if x.lost
                                     else []))
            else:
                x.state, x.why = "ok", _("every check passed")
            worst_input = max(worst_input, {"ok": "ok", "check": "warn", "fail": "fail"}[x.state],
                              key=("ok", "warn", "fail").index)
        slot.level = worst_input
    # the inverters
    entries = system.inverter_entries(project.energy)
    total = sum(slot.power_w for slot in out.inputs.values())
    for u in out.units:
        checks = []
        name = unit_label(u)
        dc = sum(slot.power_w for (n, _k), slot in out.inputs.items() if n == u.number)
        if not u.optimized:
            limits = [(name, dc, u.spec.dc_max_w)]
            for k in range(u.inputs):
                limit = u.spec._limit(u.spec.dc_max_per_mppt_w, k)
                if limit:
                    limits.append((f"{name} MPPT {k + 1}", out.inputs[u.number, k + 1].power_w, limit))
            for where, watts, limit in limits:
                if limit and watts > limit + 1e-6:
                    checks.append(stringing.Check(
                        "dc_max", f"{where}: " + _("Maximum DC power"), False,
                        _("{p} W of {lim} W at STC").format(p=number(watts, 0, grouping=True),
                                                           lim=number(limit, 0, grouping=True)), "", u.spec.source.ref))
        if not u.optimized and u.spec.imax_total:
            current = sum(max(modules[sf].imp for sf, _key, _c in x.modules)
                          for x in out.strings if x.inverter == u.number and x.modules
                          and (x.inverter, x.mppt) in out.inputs)
            checks.append(stringing.Check(
                "imp_total", _("{name}: total DC operating current").format(name=name), True,
                _("{i} A across the MPPTs, total limit {limit} A; per-MPPT limits are checked separately.").format(
                    i=number(current, 1), limit=number(u.spec.imax_total, 1)),
                "warn" if current > u.spec.imax_total else "ok", u.spec.source.ref))
        if dc > 0:
            checks.append(stringing.Check("dcac", _("{name}: DC/AC ratio").format(name=name), True,
                                          _("{dc} kWp on {ac} kW: {r}").format(dc=number(dc / 1000, 2),
                                                                              ac=number(u.spec.pac / 1000, 1),
                                                                              r=number(dc / u.spec.pac, 2)), "info"))
            if p_dc_by_inverter is not None and u.number in p_dc_by_inverter:
                import numpy as np
                loss = stringing.overload_loss(np.asarray(p_dc_by_inverter[u.number], dtype=float), u.spec.pac, u.spec.eta)
                out.clipping[u.number] = loss
                checks.append(stringing.overload_check(name, loss))
            elif p_dc_by_inverter is None and p_dc_hourly is not None and total > 0 and out.p_stc_w > 0:
                import numpy as np
                share = dc / (total if p_dc_connected else out.p_stc_w)
                loss = stringing.overload_loss(np.asarray(p_dc_hourly, dtype=float) * share, u.spec.pac, u.spec.eta)
                out.clipping[u.number] = loss
                checks.append(stringing.overload_check(name, loss))
            powers = [slot.power_w for (n, _k), slot in sorted(out.inputs.items()) if n == u.number]
            balance = stringing.imbalance_check(name, powers)
            if balance is not None:
                checks.append(balance)
        if u.optimized:
            checks += _optimized_unit_checks(u, out, modules, dc)
        if u.mlpe is not None:
            strings = [x for x in out.strings if x.inverter == u.number and x.modules]
            checks += optimizer_strings.unit_checks(name, u.mlpe, [_string_power(x, modules) for x in strings])
            if u.partial is not None:
                checks += optimizer_strings.deployment_checks(u.mlpe, strings)
        elif not u.optimized and 0 <= u.entry < len(entries) and entries[u.entry].get("optimizer"):
            entry = entries[u.entry]
            if optimizers.incompatible_brand(entry["optimizer"], entry.get("record")):
                detail = _("{name}: SolarEdge's optimizers work only with a SolarEdge inverter.").format(name=name)
                checks.append(stringing.Check("mlpe_rules", name, False, detail))
            else:
                checks.append(stringing.Check("mlpe_rules", name, False, _("to be checked"), "warn"))
        out.checks[u.number] = checks
    _check_partial_fixed(project, out)
    _check_faces(project, groups, out)


def _string_power(x: String, modules: dict) -> float:
    return sum(modules[sf].pmax for sf, _k, _c in x.modules if sf in modules)


def _check_optimized(unit: Unit, out: Plant, modules: dict, cond: Conditions, groups: list[Group], *, profile_id: str = "it") -> None:
    """The strings of an inverter with optimizers, input (Synergy unit) by input: each string's plan by SolarEdge's
    table for its optimizer and this inverter (energy/optimizers.py), its state as the traffic light reads it."""
    ch = unit.choice
    orientations = {(g.sfid, pm.key): _orientation(pm) for g in groups for pm in g.placed}
    for k in range(1, unit.inputs + 1):
        slot = out.inputs[(unit.number, k)]
        if ch is not None and ch.rules is not None:
            slot.series = (ch.rules.opt_min, ch.rules.opt_max)
        slot.allowed = unit.fixed.pairs
        mine = [out.strings[i] for i in slot.strings]
        if not mine:
            continue
        if ch is None or ch.rules is None:
            excluded = ch is not None and optimizers.exclusion_source(ch.optimizer, unit.fixed)
            for x in mine:
                x.state = "fail" if excluded else "check"
                x.why = ch.why if ch is not None else _("to be checked: no optimizer chosen that takes this module")
            slot.level = "fail" if excluded else "warn"
            continue
        powers = [_string_power(x, modules) for x in mine if x.modules]
        spread = (max(powers) - min(powers)) if powers else 0.0
        worst = "ok"
        for x in mine:
            if not x.modules:
                x.state, x.why = "fail", _("no module left in it")
                worst = "fail"
                continue
            m = modules[x.modules[0][0]]
            try:
                pairs = optimizers.module_groups(x.modules, ch.per, x.optimizer_group_sizes)
                p = optimizers.string_plan(m, ch.optimizer, ch.per, unit.fixed, ch.rules, len(x.modules), len(mine),
                                           spread, cond.t_min, cond.t_min_source, _string_power(x, modules),
                                           group_sizes=x.optimizer_group_sizes, profile_id=profile_id)
            except ValueError as error:
                x.state, x.why = "fail", _("Invalid optimizer grouping: {why}").format(why=str(error))
                worst = "fail"
                continue
            if len({orientations[(sf, key)] for sf, key, _c in x.modules}) > 1:
                p.checks.append(stringing.Check(
                    "opt_orientations", _("Different orientations or tilts in the same string"), True,
                    _("SolarEdge allows a string across several roof planes, but it can lose additional energy. "
                      "The hourly model applies documented optimizer voltage and current limits; proprietary "
                      "control dynamics are not simulated."), "warn",
                    f"{optimizers.SINGLE}, p. 1"))
            # A manual string may use several module types on separate optimizers. Check all types, not just
            # the first one; a mixed pair is rejected below because its shared input needs identical modules.
            checked = set()
            for pair in pairs:
                for sf, _key, _c in pair:
                    spec = modules[sf]
                    signature = (_module_key(spec), len(pair))
                    if signature not in checked:
                        p.checks.extend(optimizers.module_checks(spec, ch.optimizer, len(pair), cond.t_min, unit.fixed, profile_id=profile_id))
                        checked.add(signature)
            mixed = [j + 1 for j, pair in enumerate(pairs)
                     if len({(_module_key(modules[sf]), orientations[(sf, key)]) for sf, key, _c in pair}) > 1]
            if mixed:
                p.checks.append(stringing.Check(
                    "opt_pair_geometry", _("Modules on the same optimizer: type, orientation and tilt"), False,
                    _("Optimizer positions {positions}: modules on one optimizer must have the same type, "
                      "orientation and tilt. Pairs follow the order of modules in the string.").format(
                          positions=", ".join(str(j) for j in mixed)), "fail", optimizers.MULTIPLE + ", p. 1"))
            x.plan = p
            slot.plan = slot.plan or p
            bad = [c for c in p.checks if c.level == "fail"]
            warn = [c for c in p.checks if c.level == "warn" or (c.level == "info" and not c.ok)]
            if bad:
                x.state, x.why = "fail", "; ".join(f"{c.label}: {c.detail}" for c in bad)
            elif warn or x.lost:
                x.state = "check"
                x.why = "; ".join([f"{c.label}: {c.detail}" for c in warn]
                                  + ([_("{n} of its modules are no longer laid").format(n=len(x.lost))] if x.lost
                                     else []))
            else:
                x.state, x.why = "ok", _("every check passed")
            worst = max(worst, {"ok": "ok", "check": "warn", "fail": "fail"}[x.state], key=("ok", "warn", "fail").index)
        slot.level = worst


def _optimized_unit_checks(unit: Unit, out: Plant, modules: dict, dc_w: float) -> list:
    """The checks of an inverter with optimizers beyond its strings: which optimizers (proposed, or not fitting), for
    each Synergy unit the difference between its strings, for the inverter its maximum DC power and the least of the
    commercial ones, the Home Hub's 1:1."""
    ch = unit.choice
    name = unit_label(unit)
    if ch is None:
        return [stringing.Check("opt_none", _("{name}: power optimizers").format(name=name), False,
                                _("none of SolarEdge's optimizers in the catalogue takes this module: choose one"), "",
                                optimizers.RES)]
    found = []
    if ch.rules is None:
        exclusion = optimizers.exclusion_source(ch.optimizer, unit.fixed)
        found.append(stringing.Check("opt_rules", _("{name}: the optimizers and the inverter").format(name=name),
                                     False, ch.why, "fail" if exclusion or not ch.optimizer.series else "warn",
                                     exclusion or ch.optimizer.datasheet))
    elif ch.suggested:
        found.append(stringing.Check(
            "opt_suggested", _("{name}: power optimizers").format(name=name), True,
            ngettext("{opt}, {n} module on each, proposed automatically: choose them in the Plant to confirm",
                     "{opt}, {n} modules on each, proposed automatically: choose them in the Plant to confirm",
                     ch.per).format(opt=ch.optimizer.name, n=ch.per), "info", ch.rules.source))
    for k in range(1, unit.inputs + 1):
        slot = out.inputs[(unit.number, k)]
        mine = [out.strings[i] for i in slot.strings if out.strings[i].modules]
        where = name if unit.inputs == 1 else _("{name}, Synergy unit {k}").format(name=name, k=k)
        valid = []
        counts = []
        for x in mine:
            try:
                counts.append(len(optimizers.module_groups(x.modules, ch.per, x.optimizer_group_sizes)))
            except ValueError:
                continue
            valid.append(x)
        found += optimizers.unit_checks(where, unit.fixed, ch.optimizer, ch.per,
                                        [_string_power(x, modules) for x in valid], counts, 0.0, ch.rules)
    found += optimizers.unit_checks(name, unit.fixed, ch.optimizer, ch.per, [], [], dc_w, ch.rules)
    return found


def input_name(unit, k: int) -> str:
    """An input as the Plant names it: «Input 2» of an inverter with MPPT, «Synergy unit 2» of a SolarEdge inverter
    with Synergy units, «Strings» of a SolarEdge inverter with one DC bus (task 22)."""
    if not unit.optimized:
        return _("MPPT {k}").format(k=k)
    return _("Synergy unit {k}").format(k=k) if unit.inputs > 1 else _("Strings")


# R456, answer 6 (Daniel, 06/11/2026: «sì, parziale più avanti, Meridio deve saperlo»): optimizers on some modules only

def partial_keys(energy: dict | None) -> tuple:
    """The modules ("sub-field/key") with an optimizer when only some have one, as the file keeps them."""
    strings = (energy or {}).get("strings")
    raw = strings.get(PARTIAL) if strings.__class__ is dict else None
    return tuple(k for k in raw if k.__class__ is str) if isinstance(raw, list) else ()


def admits_partial(unit: Unit | None) -> bool:
    """Whether the optimizers of `unit` may go on part of its modules by their maker's documents (Huawei SUN2000-P
    and PA0, Tigo TS4-A-O: optimizer_rules.json, «partial»); never SolarEdge's (an inverter at a fixed string voltage)."""
    return (unit is not None and unit.mlpe is not None and unit.mlpe.family.function == "optimizer"
            and unit.mlpe.family.partial == "conditions")


def apply_partial(project, out: Plant) -> None:
    """Which modules carry an optimizer: on an inverter with MPPT whose strings name some modules of
    energy["strings"]["optimized"], only those (each string's `optimized`, the unit's `partial`); every other inverter as
    before, an optimizer on every module of its strings."""
    keys = set(partial_keys(project.energy if project is not None else None))
    for u in out.units:
        u.partial = None
    for x in out.strings:
        x.optimized = None
    if not keys:
        return
    for u in out.units:
        if u.mlpe is None:
            continue
        mine = [x for x in out.strings if x.inverter == u.number]
        if any(k in keys for x in mine for k in x.keys):
            u.partial = tuple(sorted(k for x in mine for k in x.keys if k in keys))
            for x in mine:
                x.optimized = tuple(k for k in x.keys if k in keys)


def module_optimized(unit: Unit | None, sfid: str, key: str) -> bool:
    """Whether a module of a string of `unit` sits on an optimizer that keeps it at its maximum power point."""
    if unit is None:
        return False
    if unit.optimized:
        return True
    if unit.mlpe is None or unit.mlpe.family.function != "optimizer":
        return False
    return unit.partial is None or f"{sfid}/{key}" in unit.partial


def _check_partial_fixed(project, out: Plant) -> None:
    """Modules named without an optimizer on an inverter at a fixed string voltage (SolarEdge): not admitted, every module
    on one (the inverters «progettato specificamente per il funzionamento con ottimizzatori di potenza», at a fixed string
    voltage: SE25K-SE33.3K, Italian datasheet p. 1; the string lengths are counted in optimizers, DS-000105-IT p. 3 and
    DS-000205-EU p. 3; no SolarEdge document of the archive admits a module without one). The year counts one on each."""
    keys = set(partial_keys(project.energy if project is not None else None))
    if not keys:
        return
    for x in out.strings:
        u = out.unit(x.inverter)
        if u is None or not u.optimized or x.plan is None:
            continue
        named = [k for k in x.keys if k in keys]
        if not named or len(named) == len(x.keys):
            continue
        check = registry.for_project(project).partial_fixed_check(x)
        if check is None:
            continue
        x.plan = dataclasses.replace(x.plan, checks=list(x.plan.checks) + [check])
        x.why = "; ".join(w for w in (x.why if x.state == "fail" else "", f"{check.label}: {check.detail}") if w)
        x.state = "fail"


def _check_faces(project, groups: list, out: Plant) -> None:
    """R433: every string over more than one face or exposure is said, with the estimate of what its exposures cost
    (faces.py); its traffic light at least yellow."""
    out.crossings = []
    if project is None or not out.strings:
        return
    face_of = faces.faces_of(project)
    orientations = {(g.sfid, pm.key): _orientation(pm) for g in groups for pm in g.placed}
    for i, x in enumerate(out.strings):
        if len(x.modules) < 2:
            continue
        unit = out.unit(x.inverter)
        c = faces.crossing(project, i, x.label, x.modules, orientations, face_of,
                           lambda sf, k, unit=unit: module_optimized(unit, sf, k), out.exposure, by_hand=x.run >= 0)
        if c is None:
            continue
        out.crossings.append(c)
        source = _("Daniel's rule of 05/11/2026 (R433)")
        if unit is not None and unit.optimized:
            source += "; " + _("SolarEdge, Single String Design Guidelines v1.1, p. 1: a string over more faces loses more")
        title = (_("String {label}: over more than one face") if len(c.faces) > 1 else
                 _("String {label}: modules with different exposures")).format(label=x.label)
        check = stringing.Check(faces.KEY, title, True, faces.detail(c), faces.level(c), source)
        if x.plan is not None:
            x.plan = dataclasses.replace(x.plan, checks=list(x.plan.checks) + [check])
        if check.level != "warn":
            continue
        if x.state == "ok":
            x.state, x.why = "check", f"{check.label}: {check.detail}"
        elif x.state == "check":
            x.why = "; ".join(w for w in (x.why, f"{check.label}: {check.detail}") if w)


def _continue_on_faces(project, units: list, groups: list, all_groups: list, s: dict, cond: Conditions,
                       out: Plant) -> None:
    """R433 in the proposal: the modules of one building left out because their face alone makes no string go on over
    its other faces, face after face along the strategy's path, when the inverter has optimizers that keep each module at
    its maximum power point, or without them when the designer asked (energy["strings"]["across_faces"]); never
    between buildings, never with another module. Only strings that pass the checks are kept (the warning of the faces
    is one of the CONDITIONS)."""
    left = {(sf, k) for sf, k, _c in out.left}
    if not left or not groups:
        return
    face_of = faces.faces_of(project)
    strategy = s.get("strategy") or schema.Strings.strategy
    plain_too = bool(s.get(ACROSS))
    by_building: dict = defaultdict(list)
    for g in groups:
        f = face_of.get(g.sfid)
        if f is None or not f.building:
            continue
        rest = [pm for pm in _path(g.placed, strategy) if (g.sfid, pm.key) in left]
        if rest:
            by_building[f.building].append((g, f, rest))
    used: dict = defaultdict(int)
    loads: dict = defaultdict(float)
    power = {(g.sfid, pm.key): g.module.pmax for g in all_groups for pm in g.placed}
    for x in out.strings:
        used[(x.inverter, x.mppt)] += 1
        loads[(x.inverter, x.mppt)] += sum(power.get((sf, k), 0.0) for sf, k, _c in x.modules)
    made = []
    for _b, parts in by_building.items():
        if len({f.pitch for _g, f, _r in parts}) < 2:
            continue
        if len({_module_key(g.module) for g, _f, _r in parts}) > 1:
            continue
        module = parts[0][0].module
        pairs = [(g, pm) for g, _f, rest in parts for pm in rest]
        for unit in units:
            if not pairs:
                break
            tracked = unit.optimized or (unit.mlpe is not None and unit.mlpe.family.function == "optimizer")
            if not (tracked or plain_too) or not unit.checkable:
                continue
            if unit.optimized:
                if any(c.level == "fail" for c in optimizers.module_checks(
                        module, unit.choice.optimizer, unit.choice.per, cond.t_min, unit.fixed, profile_id=project.regulatory_profile)):
                    continue
                slots = [(unit.number, k + 1) for k in range(unit.inputs)]
                for n in _optimized_sizes(len(pairs), unit, module.pmax, len(slots)):
                    chunk, pairs = pairs[:n], pairs[n:]
                    slot = min(slots, key=lambda sl: (loads[sl] / max(1.0, unit.fixed.unit_pac), sl))
                    loads[slot] += n * module.pmax
                    made.append(String(slot[0], slot[1], [(gg.sfid, pm.key, tuple(pm.centre)) for gg, pm in chunk]))
                continue
            lo, hi = _series_range(module, unit, cond, profile_id=project.regulatory_profile)
            if not hi:
                continue
            for k in range(unit.inputs):
                slot = (unit.number, k + 1)
                if used[slot] or _capacity(module, unit, k, [], profile_id=project.regulatory_profile) < 1:
                    continue
                n = next((m for m in range(min(hi, len(pairs)), lo - 1, -1) if _length_allowed(unit, m)), 0)
                if not n:
                    break
                chunk, pairs = pairs[:n], pairs[n:]
                used[slot] += 1
                made.append(String(slot[0], slot[1], [(gg.sfid, pm.key, tuple(pm.centre)) for gg, pm in chunk]))
    if not made:
        return
    trial = Plant(units=out.units, strings=list(out.strings) + made)
    _number_strings(trial)
    apply_partial(project, trial)
    _check(project, all_groups, cond, trial, None)
    kept = [x for x in trial.strings[len(out.strings):] if acceptable(x)]
    if not kept:
        return
    taken = {(sf, k) for x in kept for sf, k, _c in x.modules}
    out.strings += [String(x.inverter, x.mppt, x.modules) for x in kept]
    out.left = [r for r in out.left if (r[0], r[1]) not in taken]


def shaded_keys(project, results: dict) -> list[str]:
    """The modules the obstacles shade in the design window of their sub-field (system.shadow_exclusions: the shadows
    the layout keeps out of with «out of the obstacles' shadows»), more than 2 % of a module: where the automatic choice
    puts the optimizers when only some modules have one (R456)."""
    from shapely.geometry import Polygon
    out = []
    for sf in project.subfields:
        r = results.get(sf.id)
        if not sf.filled or r is None or isinstance(r, Exception) or not r.modules:
            continue
        shade = [Polygon(e.ring, e.holes or None) for e in system.shadow_exclusions(project, sf, sf.layout_params(profile_id=project.regulatory_profile).window)]
        shade = [g for g in shade if g.is_valid and not g.is_empty]
        if not shade:
            continue
        for pm in r.modules:
            q = Polygon(pm.corners)
            if q.area > 0 and any(q.intersection(g).area > 0.02 * q.area for g in shade):
                out.append(f"{sf.id}/{pm.key}")
    return out


def optimized_after(project, results: dict, keys, on: bool, only: bool = False) -> tuple[list[str] | None, str]:
    """energy["strings"]["optimized"] after putting (`on`) or taking off the optimizers of the modules `keys` (R456),
    with what to tell the designer; None when nothing changes. With `only` the optimizers of each inverter touched go
    on those modules alone (the automatic choice on the modules in the shade). Only the strings of inverters whose
    optimizers admit it (admits_partial); an inverter whose every module has one again is back to the plain case (no key
    of it kept)."""
    state = build(project, results, check=False)
    keys = set(keys)
    current = set(partial_keys(project.energy))
    out, touched, refused = set(current), [], []
    for u in state.units:
        mine = [k for x in state.strings if x.inverter == u.number for k in x.keys]
        asked = keys.intersection(mine)
        if not asked:
            continue
        if not admits_partial(u):
            refused.append(u)
            continue
        base = set(mine) if u.partial is None else current.intersection(mine)
        base = set(asked) if only else base | asked if on else base - asked
        out -= set(mine)
        if base and base != set(mine):
            out |= base
        touched.append(u)
    if refused and not touched:
        u = refused[0]
        name = u.mlpe.optimizer.name if u.mlpe is not None else (u.choice.optimizer.name if u.choice else "")
        why = (_("{name}: no optimizer on its inverter").format(name=u.name) if not name else
               _("{name}: its maker does not admit optimizers on some modules only").format(name=name))
        return None, why
    if not touched:
        return None, _("Choose modules in a string of an inverter with optimizers.")
    if out == current:
        return None, _("Nothing changes: those modules are already so.")
    return sorted(out), (_("Optimizers on {n} modules").format(n=len(keys)) if on else
                         _("No optimizer on {n} modules").format(n=len(keys)))


def set_optimized(energy: dict, keys: list[str] | None) -> None:
    """Write the list of the modules with an optimizer (only when it has some: an optional field, no new format)."""
    s = dict(energy.get("strings") or {})
    if keys:
        s[PARTIAL] = list(keys)
    else:
        s.pop(PARTIAL, None)
    energy["strings"] = s
