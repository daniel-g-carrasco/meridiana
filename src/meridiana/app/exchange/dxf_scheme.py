"""Functional string diagrams for the sector sheets, in paper mm. The first module is positive."""

from __future__ import annotations

from meridiana.core.energy import plant
from meridiana.i18n import _

from . import dxf_paper as ink
from . import dxf_wiring as wiring

PANEL = "MD_SCHEMA_MODULO"
MIN_STEP = 8.5  # allow for a module, the gap to its neighbour and a paired lead


def _panel(doc):
    """The conventional front elevation, independent of the projected footprint on the roof."""
    if PANEL in doc.blocks:
        return
    block = doc.blocks.new(PANEL)
    corners = [(-.5, -.72), (.5, -.72), (.5, .72), (-.5, .72)]
    block.add_solid([corners[i] for i in (0, 1, 3, 2)], dxfattribs={"true_color": wiring.WHITE})
    ink.path(block, corners, "0", weight=20, closed=True, role="accent")
    ink.path(block, [(-.36, 0), (.36, 0)], "0", weight=15, role="faint")


def _mark(sheet, layer, name, x, y, size):
    sheet.add_blockref(name, (x, y), dxfattribs={"layer": layer, "xscale": size, "yscale": size, "zscale": size})


def _text(sheet, layer, x, y, value, *, size=3.5, width=None, align="MIDDLE_CENTER"):
    text = ink.label(sheet, (x, y), value, size, ink.CODE, align, width, layer)
    text.dxf.true_color = wiring.INK


def _wire(sheet, layer, points):
    # The same dark edge and ByLayer core as the conductor in model space.
    ink.path(sheet, points, layer, weight=50, role="accent")
    ink.path(sheet, points, layer, weight=25)


def _visible(groups, capacity):
    """Keep both ends of a long string. A gap takes two module places, never part of a pair."""
    if sum(n for n, _device in groups) <= capacity:
        return groups
    ends = []
    for order in (groups, reversed(groups)):
        part = []
        left = (capacity - 2) // 2
        for group in order:
            if group[0] > left:
                break
            left -= group[0]
            part.append(group)
        ends.append(part)
    return [*ends[0], (2, None), *reversed(ends[1])]


def _feed(sheet, layer, x, y, n, step, size):
    """One or two distinct leads to a series optimizer, in the same order as in the model."""
    for i in range(n):
        side = i - (n - 1) / 2
        centre, pin = x + side * step * .86, x + side * size * .5
        bends = [(centre, y + 7*size), (pin, y + 7*size)] if side else []
        ink.path(sheet, [(centre, y + 10*size), *bends, (pin, y + 3*size)], layer, weight=20, role="accent")
        _mark(sheet, layer, PANEL, centre, y + 14.5*size, 6.4*size)
    _mark(sheet, layer, wiring.OPTIMIZER, x, y, 7*size)


def _circuit(sheet, layer, groups, linked, start, end, mid, pitch, connected):
    """Run from the upper (+) terminal on the right back to the lower (-) terminal.
    With no assigned input show open ends, with no route to a fictitious inverter.
    """
    size = min(1., pitch / 41)
    raised = linked or any(device for _n, device in groups)
    y = mid + (-1.5 if raised else 4) * size
    low = y - 11 * size
    space = end - start - 24
    shown = _visible(groups, int(space / MIN_STEP))
    slots = sum(n for n, _device in shown)
    step = min(18., space / slots)
    at = (start + end + step * slots) / 2
    # Draw the wire first. The opaque symbols mask it exactly at their contacts.
    gap = next((sum(n for n, _d in shown[:i]) for i, (_n, device) in enumerate(shown) if device is None), None)
    path = [(end, y)]
    if gap is not None:
        centre = at - (gap + 1) * step
        _wire(sheet, layer, [*path, (centre + 6, y)])
        _text(sheet, layer, centre, y + 1.5, "...", size=5.2)
        path = [(centre - 6, y)]
    path.append((start, y))
    if connected:
        path.extend([(start, low), (end, low)])
    _wire(sheet, layer, path)
    for n, device in shown:
        x = at - n * step / 2
        at -= n * step
        if device is None:
            continue
        if linked:
            _feed(sheet, layer, x, y, n, step, size)
        else:
            width = min(7.5*size, step*.72)
            _mark(sheet, layer, PANEL, x, y, width)
            if device:  # selective optimizers: the series path still runs through the modules
                ink.path(sheet, [(x, y + .72*width), (x, y + 10*size)], layer, weight=20, role="accent")
                _mark(sheet, layer, wiring.OPTIMIZER, x, y + 12*size, 7*size)
    ends = [(end, y, 1), (end, low, 1) if connected else (start, y, -1)]
    for pole, (x, v, side) in zip(wiring.POLES, ends, strict=True):
        _mark(sheet, layer, wiring.TERMINAL, x, v, max(.9, 1.45*size))
        _mark(sheet, layer, pole, x + side * 6, v, max(1.65, 2.45*size))


