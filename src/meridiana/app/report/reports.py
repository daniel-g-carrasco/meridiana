"""The report's templates and settings (R61, docs/compiti/19r-relazione.md), without Qt: which chapters a template
writes and in which order, which data each chapter needs to be there, the choices the project keeps
(`Project.report`) and the author's profiles the preferences keep (`Config.report_profiles`).

Two templates: «Complete», the default, ten chapters from the summary to the annexes, with a cover and the
contents; «Compact», the essentials in a few pages, in the order of the reports of the inverters' design
programs (overview and results, energy month by month, modules by sub-field, electrical design, simulation
parameters). No name, firm or place is in the program: the author's are written once in the preferences, as
profiles, and chosen for each project; without a profile the report says only the project and the date.

A chapter is written when the template has it, the designer left it on and its data are there: a chapter without
data is left out, never written empty.

The attachments are PDF files the designer adds (the datasheets of the modules, of the inverters, of the
optimizers, the certificates): put after the last chapter, each behind a page that names it and listed in the
contents with its page (ui/report.py merges them with pypdf). The project embeds their bytes on save and also keeps
paths: absolute in memory, relative to the project's file in the file (`portable`, `resolved`), so an older project
still works and a moved one no longer depends on the original files."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from meridiana.i18n import _, pgettext


KINDS = ("pdf", "odt", "docx")           # the report as a PDF, or editable (R460: ODT first, then DOCX)


def kind_of(path: Path, kind: str = "") -> str:
    """The format of a report: the one asked, else the file's extension, else PDF."""
    kind = (kind or Path(path).suffix.lstrip(".")).lower()
    return kind if kind in KINDS else "pdf"


def register_paths(path: Path) -> tuple[Path, Path]:
    """The register's two files beside the report at `path`: the hours as a CSV file, «How it is computed» as a
    PDF."""
    stem = Path(path).with_suffix("")
    return (stem.with_name(f"{stem.name} - {_('register of the calculations')}.csv"),
            stem.with_name(f"{stem.name} - {_('how it is computed')}.pdf"))


DEFAULT = "complete"


@dataclass(frozen=True)
class Chapter:
    id: str
    title: str
    needs: tuple[str, ...] = ()      # the report's data that must be there ("sim", "results", "plant", "load"...)
    note: str = ""                   # what it holds, beside its box in the Report phase


@dataclass(frozen=True)
class Template:
    id: str
    name: str
    note: str
    chapters: tuple[str, ...]
    contents: bool                   # the list of the chapters with their pages, after the cover


def chapters(*, profile_id: str = "it") -> dict[str, Chapter]:
    """Every chapter of every template, by id."""
    items = [
        Chapter("summary", _("Summary"), ("sim",),
                _("The headline numbers, the layout in 3D and the plan of the modules")),
        Chapter("site", _("Site and climate data"), (),
                _("Where, the weather used and its source, irradiation and temperature month by month")),
        Chapter("layout", _("Roofs and layout"), ("results",),
                _("Each sub-field: area, modules, mounting, orientation, distances, the rows' pitch")),
        Chapter("plant", _("Electrical system"), ("plant",), _("Inverters and their strings, the modules of each string")),
        Chapter("production", _("Energy yield"), ("sim",),
                _("Month by month with PVGIS beside, the losses from the sun to the grid")),
        Chapter("consumption", _("Consumption and balance"), ("load",),
                _("The consumption by band, self-consumption and the energy fed in")),
        Chapter("economics", _("Economics"), ("econ",),
                _("Saving, investment, cash flow, the size of the system and of the storage")),
        Chapter("checks", _("Checks and standards"), ("checks",),
                _("Every check with its result and its source, the notes of the rules that apply")),
        Chapter("methods", _("Parameters and methods"), ("sim",),
                _("How each number is computed: models, losses, thresholds, with source and formula")),
        Chapter("annexes", _("Component data"), ("sim",),
                _("The data of the modules and of the inverters used")),      # «Annexes» until R291: the PDF
                                                                              # attachments are the attachments
        Chapter("register", _("Register of the calculations"), ("sim",),
                _("Every number of the report with its code, what it is and where it comes from")),
        Chapter("overview", _("System overview and results"), ("sim",),
                _("The headline numbers, the layout in 3D and the plan of the modules")),
        Chapter("monthly", _("Estimated monthly energy"), ("sim",),
                _("The energy month by month, as a table and a chart")),
        Chapter("fields", _("Modules by sub-field"), ("results",),
                _("For each sub-field: module, number, power, mounting, orientation, tilt")),
        Chapter("electrical", _("Electrical design"), ("plant",),
                _("Inverters and their strings, the modules of each string")),
        Chapter("parameters", _("Simulation parameters"), ("sim",),
                _("Place, weather and its source, the losses applied")),
    ]
    from meridiana.app.profiles import registry
    result = {c.id: c for c in items}
    result.update(registry.get(profile_id).report_chapters(None))
    return result


