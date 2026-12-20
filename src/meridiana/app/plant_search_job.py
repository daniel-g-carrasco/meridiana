"""The plant's searches the designer asks for, as jobs of the mechanism (R598, R731): «Choose automatically» (the
inverters sized by themselves, sizing.choose) and «Propose the strings» (plant.proposal). Before, a QRunnable of the
window that held the interpreter for the whole search (2,9 s on the synthetic plant of 2000 modules, 22/11/2026)
and showed only a sentence: now a process, the row of the one bar in the status bar (Shell/WorkBar.qml) with Cancel.

The job runs in the layout's process (`Kind.home`), as the plant after a change (app/plant_job.py): the layouts it
reads are those that process keeps, by sub-field and key; one it does not keep it lays out itself from the photo,
which is the project the search was asked on (the window asks only when the layouts are settled). The window's
language goes with it: the reasons and the notes of a proposal are words.

The search for the modules in no string (sizing.choose_free, R522) stays on the window's side for now: its «Stop»
gives the best proposal found so far, which a process cannot be told today without a channel of its own; it shows in
the same bar (Center.adopt)."""

from __future__ import annotations

from meridiana import i18n
from meridiana.app import layout_job
from meridiana.app.plant_job import _stopped
from meridiana.app.work.job import Kind, Refused
from meridiana.i18n import N_, _

SIZING = Kind(name="plant_sizing", title=N_("Choice of the inverters"), run="meridiana.app.plant_search_job:run",
              where="process", processes=1, keep_warm=layout_job.SESSION, low_priority=layout_job.KIND.low_priority,
              on_change="finish", topics=(), settle=0.0, home=layout_job.KIND.name)
STRINGS = Kind(name="plant_strings", title=N_("Proposal of the strings"), run="meridiana.app.plant_search_job:run",
               where="process", processes=1, keep_warm=layout_job.SESSION, low_priority=layout_job.KIND.low_priority,
               on_change="finish", topics=(), settle=0.0, home=layout_job.KIND.name)
# the searches of the window's side, adopted by the center to show in the same bar
FREE_TITLE = N_("Choice of the inverters for the modules in no string")


def request_of(session, what: str, options: dict) -> dict:
    """What travels: the photo, the keys of the layouts in hand, the options (picklable and small), the language."""
    good = session.good_results()
    return {"what": what, "photo": session.photo(), "keys": {sid: session.layout_keys.get(sid) for sid in good},
            "options": dict(options), "language": i18n.language()}


def candidates_of(maker: str) -> list:
    """The inverters of `maker` in the catalogue that have an AC power (as the window's job chose them)."""
    from meridiana.data import catalog
    wanted = maker.casefold()
    return [r for r in catalog.load("inverters") if str(r.get("manufacturer", "")).casefold() == wanted
            and float(r.get("ac_power_nominal_w") or r.get("pac") or 0) > 0]


def run(request: dict, ctx):
    """In the layout's process: sizing.choose («sizing») or plant.proposal («proposal») on the photo's project."""
    from meridiana.app.session import project_from
    from meridiana.core.energy import plant, sizing, stringing
    if request.get("language") and i18n.language() != request["language"]:
        i18n.setup(request["language"])
    ctx.progress(0, 0)
    project = project_from(request["photo"])
    kept = ctx.kept.setdefault("layouts", {})
    keys = request["keys"]
    results, missing = layout_job.from_kept(kept, keys)
    if missing:
        layout_job.lay_missing(project, kept, keys, results, missing)
    if missing:
        raise Refused(_("Wait for the current module layout before sizing the inverters."))
    results = {sid: results[sid] for sid in keys}
    ctx.checkpoint()
    options, stopped = request["options"], _stopped(ctx)
    if request["what"] == "sizing":
        candidates = options.get("candidates")
        if candidates is None:
            candidates = candidates_of(options["maker"])
        result = sizing.choose(project, plant.groups_of(project, results), candidates, options["ratio"],
                               t_cell_max_year=options.get("t_cell_max_year"), cancelled=stopped).light()     # the plants stay here: the window reads none of them
    else:
        budget = stringing.SearchBudget(limit=100000, cancelled=stopped)
        result = plant.proposal(project, results, search=budget,
                                **{k: v for k, v in options.items() if k not in ("maker", "candidates")})
    ctx.checkpoint()                    # a search cut short by Cancel is never given
    return result
