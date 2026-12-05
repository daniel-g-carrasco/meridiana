import QtQuick
import QtQuick.Layouts
import Meridiana.Theme
import Meridiana.Controls as M

GridLayout {
    id: layout
    required property Component form
    property Component preview
    readonly property bool beside: !!preview && width >= M.ControlMetrics.previewForm.stackedBelow
    columns: beside ? 2 : 1
    columnSpacing: Theme.space.S
    rowSpacing: Theme.space.S

    Loader {
        objectName: "dialogFormColumn"
        sourceComponent: layout.form
        Layout.fillWidth: true
        Layout.preferredWidth: layout.beside ? M.ControlMetrics.previewForm.formWidth : -1
        Layout.maximumWidth: layout.beside ? Math.max(layout.width / 2, M.ControlMetrics.previewForm.formWidth) : Infinity
        Layout.alignment: Qt.AlignTop
    }
    Loader {
        objectName: "dialogPreviewColumn"
        sourceComponent: layout.preview
        visible: !!layout.preview
        Layout.fillWidth: true
        Layout.preferredWidth: M.ControlMetrics.previewForm.previewWidth
        Layout.alignment: Qt.AlignTop
    }
}
