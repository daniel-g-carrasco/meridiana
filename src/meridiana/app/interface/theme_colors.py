"""The theme's colours computed from one chosen colour (the seed), as study 13 section 12 describes and
docs/studio/13-colori/colori.js computes: the same algorithm, number for number.

Everything is in OKLCH, where the lightness L is the one the eye perceives: the accent, the selection, the
selected module and the assistant keep the seed's hue h (the assistant takes the opposite one) and change only
L and the chroma C, until the contrasts hold. A derived colour may not sit closer than 0.15 in OKLab to a status
colour (warning, critical, good): it is moved away in small steps, darker in the light theme, lighter and less
vivid in the dark one, and the report says so.

The backgrounds ("fondi" in the study) are three: "meridiana" (lime and night, section 7, given by the caller
as the base tokens), "tinted" (greys barely tinted by the seed, "Dal colore") and "grey" (neutral, "Grigi").
Three floors (study 17, A): the window, the panels (the cards the panels are, 1.12:1 from the window in the
light theme) and the view; over them `card` (study 17, C.5: in the dark theme a white veil over the panel),
`field` (the tonal veil of fields and buttons) and `field_line` (a border at 3:1 or more, WCAG 1.4.11).

Colours are "#rrggbb" strings; a translucent one is "#rrggbbaa", the CSS order the study uses: Qt reads eight
digits as "#aarrggbb", so the window converts them with `qt_hex`.

No Qt here: the window's theme (ui/theme.py, still to come) builds its palette and style sheet from these."""

from __future__ import annotations

import copy
import functools
import math
from dataclasses import dataclass

STATUS = {"warning": "#fab219", "critical": "#d03b3b", "good": "#0ca30c"}
NEAR = 0.15                     # the least OKLab distance from a status colour (study 13, 12.3)
BACKGROUNDS = ("meridiana", "tinted", "grey")

# The second colour of the Phosphor Duotone icons (the template's kit, docs/30-icone.md; Daniel 22/11/2026): "neutral"
# (the default, Daniel's values of 22/11/2026 night: a warm grey on the light theme, a neutral grey on the dark one),
# "warm", an ochre that goes with the cream backgrounds. One colour and one opacity for every icon: the layer stands at
# 1.2:1 or more from the backgrounds, the stroke at 4.5:1 or more over it.
ICON_DUO = {"neutral": {"light": "#b0a99e", "dark": "#626262"}, "warm": {"light": "#c4793a", "dark": "#c8945f"}}
ICON_DUO_OPACITY = 0.3
# The stroke of the icons (Daniel 22/11/2026, «portare il colore primario su tinte un po' più soft»): "soft", a tone
# towards the second colour (the default), or "full", the text's. Soft stands at 4.5:1 or more on every background and
# at 2.5:1 or more from the disabled grey.
ICON_INK = {"neutral": {"light": "#544f48", "dark": "#c9c9c9"}, "warm": {"light": "#5a4636", "dark": "#dfcdb8"}}
ICON_INKS = ("soft", "full")


def icon_duo(choice: str, dark: bool) -> str:
    """The icons' second colour, its opacity as the alpha (#rrggbbaa)."""
    return ICON_DUO[choice]["dark" if dark else "light"] + bytes([round(ICON_DUO_OPACITY * 255)]).hex()


def icon_ink(ink: str, duo: str, dark: bool, text: str) -> str:
    """The icons' stroke: the soft tone of the second colour `duo`, or the `text` when `ink` is "full"."""
    return text if ink == "full" else ICON_INK[duo]["dark" if dark else "light"]

# The ready-made colours of section 12.1, besides the system's own. Bronze is the one the program starts with.
PRESETS = {
    "bronze": "#8b5a12", "terracotta": "#a4482b", "olive": "#5f6b1f", "forest": "#2f6b4f", "petrol": "#1f6a7a",
    "blue": "#2a5ea8", "indigo": "#5b4bb0", "plum": "#8a3a6e", "graphite": "#4a4f57",
}
DEFAULT_SEED = PRESETS["bronze"]

