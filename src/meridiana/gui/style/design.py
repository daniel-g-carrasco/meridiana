"""The design system: the closed scales every widget takes its measures from (Daniel, 24/10/2026: «dai massima
priorità all'armonizzazione estetica e di stile… l'obiettivo è avere un template facilmente riutilizzabile per altri
programmi»). One place for the numbers; the Quick's tokens (gui/backend/tokens.py), the drawn previews and the
report read them here. The colours are not here: they are the theme's tokens
(theme_colors.derive), made from one accent and one choice of backgrounds.

The rules, in docs/design/sistema-grafico.md with the reasons:
- spacing on a scale of 2, 4, 6, 8, 12, 16, 24, 32: nothing in between;
- four radii by depth: 8 a card, a tile, a little window; 6 a view inside its card and a control
  (button, field, list, group, table, tool button, a track of segments); 4 what stands inside a control or a row (a
  menu's item, a selection inside a card, a small button on a row, a segment); no shape round at its ends, no «pill»
  (R322, R328, Daniel 02/11/2026: «tutti i tasti devono essere portati su questo stile di rettangolo con angoli
  arrotondati, anziché su quello di rettangoli con due cerchi alle estremità»), but for the plan's labels of the sides,
  round again at Daniel's word (R336, `Radius.PLAN_LABEL`);
- one line of 1 px per depth, 2 px for the focus;
- the text in a closed catalogue of named styles (`Text`, R121 of 25/10/2026): six sizes (11, 12, 13 the text
  since R123, 14, 18, 22) and two weights, each style with its colour's token; nothing else in the window;
- the buttons in a closed set of kinds (`Button`), each with one height and one radius;
- the controls 28 px high, their text 8 px from their edge; the icons at 16 in a control, 18 in a list, 22 in a
  bar, 24 in a tile;
- the scroll bars 10 px wide, their room always kept (R100);
- three durations, with less motion they are nought.

No Qt at import: `font` and `text_font` build a QFont when asked for one, so the scales can be read by tools and
tests."""

from __future__ import annotations

from dataclasses import dataclass

from meridiana.app.interface import view_colours

from meridiana.app.assistant import figure as _figure  # noqa: E402  Meridio's size (R642)

Annotation = view_colours.Annotation


class Space:
    """Spacing, in logical pixels."""
    XXS = 2
    XS = 4
    S = 6
    M = 8
    L = 12
    XL = 16
    XXL = 24
    XXXL = 32
    SCALE = (0, 2, 4, 6, 8, 12, 16, 24, 32)


class Radius:
    CARD = 8            # a card, a tile, a page, a little window (menu, popup, tooltip's frame)
    VIEW = 6            # a view (plan, 3D) 6 px inside its card (R77): a control's corners
    CONTROL = 6         # a button, a field, a list, a group, a table, a tool button, a track, a state, a label
    INNER = 4           # inside a control or a row: a menu's item, the selection in a card, a row's small button
    MARK = 2            # a swatch, a tick of a legend
    PLAN_LABEL = 10     # the plan's labels of the sides (the pill with its disc and the field that opens from it, R336):
                        # round at the ends, half of their usual height; Qt keeps it to half the height of a smaller one


class Type:
    """The text's sizes in logical pixels and its two weights. The styles made of them are `Text`: a size or a
    weight is never chosen on its own."""
    TINY = 10           # the names of the bar's groups alone (R159, Daniel 25/10/2026: «più leggeri, piccoli»)
    CAPTION = 11        # captions, the ticks of a chart, the labels in capitals, a count in a pill
    SMALL = 12          # secondary text: notes, the status bar, the words under the tools, the axes' titles
    BODY = 13           # the text (Inter, R95; 13 px since R123, Daniel 25/10/2026: «da 14 a 13»)
    TITLE = 14          # the title of a card, of a tile of the File page
    HEADING = 18        # a heading inside a page or a dialog
    DISPLAY = 22        # a page's title, the figure of a result
    SCALE = (TINY, CAPTION, SMALL, BODY, TITLE, HEADING, DISPLAY)
    CONTROL = BODY      # the word of a button, a tab, a segment: the text's size (the tabs were 15, R121)
    REGULAR, SEMIBOLD = 400, 600
    BOLD = SEMIBOLD     # one weight for what stands out: a bold asked for is the semibold (R121)
    LETTER_SPACING = 4  # percent, for the labels in capitals
    MICRO = CAPTION     # the name before 25/10/2026 of the labels in capitals (10 px then)


