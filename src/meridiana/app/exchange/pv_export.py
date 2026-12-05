"""A one-way projection of the active design into the open PV core 0.1.0."""
from collections import defaultdict
from dataclasses import replace
import math
import os
from pathlib import Path
from tempfile import NamedTemporaryFile
from uuid import UUID

from meridiana.app import jobs
from meridiana.app.exchange import pv_identity, pv_metadata
from meridiana.core.energy import plant, system
from meridiana.core.energy.components import ModuleSpec
from meridiana.core.geometry.geo import azimuth_to_bearing
from meridiana.core.model.model import GENERIC_MODULES
from meridiana.core.rules.registry import effective_timezone
from meridiana.data import atomic, pv_json
from meridiana.i18n import N_, _

NAMESPACE = pv_metadata.NAMESPACE
TITLE = N_("Export of the PV variant")
LAYOUT = N_("Resolving the module layout")
NETWORK = N_("Resolving the DC connections")
WRITING = N_("Writing the PV variant JSON")


def _angle(azimuth, tilt):
    if not math.isfinite(azimuth) or not 0 <= tilt <= 90:
        raise ValueError(_("The module plane has invalid angles."))
    return {"Azimuth": {"Value": azimuth_to_bearing(azimuth), "Unit": "Degree"},
            "Tilt": {"Value": tilt, "Unit": "Degree"}}


def _module_model(project, sf, key):
    dimensions = project.module_of(sf)
    spec = ModuleSpec.from_record(project.modules.get(key) or GENERIC_MODULES["generic-450"])
    if any(not math.isfinite(x) or x <= 0 for x in (dimensions.length, dimensions.width, spec.pmax)):
        raise ValueError(_("A module model has invalid dimensions or rated power."))
    return {"name": f"{spec.manufacturer} {spec.model}".strip() or key,
            "length_m": dimensions.length, "width_m": dimensions.width,
            "PowerSTC": {"Value": spec.pmax, "Unit": "W"}}


def _geometry(project, results, step):
    tables, modules, models, coverage = {}, {}, {}, {}
    seen = set()
    for index, sf in enumerate(project.subfields):
        step(0.20 + 0.35 * index / max(1, len(project.subfields)), LAYOUT)
        result = results.get(sf.id)
        if sf.filled and (result is None or isinstance(result, Exception)):
            raise ValueError(_("The layout of {field} could not be resolved: {error}").format(
                field=sf.name or sf.id, error=result or _("no result")))
        params = project.fill_params(sf)
        field = coverage[sf.id] = {"fixedRack": sf.fixed_rack, "layout": "manual" if sf.manual else "automatic",
                                   "removedModuleKeys": sorted(set(sf.removed)), "filled": sf.filled,
                                   "blockedModuleKeys": sorted(pm.key for pm in result.blocked) if result else [],
                                   "unsupportedSpinModuleKeys": [], "moduleCount": 0}
        if sf.fixed_rack and params.mounting == "ground":
            for row in sf.hand_rows():
                if row.places:
                    tables[sf.id, row.id, 0] = _angle(row.azimuth, params.tilt)
        resolved_tables = set()
        for number, pm in enumerate(result.modules if result else ()):
            if number % 512 == 0:
                step(0.20 + 0.35 * index / max(1, len(project.subfields)), LAYOUT)
            source = f"{sf.id}/{pm.key}"
            if source in seen:
                raise ValueError(_("The resolved layout contains a duplicate module key: {key}").format(key=source))
            seen.add(source)
            spin = round(pm.spin / 90)
            if not math.isclose(pm.spin, 90 * spin, rel_tol=0, abs_tol=1e-6):
                field["unsupportedSpinModuleKeys"].append(pm.key)
                continue
            table = (sf.id, pm.rid, pm.slot % 2 if params.mounting == "east_west" else 0)
            angles = _angle(pm.azimuth, pm.tilt)
            # Explicit fixed racks have a prefilled angle even if entirely empty.
            if table not in resolved_tables:
                tables[table] = angles
            if tables[table] != angles:
                raise ValueError(_("A resolved row contains incompatible module planes: {row}").format(row=pm.rid))
            resolved_tables.add(table)
            model_key = sf.module if project.modules.get(sf.module) else "generic-450"
            if model_key not in models:
                models[model_key] = _module_model(project, sf, model_key)
            center = [float(pm.centre[0]), float(pm.centre[1]), float(pm.z)]
            if not all(math.isfinite(x) for x in center):
                raise ValueError(_("A resolved module has an invalid centre: {key}").format(key=source))
            portrait = bool(params.portrait) ^ pm.turned ^ bool(spin % 2)
            modules[source] = {"table": table, "model": model_key, "center_m": center,
                               "orientation": "portrait" if portrait else "landscape"}
            field["moduleCount"] += 1
    return tables, modules, models, coverage


