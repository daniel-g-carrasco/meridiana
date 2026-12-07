import QtQuick
import QtQuick.Templates as T
import Meridiana.Theme
import "TreeSelection.js" as TreeSelection
Surface {
    id: root
    property bool framed: true
    property bool sideSelection: false
    // Daniel 20/11/2026 (variant E of the sketches, F at hand): denser than Meridiana's tree.
    // `rowShape`: "inset" is the rows' shape of the kit's lists (ControlMetrics.rowInset, rowRadius, rowFill: a menu
    // entry's, lit under the pointer); "band" is Meridiana's band from side to side, the selection only.
    property string rowShape: "inset"
    // the text in the bar's condensed Plex
    property bool condensed: true
    // Allow long labels to use the row width at their own indentation.
    property bool wrapLabels: false
    // how far each level goes in (Meridiana: 20)
    property real indentStep: Theme.space.L
    // the air above and below the text of a row: the density chosen in the appearance settings (design.Rows)
    property real rowAir: Theme.rowAir
    // a single root (a total over everything) shown as a first row at the level of its children, without an arrow,
    // its children always shown
    property bool rootAsRow: false
    // a node's `amountRole` shown in a column at the right, in tabular figures, instead of inside its text
    property bool amountsRight: false
    property string amountRole: "amount"
    readonly property bool inset: rowShape === "inset"
    property real rowHeight: Math.ceil(Theme.measureText("Ag", "body", condensed).height) + rowAir
    property var model: []
    property var expandedIds: []
    property var selectedId: undefined
    property var cursorId: undefined
    readonly property int currentIndex: flattened.findIndex(row => row.node.id === cursorId)
    readonly property int count: flattened.length
    readonly property bool leadRow: rootAsRow && model.length === 1 && !!model[0].children && model[0].children.length > 0
    readonly property var flattened: leadRow ? [{node: model[0], depth: 0, lead: true}].concat(flatten(model[0].children, 0))
                                             : flatten(model, 0)
    // More rows of one group with Ctrl and Shift (R439): off by default. A node's `group` says what goes together.
    property bool multiSelect: false
    property var selectedIds: []
    property string selectionAnchor: ""
    signal activated(var node)
    function pick(id, ctrl, shift) {
        const done = TreeSelection.click(flattened.map(r => ({id: r.node.id, group: r.node.group || "", selectable: r.node.selectable})),
                                         selectedIds, selectionAnchor, id, ctrl, shift)
        selectedIds = done.selected; selectionAnchor = done.anchor
    }
    implicitWidth: Theme.size.READING / 2
    implicitHeight: root.rowHeight * Math.min(6, count)+2
    activeFocusOnTab: true
    Accessible.role: Accessible.Tree
    function flatten(nodes, depth) {
        let rows = []
        for (let node of nodes) {
            rows.push({node: node, depth: depth})
            if (node.children && expandedIds.indexOf(node.id) >= 0) rows = rows.concat(flatten(node.children, depth+1))
        }
        return rows
    }
    function toggle(index) {
        if (index < 0 || index >= count) return
        const node = flattened[index].node
        if (flattened[index].lead || !node.children || !node.children.length) return
        const next = expandedIds.slice()
        const at = next.indexOf(node.id)
        if (at < 0) next.push(node.id); else next.splice(at, 1)
        expandedIds = next
        if (currentIndex < 0) cursorId = node.id
    }
    // A click on the arrow, or a double click on the row, opens or closes a turn later: opening rebuilds the rows, and
    // the area that took the click would be destroyed while it is still handling it (the process fell on Linux,
    // 27/11/2026). The turn later is the tree's own (Later), which stays; the branch is remembered by its node, not by
    // its row.
    property var toggleAsked: undefined
    property Later toggleLater: Later {
        onTriggered: {
            const at = root.flattened.findIndex(row => row.node.id === root.toggleAsked)
            root.toggleAsked = undefined
            root.toggle(at)
        }
    }
    function toggleSoon(index) {
        if (index < 0 || index >= count) return
        toggleAsked = flattened[index].node.id
        toggleLater.ask()
    }
    function pointAtRow(index) {
        if (index >= 0 && index < count) cursorId = flattened[index].node.id
    }
    function select(index) {
        if (index >= 0 && index < count) {
            const node = flattened[index].node
            cursorId = node.id
            if (multiSelect) pick(node.id, false, false)
            else selectedId = node.id
            activated(node)
        }
    }
    Keys.onDownPressed: select(Math.min(count-1, currentIndex+1))
    Keys.onUpPressed: select(Math.max(0, currentIndex-1))
    Keys.onRightPressed: {
        if (currentIndex < 0) return
        const row = flattened[currentIndex]
        if (expandedIds.indexOf(row.node.id) < 0) toggle(currentIndex)
        else if (row.node.children && row.node.children.length) select(currentIndex+1)
    }
    Keys.onLeftPressed: {
        if (currentIndex < 0) return
        if (expandedIds.indexOf(flattened[currentIndex].node.id) >= 0) toggle(currentIndex)
        else {
            const depth = flattened[currentIndex].depth
            for (let i=currentIndex-1; i>=0; i--) if (flattened[i].depth < depth) { pointAtRow(i); break }
        }
    }
    Keys.onPressed: event => {
        if (event.key === Qt.Key_Home) { select(0); event.accepted = true }
        else if (event.key === Qt.Key_End) { select(count-1); event.accepted = true }
    }
    Keys.onReturnPressed: select(currentIndex)
    surfaceKind: "control"
    fill: framed ? Theme.colors.card : "transparent"
    borderWidth: framed ? Theme.line.HAIR : 0
    rounded: framed
    ListView { id: view; objectName: "surfaceScroll"; anchors.fill: parent; anchors.margins: root.framed ? 1 : 0
        anchors.rightMargin: root.framed ? 1 + Theme.size.SCROLLBAR : 0; clip: true; model: root.flattened; currentIndex: root.currentIndex
        onCurrentIndexChanged: if (currentIndex >= 0) positionViewAtIndex(currentIndex, ListView.Contain)
        delegate: MenuItem { required property var modelData; required property int index
            readonly property bool opens: !modelData.lead && !!modelData.node.children && modelData.node.children.length > 0
            readonly property var amount: root.amountsRight ? modelData.node[root.amountRole] : undefined
            // the edges' rule (ControlMetrics): the ground on the body's lines, the figures rowPad before its end
            width: ListView.view.width
            height: root.wrapLabels && titleLabel.lineCount > 1
                    ? Math.max(root.rowHeight, Math.ceil(titleLabel.contentHeight) + root.rowAir)
                    : root.rowHeight
            leftPadding: modelData.depth * root.indentStep + (root.inset ? ControlMetrics.rowGround(root.framed) : 0)
            rightPadding: root.inset ? ControlMetrics.rowGround(root.framed) + ControlMetrics.rowPad : Theme.space.XXS
            topPadding: 0; bottomPadding: 0
            highlighted: root.multiSelect ? root.selectedIds.indexOf(modelData.node.id) >= 0
                                         : root.selectedId === modelData.node.id
            text: modelData.node.text
            Accessible.role: Accessible.TreeItem; Accessible.name: text
            Accessible.selected: highlighted
            Accessible.focused: root.activeFocus && root.currentIndex === index
            background: Rectangle {
                x: root.inset ? ControlMetrics.rowGround(root.framed) : 0; width: parent.width - 2 * x
                radius: root.inset ? ControlMetrics.rowRadius : 0
                color: ControlMetrics.rowFill(parent.highlighted, root.inset && parent.hovered, root.enabled)
                border.width: Theme.focusRing(root) && root.currentIndex === index && !parent.highlighted ? Theme.line.FOCUS : 0
                border.color: Theme.colors.focus
                Rectangle {
                    visible: root.sideSelection && parent.parent.highlighted
                    width: Theme.space.XXS; height: parent.height - 2 * Theme.space.XXS
                    y: Theme.space.XXS; radius: width / 2; color: Theme.colors.select_fg
                }
            }
            contentItem: Row { id: line; spacing: Theme.space.XXS
                Item { width: 20; height: Math.min(parent.height, root.rowHeight)
                    opacity: line.parent.opens ? 1 : 0; anchors.top: parent.top
                    Chevron { anchors.fill: parent; open: root.expandedIds.indexOf(modelData.node.id) >= 0 }     // R592
                    MouseArea {
                        anchors.fill: parent; enabled: line.parent.opens
                        onClicked: {
                            root.forceActiveFocus(Qt.MouseFocusReason)
                            root.pointAtRow(index)
                            root.toggleSoon(index)
                        }
                    }
                    // the hand where a click opens or closes (Daniel 27/11/2026, as the tables' arrow); the row's
                    // MouseArea below lies over it and gives the window its shape, so it follows this one
                    HoverHandler { id: opener; enabled: line.parent.opens; cursorShape: Qt.PointingHandCursor } }
                Label { id: titleLabel; text: modelData.node.text; enabled: root.enabled
                    anchors.verticalCenter: parent.verticalCenter
                    condensed: root.condensed
                    width: Math.max(0, line.width - 20 - Theme.space.XXS - (figures.visible ? figures.implicitWidth + Theme.space.M : 0))
                    wrapMode: root.wrapLabels ? Text.Wrap : Text.NoWrap
                    elide: root.wrapLabels ? Text.ElideNone : Text.ElideRight }
                Label { id: figures; visible: line.parent.amount !== undefined && line.parent.amount !== ""
                    text: visible ? line.parent.amount : ""; enabled: root.enabled; anchors.verticalCenter: parent.verticalCenter
                    condensed: root.condensed; font.features: {"tnum": 1}
                    width: visible ? implicitWidth : 0; horizontalAlignment: Text.AlignRight }
            }
            onPressed: root.pointAtRow(index)
            // Moving focus away from a pressed MenuItem cancels its click on Qt 6.12.
            onClicked: { root.forceActiveFocus(Qt.MouseFocusReason); root.select(index) }
            onDoubleClicked: root.toggleSoon(index)
            MouseArea { anchors.fill: parent; enabled: root.multiSelect; acceptedButtons: Qt.LeftButton
                cursorShape: opener.hovered ? Qt.PointingHandCursor : Qt.ArrowCursor
                onPressed: mouse => {
                    mouse.accepted = !!(mouse.modifiers & (Qt.ControlModifier | Qt.ShiftModifier))
                    if (mouse.accepted) {
                        root.forceActiveFocus(Qt.MouseFocusReason); root.pointAtRow(index)
                        root.pick(modelData.node.id, !!(mouse.modifiers & Qt.ControlModifier), !!(mouse.modifiers & Qt.ShiftModifier))
                    }
                } }
        }
        // without a frame the bar scrolls in the card's margin beside the rows (the edges' rule, ControlMetrics)
        T.ScrollBar.vertical: ScrollBar { fades: false; parent: root; flickable: view; inMargin: !root.framed
            x: root.framed ? root.width-width-1 : root.width
            y: root.framed ? 1 : 0; height: root.height-2*y }
    }
    EdgeFades { flickable: view; spansSurface: !root.framed }
}
