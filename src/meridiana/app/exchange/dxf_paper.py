"""Shared drawing language for DXF paper space. Model values never enter this module as paper lengths."""

from __future__ import annotations

import math
import re

from meridiana.app.interface import north_sign
from meridiana.app.report.look import STYLE
from meridiana.app.view.viewaids import scale_bar
from meridiana.i18n import number

from .dxf_pages import A0, A4, DIVIDER, EDGE, INNER, STAMP_TOP

GRAPHICS = "TAV-GRAFICA"
TEXT = "TAV-TESTI"
MEASURE = "TAV-QUOTE"
NOTES = "TAV-RICHIAMI"
BORDER = "TAV-CORNICE"
STAMP = "TAV-CARTIGLIO"
VIEWS = "NP-FINESTRE"
TITLE = "MD-Titoli"
BODY = "MD-Testo"
CODE = "MD-Sigle"
DIM = "MD-Quote"
LEADER = "MD-Nota"
LOCATOR = "MD-Settore"
DETAIL = "MD-Rinvio"
FACES = {TITLE: "strong", BODY: "regular", CODE: "table_strong", DIM: "mono"}


def setup(doc):
    from ezdxf.colors import BYLAYER, encode_raw_color
    from ezdxf.render.arrows import ARROWS
    doc.header["$DIMASSOC"] = 1
    doc.header["$LWDISPLAY"] = 1
    doc.header["$PSLTSCALE"] = 1
    from meridiana.app.report.editable import FONT_FILES
    for name, face in FACES.items():
        family, file = FONT_FILES[face]
        doc.styles.add(name, font=file).set_extended_font_data(family)
    for name, role, weight in ((VIEWS, "faint", 13), (TEXT, "ink", 18), (GRAPHICS, "accent", 20),
                               (BORDER, "accent", 18), (STAMP, "ink", 30), (NOTES, "accent", 20),
                               (MEASURE, "txt2", 18)):
        layer = doc.layers.add(name, color=7, lineweight=weight, plot=name != VIEWS)
        layer.dxf.true_color = int(STYLE[role][1:], 16)
    ARROWS.create_block(doc.blocks, "")
    for name, family in ((LEADER, BODY), (LOCATOR, CODE), (DETAIL, CODE)):
        style = doc.mleader_styles.new(name)
        style.dxf.update(dict(content_type=2, leader_type=1,
                              text_style_handle=doc.styles.get(family).dxf.handle,
                              leader_linetype_handle=doc.linetypes.get("Continuous").dxf.handle,
                              char_height=3.5, leader_lineweight=20, leader_line_color=encode_raw_color(BYLAYER),
                              text_color=encode_raw_color(BYLAYER), text_angle_type=1,
                              text_left_attachment_type=2, text_right_attachment_type=2,
                              has_landing=1, has_dogleg=1, dogleg_length=5, landing_gap_size=2, arrow_head_size=2.4,
                              scale=1, is_annotative=0))
    doc.header["$TEXTSTYLE"] = BODY
    _frame(doc)


def path(space, points, layer=GRAPHICS, *, weight=None, closed=False, role=None):
    attrs = {"layer": layer}
    if weight:
        attrs["lineweight"] = weight
    if role:
        attrs["true_color"] = int(STYLE[role][1:], 16)
    return space.add_lwpolyline(points, close=closed, dxfattribs=attrs)


def label(space, point, text, height=3.5, style=BODY, align="LEFT", width=None, layer=TEXT):
    from ezdxf.enums import TextEntityAlignment
    from ezdxf.tools.text_size import text_size
    # Single line, including user-entered project and drawing names.
    value = " ".join(str(text).split())
    if not value:
        return
    e = space.add_text(value, height=height, dxfattribs={"layer": layer, "style": style})
    if width:
        length = text_size(e).width
        if length > width:
            keep = max(1, int(len(value) * width / length) - 2)
            e.dxf.text = value[:keep] + "..."
            while keep > 1 and text_size(e).width > width:
                keep -= 1
                e.dxf.text = value[:keep] + "..."
    e.set_placement(point, align=getattr(TextEntityAlignment, align))
    return e


def _frame(doc):
    corner = (DIVIDER, STAMP_TOP)
    width, height = A0
    right = DIVIDER + A4[0]
    frame = doc.blocks.new("MD_SQUADRATURA_A0")
    for gap, weight in ((EDGE, 18), (INNER, 30)):
        path(frame, [(DIVIDER, gap), (gap, gap), (gap, height-gap), (width-gap, height-gap),
                     (width-gap, STAMP_TOP)], "0", weight=weight)
    stamp = doc.blocks.new("MD_CARTIGLIO_A4")
    path(stamp, [(DIVIDER, EDGE), (right, EDGE), (right, STAMP_TOP)], "0", weight=18, role="accent")
    path(stamp, [(right, STAMP_TOP), corner, (DIVIDER, EDGE)], "0")
    path(doc.blocks.new("MD_RIPARTIZIONI"), [corner, (DIVIDER, height - INNER)], "0", weight=25)