# Meridiana's own backgrounds and text (study 13, section 7), the base of the "meridiana" backgrounds.
MERIDIANA_LIGHT = {
    # the floors of the mockups Daniel chose (study 17, 23/10/2026; back to them on 24/10/2026, «riprodurre
    # fedelmente»): the cards stand apart by their line and their shadow, not by a darker window
    "window": "#f2f1ed", "panel": "#f8f7f4", "view": "#ffffff", "line": "#d9d5cc", "line_soft": "#e8e5de",
    "text": "#1e1c19", "text2": "#514c44", "muted": "#6f685d", "header": "#f2f1ed", "card": "#ffffff",
    "plan": {"bg": "#fbfaf8", "bld_stroke": "#3a352d", "bld_fill": "#3a352d0d", "ink": "#3a352d",
             "label_bg": "#1e1c19e6", "label_fg": "#f8f7f4"}, "d3": {}, "chart": {},
}
MERIDIANA_DARK = {
    # neutral greys with clear steps between the floors (Daniel, 24/10/2026: «in scala di grigi con un maggior
    # contrasto tra i vari colori»): the window under the cards, the cards, the views and the fields between them
    "window": "#151515", "panel": "#252525", "view": "#1c1c1c", "line": "#404040", "line_soft": "#333333",
    "text": "#ededed", "text2": "#c4c4c4", "muted": "#9b9b9b", "header": "#151515", "card": "#252525",
    "plan": {"bg": "#1c1c1c", "bld_stroke": "#d6d6d6", "bld_fill": "#d6d6d60d", "ink": "#d6d6d6",
             "label_bg": "#0e0e0ee6", "label_fg": "#ededed"}, "d3": {}, "chart": {"surface": "#1c1c1c"},
}
# What does not change with the chosen colour nor with the backgrounds (study 13, 12.2): the modules, the
# selection's halo and the guides on the plan, the sky, the ground, the walls and the pitches in 3D.
FIXED_LIGHT = {
    "plan": {"module": "#1f3352", "halo": "#ffffff", "guide": "#2e6fb0"},
    "d3": {"sky_top": "#dde7f0", "sky_bottom": "#f6f2ea", "ground": "#d6d0bf", "wall": "#f0ebe1", "roof": "#b5643f",
           "roof_flat": "#b8b5b0", "module": "#1f3352", "obstacle": "#8f9299", "tree": "#4f7845"},
}
FIXED_DARK = {
    "plan": {"module": "#1d3152", "halo": "#0b0d10", "guide": "#8ab4f8"},
    "d3": {"sky_top": "#0f141c", "sky_bottom": "#1f2a3a", "ground": "#23272a", "wall": "#d6d0c4", "roof": "#9a5a3e",
           "roof_flat": "#9c9994", "module": "#1d3152", "obstacle": "#7d8088", "tree": "#3e5f37"},
}
# the warning's yellow is 1.8:1 on white: a mark alone on a light background takes a darker ochre (study 13, 3.1)
WARNING_INK = "#b07a00"
# R21-F3: the signs drawn over the plan, the map and the 3D view (the pills and labels, the compass, the scale, the
# map's notice, the pointer's sign, the legend, the sweeps, the hover of the objects, the 3D handles): dark glass and
# light ink in both themes, because what lies under them is an orthophoto or a map, not the theme's floor. They are
# the values the QML had written in by hand (07/11/2026), now in one place: Theme.colors.overlay.
OVERLAY = {
    # R555 (1) (Daniel 08/11/2026: «bussola, scala, coordinate, origine della mappa e tutte le pillole sovrapposte alla
    # mappa e al 3D: stesso sfondo con la stessa trasparenza»): one ground for everything written over a view, the
    # pills and labels of the plan and of the 3D (OverlayField, PlanSymbol, CheckMark, the views' Pill), the scale, the
    # pointer's coordinates, the compass, the map's notice and credit, the legends; the plan's label_bg is this one
    # (view_colours.PHOTO). Before: four grounds, 55 % (compass, notice), 78 % (pills), 78 % darker (legends), 90 %
    # warmer (the views' Pill), and a full one under the credit.
    "glass": "#14161ac8",
    "glass_line": "#14161a99",      # the scale bar's outline
    "glass_solid": "#14161a",       # the outline of the map's texts
    "legend_line": "#0a0c10",       # the outline of a swatch in the plan's legend
    "pill_ink": "#f8f7f4",          # the views' pill's ink (Plan/ViewPill)
    "ink": "#f2efe6", "white": "#ffffff",
    "badge": "#1e1c19",             # the count's badge on a mark
    "wire_3d": "#f2b333", "optimizer_3d": "#1a1f29",
    "halo": "#0b0d10e0", "halo_solid": "#0b0d10",           # view_colours.PHOTO halo
    "hover": "#ffffff26", "press": "#ffffff40",             # a button on the map
    "shade": "#00000065",           # the plan outside the site
    "pick": "#4fc3ff", "add": "#9bd4ff", "remove": "#ff6b70", "remove_3d": "#d34c50",
    "sweep_window": "#6fb6ff", "sweep_crossing": "#6fe39a", "sweep_fill": "#6366f120",
    "select": "#ff38c8",            # view_colours.SELECT
    "module": "#192d5a", "module_line": "#c6cbd6",         # the modules drawn on the plan
    "ocean": "#263943", "blank": "#2b2f33", "border": "#a0aa98", "graticule": "#78909c35",   # the world map
    "string_none": "#888888",       # a string without its tint yet
}
# R21-F3: over the views too, the object under the pointer and the 3D handles (groups of their own: a token is one level deep)
HOT = {"building": "#d6c2ff", "pitch": "#e6d6ff", "subfield": "#9bd4ff", "module": "#9bd4ff",
       "exclusion": "#ff9fc6", "prop": "#8be3dd"}      # the object under the pointer
