import QtQuick
import Meridiana.Theme
// R586 (c) (Daniel 11/11/2026: «quando compaiono scuriscono correttamente tutto, ma lasciano non scurita la barra del
// titolo. Questo è un bug generalizzato con tutte le finestre»): the one veil under every modal window of the program
// (M.Dialog, a modal M.Popup). Qt owns these items and their input shielding. A single rectangle paints the strongest
// veil below the stack. The same progress reaches the native frame of this window where its platform allows it.
Item {
    id: root
    objectName: "modalVeil"
    required property real progress
    readonly property real veilProgress: parent && visible && opacity > 0 ? progress : 0
    readonly property color shade: Theme.colors.press
    readonly property color contribution: Qt.rgba(shade.r, shade.g, shade.b, shade.a * veilProgress)
    readonly property var owner: Window.window
    property var reportedOwner: null
    function publish() {
        const next = veilProgress > 0 ? owner : null
        if (reportedOwner && reportedOwner !== next) Theme.veil(reportedOwner, root, "transparent")
        reportedOwner = next
        if (next) Theme.veil(next, root, contribution)
    }
    onContributionChanged: publish()
    onOwnerChanged: publish()
    Component.onCompleted: publish()
    Component.onDestruction: if (reportedOwner) Theme.veil(reportedOwner, root, "transparent")

    readonly property var composition: {
        let bottom = null
        let strength = 0
        if (parent) for (const sibling of parent.children) {
            if (!(sibling.veilProgress > 0)) continue
            if (!bottom || sibling.z < bottom.z) bottom = sibling
            strength = Math.max(strength, sibling.veilProgress)
        }
        return {bottom, strength}
    }
    Rectangle {
        anchors.fill: parent
        visible: root.composition.bottom === root
        color: root.shade
        opacity: root.composition.strength
    }
}
