import QtQuick
import Meridiana.Theme
import Meridiana.Controls as M

// The summary of the Plant at the right of its bar, or above the plan when the bar has no room (R419): the modules and
// the inverters, and in a place of its own what is selected. Nothing moves when the selection changes: the place is
// kept empty with nothing selected. Narrow, the inverters, then the modules, give their place to the selection while
// there is one; the tooltip of a column says all of it.
// R794 (Daniel 10/12/2026, the plan of the touches, point 5, variant A): three figures, the kWp laid, the kW AC, the
// DC/AC, and a line more only for what is wrong (plant_summary.figure); wide, the selection is a fourth figure;
// narrower, it takes the ratio's place, then the inverters' (the ratio is in their tooltip), then the modules'.
Item {
    id: root
    objectName: "plant-strip"
    readonly property var totals: plantSummary.totals
    readonly property var chosen: plantSummary.selection
    readonly property real unit: Theme.type.BODY / 13
    readonly property bool wide: width >= 590 * unit
    readonly property bool three: width >= 420 * unit
    readonly property bool two: width >= 300 * unit
    M.InfoGroup {
        objectName: "plant-summary"
        anchors.fill: parent
        // the modules' column is the widest: it holds the longest line, the alarm of the modules not connected
        shares: root.wide ? [.29, .26, .19, .26] : root.three ? [.37, .33, .3] : root.two ? [.5, .5] : [1]
        columns: !root.totals.length ? [] : root.wide ? [root.totals[0], root.totals[1], root.totals[2], root.chosen]
            : root.three ? [root.totals[0], root.totals[1], root.chosen.key ? root.chosen : root.totals[2]]
            : root.two ? [root.totals[0], root.chosen.key ? root.chosen : root.totals[1]]
            : [root.chosen.key ? root.chosen : root.totals[0]]
    }
}