def page(doc, name, first):
    if first:
        doc.layouts.rename("Layout1", name)
        sheet = doc.layout(name)
    else:
        sheet = doc.layouts.new(name)
    sheet.page_setup(size=A0, scale=(1, 1), name="ISO_full_bleed_A0")
    sheet.query("VIEWPORT[id==1]").first.dxf.layer = "0"
    sheet.print_lineweights(True)
    sheet.draw_viewports_first(True)
    sheet.use_plot_styles(False)
    sheet.set_plot_type(5)
    sheet.dxf_layout.dxf.extmin = EDGE, EDGE, 0
    sheet.dxf_layout.dxf.extmax = A0[0] - EDGE, A0[1] - EDGE, 0
    for block, layer in (("MD_SQUADRATURA_A0", BORDER), ("MD_CARTIGLIO_A4", STAMP),
                         ("MD_RIPARTIZIONI", GRAPHICS)):
        sheet.add_blockref(block, (0, 0), dxfattribs={"layer": layer})
    return sheet


def compass(sheet, x, y, turn):
    """The project's true north, also for the rotated drawing frame."""
    name = "MD_NORD"
    if name not in sheet.doc.blocks:
        b = sheet.doc.blocks.new(name)
        size = north_sign.PAPER_MM
        for sign, fill in ((north_sign.SOUTH, 0xffffff), (north_sign.NORTH, int(STYLE["ink"][1:], 16))):
            points = [((int(a)/north_sign.BOX - .5)*size, (.5 - int(z)/north_sign.BOX)*size)
                      for a, z in re.findall(r"([0-9]+),([0-9]+)", sign)]
            b.add_solid(points, dxfattribs={"layer": "0", "true_color": fill})
            path(b, points, "0", weight=round(north_sign.PAPER_LINE_MM*100), closed=True)
    sheet.add_blockref(name, (x, y), dxfattribs={"layer": GRAPHICS, "rotation": math.degrees(turn)})
    u, v = north_sign.letter_point(x, -y, north_sign.PAPER_MM, -math.degrees(turn))
    label(sheet, (u, -v), "N", north_sign.PAPER_LETTER_MM, TITLE, "MIDDLE_CENTER")


def bar(sheet, x, y, ratio):
    name = f"MD_SCALA_1_{ratio}"
    if name not in sheet.doc.blocks:
        b = sheet.doc.blocks.new(name)
        length, w = scale_bar(ratio/1000, 106)
        for i in (0, 2):
            a = i*w/4
            b.add_solid([(a, 0), (a+w/4, 0), (a, 2.4), (a+w/4, 2.4)], dxfattribs={"layer": "0"})
        path(b, [(0, 0), (w, 0), (w, 2.4), (0, 2.4)], "0", closed=True, weight=18)
        for i in (0, 1, 2):
            z = i*w/2
            path(b, [(z, -1), (z, 3)], "0", weight=18)
            value = i*length/2
            if not value.is_integer():
                continue
            text = number(value, 0)
            label(b, (z, 5), text + (" m" if i == 2 else ""), 3.5, DIM, "CENTER", layer="0")
    sheet.add_blockref(name, (x, y), dxfattribs={"layer": MEASURE})


def viewport(sheet, rect, centre, n, unit, hide=()):
    x, y, w, h = rect
    view = sheet.add_viewport((x+w/2, y+h/2), (w, h), centre, h*n*unit/1000,
                              status=len(sheet.query("VIEWPORT"))+1, dxfattribs={"layer": VIEWS, "flags": 16384})
    for layer in hide:
        view.freeze(layer)
    return view


def project(view, point):
    """Paper position from the actual CAD window, also in UTM and rotated imports."""
    return tuple(view.get_transformation_matrix().transform(point))[:2]