GIZMO = {"x": "#ff5a52", "y": "#5ad66e", "z": "#5b8cff", "hot": "#ffd84a", "handle": "#7dff6a"}
# The sun map (study 45, chapter 9, decision 3): six shades for the six classes of each scale, from the shade (0, dark) to
# the sun (5, light), so that a print in grey keeps the order; amber (the "full" variant of sheet 7) is the default,
# viridis and cividis are the ones the settings offer (matplotlib's, sampled at six even steps). Beside them the tiles
# under an obstacle (hatched: their ground and their lines) and the veil over a map «to be updated». The same in both
# themes, as the plan's colours over a photo: Theme.colors.sun_map in the Quick, and the images of the map
# (gui/backend/plan_map.py) and the 3D read the same dict.
SUN_SCALES = {
    "amber": ("#1b1035", "#5a1f4f", "#a23a3a", "#dd7a22", "#f6c544", "#ffe98a"),
    "viridis": ("#440154", "#414487", "#2a788e", "#22a884", "#7ad151", "#fde725"),
    "cividis": ("#00224e", "#35456c", "#666970", "#948e77", "#c8b866", "#fee838"),
}
SUN_MAP = {f"{scale}_{i}": colour for scale, shades in SUN_SCALES.items() for i, colour in enumerate(shades)}
SUN_MAP.update(under="#f4f1ea", under_line="#3a352d", stale="#f4f1eab8")


def sun_tones(classes: int, sun_high: bool) -> list[int]:
    """The shade (0 dark .. 5 light) of each of `classes` classes in their order: for a quantity where more is more
    sun (kWh/m², hours) the first class is the darkest; for the loss the first class (0-2 %) is the lightest. Fewer
    than six classes take shades spread over the whole scale, so that the ends stay the scale's ends."""
    count = len(next(iter(SUN_SCALES.values())))
    if classes <= 1:
        return [count - 1]
    tones = [round(i * (count - 1) / (classes - 1)) for i in range(classes)]
    return tones if sun_high else tones[::-1]


# R21-F3: the colour of each kind of object in the lists (the project tree, the checks), light and dark theme
KIND_LIGHT = {"building": "#7a4fd1", "subfield": "#1d6fd6", "exclusion": "#c2306f", "prop": "#0f7f78"}
KIND_DARK = {"building": "#c4a6ff", "subfield": "#6db6ff", "exclusion": "#ff7fb6", "prop": "#5fd8cf"}


def _to_lin(c: float) -> float:
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _from_lin(c: float) -> float:
    return 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055


def _rgb(hex_: str) -> tuple[float, float, float]:
    h = hex_.lstrip("#")[:6]
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


@functools.lru_cache(maxsize=4096)
def lab(hex_: str) -> tuple[float, float, float]:
    """OKLab of an sRGB colour. Kept by its text: the strings' tints measure the same colours against each other
    thousands of times at the window's start (75 ms, R120)."""
    r, g, b = map(_to_lin, _rgb(hex_))
    l_ = math.cbrt(0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b)
    m = math.cbrt(0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b)
    s = math.cbrt(0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b)
    return (0.2104542553 * l_ + 0.793617785 * m - 0.0040720468 * s,
            1.9779984951 * l_ - 2.428592205 * m + 0.4505937099 * s,
            0.0259040371 * l_ + 0.7827717662 * m - 0.808675766 * s)


def lch(hex_: str) -> tuple[float, float, float]:
    """OKLCH of an sRGB colour: lightness 0-1, chroma, hue in degrees."""
    L, a, b = lab(hex_)
    return L, math.hypot(a, b), (math.atan2(b, a) * 180 / math.pi + 360) % 360


def _linear(L: float, C: float, h: float) -> tuple[float, float, float]:
    a, b = C * math.cos(h * math.pi / 180), C * math.sin(h * math.pi / 180)
    l_ = (L + 0.3963377774 * a + 0.2158037573 * b) ** 3
    m = (L - 0.1055613458 * a - 0.0638541728 * b) ** 3
    s = (L - 0.0894841775 * a - 1.291485548 * b) ** 3
    return (4.0767416621 * l_ - 3.3077115913 * m + 0.2309699292 * s,
            -1.2684380046 * l_ + 2.6097574011 * m - 0.3413193965 * s,
            -0.0041960863 * l_ - 0.7034186147 * m + 1.707614701 * s)


def _in_gamut(v) -> bool:
    return all(-0.0005 <= x <= 1.0005 for x in v)


