"""R810. Paper-space schedules in mm. One measured grid for both the plan and overflow sheets.

The drawing is complete when Tables is built. Read the actual string layers and optimizer
references, not a second routing or an estimate of how many devices fit a string. Every
table is a reusable block with independent, editable attributes on each insertion.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from functools import lru_cache

from meridiana.app.report import look
from meridiana.core.energy import plant
from meridiana.i18n import N_, _, number, unit_label

from .dxf_pages import SIDEBAR, SUPPLEMENT
from .dxf_wiring import OPTIMIZER as OPT, TERMINAL, code, connected, loss_note

SIDE = SIDEBAR[2:]
MORE = SUPPLEMENT[2:]
GAP = 12
INSET = 1
TITLE, HEAD, BODY, SMALL = 5.7, 4.8, 3.7, 3.5
PITCH = 7.5
ROW, SYMBOL_ROW = 10.5, 14
TABLE = "TAV-TABELLE"
KEY = "TAV-LEGENDA"
STYLES = {"strong": "MD-Registro-Titolo", "table_strong": "MD-Registro-Testata", "table": "MD-Registro"}
INK, ACCENT, MUTED, WASH = (int(look.STYLE[key][1:], 16) for key in ("ink", "accent", "txt2", "head_fill"))


@lru_cache(maxsize=3)
def _advances(face):
    """Measure cap heights as DXF does. Leave room also for ezdxf's local substitute."""
    from ezdxf.fonts import fonts
    from fontTools.ttLib import TTFont
    from meridiana.app.report import engine, editable

    name = editable.FONT_FILES[face][1]
    folder = engine.font_folder()
    fallback = fonts.make_font(name, 1)
    widths = {}
    if folder and (path := folder / "ibm-plex" / name).is_file():
        with TTFont(path) as font:
            cap = font["OS/2"].sCapHeight
            metrics = font["hmtx"].metrics
            widths = {chr(i): metrics[g][0] / cap for i, g in font.getBestCmap().items()}

    @lru_cache(maxsize=2048)
    def advance(char):
        return max(widths.get(char, 1.5), fallback.text_width(char))

    return advance


def _lines(value, space, face, size):
    """Break at spaces if possible, otherwise between characters. Never clip a model code."""
    advance = _advances(face)
    text = " ".join(str(value).split())
    start = 0
    while start < len(text):
        end = start
        remaining = space / size
        while end < len(text) and remaining >= advance(text[end]):
            remaining -= advance(text[end])
            end += 1
        if end < len(text):
            split = text.rfind(" ", start, end + 1)
            if split > start:
                end = split
        end = max(start + 1, end)
        yield text[start:end]
        start = end + int(text[end:end + 1] == " ")


@dataclass(frozen=True)
class _Row:
    values: tuple
    chip: str = ""
    symbol: str = ""
    strong: bool = False
    group: bool = False
    height: float = ROW


@dataclass(frozen=True)
class _Grid:
    title: str | tuple
    widths: tuple
    rows: list
    headers: tuple = ()
    layer: str = TABLE

    def fit(self, width):
        widths = tuple(w * width / sum(self.widths) for w in self.widths)
        rows = []
        for row in self.rows:
            cells = []
            for j, (value, w) in enumerate(zip(row.values, widths, strict=True)):
                face = "table_strong" if row.strong or (row.chip and not j) else "table"
                cells.append(tuple(_lines(value, w - (9 if not j and row.chip else 5), face, BODY)))
            count = max(1, max(map(len, cells)))
            # Even a single unbroken identifier longer than a sheet can continue.
            for start in range(0, count, 32):
                part = tuple(c[start:start + 32] for c in cells)
                rows.append(replace(row, values=part, height=row.height + PITCH * (min(32, count - start) - 1)))
        headers = tuple(tuple(_lines(t, w - 3, "table_strong", SMALL))
                        for t, w in zip(self.headers, widths, strict=False))
        title = tuple(_lines(self.title, width - 3, "strong", HEAD))
        return replace(self, title=title, widths=widths, rows=rows, headers=headers)

    @property
    def head(self):
        return 14 + (max(map(len, self.headers)) - 1) * PITCH if self.headers else 0

    @property
    def title_height(self):
        return 7 + 10 * len(self.title) if self.title else 0

    @property
    def height(self):
        return self.title_height + self.head + sum(row.height for row in self.rows) + 6


