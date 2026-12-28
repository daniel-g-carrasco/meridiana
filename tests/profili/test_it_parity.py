"""Compare semantic outputs and every vector with immutable Italian references."""

import copy
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

import numpy as np
from _fixtures import legacy_format
from profili.snapshot import BANKS, REFERENCE, ROOT
from profili.reference_storage import document, differences, unpack
from profili.report_reference import later_report_reference
from profili.economics_reference import INPUT_LABEL, TEXT, later_economic_fields
from profili.pipeline_reference import normalize_pipeline


class ItalianParity(unittest.TestCase):
    pass


def legacy_metadata(value):
    """Project format metadata is checked separately by the format contract tests (_fixtures.legacy_format; 32 only
    an obstacle's base, written when it is not zero, left out here)."""
    if isinstance(value, list):
        return [legacy_metadata(v) for v in value]
    if not isinstance(value, dict):
        return value
    out = {k: legacy_metadata(v) for k, v in value.items()}
    if "ring" in out and "kind" in out and out.get("base") == 0.0:
        out.pop("base")                 # format 32: an exclusion's base, 0 for all of these banks (as before it)
    if out.get("format") == "meridiana-project":
        legacy_format(out)
    return out


def check_later_fields(actual, bank, lang):
    """Check later decisions at their exact paths, then restore the original shape for parity."""
    changes = json.loads((REFERENCE.parent / "calcoli-successivi.json").read_text(encoding="utf-8"))
    delta = []
    decisions = changes.get(f"{bank}-{lang}", [])
    if bank == "pipeline":
        # These fixtures have neither a rated-power window nor a product-specific fuse rule.
        inverter = ("plant/units/0/spec", "sim/parts/inverter")
        modules = ("arrays/0/module", "per_array/0/a/module")
        decisions.extend([
            {"paths": [f"/{case}/result/{path}/full_power_{bound}" for case in actual
                       for path in inverter for bound in ("min", "max")], "expected": None},
            {"paths": [f"/{case}/result/sim/parts/{path}/parallel_protection_source"
                       for case in actual for path in modules], "expected": ""},
        ])
    for change in decisions:
        for pointer in change["paths"]:
            parent = actual
            parts = pointer.split("/")[1:]
            try:
                for part in parts[:-1]:
                    parent = parent[int(part) if isinstance(parent, list) else part]
                key = int(parts[-1]) if isinstance(parent, list) else parts[-1]
                value = parent[key]
            except (IndexError, KeyError, TypeError, ValueError):
                delta.append(f"{pointer}: missing or invalid path")
                continue
            if value != change["expected"]:
                delta.append(f"{pointer}: expected {change['expected']!r}, got {value!r}")
                continue
            if bank == "pipeline" and parts[1:3] == ["report", "complete"] and key == "worked":
                prefix = f"/{parts[0]}/result/econ/record/steps/"
                chapter = "040" if parts[0].startswith("True_") else "030"
                steps = actual[parts[0]]["result"]["econ"]["record"]["steps"]
                indices = [int(path.split("/")[-2]) for path in change["paths"] if path.startswith(prefix)]
                if parent.get("k") != "step" or not any(
                    parent.get("code") == f"R-{chapter}.{i + 1:02}" and parent.get("title") == steps[i]["title"]
                    for i in indices
                ):
                    delta.append(f"{pointer}: wrong R661 record step")
                    continue
            if "historical" in change:
                parent[key] = change["historical"]
            else:
                del parent[key]
    return delta


def check_new_economics(actual, historical, vectors, lang, *, pipeline):
    delta = []
    cases = actual if pipeline else actual["money"]
    for case, data in cases.items():
        result = data["result"]
        econ = result["econ"] if pipeline else result
        historical_result = historical[case]["result"] if pipeline else historical["money"][case]["result"]
        prior = historical_result["econ"] if pipeline else historical_result
        steps = {step["key"]: step for step in econ["record"]["steps"]}
        for key, fields, old in later_economic_fields(econ, prior, vectors, lang, {} if pipeline else data["settings"]):
            step = steps[key]
            if pipeline and key == "balance":
                delta.extend(normalize_pipeline(case, data, old, lang, fields, historical_result))
            for field, expected in fields.items():
                if not differences(expected, step.get(field), limit=1):
                    step[field] = old[field]
                else:
                    delta.append(f"/{case}/economics/{key}/{field}: expected {expected!r}, got {step.get(field)!r}")
            if key == "community":
                for index, field, expected in ((1, "decimals", 2),
                                                (2, "source", {"kind": "input", "label": TEXT[lang][INPUT_LABEL], "ref": ""})):
                    quantity = step["inputs"][index]
                    if quantity[field] == expected:
                        quantity[field] = old["inputs"][index][field]
                    else:
                        delta.append(f"/{case}/economics/{key}/inputs/{index}/{field}: expected {expected!r}")
    return delta


