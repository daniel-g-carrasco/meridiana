import QtQuick
import Meridiana.Theme

// R754 (Daniel 22/11/2026, the inverter's card in a narrow panel: «i dettagli come coppie nome-valore, valore vicino al
// nome, larghezza piena della scheda»): figures as name and value, in the small text of InfoGroup. The names stand in a
// column as wide as the widest (at most `labelShare` of the width, a longer name wraps in it), each value just after
// its name and wrapped within the width; a row without a name takes the whole width. The words come ready:
// rows [{label, value, tone, tip, key}], `toneColors` gives a tone its colour (the text's otherwise), `fields` a key
// the component drawn in place of that row's value: it reads its row as `parent.fact` and takes at most `parent.room`.
Column {
    id: root
    property var rows: []
    property var toneColors: ({})
    property var fields: ({})
    property real labelShare: 0.45
    readonly property real gap: Theme.space.S
    readonly property real labelWidth: {
        const revision = Theme.revision
        let widest = 0
        for (const row of rows) if (row.label) widest = Math.max(widest, Theme.measureText(row.label, "secondary").width)
        return Math.min(Math.ceil(widest), Math.floor(width * labelShare))
    }
    spacing: Theme.space.XXS
    Repeater {
        model: root.rows
        Item {
            id: line
            required property var modelData
            readonly property bool named: !!modelData.label
            readonly property var field: (modelData.key && root.fields[modelData.key]) || null
            objectName: "fact-" + (modelData.key || modelData.label || "")
            width: root.width
            height: Math.max(named ? name.implicitHeight : 0, field ? slot.height : value.implicitHeight)
            Label {
                id: name
                visible: line.named
                y: line.field ? (line.height - height) / 2 : 0
                width: root.labelWidth; wrapMode: Text.Wrap
                text: line.modelData.label || ""; textStyle: "secondary"; color: Theme.colors.muted
            }
            ReadableText {
                id: value
                objectName: "fact-value"
                visible: !line.field
                x: line.named ? root.labelWidth + root.gap : 0; width: line.width - x
                text: line.modelData.value || ""; wrapMode: Text.Wrap; textStyle: "secondary"
                color: root.toneColors[line.modelData.tone] || Theme.colors.text
                HoverHandler { id: valueHover }
                ToolTip { visible: valueHover.hovered && !!line.modelData.tip; text: line.modelData.tip || "" }
            }
            Loader {
                id: slot
                readonly property var fact: line.modelData
                readonly property real room: line.width - x
                active: !!line.field
                x: value.x
                sourceComponent: line.field
            }
        }
    }
}
