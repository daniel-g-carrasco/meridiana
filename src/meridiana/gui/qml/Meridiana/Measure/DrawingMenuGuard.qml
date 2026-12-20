import QtQuick
import Meridiana.Controls as M
import Meridiana.Theme

// A menu shields its own entries, but the path to them is still over the drawing.
// Keep that whole surface still, including the trip to a submenu. Leave the menu
// and its normal close policy in charge of the choice, Escape and outside clicks.
Item {
    id: guard
    anchors.fill: parent
    z: Theme.stack.POPUP
    required property bool drawing
    property var menu: null
    signal rightPress(point at, int modifiers)
    PointHandler {
        enabled: guard.drawing && !shield.visible
        acceptedButtons: Qt.RightButton
        onActiveChanged: if (active) guard.rightPress(point.pressPosition, point.modifiers)
    }
    Connections {
        target: guard.drawing ? M.ControlMetrics : null
        function onPopupOpening(next) {
            if (next.tip) return
            // A Control can parent its popups to its content item (the 3D view).
            for (let item = next.popup.parent; item; item = item.parent) {
                if (item === guard.parent) { guard.menu = next.popup; return }
            }
        }
    }
    M.PointerShield {
        id: shield
        visible: !!guard.menu && guard.menu.visible
    }
}
