import QtQuick
import QtQuick.Controls as C
import Meridiana.Controls as M
import Meridiana.Theme

// The properties of the IFC element picked in the 3D view: its name, a cross that lets it go, its rows (a name and
// a value each). The texts, the cross, the bar and the spaces are the kit's.
Rectangle {
    id: panel
    required property var inspector
    readonly property var selected: inspector ? inspector.selection : ({})
    objectName: "ifcProperties"
    visible: !!selected.title
    color: Theme.colors.panel
    border.color: Theme.colors.line
    radius: Theme.radius.CONTROL
    M.Label {
        id: heading
        anchors.left: parent.left; anchors.right: closeButton.left
        anchors.verticalCenter: closeButton.verticalCenter
        anchors.leftMargin: Theme.space.M
        text: panel.selected.title || ""
        elide: Text.ElideRight; textStyle: "strong"
    }
    M.Button {
        id: closeButton
        objectName: "ifcPropertiesClose"
        anchors.right: parent.right; anchors.top: parent.top
        width: Theme.size.CONTROL; height: Theme.size.CONTROL
        iconName: "x"; flat: true; padding: 0
        tip: qsTr("Close")
        Accessible.name: tip
        onClicked: panel.inspector.select("", -1, [])
    }
    ListView {
        objectName: "ifcPropertiesRows"
        anchors.top: closeButton.bottom; anchors.bottom: parent.bottom
        anchors.left: parent.left; anchors.right: parent.right; anchors.margins: Theme.space.M
        clip: true; spacing: Theme.space.XS
        model: panel.selected.rows || []
        C.ScrollBar.vertical: M.ScrollBar { id: rowsBar }
        delegate: Column {
            required property var modelData
            width: ListView.view.width - rowsBar.width
            M.Label { width: parent.width; text: modelData[0]; color: Theme.colors.muted; wrapMode: Text.Wrap }
            M.Label { width: parent.width; text: modelData[1]; wrapMode: Text.Wrap }
        }
    }
}
