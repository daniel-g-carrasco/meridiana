"""The colours of the plan and the 3D view: their own, the same in the light and the dark theme. The theme is for
the interface (windows, panels, fields, buttons, bars) and the buttons over the views; the drawing keeps the
colours it had before phase 2, made to be read (Daniel, 23/10/2026: «per tema intendevo sull'interfaccia e al
massimo in bottoni che ci sono in modellazione»; the 3D «sembra sempre notte» and the orange lines «a malapena si
vedono»). No Qt here.

- Over the orthophoto (PHOTO): the photo always darkened by a veil (VEIL, adjustable), the outlines light and
  saturated with a dark halo under them, a line of two tones that reads on a light roof and on a dark one.
- Without imagery the same dark ground and the same outlines as over the photo (Daniel, 23/10/2026: the dark
  grey of before as the default, so the drawing does not flip when the photo is taken away). PAPER, a light
  ground with dark outlines, stays for a preference to come.
- The line being drawn in the orange of before (9cc8314), with its halo: Daniel's screenshot of 23/10/2026, a
  line hardly seen on a light roof, is the case it is made for.
- The selection in a saturated tint of its own, apart from the warnings' amber, the errors' red and the blue of
  the sub-fields, with its outline marked; what is under the pointer in a lighter tint of it (FreeCAD colours
  them so, study 15, 3.3). The same in the plan and in 3D.
- The 3D view: the day sky, the ground, the walls and the roofs of before (mesh.py)."""

from __future__ import annotations

from . import theme_colors

class Annotation:
    """View geometry and annotations, in logical screen pixels (R685)."""
    STROKE = 1.5
    # the samples of every multisampled surface, Meridio's too: with 8 Intel's Direct3D 11 driver closed the
    # program at its first frame (07/12/2026); never more than 4 (tests/nucleo/test_msaa.py)
    SAMPLES = 4
    HALO_EXTRA = 2.0
    HALO_ALPHA = 0.14
    POINT = 4.5
    HIT_POINT = 10
    DASH_ON, DASH_OFF = 6.0, 4.0
    LABEL_SIZE = 11
    LABEL_SHRINK = 1
    LABEL_PAD = 1.5
    LABEL_GAP = 17
    WEIGHT = 400
    COUNT_HEIGHT, COUNT_PAD = 16, 4
    # where the plan's labels stand from their point (Plan/StringLabels.qml): LEADER_GAP from the point to the pill,
    # RING_STEP more than a pill's height for the second ring of places; a number's leader stops LEADER_SHORT from its
    # module's centre, a name's goes on to its string's first dot (its pin)
    LEADER_GAP, RING_STEP, LEADER_SHORT = 7.0, 4.0, 5.0
    # the strings in the 3D (R730, look B): a path in pixels at each point's depth, never under its real size in
    # metres; the + and - of the ends a little bolder; how far towards the camera, in pixels, so no face bites them
    STRING_PATH, STRING_PATH_M = 1.6, 0.012
    STRING_SIGN, STRING_SIGN_M = 1.6, 0.03
    STRING_LIFT = 4.0


class Strings3D:
    """The strings in the 3D (R730, look B chosen by Daniel 22/11/2026), in metres and shares: the modules of a string
    tinted in its colour, the path a darker shade of it, the jumps dashed, a small + and - in the end modules."""
    LIFT = 0.04                 # the path over the modules' faces, along their normals
    DASH, GAP = 0.30, 0.18      # a jump's dashes
    SIGN = 0.22                 # across the + and the -
    DARK = 0.45                 # the path: the string's tint this much as bright
    TINT = 0.7                  # the share of the string's tint in its modules' colour
    PLUS, MINUS = (0.86, 0.16, 0.16), (0.08, 0.09, 0.11)


