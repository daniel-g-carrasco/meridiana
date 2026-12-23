"""DXF composition. All sheets look into one model and use the same coordinate transforms."""

from __future__ import annotations

import math

from meridiana.i18n import _

from . import dxf_paper as ink, dxf_scheme
from .dxf_pages import (A0, DIVIDER, FINDER, FULL, INNER, LEFT, RIGHT, SECTOR, SECTOR_SPLIT,
                        SIDEBAR, SPLIT, SUPPLEMENT, Bounds, View, envelope, panels_of, sectors)
from .dxf_wiring import LABEL_LAYER, OPTIMIZER as OPT, POLES, TAG_PREFIX, TERMINAL, code

HIDE = ("FV-QUOTE",)
CLEAN = (*HIDE, "FV-TESTI", LABEL_LAYER)
DEVICES = (OPT, TERMINAL, *POLES)
ROWS = 12
COLS, BANDS = 2, 3
PER_PAGE = COLS * BANDS


def _site(writer, panels):
    """True drawing extents. A free-standing tree or an imported solid may be outside all roofs."""
    from ezdxf import bbox
    points = []
    for e in writer.msp:
        layer = e.dxf.layer
        if layer in CLEAN:
            continue
        if e.dxftype() == "LWPOLYLINE":
            # 2D plan entities in the file's frame, not the pre-rotation envelope.
            points.extend(e.get_points("xy"))
        elif e.dxftype() == "INSERT" and (e.has_attrib("CHIAVE") or e.dxf.name in DEVICES
                                           or e.dxf.name.startswith(TAG_PREFIX)):
            continue
        elif e.dxftype() not in ("TEXT", "MTEXT", "DIMENSION"):
            box = bbox.extents([e], fast=True)
            if box.has_data:
                points.extend((tuple(box.extmin)[:2], tuple(box.extmax)[:2]))
    if panels:
        group = envelope(panels)
        points.extend((group.low, group.high))
    if not points:
        return None
    bounds = Bounds.from_points(points)
    return View(bounds, bounds.ratio(FULL, writer.frame.scale), panels)


def _scale(n):
    return _("Scale 1:{n}").format(n=n)