def circuit_tag(sheet, view, corners, text, layer, devices):
    """Place a readable key just inside one panel of each circuit, even on rotated roofs."""
    from ezdxf.math import Vec2
    from ezdxf.enums import TextEntityAlignment
    a, b, c, d = (Vec2(project(view, q)) for q in corners)
    u, v = b-a, d-a
    if u.magnitude < v.magnitude:
        u, v = v, u
    if u.magnitude < 1 or v.magnitude < 1:
        return
    # Prefer the short edge: for portrait rows this reads horizontally away
    # from the terminals. Only turn the tag if it would otherwise be too small.
    if .76 * v.magnitude / len(text) >= 2.4:
        u, v = v, u
    mid = (a+c) * .5
    # Single optimizers sit off centre. Pick the side with the largest clearance
    # to the projected symbols without repeating the optimizer placement rules.
    transform = view.get_transformation_matrix()
    obstacles = [(Vec2(transform.transform(ref.dxf.insert)), abs(ref.dxf.xscale) * view.get_scale() * .71)
                 for ref in devices]

    def clearance(point):
        return min((max(abs((p-point).dot(axis))-dx.magnitude,
                        abs((p-point).det(axis))-dy.magnitude)-radius for p, radius in obstacles), default=0)

    # On a small panel a long code may read along the long edge. If neither
    # side is clear, turn the text before reducing its height. An external
    # leader is preferable to a white mask over an electrical symbol.
    for factor in (1., .85):
        for along, across in ((u, v), (v, u)):
            angle = (along.angle_deg+90) % 180 - 90
            height = min(3.5, .76*along.magnitude/len(text),
                         .27*abs(along.det(across))/along.magnitude) * factor
            if height < 1.8:
                continue
            axis = Vec2.from_deg_angle(angle)
            dx, dy = axis * (.59 * len(text)*height), axis.orthogonal() * (.67*height)
            pos = max((mid-across*.295, mid+across*.295), key=clearance)
            if clearance(pos) >= 0:
                break
        else:
            continue
        break
    else:
        leader(sheet, mid, mid+Vec2(12, 12), text, DETAIL, layer=layer)
        return
    sheet.add_solid([pos-dx-dy, pos+dx-dy, pos-dx+dy, pos+dx+dy],
                    dxfattribs={"layer": layer, "true_color": 0xffffff})
    tag = sheet.add_text(text, height=height, rotation=angle,
                         dxfattribs={"style": CODE, "layer": layer, "true_color": int(STYLE["ink"][1:], 16)})
    tag.set_placement(pos, align=TextEntityAlignment.MIDDLE_CENTER)


def leader(sheet, target, elbow, text, style=LEADER, *, layer=NOTES):
    from ezdxf.math import Vec2
    from ezdxf.render import mleader
    obj = sheet.add_multileader_mtext(style, dxfattribs={"layer": layer})
    obj.set_arrow_properties()
    obj.quick_leader(text, Vec2(target), Vec2(elbow)-Vec2(target),
                     connection_type=mleader.HorizontalConnection.middle_of_text)
    obj.multileader.dxf.property_override_flags = 0
    obj.multileader.update_proxy_graphic()


def _dim_style(sheet, ratio, total):
    from ezdxf.render.arrows import ARROWS
    name = f'MD-{"Totale" if total else "Parziale"}-1_{ratio}-m'
    if name not in sheet.doc.dimstyles:
        s = sheet.doc.dimstyles.new(name, dxfattribs=dict(
            dimtxsty=DIM, dimscale=1, dimlfac=ratio/1000, dimlunit=2, dimdec=3 if ratio <= 50 else 2,
            dimdsep=44, dimzin=0, dimtxt=3.5, dimexo=2, dimexe=2, dimgap=1.6, dimtad=1,
            dimtih=0, dimtoh=0, dimlwd=18, dimlwe=13, dimasz=3, dimfxlon=1, dimfxl=12))
        s.set_arrows(blk=ARROWS.oblique)
    return name


def _spans(panels, axis, unit):
    """Merge subdivisions within the same row. Only dimension physically separate banks."""
    spans = []
    for a, b in sorted((p.box.low[axis], p.box.high[axis]) for p in panels):
        if not spans or a - spans[-1][1] > .25 * unit:
            spans.append([a, b])
        else:
            spans[-1][1] = max(spans[-1][1], b)
    if 1 < len(spans) <= 12:
        yield from spans


def dimensions(sheet, view, bounds, ratio, panels, unit):
    """Overall extents above and right, occupied widths and heights below and left."""
    def measure(a, b, axis, offset, total):
        if b[axis] - a[axis] < 35:
            return
        base = (a[0] + axis*offset, a[1] + (1-axis)*offset)
        obj = sheet.add_linear_dim(base, a, b, angle=90*axis, dimstyle=_dim_style(sheet, ratio, total),
                                   dxfattribs={"layer": MEASURE})
        obj.render()

    x, y = project(view, bounds.low)
    u, v = project(view, bounds.high)
    measure((x, v), (u, v), 0, 10, True)
    measure((u, y), (u, v), 1, 10, True)
    for axis in (0, 1):
        for lo, hi in _spans(panels, axis, unit):
            a, b = list(bounds.low), list(bounds.low)
            a[axis], b[axis] = lo, hi
            measure(project(view, a), project(view, b), axis, -12, False)