def hex_of(L: float, C: float, h: float) -> str:
    """The sRGB colour of an OKLCH one; out of gamut, the chroma is cut (keeping L and h) until it fits."""
    c = C
    if not _in_gamut(_linear(L, c, h)):
        lo, hi = 0.0, c
        for _i in range(18):
            mid = (lo + hi) / 2
            if _in_gamut(_linear(L, mid, h)):
                lo = mid
            else:
                hi = mid
        c = lo
    # math.floor(x + 0.5): JavaScript's Math.round, not Python's round half to even
    return "#" + "".join(f"{math.floor(max(0.0, min(1.0, _from_lin(max(0.0, min(1.0, x))))) * 255 + 0.5):02x}"
                         for x in _linear(L, c, h))


def luminance(hex_: str) -> float:
    r, g, b = map(_to_lin, _rgb(hex_))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a: str, b: str) -> float:
    """The WCAG contrast ratio of two colours, 1 to 21."""
    x, y = luminance(a), luminance(b)
    return (max(x, y) + 0.05) / (min(x, y) + 0.05)


def distance(a: str, b: str) -> float:
    """The OKLab distance of two colours."""
    return math.dist(lab(a), lab(b))


def nearest_status(hex_: str) -> tuple[str, float]:
    """The status colour nearest to `hex_` and its distance."""
    best = ("", 9.0)
    for k, s in STATUS.items():
        d = distance(hex_, s)
        if d < best[1]:
            best = (k, d)
    return best


def protect(hex_: str, darker: bool) -> tuple[str, bool]:
    """The colour moved away from the status colours, darker (light theme) or lighter and less vivid (dark
    theme), in at most 14 steps; and whether it moved."""
    L, C, h = lch(hex_)
    out, n = hex_, 0
    while nearest_status(out)[1] < NEAR and n < 14:
        if darker:
            L, C = L - 0.03, C * 0.94
        else:
            L, C = min(0.97, L + 0.02), C * 0.8
        out = hex_of(L, C, h)
        n += 1
    return out, n > 0


def assistant(seed: str, dark: bool) -> tuple[str, bool]:
    """The assistant's colour: a role of its own (rule 3.6), the hue opposite to the seed's, L 0.42 in the light
    theme and 0.80 in the dark one, C 0.06, kept away from the status colours; and whether it was moved."""
    h = (lch(seed)[2] + 180) % 360
    return protect(hex_of(0.8 if dark else 0.42, 0.06, h), not dark)


@dataclass
class Report:
    """What the preview says about the derived colours: the contrasts, and whether Meridiana moved them."""
    on_accent: float            # text on the accent
    on_view: float              # the accent on the view's background
    on_window: float            # the accent on the window's background
    near: str                   # the status colour the accent was moved away from, or ""
    status_distance: float      # the accent's distance from the nearest status colour
    selection_text: float       # the text on the list selection
    muted: float                # the muted text on the panels
    text2: float                # the secondary text on the panels
    module_sel_distance: float  # the selected module's distance from the nearest status colour
    assistant_near: str         # the status colour the assistant was moved away from, or ""


@dataclass
class Derived:
    tokens: dict                # the base tokens with the derived ones; "plan", "d3" and "chart" are dicts
    report: Report


def _merge(t: dict, more: dict) -> None:
    for k, v in more.items():
        if isinstance(v, dict):
            t.setdefault(k, {}).update(v)
        else:
            t[k] = v


def _backgrounds(t: dict, dark: bool, h: float, k: float) -> None:
    """The "tinted" (k = 1) and "grey" (k = 0) backgrounds, text and lines."""
    def N(L, C):
        return hex_of(L, C * k, h)

    if not dark:
        t.update(window=N(0.957, 0.008), panel=N(0.978, 0.005), view="#ffffff", header=N(0.957, 0.008),
                 card="#ffffff", line=N(0.872, 0.013), line_soft=N(0.926, 0.01), text=N(0.235, 0.012),
                 text2=N(0.43, 0.016), muted=N(0.515, 0.016))
        t["plan"].update(bg=N(0.988, 0.003), grid=N(0.935, 0.008), bld_stroke=N(0.32, 0.012),
                         bld_fill=N(0.32, 0.012) + "0d", ink=N(0.32, 0.012), label_bg=t["text"] + "e6",
                         label_fg=t["panel"], pitch=N(0.6, 0.014))
        t["chart"].update(surface="#ffffff", grid=N(0.93, 0.007), axis=N(0.83, 0.01))
    else:
        t.update(window=N(0.196, 0.012), panel=N(0.265, 0.013), view=N(0.226, 0.011), header=N(0.196, 0.012),
                 card=N(0.265, 0.013), line=N(0.372, 0.015), line_soft=N(0.321, 0.013), text=N(0.946, 0.008),
                 text2=N(0.82, 0.012), muted=N(0.69, 0.014))
        t["plan"].update(bg=t["view"], grid=N(0.262, 0.012), bld_stroke=N(0.86, 0.01),
                         bld_fill=N(0.86, 0.01) + "0d", ink=N(0.86, 0.01), label_bg=N(0.15, 0.01) + "e6",
                         label_fg=t["text"], halo=N(0.13, 0.01), pitch=N(0.66, 0.014))
        t["chart"].update(surface=t["view"], grid=N(0.275, 0.01), axis=N(0.38, 0.012))