def _pages(grids):
    """Flow down, then across. Repeat the title and column headings after each break."""
    width = (MORE[0] - GAP) / 2 - 2 * INSET
    space = MORE[1] - 2 * INSET
    columns = [[]]
    left = space
    for grid in grids:
        fitted = grid.fit(width)
        base = replace(fitted, rows=[])
        current = None
        for i, row in enumerate(fitted.rows):
            # Keep the register total with at least the last string.
            needed = row.height + (base.height if current is None else 0)
            if i == len(fitted.rows) - 2 and fitted.rows[-1].strong:
                needed += fitted.rows[-1].height
            if needed > left:
                columns.append([])
                left, current = space, None
            if current is None:
                current = replace(base, rows=[])
                columns[-1].append(current)
                left -= base.height
            current.rows.append(row)
            left -= row.height
    return [columns[i:i + 2] for i in range(0, len(columns), 2)] if grids else []


def _modules(writer):
    counts = Counter()
    powers = {}
    for sf in writer.p.subfields:
        result = writer.results.get(sf.id)
        if result is None or not len(result.modules):
            continue
        spec = writer.p.module_of(sf)
        powers[sf.id] = spec.power_kw
        data = writer.p.modules.get(sf.module) or {}
        name = f"{data.get('manufacturer', '')} {data.get('model', sf.module)}".strip()
        counts[name, spec.power_kw, spec.length, spec.width] += len(result.modules)
    return counts, powers


def _devices(writer):
    by_string, models = Counter(), Counter()
    for ref in writer.msp.query(f'INSERT[name=="{OPT}"]'):
        by_string[ref.get_attrib_text("STRINGA", "")] += 1
        models[ref.get_attrib_text("MODELLO", "") or _("Power optimizer")] += 1
    return by_string, models


def _inverters(units, strings):
    used = defaultdict(set)
    by_number = {u.number: u for u in units}
    for s in strings:
        if connected(s, by_number.get(s.inverter)):
            used[s.inverter].add(s.mppt)
    groups = defaultdict(list)
    for u in units:
        model = f"{getattr(u.spec, 'manufacturer', '')} {getattr(u.spec, 'model', '')}".strip()
        label = " · ".join(dict.fromkeys(filter(None, (u.name, model))))
        values = (label, u.inputs)
        if strings:
            free = ", ".join(str(i) for i in range(1, u.inputs + 1) if i not in used[u.number])
            values += (free or "-",)
        groups[values].append(str(u.number))
    rows = [_Row((", ".join(ids), *values)) for values, ids in groups.items()]
    return _Grid(_("Inverters and their inputs"), (33, 91, 28, 28) if strings else (33, 114, 33), rows,
                 (_("Inverter"), _("Model"), _("Inputs")) + ((_("free"),) if strings else ()))


def _register(strings, units, powers, devices, layers):
    by_number = {u.number: u for u in units}
    fixed = any(u.optimized for u in units)
    headers, widths = ["CAD", _("String")], [23, 31]
    if units:
        headers.extend([_("Inverter"), _("Input") if fixed else _("MPPT")])
        # A disconnected input needs room for a word instead of a short MPPT number.
        port_width = 43 if any(not connected(s, by_number.get(s.inverter)) for s in strings) else 25
        widths.extend([24, port_width])
    headers.append(_("Modules"))
    widths.append(23)
    if devices:
        headers.append(_("Optim."))
        widths.append(23)
    headers.append(unit_label("P (kWp)"))
    widths.append(31)
    rows = []
    total, count = 0.0, 0
    previous = None
    for s in strings:
        power = sum(powers.get(sf, 0) for sf, _key, _centre in s.modules)
        total += power
        count += len(s.modules)
        values = [code(layers.get(s.label, "")), s.label]
        if units:
            unit = by_number.get(s.inverter)
            if connected(s, unit):
                values.extend([s.inverter, plant.input_name(unit, s.mppt) if unit.optimized else s.mppt])
            else:
                values.extend(["-", _("Not connected")])
        note = loss_note(s)
        values.append(f"{len(s.modules)} ({note})" if note else len(s.modules))
        if devices:
            values.append(devices[s.label] or "-")
        values.append(number(power, 2))
        rows.append(_Row(tuple(values), chip=s.label if s.modules else "", group=bool(units and rows and previous != s.inverter)))
        previous = s.inverter
    totals = ["", _("Total")] + (["", ""] if units else []) + [count]
    if devices:
        totals.append(sum(devices.values()))
    totals.append(number(total, 2))
    rows.append(_Row(tuple(totals), strong=True, group=True, height=14))
    return _Grid(_("String register"), tuple(widths), rows, tuple(headers))