def templates() -> dict[str, Template]:
    items = [
        Template("complete", pgettext("report template", "Complete"),
                 _("Cover, contents and the chapters from the summary to the register of the calculations: the "
                   "technical report."),
                 ("summary", "site", "layout", "plant", "production", "consumption", "economics", "checks",
                  "methods", "annexes", "register"), True),
        Template("compact", _("Compact"),
                 _("The essentials in a few pages, as the inverters' design programs write them: results, "
                   "energy month by month, modules, strings, parameters."),
                 ("overview", "monthly", "fields", "electrical", "parameters"), False),
        Template("client", _("Client presentation"),
                 _("Results, monthly energy, costs and checks for discussing the project with the client."),
                 ("overview", "monthly", "economics", "checks"), False),
        Template("electrical", _("Electrical design review"),
                 _("Site, layout, inverters, strings, checks and component data for a technical review."),
                 ("site", "layout", "plant", "checks", "annexes", "register"), True),
        Template("energy", _("Energy and assumptions"),
                 _("Weather, production, consumption, economics and calculation methods, with checks."),
                 ("site", "production", "consumption", "economics", "checks", "methods", "register"), True),
    ]
    return {t.id: t for t in items}


def settings(project) -> dict:
    """The project's choices for its report, the defaults filled in: the template, the chapters turned off, the
    author's profile (None: the preferences' default), the client, whether the address is written, the
    revision, the attachments ({"path", "title"}, in their order) and whether the register of the calculations is
    exported with the report."""
    raw = dict(getattr(project, "report", None) or {})
    template = raw.get("template") if raw.get("template") in templates() else DEFAULT
    off = [c for c in raw.get("off", []) if isinstance(c, str)]
    profile = raw.get("profile")
    return {"template": template, "off": off, "profile": profile if isinstance(profile, str) else None,
            "client": str(raw.get("client") or ""), "address": raw.get("address", True) is not False,
            "revision": str(raw.get("revision") or ""), "attachments": clean_attachments(raw.get("attachments")),
            "register": raw.get("register") is True,
            "sun_map": raw["sun_map"] if isinstance(raw.get("sun_map"), bool) else template == "complete"}


# the attachments

def clean_attachments(raw) -> list[dict]:
    """The attachments as the settings give them: {"path", "title"} for each entry with a path, the rest left out
    (a file edited by hand)."""
    out = []
    for a in raw if isinstance(raw, list) else []:
        if isinstance(a, dict) and isinstance(a.get("path"), str) and a["path"].strip():
            out.append({"path": a["path"].strip(), "title": str(a.get("title") or "").strip()})
    return out


def attachment_title(a: dict) -> str:
    """The name an attachment goes by in the report: its own, else its file's without the extension."""
    return a.get("title") or Path(a["path"]).stem


def _rebased(report: dict, change) -> dict:
    if not isinstance(report, dict) or not isinstance(report.get("attachments"), list):
        return report
    items = [{**a, "path": change(a["path"])} if isinstance(a, dict) and isinstance(a.get("path"), str) and
             a["path"].strip() else a for a in report["attachments"]]
    return {**report, "attachments": items}


def portable(report: dict, folder: Path) -> dict:
    """The report's settings as the project's file keeps them: each attachment's path relative to the file's
    `folder`, with «/» between its parts; absolute when it lies on another drive (Windows has no relative path
    from one drive to another)."""
    def relative(path: str) -> str:
        p = Path(path)
        if not p.is_absolute():
            return path
        try:
            return Path(os.path.relpath(p, folder)).as_posix()
        except ValueError:
            return str(p)
    return _rebased(report, relative)


def resolved(report: dict, folder: Path) -> dict:
    """The report's settings as the program holds them: each attachment's path absolute, a relative one taken from
    the project file's `folder`."""
    def absolute(path: str) -> str:
        p = Path(path)
        return str(p if p.is_absolute() else Path(os.path.normpath(Path(folder) / p)))
    return _rebased(report, absolute)


def has(data: dict, key: str) -> bool:
    """Whether the report's data have `key` with something to write."""
    value = data.get(key)
    if key == "results":
        return any(getattr(r, "modules", None) for r in (value or {}).values())
    if key == "plant":
        return value is not None and bool(getattr(value, "units", None))
    if key == "checks":
        return bool(value) or bool(data.get("rules_notes"))
    return value is not None