CARD_VEIL = 0.0                 # dark theme: the card is the panel, as in the mockups (the line sets it apart)
FIELD_VEIL = (0.06, 0.22)       # the mockups' --sink: the text at 6 % in the light theme, black at 22 % in the dark
LINE_CONTRAST = 3.0             # a border that identifies a control (WCAG 2.2, 1.4.11)
SELECT_CHROMA = 0.018           # the selection's colour at most (R104): a grey that leans to the accent's hue
# a control under the pointer and pressed (or on): its colour at rest with the text's colour over it, at 8 % and at
# 16 %, in both themes (R160, Daniel 25/10/2026: «caratteristiche di delta colore» the same everywhere); a control
# at rest with no ground of its own takes `hover` and `press` as they are, see-through; one with a ground of its
# own (the `field` of the buttons, the tabs) the same layer over it (`state`)
HOVER, PRESS = 0.08, 0.16
# R615 (Daniel 14/11/2026: «per i tooltip starei con il 92 %, ma invertirei i colori: tooltip chiaro con tema chiaro e
# viceversa. Armonizziamo i loro colori di sfondo»): a tooltip stands on the ground of the other little windows (the
# menus, the popups, a combo box open: `card`), at this opacity, with the theme's text on it; no longer inverted
TIP_ALPHA = 0.92
# the tooltip's softer inks: the text this much towards `card`, the explanation and the key beside the name. The key
# at 0.32 stands at 4.5:1 or more from the ground at TIP_ALPHA over black and over white, in both themes, for every
# colour and backgrounds (R615, Daniel 14/11/2026: at 0.42 it was 3.5:1 on the light theme); the explanation at 0.22
TIP_SOFT, TIP_KEY = 0.22, 0.32
TIP_INK = 4.5                   # the least contrast of the tooltip's inks from its ground, whatever lies under it


def _surfaces(t: dict, dark: bool) -> None:
    """The surfaces the controls and the cards stand on (study 17, A.5 and C.5): `card` lifted over the panel in
    the dark theme (the view's white in the light one), `field` the tonal veil over the panel, `field_line` a
    grey of the backgrounds' tint at 3:1 or more from the panel and from the field, `accent_hover` the accent
    under the pointer, `danger` the errors' red readable on a field in both themes."""
    if dark:
        t["card"] = mix(t["panel"], "#ffffff", CARD_VEIL)
        t["field"] = mix(t["panel"], "#000000", FIELD_VEIL[1])
    else:
        t["card"] = t["view"]
        t["field"] = mix(t["panel"], t["text"], FIELD_VEIL[0])
    L, C, h = lch(t["line"])
    L = 0.54 if dark else 0.58
    line = hex_of(L, C, h)
    while min(contrast(line, t["panel"]), contrast(line, t["field"])) < LINE_CONTRAST + 0.05 and 0.2 < L < 0.9:
        L += 0.01 if dark else -0.01
        line = hex_of(L, C, h)
    t["field_line"] = line
    # under the pointer: a little lighter in the dark theme, darker in the light one, so the text on it reads better
    t["accent_hover"] = mix(t["accent"], "#ffffff" if dark else t["text"], 0.12)
    # the line of a card: crisp over its shadow in both themes (Daniel, 24/10/2026: «le schede non hanno bordi ma
    # una sbiaditura fatta male di essi»)
    t["card_line"] = t["line"]
    L, C, h = lch(STATUS["critical"])
    L = 0.72 if dark else L
    danger = hex_of(L, C, h)
    while contrast(danger, t["field"]) < 4.5 and 0.2 < L < 0.95:
        L += 0.01 if dark else -0.01
        danger = hex_of(L, C, h)
    t["danger"] = danger
    t["hover"] = t["text"] + f"{round(HOVER * 255):02x}"
    t["press"] = t["text"] + f"{round(PRESS * 255):02x}"
    t["tooltip_bg"] = t["card"] + f"{round(TIP_ALPHA * 255):02x}"     # R615: the menus' ground, see-through
    _help_mark(t, dark)
    _focus(t)


