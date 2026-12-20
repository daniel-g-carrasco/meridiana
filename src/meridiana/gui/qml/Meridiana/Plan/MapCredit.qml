import QtQuick
import Meridiana.Theme
import Meridiana.Controls as Controls

Rectangle {
    id: credit
    z: Theme.stack.VIEW_BAR
    required property var maps
    property bool progress: false
    property real from: Theme.space.M
    visible: !!maps && attribution.text.length > 0 && width >= 4 * Theme.space.M
    anchors.right: parent.right
    anchors.bottom: parent.bottom
    anchors.margins: Theme.space.M
    width: Math.max(0, Math.min(parent.width - Theme.space.M - from, attribution.implicitWidth + 2*Theme.space.M))
    height: Theme.size.CONTROL
    radius: Theme.radius.CONTROL
    color: Theme.colors.overlay.glass
    Controls.CopyLabel {
        id: attribution
        anchors.fill: parent
        anchors.leftMargin: Theme.space.M; anchors.rightMargin: Theme.space.M
        // R516: while the area of the project is kept for the plan without network, its progress after the credit
        text: credit.maps ? credit.maps.attribution + (credit.progress && credit.maps.offlineText ? "  ·  " + credit.maps.offlineText : "") : ""
        elide: Text.ElideMiddle; verticalAlignment: Text.AlignVCenter
        font.family: Theme.fontFamily
        font.pixelSize: Theme.text.secondary.size
        color: Theme.colors.overlay.ink
    }
}
