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
    property bool treeLines: true
    // how far each level goes in (Meridiana: 20)
    property real indentStep: ControlMetrics.chevronBox
    // the air above and below the text of a row: the density chosen in the appearance settings (design.Rows)
    property real rowAir: Theme.rowAir
    // a single root (a total over everything) shown as a first row at the level of its children, without an arrow,
    // its children always shown
    property bool rootAsRow: false
    // a node's `amountRole` shown in a column at the right, in tabular figures, instead of inside its text
    property bool amountsRight: false
    property string amountRole: "amount"
    // A changed total need not replace the flattened model and all its delegates.
    property var amountsById: null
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
    // The host owns the node names and decides which table rows a node accepts.
    property var canRename: null
    property var canDrop: null
    property var editingId: undefined
    signal renameRequested(var node, string text)
    signal rowsDropped(var keys, var node)
    function beginRename(id) {
        const row = flattened.find(entry => entry.node.id === id)
        if (!row || !canRename || !canRename(row.node)) return false
        cursorId = id
        editingId = id
        return true
    }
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
    function flatten(nodes, depth, stems = []) {
        let rows = []
        for (let i = 0; i < nodes.length; ++i) {
            const node = nodes[i], last = i === nodes.length - 1
            const open = node.children && node.children.length && expandedIds.indexOf(node.id) >= 0
            // Carry through only the ancestor stems that still have a sibling below this subtree.
            const axes = treeLines ? stems.slice() : []
            if (treeLines && depth) axes.push(depth - 1)
            if (treeLines && open) axes.push(depth)
            rows.push({node: node, depth: depth, last: last, axes: axes})
            if (open) rows = rows.concat(flatten(node.children, depth + 1,
                    treeLines && depth && !last ? stems.concat(depth - 1) : stems))
        }
        return rows
    }
    function toggle(index) {
        if (index < 0 || index >= count) return
        const node = flattened[index].node
        if (flattened[index].lead || !node.children || !node.children.length) return
        finishMotion()
        const before = flattened
        const next = expandedIds.slice()
        const at = next.indexOf(node.id)
        if (at < 0) next.push(node.id); else next.splice(at, 1)
        expandedIds = next
        if (currentIndex < 0) cursorId = node.id
        unfoldBranch(index, before)
    }
    // Daniel 10/12/2026, proposal 4 of 09/12/2026: the children of a branch opened grow from nought under it, the rows
    // below coming down with them; closing, the rows below come up over the gap. Theme.motion.FAST with EASE. The
    // rows are the new ones at once; a press or a key end the motion (finishMotion). Immediate with less motion and
    // for more rows than the view shows. `rowMotion: false` leaves it out.
    property bool rowMotion: true
    readonly property bool rowMotionOn: rowMotion && !Theme.reducedMotion
    onRowMotionOnChanged: if (!rowMotionOn) finishMotion()
    onModelChanged: finishMotion()
    onExpandedIdsChanged: finishMotion()
    property real unfold: 1
    property int arriveFirst: -1
    property int arriveLast: -1
    property int liftFrom: -1
    // Keep only the presentation of the outgoing rows until their clips close.
    // Selection and keyboard navigation already use the new flattened model.
    property var departing: []
    readonly property var painted: liftFrom >= 0 ? departing : flattened
    readonly property int firstMoving: liftFrom >= 0 ? liftFrom : arriveFirst
    readonly property int movingCount: liftFrom >= 0 ? departing.length - count : arriveLast - arriveFirst + 1
    readonly property real extent: liftFrom >= 0 ? 1 - unfold : unfold
    function unfoldBranch(index, before) {
        const change = count - before.length
        const shown = Math.max(1, Math.ceil(view.height / rowHeight))
        if (!rowMotionOn || !root.visible || !change || Math.abs(change) > shown) return
        if (change > 0) { arriveFirst = index + 1; arriveLast = index + change }
        else { departing = before; liftFrom = index + 1 }
        unfolding.restart()
    }
    function finishMotion() {
        if (!unfolding || (arriveFirst < 0 && liftFrom < 0)) return
        unfolding.stop()
        unfold = 1; arriveFirst = -1; arriveLast = -1; liftFrom = -1; departing = []
        // the rows in their places now, not at the next frame: the press that ended the motion is released on them
        view.forceLayout()
    }
    NumberAnimation { id: unfolding; objectName: "unfoldingMotion"; target: root; property: "unfold"; from: 0; to: 1
        duration: Theme.motion.FAST; easing.type: Theme.motion.EASE; onFinished: root.finishMotion() }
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
        finishMotion()
        if (index >= 0 && index < count) cursorId = flattened[index].node.id
    }
    function select(index) {
        finishMotion()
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
        finishMotion()
        if (event.key === Qt.Key_F2) event.accepted = beginRename(cursorId)
        else if (event.key === Qt.Key_Home) { select(0); event.accepted = true }
        else if (event.key === Qt.Key_End) { select(count-1); event.accepted = true }
    }
    Keys.onReturnPressed: select(currentIndex)
    surfaceKind: "control"
    fill: framed ? Theme.colors.card : "transparent"
    borderWidth: framed ? Theme.line.HAIR : 0
    rounded: framed
    ListView { id: view; objectName: "surfaceScroll"; anchors.fill: parent; anchors.margins: root.frameThickness
        onMovementStarted: root.finishMotion()
        anchors.rightMargin: root.innerLane ? root.frameThickness + Theme.size.SCROLLBAR : 0; clip: true; model: root.painted.length; currentIndex: root.currentIndex
        onCurrentIndexChanged: if (currentIndex >= 0) positionViewAtIndex(currentIndex, ListView.Contain)
        delegate: MenuItem { id: treeRow; required property int index
            // Keep the visual slots on reorder. A retiring slot can briefly outlive its row.
            readonly property var modelData: root.painted[index] ?? ({node: {text: ""}, depth: 0})
            readonly property bool opens: !modelData.lead && !!modelData.node.children && modelData.node.children.length > 0
            readonly property var amount: !root.amountsRight ? undefined
                : root.amountsById?.[modelData.node.id] ?? modelData.node[root.amountRole]
            // the edges' rule (ControlMetrics): the ground on the body's lines, the figures rowPad before its end
            width: ListView.view.width
            readonly property real restHeight: root.wrapLabels && titleLabel.lineCount > 1
                    ? Math.max(root.rowHeight, Math.ceil(titleLabel.contentHeight) + root.rowAir)
                    : root.rowHeight
            readonly property int branchStep: index - root.firstMoving + 1
            readonly property bool moving: root.firstMoving >= 0 && branchStep > 0 && branchStep <= root.movingCount
            readonly property bool hinge: root.firstMoving >= 0 && branchStep === 0
            implicitHeight: restHeight
            height: moving ? ControlMetrics.movingEdge(restHeight, root.extent) : restHeight
            clip: moving
            leftPadding: modelData.depth * root.indentStep + (root.inset ? ControlMetrics.rowGround(root.frameThickness > 0) : 0)
            rightPadding: root.inset ? ControlMetrics.rowGround(root.frameThickness > 0) + ControlMetrics.rowPad : Theme.space.XXS
            // a row that grows keeps its content where it rests, uncovered from the top (the foot's padding below
            // nought, so the content keeps the whole row's height inside the clip)
            topPadding: 0; bottomPadding: moving ? height - restHeight : 0
            highlighted: root.multiSelect ? root.selectedIds.indexOf(modelData.node.id) >= 0
                                         : root.selectedId === modelData.node.id
            text: modelData.node.text
            Accessible.role: Accessible.TreeItem; Accessible.name: text
            Accessible.selected: highlighted
            Accessible.focused: root.activeFocus && root.currentIndex === index
            background: Rectangle {
                x: root.inset ? ControlMetrics.rowGround(root.frameThickness > 0) : 0; width: parent.width - 2 * x
                radius: root.inset ? ControlMetrics.rowRadius : 0
                color: ControlMetrics.rowFill(parent.highlighted || targetArea.containsDrag, root.inset && parent.hovered, root.enabled)
                border.width: Theme.focusRing(root) && root.currentIndex === index && !parent.highlighted ? Theme.line.FOCUS : 0
                border.color: Theme.colors.focus
                Rectangle {
                    visible: root.sideSelection && parent.parent.highlighted
                    width: Theme.space.XXS; height: parent.height - 2 * Theme.space.XXS
                    y: Theme.space.XXS; radius: width / 2; color: Theme.colors.select_fg
                }
            }
            Repeater {
                model: treeRow.modelData.axes || []
                delegate: TreeBranch {
                    required property int modelData
                    readonly property bool tracing: (treeRow.moving || treeRow.hinge)
                        && modelData >= (root.painted[root.firstMoving - 1]?.depth ?? 0)
                    progress: tracing ? root.extent : 1
                    step: tracing ? treeRow.branchStep : 0
                    steps: tracing ? root.movingCount + 1 : 1
                    twig: modelData === treeRow.modelData.depth - 1
                    last: treeRow.modelData.last
                    x: treeRow.contentItem.x + (modelData - treeRow.modelData.depth) * root.indentStep
                       + arrowBox.width / 2 - ControlMetrics.branchLine / 2
                    y: modelData === treeRow.modelData.depth
                       ? arrowBox.y + treeRow.contentItem.y + ControlMetrics.branchTop(arrowBox) : 0
                    height: Math.max(0, treeRow.restHeight - y)
                    ink: ControlMetrics.treeInk
                }
            }
            contentItem: Row { id: line; spacing: Theme.space.XXS
                Item { id: arrowBox; width: ControlMetrics.chevronBox; height: Math.min(parent.height, root.rowHeight)
                    opacity: line.parent.opens ? 1 : 0; anchors.top: parent.top
                    Chevron { anchors.fill: parent; open: treeRow.hinge || root.expandedIds.indexOf(modelData.node.id) >= 0 }     // R592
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
                    width: Math.max(0, line.width - arrowBox.width - Theme.space.XXS - (figures.visible ? figures.implicitWidth + Theme.space.M : 0))
                    wrapMode: root.wrapLabels ? Text.Wrap : Text.NoWrap
                    elide: root.wrapLabels ? Text.ElideNone : Text.ElideRight }
                Loader {
                    active: titleLabel.truncated && treeRow.hovered
                    sourceComponent: Item {
                        ToolTip { parent: treeRow; text: treeRow.text; visible: treeRow.hovered && !treeRow.pressed }
                    }
                }
                Label { id: figures; visible: line.parent.amount !== undefined && line.parent.amount !== ""
                    text: visible ? line.parent.amount : ""; enabled: root.enabled; anchors.verticalCenter: parent.verticalCenter
                    condensed: root.condensed; font.features: {"tnum": 1}
                    width: visible ? implicitWidth : 0; horizontalAlignment: Text.AlignRight }
            }
            DropArea {
                id: targetArea
                anchors.fill: parent
                keys: ["casa-table-rows"]
                enabled: !!root.canDrop
                onEntered: drag => { drag.accepted = !!drag.source && root.canDrop(drag.source.dragKeys, modelData.node) }
                onDropped: drop => {
                    drop.accepted = !!drop.source && root.canDrop(drop.source.dragKeys, modelData.node)
                    if (drop.accepted) root.rowsDropped(drop.source.dragKeys.slice(), modelData.node)
                }
            }
            Loader {
                active: root.editingId !== undefined && root.editingId === modelData.node.id
                x: line.x + titleLabel.x; y: 0; width: titleLabel.width; height: parent.height
                z: 2
                sourceComponent: TextField {
                    objectName: "treeNameEditor"
                    Component.onCompleted: {
                        text = modelData.node.text
                        forceActiveFocus()
                        selectAll()
                    }
                    function finish(save) {
                        if (root.editingId !== modelData.node.id) return
                        const node = modelData.node, value = text.trim()
                        root.editingId = undefined
                        root.forceActiveFocus()
                        if (save && value && value !== node.text) root.renameRequested(node, value)
                    }
                    onAccepted: finish(true)
                    Keys.onEscapePressed: finish(false)
                    onActiveFocusChanged: if (!activeFocus && root.editingId === modelData.node.id) root.editingId = undefined
                }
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
        T.ScrollBar.vertical: ScrollBar { fades: false; parent: root; flickable: view; inMargin: !root.innerLane
            x: root.innerLane ? root.width-width-root.frameThickness : root.width
            y: root.frameThickness; height: root.height-2*y }
    }
    EdgeFades { flickable: view; spansSurface: !root.framed }
}
