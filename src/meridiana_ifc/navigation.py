"""Navigation profiles shared by both scene hosts and the plan."""

from dataclasses import dataclass

CLICK_PX = 4.0          # a press that moves less than this is a click (FreeCAD and Qt use a few pixels too)
BUTTONS = ("left", "middle", "right")
MODIFIERS = ("ctrl", "shift", "alt", "space")      # Space: a key held, as a modifier (the views tell it)


def g(buttons: str, mods: str = "") -> tuple[frozenset, frozenset]:
    """A gesture written as words: g("middle left"), g("right", "ctrl shift")."""
    return frozenset(buttons.split()), frozenset(mods.split())


@dataclass(frozen=True)
class Style:
    name: str
    pan: tuple = ()
    orbit: tuple = ()
    zoom: tuple = ()                # zoom by dragging up and down
    select: tuple = (g("left"), g("left", "ctrl"))     # clicks that select (Ctrl: adds)
    middle_click: str = "recentre"  # "recentre" or ""
    middle_double: str = ""         # "fit" or ""
    right_click: str = "menu"
    notes: str = ""


# FreeCAD 26.3 / 1.1.4, study 15, table 2.2; AutoCAD and SketchUp from study 12a, 2.6
STYLES = {
    "autocad": Style("AutoCAD", pan=(g("middle"), g("left right")), orbit=(g("middle", "shift"), g("middle right"),
                                                                           g("right")),
                     zoom=(g("middle", "ctrl"), g("right", "ctrl shift")), middle_double="fit",
                     notes="FreeCAD's Revit style, a double middle click fits the view, the right button dragged orbits"),
    "cad": Style("CAD", pan=(g("middle"), g("right", "ctrl")),
                 orbit=(g("middle left"), g("middle right"), g("right", "shift")), zoom=(g("right", "ctrl shift"),)),
    "revit": Style("Revit", pan=(g("middle"), g("left right")), orbit=(g("middle", "shift"), g("middle right")),
                   zoom=(g("middle", "ctrl"), g("right", "ctrl shift"))),
    "blender": Style("Blender", pan=(g("middle", "shift"), g("left right")), orbit=(g("middle"),),
                     zoom=(g("middle", "ctrl"), g("right", "ctrl shift"))),
    "solidworks": Style("SolidWorks", pan=(g("middle", "ctrl"),), orbit=(g("middle"),), zoom=(g("middle", "shift"),)),
    "nx": Style("Siemens NX", pan=(g("middle", "shift"), g("middle right")), orbit=(g("middle"),),
                zoom=(g("middle left"),)),
    "openinventor": Style("OpenInventor", pan=(g("middle"), g("left", "ctrl shift")), orbit=(g("left"),),
                          zoom=(g("left middle"), g("middle", "ctrl")),
                          select=(g("left", "ctrl"), g("left", "shift"))),
    "opencascade": Style("OpenCascade", pan=(g("middle"), g("middle", "ctrl")),
                         orbit=(g("right", "ctrl"), g("middle right")), zoom=(g("left", "ctrl"),), middle_click=""),
    "openscad": Style("OpenSCAD", pan=(g("right"),), orbit=(g("left"),), zoom=(g("middle"), g("right", "shift")),
                      middle_click=""),
    "tinkercad": Style("TinkerCAD", pan=(g("middle"),), orbit=(g("right"),), middle_click=""),
    "touchpad": Style("Touchpad", pan=(g("", "shift"),), orbit=(g("", "alt"), g("left", "shift")),
                      zoom=(g("", "ctrl shift"),), middle_click=""),
    "gesture": Style("Gesture", pan=(g("right"),), orbit=(g("left"), g("left", "alt"))),
    "maya": Style("Maya-Gesture", pan=(g("middle", "alt"),), orbit=(g("left", "alt"),), zoom=(g("right", "alt"),)),
    "sketchup": Style("SketchUp", pan=(g("middle", "shift"), g("middle left")), orbit=(g("middle"),),
                      middle_click="", middle_double="recentre"),
}
DEFAULT_STYLE = "autocad"
# in every style, after its own gestures: Space alone or with the left button pans, Shift with the left button
# orbits (R166 and R190)
EVERY_STYLE = {"pan": (g("", "space"), g("left", "space")), "orbit": (g("left", "shift"),)}


def gestures(style: Style, kind: str) -> tuple:
    """The gestures that `kind` ("pan", "orbit", "zoom") has in `style`: its own, then those of every style."""
    own = getattr(style, kind)
    return own + tuple(x for x in EVERY_STYLE.get(kind, ()) if x not in own)


def style_names() -> dict:
    return {k: s.name for k, s in STYLES.items()}


DEFAULTS = dict(navigation=DEFAULT_STYLE, orbit="turntable", pivot="cursor", pivot_hint=True)


def style_map(style):
    """Expand universal bindings here, before crossing the QML boundary."""
    bindings = {k: [[sorted(b), sorted(m)] for b, m in gestures(style, k)]
                for k in ("pan", "orbit", "zoom", "select")}
    return dict(bindings, click_px=CLICK_PX, middle_click=style.middle_click,
                preview_mods=[sorted(m) for b, m in style.orbit if b and m],
                middle_double=style.middle_double, right_click=style.right_click)


def navigation_styles():
    return {key: style_map(style) for key, style in STYLES.items()}


def configuration(labels):
    def field(key, options=None):
        return dict(key=key, label=labels[key], kind="choice" if options else "bool",
                    enabled=True, description="", options=[dict(value=k, label=v)
                                                          for k, v in (options or {}).items()])

    return dict(defaults=DEFAULTS, styles=navigation_styles(), fields=[
        field("navigation", style_names()),
        field("orbit", {k: labels[k] for k in ("turntable", "arcball")}),
        field("pivot", {k: labels[k] for k in ("cursor", "selection", "centre")}),
        field("pivot_hint"),
    ])
