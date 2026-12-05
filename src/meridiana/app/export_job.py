"""The exports of the model (IFC4, ifc_export.py and ifc_append.py) and of the plan (DXF, dxf_export.py) as jobs of the
mechanism (R598, R731): before, a QRunnable of the window that held the interpreter for the whole export (2,4 s for the
IFC and 3,4 s for the DXF of the synthetic plant of 2000 modules, 22/11/2026). In the layout's process (`Kind.home`):
the layouts it reads are those that process keeps, one it does not keep it lays out itself from the photo. Each step
of the exporter is the job's progress; Cancel stops it at the next step, and nothing is written (the exporters write
whole or not at all). The result is the exporter's."""

from __future__ import annotations

from pathlib import Path

from meridiana import i18n
from meridiana.app import layout_job
from meridiana.app.platform import log
from meridiana.app.work.job import Kind
from meridiana.i18n import N_

KIND = Kind(name="export", title=N_("Export"), run="meridiana.app.export_job:run", where="process", processes=1,
            keep_warm=layout_job.SESSION, low_priority=layout_job.KIND.low_priority, on_change="finish", topics=(),
            settle=0.0, home=layout_job.KIND.name)


def request_of(session, what: str, path, options: dict) -> dict:
    """Export the snapshot as IFC, DXF or the open PV variant JSON."""
    if what == "pv_import_save":
        return {"what": what, "path": str(path), "options": options, "language": i18n.language()}
    good = session.good_results()
    return {"what": what, "photo": session.photo(), "keys": {sid: session.layout_keys.get(sid) for sid in good},
            "path": str(path), "options": dict(options), "language": i18n.language()}


def run(request: dict, ctx):
    from meridiana.app.session import project_from
    if request.get("language") and i18n.language() != request["language"]:
        i18n.setup(request["language"])
    ctx.progress(0, 1)
    path, options = Path(request["path"]), request["options"]

    def step(fraction: float, what: str) -> None:
        ctx.checkpoint()                        # Cancel: the exporter stops here, nothing written
        ctx.progress(max(0.0, min(1.0, float(fraction))), 1.0, what)

    if request["what"] == "pv_import_save":
        from meridiana.app.exchange import pv_import
        pv_import.save_copy(options["review"], path, step)
        return True
    project = project_from(request["photo"])
    if request["what"] == "pv_import_preview":
        from meridiana.app.exchange import pv_import
        return pv_import.preview(project, options["native"], path, options["registry"], step)
    kept = ctx.kept.setdefault("layouts", {})
    keys = request["keys"]
    results, missing = layout_job.from_kept(kept, keys)
    if missing and request["what"] != "pv_variant":
        layout_job.lay_missing(project, kept, keys, results, missing)

    if request["what"] == "pv_variant":
        from meridiana.app.exchange import pv_export
        known = {sid: (keys[sid], result) for sid, result in results.items() if not isinstance(result, Exception)}
        return pv_export.export_project(project, path, Path(options["registry"]), known, step)
    if request["what"] == "dxf":
        from meridiana.app.exchange import dxf_export
        known = {sid: (keys[sid], r) for sid, r in results.items() if not isinstance(r, Exception)}
        return dxf_export.export_project(project, path, known, options.get("frame", "local"),
                                         tuple(options.get("parts") or dxf_export.PARTS), step)
    from meridiana.app.exchange import ifc_export
    from meridiana.core.energy import plant as plant_model
    results = {sid: r for sid, r in results.items() if not isinstance(r, Exception)}
    plant = None
    try:
        plant = plant_model.build(project, results, check=False)
        strings = {(sf, key): s.label for s in plant.strings for sf, key, _c in s.modules}
    except Exception as error:      # noqa: BLE001  the strings are a property: the model goes without them
        log.complain("ifc strings", error)
        strings = {}
    if options.get("part") == "original":       # r22-ifc: the plant added to the architect's own file
        from meridiana.app.exchange import ifc_append
        return ifc_append.append(project, results, ifc_append.original_of(project), path, strings, plant, step)
    return ifc_export.export(project, results, path, strings=strings, progress=step, what=options.get("part", "all"),
                             plant=plant)
