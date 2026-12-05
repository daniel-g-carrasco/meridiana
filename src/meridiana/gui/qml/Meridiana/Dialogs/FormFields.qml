import QtQuick
import QtQuick.Layouts
import Meridiana.Theme
import Meridiana.Controls as M

Column {
    id: root
    property bool editable: true
    property var backend
    property var fields: backend ? backend.fields : []
    function highlight(key) {
        if (editable && backend && typeof backend.highlightField === "function") backend.highlightField(key)
    }
    spacing: Theme.space.S
    Repeater {
        model: root.fields
        delegate: GridLayout {
            id: row
            required property var modelData
            enabled: root.editable && (!modelData.enabledWhen || !!root.backend.state[modelData.enabledWhen])
            width: root.width
            columns: root.width < 300 || row.modelData.kind === "bool" ? 1 : 2
            columnSpacing: Theme.space.S; rowSpacing: Theme.space.XS
            HoverHandler {
                id: rowHover
                onHoveredChanged: {
                    // Qt can enter the new row before it sends the old row its leave.
                    if (hovered) publishHover.ask()
                    else root.highlight("")
                }
            }
            M.Later {
                id: publishHover
                onTriggered: if (rowHover.hovered && row.enabled) root.highlight(row.modelData.key)
            }
            M.ToolTip {
                parent: row
                text: row.modelData.help || ""
                visible: text !== "" && rowHover.hovered
            }
            M.ReadableText {
                text: row.modelData.label
                color: row.enabled ? Theme.colors.text : Theme.disabledText
                visible: row.modelData.kind !== "bool"
                Layout.preferredWidth: root.width < 300 ? root.width : Math.min(root.width * 0.52, Math.max(...root.fields.filter(f => f.kind !== "bool").map(f => Theme.measureText(f.label).width)))
                wrapMode: Text.WordWrap
            }
            Loader {
                Layout.fillWidth: true
                sourceComponent: row.modelData.kind === "number" ? number : row.modelData.kind === "choice" ? choice : row.modelData.kind === "bool" ? check : text
                Component {
                    id: text
                    M.TextField {
                        objectName: "dialog_" + row.modelData.key
                        Accessible.name: row.modelData.label
                        Accessible.description: row.modelData.help || ""
                        text: String(root.backend.state[row.modelData.key] ?? "")
                        onCommitRequested: root.backend.setValue(row.modelData.key, text)
                    }
                }
                Component {
                    id: number
                    M.NumberField {
                        id: numberField
                        objectName: "dialog_" + row.modelData.key
                        value: Number(root.backend.state[row.modelData.key] ?? 0)
                        minimum: row.modelData.minimum
                        maximum: row.modelData.maximum
                        decimals: row.modelData.decimals
                        unit: row.modelData.unit
                        specialValueText: row.modelData.special || ""
                        emptyMeansMinimum: specialValueText !== ""
                        Accessible.name: row.modelData.label
                        Accessible.description: row.modelData.help || ""
                        onActiveFocusChanged: root.highlight(activeFocus ? row.modelData.key : "")
                        readonly property bool proposed: row.modelData.key === "columns" && value === 0 && !activeFocus
                        color: proposed ? "transparent" : enabled ? Theme.colors.text : Theme.disabledText
                        M.CopyLabel {
                            anchors.left: parent.left; anchors.leftMargin: numberField.leftPadding
                            anchors.verticalCenter: parent.verticalCenter
                            visible: numberField.proposed
                            text: root.backend.state.proposedColumns || ""
                        }
                        onValueEdited: value => root.backend.setValue(row.modelData.key, value)
                    }
                }
                Component {
                    id: choice
                    M.ComboBox {
                        objectName: "dialog_" + row.modelData.key
                        Accessible.name: row.modelData.label
                        Accessible.description: row.modelData.help || ""
                        options: row.modelData.options
                        value: root.backend.state[row.modelData.key]
                        onChosen: value => root.backend.setValue(row.modelData.key, value)
                    }
                }
                Component {
                    id: check
                    RowLayout {
                        M.CheckBox {
                            Layout.fillWidth: true
                            objectName: "dialog_" + row.modelData.key
                            text: row.modelData.label
                            Accessible.description: row.modelData.help || ""
                            checked: root.backend.state[row.modelData.key] || false
                            enabled: !(row.modelData.key === "reserved" && root.backend.state.networkLocked)
                            onToggled: root.backend.setValue(row.modelData.key, checked)
                        }
                        M.HelpMark {
                            objectName: "dialog-help:" + (row.modelData.helpId || "")
                            visible: helpKey !== ""
                            helpKey: row.modelData.helpId || ""
                            helpPlace: "field"
                        }
                    }
                }
            }
        }
    }
}
