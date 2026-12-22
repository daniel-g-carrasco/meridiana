import QtQuick
import Meridiana.Theme

Pill {
    id: root
    objectName: "weather-source-badge"
    required property string weatherSource
    required property real availableWidth

    text: weatherSource ? qsTr("Source: {source}").replace("{source}", () => weatherSource) : ""
    tone: "text2"
    width: Math.min(implicitWidth, availableWidth, 24 * Theme.text.control.size)
    visible: text.length > 0 && width > 0

    HoverHandler { id: pointer; blocking: false }
    ToolTip { visible: root.visible && pointer.hovered; text: root.text }
}
