"""The plan of the plant as a DXF (R513), for AutoCAD and the free CAD programs: to lie on the architect's drawing, to
hand to the installer, to go on with in a CAD. Without Qt; the window runs it in a job with its bar.

The model is 1:1, including when a drawing reference supplies the unit. All printable
layouts reference this model. See dxf_pages for scale and sector selection, dxf_paper for styles
and annotation geometry, dxf_sheets for composition and dxf_tables for the editable registers.
The optional free model retains the list of inverter inputs alongside the geometry.

The coordinates (`frame`): "local", the project's own in metres (x East, y the true North, the site's point at the
origin); "utm", WGS 84 / UTM of the site's zone in metres, turned by the meridian's convergence as the IFC's map
conversion is (ifc_export, scale 1); "imported", the frame of the file the buildings came from: an IFC model
(ifc_import.reference, the same frame the IFC export writes in: ifc_export.frame_of), or a drawing whose frame the
project keeps in resources["drawing_reference"] ({"file", "unit": "m", "cm" or "mm", "origin": the drawing's point at
the project's origin, "turn": degrees anticlockwise from the project's x to the drawing's, "anchor": {"building",
"footprint"} as it was}): moved or turned since, the buildings take the frame with them. The unit is in the header
($INSUNITS) and the dimensions read in metres whatever it is.

The modules are read from the layouts (layout.Result.modules), never from the sub-fields' shapes: what is laid is what
is drawn. ezdxf (MIT) is imported only here and only when exporting: without it the program runs and says what is
missing. The file is written next to the target and renamed when whole: a stop half way leaves the old file as it was."""

from __future__ import annotations

import math
import os
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from meridiana.core.geometry import geo
from meridiana.i18n import N_, _, number

from . import dxf_pages

FRAMES = ("local", "utm", "imported")
PARTS = ("buildings", "obstacles", "modules", "strings", "inverters", "dimensions", "sheet")
UNITS = {"m": (1.0, 6), "cm": (100.0, 5), "mm": (1000.0, 4)}        # per metre, and the $INSUNITS code
VERSION = "R2010"               # AutoCAD 2010 and later, LibreCAD, QCAD, FreeCAD, LibreOffice: true colours, UTF-8

# name, colour (AutoCAD's index), line type, line weight (hundredths of a mm), what it holds (the layer's description)
LAYERS = (
    ("FV-EDIFICI", 7, "Continuous", 35, N_("Building outlines")),
    ("FV-FALDE", 8, "Continuous", 18, N_("Roof pitches, with their slope and the side they face")),
    ("FV-COLMI", 30, "DASHDOT", 25, N_("Ridges and hips")),
    ("FV-COMPLUVI", 150, "DASHDOT", 25, N_("Valleys")),
    ("FV-PARAPETTI", 252, "Continuous", 25, N_("Parapets, inner line")),
    ("FV-PENSILINE", 9, "Continuous", 25, N_("Canopies: columns and beams")),
    ("FV-OSTACOLI", 1, "Continuous", 25, N_("Obstacles that rise, with their height")),
    ("FV-ESCLUSIONI", 6, "DASHED", 18, N_("Areas kept free and clearances")),
    ("FV-SOTTOCAMPI", 8, "DASHED", 13, N_("Sub-fields, outlined by their modules")),
    ("FV-MODULI", 5, "Continuous", 13, N_("PV modules (block with model, power, string)")),
    ("FV-STRINGHE-NOMI", 2, "Continuous", 18, N_("String names: inverter.input.string")),
    ("FV-INVERTER", 211, "Continuous", 18, N_("Inverters and their inputs")),
    ("FV-QUOTE", 4, "Continuous", 13, N_("Dimensions, in metres")),
    ("FV-TESTI", 7, "Continuous", 18, N_("Names and heights")),
)
LAYER_NAMES = tuple(name for name, *_rest in LAYERS)
MODULE_TAGS = ("MODELLO", "POTENZA_W", "SOTTOCAMPO", "STRINGA", "CHIAVE")


