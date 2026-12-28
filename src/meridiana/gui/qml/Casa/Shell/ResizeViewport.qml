import QtQuick

// Capture one rectangle on press, in the panel parent's coordinates. As the panel
// moves, its clipped contents stay fixed on screen. Release or cancel fits once.
QtObject {
    required property Item panel
    required property bool holding
    property real topInset: 0

    property var initial: null
    onHoldingChanged: initial = holding && panel && panel.width > 0 && panel.height > topInset
        ? Qt.rect(panel.x, panel.y + topInset, panel.width, panel.height - topInset) : null

    readonly property real x: initial ? initial.x - panel.x : 0
    readonly property real y: initial ? initial.y - panel.y : topInset
    readonly property real width: initial ? initial.width : panel.width
    readonly property real height: initial ? initial.height : Math.max(0, panel.height - topInset)
}