def _content(writer):
    """Small persistent summary, full schedules, legend of what is actually on the plan."""
    sheet = "sheet" in writer.parts
    strings = getattr(writer.plant, "strings", ()) if "strings" in writer.parts else ()
    units = getattr(writer.plant, "units", ()) if "inverters" in writer.parts else ()
    modules, powers = _modules(writer) if "modules" in writer.parts or strings else ({}, {})
    devices, models = _devices(writer) if strings else ({}, {})
    summary, details, grids, symbols = [], [], [], []
    if sheet:
        details.append(_Row((_("Project"), writer.p.name)))
        if writer.p.job_id:
            details.append(_Row((_("Job"), writer.p.job_id)))
        details.append(_Row((_("Coordinates"), f"{writer.frame.label} ({writer.frame.unit})")))
    if "modules" in writer.parts and modules:
        peak = sum(key[1] * n for key, n in modules.items())
        summary.append(_Row((_("Modules"), sum(modules.values()))))
        summary.append(_Row((_("Power"), f"{number(peak, 2)} {unit_label('kWp')}"), strong=True))
        rows = [_Row((name, number(kw * 1000, 0), f"{number(length * 1000, 0)} × {number(width * 1000, 0)}", n))
                for (name, kw, length, width), n in modules.items()]
        if len(rows) == 1:
            name, watts, size, _count = rows[0].values
            details.extend([_Row((_("Module"), f"{name} · {watts} W")), _Row((_("Dimensions (mm)"), size))])
        else:
            grids.append(_Grid(_("PV modules"), (70, 25, 55, 30), rows,
                               (_("Model"), "W", _("Dimensions (mm)"), _("Quantity"))))
    if units:
        summary.append(_Row((_("Inverters"), len(units))))
        inverters = _inverters(units, strings)
        if len(inverters.rows) == 1 and strings and inverters.rows[0].values[-1] == "-":
            ids, label, inputs, _free = inverters.rows[0].values
            details.append(_Row((f"{_('Inverter')} {ids}", f"{label} · {_('Inputs')} {inputs}")))
        else:
            grids.append(inverters)
        if sheet and "strings" not in writer.parts:
            rows = [_Row((unit.number, port, words), group=i == 0)
                    for unit, entries in writer.assignments() for i, (port, words) in enumerate(entries)]
            grids.append(_Grid(_("Inputs"), (30, 43, 107), rows, (_("Inverter"), _("Input"), _("Strings"))))
    if strings:
        summary.append(_Row((_("Strings"), len(strings))))
        if models:
            summary.append(_Row((_("Optimizers"), sum(models.values()))))
            if len(models) == 1:
                details.append(_Row((_("Optimizer model"), next(iter(models)))))
            else:
                grids.append(_Grid(_("Power optimizers"), (136, 44), [_Row(item) for item in models.items()],
                                   (_("Model"), _("Quantity"))))
            symbols.append(_Row(("", _("Power optimizer")), symbol=OPT, height=SYMBOL_ROW))
        grids.append(_register(strings, units, powers, devices, writer.string_layers))
        symbols.append(_Row(("", _("Strings")), symbol="wire", height=SYMBOL_ROW))
        if TERMINAL in writer.doc.blocks:
            symbols.append(_Row(("", _("Module terminal")), symbol=TERMINAL, height=SYMBOL_ROW))
    for part, layer, title in (("modules", "FV-MODULI", N_("PV modules")),
                               ("buildings", "FV-EDIFICI", N_("Building outlines")),
                               ("obstacles", "FV-OSTACOLI", N_("Obstacles"))):
        if part in writer.parts and (modules if part == "modules" else writer.counts.get(layer)):
            symbols.append(_Row(("", _(title)), symbol=layer, height=SYMBOL_ROW))
    key = [_Grid(_("Legend"), (34, 146), symbols, layer=KEY)] if sheet and symbols else []
    return _Grid(_("Summary"), (56, 124), summary), details, grids, key


def _fill(block, corners, color, layer="0"):
    hatch = block.add_hatch(dxfattribs={"layer": layer})
    hatch.set_solid_fill(color=256)
    if layer == "0":
        hatch.dxf.true_color = color
    hatch.paths.add_polyline_path(corners, is_closed=True)


def _line(block, a, b, weight=15, color=MUTED):
    block.add_line(a, b, dxfattribs={"lineweight": weight, "true_color": color})