class Interrupted(Exception):
    """The designer stopped the export: nothing written."""


class Missing(RuntimeError):
    """ezdxf is not installed."""


def available() -> bool:
    import importlib.util
    return importlib.util.find_spec("ezdxf") is not None


@dataclass(frozen=True)
class Frame:
    """How a point of the plan (metres, x East, y North) becomes a point of the file: scale * R(turn) p + move."""
    key: str = "local"
    turn: float = 0.0               # radians, anticlockwise
    move: tuple = (0.0, 0.0)
    scale: float = 1.0              # the file's units in a metre
    unit: str = "m"
    label: str = ""                 # what the coordinates are, in words (the title block)

    def __call__(self, x: float, y: float) -> tuple[float, float]:
        c, s = math.cos(self.turn), math.sin(self.turn)
        return (self.move[0] + self.scale * (c * x - s * y), self.move[1] + self.scale * (s * x + c * y))

    def back(self, x: float, y: float) -> tuple[float, float]:
        """The point of the plan a point of the file comes from."""
        c, s = math.cos(self.turn), math.sin(self.turn)
        dx, dy = (x - self.move[0]) / self.scale, (y - self.move[1]) / self.scale
        return (c * dx + s * dy, -s * dx + c * dy)

    def degrees(self, angle: float) -> float:
        return angle + math.degrees(self.turn)


def _rotate(v, a: float) -> tuple[float, float]:
    c, s = math.cos(a), math.sin(a)
    return (c * v[0] - s * v[1], s * v[0] + c * v[1])


def _drawing(project, ref: dict) -> tuple[Frame | None, str]:
    from .ifc_export import _rigid
    unit = str(ref.get("unit") or "m")
    if unit not in UNITS:
        return None, _("the drawing's unit «{unit}» is not one Meridiana knows").format(unit=unit)
    scale = UNITS[unit][0]
    turn = math.radians(float(ref.get("turn") or 0.0))
    ox, oy = (list(ref.get("origin") or [0.0, 0.0]) + [0.0, 0.0])[:2]
    a, tx, ty = 0.0, 0.0, 0.0
    anchor = ref.get("anchor") or {}
    if anchor:
        b = next((b for b in project.buildings if b.id == anchor.get("building")), None)
        moved = _rigid(anchor.get("footprint") or [], b.footprint) if b is not None else None
        if moved is None:
            return None, _("the buildings were reshaped since they came from {file}: its coordinates no longer "
                           "hold").format(file=ref.get("file") or _("the drawing"))
        a, tx, ty = moved
    phi = turn - a                    # drawing = origin + s R(turn) R(-a) (p - t)
    rx, ry = _rotate((tx, ty), phi)
    label = _("the coordinates of the drawing {file}").format(file=ref.get("file") or "")
    return Frame("imported", phi, (float(ox) - scale * rx, float(oy) - scale * ry), scale, unit, label.strip()), ""


def frame_of(project, key: str = "local") -> tuple[Frame | None, str]:
    """The frame `key` for `project`: (the Frame, "") or (None, why it cannot be used)."""
    if key == "local":
        return Frame("local", 0.0, (0.0, 0.0), 1.0, "m", _("the project's own coordinates, metres from the site's "
                                                             "point, y to the true North")), ""
    if key == "utm":
        zone, east, north, gamma, _k = geo.to_utm(project.site.lat, project.site.lon)
        south = project.site.lat < 0
        code = (32700 if south else 32600) + zone
        return Frame("utm", math.radians(gamma), (east, north), 1.0, "m",
                     _("WGS 84 / UTM zone {zone} (EPSG:{code}), metres").format(
                         zone=f"{zone}{'S' if south else 'N'}", code=code)), ""
    if key != "imported":
        raise ValueError(f"frame: {key!r}")
    from . import ifc_export
    ref, note = ifc_export.frame_of(project)
    if ref is not None:
        mx, my = ref["move"]
        return Frame("imported", float(ref["turn"]), (float(mx), float(my)), 1.0, "m",
                     _("the coordinates of the IFC model {file}").format(file=ref.get("file") or "").strip()), ""
    if note == "changed":
        return None, _("the buildings were reshaped since they came from the IFC model: its coordinates no longer hold")
    drawing = (getattr(project, "resources", None) or {}).get("drawing_reference")
    if isinstance(drawing, dict):
        return _drawing(project, drawing)
    return None, _("the buildings did not come from a file")


