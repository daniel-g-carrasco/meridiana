pragma Singleton
import QtQuick
import Meridiana.Theme
// What Meridiana measures of its own (the plan, the measure, the catalogue, the 3D view, its dialogs and pages):
// the kit's measures are ControlMetrics, the model's copy (impronte/controlli-kit.json), never changed here
// (app-template docs/14, «ControlMetrics diviso»; docs/17: «Meridiana.AppMetrics il FV»).
QtObject {
    // R607: the parts the windows of File drew with numbers of their own, the same numbers: the IFC model's preview and
    // a Revit file's, the label column of what was read, the canopy's form beside its preview (and the preview's sizes)
    readonly property var dialogParts: ({ifcPreview: 220, rvtPreview: 128, factLabel: 96})
    // R586: the windows that ask a size of their own (M.Dialog's implicitWidth and implicitHeight; a height of 0 is
    // their content's), each under its name, the same numbers they wrote before; `file` the windows of File by kind
    // (Dialogs/DialogWindow.qml, [width, height]). The kit's (a message, a comparison) are ControlMetrics.dialogSize
    readonly property var dialogSize: ({dxf: {width: 600}, mapKey: {width: 480}, relayout: {width: 440},
        placeOverlap: {width: 520}, placeCoordinates: {width: 560}, mapSources: {width: 920, height: 800},
        pvsystReview: {width: 600}, catalog: {width: 1280, height: 820}, storage: {width: 620, height: 720},
        sizing: {width: 420}, groups: {height: 540}, datasheet: {width: 660, height: 640}, variant: {width: 520},
        sceneRename: {width: 360}, fileCatalog: {height: 800},
        file: {shortcuts: [640, 560], update: [520, 0], pvsyst: [720, 0], ifc: [680, 0],
               "canopy-layout": [440, 0],
               site: [640, 600], report_bug: [640, 640], about: [560, 0],
               registry: [720, 640], new: [720, 640], other: [720, 0]}})
    readonly property var tabularFigures: ({"tnum": 1})
    // R629: the field that searches a product (M.ProductField): its list at least productList wide (the field's width
    // when wider), its right side on the field's; an entry of two lines (the name, its figures), a group's title as tall
    // as productGroup, the number of units of an entry productCount wide; the room of the lens at the field's left
    readonly property real productList: 330
    readonly property real productEntry: 44
    readonly property real productGroup: 26
    readonly property real productCount: 64
    readonly property real productLens: 26
    // a row of the list that holds commands (its «Add a model», its foot): productActionGap over and under the buttons,
    // as MenuSeparator stands off its line (Daniel 10/12/2026: «Aggiungi un modello» stood on the line under it)
    readonly property real productActionGap: Theme.space.XS
    // the pause after the last key before the catalogue is searched (the catalogue's window waits as long)
    readonly property int searchWait: 160
    // the picker of 3D objects (ObjectPicker.qml): a tile of a model, its preview inside it, the picker's width
    readonly property real modelTile: 92
    readonly property real modelPreview: 56
    // F4 (the reordering of R21, 07/11/2026: «ogni misura viene da Theme o ControlMetrics»): the measures the pages
    // wrote as numbers, each under the name of what it is, the same numbers (nothing moves on the screen).
    // A page's own implicit size: what a view sized to its root takes when the page is shown alone (its gallery, its
    // tests); in the window its card sizes it. The wide pages are a laptop's 1366 x 900. The kit's (the properties)
    // are ControlMetrics.pageSize.
    readonly property var pageSize: ({wide: {width: 1366, height: 900}, checks: {width: 900, height: 600},
                                      dialogs: {width: 1000}, mapSources: {width: 800, height: 720},
                                      tree: {width: 320, height: 500},
                                      report: {width: 1100, height: 800}})
    // a closed list that names one choice beside others in a row (the catalogue's filters, Meridio's selector):
    // narrower than an M.ComboBox alone (Theme.size.READING / 2); the catalogue's market and bifacial filters wider,
    // for their longest names
    readonly property real choiceWidth: 200
    readonly property real catalogMarketWidth: 230
    readonly property real catalogBifacialWidth: 210
    // the room at a control's right for what is drawn inside it: Meridio's question before its send button, his
    // selector before its arrow
    readonly property real questionRoom: 30
    readonly property real selectorRoom: 26
    // Meridio's figure, floating over the window
    readonly property real figure: Theme.size.FIGURE        // R642: app/assistant/figure.SIZE
    // a check's row: one line, as the row of ui/checks_page.py (the rest in the tooltip); a level's mark and its count
    readonly property real checkRow: 34
    readonly property real markGap: 3
    // the project tree's row: its name and its marks
    readonly property real treeGap: 7
    // R637: how far each level of the project tree goes in from the one before (the first level at the card's
    // margin); Theme.space.L as the kit's tree (form E, Daniel 20/11/2026), before the arrow's box (20)
    readonly property real treeIndent: Theme.space.L
    // the column of a group's arrow, before the icons and the names
    readonly property real treeArrow: Theme.space.XL
    // R665: the fewest characters of a name the project tree shows before its value (with the dots); fewer fit, the
    // name goes and the value stays alone
    readonly property int treeNameLeast: 3
    // the plan and the maps: a row's handle; the plan's drawn lines (as the Widgets' plan); the site's marker on the
    // plan's map (a disc with a thick ring) and on the site's map; the map's tiles (the tile servers' 256 px); the compass
    readonly property real planHandle: 16
    readonly property real planStroke: Theme.annotation.STROKE
    readonly property real planMarker: 18
    readonly property real planMarkerRing: 4
    readonly property real siteMarker: 14
    // the dashes of the plan's guides (ToolOverlay, the measures)
    readonly property var planDash: [Theme.annotation.DASH_ON / Theme.annotation.STROKE, Theme.annotation.DASH_OFF / Theme.annotation.STROKE]
    // Shared by drawing previews and measurements, in logical screen pixels.
    readonly property real planDrawStroke: Theme.annotation.STROKE
    readonly property real planDrawHalo: Theme.annotation.HALO_EXTRA
    // the measuring tool (study 46, Measure/MeasureLayer.qml): its spans as the plan's line being drawn
    // (view_colours.WIDTHS "measure" over its "halo"); the mark of a point, a little larger than the drawing's corner
    // square (8) so that its shape tells what it snapped to (square, triangle, hourglass, circle, rhombus)
    readonly property real measureLine: planDrawStroke
    readonly property real measureHalo: planDrawHalo
    readonly property real measureMark: Theme.annotation.POINT
    // the measures' references, never a measure (the height's source, the pointer off the axis it keeps to): a thin
    // dotted line in the guides' colour, so that the dashed span (the measure in hand) and the solid one (made) are
    // the only lines that measure; in strokes of planStroke, a dot and a gap two and a half times as long
    readonly property var measureDots: planDash
    // R609: a measure's number written along its span (Controls/SpanLabel.qml), as a dimension of a drawing: clear of
    // the span's halo by two pixels, no more (so it reads as the span's)
    readonly property real measureTextGap: Theme.annotation.LABEL_GAP - (Theme.annotation.LABEL_SIZE + 3) / 2
    // R618: where the words of the measures go (Controls/LabelPlace.js, words and totals), in the screen's pixels. A
    // word on its span keeps measureWordMargin from each end (the same air as the pills, and clear of the marks: half a
    // mark and a hair); out of its span only on a span at least measureWordOutMin long (two marks: shorter, the marks
    // touch and there is no line to read the word with); a word changes place measureWordHysteresis past the limit,
    // so that it does not flicker at the limit while zooming. A hidden word leaves a stroke measureSign long across its
    // span; the pointer within measureHover of the span (or of the path's end, for a total) shows the number.
    readonly property real measureWordMargin: Math.max(Theme.space.S, measureMark / 2 + Theme.space.XXS)
    readonly property real measureWordOutMin: 2 * Theme.annotation.HIT_POINT
    readonly property real measureWordHysteresis: Theme.space.XS
    readonly property real measureSign: Theme.space.M
    readonly property real measureHover: Theme.space.L
    readonly property real mapTile: 256
    // R643: the sign of North over a view (Controls/NorthSign.qml, proposal A): the needle on a disc of northSign, and
    // in the plan the degrees under it in a pill of northPill (Space.XS between), only while the view is turned
    readonly property real northSign: 40
    readonly property real northPill: 18
    readonly property var compass: ({width: northSign, height: northSign + Theme.space.XS + northPill})
    // the view cube of the 3D view, one compact size since 16/11/2026 (it was 76 or 112)
    readonly property real viewCube: 76
    // the report's thin line of progress while it exports (an M.ProgressBar is Theme.space.S)
    readonly property real progressLine: 3
    // R476: the opening of every menu (Menu.qml): a fade with a slide of a few pixels, 140 ms with a soft end, at
    // most a seventh of it in one frame
    readonly property int menuReveal: 140
    readonly property real menuSlide: 6
    readonly property real menuStepMax: .15
}
