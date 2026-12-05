"""Saved-document readings with explicit contexts and complete bounded JSON pages."""
from __future__ import annotations

import asyncio
import json
import secrets
import time
from collections import OrderedDict
from types import SimpleNamespace

from jsonschema import Draft202012Validator

from meridiana.app.assistant import tools
from meridiana.app.mcp_contracts import require_context
from meridiana.app.mcp_pages import Pages
from meridiana.i18n import number

from .contracts import REGISTRY, REQUEST, AccessError, envelope, request_id, response_size
from .policy import Policy
from .operations import Budget, work_lock

TTL = 300
CONTEXT_LIMIT = 32
OPERATION_TIMEOUT = 5


def encoded(value):
    return json.dumps(value, ensure_ascii=False, allow_nan=False)


def size(value):
    return response_size(value)


# Explicit quantities, matching Meridio and the domain KPI definitions. Ratios stay ratios.
UNITS = {"energy_kwh": "kWh", "monthly_kwh": "kWh", "pvgis_kwh": "kWh", "annual_kwh": "kWh",
    "by_band_kwh": "kWh", "specific_yield_kwh_kwp": "kWh/kWp", "specific_yield": "kWh/kWp",
    "p_stc_kwp": "kWp", "power_kwp": "kWp", "p_ac_kw": "kW", "ac_kw": "kW", "power_kw": "kW",
    "npv": "EUR", "payback": "year", "lcoe": "EUR/kWh", "irr": "1", "pr": "1",
    "height_m": "m", "lat": "deg", "lon": "deg", "slope": "deg", "tilt": "deg", "azimuth": "deg",
    "loss_pct": "%", "change_pct": "%", "t_min_c": "degC", "t_cell_max_c": "degC",
    "uoc_max_v": "V", "v_limit_v": "V", "vmp_hot_v": "V", "vmp_cold_v": "V", "mppt_window_v": "V",
    "string_voltage_v": "V", "string_power_w": "W", "string_power_allowed_w": "W", "string_power_carried_w": "W"}
COUNTS = {"modules_laid", "exclusions", "count", "modules_on_each", "strings", "in_series", "range_in_series",
          "optimizers_in_a_string", "range_of_optimizers", "modules_in_no_string", "inverter", "input"}


def units_of(data):
    out = {}
    def walk(value, path="", unit=None):
        if isinstance(value, dict):
            for key, child in value.items():
                chosen = UNITS.get(key, "count" if key in COUNTS else unit)
                if key == "value" and value.get("kind"):
                    chosen = {"energy": "kWh", "irradiance": "kWh/m2", "irradiation": "kWh/m2"}.get(value["kind"])
                walk(child, path + "/" + key, chosen)
        elif isinstance(value, list):
            for index, child in enumerate(value):
                walk(child, path + "/" + str(index), unit)
        elif isinstance(value, (int, float)) and not isinstance(value, bool):
            out[path] = unit or "1"
    walk(data)
    return out


def display_of(data):
    out = {}
    def walk(value, path=""):
        if isinstance(value, dict):
            for key, child in value.items():
                walk(child, path + "/" + key)
        elif isinstance(value, list):
            for index, child in enumerate(value):
                walk(child, path + "/" + str(index))
        elif isinstance(value, (int, float)) and not isinstance(value, bool):
            out[path] = number(value, 3 if isinstance(value, float) else 0)
    walk(data)
    return out


def result_payload(host, section):
    return json.loads(tools.read_results(host, tools.State(), section).content)


class SavedHost:
    def __init__(self, snapshot):
        self.project = snapshot.project

    def layouts(self):
        return {}

    def energy(self):
        return {}

    def selection(self):
        return ()

    def phase(self):
        return "model"


