import QtQuick
import QtQuick.Layouts
import Meridiana.Theme

// Plan of 10/12/2026, point 9, variant A (Daniel, «tutto come consigliato»): the rule between two sections of a bar.
// A hair in the line's colour (as MenuSeparator's), as tall as the bar's icons, `air` on each side. The bar shows it
// only between two sections that are shown (Shell/StatusBar.qml): never a rule with nothing on one side.
Item {
    id: root
    // the room on each side of the line; a layout with its own spacing gives the room less that spacing
    property real air: Theme.space.L
    implicitWidth: 2 * air + Theme.line.HAIR
    implicitHeight: Theme.icon.CONTROL
    Layout.alignment: Qt.AlignVCenter
    Rectangle { objectName: "barRule"; x: root.air; width: Theme.line.HAIR; height: root.height; color: Theme.colors.line }
}