def revised_document(frozen, data):
    revised = document(data, {}, compact=frozen["compact_lists"])
    return {**frozen, **{key: revised[key] for key in ("data", "sha256", "source_fields")}}


def later_catalogue_reference(frozen, bank):
    """Apply the reviewed optimizer changes to the immutable bank, independently of the live catalogue."""
    updates = json.loads((REFERENCE.parent / "cataloghi-successivi.json").read_text(encoding="utf-8"))
    sources = {pid: group["source"] for group in updates["sources"] for pid in group["passages"]}
    data = copy.deepcopy(frozen["data"])
    if bank == "electrical":
        data["market"][2]["rules"][1]["source"] = sources["huawei_sun2000_p"]
    else:
        rows = data["passages"]
        titles = {r["id"]: r["title"] for r in rows if r["topic"] == "family"}
        for row in rows:
            pid = row["id"]
            family = pid.partition(".")[0]
            if family in titles and not pid.endswith(".partial.program"):
                maker, = row["models"]
                row["models"].append(titles[family].removeprefix(maker + " "))
            row["patterns"] = [updates["patterns"].get(p, p) for p in row["patterns"]]
            row["source"] = sources.get(pid, row["source"])
            row["text"] = updates["texts"].get(pid, row["text"])
    return revised_document(frozen, data)


def later_interface_reference(frozen, lang):
    """Apply the documented UI decisions to the historical interface, keeping its technical rules and passages."""
    decisions = json.loads((REFERENCE.parent / "interfaccia-successiva.json").read_text(encoding="utf-8"))
    words = decisions[lang]
    data = copy.deepcopy(frozen["data"])
    for tool, after in zip(decisions["tools"], ("read_navigation", "design_rules"), strict=True):
        names = [item["name"] for item in data["tools"]]
        data["tools"].insert(names.index(after) + 1, tool)

    manual = next(item for item in data["tools"] if item["name"] == "search_manual")
    manual["description"] = ("Search Meridiana's user manual (in the interface language) and its commands (menu, keys) for how to do "
                             "something in the program. Use it before explaining how to use Meridiana.")
    manual["parameters"]["properties"]["query"]["description"] = "a few words in the current interface language"
    lines = data["persona"].splitlines(keepends=True)
    lines.remove(decisions["local_privacy_line"])
    for old, new in words["persona_lines"]:
        lines[lines.index(old)] = new
    data["persona"] = "".join(lines)

    data["help"]["phase.plant"]["short"] = words["plant_short"]
    data["help"]["subfield"]["text"] = words["subfield_help"]
    data["help"]["plant.defaults"] = words["plant_defaults_help"]
    data["help"].update(words["privacy_help"])
    data["help"]["phase.production"]["text"] = words["production_weather_help"]
    fields = data["schemas"]["site"][0]["fields"]
    italy, poland = ("Italy", "Poland") if lang == "en" else ("Italia", "Polonia")
    label = "Regulatory profile" if lang == "en" else "Profilo normativo"
    auto = ("Automatic: " if lang == "en" else "Automatico: ") + italy
    options = [dict(value=key, label=name, enabled=True) for key, name in
               (("auto", auto), ("it", italy), ("generic", "Standard"), ("pl", poland))]
    countries = (("Austria", "Belgium", "Switzerland", "Germany", "Spain", "France", "United Kingdom", "Netherlands", "Portugal")
                 if lang == "en" else
                 ("Austria", "Belgio", "Svizzera", "Germania", "Spagna", "Francia", "Regno Unito", "Paesi Bassi", "Portogallo"))
    options.extend(dict(value=key, label=name, enabled=True)
                   for key, name in zip("at be ch de es fr gb nl pt".split(), countries, strict=True))
    fields.insert(1, dict(fields[0], id="regulatory_profile", kind="choice", label=label,
                          value="auto", display="auto", options=options))
    reserved = next(field for field in data["schemas"]["site"][0]["fields"] if field["id"] == "reserved")
    reserved["help"] = "privacy.reserved"
    reserved.update(words["reserved"])
    fields.insert(fields.index(reserved) + 1,
                  dict(reserved, id="consent.epw", label=words["epw_consent_label"], help=""))
    defaults = data["schemas"]["defaults"][0]
    defaults.update(words["defaults"])
    defaults["fields"] = [f for f in defaults["fields"] if f["id"] not in ("defaults_hint", "module")]
    sections = data["schemas"]["subfield"]
    fields = {f["id"]: f for section in sections for f in section["fields"]}
    sections[0]["fields"].remove(fields["catalog_module"])
    fields["module"].update(words["module"])
    fields["fill"].update(words["fill"])
    fields["empty"]["label"] = words["empty_label"]
    laying = json.loads((REFERENCE.parent / "posa-successiva.json").read_text(encoding="utf-8"))
    for place in laying["interface"][lang]:
        listed = data["schemas"][place["schema"]][place["section"]]["fields"]
        at = next(i for i, f in enumerate(listed) if f["id"] == place["after"]) + 1
        listed[at:at] = place["fields"]

    return revised_document(frozen, data)


