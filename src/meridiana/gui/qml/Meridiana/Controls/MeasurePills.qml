import QtQuick
import Meridiana.Theme

// The measures written on a preview and the field that opens in the one clicked, one piece for every preview with
// measures to write: the dialogs' (Dialogs/GeometryPreview.qml, R555 12) and the Plant's typical layout
// (Plant/TypicalPreview.qml). The pills are the plan's sides' (LengthPill), the field the plan's (OverlayField), where
// the pill was, with its number and its unit; Enter writes it through `accept` (the field stays open, its text
// selected, when the value is refused), Esc and a click elsewhere close it. The host places the pills: `pills`, records
// {key, x, y, width, height, text, badge, unit, value (the field's text), editable, lit, muted (a result, not a field)}.
// `tapToEdit`: a click on an editable pill opens its field here; else the view under it says which (DialogPreview).
Item {
    id: root
    property var pills: []
    property var colours: ({label_bg: Theme.colors.overlay.glass, label_fg: Theme.colors.overlay.ink, sel: Theme.colors.overlay.pick})
    property string editingKey: ""
    property bool tapToEdit: false
    property string pillPrefix: "previewPill_"
    property string fieldName: "measureField"
    // function (key, text) -> bool: writes the value, true when taken
    property var accept: function(key, text) { return false }
    readonly property var editingPill: pills.find(function(p) { return p.key === root.editingKey }) || null
    readonly property alias field: field
    // the key of the pill under the pointer ("" none): the host lights what it measures
    property string hoveredKey: ""
    function edit(key, value) { root.editingKey = key; field.edit(value) }
    function close() { root.editingKey = "" }
    Repeater {
        // one pill for each measure, kept while the records change (the pills stay)
        model: root.pills.length
        delegate: LengthPill {
            id: pillItem
            required property int index
            readonly property var pill: root.pills[index] || ({})
            readonly property bool writable: root.tapToEdit && pill.editable === true
            objectName: root.pillPrefix + (pill.key || "")
            visible: pill.key !== root.editingKey
            x: pill.x || 0; y: pill.y || 0; width: pill.width || 0; height: pill.height || 0
            ground: root.colours.label_bg
            readonly property color text: root.colours.label_fg
            // a result is read, not written: its ink fainter on the same ground (the line under it stays hidden)
            ink: pill.lit || (writable && hover.hovered) ? root.colours.sel
                 : pill.muted ? Qt.rgba(text.r, text.g, text.b, .62) : text
            value: pill.text || ""; badge: pill.badge || ""
            HoverHandler {
                id: hover
                enabled: root.tapToEdit
                cursorShape: pillItem.writable ? Qt.PointingHandCursor : Qt.ArrowCursor
                onHoveredChanged: {
                    if (hovered) root.hoveredKey = pillItem.pill.key
                    else if (root.hoveredKey === pillItem.pill.key) root.hoveredKey = ""
                }
            }
            TapHandler { enabled: pillItem.writable; onTapped: root.edit(pillItem.pill.key, pillItem.pill.value) }
        }
    }
    OverlayField {
        // the plan's field over a view (R534), where the pill was
        id: field
        objectName: root.fieldName
        colours: root.colours
        visible: root.editingPill !== null
        badge: root.editingPill ? (root.editingPill.badge || "") : ""
        unit: root.editingPill ? root.editingPill.unit : "m"
        pillBox: root.editingPill
        onAccepted: {
            if (root.accept(root.editingKey, text)) root.close()
            else { input.forceActiveFocus(); input.selectAll() }
        }
        onCanceled: root.close()
        onFocusLost: root.close()
    }
}