def frame_choices(project) -> list[dict]:
    """The three frames for the export's options: {"key", "text", "enabled", "why"}."""
    texts = {"local": _("Local coordinates of the project (m)"), "utm": _("UTM coordinates of the site (m)"),
             "imported": _("Coordinates of the file the buildings came from")}
    out = []
    for key in FRAMES:
        frame, why = frame_of(project, key)
        text = texts[key] if frame is None or key != "imported" else f"{texts[key]}: {frame.label}"
        out.append({"key": key, "text": text, "enabled": frame is not None, "why": why})
    return out


def part_names() -> dict:
    return {"buildings": _("Buildings, pitches, ridges and parapets"), "obstacles": _("Obstacles and areas kept free"),
            "modules": _("Modules and sub-fields"), "strings": _("Strings and optimizers"),
            "inverters": _("Inverters and their inputs"), "dimensions": _("Main dimensions"),
            "sheet": _("A0 sheets with scales and space for an A4 title block")}


def part_list() -> list[dict]:
    return [{"key": k, "text": v} for k, v in part_names().items()]


def words() -> dict:
    """The words of the export's dialogs, the same in both interfaces."""
    return {"dxfTitle": _("Export the plan as DXF"), "dxfPlan": _("DXF, the plan of the plant (*.dxf)"),
            "dxfCoordinates": _("Coordinates"), "dxfWhat": _("What goes in the plan"),
            "dxfUnits": _("The unit is written in the file: metres, or the drawing's own. The dimensions read in "
                          "metres."),
            "dxfExport": _("Export"), "cancel": _("Cancel")}


def _nearest_aci(rgb) -> int:
    from ezdxf.colors import DXF_DEFAULT_COLORS, int2rgb
    best, index = None, 7
    for i in range(1, 256):
        r, g, b = int2rgb(DXF_DEFAULT_COLORS[i])
        d = (r - rgb[0]) ** 2 + (g - rgb[1]) ** 2 + (b - rgb[2]) ** 2
        if best is None or d < best:
            best, index = d, i
    return index


def _hex(colour: str) -> tuple[int, int, int]:
    c = colour.lstrip("#")
    return int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16)