def draw(writer, sheet, keys, rect):
    """Ordered labels of one sector. Titles and page breaks belong to the sheet composer."""
    if not keys or "strings" not in writer.parts:
        return
    laid = writer._laid()
    runs = {s.label: (s, order, layer) for s, order, layer in writer._runs}
    units = {u.number: u for u in getattr(writer.plant, "units", ())}
    rows = []
    for key in keys:
        if key not in runs:
            continue
        s, order, layer = runs[key]
        unit = units.get(s.inverter)
        devices, linked = wiring.devices(s, unit, order, writer._router, laid)
        if linked:
            groups = [(len(group), True) for group, _pos, _name in devices]
        else:
            partial = {i for group, _pos, _name in devices for i in group}
            groups = [(1, i in partial) for i in order]
        rows.append((s, layer, unit, groups, linked, len(order), len(devices)))
    if not rows:
        return

    _panel(sheet.doc)
    inputs = "inverters" in writer.parts
    optimized = any(row[-1] for row in rows)
    left, bottom, width, height = rect
    x, right, top = left + 2, left + width - 2, bottom + height - 2
    start = x + (99 if optimized else 72)
    bank = right - 83
    pitch = min(54., (height - 20) / len(rows))
    _text(sheet, ink.TEXT, x, top - 4, _("String"), align="MIDDLE_LEFT", width=33)
    _text(sheet, ink.TEXT, x + 49, top - 4, _("Modules"), width=29)
    if optimized:
        _text(sheet, ink.TEXT, x + 78, top - 4, _("Optim."), width=25)
    if inputs:
        _text(sheet, ink.TEXT, (bank + right)/2, top - 4, _("Inverters and their inputs"), width=80)
    ink.path(sheet, [(x, top - 11), (right, top - 11)], weight=18, role="faint")

    for i, (s, layer, unit, groups, linked, count, devices) in enumerate(rows):
        y = top - 15 - (i + .5) * pitch
        _text(sheet, layer, x, y + (3.4 if inputs else 0), wiring.code(layer),
              size=4.2, width=32, align="MIDDLE_LEFT")
        if inputs:
            _text(sheet, layer, x, y - 3.6, s.label, width=33, align="MIDDLE_LEFT")
        _text(sheet, layer, x + 49, y, count, size=3.7)
        if optimized:
            _text(sheet, layer, x + 78, y, devices or "-", size=3.7)
        connected = inputs and wiring.connected(s, unit)
        end = right - 10
        if connected:
            end = bank + 8
            half = pitch / 2 - .8
            ink.path(sheet, [(bank, y + half), (right, y + half), (right, y - half), (bank, y - half)],
                     layer, weight=20, closed=True, role="accent")
            _text(sheet, layer, bank + 50, y + 3.5, plant.unit_label(unit), width=60)
            _text(sheet, layer, bank + 50, y - 3.5, plant.input_name(unit, s.mppt), size=3.7, width=60)
        elif inputs:
            end = bank - 11
            _text(sheet, layer, (bank + right)/2, y, _("Not connected"), width=80)
        _circuit(sheet, layer, groups, linked, start, end, y, pitch, connected)