@dataclass(frozen=True)
class TextStyle:
    """One style of text: its size, its weight, the token of its colour, in capitals or not."""
    name: str
    size: int
    weight: int
    tone: str = "text"          # the theme's token: text, text2 or muted
    caps: bool = False          # in capitals, with Type.LETTER_SPACING

    @property
    def key(self) -> tuple:
        """What a font must have to be this style: size, weight, capitals."""
        return (self.size, self.weight, self.caps)


class Text:
    """The catalogue of the window's texts (R121, Daniel 25/10/2026: «alcune differenze ci devono essere ma non
    devono essere troppe e devono avere un senso, e devono essere salvate come stile»), on the text at 13 px (R123).
    Every text of the window is one of these; docs/design/sistema-grafico.md says where each is used,
    tests/finestra/test_design_system.py checks that no other font is on screen."""
    DISPLAY = TextStyle("display", Type.DISPLAY, Type.SEMIBOLD)              # a page's title, a result's figure
    HEADING = TextStyle("heading", Type.HEADING, Type.SEMIBOLD)              # a heading inside a page or dialog
    TITLE = TextStyle("title", Type.TITLE, Type.SEMIBOLD)                    # a card, a tile of the File page
    STRONG = TextStyle("strong", Type.BODY, Type.SEMIBOLD)                   # a group, a row's name, a button
    BODY = TextStyle("body", Type.BODY, Type.REGULAR)                        # the text, fields, lists, menus
    DESCRIPTION = TextStyle("description", Type.BODY, Type.REGULAR, "text2")  # a sentence that explains
    CONTROL = TextStyle("control", Type.CONTROL, Type.REGULAR)               # a tab, a segment, a state
    SECONDARY = TextStyle("secondary", Type.SMALL, Type.REGULAR, "text2")    # notes, status bar, tools, axes
    CAPTION = TextStyle("caption", Type.CAPTION, Type.REGULAR, "muted")      # ticks, formats, sources
    LABEL = TextStyle("label", Type.CAPTION, Type.SEMIBOLD, "muted", True)   # sections, counts
    GROUP = TextStyle("group", Type.TINY, Type.REGULAR, "muted", True)       # the names of the bar's groups (R159)
    ALL = (DISPLAY, HEADING, TITLE, STRONG, BODY, DESCRIPTION, CONTROL, SECONDARY, CAPTION, LABEL, GROUP)
    BUTTON = STRONG             # the word of a push button, the phase in hand: what stands out

    @classmethod
    def keys(cls) -> set:
        """The fonts allowed in the window: (size, weight, capitals)."""
        return {s.key for s in cls.ALL}


# the size of the text (R133, Daniel 26/10/2026: «farei 12, 13 e 14 come piccolo, medio e grande»): the whole scale a
# pixel smaller or larger, the text at 12, 13 or 14 px. Chosen in Preferences > Appearance and set at the start,
# before any widget is built: a size is read when a font is made (on a screen at 100 % the 13 px of the text are 13
# pixels, at 200 % they are 26: R171)
TEXT_SIZES = {"small": -1, "medium": 0, "large": 1}
_SIZES = {name: getattr(Type, name) for name in ("TINY", "CAPTION", "SMALL", "BODY", "TITLE", "HEADING", "DISPLAY")}
_STYLES = {name: getattr(Text, name) for name in ("DISPLAY", "HEADING", "TITLE", "STRONG", "BODY", "DESCRIPTION",
                                                  "CONTROL", "SECONDARY", "CAPTION", "LABEL", "GROUP")}


