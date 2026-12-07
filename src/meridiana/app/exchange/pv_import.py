"""Review a DC connection proposal against its native export, then write a new project."""
from datetime import datetime, timezone
from decimal import Decimal
import hashlib
import os
from pathlib import Path
import re
from tempfile import mkstemp
from uuid import UUID

from meridiana.app import jobs
from meridiana.app.exchange import pv_export, pv_identity, pv_metadata
from meridiana.core.model.model import Project
from meridiana.data import files, project_archive, pv_json
from meridiana.i18n import N_, _

TITLE = N_("Import of PV connections")
CHECKING = N_("Checking the connection proposal")
WRITING = N_("Writing the project copy")
_ID = re.compile(r"[A-Za-z][A-Za-z0-9._-]{0,79}")
_RESULT = {"metric", "value", "unit", "inputName", "inputSha256", "computedAt", "engine", "engineVersion", "method"}


def _idle(_fraction, _message):
    pass


def _file_digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def _read_exchange(path):
    with path.open("rb") as stream:
        raw = stream.read(pv_json.MAX_BYTES + 1)
    if len(raw) > pv_json.MAX_BYTES:
        raise ValueError(_("The PV JSON exceeds the size limit."))
    value = pv_json.loads(raw)
    # Also bound depth and check that all decoded text can be encoded again.
    pv_json.digest(value)
    if not isinstance(value, dict):
        raise ValueError(_("The PV JSON must be an object."))
    missing = pv_metadata.REQUIRED - value.keys()
    unknown = value.keys() - pv_metadata.CORE - {"extensions"}
    if missing or unknown:
        raise ValueError(_("The PV JSON is partial or has unknown fields: {fields}.").format(
            fields=", ".join(sorted(missing | unknown))))
    if value["coreVersion"] != "0.1.0":
        raise ValueError(_("This PV JSON version is unsupported."))
    return value, hashlib.sha256(raw).hexdigest()


def _extension(uri, entry):
    if (not re.fullmatch(r"https://[^ /]+/.+", uri) or not isinstance(entry, dict)
            or set(entry) != {"critical", "dependsOn", "payload"} or type(entry["critical"]) is not bool):
        raise ValueError(_("Invalid extension: {uri}.").format(uri=uri))
    deps = entry["dependsOn"]
    if (not isinstance(deps, list) or any(not isinstance(d, str) or d not in pv_metadata.DOMAINS for d in deps)
            or len(set(deps)) != len(deps)):
        raise ValueError(_("Unknown dependencies for extension {uri}.").format(uri=uri))


def _result(identifier, entry):
    if (not _ID.fullmatch(identifier) or not isinstance(entry, dict) or set(entry) != _RESULT
            or any(not isinstance(entry[key], str) or not entry[key] for key in _RESULT - {"value"})
            or entry["metric"] != "installedDcPowerSTC" or entry["unit"] != "W"
            or type(entry["value"]) not in (int, Decimal) or entry["value"] <= 0
            or not re.fullmatch(r"[a-zA-Z0-9_-]+[.]json", entry["inputName"])
            or not re.fullmatch(r"[0-9a-f]{64}", entry["inputSha256"])
            or not re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d+)?(?:Z|[+-](?:[01]\d|2[0-3]):[0-5]\d)",
                                entry["computedAt"])):
        raise ValueError(_("Invalid result: {identifier}.").format(identifier=identifier))
    datetime.fromisoformat(entry["computedAt"])


def _maps(data):
    extensions, results = data.get("extensions", {}), data.get("results", {})
    if not isinstance(extensions, dict) or not isinstance(results, dict):
        raise ValueError(_("Extensions and results must be JSON objects."))
    for uri, entry in extensions.items():
        _extension(uri, entry)
    for identifier, entry in results.items():
        _result(identifier, entry)
    return extensions, results


def _append_preserved(existing, incoming):
    for key, value in incoming.items():
        if key in existing and pv_json.digest(existing[key]) != pv_json.digest(value):
            raise ValueError(_("The proposal conflicts with preserved data for {identifier}.").format(identifier=key))
    return existing | incoming


def _validate_strings(incoming, reference):
    if not isinstance(incoming, dict):
        raise ValueError(_("The string collection must be a JSON object."))
    wired = set()
    for identifier, item in incoming.items():
        if (not _ID.fullmatch(identifier) or not isinstance(item, dict) or set(item) != {"modules", "mppt"}
                or not isinstance(item["modules"], list) or not item["modules"]
                or any(not isinstance(key, str) for key in item["modules"]) or not isinstance(item["mppt"], str)):
            raise ValueError(_("Invalid string: {identifier}.").format(identifier=identifier))
        if item["mppt"] not in reference["mppts"]:
            raise ValueError(_("String {identifier} points to a missing MPPT: {mppt}.").format(
                identifier=identifier, mppt=item["mppt"]))
        for key in item["modules"]:
            if key not in reference["modules"]:
                raise ValueError(_("String {identifier} points to a missing module: {module}.").format(
                    identifier=identifier, module=key))
            if key in wired:
                raise ValueError(_("Module {module} occurs more than once in the connections.").format(module=key))
            wired.add(key)


