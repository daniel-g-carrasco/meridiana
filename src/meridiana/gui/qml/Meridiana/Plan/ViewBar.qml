import QtQuick
import Meridiana.Theme
import Meridiana.Controls as M

// The plan's view bar: the commands of backend.viewTools (gui/backend/plan.py, their groups and how long each stays) in
// the shared tools over a view (M.ViewTools): a row at the top left, a column down the left side when the column
// holds more of them, the rest in «…».
M.ViewTools {
    id: bar
    required property var plan
    required property var backend
    property string viewMode: "both"
    // R480: the background's menu, so that its button stays pressed while it is open and a second click closes it
    property var backgroundMenu: null
    moreName: "planViewMore"
    moreTip: backend.texts.moreTools || ""
    Repeater {
        model: bar.backend.viewTools
        delegate: Loader {
            id: toolLoader
            required property var modelData
            readonly property int toolRank: modelData.rank
            readonly property string toolGroup: String(modelData.group)
            readonly property string toolPair: modelData.pair
            readonly property bool toolToggle: modelData.command === "snaps" || modelData.command === "ortho"
            readonly property bool toolCompactMenu: modelData.command === "background"
            sourceComponent: toolCompactMenu && !bar.vertical ? splitControl : plainControl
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
                M.ToolButton {
                    objectName: "planView-" + modelData.command
                    compact: true; focusPolicy: Qt.StrongFocus
                    iconName: modelData.icon; tip: modelData.tip
                    checked: modelData.command === "snaps" ? bar.backend.snapsEnabled
                        : modelData.command === "ortho" ? bar.backend.orthoEnabled
                        : modelData.command === "view_" + bar.viewMode
                    menu: toolLoader.toolCompactMenu ? bar.backgroundMenu : null
                    Keys.onDownPressed: event => { if (menu) openMenu(); else event.accepted = false }
                    onClicked: {
                        bar.plan.forceActiveFocus()
                        if (!toolLoader.toolCompactMenu) bar.backend.viewAction(modelData.command)
                    }
                }
            }
        }
    }
}