def set_text_size(choice: str) -> None:
    """The type scale and the styles of `Text` for the size chosen (a key of TEXT_SIZES; any other is the medium)."""
    import dataclasses
    step = TEXT_SIZES.get(choice, 0)
    for name, px in _SIZES.items():
        setattr(Type, name, px + step)
    Type.SCALE = tuple(getattr(Type, name) for name in _SIZES)
    Type.CONTROL = Type.BODY
    Type.MICRO = Type.CAPTION
    for name, style in _STYLES.items():
        setattr(Text, name, dataclasses.replace(style, size=style.size + step))
    Text.ALL = tuple(getattr(Text, name) for name in _STYLES)
    Text.BUTTON = Text.STRONG


def text_size() -> str:
    """The size of the text in use: a key of TEXT_SIZES."""
    step = Type.BODY - _SIZES["BODY"]
    return next((k for k, v in TEXT_SIZES.items() if v == step), "medium")


class Size:
    CONTROL = 28        # a button, a field, a list closed, a tool button with its icon alone
    COMPACT = 22        # the drop-down part of a list, a swatch's row
    CHIP = 24           # a segment (a tab, a view, a count), a state's label, a filter
    TAB = 36            # a tab of the phases
    NAV = 34            # an item of a list of places (the File page)
    SCROLLBAR = 10      # the scroll bar's room, always kept (R100); its thumb THUMB wide
    FIGURE = _figure.SIZE   # Meridio's side (R642: app/assistant/figure.SIZE, the one source)
    THUMB = 6
    # R624: how far what scrolls dissolves into what lies under it, at an edge with more content beyond
    # (Controls/EdgeFades.qml, at most a fifth of the area); the curve is the smoothstep of Controls/edgefade.frag.
    # 15/11/2026: tried at 32 px (about a row), Daniel in the live program prefers 16 (R633: «per la sfumatura terrei
    # il 16px»)
    FADE = Space.XL
    CHART_MIN_HEIGHT = 160
    PANEL_MIN = 120     # a panel docked and shown, narrower (or lower, at the bottom) than this at the start, goes back
                        # to its first size (R323): below it a panel is open and not to be seen
    READING = 440       # a text alone in a wide card goes in a column this wide, about 70 characters at 13 px
                        # (an empty state, R321)
    PROGRESS = 120      # the bar of a job in the status bar (R598, Shell/WorkBar.qml): as wide as the year's was
    SWATCH = 30         # a class of a map's legend (Controls/MapLegend.qml): its limit at each edge, «100» or «1450»
                        # in captions, stands under it without touching the next one
    PLACEHOLDER = 160   # a card dropped across the window (a band above or below it, above or below a panel as wide):
                        # its slot this tall, not the card's own height, the central card not jumping (R317)
    # Meridio's bubble (R363, measured on photos)
    BUBBLE_MIN_WIDTH = 280      # about 30 characters of his words in the conversation: less, and they wrap at each word
    BUBBLE_MIN_HEIGHT = 240     # the head, the status, 6 lines of conversation and the field, in the low arrangement
    BUBBLE_NARROW = 300         # a panel narrower than this: where he thinks as its icon alone
    BUBBLE_LOW = 300            # a panel lower than this: no name (it is on him), «Attach» in a menu at the head
    BUBBLE_STATUS = 18          # the status line (the phase, the dots, the cost): this tall, even empty