def _symbol(block, name, x, y):
    if name in (OPT, TERMINAL):
        from ezdxf import bbox
        shape = block.doc.blocks.get(name)
        box = bbox.extents(e for e in shape if e.dxftype() != "ATTDEF")
        scale = (8 if name == OPT else 4) / max(box.size.x, box.size.y)
        centre = box.center - shape.block.dxf.base_point
        block.add_blockref(name, (x - centre.x * scale, y - centre.y * scale), dxfattribs={
            "xscale": scale, "yscale": scale, "zscale": scale, "true_color": ACCENT})
    elif name == "wire":
        _line(block, (x - 11, y), (x + 11, y), 50, ACCENT)
        for dx in (-8, 8):
            block.add_circle((x + dx, y), 1.1, dxfattribs={"true_color": ACCENT, "lineweight": 25})
    else:
        style = block.doc.layers.get(name)
        attrs = {"lineweight": style.dxf.lineweight, "color": style.color}
        if style.rgb is not None:
            attrs["true_color"] = style.dxf.true_color
        if name == "FV-MODULI":
            block.add_lwpolyline([(x - 7, y - 4), (x + 7, y - 4), (x + 7, y + 4), (x - 7, y + 4)],
                                 close=True, dxfattribs=attrs)
        else:
            block.add_line((x - 11, y), (x + 11, y), dxfattribs=attrs)


