import QtQuick
import Meridiana.Theme

// The tools over a view (Meridiana's plan and 3D, Daniel 14/12/2026, study «vista-spazio»: A with B's column). At the
// top left, in a row, as long as the row holds them; when it does not, in a column down the left side if the column
// shows at least one tool more than the row would; what holds in neither goes in «…», in its groups and with its state.
// The first tool never moves: the bar starts where the view puts it, and only its length changes.
// The tools are the children, in their order. Each says how long it stays (`toolRank`: lower stays longer), the group
// it belongs to (`toolGroup`: a hair parts two groups) and, when it only goes with others, their common name
// (`toolPair`: the zoom's + and −, the three views). A tool hidden by itself (visible false) takes no room; a tool with
// `toolMenuOnly` stands only in «…» (what the view has put away, e.g. the 3D's cube); `toolToggle`, a tool that is on
// or off (its entry in «…» shows the check). A Loader stands for the tool it loads. `roomWidth` and `roomHeight` are the most the row and the column may take, the bar's frame included.
Surface {
    id: root
    default property alias tools: holder.data
    property real roomWidth: Number.POSITIVE_INFINITY
    property real roomHeight: Number.POSITIVE_INFINITY
    property string moreTip: ""
    property string moreName: "viewMore"
    readonly property real inset: Theme.space.XXS + Theme.line.HAIR
    readonly property real gap: Theme.line.HAIR
    readonly property real rule: Theme.line.HAIR
    readonly property bool vertical: arrangement.vertical
    readonly property var placed: arrangement.placed
    readonly property var stowed: arrangement.stowed
    readonly property Item moreButton: more
    width: arrangement.width
    height: arrangement.height
    // the bar's frame is the kit's surface of a view's control (radius of a control, the theme's line); its content
    // is cut by it (no mask needed for a bar), so the tools put away stand outside it and nothing reaches them
    surfaceKind: "view"
    fill: Theme.colors.panel
    maskContent: false

    function button(tool) { return tool && tool.item !== undefined && tool.item !== null ? tool.item : tool }
    function stays(tool) { return tool && tool.toolRank !== undefined && tool.visible }
    // A Loader with toolCompactMenu swaps its split and square buttons with the bar's orientation.
    // Measure both layouts from the kit metrics so the choice never depends on which button is loaded.
    function extent(tool, vertical, crossAxis = false) {
        const width = crossAxis ? vertical : !vertical
        if (tool.toolCompactMenu === true)
            return Math.ceil(ControlMetrics.viewButton + (width && !vertical ? ControlMetrics.viewArrow : 0))
        return Math.ceil(width ? tool.implicitWidth : tool.implicitHeight)
    }
    // the lengths of the tools kept, along the row or the column: the frame, the tools, a hair between two
    // tools and one more between two groups, and «…» when something is left out
    function measure(units, kept, vertical, withMore) {
        let total = 2 * root.inset, count = 0, previous = null
        for (const unit of units) {
            if (!kept.has(unit)) continue
            for (const tool of unit.tools) {
                if (previous) total += root.gap + (previous.toolGroup !== tool.toolGroup ? root.rule + root.gap : 0)
                total += root.extent(tool, vertical)
                previous = tool
                count++
            }
        }
        if (withMore) total += (previous ? 2 * root.gap + root.rule : 0) + root.extent(more, vertical)
        return {total, count}
    }
    function best(units, ranked, room, vertical, menuOnly) {
        for (let k = units.length; k >= 0; k--) {
            const kept = new Set(ranked.slice(0, k))
            const left = k < units.length || menuOnly
            const size = measure(units, kept, vertical, left)
            if (size.total <= room || k === 0) return {kept, count: size.count, left}
        }
    }
    readonly property var arrangement: {
        const tools = []
        for (const child of holder.children) if (stays(child)) tools.push(child)
        const units = [], menuOnly = []
        for (const tool of tools) {
            if (tool.toolMenuOnly) { menuOnly.push(tool); continue }
            const last = units.length ? units[units.length - 1] : null
            if (last && tool.toolPair && last.pair === tool.toolPair) {
                last.tools.push(tool)
                last.rank = Math.min(last.rank, tool.toolRank)
            } else {
                units.push({pair: tool.toolPair || "", rank: tool.toolRank, tools: [tool], order: units.length})
            }
        }
        const ranked = units.slice().sort((a, b) => a.rank - b.rank || a.order - b.order)
        const row = best(units, ranked, roomWidth, false, menuOnly.length > 0)
        const column = best(units, ranked, roomHeight, true, menuOnly.length > 0)
        const vertical = column.count > row.count
        const chosen = vertical ? column : row
        const placed = [], stowed = [], rules = []
        let at = inset, previous = null, thickness = 0
        for (const unit of units) {
            for (const tool of unit.tools) {
                if (!chosen.kept.has(unit)) { stowed.push(tool); continue }
                if (previous) {
                    at += gap
                    if (previous.toolGroup !== tool.toolGroup) { rules.push(at); at += rule + gap }
                }
                placed.push({tool, at})
                at += extent(tool, vertical)
                thickness = Math.max(thickness, extent(tool, vertical, true))
                previous = tool
            }
        }
        for (const tool of menuOnly) stowed.push(tool)
        // «…»'s entries: the tools put away, a rule between two groups
        const entries = []
        for (const tool of stowed) {
            if (entries.length && entries[entries.length - 1].tool.toolGroup !== tool.toolGroup) entries.push({tool: null, rule: true})
            entries.push({tool, rule: false})
        }
        let moreAt = -1
        if (chosen.left) {
            if (previous) { at += gap; rules.push(at); at += rule + gap }
            moreAt = at
            at += extent(more, vertical)
            thickness = Math.max(thickness, extent(more, vertical, true))
        }
        const length = at + inset, side = thickness + 2 * inset
        return {vertical, placed, stowed, entries, rules, moreAt, width: vertical ? side : length, height: vertical ? length : side}
    }
    Later { id: placeLater; onTriggered: root.place() }
    onArrangementChanged: placeLater.ask()
    Component.onCompleted: place()
    function place() {
        const a = arrangement
        for (const entry of a.placed) {
            const tool = entry.tool
            tool.x = a.vertical ? Math.round((a.width - tool.width) / 2) : entry.at
            tool.y = a.vertical ? entry.at : Math.round((a.height - tool.height) / 2)
        }
        // out of the frame, cut by it (clip)
        for (const tool of a.stowed) { tool.x = -tool.width - root.width - 1; tool.y = 0 }
    }
    Item { id: holder; objectName: "viewToolsHolder"; anchors.fill: parent }
    Repeater {
        model: root.arrangement.rules
        Rectangle {
            required property real modelData
            color: Theme.colors.line
            x: root.vertical ? (root.width - width) / 2 : modelData
            y: root.vertical ? modelData : (root.height - height) / 2
            width: root.vertical ? Theme.icon.CONTROL : root.rule
            height: root.vertical ? root.rule : Theme.icon.CONTROL
        }
    }
    ToolButton {
        id: more
        objectName: root.moreName
        compact: true
        focusPolicy: Qt.NoFocus
        visible: root.arrangement.moreAt >= 0
        iconName: "ellipsis"
        tip: root.moreTip
        x: root.vertical ? Math.round((root.width - width) / 2) : root.arrangement.moreAt
        y: root.vertical ? root.arrangement.moreAt : Math.round((root.height - height) / 2)
        menu: moreMenu
    }
    // what is put away, in its order and its groups, each with its state; a tool with a menu of its own opens it here
    Menu {
        id: moreMenu
        objectName: root.moreName + "Menu"
        Instantiator {
            model: root.arrangement.entries
            delegate: MenuItem {
                required property var modelData
                objectName: modelData.rule ? "" : root.moreName + "-" + (modelData.tool.objectName || (tool ? tool.objectName : ""))
                rule: modelData.rule
                readonly property Item tool: modelData.rule ? null : root.button(modelData.tool)
                readonly property bool toggle: !modelData.rule && modelData.tool.toolToggle === true
                readonly property var words: (tool && tool.tip ? tool.tip : "").match(/^(.*) \(([^()]+)\)$/)
                text: words ? words[1] + "\t" + words[2] : tool ? tool.tip || tool.text || "" : ""
                iconName: tool ? tool.iconName || "" : ""
                checkable: !!tool && (toggle || tool.checkable || tool.checked)
                checked: !!tool && tool.checked
                enabled: !!tool && tool.enabled
                onTriggered: {
                    if (!tool) return
                    if (tool.menu) tool.menu.popup(more, 0, more.height)
                    else tool.clicked()
                    // the tool says whether it is on, not the entry's own click
                    checked = Qt.binding(() => !!tool && tool.checked)
                }
            }
            onObjectAdded: (index, object) => moreMenu.insertItem(index, object)
            onObjectRemoved: (index, object) => moreMenu.removeItem(object)
        }
    }
}
