import QtQuick
import Meridiana.Controls as M

M.CheckMark {
    id: mark
    required property var backend
    required property int inverter
    property int mppt: -1
    property string description: ""
    readonly property bool actionable: level === "fail" || level === "warn"
    function hit(item, position) {
        return actionable && visible && contains(mapFromItem(item, position))
    }
    function reveal() { if (actionable) backend.revealCheck(inverter, mppt, level) }
    activeFocusOnTab: actionable
    Accessible.role: actionable ? Accessible.Button : Accessible.Graphic
    Accessible.name: description
    Accessible.onPressAction: reveal()
    Keys.onReturnPressed: reveal()
    Keys.onSpacePressed: reveal()
    MouseArea {
        anchors.fill: parent
        enabled: mark.actionable
        cursorShape: Qt.PointingHandCursor
        onClicked: mark.reveal()
    }
}
