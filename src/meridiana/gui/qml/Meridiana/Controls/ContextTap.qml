import QtQuick
import "ContextTap.js" as Answer

// The right button opens the menu of the item it is declared in: `menu` (the same one as the item's C.ContextMenu.menu)
// at the point, after `requested(position)`, as C.ContextMenu does; on the press, or on the release where the platform
// opens context menus then (QStyleHints.contextMenuTrigger). Only the topmost of nested items answers a press.
// Why not C.ContextMenu alone: Qt 6.12 sends the QContextMenuEvent it waits for only while no 2D item lives in a 3D
// scene. One such item anywhere in the process (a View3D with an Item in a Node, as Meridiana's and Prisma's 3D
// views: QQuickDeliveryAgentPrivate::subsceneAgentsExist is process-wide) and QQuickWindow::event returns before the
// synthesis, in every window: the right button opened no menu at all. A right-button TapHandler is also what makes Qt
// skip its own synthesis (QQuickWindowPrivate::maybeSynthesizeContextMenuEvent), and a menu opened here stops the one
// on the release: the menu opens once, with Qt's defect or without it. C.ContextMenu stays the keyboard's way in.
TapHandler {
    id: tap
    property var menu: null
    signal requested(point position)
    acceptedButtons: Qt.RightButton
    readonly property bool onRelease: Application.styleHints.contextMenuTrigger === Qt.ContextMenuTrigger.Release
    property Later answered: Later { onTriggered: Answer.giveBack() }
    function open(position) {
        if (!Answer.take()) return
        answered.ask()
        requested(position)
        if (menu && !menu.visible) menu.popup(tap.parent, position.x, position.y)
    }
    onPressedChanged: if (pressed && !onRelease) open(point.position)
    onTapped: eventPoint => { if (onRelease) open(eventPoint.position) }
}