def later_laying_layouts(frozen, lang):
    """PIANO_POSA_R00 (Daniel 28/11/2026): the distance from the perimeter (D4, 0 m) among every project's parameters,
    and the checks of P4 on the synthetic sheds with rows by hand (posa-successiva.json, report_reference too)."""
    laying = json.loads((REFERENCE.parent / "posa-successiva.json").read_text(encoding="utf-8"))["layouts"][lang]
    data = copy.deepcopy(frozen["data"])
    for name, project in data.items():
        for params in project.get("params", []):
            params.setdefault("setback", 0.0)
            params.setdefault("pitch_turn", 0.0)  # Existing flush rows start aligned with their pitch.
        said = laying.get(name)
        if said:
            project["checks"][0:0] = said["checks"]
            project["manual"][0].extend(said["manual"])
    return revised_document(frozen, data)


def later_plant_locations(frozen, bank):
    """The layout and rule fixtures never supply a wired plant to these checks."""
    data = copy.deepcopy(frozen["data"])

    def rule_checks(case):
        yield from case["items"]
        yield from case["document_items"]

    if bank == "rules":
        items = [item for name, case in data.items() if name not in ("connections", "activities")
                 for item in rule_checks(case)]
        items.extend(item for connection in data["connections"] for item in connection)
    else:
        items = [item for case in data.values()
                 for item in (*case["checks"], *rule_checks(case["facts"]),
                              *(item for group in case["manual"] for item in group))]
    for item in items:
        item["plant_locations"] = []
    return revised_document(frozen, data)


def later_fire_rule_reference(frozen, lang):
    """Apply the approved N15/N18 paragraphs wherever the historical outputs quote them."""
    approved = json.loads((REFERENCE.parent / "testi-antincendio.json").read_text(encoding="utf-8"))[lang]
    interface = unpack((REFERENCE / f"interface-{lang}.json.gz").read_bytes())
    rules = (json.loads(item["content"]) for item in interface["data"]["individual_rules"] if not item["error"])
    historical = {rule["id"]: rule["paragraphs"] for rule in rules if rule.get("id") in approved}
    replacements = {}
    for rule_id, paragraphs in approved.items():
        replacements.update(zip(historical[rule_id], paragraphs, strict=True))

    def revise(value):
        if isinstance(value, str):
            for before, after in replacements.items():
                value = value.replace(before, after)
        elif isinstance(value, list):
            return [revise(item) for item in value]
        elif isinstance(value, dict):
            return {key: revise(item) for key, item in value.items()}
        return value

    updated = document(revise(frozen["data"]), {}, compact=False)
    return {**frozen, "data": updated["data"], "sha256": updated["sha256"]}