class StringLines:
    """The strings' lines as the plan draws them (R496), in logical pixels: the string's colour taken towards white by
    LIGHT, WIDTH wide (CHOSEN for the string chosen) over a dark HALO HALO_EXTRA pixels wider. The 3D with the sun
    map on (R776; Daniel 28/11/2026: no dark outline, «non troppo più spessi»): the lines and the + and - of the ends
    MAP_WIDTH wide, no halo, in the string's own colour (lightened, without the halo they were lost on the map's light
    classes)."""
    WIDTH, CHOSEN = 2.5, 4.5
    LIGHT = 0.55
    HALO, HALO_EXTRA = "#0a0c10c8", 3.0
    MAP_WIDTH = 2.0             # between Annotation.STRING_PATH (the 3D with the map off) and WIDTH (the plan's)

    @staticmethod
    def light(colour: str) -> str:
        """A string's colour as its line takes it: LIGHT of the way towards white."""
        return "#" + bytes(round((1 - StringLines.LIGHT) * int(colour[i:i + 2], 16) + StringLines.LIGHT * 255)
                           for i in (1, 3, 5)).hex()


VEIL = 0.40                     # how much the orthophoto is darkened by default (0 none, 1 black)
VEILS = (0.0, 0.2, 0.4, 0.6, 0.8)

SELECT = "#ff38c8"              # the selection of what has no kind of its own (a measure, a point)
HOVER = "#ff8adb"               # what a click would select: the same, lighter

# the exclusions' outline in their kind's pink, not the errors' red (R67)
# each kind of object its colour (R67; Daniel, 24/10/2026): the selection and what is under the pointer take it,
# in the plan, in 3D and in the project's tree (KIND_UI, on the panels' light and dark floors). Violet the buildings
# and a lighter violet their pitches, the blue of the sub-fields and of what is laid in them, a pink the exclusions:
# none is a status colour (the traffic light's green, yellow, red stay for the checks) nor the modules' navy
KIND = {"building": "#b48cff", "pitch": "#d2b4ff", "subfield": "#4fb4ff", "row": "#4fb4ff", "module": "#4fb4ff",
        "modules": "#4fb4ff", "exclusion": "#ff5fa2", "prop": "#36c9c0"}       # R269: a teal the 3D objects
KIND_HOVER = {"building": "#d6c2ff", "pitch": "#e6d6ff", "subfield": "#9bd4ff", "row": "#9bd4ff",
              "module": "#9bd4ff", "modules": "#9bd4ff", "exclusion": "#ff9fc6", "prop": "#8be3dd"}
KIND_UI = {"building": ("#7a4fd1", "#c4a6ff"), "pitch": ("#9b6be0", "#d2b4ff"),
           "subfield": ("#1d6fd6", "#6db6ff"), "exclusion": ("#c2306f", "#ff7fb6"), "prop": ("#0f7f78", "#5fd8cf")}


def kind_colour(kind: str, hover: bool = False) -> str:
    """The plan's and the 3D view's colour of a kind of object, for the selection or for what is under the pointer."""
    return (KIND_HOVER if hover else KIND).get(kind, HOVER if hover else SELECT)


def kind_ink(kind: str, dark: bool) -> str:
    """A kind's colour on the panels (the tree's icons): readable on their light or dark floor."""
    pair = KIND_UI.get(kind)
    return pair[1 if dark else 0] if pair else ""

# over the veiled orthophoto: the colours before phase 2 (commit 9cc8314), the outlines a little lighter and more
# saturated, each over a dark halo
PHOTO = {"bg": "#2b2f33", "bld_stroke": "#fff4dc", "bld_fill": "#f2efe628", "pitch": "#ffa552",
         "sub_stroke": "#56b8ff", "sub_fill": "#5ab0ff23", "exclusion": "#ff5fa2", "module": "#192d5a",
         "module_line": "#c6cbd6", "guide": "#7fd4ff", "halo": "#0b0d10e0", "sel": SELECT, "hover": HOVER,
         "draw": "#ffb000", "label_bg": theme_colors.OVERLAY["glass"], "label_fg": "#f2efe6", "prop": "#5fd8cf",
         "sweep_window": "#6fb6ff", "sweep_crossing": "#6fe39a"}      # R300: AutoCAD's blue and green

