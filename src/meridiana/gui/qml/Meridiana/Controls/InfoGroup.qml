import QtQuick
import QtQuick.Controls as C
import Meridiana.Theme

// A group of figures to read at once (R419): the tile's surface and radius (ui/design: Radius.CARD on the field's colour,
// as an inverter's card), columns of «label value» in the small text, a hair between them. As many rows as its height
// holds; what does not fit is in the column's tooltip. Its size comes from outside and never from what it says, so that
// the figures change under the pointer without anything moving. The words come ready: a column is {key, title, tip,
// rows: [{label, value, tone, strong, mark}]}, and an empty column keeps its place.
// R794 (Daniel 10/12/2026, the plan of the touches, point 5, variant A): a column can be a figure to read at once,
// {figure, unit, caption, alarm} with its rows kept for the tooltip: the figure large with its unit, under it what it
// is, and one line more only for what is wrong, with the warning's sign. The three lines keep their places whatever
// they say, the alarm's included when there is none; with room for two lines the alarm takes the caption's place.
Rectangle {
    id: root
    property var columns: []
    property var shares: []
    color: Theme.colors.field
    radius: Theme.radius.CARD
    FontMetrics { id: small; font.family: Theme.fontFamily; font.pixelSize: Theme.type.SMALL }
    readonly property real rowHeight: Math.floor(small.lineSpacing)
    // the sign beside a figure in the small text, a row's or an alarm's: one size for both
    readonly property real markSide: 13
    FontMetrics { id: large; font.family: Theme.fontFamily; font.pixelSize: Theme.text.heading.size; font.weight: Theme.text.heading.weight }
    readonly property real figureLine: Math.ceil(large.lineSpacing)
    // the lines of a figure that the height holds: the figure, its caption, its alarm
    readonly property int figureLines: height >= figureLine + 2 * rowHeight ? 3 : height >= figureLine + rowHeight ? 2 : 1
    readonly property real figureTop: Math.max(0, Math.round((height - figureLine - (figureLines - 1) * rowHeight) / 2))
    readonly property real pad: Theme.space.S
    readonly property int rowsShown: Math.max(1, Math.floor((height - Theme.space.XXS) / rowHeight))
    readonly property real blockHeight: rowsShown * rowHeight
    Row {
        id: slots
        x: root.pad; y: (root.height - root.blockHeight) / 2
        Repeater {
            model: root.columns.length
            Item {
                id: slot
                required property int index
                readonly property var info: root.columns[index] || ({})
                readonly property real share: root.shares[index] || 1 / root.columns.length
                readonly property bool figured: info.figure !== undefined
                readonly property var lines: figured ? [] : (info.title ? [{label: "", value: info.title, tone: "text", strong: true}] : []).concat(info.rows || []).slice(0, root.rowsShown)
                readonly property real labelWidth: {
                    const revision = Theme.revision
                    let widest = 0
                    for (const line of (info.rows || [])) if (line.label) widest = Math.max(widest, Theme.measureText(line.label, "secondary").width)
                    return Math.ceil(widest)
                }
                objectName: "info-" + (info.key || index)
                width: (root.width - 2 * root.pad) * share; height: root.blockHeight
                Rectangle {
                    visible: slot.index > 0 && slot.info.rows !== undefined
                    x: -Theme.line.HAIR; width: Theme.line.HAIR; height: parent.height; color: Theme.colors.line
                }
                Repeater {
                    model: slot.lines
                    Item {
                        id: entry
                        required property var modelData
                        required property int index
                        readonly property bool titled: modelData.label === ""
                        readonly property real start: (slot.index > 0 ? Theme.space.M : 0) + (titled || slot.labelWidth === 0 ? 0 : slot.labelWidth + Theme.space.S)
                        y: index * root.rowHeight; width: slot.width; height: root.rowHeight
                        Label {
                            visible: !entry.titled
                            x: slot.index > 0 ? Theme.space.M : 0; width: slot.labelWidth; height: parent.height
                            text: entry.modelData.label; textStyle: "secondary"; color: Theme.colors.muted
                        }
                        CopyLabel {
                            id: value
                            objectName: "info-value"
                            x: entry.start; width: Math.max(0, parent.width - x - Theme.space.S - (entry.modelData.mark ? root.markSide + Theme.space.XS : 0)); height: parent.height
                            text: entry.modelData.value; textStyle: "secondary"; elide: Text.ElideRight
                            font.weight: entry.modelData.strong ? Theme.text.strong.weight : Theme.text.body.weight
                            color: entry.modelData.tone === "muted" ? Theme.colors.muted : Theme.colors.text
                        }
                        Icon {
                            id: mark
                            // After the figure, so that the figures of a column stay aligned.
                            visible: !!entry.modelData.mark
                            x: value.x + Math.min(value.contentWidth, value.width) + Theme.space.XS; y: (parent.height - height) / 2; width: root.markSide; height: root.markSide; dimDisabled: false
                            iconName: entry.modelData.mark ? "symbol:" + entry.modelData.mark : ""
                        }
                    }
                }
                Column {
                    objectName: "info-figure"
                    visible: slot.figured
                    x: slot.index > 0 ? Theme.space.M : 0; y: root.figureTop - slots.y
                    width: Math.max(0, slot.width - x - Theme.space.S)
                    Item {
                        width: parent.width; height: root.figureLine
                        CopyLabel { id: figure; objectName: "info-figure-value"; text: slot.info.figure || ""; textStyle: "heading"
                            anchors.verticalCenter: parent.verticalCenter }
                        Label { objectName: "info-figure-unit"; text: slot.info.unit || ""; textStyle: "body"; color: Theme.colors.muted
                            x: figure.width + Theme.space.XS; width: Math.max(0, parent.width - x); elide: Text.ElideRight
                            anchors.baseline: figure.baseline }
                    }
                    CopyLabel { objectName: "info-figure-caption"; visible: root.figureLines > 2 || (root.figureLines === 2 && !slot.info.alarm)
                        width: parent.width; height: root.rowHeight; text: slot.info.caption || ""
                        textStyle: "secondary"; color: Theme.colors.muted; elide: Text.ElideRight }
                    Item {
                        objectName: "info-figure-alarm"
                        visible: root.figureLines > 1 && !!slot.info.alarm
                        width: parent.width; height: root.rowHeight
                        Icon { iconName: "symbol:warn"; y: (parent.height - height) / 2; width: root.markSide; height: root.markSide; dimDisabled: false }
                        Label { x: root.markSide + Theme.space.XS; width: Math.max(0, parent.width - x); height: parent.height
                            text: slot.info.alarm || ""; textStyle: "secondary"; color: Theme.colors.text; elide: Text.ElideRight }
                    }
                }
                TextActions { id: descriptionCopy; target: slot; readOnly: true; wholeText: textEditing.plainHtml(slot.info.tip || ""); copyLabel: textEditing.labels.description }
                C.ContextMenu.menu: TextMenu { actions: descriptionCopy }
                function openTextMenu(x, y) { const menu = C.ContextMenu.menu; if (!menu.visible) menu.popup(slot, x, y) }
                ContextTap { onRequested: position => slot.openTextMenu(position.x, position.y) }
                HoverHandler { id: hover }
                ToolTip { visible: hover.hovered && !!slot.info.tip; text: slot.info.tip || "" }
            }
        }
    }
}