class Button:
    """The kinds of buttons (R121: «deve includere tutti i tasti»), each one height and one radius: (height,
    radius). The text is Text.STRONG on the push buttons, Text.CONTROL on the others (docs/design/sistema-grafico.md,
    §4)."""
    PUSH = (Size.CONTROL, Radius.CONTROL)   # a command («Calcola», «Esporta…»), primary (accent) or destructive
    TOOL = (Size.CONTROL, Radius.CONTROL)   # a tool with its icon alone; with its word under it, as tall as both
    CHIP = (Size.CHIP, Radius.CONTROL)      # a small button with its word: the tour's steps (a choice between views is
                                            # a track of segments, ui/segments.py)
    SMALL = (20, Radius.INNER)              # on a title: the card's cross, the help's pin (a row's fix and eye are
                                            # CHIP tall, R124)
    HELP = (16, Radius.INNER)               # the «?» of a group or a tile
    NAV = (Size.NAV, Radius.CONTROL)        # an item of a list of places (the File page)


class Icon:
    CONTROL = 16
    LIST = 18
    BAR = 22
    TILE = 24


class Line:
    HAIR = 1            # a card's line, a divider
    FOCUS = 2           # the focus, the accent's
    TEXT_INSET = 8      # a control's text from its edge (border included)