# without imagery: a light ground, the same outlines made dark enough for it, over a light halo
PAPER = {"bg": "#f3f1ec", "bld_stroke": "#3a352d", "bld_fill": "#3a352d10", "pitch": "#c25a12",
         "sub_stroke": "#1d6fd6", "sub_fill": "#1d6fd614", "exclusion": "#c2306f", "module": "#1f3352",
         "module_line": "#c6cbd6", "guide": "#2e6fb0", "halo": "#ffffffe0", "sel": "#c814b4", "hover": "#cc4cc0",
         "draw": "#b85c00", "label_bg": "#1e1c19e6", "label_fg": "#f8f7f4", "prop": "#0f7f78",
         "sweep_window": "#1d6fd6", "sweep_crossing": "#178a4a"}


def _critical_on(ground: str, lighter: bool) -> str:
    """The traffic light's red (theme_colors.STATUS) moved in lightness until it reads on `ground` at 4.5:1, as the
    errors' red of the theme does on a field (`danger`): lighter on a dark ground, darker on a light one."""
    L, C, h = theme_colors.lch(theme_colors.STATUS["critical"])
    red = theme_colors.hex_of(L, C, h)
    while theme_colors.contrast(red, ground) < 4.5 and 0.2 < L < 0.95:
        L += 0.01 if lighter else -0.01
        red = theme_colors.hex_of(L, C, h)
    return red


# R344: what a sweep with Shift takes out of the selection: the rectangle, the lasso, the modules lit and the sign
# beside the pointer, in that red
PHOTO["sweep_remove"] = _critical_on(PHOTO["bg"], lighter=True)
PAPER["sweep_remove"] = _critical_on(PAPER["bg"], lighter=False)


WORLD = {"ocean": "#263943", "land": ("#52665b", "#5c6858", "#4e6261"), "border": "#a0aa98",
         "graticule": "#78909c35", "label": "#f2efe6", "label_halo": "#14161ae0"}

# the 3D view: the day sky (a gradient around 9cc8314's #cfe0ec), the ground without imagery, the colours of
# mesh.py; the selection tints what it is and outlines it, what is under the pointer is outlined lighter
D3 = {"sky_top": "#a9c9e3", "sky_bottom": "#e4edf3", "ground": "#9fae93", "select": SELECT, "hover": HOVER,
      "pivot": "#7dff6a", "pivot_halo": "#0b0d10",
      # the gizmo of Move and Rotate (task 16b): East red, North green, up and the turn about it blue, as every
      # program has them (study 16, B3), the handle under the pointer in yellow, over a dark halo
      "gizmo_x": "#ff5a52", "gizmo_y": "#5ad66e", "gizmo_z": "#5b8cff", "gizmo_hot": "#ffd84a",
      "gizmo_halo": "#0b0d10",
      # the corners of a roof with Move (R303): white, the one under the pointer as a hot handle, the one taken as the
      # selection; a dark edge, on any colour of roof
      "vertex": "#ffffff", "vertex_hot": "#ffd84a", "vertex_on": SELECT, "vertex_edge": "#0b0d10",
      # R603: an imported IFC model's true geometry in the sun (View3D/context.frag): a face in the sun's shadow, or
      # turned away from the sun, keeps light_shade of its CAD light, a face in the sun light_shade + light_sun
      # (1 = the look with the shadows off: the file's colours, the glass blue, no white burnt)
      "light_shade": 0.54, "light_sun": 0.50,
      # R745: the sun's shadows (View3D/Viewport.qml). The bias is Qt Quick 3D's offset of the shadow test in scene
      # units, metres: 1 m let the lawn within a metre of a module along the sun's ray count as lit, and the shadow of
      # an east-west field (0.15-0.55 m off the ground) was 0-71 % of the geometric one. The softness (PCF)
      # spreads the edge by about its radius in the shadow map: kept small, the edge sharp without steps. 0.1 m: below
      # 0.05 m a flat roof under a low sun shows shadow acne (test_ifc_ombra_r603), and up to 0.2 m the east-west
      # shadow keeps within 1-2 cm of the geometric one (test_ombre_est_ovest_r745).
      "shadow_factor": 75, "shadow_bias": 0.1, "shadow_pcf": 0.05}
# their marks, in pixels: what takes a press is wider (gizmo.VERTEX_TOLERANCE)
VERTEX_MARK = dict(idle=Annotation.HIT_POINT - 2, hot=Annotation.HIT_POINT, on=Annotation.HIT_POINT)

