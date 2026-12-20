import QtQuick
import Meridiana.Theme

Rectangle {
    id: root
    property int count: 0
    property string value: String(count)
    property color ink: Theme.colors.overlay.pill_ink
    color: Theme.colors.overlay.badge
    implicitHeight: Theme.annotation.COUNT_HEIGHT
    implicitWidth: value.length === 1 ? implicitHeight
                   : Math.max(implicitHeight, metrics.advanceWidth(root.value) + 2 * Theme.annotation.COUNT_PAD)
    radius: height / 2
    antialiasing: true
    FontMetrics { id: metrics; font: number.badgeFont }
    Icon {
        id: number
        anchors.fill: parent
        badgeText: root.value
        badgeFont: Qt.font({family: Theme.fontFamily, pixelSize: Theme.annotation.LABEL_SIZE,
                            weight: Theme.annotation.WEIGHT})
        color: root.ink
        tabularBadge: true
    }
}
