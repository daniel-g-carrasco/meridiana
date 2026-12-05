"""Prepare the choices and preview of an import through the common jobs center."""

import copy
from pathlib import Path

from meridiana import i18n
from meridiana.app.work.job import Kind
from meridiana.i18n import N_

PVSYST_READ = Kind("pvsyst_read", N_("Reading the PVsyst project"),
                   "meridiana.app.exchange.import_preview_job:read_pvsyst")
PVSYST_MAP = Kind("pvsyst_map", N_("Bringing in the PVsyst project"),
                  "meridiana.app.exchange.import_preview_job:map_pvsyst")
# IFC solids are already in the dialog's memory for the preview. Avoid serializing the entire model on the
# window's thread for each placement option. The planning thread borrows the read-only solids.
IFC_PLAN = Kind("ifc_plan", N_("Placing the IFC model"),
                "meridiana.app.exchange.import_preview_job:plan_ifc", where="thread")


def read_pvsyst(request, _ctx):
    from meridiana.app.exchange.pvsyst import project
    path, language = request
    i18n.setup(language)
    return project.read_project(Path(path))


def map_pvsyst(request, ctx):
    from meridiana.app.exchange.pvsyst import mapping, project
    source, chosen, language = request
    i18n.setup(language)
    total = len(chosen) + 1
    ctx.progress(0, total)
    variants = []
    for index, choice in enumerate(chosen, 1):
        ctx.checkpoint()
        variants.append(project.read_variant(source.variants[choice].path))
        ctx.progress(index, total)
    ctx.checkpoint()
    return mapping.to_project(source, variants)


def plan_ifc(request, ctx):
    from meridiana.app.exchange import ifc_import
    from meridiana.app.session import project_from
    found, photo, how, north, filename, options = request
    ctx.checkpoint()
    copied = {key: (value if key == "solids" else copy.deepcopy(value)) for key, value in found.items()}
    ctx.checkpoint()
    return ifc_import.plan(copied, project_from(photo), how, north, name=Path(filename).stem,
                           source_name=filename, **options)