def _network(project, results, modules, identify):
    settings = project.energy.get("strings") or {}
    automatic = bool(settings.get("auto")) if isinstance(settings, dict) else False
    runs = (settings.get("runs") or []) if isinstance(settings, dict) else []
    # Legacy automatic stringing is a live proposal, not the saved physical circuit.
    design = replace(project, energy={**project.energy, "strings": {}}) if automatic else project
    network = plant.wired(design, results)
    entries = system.inverter_entries(project.energy)
    units = {u.number: u for u in network.units if u.entry >= 0}
    keys = dict(enumerate(plant.unit_keys(project.energy), start=1))
    by_unit = defaultdict(list)
    paths, omitted = {}, []
    for string in network.strings:
        original = runs[string.run].get("modules") or []
        source = tuple(sorted(set(original)))
        if not source:
            omitted.append({"runIndex": string.run, "reason": "empty_string"})
        elif source in paths:
            omitted.append({"runIndex": string.run, "reason": "repeated_string_modules", "moduleKeys": original})
        else:
            paths[source] = (string, original)
    string_ids = identify("string", {source: source for source in paths})
    for source, (string, _original) in paths.items():
        by_unit[string.inverter].append(string_ids[source])

    models, unit_sources, indistinguishable = {}, {}, defaultdict(int)
    for number, unit in units.items():
        record = entries[unit.entry]["record"]
        model_name = f"{unit.spec.manufacturer} {unit.spec.model}".strip()
        catalogue_id = record.get("id")
        model_key = catalogue_id if isinstance(catalogue_id, str) and catalogue_id else (
            unit.spec.manufacturer, unit.spec.model)
        models[model_key] = {"name": model_name or _("Unspecified inverter model")}
        connections = tuple(sorted(by_unit[number]))
        base = (model_key, connections)
        ordinal = indistinguishable[base]
        indistinguishable[base] += 1
        unit_sources[number] = (*base, ordinal)
    model_counts = defaultdict(int)
    for model_key, _connections, _ordinal in unit_sources.values():
        model_counts[model_key] += 1
    inverter_ids = identify("inverter", {
        source: (tuple("c:" + c for c in source[1]) + (("m:" + pv_identity.token(source[0]),)
                 if model_counts[source[0]] == 1 else ())) for source in unit_sources.values()})
    model_ids = identify("inverterModel", {key: () for key in models})
    inverters = {inverter_ids[source]: {"model": model_ids[source[0]]} for source in unit_sources.values()}
    trackers = {}
    for number, unit in units.items():
        if unit.optimized:  # fixed voltage: native input can instead mean a Synergy unit
            continue
        count = unit.spec.mppt_count
        if type(count) is int and count > 0:
            trackers.update({(number, n): (inverter_ids[unit_sources[number]], n) for n in range(1, count + 1)})
    for string, _original in paths.values():
        unit = units.get(string.inverter)
        if unit and not unit.optimized and unit.spec.mppt_count is None and string.mppt > 0:
            trackers[string.inverter, string.mppt] = (inverter_ids[unit_sources[string.inverter]], string.mppt)
    mppt_ids = identify("mppt", {source: () for source in trackers.values()})
    mppts = {mppt_ids[source]: {"inverter": source[0], "number": source[1]} for source in trackers.values()}

    strings, string_map = {}, {}
    for source, (string, original) in paths.items():
        destination = trackers.get((string.inverter, string.mppt))
        reason = None
        if list(original) != string.keys or any(key not in modules for key in string.keys):
            reason = "module_missing_unsupported_or_repeated"
        elif destination is None:
            reason = "native_fixed_voltage_input" if string.inverter in units and units[string.inverter].optimized else (
                "mppt_unresolved")
        if reason:
            omitted.append({"runIndex": string.run, "reason": reason, "moduleKeys": original,
                            "inverterNumber": string.inverter, "inputNumber": string.mppt})
            continue
        identifier = string_ids[source]
        strings[identifier] = {"modules": [modules[key] for key in string.keys], "mppt": mppt_ids[destination]}
        string_map[identifier] = {"runIndex": string.run, "inverterNumber": string.inverter, "inputNumber": string.mppt}
    hardware = {inverter_ids[source]: {"number": number, "entryIndex": keys[number][0], "unitIndex": keys[number][1]}
                for number, source in unit_sources.items()}
    return ({"inverterModels": {model_ids[key]: value for key, value in models.items()},
             "inverters": inverters, "mppts": mppts, "strings": strings},
            {"inverters": hardware, "strings": string_map, "omittedRuns": omitted,
             "liveAutomaticStringingOmitted": automatic,
             "invertersWithUnknownMpptCount": [n for n, unit in units.items() if unit.spec.mppt_count is None],
             "fixedVoltageInverters": [n for n, unit in units.items() if unit.optimized],
             "invertersWithOptimizerDataOmitted": [n for n, unit in units.items()
                                                   if unit.optimized or unit.mlpe or unit.partial],
             "sizedInverterOmitted": any(u.entry < 0 for u in network.units),
             "indistinguishableUnwiredInverters": sum(n for (_key, connections), n in indistinguishable.items()
                                                     if not connections and n > 1),
             "polarity": "native_traversal_order_only"})


