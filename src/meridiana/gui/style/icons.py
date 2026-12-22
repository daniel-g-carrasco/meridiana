"""The window's icons: Phosphor Duotone (MIT, data/icons/phosphor, @phosphor-icons/core 2.1.1) and Meridiana's own
photovoltaic signs drawn on the same grid (data/icons/fv), as in the template's kit (docs/30-icone.md there; Daniel
22/11/2026, study meridiana-prove/studio-icone). A Duotone drawing has its stroke in «currentColor» and one second
layer, the only element with opacity="0.2": at the moment it is drawn the stroke takes the theme's icon ink and the
layer the theme's second colour (Theme.colors.icon_ink, icon_duo), so the icons follow a change of theme or of choice
without new files. The thin stroke is Phosphor's Light weight over the same second layer.

NAMES is the one list: the name the window asks for (a command's id, `iconName` in a QML) and its drawing. A name
outside it is an error, never a blank (tests/quick/sistema/test_icone.py)."""

from __future__ import annotations

import re

from PySide6.QtCore import QByteArray, QRect, QRectF, Qt
from PySide6.QtGui import QColor, QCursor, QPainter, QPixmap
from PySide6.QtSvg import QSvgRenderer

from meridiana.app.platform import paths

# the photovoltaic signs, ours (the study's sketches: R02, the ridge from R01, Daniel 22/11/2026)
FV = frozenset({"falda", "colmo", "pensilina", "sottocampo", "fila", "posa-est-ovest", "inverter", "ingresso-mppt",
                "stringa", "ottimizzatore",
                # the approved R07 sketches whose command exists (Daniel 23/11/2026)
                "curva-di-carico",
                # R08 (Daniel 23/11/2026): the four sheets of the Export bar drawn alike
                "file-doc", "file-dxf", "file-ifc", "file-csv",
                # Meridio's sign, variant B of the plan of 10/12/2026 (Daniel): the status bar's button
                "meridio"})

NAMES = {
    # edit (the same three in the Modelling and the Plant)
    "select": "cursor", "move": "arrows-out-cardinal", "rotate": "arrow-counter-clockwise",
    "undo": "arrow-u-up-left", "redo": "arrow-u-up-right",
    # the building and its roof
    "building": "building-office", "building_template": "shapes", "import_ifc": "cube-transparent",
    "pitch": "falda", "ridge": "colmo", "carport": "pensilina", "rectangle": "rectangle",
    "square": "angle",     # Phosphor's angle, preferred to the R07 set square (Daniel 23/11/2026)
    # the obstacles
    "exclusion": "selection-slash", "object_3d": "tree",
    # precision
    "measure": "ruler", "distance": "arrows-horizontal", "height": "arrows-vertical", "empty": "eraser",
    "snaps": "magnet", "ortho": "compass-tool",
    # the views
    "view_align": "perspective", "view_north": "compass", "compass": "compass", "sun": "sun-horizon",
    "view_cube": "compass",  # the 3D's orientation cube put away in «…» (Controls/ViewTools.qml)
    "background": "stack", "plan": "map-trifold", "3d": "cube", "parallel": "cube-focus", "both": "columns",
    "section_toggle": "cube-transparent", "section_reset": "arrow-counter-clockwise",
    "section_rotate": "arrows-clockwise", "section_align": "magnet",
    "search": "magnifying-glass", "fit": "frame-corners", "zoom_in": "magnifying-glass-plus", "zoom_out": "magnifying-glass-minus",
    "site": "map-pin", "eye": "eye", "house": "house", "pin": "push-pin", "pin-off": "push-pin-slash",
    # the modules
    "subfield": "sottocampo", "row": "fila", "layout_east_west": "posa-est-ovest", "fill": "solar-roof",
    "fill_area": "selection-all", "refill": "arrows-clockwise",
    # the inverters, the optimizers, the storage
    "inverter_catalog": "inverter", "inverter_auto": "magic-wand", "battery_catalog": "battery-charging",
    "optimizer": "ottimizzatore", "mppt_input": "ingresso-mppt",
    # the strings, and what deletes them (one sign each: no bar has the same icon on two commands)
    "strings_manual": "stringa", "strings_auto": "path", "strings_complete": "list-checks",
    "erase_string": "trash", "erase_inverter_strings": "stack-minus", "erase_inverter": "plugs",
    "strings_clear": "broom", "trash": "trash",
    # production, variants, consumption
    "compute": "play", "fetch_pvgis": "cloud-arrow-down", "import_epw": "file-arrow-down", "new_variant": "copy", "compare_variants": "git-diff",
    "consumption_base": "chart-bar", "import_curve": "curva-di-carico",
    # the report and what it exports
    "report_logo": "image", "image": "image", "report_profile": "signature", "export_report": "file-doc",
    "export_dxf": "file-dxf", "export_ifc": "file-ifc", "export_csv": "file-csv",
    "save_revision": "floppy-disk-back", "copy_notes": "clipboard-text", "clipboard-copy": "clipboard-text",
    # the window's own
    "folder-open": "folder-open", "file-plus": "file-plus", "file-input": "file-arrow-down", "save": "floppy-disk",
    "copy-plus": "copy", "file-text": "file-text", "ellipsis": "dots-three", "x": "x", "plus": "plus",
    "panel-left": "sidebar-simple", "panel-right": "sidebar-simple", "dock": "sidebar-simple",
    "panel-bottom": "square-half-bottom", "chevron-left": "caret-left", "chevron-right": "caret-right",
    "arrow-left": "arrow-left", "arrow-up": "arrow-up", "arrow-down": "arrow-down", "stop": "stop", "book-open": "book-open",
    "message-circle": "chat-circle-dots", "circle-question-mark": "question", "lock": "lock", "lock-open": "lock-open",
    "connect_assistant": "plugs", "meridio": "meridio",
    "info": "info",
    "library": "books", "settings": "gear", "log-out": "sign-out", "download": "download-simple",
    "upload": "upload-simple", "wand": "magic-wand", "zap": "lightning", "map": "map-trifold",
    "keyboard": "keyboard", "table": "table", "layout-grid": "squares-four", "rows-3": "rows", "cloud": "cloud",
    "volume-2": "speaker-high", "volume-x": "speaker-x", "play": "play", "pause": "pause", "user": "user",
}
# drawn mirrored: Phosphor has the side bar on the left only
MIRRORED = frozenset({"panel-right", "dock"})
DRAWINGS = frozenset(NAMES.values())

