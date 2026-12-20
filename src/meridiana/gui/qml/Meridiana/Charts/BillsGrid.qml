import QtQuick
import Meridiana.Controls as M
import Meridiana.Theme
Column {
    id: root
    required property var backend
    readonly property real columnWidth: width / (backend.billColumns.length + 1)
    readonly property int precision: 1
            visible: root.backend.phaseId === "consumption" && root.backend.mode === "bills"
            spacing: Theme.space.XS
            Row {
                width: parent.width
                M.Label { width: root.columnWidth; text: "kWh" }
                Repeater { model: root.backend.billColumns; M.Label { required property string modelData; width: root.columnWidth; text: modelData } }
            }
            Repeater {
                model: root.backend.bills
                Row {
                    required property var modelData
                    required property int index
                    property int month: index
                    property var values: modelData
                    width: parent.width
                    M.Label { width: root.columnWidth; text: Qt.locale().monthName(parent.month, Locale.ShortFormat); height: Theme.size.CONTROL; verticalAlignment: Text.AlignVCenter }
                    Repeater {
                        model: root.backend.billColumns
                        M.NumberField {
                            required property string modelData
                            objectName: "bill-" + parent.month + "-" + modelData
                            width: root.columnWidth
                            value: parent.values[modelData] || 0
                            minimum: 0; maximum: 1e9; decimals: root.precision
                            font.features: M.AppMetrics.tabularFigures
                            onValueEdited: value => root.backend.setBill(parent.month, modelData, value)
                        }
                    }
                }
            }
            Row {
                width: parent.width
                M.Label { width: root.columnWidth; text: root.backend.labels.total; textStyle: "strong" }
                Repeater { model: root.backend.billColumns; M.CopyLabel {
                    required property string modelData
                    width: root.columnWidth; text: Number(root.backend.billTotals[modelData]).toLocaleString(Qt.locale(), 'f', root.precision)
                    font.features: M.AppMetrics.tabularFigures
                    textStyle: "strong"
                    copyText: root.backend.labels.total + " " + modelData + ": " + text + " kWh"
                } }
            }
        }
