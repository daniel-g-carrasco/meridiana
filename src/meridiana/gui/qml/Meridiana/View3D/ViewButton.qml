import QtQuick
import Meridiana.Controls as M

// A command of the 3D's tools (SceneToolbar, M.ViewTools): how long it stays when the view is narrow (`toolRank`), its
// group, the others it goes with (`toolPair`), whether it stands only in «…» or is on or off (`toolToggle`)
M.ToolButton {
    property int toolRank: 5
    property string toolGroup: "camera"
    property string toolPair: ""
    property bool toolMenuOnly: false
    property bool toolToggle: checkable
    compact: true
    focusPolicy: Qt.NoFocus
}