DUO_LAYER = b'opacity="0.2"'
STROKES = ("regular", "light", "auto")     # the setting «Stroke of the icons»: Normal, Thin (the default), Automatic
LIGHT_FROM = 24                            # Automatic: the thin stroke from this size up (logical pixels)
_LAYER = re.compile(rb'<[^<>]*opacity="0\.2"[^<>]*/>')
_BODY = re.compile(rb'<svg[^>]*>(.*)</svg>', re.DOTALL)
_SVG: dict = {}


def file(drawing: str, weight: str = "duotone"):
    """The shipped file of a drawing in a weight ("duotone" or "light"), or None when it is not there."""
    return paths.shipped("icons", "fv" if drawing in FV else "phosphor", f"{drawing}-{weight}.svg")


def drawing(name: str, weight: str = "regular") -> bytes:
    """The Duotone SVG of `name`; with `weight` "light", the Light paths over the Duotone's second layer. KeyError
    for a name outside NAMES, FileNotFoundError for a drawing not shipped."""
    key = (name, weight)
    if key not in _SVG:
        art = NAMES[name]
        found = file(art)
        if found is None:
            raise FileNotFoundError(f"icon {name!r}: {art}-duotone.svg is not shipped")
        duotone = found.read_bytes()
        if weight == "light":
            light = file(art, "light").read_bytes()
            # Meridiana's own Light files carry their second layer; Phosphor's take the Duotone's
            duotone = light if _LAYER.search(light) else (duotone[:duotone.index(b">") + 1]
                                                         + _LAYER.search(duotone).group(0)
                                                         + _BODY.search(light).group(1) + b"</svg>")
        _SVG[key] = duotone
    return _SVG[key]


def svg(name: str, color: QColor, duo: QColor, weight: str = "regular") -> bytes:
    """The SVG of `name` with the stroke in `color` and the second layer in `duo` (its alpha the opacity)."""
    layer = ('fill="' + duo.name() + '" opacity="' + str(round(duo.alphaF(), 2)) + '"').encode("ascii")
    return drawing(name, weight).replace(DUO_LAYER, layer).replace(b"currentColor", color.name().encode("ascii"))


def render(painter: QPainter, rect: QRectF, name: str, color: QColor, duo: QColor | None = None,
           weight: str = "regular") -> None:
    """Draw `name` in `rect`: the second layer in `duo`, or in the stroke's colour at 20 % as Phosphor draws it."""
    if duo is None:
        duo = QColor(color)
        duo.setAlphaF(0.2)
    renderer = QSvgRenderer(QByteArray(svg(name, color, duo, weight)))
    if not renderer.isValid():
        raise ValueError(f"icon {name!r}: the SVG does not draw")
    painter.save()
    painter.setOpacity(painter.opacity() * color.alphaF())
    if name in MIRRORED:
        painter.translate(rect.x() * 2 + rect.width(), 0)
        painter.scale(-1, 1)
    renderer.render(painter, rect)
    painter.restore()


_ROTATE_CURSOR: list = []


def rotate_cursor() -> QCursor:
    """Qt has no cursor that turns: the program's icon, dark over a light disc, readable on any roof (R358)."""
    if not _ROTATE_CURSOR:
        from .design import Size, Space
        side = Size.CHIP
        pix = QPixmap(side, side)
        pix.fill(Qt.GlobalColor.transparent)
        p = QPainter(pix)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor("#ffffff"))
        p.drawEllipse(QRectF(1, 1, side - 2, side - 2))
        render(p, QRectF(QRect(Space.XS, Space.XS, side - 2 * Space.XS, side - 2 * Space.XS)), "rotate", QColor("#0b0d10"))
        p.end()
        _ROTATE_CURSOR.append(QCursor(pix, side // 2, side // 2))
    return _ROTATE_CURSOR[0]