def _review(project, data, registry, step, review):
    extensions, results = _maps(data)
    provenance = extensions.get(pv_metadata.NAMESPACE, {})
    if (data["projectId"] != str(UUID(project.bim_id)) or not isinstance(provenance.get("payload"), dict)
            or provenance["payload"].get("version") != "0.1.0"):
        raise ValueError(_("The JSON does not match a Meridiana export of this project and variant."))

    layouts, _keys, _laid = jobs.layout_of(project)
    identities = pv_identity.read(registry, data["projectId"])
    base = pv_export.document(project, layouts, identities, step)
    meta = base["extensions"][pv_metadata.NAMESPACE]["payload"]
    topology = meta["topology"]
    review["modules"], review["strings"] = len(base["modules"]), len(base["strings"])
    review["omitted"] = len(topology["omittedRuns"])
    review["historical"] = sorted(results)
    if data["variantId"] != base["variantId"] or provenance["payload"].get("nativeVariant") != project.variant:
        raise ValueError(_("The variant or its export identity does not match the active project."))
    if provenance["payload"].get("revision") != meta["revision"]:
        raise ValueError(_("The export revision differs from the current variant. Export the active variant again."))

    # Unselected collections must match an actual projection. This also verifies the static graph and schema.
    for domain, keys in pv_metadata.DOMAINS.items():
        if domain == "results":
            continue
        for key in keys:
            if key != "strings" and pv_json.digest(data[key]) != pv_json.digest(base[key]):
                review["conflicts"].append(_("The proposal changes {domain} ({field}).").format(domain=domain, field=key))
    _validate_strings(data["strings"], base)
    if data["strings"].keys() != base["strings"].keys():
        raise ValueError(_("String identities differ. Adding or removing strings is outside this import."))

    changed = [key for key in data["strings"] if data["strings"][key] != base["strings"][key]]
    if not changed:
        raise ValueError(_("The proposal contains no connection changes."))
    kept_data = {"extensions": {pv_metadata.NAMESPACE: {"payload": {}}}}
    pv_metadata.restore(project, kept_data, pv_metadata.fingerprints(base))
    del kept_data["extensions"][pv_metadata.NAMESPACE]
    optional = _append_preserved(kept_data["extensions"],
                                 {uri: value for uri, value in extensions.items() if uri != pv_metadata.NAMESPACE})
    kept_results = kept_data.get("results", {})
    historical = _append_preserved(kept_results, results)
    if (set(historical) & {base["variantId"], *(key for field in ("modules", "tables", "strings", "mppts",
                                                                  "inverters", "moduleModels", "inverterModels")
                                               for key in base[field])}):
        raise ValueError(_("A result reuses an entity identity."))
    review["historical"] = sorted(historical)
    review["extensions"] = sorted(optional)
    for uri, entry in optional.items():
        if entry["critical"]:
            review["conflicts"].append(_("Unknown critical extension: {uri}.").format(uri=uri))
        affected = set(entry["dependsOn"]) & {"topology"}
        if "results" in entry["dependsOn"] and (
                (uri in kept_data["extensions"] and pv_json.digest(historical) != pv_json.digest(kept_results))
                or (uri in extensions and pv_json.digest(historical) != pv_json.digest(results))):
            affected.add("results")
        if affected:
            review["conflicts"].append(_("Extension {uri} depends on {domain}.").format(
                uri=uri, domain=", ".join(sorted(affected))))

    module_keys = meta["source"]["modules"]
    hardware = topology["inverters"]
    constrained = set(topology["invertersWithOptimizerDataOmitted"])
    runs = project.energy["strings"]["runs"]
    updates = {}
    for key in changed:
        item, previous = data["strings"][key], base["strings"][key]
        if set(item["modules"]) != set(previous["modules"]):
            review["conflicts"].append(_("String {identifier} changes its module membership.").format(identifier=key))
            continue
        tracker = base["mppts"][item["mppt"]]
        inverter = hardware[tracker["inverter"]]["number"]
        mppt = int(tracker["number"])
        mapping = topology["strings"][key]
        index = mapping["runIndex"]
        run = runs[index]
        if (constrained & {run["inverter"], inverter} or run.get("optimizer_group_sizes")):
            review["conflicts"].append(_("String {identifier} has optimizer data outside the exchange.").format(
                identifier=key))
            continue
        updates[index] = dict(inverter=inverter, mppt=mppt, modules=[module_keys[k] for k in item["modules"]])
        review["changes"].append(dict(string=index + 1, oldInverter=mapping["inverterNumber"],
                                      oldMppt=mapping["inputNumber"], inverter=inverter, mppt=mppt,
                                      order=item["modules"] != previous["modules"]))
    if review["conflicts"]:
        return
    for index, patch in updates.items():
        runs[index].update(patch)
    after = pv_export.document(project, layouts, identities, step)
    if any(pv_json.digest(after[key]) != pv_json.digest(data[key]) for key in ("inverters", "mppts", "strings")):
        raise ValueError(_("The connections would change or ambiguously reassign a native identity."))
    stored = {"extensions": pv_json.dumps(optional), "results": pv_json.dumps(historical),
              "domains": pv_metadata.fingerprints(after | ({"results": historical} if historical else {}))}
    if any(pv_json.digest(after[key]) != pv_json.digest(base[key]) for key in pv_metadata.REQUIRED - {"strings"}):
        raise ValueError(_("The proposal would change data outside the connections."))
    review.update(updates=updates, preserved=stored if optional or historical else {})


