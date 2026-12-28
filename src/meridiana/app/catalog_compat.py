"""One check of what goes with what, for the five kinds of the catalogue (R421).

`check(kind, record, context)` says whether a product of the catalogue goes with what the project has in hand, and why
not, in the designer's words. The context holds only what is known: `module`, `inverter`, `t_min` (°C) and, for a battery,
`coupling`. With nothing to compare against, the verdict is "unknown" and no row is hidden.

The rules are not repeated here: they are the ones of energy.optimizers (power, Voc, Isc, modules on one unit, the tables of
SolarEdge), energy.stringing and energy.storage. What a datasheet does not state stays unknown: an unknown limit neither
passes nor fails.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

from meridiana.i18n import _, number

OK, NOT_OK, UNKNOWN = "ok", "no", "unknown"


@dataclass
class Verdict:
    state: str = UNKNOWN
    reasons: list = field(default_factory=list)     # why not, or what remains unsaid
    passed: list = field(default_factory=list)      # what was checked and passed, in words
    per_unit: int = 0                               # an optimizer: the modules on one unit that make it pass

    def as_dict(self) -> dict:
        return {"state": self.state, "reasons": list(self.reasons), "passed": list(self.passed), "perUnit": self.per_unit}


def _positive(value) -> float | None:
    if value.__class__ in (int, float) and math.isfinite(value) and value > 0:
        return float(value)
    if isinstance(value, (list, tuple)) and value and all(v.__class__ in (int, float) for v in value):
        return float(min(value))
    return None


def _maker(rec: dict) -> str:
    return str((rec or {}).get("manufacturer") or "").casefold()


def _module_spec(record: dict):
    from meridiana.core.energy.components import ModuleSpec
    return ModuleSpec.from_record(record)


def _voc_at_cold(module_record: dict, t_min: float | None, *, profile_id: str = "it") -> float | None:
    voc = _positive(module_record.get("voc"))
    if voc is None:
        return None
    beta = module_record.get("beta_voc")
    if t_min is None or beta.__class__ not in (int, float):
        from meridiana.core.rules import registry
        return voc if registry.get(profile_id).electrical().voc_fallback is not None else None
    return voc * (1.0 + float(beta) / 100.0 * (float(t_min) - 25.0))


def _optimizer(record: dict, context: dict, *, profile_id: str = "it") -> Verdict:
    from meridiana.core.energy import optimizer_strings, optimizers

    verdict = Verdict()
    module, inverter, t_min = context.get("module"), context.get("inverter"), context.get("t_min")
    fixed = optimizers.fixed_voltage(inverter) if inverter else None
    setup = optimizer_strings.for_optimizer(record, inverter)
    opt = setup.optimizer if setup else optimizers.Optimizer.from_record(record)
    if setup:
        if fixed is not None:
            return Verdict(NOT_OK, [_("{name} is not for this inverter.").format(name=opt.name)])
        for check in optimizer_strings.pairing_checks(setup) if inverter else ():
            if check.level == "fail":
                return Verdict(NOT_OK, [check.detail])
            verdict.reasons.append(f"{check.detail} ({check.source})")
        if setup.long_string:
            verdict.passed.append(optimizer_strings.describe(setup))
        counts = reversed(setup.family.modules_per_unit)
    elif _maker(record) == "solaredge":
        if optimizers.incompatible_brand(record, inverter):
            return Verdict(NOT_OK, [_("{name}: SolarEdge's optimizers work only with a SolarEdge inverter.").format(name=opt.name)])
        if fixed is not None:
            table, why = optimizers.rules_for(opt, fixed, profile_id=profile_id)
            if table is None:
                return Verdict(NOT_OK if optimizers.exclusion_source(opt, fixed) else UNKNOWN, [why])
            verdict.reasons.extend(detail for _key, _title, detail, _source in table.warnings)
        elif inverter:
            return Verdict(UNKNOWN, [_("to be checked")])
        counts = range(opt.per_unit, 0, -1)
    else:
        return Verdict(UNKNOWN, [_("to be checked")])
    if not module:
        if not opt.supported_inputs or not (setup.limits_known if setup else opt.ratings_known):
            verdict.reasons.append(_("to be checked"))
        verdict.state = OK if inverter and not verdict.reasons else UNKNOWN
        return verdict

    spec = _module_spec(module)
    refusals = []
    for per in counts:
        checks = (optimizer_strings.module_checks(setup, spec, per, t_min, profile_id=profile_id) if setup else
                  optimizers.module_checks(spec, opt, per, t_min, fixed, profile_id=profile_id))
        failed = [c for c in checks if c.level == "fail"]
        if failed:
            refusals.extend(_("{n} module(s) on it: {label}: {detail}").format(
                n=per, label=c.label, detail=c.detail) for c in failed)
            continue
        verdict.reasons.extend(c.detail for c in checks if c.level == "warn" or not c.ok)
        if setup and not setup.minimum_declared(spec):
            verdict.reasons.append(_("to be checked") + ": " + setup.rule.source)
        if not verdict.reasons:
            verdict.state = OK
            verdict.per_unit = per
            verdict.passed.append(_("{n} module(s) of {w} W on it").format(n=per, w=number(spec.pmax, 0)))
        return verdict
    return Verdict(NOT_OK, refusals)


def _operating_current(record, module, verdict):
    """Screen a single string against the same physical and tracker limits as a plan."""
    imp = _positive(module.get("imp"))
    if imp is None:
        return
    from meridiana.core.energy.components import InverterSpec
    spec = InverterSpec.from_record(record)
    inputs = max(len(spec.imax_per_mppt or ()), len(spec.imax_per_input or ()),
                 len(spec.imax_by_strings or ()), 1)
    limits = []
    for k in range(inputs):
        values = [v for v in (spec.connector_current_limit(k), spec.current_limit(k), spec.imax_total) if v]
        if not values:
            return
        limits.append(min(values))
    if imp > max(limits) + 1e-9:
        verdict.reasons.append(_("Module Imp {i} A exceeds the input limit of {limit} A.").format(
            i=number(imp, 2), limit=number(max(limits), 2)))


def _inverter(record: dict, context: dict, *, profile_id: str = "it") -> Verdict:
    from meridiana.core.energy import optimizers
    verdict = Verdict()
    module, t_min = context.get("module"), context.get("t_min")
    if not module:
        return verdict
    if optimizers.fixed_voltage(record) is not None:
        options = []
        refusals = []
        from meridiana.data import catalog
        for rec in catalog.search("optimizers", manufacturer="SolarEdge", limit=None):
            seen = _optimizer(rec, {"module": module, "inverter": record, "t_min": t_min}, profile_id=profile_id)
            if seen.state == OK:
                options.append(f"{rec.get('model')} × {seen.per_unit}")
            else:
                refusals.extend(seen.reasons[:1])
        if options:
            verdict.state = OK
            verdict.passed.append(_("with the optimizers {names}").format(names=", ".join(options[:6])))
        else:
            verdict.state = NOT_OK
            verdict.reasons.append(_("No SolarEdge optimizer takes this module on this inverter."))
            verdict.reasons.extend(refusals[:3])
        return verdict
    _operating_current(record, module, verdict)
    dc_max = _positive(record.get("dc_voltage_max_v"))
    low, high = _positive(record.get("mppt_voltage_min_v")), _positive(record.get("mppt_voltage_max_v"))
    isc_limit = _positive(record.get("dc_isc_max_per_mppt_a"))
    voc = _voc_at_cold(module, t_min, profile_id=profile_id)
    vmp, isc = _positive(module.get("vmp")), _positive(module.get("isc"))
    known = 0
    if dc_max and voc and high and vmp:
        known += 1
        longest = math.floor(dc_max / voc)
        shortest = math.ceil(low / vmp) if low else 1
        if longest < 1 or longest < shortest:
            verdict.reasons.append(_("Series length: {low} modules for the MPPT window, at most {high} for the maximum voltage "
                                     "({v} V).").format(low=shortest, high=longest, v=number(dc_max, 0)))
        else:
            verdict.passed.append(_("from {low} to {high} modules in series").format(low=shortest, high=longest))
    if isc and isc_limit:
        known += 1
        if isc > isc_limit:
            verdict.reasons.append(_("Module Isc {isc} A over the {limit} A of one input.").format(
                isc=number(isc, 2), limit=number(isc_limit, 1)))
        else:
            verdict.passed.append(_("Isc {isc} A within {limit} A").format(isc=number(isc, 2), limit=number(isc_limit, 1)))
    from meridiana.core.rules import registry
    incomplete = voc is None and registry.get(profile_id).electrical().voc_fallback is None
    verdict.state = NOT_OK if verdict.reasons else (OK if known and not incomplete else UNKNOWN)
    if incomplete:
        verdict.reasons.append(registry.get(profile_id).text('missing_data').format(data=_("module cold-voltage data")))
    if not known:
        verdict.reasons.append(_("The datasheet values for this check are missing from the catalogue."))
    return verdict


def _micro(record: dict, context: dict, *, profile_id: str = "it") -> Verdict:
    verdict = Verdict()
    module, t_min = context.get("module"), context.get("t_min")
    if not module:
        return verdict
    _operating_current(record, module, verdict)
    per_input = _positive(record.get("dc_power_max_per_input_w"))
    v_max = _positive(record.get("dc_voltage_max_v"))
    isc_limit = _positive(record.get("dc_isc_max_per_input_a"))
    low, high = _positive(record.get("mppt_voltage_min_v")), _positive(record.get("mppt_voltage_max_v"))
    pmax, voc, vmp, isc = _positive(module.get("pmax")), _voc_at_cold(module, t_min, profile_id=profile_id), _positive(module.get("vmp")), _positive(module.get("isc"))
    known = 0
    if per_input and pmax:
        known += 1
        if pmax > per_input:
            verdict.reasons.append(_("Module {w} W over the {limit} W of one input.").format(w=number(pmax, 0), limit=number(per_input, 0)))
    if v_max and voc:
        known += 1
        if voc > v_max:
            verdict.reasons.append(_("Voc in the cold {v} V over the {limit} V of one input.").format(v=number(voc, 1), limit=number(v_max, 0)))
    if low and high and vmp:
        known += 1
        if not low <= vmp <= high:
            verdict.reasons.append(_("Vmp {v} V outside the MPPT window {low}-{high} V.").format(v=number(vmp, 1), low=number(low, 0), high=number(high, 0)))
    if isc_limit and isc:
        known += 1
        if isc > isc_limit:
            verdict.reasons.append(_("Module Isc {isc} A over the {limit} A of one input.").format(isc=number(isc, 2), limit=number(isc_limit, 1)))
    from meridiana.core.rules import registry
    incomplete = voc is None and registry.get(profile_id).electrical().voc_fallback is None
    verdict.state = NOT_OK if verdict.reasons else (OK if known and not incomplete else UNKNOWN)
    if incomplete:
        verdict.reasons.append(registry.get(profile_id).text('missing_data').format(data=_("module cold-voltage data")))
    if not known:
        verdict.reasons.append(_("The datasheet values for this check are missing from the catalogue."))
    return verdict


def _battery(record: dict, context: dict, *, profile_id: str = "it") -> Verdict:
    from meridiana.core.energy.storage import check_storage
    inverter = context.get("inverter")
    if not inverter:
        return Verdict()
    seen = check_storage(record, inverter, context.get("coupling") or "dc")
    state = {"compatible": OK, "incompatible": NOT_OK}.get(seen.status, UNKNOWN)
    return Verdict(state, list(seen.messages) + list(seen.missing_limits) if state != OK else [], list(seen.messages) if state == OK else [])


def _module(record: dict, context: dict, *, profile_id: str = "it") -> Verdict:
    """A module chosen for what is already there: the same rules seen from the module's side."""
    inverter, optimizer = context.get("inverter"), context.get("optimizer")
    if optimizer:
        return _optimizer(optimizer, {**context, "module": record}, profile_id=profile_id)
    if inverter:
        return _inverter(inverter, {**context, "module": record}, profile_id=profile_id)
    return Verdict()


