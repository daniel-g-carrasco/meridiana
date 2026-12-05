import QtQuick
import Meridiana.Theme
import Meridiana.Controls as M

Rectangle {
    id: bar
    required property var plan
    required property var backend
    property string viewMode: "both"
    signal backgroundRequested()
    // R480: the background's menu, so that its button stays pressed while it is open and a second click closes it
    property var backgroundMenu: null
    width: buttons.implicitWidth+6
    height: buttons.implicitHeight+6
    radius: Theme.radius.CONTROL
    color: Theme.colors.panel
    border.color: Theme.colors.line
    Row {
        id: buttons
        x: 3; y: 3; spacing: 1
        Repeater {
            model: backend.viewTools
            delegate: Row {
                required property var modelData
                required property int index
                readonly property bool arrowed: modelData.command==="background"
                spacing: 1
                Item {
                    visible: index>0 && backend.viewTools[index-1].group!==modelData.group
                    width: visible ? 1 : 0; height: 19+2*Theme.space.XS
                    Rectangle { width: 1; height: 16; anchors.centerIn: parent; color: Theme.colors.line }
                }
                Loader {
                    sourceComponent: arrowed ? splitControl : plainControl
                }
                Component {
                    id: splitControl
                    M.SplitButton {
                        objectName: "planView-" + modelData.command
                        compact: true; text: modelData.tip
                        iconName: modelData.icon
                        tip: modelData.tip
                        menu: bar.backgroundMenu
                        commandOpensMenu: true
                        onClicked: bar.plan.forceActiveFocus()
                    }
                }
                Component {
                    id: plainControl
                    M.Button {
                        objectName: "planView-" + modelData.command
                        flat: true; compact: true
                        width: M.ControlMetrics.viewPlainWidth; height: M.ControlMetrics.viewButton
                        padding: 0; iconName: modelData.icon; tip: modelData.tip
                        checked: modelData.command === "snaps" ? backend.snapsEnabled
                            : modelData.command === "ortho" ? backend.orthoEnabled
                            : modelData.command === "view_" + bar.viewMode
                        onClicked: { bar.plan.forceActiveFocus(); backend.viewAction(modelData.command) }
                    }
                }
            }
        }
    }
}