# R555 (7) and (11) (Daniel 09/11/2026: «l'evidenziatura del quadratino... va in un grigio armonizzato invece del colore
# d'accento»; «le evidenziature del programma, soprattutto quelle di Meridio, più minimal e senza colore d'accento»): the
# one colour of what marks the control with the keyboard's focus (the ring of a button, a box, a choice, the «?», a
# count, the segments; the edge of a field, a list, a text being written) and of Meridio's spotlight: a grey of the
# backgrounds' tint, never the accent. It starts at the muted text and goes towards the text until it stands at
# FOCUS_CONTRAST from every ground a control stands on (WCAG 2.2, 1.4.11 and 2.4.13: 3:1 for what shows the focus).
FOCUS_CONTRAST = 3.0
FOCUS_GROUNDS = ("window", "panel", "card", "view", "field", "select_bg", "line_soft")


def _focus(t: dict) -> None:
    ring, k = t["muted"], 0.0
    while min(contrast(ring, t[g]) for g in FOCUS_GROUNDS) < FOCUS_CONTRAST + 0.05 and k < 1:
        k += 0.02
        ring = mix(t["muted"], t["text"], k)
    t["focus"] = ring


# R596 (Daniel 13/11/2026, study 47): the help mark is a full grey disc with the «?» of the font, one grey for the
# whole program; under the pointer and pressed it takes the house's state layers (HOVER, PRESS), never the accent.
# No line round it on any ground, the grey ones too (Daniel 14/11/2026: «mi piace senza il bordino»).
HELP_DISC = (0.16, 0.12)        # the disc: the text over the card at 16 % (light), over the panel at 12 % (dark)
HELP_INK = 4.5                  # the «?» at rest: the muted text, taken towards the text until it reads as text


def _help_mark(t: dict, dark: bool) -> None:
    """The help mark's colours: `help_disc` at rest, `help_disc_hover` and `help_disc_press`, `help_ink` the «?»
    at rest (the text under the pointer)."""
    disc = mix(t["panel"] if dark else t["card"], t["text"], HELP_DISC[1 if dark else 0])
    t["help_disc"] = disc
    t["help_disc_hover"] = state(t, disc, HOVER)
    t["help_disc_press"] = state(t, disc, PRESS)
    ink, k = t["muted"], 0.0
    while contrast(ink, disc) < HELP_INK and k < 1:
        k += 0.02
        ink = mix(t["muted"], t["text"], k)
    t["help_ink"] = ink


def state(t: dict, rest: str, alpha: float) -> str:
    """The colour of a control with the ground `rest` under the pointer (HOVER) or pressed (PRESS): `rest` with the
    text's colour over it at `alpha`, opaque."""
    return mix(rest, t["text"], alpha)


def derive(seed: str, dark: bool, backgrounds: str = "meridiana", base: dict | None = None) -> Derived:
    """The theme's tokens from the chosen colour `seed`, for the light or the dark theme, with the backgrounds
    "meridiana" (the `base`, Meridiana's own by default), "tinted" or "grey"."""
    if backgrounds not in BACKGROUNDS:
        raise ValueError(f"unknown backgrounds {backgrounds!r}")
    L0, C0, h = lch(seed)
    if base is None:
        # every role: the grey backgrounds first, then what the backgrounds chosen give, then what never changes
        t = {"plan": {}, "d3": {}, "chart": {}}
        _backgrounds(t, dark, h, 0.0)
        if backgrounds == "meridiana":
            _merge(t, MERIDIANA_DARK if dark else MERIDIANA_LIGHT)
        _merge(t, FIXED_DARK if dark else FIXED_LIGHT)
    else:
        t = copy.deepcopy(base)
        for group in ("plan", "d3", "chart"):
            t.setdefault(group, {})
    if backgrounds != "meridiana":
        _backgrounds(t, dark, h, 0.0 if backgrounds == "grey" else 1.0)

    # the accent: white on it in the light theme, on the view's background in the dark one
    L = max(L0, 0.82) if dark else min(L0, 0.6)
    C = min(C0, 0.11) if dark else min(C0, 0.17)
    acc = hex_of(L, C, h)
    if not dark:
        while contrast(acc, "#ffffff") < 4.6 and L > 0.2:
            L -= 0.01
            acc = hex_of(L, C, h)
    else:
        while contrast(acc, t["view"]) < 7 and L < 0.97:
            L += 0.01
            acc = hex_of(L, C, h)
    near = nearest_status(acc)[0]
    acc, moved = protect(acc, not dark)

    fg = t["window"] if dark else "#ffffff"
    # the selection, the chosen tab or pill, the tool on: a grey with a hint of the hue (R104, Daniel 25/10/2026:
    # «lo vorrei un po' meno presente in tutto Meridiana il colore di accento»); it was the accent's pale tint
    sel_bg = (hex_of(0.36, min(SELECT_CHROMA, C0 * 0.5 + 0.004), h) if dark
              else hex_of(0.915, min(SELECT_CHROMA, C0 * 0.5 + 0.004), h))
    mod_sel = acc if dark else protect(hex_of(0.88, min(0.09, C0), h), False)[0]
    asst, asst_moved = assistant(seed, dark)
    t.update(accent=acc, accent_fg=fg, accent_soft=acc + ("24" if dark else "20"), select_bg=sel_bg,
             select_fg=t["text"], assistant=asst)
    t["plan"].update(sub_stroke=acc, sub_fill=acc + ("12" if dark else "14"), sel=acc)
    t["d3"]["module_sel"] = mod_sel
    _surfaces(t, dark)
    # R21-F3: what the QML wrote by hand. The same in both themes: the signs over the views and the popups' shadow;
    # by theme: the kinds' colours, the warning's ink (the ochre on light floors, study 13, 3.1), Meridio's ring
    t["overlay"] = copy.deepcopy(OVERLAY)
    t["kind"] = dict(KIND_DARK if dark else KIND_LIGHT)
    t["hot"], t["gizmo"] = dict(HOT), dict(GIZMO)
    t["sun_map"] = dict(SUN_MAP)
    t.update(warning_ink=STATUS["warning"] if dark else WARNING_INK, popup_shadow="#00000030",
             assistant_line="#24211d", undershoot="#00000640" if dark else "#00000612")
    report = Report(
        on_accent=contrast(acc, fg), on_view=contrast(acc, t["view"]), on_window=contrast(acc, t["window"]),
        near=near if moved else "", status_distance=nearest_status(acc)[1],
        selection_text=contrast(t["text"], sel_bg), muted=contrast(t["muted"], t["panel"]),
        text2=contrast(t["text2"], t["panel"]), module_sel_distance=nearest_status(mod_sel)[1],
        assistant_near=nearest_status(hex_of(0.8 if dark else 0.42, 0.06, (h + 180) % 360))[0]
        if asst_moved else "")
    return Derived(t, report)


