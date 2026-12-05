"""Annual obstacle losses on the placed modules, as read from the shared sun map."""

import math
from dataclasses import replace

from meridiana.app.interface import theme_colors
from meridiana.core.energy import irradiance_map as im
from meridiana.i18n import _, number

from . import blocks, figures


def loss_colours(scale):
    return [theme_colors.SUN_MAP[f"{scale}_{tone}"]
            for tone in theme_colors.sun_tones(len(im.LOSS_CLASSES) - 1, False)]


def sheets(project, results, arrays, scale):
    values = {(a["subfield"], key): float(value)
              for a in arrays for key, value in zip(a["keys"], a["loss"], strict=False)}
    laid = [sf for sf in project.subfields if sf.filled and getattr(results.get(sf.id), "modules", None)]
    expected = {(sf.id, str(pm.key)) for sf in laid for pm in results[sf.id].modules}
    if not expected or any(not math.isfinite(values.get(key, math.nan)) for key in expected):
        return
    colours = loss_colours(scale)
    legend = [(f"{number(lo, 0)}–{number(hi, 0)} %", colour)
              for lo, hi, colour in zip(im.LOSS_CLASSES[:-1], im.LOSS_CLASSES[1:], colours, strict=True)]
    buildings = {b.id: b for b in project.buildings}
    groups = {}
    for sf in laid:
        groups.setdefault(sf.building if sf.building in buildings else sf.id, []).append(sf)
    for key, fields in groups.items():
        building = buildings.get(key)
        title = (building.name if building is not None else fields[0].name) or project.name
        keys = [(sf.id, pm.key) for sf in fields for pm in results[sf.id].modules]
        losses = [values[(sfid, str(module))] for sfid, module in keys]
        if max(losses) < im.LOSS_CLASSES[1]:
            yield title, None
            continue
        fills = {key: colours[index] for key, index in zip(keys, im.classes(losses), strict=True)}
        scope = replace(project, buildings=[building] if building is not None else [],
                        subfields=fields, exclusions=[e for e in project.exclusions if e.building == key])
        yield title, figures.plan_svg(scope, results, module_colours=fills, legend=legend)


def report_blocks(ctx):
    data = ctx.get("sun_map")
    parts = [blocks.section(_("Sun map"), "sun")]
    rows = list(sheets(ctx.project, ctx.get("results") or {}, data["arrays"], data["scale"])) if data else []
    if not rows:
        return parts + [blocks.para(_("The sun map is missing or out of date. Update it in the design view to include it."))]
    parts.append(blocks.para(_("Annual irradiation loss from nearby obstacles, on the plane of the modules. "
                               "The typical weather year and the shading model are those of the energy yield, "
                               "with solar positions sampled every 4° in elevation and 5° in azimuth. "
                               "The baseline is the irradiation after row shading.")))
    for n, (title, svg) in enumerate(rows, 1):
        if svg is None:
            parts.append(blocks.para(_("{name}: all modules are in the first loss class (below 2 %).").format(name=title)))
        else:
            image = ctx.image(f"sun-map-{n}.svg", lambda svg=svg: svg)
            parts.append(blocks.figure(image, ctx.caption(
                _("{name}: annual irradiation loss from nearby obstacles (%).").format(name=title))))
    return parts