_CHECKS = {"modules": _module, "inverters": _inverter, "microinverters": _micro, "optimizers": _optimizer, "batteries": _battery}


def selection_error(kind: str, record: dict) -> str:
    """An inverter without rated watts may be consulted but cannot power a simulation."""
    if kind not in ("inverters", "microinverters"):
        return ""
    from meridiana.core.energy.components import InverterSpec
    return InverterSpec.rating_error(record)


def check(kind: str, record: dict, context: dict | None = None, *, profile_id: str = "it") -> Verdict:
    """Whether `record` goes with `context`; never raises for what a record lacks, it says it is unknown."""
    from meridiana.app.profiles import registry
    records = {"candidate": record, **(context or {})}
    prepared = registry.get(profile_id).catalog_context(records)
    record = prepared["records"].pop("candidate")
    context = prepared["records"]
    context["market_scope"] = prepared["market_scope"]
    if not any(context.get(key) for key in ("module", "inverter", "optimizer")):
        return Verdict()
    try:
        verdict = _CHECKS[kind](record, context, profile_id=profile_id)
        if issue := selection_error(kind, record):
            if verdict.state == OK:
                verdict.state = UNKNOWN
            verdict.reasons.append(issue)
        return verdict
    except (KeyError, TypeError, ValueError, ZeroDivisionError) as error:
        return Verdict(UNKNOWN, [_("This combination could not be checked: {why}").format(why=error)])


def proposed(kind: str, context: dict, *, profile_id: str = "it") -> dict | None:
    """What Meridiana would propose for the context, when it has a rule for it: today the current SolarEdge optimizer for
    a module on a fixed-voltage inverter (energy.optimizers.suggest). None otherwise."""
    if kind != "optimizers" or not context.get("module") or not context.get("inverter"):
        return None
    from meridiana.core.energy import optimizers
    fixed = optimizers.fixed_voltage(context["inverter"])
    if fixed is None:
        return None
    found = optimizers.suggest(_module_spec(context["module"]), fixed, context.get("t_min"), profile_id=profile_id)
    return found[0] if found else None
