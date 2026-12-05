import QtQuick
import Meridiana.Theme

// One line in a clickable list. Short values keep their natural width. Two long values share
// the space left by the icon and the gap, keeping both ends of each string visible.
Item {
    id: root
    property alias title: name.text
    property alias detail: extra.text
    property alias detailCopyText: extra.copyText
    property string iconName: ""
    property bool trailingDetail: false
    readonly property bool truncated: name.truncated || extra.truncated
    readonly property real iconRoom: icon.active ? icon.width + Theme.space.M + Theme.space.XXS : 0
    readonly property real gap: extra.visible ? Math.min(Theme.space.L, Math.max(0, width - iconRoom)) : 0
    readonly property real textRoom: Math.max(0, width - iconRoom - gap)
    implicitWidth: iconRoom + name.implicitWidth + (extra.visible ? Theme.space.L + extra.implicitWidth : 0)
    implicitHeight: Math.max(name.implicitHeight, extra.implicitHeight, icon.active ? icon.height : 0)
    Loader {
        id: icon
        active: root.iconName !== ""
        width: Theme.icon.LIST; height: width
        anchors.verticalCenter: parent.verticalCenter
        sourceComponent: Icon { name: root.iconName }
    }
    CopyLabel {
        id: name; objectName: "listRowTitle"
        x: root.iconRoom
        width: Math.min(implicitWidth, Math.max(root.textRoom / 2, root.textRoom - extra.implicitWidth))
        anchors.verticalCenter: parent.verticalCenter
        elide: Text.ElideMiddle
    }
    CopyLabel {
        id: extra; objectName: "listRowDetail"
        visible: text !== ""
        width: Math.min(implicitWidth, root.textRoom - name.width)
        x: root.trailingDetail ? root.width - width : name.x + name.width + root.gap
        anchors.verticalCenter: parent.verticalCenter
        textStyle: "secondary"; elide: Text.ElideMiddle
    }
}