class Reading:
    def __init__(self, store, profile, *, on_invalidate=None):
        self.store = store
        self.policy = Policy(profile, store)
        self.pages = Pages(units_of=units_of, display_of=display_of)
        self.contexts = OrderedDict()
        self.manual_contexts = OrderedDict()
        self.active = 0
        self.work_lock = work_lock()
        self.deliveries = OrderedDict()
        self.opening = OrderedDict()
        self.on_invalidate = on_invalidate

    async def __call__(self, name, arguments):
        if name not in REGISTRY:
            raise AccessError("unknown_tool")
        if not Draft202012Validator(REGISTRY[name].schema).is_valid(arguments):
            raise AccessError("invalid_arguments")
        try:
            encoded(arguments)
        except (ValueError, TypeError) as error:
            raise AccessError("invalid_arguments") from error
        if self.active >= 8:
            raise AccessError("busy")
        try:
            budget = Budget(self, OPERATION_TIMEOUT)
            answer = await self._read(name, arguments, budget)
            adapter = REQUEST.get()
            if adapter is not None:
                self.deliveries[adapter.request_id] = budget.deadline
                while len(self.deliveries) > CONTEXT_LIMIT:
                    self.deliveries.popitem(last=False)
            return answer
        except AccessError as error:
            if error.code in ("stale_context", "operation_timeout"):
                self.invalidate()
            raise
        except asyncio.CancelledError:
            self.invalidate()
            raise

    async def _read(self, name, arguments, budget):
        started = time.monotonic()
        if name == "search_manual":
            result = await budget.call(self._manual, arguments)
            self.manual_contexts[result["context"]["manual_context"]] = time.monotonic() + TTL
            self._trim_contexts()
            return await budget.call(self.pages.first, result)
        if name == "read_more" and "manual_context" in arguments:
            context = {"manual_context": arguments["manual_context"]}
            expires = self.manual_contexts.get(arguments["manual_context"], 0)
            if expires < time.monotonic():
                raise AccessError("stale_context")
            return await budget.call(self.pages.read, arguments["answer_id"], arguments["page"], context)
        handle = arguments["project_handle"]
        if name == "get_active_project":
            await budget.call(self.store.validate_audit_directory, self.policy.profile)
            snapshot = await budget.call(self.store.open, handle)
            previous = self.contexts.get(handle) or self.opening.get(handle)
            if previous:
                if previous[2] < time.monotonic():
                    raise AccessError("stale_context")
                await budget.call(self.policy.validate, snapshot, previous[1])
            policy_state = await budget.call(self.policy.state)
            self.opening[handle] = (snapshot, policy_state[1], time.monotonic() + TTL)
            while len(self.opening) > 8:
                self.opening.popitem(last=False)
            self._trim_contexts()
            # Consent waits outside the operational queue and uses its own deadline.
            stamp = await self.policy.authorize(snapshot, REQUEST.get(), budget=budget)
            self.opening.pop(handle, None)
            self.contexts[handle] = (snapshot, stamp, time.monotonic() + TTL)
            self._trim_contexts()
        else:
            entry = self.contexts.get(handle)
            if entry is None or entry[2] < time.monotonic():
                raise AccessError("stale_context")
            snapshot, stamp, _ = entry
            require_context(snapshot.context, arguments)
            await budget.call(self.policy.validate, snapshot, stamp)
        if name == "read_more":
            answer = await budget.call(self.pages.read, arguments["answer_id"], arguments["page"], snapshot.context)
        else:
            payload = await budget.call(self._payload, name, arguments, snapshot)
            answer = await budget.call(self.pages.first, payload)
        def audit():
            self.policy.before_reply(snapshot, stamp, name, size(answer),
                duration_ms=round(1000 * (time.monotonic() - started), 1), status=answer["status"])
        await budget.call(audit)
        return answer

    def _payload(self, name, arguments, snapshot):
        host = SavedHost(snapshot)
        status = "ready"
        if name == "get_active_project":
            data = {"mode": "headless_read_only", "dirty": False, "profile": host.project.regulatory_profile,
                    "availability": {"document": True, "selection": False, "results": False, "checks": False}}
        elif name == "project_summary":
            data = json.loads(tools.project_summary(host, tools.State()).content)
            data.update(phase=None, selection=None)
            # Derived layouts are not saved in the document. Missing results are not zero modules.
            if any(sf.filled for sf in host.project.subfields):
                data["power_kwp"] = None
                for row in data["subfields"]:
                    if row["laid"]:
                        row.update(modules_laid=None, power_kwp=None)
        elif name == "read_selection":
            status, data = "not_available", {"selection": [], "reason": "headless_no_selection"}
        elif name == "read_checks":
            area = arguments.get("area", "")
            from meridiana.app.profiles import registry
            known = tools.specs(["read_checks"], profile_id=host.project.regulatory_profile)[0]["parameters"]["properties"]["area"]["enum"]
            if area and area not in known:
                raise AccessError("invalid_arguments")
            registry.for_project(host.project)  # Validate the saved profile without running checks.
            status, data = "pending", {"checks": [], "reason": "checks_not_persisted"}
        elif name in ("read_results", "read_pedigree"):
            # year_store is external and may contain pickle: it is never opened implicitly.
            status, data = "not_computed", {"result": None, "reason": "saved_results_not_available"}
        else:
            raise AccessError("unknown_tool")
        return envelope(data, context=snapshot.context, status=status, units=units_of(data), display=display_of(data))

    def _manual(self, arguments):
        host = SimpleNamespace(project=SimpleNamespace(regulatory_profile=arguments["profile_id"]))
        outcome = tools.search_manual(host, tools.State(), arguments["query"])
        if outcome.error:
            raise AccessError("manual_unavailable")
        context = secrets.token_hex(16)
        return envelope(json.loads(outcome.content), context={"manual_context": context})

    def _trim_contexts(self):
        """One process-wide context budget, including public manual and pending openings."""
        entries = [(entry[2], "project", handle) for handle, entry in self.contexts.items()]
        entries += [(entry[2], "project", handle) for handle, entry in self.opening.items() if handle not in self.contexts]
        entries += [(expires, "manual", key) for key, expires in self.manual_contexts.items()]
        for _, kind, key in sorted(entries)[:max(0, len(entries) - CONTEXT_LIMIT)]:
            if kind == "manual":
                self.manual_contexts.pop(key, None)
                self.pages.drop({"manual_context": key})
            else:
                entry = self.contexts.pop(key, None) or self.opening.pop(key, None)
                self.opening.pop(key, None)
                self.store.snapshots.pop(key, None)
                if entry:
                    self.pages.drop(entry[0].context)
                self.policy.drop_handle(key)

    def invalidate(self):
        self.contexts.clear()
        self.manual_contexts.clear()
        self.opening.clear()
        self.pages.clear()
        self.policy.clear()
        self.deliveries.clear()
        self.store.close()
        if self.on_invalidate:
            self.on_invalidate()

    async def validate_emission(self, answer, *, wire_id=None):
        if "error" in answer:
            return
        deadline = self.deliveries.pop(request_id(wire_id), None)
        if deadline is None:
            raise AccessError("stale_context")
        budget = Budget(self, deadline=deadline)
        context = answer.get("context", {})
        if "project_handle" not in context:
            return
        entry = self.contexts.get(context["project_handle"])
        if not entry:
            raise AccessError("stale_context")
        require_context(entry[0].context, context)
        try:
            await budget.call(self.policy.validate, entry[0], entry[1])
        except AccessError:
            self.invalidate()
            raise

    def close(self):
        self.invalidate()
