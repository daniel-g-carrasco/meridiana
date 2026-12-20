import QtQuick
import QtQuick.Controls
import Meridiana.Theme
import Meridiana.Controls as MC

// The plan's sign of North (R643, proposal A: Controls/NorthSign.qml, the drawing shared with the 3D view and the
// report). North up it says nothing more; turned, the degrees stand under it in their pill and a click (the hand)
// brings North up again (`north`). The plan keeps it in its top right corner (Daniel 14/12/2026: the bar gives way).
Item {
    id: root
    property real angle: 0
    property var points: ["N", "NE", "E", "SE", "S", "SW", "W", "NW"]
    property string tooltipText: ""
    property color ink: Theme.colors.overlay.ink
    property color background: Theme.colors.overlay.glass
    readonly property real bearing: ((angle % 360) + 360) % 360
    readonly property bool turned: Math.round(bearing * 10) % 3600 !== 0
    // the tooltip's words (with the octant) and the pill's (the degrees alone, only when turned)
    readonly property string headingText: bearing.toLocaleString(Qt.locale(), "f", 0) + "° " + points[Math.floor((bearing + 22.5) / 45) % 8]
    readonly property string degreesText: turned ? bearing.toLocaleString(Qt.locale(), "f", 0) + "°" : ""
    // the needle's tip, in the item: where North is, at four tenths of the sign from its middle
    readonly property point tipPoint: Qt.point(sign.side / 2 - 0.4 * sign.side * Math.sin(bearing * Math.PI / 180),
                                               sign.side / 2 - 0.4 * sign.side * Math.cos(bearing * Math.PI / 180))
    signal north()
    signal rotate(real degrees)
    width: MC.AppMetrics.compass.width
    height: MC.AppMetrics.compass.height
    MC.NorthSign {
        id: sign
        objectName: "compassSign"
        north: -root.bearing
        degreesText: root.degreesText
        tooltipText: root.tooltipText
        ink: root.ink
        ground: root.background
        onClicked: root.north()
    }
}
