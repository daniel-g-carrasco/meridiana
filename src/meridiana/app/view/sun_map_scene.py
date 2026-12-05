"""Recolour the native instance table from the shared map's module arrays."""

from meridiana.app.scene_job import instance_file
from meridiana.app.work.job import Kind
from meridiana.core.energy import irradiance_map as im
from meridiana.i18n import N_

KIND = Kind("sun_map_scene", N_("Sun map"), "meridiana.app.view.sun_map_scene:run",
            where="thread", in_bar=False)


def run(request, ctx):
    values = {}
    quantity, edges, colours = request["quantity"], request["edges"], request["colours"]
    for array in request["arrays"]:
        ctx.checkpoint()
        classes = im.classes(array[quantity], edges=edges)
        values.update({(array["subfield"], key): colours[index]
                       for key, index in zip(array["keys"], classes, strict=True) if index < len(colours)})
    table = request["table"].copy()
    matched = 0
    for i, (field, key) in enumerate(request["keys"]):
        if i % 1024 == 0:
            ctx.checkpoint()
        colour = values.get((field, str(key)))
        if colour is not None:
            table[i, 12:15] = colour
            matched += 1
    ctx.checkpoint()
    return str(instance_file(request["folder"], table)) if matched else ""