# the 3D pictures of the report (ui/report_3d.py): the same scene on paper, light and neutral, the modules in a dark
# warm grey so that they stand out without the blue of before (R460, report_typst/look.py), the edges of the
# buildings drawn as thin lines, as an axonometric drawing has them
D3_PAPER = {"background": "#ffffff", "ground": "#ffffff", "wall": "#ebe8e2", "roof_flat": "#d8d5cf",
            "roof": "#d9b9a8", "module": "#4a4743", "obstacle": "#c2beb6", "tree": "#b5c7a8", "edge": "#7d786f"}

# the pivot's cross-hair in 3D (task 16g, study 16 G): a lime green that nothing else on the plan or in 3D has, over a
# dark halo (flat bands under the tubes) drawn this opaque. The cross-hair belongs to the drawing, so it keeps the
# same colours in both themes (R16).
PIVOT_HALO_OPACITY = 0.7
GIZMO_HALO_OPACITY = 0.75

# R35 (Daniel, 23/10/2026: «diamo un buono spessore a tutto»): the widths of the plan's strokes in logical pixels
# (the pens are cosmetic, the same at every zoom), from the 1-2 px of before to about 2-2.5, the selection and
# what is under the pointer thicker still; "halo" is what the halo adds around each stroke. The screenshots of
# 23/10/2026 (meridiana-prove/ux-2026-10-23) are the starting point.
WIDTHS = dict.fromkeys(("building", "pitch", "exclusion", "subfield", "module_line", "guide", "select",
                        "select_module", "hover", "draw", "measure", "side", "sweep"), Annotation.STROKE)
WIDTHS.update(halo=Annotation.HALO_EXTRA, select_halo=Annotation.HALO_EXTRA)

# R67 (24/10/2026, «troppo pesanti»): the selection 2.6 px over a halo of 2 more (it was 3.4 over 3), its veil
# inside lighter
# R617 (Daniel 14/11/2026: «unifica pure»): "hover" is what is under the pointer (SelectionOverlay, over a halo of
# "select_halo"; it was drawn 1.8 by hand), "side" the side lit (the plan's pills and the Properties, the dialogs'
# preview, the side a command takes: they were 5, 5, 2 and 3 by hand), "sweep" the outline of a window or a lasso
# being drawn (SelectionOverlay, 1.3 by hand). Their scale is gui/style/design.Highlight.
# The veils inside a highlight, of 255: a selected object, the modules lit, the modules a sweep takes, the objects a
# sweep takes and its own rectangle or lasso
FILLS = {"object": 30, "module": 110, "swept": 150, "sweep": 56}
# the ribbons that outline the selection and what is under the pointer in 3D, pixels (ui/view3d.py)
# R360 (Daniel, 03/11/2026: «È troppo spessa»): they were 4.0 and 3.0, measured 6.5 px across on a shed that fills the view
# (perspective and the square tube's corners make it read wider than it is). These read as the plan's 2.6 px (WIDTHS).
RIBBONS = dict.fromkeys(("select", "hover"), Annotation.STROKE)
RIBBON_HALO = Annotation.STROKE + Annotation.HALO_EXTRA       # the selection's tube with its dark edge: on a light roof its tint alone would not read


def plan(imagery: bool) -> dict:
    """The plan's colours: the dark ground and its outlines, with imagery under it or not."""
    del imagery                 # the light PAPER is not chosen by it yet: a preference may, one day
    return dict(PHOTO)


def veil(strength: float) -> str:
    """The veil over the orthophoto as "#rrggbbaa": black, `strength` opaque."""
    a = round(255 * min(1.0, max(0.0, strength)))
    return f"#000000{a:02x}"


def veiled(colour: str, strength: float) -> str:
    """A colour of the photo as it shows under the veil."""
    return theme_colors.mix(colour[:7], "#000000", min(1.0, max(0.0, strength)))


def tinted(colour, t: float, towards: str = SELECT) -> tuple[float, float, float]:
    """A colour of the 3D scene (0-1 floats, mesh.py) taken towards `towards` (the selection's tint) by `t`, in
    sRGB."""
    hot = [int(towards[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(float(c + (h - c) * t) for c, h in zip(colour, hot, strict=True))