def qt_hex(hex_: str) -> str:
    """A "#rrggbbaa" colour in Qt's order, "#aarrggbb"; "#rrggbb" stays as it is."""
    h = hex_.lstrip("#")
    return "#" + h[6:8] + h[:6] if len(h) == 8 else "#" + h


@functools.lru_cache(maxsize=4096)
def mix(a: str, b: str, t: float) -> str:
    """`a` towards `b` by `t` (0 to 1), in sRGB as Qt mixes the colours of a palette."""
    pa, pb = _rgb(a), _rgb(b)
    return "#" + "".join(f"{math.floor((x + (y - x) * t) * 255 + 0.5):02x}" for x, y in zip(pa, pb, strict=True))


def faded_text(t: dict) -> str:
    """The text of what is disabled: the muted text taken towards the window's floor."""
    return mix(t["muted"], t["window"], 0.35)


ROLES = ("Window", "WindowText", "Base", "AlternateBase", "ToolTipBase", "ToolTipText", "PlaceholderText", "Text",
         "Button", "ButtonText", "BrightText", "Light", "Midlight", "Mid", "Dark", "Shadow", "Highlight",
         "HighlightedText", "Link", "LinkVisited", "Accent")
GROUPS = ("Active", "Inactive", "Disabled")


def palette(t: dict, dark: bool) -> dict:
    """Every role of a Qt palette in its three groups, {group: {role: "#rrggbb"}}, from the tokens of `derive`:
    a full palette on Fusion, so that no widget keeps a colour of the system's (study 13, 8)."""
    button = t["panel"] if dark else t.get("card", t["view"])
    active = {
        "Window": t["window"], "WindowText": t["text"], "Base": t["view"], "AlternateBase": t["panel"],
        "ToolTipBase": t["card"], "ToolTipText": t["text"], "PlaceholderText": t["muted"],      # R615: as a menu
        "Text": t["text"], "Button": button, "ButtonText": t["text"],
        "BrightText": "#ffffff" if dark else "#000000",
        "Light": mix(button, "#ffffff", 0.12 if dark else 0.6), "Midlight": mix(button, "#ffffff", 0.06 if dark else 0.3),
        "Mid": t["line"], "Dark": mix(t["line"], "#000000" if dark else t["text"], 0.35),
        "Shadow": "#000000" if dark else mix(t["text"], "#000000", 0.5),
        "Highlight": t["select_bg"], "HighlightedText": t["select_fg"], "Link": t["text"],      # R104: underlined
        "LinkVisited": t["text2"], "Accent": t["accent"],
    }
    faded = faded_text(t)
    disabled = {**active, "WindowText": faded, "Text": faded, "ButtonText": faded, "PlaceholderText": faded,
                "Highlight": t["line"], "HighlightedText": t["muted"], "Link": faded, "Accent": t["line"]}
    return {"Active": active, "Inactive": dict(active), "Disabled": disabled}


def portal_accent(rgb) -> str:
    """The accent of the desktop portal (org.freedesktop.appearance, "accent-color"): three numbers from 0 to 1;
    anything else (out of range: «not set», as the specification says) is no accent, ""."""
    try:
        values = [float(x) for x in rgb]
    except (TypeError, ValueError):
        return ""
    if len(values) != 3 or any(not 0.0 <= x <= 1.0 for x in values):
        return ""
    return "#" + "".join(f"{math.floor(x * 255 + 0.5):02x}" for x in values)


