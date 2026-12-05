import QtQuick
import QtQuick.Templates as T
import Meridiana.Theme
T.CheckBox {
    id: root
    implicitWidth: text.length ? contentItem.implicitWidth : indicator.width
    implicitHeight: Math.max(Theme.size.CONTROL, contentItem.implicitHeight)
    spacing: Theme.space.M
    hoverEnabled: true
    focusPolicy: Qt.StrongFocus
    Accessible.name: text
    Accessible.checkable: checkable
    Accessible.checked: checked
    indicator: Item {
        width: Theme.icon.CONTROL + Theme.space.S; height: width
        x: root.text.length ? 0 : (root.width - width) / 2
        y: (root.text.length ? ControlMetrics.firstLineMiddle(root.contentItem) : root.height / 2) - height / 2
        Rectangle {
            anchors.centerIn: parent; width: Theme.icon.CONTROL; height: width
            radius: Theme.radius.INNER
            color: root.enabled && root.checkState !== Qt.Unchecked ? Theme.colors.select_bg : Theme.colors.field
            border.width: Theme.line.HAIR
            border.color: !root.enabled ? Theme.colors.line : root.hovered ? Theme.colors.text2 : Theme.colors.field_line
            Rectangle { anchors.fill: parent; anchors.margins: 1; radius: Theme.radius.INNER - 1
                color: root.enabled ? (root.down ? Theme.colors.press : root.hovered ? Theme.colors.hover : "transparent") : "transparent" }
            CheckMark { anchors.fill: parent; visible: root.checkState !== Qt.Unchecked
                partial: root.checkState === Qt.PartiallyChecked; color: root.enabled ? Theme.colors.text : Theme.colors.muted }
        }
        Rectangle { anchors.centerIn: parent; width: Theme.icon.CONTROL + ControlMetrics.focusGrow; height: width
            visible: Theme.focusRing(root); color: "transparent"; radius: Theme.radius.CONTROL + 1
            border.width: Theme.line.FOCUS; border.color: Theme.colors.focus }
    }
    contentItem: Label { leftPadding: root.indicator.width + root.spacing; text: root.text; enabled: root.enabled; wrapMode: Text.WordWrap }
}