class Writer:
    """One export: the drawing in the making. `results` maps a sub-field's id to its layout.Result; `plant`
    (energy.plant.Plant) gives the strings, the optimizers and the inverters."""

    def __init__(self, project, results: dict, plant=None, frame: str = "local", parts=PARTS,
                 progress: Callable[[float, str], None] | None = None):
        try:
            import ezdxf
        except ImportError as error:
            raise Missing(_("ezdxf is not installed: the DXF export needs it (pip install ezdxf)")) from error
        self.ezdxf = ezdxf
        self.p = project
        from meridiana.core.model import imported
        self.names = imported.namer(project)       # R605: a plane the import made by its short name
        self.results = {k: v for k, v in (results or {}).items() if not isinstance(v, Exception)}
        self.plant = plant
        self.parts = set(parts)
        unknown = self.parts - set(PARTS)
        if unknown:
            raise ValueError(f"parts: {sorted(unknown)}")
        self.frame, why = frame_of(project, frame)
        if self.frame is None:
            raise ValueError(why)
        self.tell = progress or (lambda _f, _w: None)
        self.counts: dict[str, int] = {}
        self.modules_drawn = 0
        self.strings_drawn = 0
        self._string_layers: dict[str, str] = {}

    # small things

    def u(self, metres: float) -> float:
        """A length of the plan in the file's units."""
        return metres * self.frame.scale

    def paper(self, mm: float) -> float:
        """A size on the printed sheet at the drawing's scale, in the file's units."""
        return self.u(mm / 1000.0 * self.ratio)

    def count(self, layer: str, n: int = 1) -> None:
        self.counts[layer] = self.counts.get(layer, 0) + n

    def ring(self, pts, layer: str, closed: bool = True, attribs: dict | None = None):
        pts = [self.frame(float(x), float(y)) for x, y in pts]
        if len(pts) < 2:
            return None
        e = self.msp.add_lwpolyline(pts, close=closed, dxfattribs={"layer": layer, **(attribs or {})})
        self.count(layer)
        return e

    def text(self, words: str, at, height: float, layer: str, angle: float = 0.0, attribs: dict | None = None,
             align: str = "MIDDLE_CENTER", plan: bool = True):
        from ezdxf.enums import TextEntityAlignment
        # the place follows the plan, the words stay level in the file's axes: they read in the drawing as it is
        where = self.frame(*at) if plan else at
        e = self.msp.add_text(words, height=height, rotation=angle,
                              dxfattribs={"layer": layer, "style": "MERIDIANA", **(attribs or {})})
        e.set_placement(where, align=getattr(TextEntityAlignment, align))
        self.count(layer)
        return e

    # the drawing

    def setup(self) -> None:
        ezdxf = self.ezdxf
        self.doc = ezdxf.new(VERSION, setup=["linetypes"])
        doc = self.doc
        scale, insunits = UNITS[self.frame.unit]
        doc.units = insunits
        doc.header["$INSUNITS"] = insunits
        doc.header["$MEASUREMENT"] = 1            # metric
        doc.header["$LUNITS"] = 2                 # decimal
        doc.header["$LUPREC"] = 3 if self.frame.unit == "m" else 0
        doc.header["$LTSCALE"] = float(scale)
        doc.header["$PROJECTNAME"] = str(self.p.name)
        from meridiana.app.report.editable import FONT_FILES
        doc.styles.add("MERIDIANA", font=FONT_FILES["regular"][1])
        for name, colour, ltype, weight, description in LAYERS:
            layer = doc.layers.add(name, color=colour, linetype=ltype, lineweight=weight)
            layer.description = _(description)
        self.msp = doc.modelspace()
        from meridiana.app.report.look import STYLE
        for layer, role in (("FV-EDIFICI", "ink"), ("FV-FALDE", "faint"), ("FV-PARAPETTI", "txt2"),
                            ("FV-PENSILINE", "faint"), ("FV-OSTACOLI", "txt2"), ("FV-ESCLUSIONI", "faint"),
                            ("FV-SOTTOCAMPI", "rule"), ("FV-TESTI", "txt2"), ("FV-QUOTE", "txt2"),
                            ("FV-COLMI", "faint"), ("FV-COMPLUVI", "txt2"), ("FV-INVERTER", "ink")):
            doc.layers.get(layer).dxf.true_color = int(STYLE[role][1:], 16)
        # Model annotation sizes stay legible in the sectors even if the site spans kilometres.
        points = []
        for b in self.p.buildings:
            points.extend(self.frame(*q) for q in b.footprint)
        for r in self.results.values():
            points.extend(self.frame(*q) for m in r.modules for q in m.corners)
        bounds = dxf_pages.Bounds.from_points(points) if points else None
        self.ratio = min(dxf_pages.DETAIL[-1], bounds.ratio(dxf_pages.FULL, scale)) if bounds else 100
        style = doc.dimstyles.new("MERIDIANA")
        style.dxf.dimtxsty = "MERIDIANA"
        style.dxf.dimtxt = self.paper(2.5)
        style.dxf.dimasz = self.paper(2.5)
        style.dxf.dimexo = self.paper(1.0)
        style.dxf.dimexe = self.paper(1.5)
        style.dxf.dimgap = self.paper(0.8)
        style.dxf.dimtad = 1                      # the text above the line
        style.dxf.dimdec = 2
        style.dxf.dimdsep = ord(",")
        style.dxf.dimlfac = 1.0 / scale           # the dimensions read in metres in any unit
        style.dxf.dimtih = 0
        style.dxf.dimtoh = 0
        style.dxf.dimzin = 8
        from ezdxf.render.arrows import ARROWS
        style.set_arrows(blk=ARROWS.oblique)

    def buildings(self) -> None:
        from . import dxf_buildings
        self._architecture = dxf_buildings.Annotations(self)
        dxf_buildings.buildings(self, self._architecture)

    def _hips_and_valleys(self, pitches, checkpoint) -> None:
        from . import dxf_buildings
        for a, b, layer in dxf_buildings.folds(pitches, checkpoint):
            self.ring([a, b], layer, closed=False)

    def obstacles(self) -> None:
        from . import dxf_buildings
        annotations = getattr(self, "_architecture", None)
        if annotations is None or annotations.doc is not self.doc:
            annotations = dxf_buildings.Annotations(self)
        dxf_buildings.obstacles(self, annotations)

    # the modules and the strings

    @property
    def string_layers(self) -> dict[str, str]:
        """String.label -> layer name for this drawing, also when only the modules were requested."""
        return getattr(self, "_string_layers", {})

    def _laid(self):
        """Share indices, colours and layers between the two independent export options."""
        if getattr(self, "_wiring_doc", None) is self.doc:
            return self._panels
        from meridiana.app.view import string_routes
        from meridiana.core.geometry import string_paths

        self._wiring_doc = self.doc
        self._string_layers = {}
        self._panels = [(sf, self.results[sf.id], m) for sf in self.p.subfields if sf.id in self.results
                        for m in self.results[sf.id].modules]
        self._runs = []
        strings = [s for s in getattr(self.plant, "strings", None) or [] if s.modules]
        if not strings or not self._panels:
            return self._panels
        index = {(sf.id, m.key): i for i, (sf, _r, m) in enumerate(self._panels)}
        self._router = string_paths.Router([m.corners for _sf, _r, m in self._panels])
        orders = [[index[(sf, key)] for sf, key, _c in s.modules if (sf, key) in index] for s in strings]
        # Manual colours belong to the full plan, even when only some strings are exported.
        # Proposals have their own keys and must not inherit the saved runs' colours.
        runs = ((self.p.energy or {}).get("strings") or {}).get("runs") or []
        positions = [getattr(s, "run", -1) for s in strings]
        sources = list(runs) if any(0 <= i < len(runs) for i in positions) else []
        for n, (s, i) in enumerate(zip(strings, positions, strict=True)):
            if not (0 <= i < len(runs) and runs[i].get("modules")):
                positions[n] = len(sources)
                sources.append({"modules": s.keys})
        plan = string_routes.indexed_colours(self.p, sources, index, self._router)
        colours = [plan[i] for i in positions]
        for i, (s, order, colour) in enumerate(zip(strings, orders, colours, strict=True), 1):
            if not order:
                continue
            name = f"FV-S{i:02d}"
            rgb = _hex(colour)
            layer = self.doc.layers.add(name, color=_nearest_aci(rgb), lineweight=30)
            layer.rgb = rgb
            layer.description = _("String {label}").format(label=s.label)
            self._string_layers[s.label] = name
            self._runs.append((s, order, name))
        return self._panels

    def _group_strings(self):
        """Group only model-space entities, including the module inserts themselves."""
        members = {layer: [] for layer in self.string_layers.values()}
        if not members:
            return
        for entity in self.msp:
            if entity.dxf.layer in members:
                members[entity.dxf.layer].append(entity)
        for s, _order, layer in self._runs:
            name = "STRINGA_" + s.label.replace(".", "-").replace("?", "X")
            group = self.doc.groups.new(name, description=self.doc.layers.get(layer).description)
            group.extend(members[layer])

    def modules(self) -> None:
        from shapely import unary_union
        from shapely.geometry import Polygon
        from . import dxf_wiring as wiring

        laid = self._laid()
        self.blocks: dict = {}
        total = max(1, len(laid))
        by_sf: dict = {}
        for n, (sf, r, m) in enumerate(laid):
            if n % 200 == 0:
                self.tell(0.3 + 0.4 * n / total, self.names.subfield(sf))
            data = self.p.modules.get(sf.module) or {}
            mod = self.p.module_of(sf)
            maker = str(data.get("manufacturer") or "").strip()
            model = str(data.get("model") or sf.module).strip()
            identity = (maker.casefold(), model.casefold())
            if identity not in self.blocks:
                self.blocks[identity] = wiring.panel_block(self, maker, model, mod, MODULE_TAGS)
            label = self.labels.get((sf.id, m.key), "")
            values = {"MODELLO": f"{maker} {model}".strip(), "POTENZA_W": number(float(mod.power_kw) * 1000., 0),
                      "SOTTOCAMPO": self.names.subfield(sf), "STRINGA": label, "CHIAVE": m.key}
            layer = self.string_layers.get(label, "FV-MODULI")
            wiring.place_panel(self, self.blocks[identity], m, layer, values)
            self.modules_drawn += 1
            by_sf.setdefault(sf.id, (sf, r, mod, []))[3].append(Polygon(m.corners))
        if "strings" not in self.parts:
            self._group_strings()
        for sf, r, mod, polys in by_sf.values():
            gap = max(0.3, float(getattr(r, "pitch", 0.0) or 0.0) * 0.6, max(mod.length, mod.width) * 0.6)
            outline = unary_union([q.buffer(gap, join_style="mitre") for q in polys]).buffer(-gap, join_style="mitre")
            for poly in getattr(outline, "geoms", [outline]):
                if poly.is_empty:
                    continue
                self.ring(list(poly.exterior.coords)[:-1], "FV-SOTTOCAMPI",
                          attribs={"true_color": wiring.ACCENT, "lineweight": 13})
            # the name above the outline's top left corner, in the file's axes: off the modules and the building's name
            corners = [self.frame(x, y) for x, y in outline.envelope.exterior.coords] if not outline.is_empty else []
            if corners:
                kwp = len(polys) * float(mod.power_kw)
                spot = (min(c[0] for c in corners), max(c[1] for c in corners) + self.paper(8.0))
                self.text(_("{name}: {n} modules, {kwp} kWp").format(name=self.names.subfield(sf), n=len(polys), kwp=number(kwp, 2)),
                          spot, self.paper(2.5), "FV-TESTI", attribs={"true_color": wiring.ACCENT},
                          align="BOTTOM_LEFT", plan=False)

    def strings(self) -> None:
        from meridiana.core.energy import faces
        from . import dxf_wiring as wiring

        laid = self._laid()
        if not self._runs:
            return
        router = self._router
        units = {u.number: u for u in getattr(self.plant, "units", []) or []}
        face_of = faces.faces_of(self.p)
        occupied = []
        for n, (s, order, layer) in enumerate(self._runs):
            if n % 20 == 0:
                self.tell(0.7 + 0.15 * n / len(self._runs), s.label)
            devices, linked = wiring.devices(s, units.get(s.inverter), order, router, laid)
            wiring.circuit(self, layer, router, order, devices, linked)
            # R433: mark a transition between faces on the same circuit.
            for at, bt in zip(order, order[1:], strict=False):
                fa, fb = face_of.get(laid[at][0].id), face_of.get(laid[bt][0].id)
                if fa is None or fb is None or faces.same_face(fa, fb):
                    continue
                x, y = (router.centres[at] + router.centres[bt]) / 2
                r = min(router.sides[at], router.sides[bt]) * .15
                self.ring([(x, y + r), (x + r, y), (x, y - r), (x - r, y)], layer)
            for device in devices:
                wiring.optimizer(self, layer, s.label, device)
            wiring.label(self, layer, s.label, router, order[0], occupied)
            self.strings_drawn += 1
        self._group_strings()

    def dimensions(self) -> None:
        from meridiana.core.geometry import mesh
        for b in self.p.buildings:
            ring = [tuple(map(float, q)) for q in b.footprint]
            if len(ring) < 3:
                continue
            if mesh.signed_area(ring) < 0:
                ring.reverse()
            sides = list(zip(ring, ring[1:] + ring[:1], strict=True))
            longest = sorted(sides, key=lambda s: -math.dist(*s))[:8]
            for a, z in sides:
                if (a, z) not in longest or math.dist(a, z) < 2.0:
                    continue
                p1, p2 = self.frame(*a), self.frame(*z)
                out = (p2[1] - p1[1], p1[0] - p2[0])          # outwards: the ring runs anticlockwise
                if not -90.0 < math.degrees(math.atan2(p2[1] - p1[1], p2[0] - p1[0])) <= 90.0:
                    p1, p2 = p2, p1                             # the text reads from the left or from below
                left = (p1[1] - p2[1], p2[0] - p1[0])
                side = 1.0 if left[0] * out[0] + left[1] * out[1] > 0 else -1.0
                dim = self.msp.add_aligned_dim(p1=p1, p2=p2, distance=side * self.paper(8.0),
                                               dimstyle="MERIDIANA", dxfattribs={"layer": "FV-QUOTE"})
                dim.render()
                self.count("FV-QUOTE")

    def assignments(self):
        """One list for the drawing and for the paper schedule, even with wiring hidden."""
        from collections import defaultdict
        from meridiana.core.energy.plant import input_name
        from .dxf_wiring import loss_note
        runs = defaultdict(list)
        for s in getattr(self.plant, "strings", ()):
            note = loss_note(s)
            item = _("{label} ({n} modules)").format(label=s.label, n=len(s.modules))
            runs[s.inverter, s.mppt].append(f"{item} · {note}" if note else item)
        for unit in getattr(self.plant, "units", ()):
            rows = []
            for k in range(1, unit.inputs + 1):
                rows.append((input_name(unit, k), ", ".join(runs[unit.number, k]) or _("free")))
            yield unit, rows

    def _free_inputs(self) -> None:
        """A model without plot layouts can still carry the requested inverter list."""
        from ezdxf import bbox
        if not getattr(self.plant, "units", None):
            return
        box = bbox.extents(self.msp, fast=True)
        x0, y = (box.extmax.x + self.paper(20.0), box.extmax.y) if box.has_data else (0.0, 0.0)
        line = self.paper(5.0)
        self.text(_("Inverters and their inputs"), (x0, y), self.paper(3.5), "FV-INVERTER", align="LEFT",
                  plan=False)
        y -= line * 1.6
        for unit, rows in self.assignments():
            self.text(_("Inverter {n}: {name}").format(n=unit.number, name=unit.name), (x0, y), self.paper(2.5),
                      "FV-INVERTER", align="LEFT", plan=False)
            y -= line
            for port, words in rows:
                self.text(f"{port}: {words}", (x0 + self.paper(5.0), y), self.paper(2.0), "FV-INVERTER",
                          align="LEFT", plan=False)
                y -= line
            y -= line * .6

    def write(self, path: Path) -> dict:
        self.tell(0.0, "project")
        self.setup()
        self.labels = {}
        for s in getattr(self.plant, "strings", None) or []:
            for sf, key, _c in s.modules:
                self.labels[(sf, key)] = s.label
        if "buildings" in self.parts:
            self.buildings()
        if "obstacles" in self.parts:
            self.obstacles()
        if "modules" in self.parts:
            self.modules()
        if "strings" in self.parts:
            self.strings()
        if "dimensions" in self.parts:
            self.tell(0.86, "dimensions")
            self.dimensions()
        sheets, ratio = [], self.ratio
        if "sheet" in self.parts:
            from .dxf_sheets import Plot
            plot = Plot(self)
            sheets, ratio = plot.plot()
        elif "inverters" in self.parts:
            self._free_inputs()
        # Reuse the plotted extent. Expanding every symbol and hatch again can
        # cost more than composing the sheets on installations with thousands of modules.
        if sheets and plot.site:
            extent = plot.site.bounds
            w, h = extent.size
            self.doc.set_modelspace_vport(max(h, w * .6, self.u(1)) * 1.15, center=extent.centre)
            self.msp.dxf_layout.dxf.extmin = (*extent.low, 0)
            self.msp.dxf_layout.dxf.extmax = (*extent.high, 0)
        else:
            from ezdxf import bbox
            box = bbox.extents(self.msp, fast=True)
            if box.has_data:
                self.msp.dxf_layout.dxf.extmin = box.extmin
                self.msp.dxf_layout.dxf.extmax = box.extmax
                self.doc.set_modelspace_vport(max(box.size.y, box.size.x * .6, self.u(1)) * 1.1, center=box.center)
        self.tell(0.92, "file")
        path = Path(path)
        part = path.with_name(path.name + ".part")
        try:
            self.doc.saveas(str(part), encoding="utf-8")
            self.tell(.99, "file")
            os.replace(part, path)
        finally:
            if part.exists():
                part.unlink()
        self.tell(1.0, "done")
        return {"file": str(path), "version": VERSION, "frame": self.frame.key, "unit": self.frame.unit,
                "label": self.frame.label, "modules": self.modules_drawn, "strings": self.strings_drawn,
                "buildings": len(self.p.buildings) if "buildings" in self.parts else 0, "layers": dict(self.counts),
                "scale": ratio, "sheets": sheets, "bytes": path.stat().st_size}