def gdbus_accent(text: str) -> str:
    """The accent in what `gdbus call ... org.freedesktop.portal.Settings.ReadOne org.freedesktop.appearance
    accent-color` prints, «(<(0.784, 0.533, 0.0)>,)»; "" for anything else (an error, no portal, unset)."""
    import re
    if not isinstance(text, str) or "(" not in text:
        return ""
    values = re.findall(r"-?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?", text)
    return portal_accent(values) if len(values) == 3 else ""


def gdbus_number(text: str) -> int | None:
    """A whole number in what gdbus prints for a portal setting, «(<uint32 1>,)» (reduced-motion: 1 asks for less
    motion); None for anything else."""
    import re
    if not isinstance(text, str):
        return None
    m = re.search(r"<+(?:uint32|int32|uint16|byte)?\s*(\d+)>", text)
    return int(m.group(1)) if m else None


def valid_hex(text: str) -> bool:
    h = text.lstrip("#") if isinstance(text, str) else ""
    return isinstance(text, str) and text.startswith("#") and len(h) == 6 and all(
        c in "0123456789abcdefABCDEF" for c in h)


def seed_for(choice: str, system: str = "") -> str:
    """The chosen colour of the settings ("system", a ready-made one by name, or "#rrggbb") as a colour:
    the system's accent when there is one, bronze otherwise."""
    if choice == "system":
        return system.lower() if valid_hex(system) else DEFAULT_SEED
    if choice in PRESETS:
        return PRESETS[choice]
    return choice.lower() if valid_hex(choice) else DEFAULT_SEED


def retouch_note(report: Report, dark: bool) -> str:
    """What the preview says when the accent was moved away from a status colour, or ""."""
    from meridiana.i18n import _
    if not report.near:
        return ""
    what = {"warning": _("the yellow of the warnings"), "critical": _("the red of the errors"),
            "good": _("the green of the checks passed")}[report.near]
    how = _("made it a little lighter") if dark else _("made it a little darker")
    return _("It was close to {what}: Meridiana {how} to keep them apart.").format(what=what, how=how)


# the strings on the plan (task 16d, step 6): a tint for each, as PVsyst's «colours of the electronic components»

TINTS = 8                       # how many tints before they come round again
TINT_HALO = "#0b0d10"           # the dark halo the strings are drawn on (ui/plan.py), the same in both themes
TINT_AVOID = (*STATUS.values(), "#ff38c8")     # the traffic light and the plan's selection (view_colours.SELECT)
TINT_CONTRAST = 3.0             # a line on its halo, as a border that identifies (WCAG 2.2, 1.4.11)
_TINT_CANDIDATES: list = []


def _tint_candidates() -> list:
    """The colours a tint may be: every 15° of hue at five lightnesses and three chromas, those that stand at 3:1
    on the halo and at NEAR or more from the traffic light and the selection. Computed once."""
    if not _TINT_CANDIDATES:
        out: list = []
        for L in (0.5, 0.6, 0.7, 0.8, 0.9):
            for C in (0.08, 0.14, 0.2):
                for k in range(24):
                    c = hex_of(L, C, 15.0 * k)
                    if (c not in out and contrast(c, TINT_HALO) >= TINT_CONTRAST
                            and min(distance(c, a) for a in TINT_AVOID) >= NEAR):
                        out.append(c)
        _TINT_CANDIDATES.extend(out)
    return _TINT_CANDIDATES


_TINTS: dict = {}


def string_tints(seed: str, n: int = TINTS) -> list[str]:
    """`n` tints for the strings, from the chosen colour: the first the seed's hue at a lightness that reads on the
    dark plan, each next one the candidate farthest in OKLab from those already taken, so that two strings side by
    side never look alike. Kept apart from the traffic light (green, yellow, red: the state of a string) and the
    selection, as the derived colours are (NEAR, study 13, 12.3); the same in both themes, as the plan's colours
    (R16)."""
    key = (seed.lower(), n)
    if key in _TINTS:
        return list(_TINTS[key])
    cands = _tint_candidates()
    _L0, _C0, h0 = lch(seed)

    def near_seed(c: str) -> float:
        L, _C, h = lch(c)
        return abs(((h - h0 + 180.0) % 360.0) - 180.0) / 30.0 + abs(L - 0.75) * 4.0
    out = [min(cands, key=near_seed)]
    while len(out) < n:
        out.append(max((c for c in cands if c not in out), key=lambda c: min(distance(c, o) for o in out)))
    if len(_TINTS) > 32:
        _TINTS.clear()
    _TINTS[key] = tuple(out)
    return out