def document(project, results, identities, step):
    variant_ids = identities.variants([v["id"] for v in project.variants])
    variant_id = variant_ids[project.variant]

    def identify(kind, sources):
        return identities.assign(variant_id + "/" + kind, sources)

    tables, modules, models, coverage = _geometry(project, results, step)
    table_ids = identify("table", {key: () for key in tables})
    module_ids = identify("module", {key: () for key in modules})
    model_ids = identify("moduleModel", {key: () for key in models})
    step(0.58, NETWORK)
    electrical, topology = _network(project, results, module_ids, identify)
    label = " / ".join(v for v in (project.name.strip(), project.current_variant()["name"].strip()) if v)
    lat, lon = project.site.lat, project.site.lon
    if not (-90 <= lat <= 90 and -180 <= lon <= 180):
        raise ValueError(_("The site coordinates are outside the WGS84 limits."))
    data = {
        "coreVersion": "0.1.0", "projectId": str(UUID(project.bim_id)), "variantId": variant_id,
        "label": label or _("PV variant"),
        "site": {"latitude": lat, "longitude": lon, "timezone": effective_timezone(project)},
        "moduleModels": {model_ids[key]: data for key, data in models.items()},
        "tables": {table_ids[key]: data for key, data in tables.items()},
        "modules": {module_ids[key]: {**data, "table": table_ids[data["table"]], "model": model_ids[data["model"]]}
                    for key, data in modules.items()},
        **electrical,
        "extensions": {NAMESPACE: {
            "critical": False, "dependsOn": ["geometry", "topology", "catalog"],
            "payload": {
                "name": "Meridiana PV variant projection", "version": "0.1.0",
                "nativeVariant": project.variant, "otherNativeVariantsOmitted": sorted(set(variant_ids) - {project.variant}),
                "tableCriterion": "fixed rack row where explicit; otherwise resolved layout row and face",
                "identityScope": "local profile ledger; automatic layout keys identify slots; indistinguishable "
                                 "unwired inverter units use an ordinal; unobserved replacement may be indistinguishable",
                "siteHeight": "local project datum; absolute elevation not exported",
                "subfields": coverage, "topology": topology,
                "reportAttachmentsOmitted": len(project.report.get("attachments") or []),
                "source": {"modules": {identifier: key for key, identifier in module_ids.items()},
                           "tables": {identifier: {"subfield": key[0], "row": key[1], "face": key[2]}
                                      for key, identifier in table_ids.items()},
                           "moduleModels": {identifier: key for key, identifier in model_ids.items()}},
                "omittedNativeData": [
                    "variant_notes", "unused_catalogue_entries", "detailed_electrical_catalogue", "buildings_and_roofs",
                    "structural_rack_and_support_details", "layout_generator_and_constraints", "exclusions_and_objects",
                    "optimizers_and_electrical_checks", "ac_network_and_storage", "weather_and_horizon", "results",
                    "consumption_and_economics", "reports_and_attachments", "underlays_and_assets",
                    "customisations_and_unknown_native_fields"],
            },
        }},
    }
    data["extensions"][NAMESPACE]["payload"]["revision"] = pv_metadata.revision(project, data)
    return data


def export_project(project, path, registry_dir, known=None, progress=None):
    """Lay out the snapshot through the production path and publish a new, complete JSON file."""
    path = Path(path)
    if path.suffix.lower() != ".json":
        raise ValueError(_("Choose a new file with the .json extension."))
    if path.exists():
        raise FileExistsError(_("The destination already exists. Choose a new file name."))
    step = progress or (lambda _fraction, _message: None)
    step(0.05, LAYOUT)
    results, _keys, _laid = jobs.layout_of(project, known)
    with pv_identity.ledger(Path(registry_dir), str(UUID(project.bim_id))) as (identities, connection):
        data = document(project, results, identities, step)
        stored = pv_metadata.saved(project)
        if stored:
            pv_metadata.restore(project, data, pv_metadata.fingerprints(data))
        step(0.85, WRITING)
        staged = None
        try:
            with NamedTemporaryFile(mode="w", encoding="utf-8", newline="\n", dir=path.parent,
                                    prefix=f".{path.name}.", suffix=".part", delete=False) as stream:
                staged = Path(stream.name)
                stream.writelines(pv_json.encode(data, indent=2))
                stream.write("\n")
                stream.flush()
                os.fsync(stream.fileno())
            step(0.98, WRITING)
            if stored and pv_json.digest(pv_json.loads(staged.read_bytes())) != pv_json.digest(data):
                raise ValueError(_("The written JSON did not preserve the original values."))
            if path.exists():
                raise FileExistsError(_("The destination already exists. Choose a new file name."))
            pv_identity.remember(identities, connection)
            step(0.99, WRITING)
            atomic.publish_new(staged, path)
        finally:
            if staged is not None:
                staged.unlink(missing_ok=True)
    return {"modules": len(data["modules"]), "strings": len(data["strings"])}