def preview(active, native_path, exchange_path, registry, step=_idle):
    """Return coverage and conflicts. A preview neither writes nor changes the active project."""
    native, exchange, registry = Path(native_path), Path(exchange_path), Path(registry)
    review = dict(native=str(native), exchange=str(exchange), variant=active.variant, conflicts=[], changes=[],
                  historical=[], extensions=[], modules=0, strings=0, omitted=0)
    try:
        step(0.04, CHECKING)
        if native.suffix.lower() != ".mer":
            raise ValueError(_("Save the active project as a .mer file before importing connections."))
        if exchange.suffix.lower() != ".json":
            raise ValueError(_("Choose the PV variant JSON file."))
        data, review["exchangeHash"] = _read_exchange(exchange)
        review["nativeHash"] = _file_digest(native)
        project = Project.from_json(project_archive.read(native))
        if (active.bim_id, active.variant, active.modified, active.energy) != (
                project.bim_id, project.variant, project.modified, project.energy):
            raise ValueError(_("The saved project revision and the active project differ."))
        _review(project, data, registry, step, review)
        if _file_digest(native) != review["nativeHash"] or _file_digest(exchange) != review["exchangeHash"]:
            raise ValueError(_("A source revision changed during the preview. Review the files again."))
    except (ValueError, OSError, RecursionError) as error:
        review["conflicts"].append(str(error))
    return review


def save_copy(review, target, step=_idle):
    """Recheck the approved source bytes, preserve untouched native fields, and publish exclusively."""
    if review["conflicts"] or not review.get("updates"):
        raise ValueError(_("The proposal has no approved connection changes."))
    target = Path(target)
    if target.suffix.lower() != ".mer":
        raise ValueError(_("Choose a new file with the .mer extension."))
    if target.exists():
        raise FileExistsError(_("The destination already exists. Choose a new file name."))
    native, exchange = Path(review["native"]), Path(review["exchange"])

    def verify_sources():
        if any(_file_digest(path) != review[key] for path, key in ((native, "nativeHash"), (exchange, "exchangeHash"))):
            raise ValueError(_("A source revision changed after the preview. Review the files again."))

    step(0.05, CHECKING)
    verify_sources()
    data = project_archive.read(native, exact_numbers=True)
    variant = next(item for item in data["variants"] if item["id"] == review["variant"])
    runs = variant["design"]["energy"]["strings"]["runs"]
    for index, changes in review["updates"].items():
        runs[int(index)].update(changes)
    if review["preserved"]:
        data.setdefault("resources", {}).setdefault(pv_metadata.RESOURCE, {})[review["variant"]] = review["preserved"]
    # The report may refer to unembedded attachments by a path relative to the original directory.
    if target.absolute().parent != native.absolute().parent:
        from meridiana.app.report import reports
        if "report" in data:
            data["report"] = reports.portable(reports.resolved(data["report"], native.absolute().parent),
                                               target.absolute().parent)
    data["modified"] = datetime.now(timezone.utc).isoformat(timespec="microseconds")
    step(0.65, WRITING)
    # Staged beside the target, not in a subfolder: a Flatpak's documents portal grants the chosen file's
    # folder entry, where a new subfolder may not be allowed.
    fd, temporary = mkstemp(prefix=f".{target.name}.", suffix=".part", dir=target.parent)
    os.close(fd)
    staged = Path(temporary)
    try:
        project_archive.write(staged, data, keep_backup=False, exact_numbers=True)
        reopened = project_archive.read(staged, exact_numbers=True)
        Project.from_json(pv_json.native_numbers(reopened))
        if pv_json.digest(reopened) != pv_json.digest(data):
            raise ValueError(_("The project copy did not preserve the original values."))
        verify_sources()
        step(0.99, WRITING)
        files.move_new(staged, target)
    finally:
        staged.unlink(missing_ok=True)