def chapter_choices(profile_id: str, settings: dict, data: dict) -> list[dict]:
    """The selected template's choices and the data each disabled chapter still needs."""
    known = chapters(profile_id=profile_id)
    labels = {"sim": _("the production"), "results": _("modules laid"), "plant": _("inverters"),
              "load": _("the consumption"), "econ": _("the economics"), "checks": _("checks")}
    rows = []
    for order, ident in enumerate(templates()[settings["template"]].chapters, 1):
        chapter = known[ident]
        needed = missing(chapter, data)
        reason = _("Left out: it needs {what}.").format(
            what=", ".join(labels.get(key, key) for key in needed)) if needed else ""
        rows.append({"id": ident, "title": f"{order}. {chapter.title}", "checked": ident not in settings["off"],
                     "enabled": not needed, "note": chapter.note, "reason": reason})
    return rows


def missing(chapter: Chapter, data: dict) -> list[str]:
    """The data `chapter` needs and does not have."""
    return [k for k in chapter.needs if not has(data, k)]


def plan(project, data: dict) -> list[Chapter]:
    """The chapters to write, in order: the template's, left on, with their data."""
    s = settings(project)
    every = chapters(profile_id=project.regulatory_profile)
    return [every[c] for c in templates()[s["template"]].chapters
            if c not in s["off"] and not missing(every[c], data)]


# the author's profile (Preferences > Report): what the cover, the header and the footer say
PROFILE_KEYS = ("name", "signer", "register", "firm", "address", "phone", "email", "web", "logo", "accent")
ACCENT = "#1c6e8c"               # the report's accent when the profile gives none (study 24, sketch V1)
NOBODY = "<nobody>"              # Config.report_profile when «Nobody» was chosen in the Settings; "" is no choice made


def profile_labels() -> dict[str, str]:
    return {"name": _("Profile"), "signer": _("Name and title"), "register": _("Professional register"),
            "firm": _("Firm"), "address": _("Address"), "phone": _("Phone"), "email": _("E-mail"),
            "web": _("Website"), "logo": _("Logo"), "accent": _("Accent colour")}


def clean_profile(raw) -> dict | None:
    """A profile as the configuration keeps it: the known keys, as text; None for what is not a profile."""
    if not isinstance(raw, dict) or not str(raw.get("name") or "").strip():
        return None
    return {k: str(raw.get(k) or "").strip() for k in PROFILE_KEYS}


def _by_name(profiles: list) -> dict:
    return {p["name"]: p for p in (clean_profile(x) for x in profiles) if p}


def default_profile(profiles: list, default: str = "") -> str:
    """The name of the profile for the projects that choose none: the one the Settings name; when they name none, the
    only one there is (R331: a logo put in the only profile did not reach the report, the default was still «Nobody»);
    "" when «Nobody» was chosen there (`NOBODY`) or there are several and none is named."""
    names = _by_name(profiles)
    if default == NOBODY:
        return ""
    if default in names:
        return default
    return next(iter(names)) if len(names) == 1 else ""


def profile_for_name(profiles: list, name: str) -> dict | None:
    return _by_name(profiles).get(name)


def profile_for(project, profiles: list, default: str = "") -> dict | None:
    """The profile the project's report is signed with: its own choice, or the default (`default_profile`); ""
    chosen means none."""
    chosen = settings(project)["profile"]
    return _by_name(profiles).get(default_profile(profiles, default) if chosen is None else chosen)


def signature(project, profiles: list, default: str = "") -> dict:
    """Who signs the project's report and why (R331), for the window and its panel: {"name", "source", "profile"}.
    `source`: "project" its own choice, "default" the Settings' or the only profile, "embedded" the one saved in the
    project's file, "nobody" chosen as none, "missing" a choice that names no profile, "none" nothing to sign with.
    `profile` is this PC's profile of that name: what is written in the Settings wins over the copy in the file, or a
    logo put in the profile would never reach a project saved before; None with "embedded" means the file's copy (a
    project received, portability.profile)."""
    chosen = settings(project)["profile"]
    local = _by_name(profiles)
    embedded = clean_profile((getattr(project, "resources", None) or {}).get("report_profile"))
    kept = embedded["name"] if embedded else ""

    def answer(name: str, source: str) -> dict:
        return {"name": name, "source": source, "profile": local.get(name)}
    if chosen == "":
        return answer("", "nobody")
    if chosen is not None:
        if chosen in local:
            return answer(chosen, "project")
        return answer(chosen, "embedded" if chosen == kept else "missing")
    if kept:
        return answer(kept, "embedded")
    name = default_profile(profiles, default)
    return answer(name, "default") if name else answer("", "none")


def accent_of(profile: dict | None) -> str:
    """The report's accent: the profile's colour when it is one («#1c6e8c» or «1c6e8c»), else the blue of the
    sketch."""
    import re
    raw = str((profile or {}).get("accent") or "").strip().lstrip("#")
    return f"#{raw.lower()}" if re.fullmatch(r"[0-9a-fA-F]{6}", raw) else ACCENT