class Plot:
    """A general plan, selected mounting sectors and any remaining registers."""

    def __init__(self, writer):
        from .dxf_tables import Tables
        self.writer = writer
        self.unit = writer.frame.scale
        self.doc = writer.doc
        self.names = []
        self.panels = panels_of(writer)
        self.site = _site(writer, self.panels)
        self.zones = list(sectors(self.panels, self.unit)) if self.panels else []
        if len(self.zones) == 1 and self.site.ratio <= self.zones[0].ratio and not writer.strings_drawn:
            self.zones = []
        self.tables = Tables(writer, self.panels, self.zones)
        # Never split an entire roof merely because its circuit count needs extra space.
        self.diagrams = {}
        self.overflow = []
        order = {label: n for n, label in enumerate(writer.string_layers)}
        for i, zone in enumerate(self.zones, 1):
            keys = sorted({p.label for p in zone.panels if p.label in order}, key=order.get)
            first = len(self.overflow) // PER_PAGE + 1
            for j in range(ROWS, len(keys), ROWS):
                self.overflow.append((i, keys[j:j+ROWS]))
            self.diagrams[i] = keys[:ROWS], first if len(keys) > ROWS else None
        self.total = 1 + len(self.zones) + self.tables.extra_pages + (len(self.overflow) + PER_PAGE-1) // PER_PAGE
        self.optimizers = [e for e in writer.msp.query("INSERT") if e.dxf.name == OPT]
        self.devices = {}
        for ref in self.optimizers:
            self.devices.setdefault(ref.dxf.layer, []).append(ref)

    def _page(self, name):
        i = len(self.names) + 1
        self.writer.tell(.87 + .04 * (i-1)/self.total, name)
        sheet = ink.page(self.doc, name, i == 1)
        self.names.append(name)
        self.tables.sidebar(sheet, i, *SIDEBAR)
        ink.label(sheet, (LEFT, 805), f"{name}     {i:02d}/{self.total:02d}", 3.7, ink.CODE)
        ink.label(sheet, (130, 805), self.writer.p.name, 5.7, ink.TITLE, width=270 if name.startswith("FV-B") else 545)
        return sheet

    def _main_view(self, sheet, area, view, total):
        hide = CLEAN if view.ratio > 100 or len({p.field for p in view.panels}) > 8 else HIDE
        if not total:
            x, y, w, h = area
            dx, dy = (side * 1000 / (self.unit * view.ratio) + 10 for side in view.bounds.size)
            area = (x + (w-dx)/2, y + (h-dy)/2, dx, dy)
            hide = CLEAN
        vp = ink.viewport(sheet, area, view.bounds.centre, view.ratio, self.unit, hide)
        if "dimensions" in self.writer.parts:
            ink.dimensions(sheet, vp, view.bounds, view.ratio, view.panels, self.unit)
        if hide == CLEAN and view.ratio <= 100:
            self._keys(sheet, vp, view.panels)
        return vp

    def _keys(self, sheet, detail, panels):
        # Each sector can include a different stretch of the same long circuit.
        # Its model-space label may be on another roof entirely.
        circuits = {}
        for panel in panels:
            if panel.label:
                circuits.setdefault(panel.label, []).append(panel)
        for key, group in circuits.items():
            layer = self.writer.string_layers.get(key)
            if layer:
                ink.circuit_tag(sheet, detail, group[len(group)//2].corners, code(layer), layer,
                                self.devices.get(layer, ()))

    def _heading(self, sheet, y, title, ratio):
        ink.label(sheet, (LEFT, y), title, 4.8, ink.TITLE, width=620)
        ink.label(sheet, (RIGHT - 45, y), _scale(ratio), 4.8, ink.TITLE, "RIGHT")
        ink.compass(sheet, RIGHT - 12, y + 1, self.writer.frame.turn)

    def plan(self):
        sheet = self._page("FV-A")
        ink.path(sheet, [(INNER, SPLIT), (DIVIDER, SPLIT)], weight=25)
        if self.site:
            self._heading(sheet, 784, _("Plan of the photovoltaic plant"), self.site.ratio)
            main = self._main_view(sheet, FULL, self.site, True)
            ink.bar(sheet, LEFT + 8, SPLIT + 17, self.site.ratio)
        ink.label(sheet, (RIGHT, SPLIT + 17), _("A0 at 100% · Dimensions in metres"), 3.5, ink.BODY, "RIGHT")
        ink.label(sheet, (LEFT + 145, SPLIT + 17), self.writer.frame.label, width=490)
        if self.panels:
            self._details(sheet, main)
        else:
            ink.label(sheet, (LEFT, 160), _("Project"), 4.8, ink.TITLE)
            ink.label(sheet, (LEFT, 142), self.writer.p.name, width=RIGHT - LEFT)

    def _details(self, sheet, main):
        # Actual positions in the model. The same source is used for automatic and manual strings.
        examples = []
        labels = {e.get_attrib_text("STRINGA") for e in self.optimizers}
        if labels:
            opt = self.optimizers[0]
            key = opt.get_attrib_text("STRINGA")
            examples.append((tuple(opt.dxf.insert)[:2], key, _("Power optimizer")))
        if "modules" in self.writer.parts:
            # When both examples are from the same circuit, separate the callouts on the plan.
            def distance(p):
                if not examples:
                    return 0
                return sum((a-b)**2 for a, b in zip(p.box.centre, examples[0][0], strict=True))

            p = max(self.panels, key=lambda a: (bool(a.label and a.label not in labels), distance(a)))
            examples.append((p.box.centre, p.label, _("Module")))
        if not examples:
            examples.append((self.panels[0].box.centre, self.panels[0].label, _("String")))
        for i, (centre, key, title) in enumerate(examples):
            x = LEFT + i * 300
            tag = f"D{i+1}"
            u, v = ink.project(main, centre)
            direction = 1 if u < FULL[0] + FULL[2]/2 else -1
            ink.leader(sheet, (u, v), (u+direction*14, v+(-12 if i else 12)), tag, ink.DETAIL)
            n = 25
            ink.label(sheet, (x, 167), f"{tag}     {title}", 4.8, ink.TITLE, width=210)
            ink.label(sheet, (x + 270, 167), _scale(n), 3.7, ink.CODE, "RIGHT")
            ink.path(sheet, [(x, 158), (x + 270, 158)], role="faint", weight=15)
            vp = ink.viewport(sheet, (x, 46, 135, 101), centre, n, self.unit, CLEAN)
            self._annotations(sheet, vp, centre, key, x, i == 0 and bool(labels))
            if key in self.writer.string_layers:
                text = code(self.writer.string_layers[key]) + "   " + _("String {label}").format(label=key)
                ink.label(sheet, (x+157, 141), text, 3.7, ink.CODE, width=111)
            ink.bar(sheet, x+8, 24, n)
        x = LEFT + 300 * len(examples)
        self.tables.fields(sheet, self.panels, x, 174, RIGHT-x)

    def _annotations(self, sheet, vp, centre, key, x, optimized):
        """Leader tips come from the same model primitives seen in this detail."""
        layer = self.writer.string_layers.get(key)
        cx, cy = ink.project(vp, centre)
        marks = []

        def inside(point):
            return abs(point[0]-cx) < vp.dxf.width/2-2 and abs(point[1]-cy) < vp.dxf.height/2-2

        if optimized:
            marks.append(((cx, cy), _("Power optimizer")))
        if layer:
            terminals = [ink.project(vp, ref.dxf.insert) for ref in self.writer.msp.query("INSERT")
                         if ref.dxf.name == TERMINAL and ref.dxf.layer == layer]
            if visible := [q for q in terminals if inside(q)]:
                tip = min(visible, key=lambda a: (math.dist(a, (cx, cy)), -a[0]))
                if not optimized or math.dist(tip, (cx, cy)) > 4:
                    marks.append((tip, _("Module terminal")))
            if not optimized:
                previous = len(marks)
                for wire in self.writer.msp.query("LWPOLYLINE"):
                    if wire.dxf.layer != layer or wire.dxf.lineweight != 25 or wire.dxf.hasattr("true_color"):
                        continue
                    points = wire.get_points("xy")
                    for a, b in zip(points, points[1:], strict=False):
                        tip = ink.project(vp, ((a[0]+b[0])/2, (a[1]+b[1])/2))
                        if inside(tip) and math.dist(tip, (cx, cy)) > 6:
                            marks.append((tip, _("String")))
                            break
                    if len(marks) > previous:
                        break
        if "modules" in self.writer.parts:
            panel = min(self.panels, key=lambda p: (p.label != key, math.dist(centre, p.box.centre)))
            points = [ink.project(vp, q) for q in panel.corners]
            tips = [(a[0]*t+b[0]*(1-t), a[1]*t+b[1]*(1-t))
                    for a, b in zip(points, points[1:]+points[:1], strict=True) for t in (.2, .5, .8)]
            if edges := [q for q in tips if inside(q)]:
                tip = max(edges, key=lambda a: min((abs(a[1]-b[1]) for b, _title in marks), default=0)+a[0]*.2)
                marks.append((tip, _("Module")))
        for i, (tip, title) in enumerate(sorted(marks, key=lambda m: m[0][1], reverse=True)):
            ink.leader(sheet, tip, (x+148, 97 + ((len(marks)-1)/2 - i)*28), title)

    def sector(self, i, zone):
        sheet = self._page(f"FV-B{i:02d}")
        ink.path(sheet, [(INNER, SECTOR_SPLIT), (DIVIDER, SECTOR_SPLIT)], weight=25)
        ink.path(sheet, [(460, SECTOR_SPLIT), (460, A0[1]-INNER-38)], weight=20)
        self._heading(sheet, 490, _("Mounting sector") + f" {i:02d}", zone.ratio)
        self._main_view(sheet, SECTOR, zone, False)
        ink.bar(sheet, LEFT + 8, 25, zone.ratio)
        ink.label(sheet, (RIGHT, 25), _("A0 at 100% · Dimensions in metres"), 3.5, ink.BODY, "RIGHT")
        # A locator in the global frame, at its own round scale. For a very distant sector
        # the leader still points to the exact corner, even if the rectangle is submillimetre.
        site = self.site.bounds
        n = site.ratio(FINDER, self.unit)
        ink.label(sheet, (435, 795), _scale(n), 3.7, ink.CODE, "RIGHT")
        vp = ink.viewport(sheet, FINDER, site.centre, n, self.unit, CLEAN)
        a, b = ink.project(vp, zone.bounds.low), ink.project(vp, zone.bounds.high)
        ink.path(sheet, [a, (b[0], a[1]), b, (a[0], b[1])], ink.NOTES, weight=40, closed=True)
        ink.leader(sheet, (b[0], a[1]), (365, SECTOR_SPLIT + 16), f"B{i:02d}", ink.LOCATOR)
        ink.bar(sheet, LEFT + 8, SECTOR_SPLIT + 13, n)
        keys, extra = self.diagrams[i]
        if keys:
            caption = _("Connection diagram (not to scale)")
            if extra:
                caption += f"    /    FV-D{extra:02d}"
            ink.label(sheet, (481, 795), caption, 4.8, ink.TITLE, width=464)
            dxf_scheme.draw(self.writer, sheet, keys, (481, 536, 464, 242))
        else:
            self.tables.fields(sheet, zone.panels, 481, 790, RIGHT-481, sector=f"B{i:02d}")

    def _diagrams(self):
        x, y, w, h = SUPPLEMENT
        pitch = h / BANDS
        for n, (zone, keys) in enumerate(self.overflow):
            if n % PER_PAGE == 0:
                sheet = self._page(f"FV-D{n // PER_PAGE + 1:02d}")
            row, col = divmod(n % PER_PAGE, COLS)
            left, bottom = x + w / COLS * col, y + h - pitch * (row + 1)
            width = w / COLS - 10
            title = f"FV-B{zone:02d}     " + _("Connection diagram (not to scale)")
            ink.label(sheet, (left, bottom + pitch - 7), title, 4.2, ink.TITLE, width=width)
            dxf_scheme.draw(self.writer, sheet, keys, (left, bottom, width, pitch-15))

    def plot(self):
        ink.setup(self.doc)
        self.plan()
        for i, zone in enumerate(self.zones, 1):
            self.sector(i, zone)
        for i in range(1, self.tables.extra_pages+1):
            sheet = self._page(f"FV-C{i:02d}")
            self.tables.continuation(sheet, i, *SUPPLEMENT)
        self._diagrams()
        self.doc.layouts.set_active_layout(self.names[0])
        self.doc.header["$TILEMODE"] = 0
        return self.names, self.site.ratio if self.site else self.writer.ratio