def check_bank(bank, lang):
    def check(self):
        path = REFERENCE / f"{bank}-{lang}.json.gz"
        with tempfile.TemporaryDirectory() as folder:
            done = subprocess.run([sys.executable, "-m", "profili.worker", bank, lang, folder], cwd=ROOT,
                                  capture_output=True, text=True, encoding="utf-8", timeout=300)
            self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
            actual_path = Path(folder) / f"{bank}-{lang}.json"
            actual = json.loads(actual_path.read_text(encoding="utf-8"))
            if "renderer_missing" in actual:
                self.skipTest("Renderer unavailable: " + actual["renderer_missing"])
            expected = unpack(path.read_bytes())
            if bank == "interface":
                expected = later_interface_reference(expected, lang)
            if bank in ("electrical", "interface"):
                expected = later_catalogue_reference(expected, bank)
            if bank in ("pdf", "reports_geometry"):
                expected = later_report_reference(expected, bank, lang)
            if bank in ("electrical", "interface", "layouts", "reports_geometry", "rules"):
                expected = later_fire_rule_reference(expected, lang)
            if bank == "layouts":
                expected = later_laying_layouts(expected, lang)
            if bank in ("layouts", "rules"):
                expected = later_plant_locations(expected, bank)
            vectors = {}
            if actual_path.with_suffix(".npz").exists():
                with np.load(actual_path.with_suffix(".npz"), allow_pickle=False) as arrays:
                    vectors = dict(arrays)
            delta = []
            if bank in ("pipeline", "reports_geometry", "pdf"):
                profile = "Regulatory profile: Italy" if lang == "en" else "Profilo normativo: Italia"
                if bank == "pdf":
                    for template, pages in actual.items():
                        mark = (" · " if template == "compact" else "\n") + profile
                        self.assertEqual(pages[0].count(mark), 1)
                        pages[0] = pages[0].replace(mark, "", 1)
                else:
                    for case in actual.values():
                        templates = case["report"] if bank == "pipeline" else case
                        for template, output in templates.items():
                            doc = output["document"]
                            if template == "compact":
                                lines = doc["head"]["lines"]
                            else:
                                site_label = "Site" if lang == "en" else "Sito"
                                lines = next(m["lines"] for m in doc["cover"]["meta"] if m["t"] == site_label)
                            self.assertEqual(lines.count(profile), 1)
                            lines.remove(profile)
            if bank in ("calendar", "pipeline"):
                delta.extend(check_new_economics(actual, expected["data"], vectors, lang, pipeline=bank == "pipeline"))
            if bank in ("calendar", "charts", "electrical", "interface", "pipeline"):
                delta.extend(check_later_fields(actual, bank, lang))
            if bank == "persistence":
                # the formats frozen after the bank (32: an obstacle's base) are checked by tests/formati
                actual = {k: v for k, v in actual.items() if not k.startswith("progetto-v")
                          or not k.removeprefix("progetto-v").split(".")[0].isdigit()
                          or int(k.removeprefix("progetto-v").split(".")[0]) <= 31}
            result = document(legacy_metadata(actual), vectors, compact=expected["compact_lists"])
            frozen_delta = differences(expected, result, limit=None)
            if delta or frozen_delta:
                saved = Path(tempfile.mkdtemp(prefix=f"meridiana-{bank}-{lang}-",
                                              dir=os.environ.get("MERIDIANA_PROFILE_EVIDENCE")))
                for output in Path(folder).iterdir():
                    shutil.copy2(output, saved / output.name)
                sections = [(f"Later decisions ({len(delta)})", delta),
                            (f"Frozen reference ({len(frozen_delta)})", frozen_delta)]
                full = "\n\n".join("\n".join([title, *lines]) for title, lines in sections)
                (saved / "differences.txt").write_text(full + "\n", encoding="utf-8")
                preview = "\n".join("\n".join([title, *(line[:800] for line in lines[:4])])
                                    for title, lines in sections)
                self.fail(f"{bank}/{lang}: reference changed\n{preview}"
                          f"\nComplete differences and actual JSON/NPZ: {saved}")
    return check


for _bank in BANKS:
    for _lang in ("it", "en"):
        setattr(ItalianParity, f"test_{_bank}_{_lang}", check_bank(_bank, _lang))