class Bar:
    """The buttons of a phase's bar (R333, Daniel 03/11/2026: «armonizzare le dimensioni dei tasti, renderli più
    congruenti tra loro»), one height and one icon per mode of the bar for all of them. The width is a rule, not the
    word's own: the least width that holds the word, on steps, so that a bar has three or four widths and not one
    per word, with what it holds in the middle (the steps' air the same on the two sides). A button with a menu is the
    same button plus its strip; its word is the widest of those that can stand on its face, the modes of its menu, not
    a command run once (R614). docs/design/sistema-grafico.md, §4."""
    UNDER, BESIDE, ICONS = "under", "beside", "icons"       # the word under the icon, beside it, the icon alone
    ICON = {UNDER: Icon.TILE, BESIDE: Icon.CONTROL, ICONS: Icon.BAR}
    HEIGHT = Size.CONTROL       # beside and icons alone; under the icon, the icon and the word's line
    WORD_MIN = 48               # the word under the icon (study 26, S2)
    STEP = {UNDER: Space.XL, BESIDE: Space.M}       # beside the icon the word is one part of the width: finer steps
    ICON_WIDTH = Space.XXXL     # the icon alone
    PAD = 2 * Space.XS + 2 + Space.XXS              # around what the button holds: the sheet's padding and border, air
    WORD_GAP = Space.XS         # between an icon and the word beside it
    STRIP = Space.L + Space.XXS                     # the strip of a button with a menu, every mode
    GAP = Space.XXS             # between two buttons of a group
    GROUP_AIR = Space.M         # between a group and the line beside it
    LINE = Line.HAIR

    @classmethod
    def width(cls, mode: str, word: int) -> int:
        """The command's width in a mode, for a word `word` pixels long (the widest that can stand on its face)."""
        if mode == cls.ICONS:
            return cls.ICON_WIDTH
        step = cls.STEP[mode]
        need = word + cls.PAD + (cls.ICON[mode] + cls.WORD_GAP if mode == cls.BESIDE else 0)
        least = cls.WORD_MIN if mode == cls.UNDER else 0
        return max(least, (need + step - 1) // step * step)


class Motion:
    """Durations in milliseconds; with less motion they are nought (Motion.of)."""
    FAST = 110          # a little window comes, a hover
    QUICK = 130         # Meridio's bubble goes (Daniel, 25/10/2026: «130 ms»; his slide is his own, 320, R155)
    NORMAL = 180        # a page changes, a section opens
    SLOW = 240          # something large moves (a panel slides), the 3D camera glides to a view
    CAREFUL = 360       # a delicate movement: the cards making room for a panel carried over them, the panel
                        # settling into its slot (R312: «un po' di lentezza nelle animazioni»)
    DWELL = 280         # a wait, not a movement: a drop zone answers the panel carried over it only after it;
                        # passing over the cards does not make them dance (R312). Kept with less motion
    PATIENCE = 300      # a wait, not a movement: a job's bar shows only after it (R598, Shell/WorkBar.qml), so that
                        # a job that ends sooner is never seen. Kept with less motion
    SIGN = 150          # a wait, not a movement: a job shows its row in the status bar's one bar after it (R731, Daniel
                        # 22/11/2026: «non vedo barre di caricamento da nessuna parte»): sooner than PATIENCE, which
                        # hid the jobs of less than 0,3 s and showed the others late. Kept with less motion
    STALL = 1500        # a wait, not a movement: a panel or a page shown and still being made this long is made at once
                        # (R733: with 2000 modules the Plant panel stayed on its thread for good, its making never ended)
    REST = 110          # a wait, not a movement: the pointer still this long, the 3D view's measuring tool finds the
                        # point under it (study 46: nothing is looked for while it moves). Kept with less motion
    TYPING_MS = 24      # text that comes as in a chat (motion.TypeOut): one step every so many ms...
    TYPING_CHARS = 4    # ...of at least so many characters (more when the text is long: it takes TYPING_MAX_MS at most)
    TYPING_MAX_MS = 1800
    # F4 (the reordering of R21, 07/11/2026): the Quick's durations that were written as numbers, the same numbers.
    # With less motion they stay as they were (Meridio's slide is already nought there: his layer's motionEnabled)
    SLIDE = 320         # Meridio carried to a new place: his own slide, slower than SLOW (R155)
    GROW = 520          # a chart's entrance: its marks grow from 30 % to their size
    SHIMMER = 1300      # R667: the glint that runs across Meridio's waiting line, once (Assistant/WaitingLine.qml)...
    SHIMMER_REST = 450  # ...and the rest before the next; never run with less motion (the line stands still)
    # the plan's touchpad navigation (17/11/2026): the strings' names fade out and back in when the plan settles on a
    # new zoom; kept with less motion, as they were written
    LABELS_OUT = 60
    LABELS_IN = 80
    # the curves, names of QEasingCurve.Type (this module has no Qt: tokens.py gives the Quick their Easing.* numbers)
    EASE = "OutCubic"           # every movement: quick at the start, settling at the end
    EASE_IN = "InCubic"         # what goes away (Meridio's bubble closing): slow at the start, gone at the end
    EASE_SWING = "InOutQuad"    # a back and forth that loops (a progress bar without an end)
    EASE_COAST = "OutExpo"      # what goes on after the fingers left and slows down as GTK's (R752): Scrolling.qml
                                # computes the time of its coast for this curve (1 - 2^(-10 t/T))

    @staticmethod
    def of(ms: int, reduced: bool) -> int:
        return 0 if reduced else ms


class Highlight:
    """R617 (Daniel 14/11/2026: «unifica pure»): every dynamic highlight of the program on one scale, `Theme.highlight`
    in QML. The colours stay the meaning they had (the theme's and the views' own tokens), the form and the numbers
    are here and nowhere else.

    The roles, each told apart by its colour and its weight:
    - shown (Meridio points at something; the check opened from its mark is a selected row since R663): `Controls/Highlight.qml`, variant E of the
      sketches of 14/11/2026, a hair line in the focus' grey (Theme.colors.focus) GAP away from the element on its four
      sides, each corner concentric to the element's (radius = the element's + the gap); it arrives ARRIVAL farther,
      as thick as the focus, and settles in SETTLE; inside a row that has no room around it (a card's slice) the same
      line GAP inside, its radius the element's - the gap;
    - the keyboard's focus: each control's own ring (Theme.focusRing decides when), the same grey, FOCUS wide;
    - in the drawing (the plan, the dialogs' preview): selected in its kind's colour (view_colours.kind_colour) SELECT
      wide over a HALO, what is under the pointer in its lighter tint HOVER wide, the side lit (being written, under
      the pointer, chosen by a command) SIDE wide in the selection's colour or the drawing's, never a colour of its own;
      the veils inside, FILL_* of 255. The 3D view's ribbons are view_colours.RIBBONS (a mesh, not a pen)."""
    # around an element of the interface
    LINE = Line.HAIR            # the line once settled
    ARRIVAL_LINE = Line.FOCUS   # the line as it arrives
    GAP = Space.XXS             # from the element to the line, the same on the four sides
    ARRIVAL = Space.S           # how much farther the line starts
    SETTLE = Motion.SLOW        # its arrival; nought with less motion
    FADE = Motion.FAST          # it shows and goes; nought with less motion
    HOLD = 1500                 # a highlight that is not kept goes after so long
    FOCUS = Line.FOCUS          # the keyboard's ring
    # in the drawing, logical pixels (the plan's pens are cosmetic): the numbers live with the plan's other strokes,
    # view_colours.WIDTHS and FILLS (the app's layer, read also without the window); these are their names here
    SELECT = view_colours.WIDTHS["select"]
    SELECT_MODULE = view_colours.WIDTHS["select_module"]
    HOVER = view_colours.WIDTHS["hover"]
    HALO = view_colours.WIDTHS["select_halo"]      # what the dark halo adds under a highlight
    SIDE = view_colours.WIDTHS["side"]
    SWEEP = view_colours.WIDTHS["sweep"]         # the window or the lasso being drawn
    FILL_OBJECT = view_colours.FILLS["object"]
    FILL_MODULE = view_colours.FILLS["module"]
    FILL_SWEPT = view_colours.FILLS["swept"]
    FILL_SWEEP = view_colours.FILLS["sweep"]


class Rows:
    """A row of the trees and lists (the kit, Daniel 20/11/2026: «la E, con possibilità di passare alla F»): the air
    above and below its text by the density chosen in the appearance settings, «normal» or «compact»."""
    DENSITIES = ("normal", "compact")
    NORMAL = Space.XS
    COMPACT = Space.XXS


class Layout:
    """The window as cards on a floor (study 17, A3; the target of 24/10/2026)."""
    # R756 (Daniel 22/11/2026: «ridurre un po' i margini tra una scheda e l'altra e ridurre i margini esterni [...] a
    # destra, a sinistra e in basso (in alto sono già al minimo)»): about two thirds of what they were (8, 12, 4)
    GAP = Space.S       # between two cards
    TOP = Space.M       # from the bar above the cards (as before R756)
    EDGE = Space.M      # from the window's sides
    FOOT = Space.XXS    # above and under the controls of the status bar, at the window's foot
    PAD = Space.S       # inside a card, around its content
    TITLE_X = Space.L   # a card's title from its left edge
    PAGE = (Space.XXL + 4, Space.XXL - 2)   # a page's inside (the File page): 28 at the sides, 22 above and below
    # R578 (Daniel 11/11/2026: «alle pagine in File e nelle impostazioni ci deve essere un limite di larghezza
    # complessivo»): the most a page of File or of the Settings takes, its margins aside: the Settings' 760, for all
    PAGE_WIDTH = 760


class Stack:
    """What stands over what, front to back (R616, Daniel 14/11/2026: «sovrapposizione stringhe su questa barra delle
    coordinate. È già successa spesso sta roba di elementi che si sovrappongono in modo improprio»). One scale for the
    plan and the 3D view, `Theme.stack` in QML: an item over a view takes its step by name, never a number of its own.
    The steps of a view are siblings in the view's item (the plan, the 3D view's canvas); the window's are over the
    views. Qt keeps its popups in its overlay, over all of the window's content, and orders them by their z: the last
    steps (R628) are theirs, and of the few items laid there.
    The guard is tests/quick/sistema/test_sovrapposizioni.py (pixels under each bar, and no `z:` by hand)."""
    # inside a view
    DRAWING = 0         # the drawing: the map, the roofs, the modules, the outlines, the strings' dots and lines, the
                        # sweep, the tools' preview, the sides' pills, the grips, the checks' marks on the plan
    MARK = 1            # a mark tied to a place of the drawing laid over it from outside: the side highlighted from the
                        # properties, the checks' marks in the 3D view
    LABEL = 2           # the pills of the drawing over its marks: the strings' names and discs
    VIEW_BAR = 10       # what lies over a view and never moves with the drawing: the view bar, the compass, the scale,
                        # the pointer's coordinates, the map's credit and notice, the legends; in 3D the cube, the tools,
                        # the sun's bar, the scene's message
    VIEW_FRAME = 20     # the view's rounded corners, over everything inside it
    # the window, over the views
    DIALOG = 1000       # the layer of File's windows and of the export's note (Dialogs/DialogLayer)
    # in Qt's overlay, over the whole window (R628, Daniel 15/11/2026: «non mi piace il fatto che non sia utilizzabile
    # meridio» with a window open): a popup's z, Qt's own order among them
    WINDOW = 0          # the program's windows (M.Dialog), modal: their veil holds everything under them
    TRANSITION = 50     # the fade of a page as it comes (Workbench, fileTransition): over the page and the windows,
                        # under Meridio, who does not change with the page and neither blinks out nor fades in with it
                        # (study 50: he is there over File and the Settings too)
    ASSISTANT = 100     # Meridio's stage (Workbench, assistantStage): the character, his bubble, the tour; over the
                        # windows and not veiled by them, so he stays usable with one open
    ASSISTANT_WINDOW = 150  # modal previews whose controls must stay above Meridio
    POPUP = 200         # menus, drop-down lists, tooltips, help bubbles (M.Menu, M.Popup, M.ToolTip): over them all
    PICKER = 1000       # the «what's this» pointer over everything (Workbench, helpPicker)


def font(size: int | None = None, weight: int = Type.REGULAR, base=None):
    """The application's font at `size` logical pixels (the text's, Type.BODY, by default) and `weight` (a QFont;
    `base` the font to start from). Prefer text_font with a style of `Text`."""
    from PySide6.QtGui import QFont, QGuiApplication
    f = QFont(base if base is not None else QGuiApplication.font())
    f.setPixelSize(int(Type.BODY if size is None else size))
    f.setWeight(QFont.Weight(min(int(weight), Type.SEMIBOLD)))
    return f


def text_font(style: TextStyle | None = None, base=None):
    """The QFont of a style of the catalogue (Text.BODY by default; `base` the font to start from: its family)."""
    from PySide6.QtGui import QFont
    style = style or Text.BODY
    f = font(style.size, style.weight, base)
    f.setCapitalization(QFont.Capitalization.AllUppercase if style.caps else QFont.Capitalization.MixedCase)
    f.setLetterSpacing(QFont.SpacingType.PercentageSpacing, 100 + (Type.LETTER_SPACING if style.caps else 0))
    return f


def css(style: TextStyle) -> str:
    """The style's size and weight for rich text (an inline «style» or a document's default sheet)."""
    caps = " text-transform: uppercase;" if style.caps else ""
    return f"font-size: {style.size}px; font-weight: {style.weight};{caps}"


def strong(text: str) -> str:
    """Rich text that stands out: Text.STRONG's semibold, not the bold of «<b>» (700, a third weight)."""
    return f"<span style='font-weight: {Type.SEMIBOLD}'>{text}</span>"


def semibold(rich: str) -> str:
    """Rich text with its «<b>» made the semibold (a translated sentence that carries the tags)."""
    return rich.replace("<b>", f"<span style='font-weight: {Type.SEMIBOLD}'>").replace("</b>", "</span>")


def padding(vertical: int, horizontal: int, border: int = Line.HAIR) -> str:
    """A style sheet's padding that puts the content `vertical` and `horizontal` pixels from the outer edge of a
    control whose border is `border` wide: «padding: 2px 7px;» for (3, 8)."""
    return f"padding: {max(0, vertical - border)}px {max(0, horizontal - border)}px;"