class Tables:
    """Prepare once after the model. The caller owns the sheet number, frame, views and separators."""

    def __init__(self, writer, panels=(), zones=()):
        from meridiana.app.report.editable import FONT_FILES

        self.doc = writer.doc
        self.layers = getattr(writer, "string_layers", {})
        self._blocks = {}
        self.extra_pages = 0
        self._side = []
        if not {"sheet", "inverters"} & writer.parts:
            return
        self._fields = {}
        self._zones = defaultdict(set)
        if panels:
            self._fields = {sf.id: (writer.names.subfield(sf), writer.p.module_of(sf).power_kw)
                            for sf in writer.p.subfields}
            for i, zone in enumerate(zones, 1):
                for panel in zone.panels:
                    self._zones[panel.field].add(f"B{i:02d}")
        summary, details, grids, key = _content(writer)
        if panels and self._breakdown(panels).fit(320).height > 143:
            grids.append(self._breakdown(panels))
        if not summary.rows and not details:
            return
        for face, style in STYLES.items():
            if style not in self.doc.styles:
                self.doc.styles.add(style, font=FONT_FILES[face][1])
        for layer, description in ((TABLE, _("Summary")), (KEY, _("Legend"))):
            if layer not in self.doc.layers and (layer != KEY or key):
                self.doc.layers.add(layer, color=7, lineweight=18).description = description

        width = SIDE[0] - 2 * INSET
        self._title = tuple(_lines(_("Photovoltaic plant"), width - 3, "strong", TITLE))
        space = SIDE[1] - 2 * INSET - len(self._title) * 11 - 4

        def fit(items):
            result = [g.fit(width) for g in items if g.rows]
            return result if sum(g.height for g in result) <= space else []

        full = replace(summary, rows=details + summary.rows)
        self._side = fit([full, *grids, *key])
        if self._side:
            return

        # A long project name can itself require several sheets. Never discard it.
        for data, overflow in ((full, grids), (summary, [replace(summary, rows=details), *grids])):
            self._more = _pages([g for g in overflow if g.rows])
            self.extra_pages = len(self._more)
            note = _("See supplementary tables ({n})").format(n=self.extra_pages)
            self._side = fit([data, _Grid("", (1,), [_Row((note,), strong=True)]), *key])
            if self._side and self.extra_pages:
                return
        raise ValueError("DXF summary exceeds paper area")

    def _breakdown(self, panels, limit=None, sector=None):
        counts = Counter(p.field for p in panels)
        keys = list(counts)
        rows = []
        for field in keys[:limit]:
            name, power = self._fields[field]
            sectors = sector or ", ".join(sorted(self._zones[field])) or "-"
            rows.append(_Row((name, sectors, counts[field], number(power * counts[field], 2))))
        if limit is not None and len(keys) > limit:
            rest = keys[limit:]
            power = sum(self._fields[f][1] * counts[f] for f in rest)
            rows.append(_Row((_("Other"), "-", sum(counts[f] for f in rest), number(power, 2))))
        return _Grid(_("Modules and sub-fields"), (115, 95, 55, 55), rows,
                     (_("Sub-field"), _("Mounting sector"), _("Modules"), unit_label("P (kWp)")))

    def fields(self, sheet, panels, left, top, width, sector=None):
        # The complete breakdown also flows to the supplementary tables when it is long.
        grid = self._breakdown(panels, sector=sector).fit(width)
        if grid.height > 143:
            for limit in range(7, -1, -1):
                grid = self._breakdown(panels, limit, sector).fit(width)
                if grid.height <= 143:
                    break
        self._place(sheet, ("fields", sheet.name), TABLE, (left, top), self._draw, grid)

    def sidebar(self, layout, index, left, bottom, width, height):
        if not self._side:
            return
        x, y = left + width / 2, bottom + height - INSET
        self._place(layout, "Titolo", TABLE, (x, y), self._heading)
        self._column(layout, self._side, x, y - 11 * len(self._title) - 4, bottom)

    def continuation(self, layout, index, left, bottom, width, height):
        if not 1 <= index <= self.extra_pages:
            raise IndexError(index)
        step = (width + GAP) / 2
        for i, grids in enumerate(self._more[index - 1]):
            self._column(layout, grids, left + (step - GAP) / 2 + i * step, bottom + height - INSET, bottom)

    def _column(self, layout, grids, centre, y, bottom):
        for grid in grids:
            if y - grid.height < bottom:
                raise ValueError("DXF table exceeds paper area")
            self._place(layout, id(grid), grid.layer, (centre - sum(grid.widths) / 2, y), self._draw, grid)
            y -= grid.height

    def _place(self, layout, key, layer, point, draw, *args):
        if key not in self._blocks:
            block = self.doc.blocks.new(f"MD-Registro-{len(self._blocks) + 1:03}")
            values = {}
            draw(block, values, *args)
            self._blocks[key] = block.name, values
        name, values = self._blocks[key]
        layout.add_blockref(name, point, dxfattribs={"layer": layer}).add_auto_attribs(values)

    @staticmethod
    def _text(block, values, tag, lines, x, y, face, size, align="CENTER", pitch=PITCH):
        from ezdxf.enums import TextEntityAlignment
        baseline = y + (len(lines) - 1) * pitch / 2 - size / 2
        for i, text in enumerate(lines):
            field = f"{tag}_{i + 1}" if len(lines) > 1 else tag
            values[field] = text
            att = block.add_attdef(field, text=text, height=size,
                                   dxfattribs={"style": STYLES[face], "true_color": INK})
            att.set_placement((x, baseline - i * pitch), align=TextEntityAlignment[align])

    def _heading(self, block, values):
        self._text(block, values, "TITLE", self._title, -SIDE[0] / 2 + INSET + 1,
                   -len(self._title) * 5.5, "strong", TITLE, "LEFT", 11)

    def _chip(self, block, label, y):
        layer = self.layers.get(label)
        corners = [(3, y - 2.5), (5, y - 2.5), (5, y + 2.5), (3, y + 2.5)]
        # Remain ByLayer so a CAD colour edit also reaches the swatch.
        if not layer or layer not in self.doc.layers or self.doc.layers.get(layer).rgb is None:
            layer = "0"
        _fill(block, corners, MUTED, layer)
        block.add_lwpolyline(corners, close=True, dxfattribs={"lineweight": 13, "true_color": ACCENT})

    def _draw(self, block, values, grid):
        width = sum(grid.widths)
        y = 0
        if grid.title:
            self._text(block, values, "SECTION", grid.title, 1, -1 - 5 * len(grid.title), "strong", HEAD, "LEFT", 10)
            y -= grid.title_height
        top = y
        if grid.headers:
            _fill(block, [(0, y), (width, y), (width, y - grid.head), (0, y - grid.head)], WASH)
            x = 0
            for j, (lines, w) in enumerate(zip(grid.headers, grid.widths, strict=True)):
                self._text(block, values, f"H{j + 1}", lines, x + w / 2, y - grid.head / 2, "table_strong", SMALL)
                x += w
            y -= grid.head
        for i, row in enumerate(grid.rows):
            if i or grid.headers:
                strong = not i or row.group
                _line(block, (0, y), (width, y), 25 if strong else 15, ACCENT if strong else MUTED)
            mid = y - row.height / 2
            if row.chip:
                self._chip(block, row.chip, mid)
            if row.symbol:
                _symbol(block, row.symbol, grid.widths[0] / 2, mid)
            x = 0
            for j, (lines, w) in enumerate(zip(row.values, grid.widths, strict=True)):
                face = "table_strong" if row.strong or (row.chip and not j) else "table"
                anchor, align = x + w / 2 + (3 if row.chip and not j else 0), "CENTER"
                if not grid.headers and len(grid.widths) == 2:
                    anchor, align = (x + w - 3, "RIGHT") if j and not row.symbol else (x + 3, "LEFT")
                self._text(block, values, f"R{i + 1}_C{j + 1}", lines, anchor, mid, face, BODY, align)
                x += w
            y -= row.height
        block.add_lwpolyline([(0, top), (width, top), (width, y), (0, y)], close=True,
                             dxfattribs={"lineweight": 25, "true_color": ACCENT})
        x = 0
        for w in grid.widths[:-1]:
            x += w
            _line(block, (x, top), (x, y))