def export(project, results: dict, path, plant=None, frame: str = "local", parts=PARTS,
           progress: Callable[[float, str], None] | None = None) -> dict:
    """Write the plan of `project` with the layouts `results` (sub-field id -> layout.Result) to `path` as a DXF, in the
    coordinates `frame` ("local", "utm", "imported": the module's docstring), with the `parts` asked (PARTS);
    `plant` (energy.plant.Plant) gives the strings, the optimizers and the inverters. `progress(fraction, what)` is told
    along the way and may raise Interrupted to stop: nothing is written then. A summary comes back."""
    return Writer(project, results, plant, frame, parts, progress).write(Path(path))


def export_project(project, path, known: dict | None = None, frame: str = "local", parts=PARTS,
                   progress: Callable[[float, str], None] | None = None) -> dict:
    """The layouts of `project` (those in `known`, id -> (key, result), kept), its plant (the strings proposed or the
    designer's), then the plan at `path`: what both interfaces run, the window in a job, the Quick one in its process."""
    from meridiana.app import jobs
    from meridiana.app.platform import log
    from meridiana.core.energy import plant as plant_model
    results, _keys, _laid = jobs.layout_of(project, known or {})
    plant = None
    try:
        plant = plant_model.wired(project, results, keep_empty=True)
    except Exception as error:              # noqa: BLE001  the strings are a part: the plan goes without them
        log.complain("dxf strings", error)
    return export(project, results, path, plant=plant, frame=frame, parts=parts, progress=progress)


def audit(path) -> list[str]:
    """What ezdxf's audit finds wrong in the file at `path`: [] for a clean file."""
    import ezdxf
    doc = ezdxf.readfile(str(path))
    auditor = doc.audit()
    return [f"{e.code}: {e.message}" for e in auditor.errors]
