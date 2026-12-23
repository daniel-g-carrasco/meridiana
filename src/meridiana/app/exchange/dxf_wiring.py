"""Electrical symbols for model space. All sizes are in metres until Writer converts them.

The neutral parts keep the contrast of the drawing. The accents inherit the INSERT's
colour through layer 0 and ByBlock, so a change of layer colour follows the whole run.
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass, field

from meridiana.app.report.look import STYLE
from meridiana.core.energy import optimizers
from meridiana.core.geometry import string_paths
from meridiana.i18n import _

INK, RULE, PANEL, ACCENT = (int(STYLE[k][1:], 16) for k in ("ink", "rule", "tint", "accent"))
WHITE = 0xFFFFFF
OPTIMIZER, TERMINAL = "FV_OTTIMIZZATORE", "MORSETTO"
LABEL_LAYER = "FV-STRINGHE-NOMI"
TAG_PREFIX = "FV_SIGLA_"
POLES = ("FV_POSITIVO", "FV_NEGATIVO")
BY_BLOCK = {"layer": "0", "color": 0}


def code(layer):
    return layer.removeprefix("FV-")


def connected(string, unit):
    """Use the same physical input limits in the schedules and in the diagram."""
    return unit is not None and 1 <= string.mppt <= unit.inputs


def loss_note(string):
    if not string.modules:
        return _("no module left in it")
    if string.lost:
        return _("{n} of its modules are no longer laid").format(n=len(string.lost))
    return ""


def _fill(block, corners, colour=None):
    hatch = block.add_hatch(color=0, dxfattribs=BY_BLOCK)
    if colour is not None:
        hatch.dxf.true_color = colour
    hatch.paths.add_polyline_path(corners, is_closed=True)


def _attributes(block, tags, width, height):
    from ezdxf import const
    for i, tag in enumerate(tags, 1):
        block.add_attdef(tag, insert=(-width / 2, height * (.5 - i / 8)), height=height / 10,
                         dxfattribs={**BY_BLOCK, "flags": const.ATTRIB_INVISIBLE, "style": "MERIDIANA"})


def insert(writer, name, centre, layer, rotation=0., sx=1., sy=1., values=None):
    ref = writer.msp.add_blockref(name, writer.frame(*centre), dxfattribs={
        "layer": layer, "rotation": writer.frame.degrees(rotation), "xscale": sx, "yscale": sy})
    if values:
        ref.add_auto_attribs(values)
        for attrib in ref.attribs:
            attrib.dxf.layer = layer
    writer.count(layer)
    return ref


@dataclass
class Panel:
    name: str
    width: float
    height: float
    rotations: dict[float, str] = field(default_factory=dict)
    base_angle: float = 0.

    def projection(self, doc, angle):
        """Keep the first projection on the named block, including on an oblique roof.
        A further basis angle needs a variant: flattening nested INSERTs in a reader
        can lose the inner rotation when the outer one has unequal scales."""
        key = round(angle, 9)
        if key in self.rotations:
            return self.rotations[key]
        base = doc.blocks[self.name]
        delta = angle - self.base_angle
        if not self.rotations:
            self.base_angle = angle
            target = base
        else:
            target = doc.blocks.new_anonymous_block()
            target.block.dxf.description = self.name
            for entity in base:
                target.add_entity(entity.copy())
        if delta:
            for entity in target:
                if entity.dxftype() != "ATTDEF":
                    entity.rotate_z(delta)
        self.rotations[key] = target.name
        return target.name


def panel_block(writer, maker, model, mod, tags):
    """One physical type, even if a second record gives the same product a different size."""
    stem = "FV_MODULO_" + re.sub(r"[^\w-]+", "_", f"{maker}_{model}").strip("_")[:150]
    name = stem
    suffix = 1
    while name in writer.doc.blocks:
        suffix += 1
        name = f"{stem}_{suffix}"
    block = writer.doc.blocks.new(name)
    x, y = writer.u(mod.width) / 2, writer.u(mod.length) / 2
    corners = [(-x, -y), (x, -y), (x, y), (-x, y)]
    _fill(block, corners, PANEL)
    grid = {"layer": "0", "true_color": RULE, "lineweight": 9}
    for sign in (-1, 1):
        u, v = sign * x / 3, sign * y / 2
        block.add_line((u, -.9*y), (u, .9*y), dxfattribs=grid)
        block.add_line((-.91*x, v), (.91*x, v), dxfattribs=grid)
    block.add_lwpolyline(corners, close=True, dxfattribs={"layer": "0", "true_color": ACCENT, "lineweight": 18})
    for v in (-.92*y, .92*y):
        block.add_line((-.91*x, v), (.91*x, v), dxfattribs={**BY_BLOCK, "lineweight": 25})
    _attributes(block, tags, 2*x, 2*y)
    return Panel(name, mod.width, mod.length)


def place_panel(writer, panel, module, layer, values):
    """Map the block's two sides to the actual footprint. Recover the long side
    before foreshortening, including a landscape module or a turned row."""
    from meridiana.core.energy.nearshade import module_corners
    a, b, _, d = module_corners(module)
    u, v = complex(*(b - a)[:2]), complex(*(d - a)[:2])
    if math.dist(a, b) > math.dist(a, d):
        u, v = v, -u
    if (u.conjugate() * v).imag < 0:
        v = -v
    u, v = u / panel.width, v / panel.height
    phi = 0.
    dot = (u.conjugate() * v).real
    if abs(dot) > 1e-9 * abs(u) * abs(v):
        # A DXF INSERT has orthogonal axes. Diagonalise the 2x2 Gram matrix:
        # rotate the local basis until the projected axes are perpendicular,
        # then undo that rotation in the block geometry.
        phi = .5 * math.atan2(2 * dot, abs(u)**2 - abs(v)**2)
        c, s = math.cos(phi), math.sin(phi)
        u, v = u*c + v*s, v*c - u*s
    name = panel.projection(writer.doc, -phi)
    angle = math.degrees(math.atan2(u.imag, u.real))
    return insert(writer, name, module.centre, layer, angle, abs(u), abs(v), values)


def _round_symbol(doc, name):
    block = doc.blocks.new(name)
    fill = block.add_hatch(color=0, dxfattribs={**BY_BLOCK, "true_color": WHITE})
    fill.paths.add_edge_path().add_arc((0, 0), 1., 0., 360.)
    line = {"layer": "0", "true_color": INK, "lineweight": 25 if name == TERMINAL else 18}
    block.add_circle((0, 0), 1., dxfattribs=line)
    if name in POLES:
        block.add_line((-.6, 0), (.6, 0), dxfattribs=line)
        if name == POLES[0]:
            block.add_line((0, -.6), (0, .6), dxfattribs=line)


def round_mark(writer, name, at, layer, radius):
    if name not in writer.doc.blocks:
        _round_symbol(writer.doc, name)
    size = writer.u(radius)
    return insert(writer, name, at, layer, -writer.frame.degrees(0), size, size)


def _optimizer_block(doc):
    block = doc.blocks.new(OPTIMIZER)
    corners = [(-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5)]
    _fill(block, corners, WHITE)
    _fill(block, [(-.38, -.28), (-.38, .38), (.28, .38)])
    ink = {"layer": "0", "true_color": INK}
    block.add_lwpolyline(corners, close=True, dxfattribs={**ink, "lineweight": 30})
    block.add_line(corners[0], corners[2], dxfattribs={**ink, "lineweight": 25})
    _attributes(block, ("MODELLO", "STRINGA"), 1., 1.)


def devices(string, unit, order, router, laid):
    """Physical groups, their symbols and whether the cable links the optimizers."""
    if unit is None:
        return [], False
    choice = unit.choice if unit.optimized else getattr(unit, "mlpe", None)
    if not choice or (not unit.optimized and choice.family.function != "optimizer"):
        return [], False
    partial = not unit.optimized and string.optimized is not None
    if partial:
        only = set(string.optimized)
        groups = [[i] for i in order if f"{laid[i][0].id}/{laid[i][2].key}" in only]
    else:
        try:
            groups = optimizers.module_groups(order, choice.per, string.optimizer_group_sizes or None)
        except ValueError:
            groups = optimizers.module_groups(order, choice.per)
    placed = string_paths.optimizer_units(router.quads, groups)
    model = getattr(choice.optimizer, "name", "") or ""
    return [(g, pos, model) for g, pos in zip(groups, placed, strict=True)], not partial


def optimizer(writer, layer, label, device):
    if OPTIMIZER not in writer.doc.blocks:
        _optimizer_block(writer.doc)
    _, (x, y, ux, uy, side), model = device
    size = writer.u(side)
    return insert(writer, OPTIMIZER, (x, y), layer, math.degrees(math.atan2(uy, ux)) - 90, size, size,
                  {"MODELLO": model, "STRINGA": label})


def _wire(writer, layer, legs):
    """Keep contiguous runs together, with an independent dashed stroke over each jump."""
    def stroke(points, dashed=False):
        if len(points) > 1:
            style = {"linetype": "DASHED", "ltscale": .02} if dashed else {}
            writer.ring(points, layer, closed=False, attribs={**style, "lineweight": 50, "true_color": ACCENT})
            writer.ring(points, layer, closed=False, attribs={**style, "lineweight": 25})

    run = []
    for path, jump in legs:
        if jump:
            stroke(run)
            run = []
            stroke(path, True)
        else:
            run.extend(path[1:] if run else path)
    stroke(run)


def circuit(writer, layer, router, order, devices, linked):
    """One terminal per connected panel. Paired leads bend away from the trunk."""
    import numpy as np

    terminals = {i: router.centres[i] for i in order}
    if linked:
        points = [pos[:2] for _, pos, _ in devices]
        jumps = router.blocked([(a[0][-1], b[0][0]) for a, b in zip(devices, devices[1:], strict=False)])
        _wire(writer, layer, [(points[i:i+2], jump) for i, jump in enumerate(jumps)])
    else:
        points = [terminals[i] for i in order]
        _wire(writer, layer, router.legs(order))
    for group, (x, y, _ux, _uy, side), _name in devices:
        centre = np.array([x, y])
        for i in group:
            start = terminals[i]
            lead = [start, centre]
            if len(group) == 2:
                delta = start - centre
                half = math.hypot(*delta)
                if half:
                    along = delta / half
                    normal = np.array([-along[1], along[0]])
                    if i == group[1]:
                        normal = -normal
                    offset = normal * min(side * 1.08, .28 * router.sides[i] + .1)
                    terminals[i] = start + offset
                    pin = centre + along * (side * .28)
                    lead = [terminals[i], pin + offset, pin]
            writer.ring(lead, layer, closed=False, attribs={"lineweight": 18, "true_color": ACCENT})
    _ends(writer, layer, points, router, order, terminals)
    for i, at in terminals.items():
        round_mark(writer, TERMINAL, at, layer, min(.1, router.sides[i] * .1))


def _ends(writer, layer, points, router, order, terminals):
    """Polarity symbols, offset from the terminals even for a single module."""
    import numpy as np

    for k, name in enumerate(POLES):
        i = order[-k]
        origin = np.asarray(points[-k])
        delta = (np.asarray(points[1 if not k else -2]) - origin) if len(points) > 1 else np.array([1., 0.])
        axis = delta / math.hypot(*delta) if delta.any() else np.array([1., 0.])
        normal = np.array([-axis[1], axis[0]])
        if normal[1] < 0:
            normal = -normal
        if normal @ (terminals[i] - origin) > 0:
            normal = -normal
        if len(points) == 1 and k:
            axis = -axis
        size = min(1., router.sides[i])
        optimized = math.dist(origin, router.centres[i]) > 1e-6
        bend = origin + normal * (.43 * size)
        end = bend - axis * ((.44 if optimized else .28) * size)
        writer.ring([origin, bend, end], layer, closed=False, attribs={"true_color": INK, "lineweight": 25})
        round_mark(writer, name, end, layer, .19 * size)


def label(writer, layer, text, router, i, occupied):
    """Try the clear strip next to the first module. For dense roofs keep a
    compact identifier inside the first panel instead of covering a neighbour."""
    import numpy as np
    from shapely.geometry import Polygon

    from ezdxf.enums import TextEntityAlignment

    tag = code(layer)
    q = router.quads[i]
    u, v = q[1] - q[0], q[3] - q[0]
    if math.hypot(*u) > math.hypot(*v):
        u, v = v, -u
    width = math.hypot(*u)
    if not width:
        return
    # The insert belongs to the circuit. Its contents can also be frozen in
    # a single viewport, to prevent partial lettering in a close-up.
    block = writer.doc.blocks.new(TAG_PREFIX + tag)
    origin = writer.frame(*router.centres[i])
    writer.msp.add_blockref(block.name, origin, dxfattribs={"layer": layer})
    writer.count(layer)

    def local(point):
        return tuple(v - o for v, o in zip(writer.frame(*point), origin, strict=True))

    def words(value, point, size, inside=False):
        attrs = {"layer": LABEL_LAYER, "color": 0, "style": "MERIDIANA"}
        if not inside:
            attrs["true_color"] = INK
        item = block.add_text(value, height=writer.u(size), rotation=angle, dxfattribs=attrs)
        align = TextEntityAlignment.MIDDLE_CENTER if inside else TextEntityAlignment.MIDDLE_LEFT
        item.set_placement(local(point), align=align)

    axis = u / width
    angle = writer.frame.degrees(math.degrees(math.atan2(axis[1], axis[0]))) % 360
    if 90 < angle <= 270:
        axis = -axis
        angle -= 180
    normal = np.array([-axis[1], axis[0]])

    def box(c, w, h):
        a, b = axis * w / 2, normal * h / 2
        return [c-a-b, c+a-b, c+a+b, c-a+b]

    height = min(writer.paper(3.5) / writer.frame.scale, .37 * width)
    first = len(tag) * 1.05 + 1.4
    length = first + len(text) * .93 + .65
    for side in (-1, 1):
        edge = router.centres[i] + side * v / 2
        out = normal if normal @ (side * v) > 0 else -normal
        centre = edge + out * height + axis * (length * height - width) / 2
        area = Polygon(box(centre, length * height, 1.7 * height))
        if not len(router.outer_tree.query(area, predicate="intersects")) and not any(
                area.intersects(other) for other in occupied):
            occupied.append(area)
            left = centre - axis * (length * height / 2)
            chip = box(left + axis * (.3 * height), .4 * height, height)
            block.add_solid([local(p) for p in (chip[0], chip[1], chip[3], chip[2])],
                            dxfattribs={"layer": LABEL_LAYER, "color": 0})
            words(tag, left + axis * (.9 * height), height)
            words(text, left + axis * (first * height), height * .85)
            return
    height = min(height, .83 * width / max(1, len(text)), .12 * math.hypot(*v))
    words(text, router.centres[i] - .36 * v, height, inside=True)
