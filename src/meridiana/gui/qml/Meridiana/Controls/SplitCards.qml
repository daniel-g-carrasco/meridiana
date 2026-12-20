import QtQuick
import Meridiana.Theme
// A page made of two or more cards, one above the other (or side by side with orientation Qt.Horizontal), and between
// two of them a divider that the pointer and the keys move (Daniel 21/11/2026, Quotario's price list: two tables with a
// fixed line between them, «avrebbe senso renderle due schede separate»). The cards are its children; each keeps at
// least `least`; the shares are kept with the window's arrangement under `memoryKey` (M.DialogSizes, «split:» and the
// key: one for each page that gives one). The divider is the gap between the panels of the workbench (Theme.layout.GAP),
// drawn as SplitHandle, with the accent line of the workbench's handles while it is held. Up and Down (Left and Right)
// on a divider with the focus move it by a step; a double click shares the room out evenly again.
// `seam`: views that meet edge to edge (Meridiana's plan and 3D, Daniel 14/12/2026: «bordo a bordo con un bel
// divisore»): the cards part at a hair of the theme's line, the grip is `grip` wide across it and lies over both cards,
// and the pointer takes the divider's shape only on the grip. The hair takes the accent while held, focused or under
// the pointer. `weights`: the shares of a split never moved (a double click comes back to them), equal when empty.
Item {
    id: root
    property int orientation: Qt.Vertical
    property string memoryKey: ""
    property real least: Theme.size.PANEL_MIN
    readonly property real step: Theme.space.XL
    property bool seam: false
    property real grip: Theme.line.HAIR + 2 * Theme.space.XS
    property var weights: []
    default property alias cards: holder.data
    // Qt propagates an ancestor's visibility one child at a time. Keep the last
    // complete split until all cards have their own visibility back.
    readonly property var shown: holder.cardsInUse
    readonly property bool across: orientation === Qt.Horizontal
    readonly property real span: Math.max(0, across ? width : height)
    readonly property int dividerCount: Math.max(0, shown.length - 1)
    readonly property real gap: seam ? Theme.line.HAIR
                                : dividerCount ? Math.min(Theme.layout.GAP, span / dividerCount) : Theme.layout.GAP
    readonly property real room: Math.max(0, span - gap * dividerCount)
    readonly property real minimum: shown.length ? Math.min(Math.max(0, least), room / shown.length) : 0
    property var shares: []
    readonly property string sizeKey: memoryKey ? "split:" + memoryKey : ""
    function chosen() {
        const kept = DialogSizes.sizes[sizeKey]
        const list = shares.length === shown.length ? shares : kept && kept.length === shown.length ? kept : []
        return list.length ? list : weights.length === shown.length ? weights : shown.map(() => 1)
    }
    readonly property var layout: {
        const w = chosen(), sum = w.reduce((a, b) => a + b, 0) || 1
        let remaining = room
        let at = 0
        // Leave enough room for the following cards. The last one takes the exact remainder.
        return w.map((weight, index) => {
            const after = w.length - index - 1
            const size = after ? Math.max(minimum, Math.min(remaining - after * minimum, Math.round(room * weight / sum)))
                               : Math.max(0, remaining)
            const slot = {start: at, size}
            remaining -= size
            at += size + gap
            return slot
        })
    }
    function extents() { return layout.map(slot => slot.size) }
    // a divider moved: the two cards it parts share their room, each never under `least`
    function move(index, by) {
        const sizes = extents(), pair = sizes[index] + sizes[index + 1]
        const first = Math.max(minimum, Math.min(pair - minimum, sizes[index] + by))
        const next = sizes.slice(); next[index] = first; next[index + 1] = pair - first
        shares = next
    }
    function keep() {
        if (!sizeKey || room <= 0) return
        const next = Object.assign({}, DialogSizes.sizes); next[sizeKey] = extents(); DialogSizes.sizes = next
    }
    function even() { shares = weights.length === shown.length ? weights.slice() : shown.map(() => 1); keep() }
    Item {
        id: holder
        anchors.fill: parent
        property var cardsInUse: []
        property bool watching: false
        function updateCards() {
            if (!visible || !watching) return
            const list = []
            for (const card of children) if (card.visible) list.push(card)
            if (list.length !== cardsInUse.length || list.some((card, i) => card !== cardsInUse[i]))
                cardsInUse = list
        }
        onVisibleChildrenChanged: updateCards()
        onVisibleChanged: { watching = visible; updateCards() }
        Component.onCompleted: { watching = visible; updateCards() }
    }
    Repeater {
        model: root.shown.length
        Item {
            id: geometry
            required property int index
            readonly property Item card: root.shown[index] ?? null
            readonly property var slot: root.layout[index]
            Binding { target: geometry.card; property: "x"; value: root.across ? geometry.slot?.start ?? 0 : 0 }
            Binding { target: geometry.card; property: "y"; value: root.across ? 0 : geometry.slot?.start ?? 0 }
            Binding { target: geometry.card; property: "width"; value: root.across ? geometry.slot?.size ?? 0 : root.width }
            Binding { target: geometry.card; property: "height"; value: root.across ? root.height : geometry.slot?.size ?? 0 }
        }
    }
    Repeater {
        model: root.dividerCount
        SplitHandle {
            id: divider
            required property int index
            objectName: "splitDivider" + index
            orientation: root.across ? Qt.Vertical : Qt.Horizontal
            readonly property real at: root.layout[index + 1] ? root.layout[index + 1].start - root.gap : 0
            readonly property real reach: root.seam ? Math.max(root.gap, root.grip) : root.gap
            readonly property real lead: (reach - root.gap) / 2
            readonly property bool lit: drag.pressed || Theme.focusRing(divider) || root.seam && drag.containsMouse
            x: root.across ? at - lead : 0
            y: root.across ? 0 : at - lead
            width: root.across ? reach : root.width
            height: root.across ? root.height : reach
            activeFocusOnTab: true
            Accessible.role: Accessible.Separator
            Keys.onUpPressed: { root.move(index, -root.step); root.keep() }
            Keys.onLeftPressed: { root.move(index, -root.step); root.keep() }
            Keys.onDownPressed: { root.move(index, root.step); root.keep() }
            Keys.onRightPressed: { root.move(index, root.step); root.keep() }
            Rectangle { objectName: "splitDividerLine"
                x: root.across ? (root.seam ? divider.lead : Math.round((parent.width - width) / 2)) : 0
                y: root.across ? 0 : (root.seam ? divider.lead : Math.round((parent.height - height) / 2))
                color: divider.lit ? Theme.colors.accent : Theme.colors.line
                Behavior on color { ColorAnimation { duration: Theme.reducedMotion ? 0 : Theme.motion.QUICK } }
                width: root.across ? Theme.line.HAIR : parent.width; height: root.across ? parent.height : Theme.line.HAIR
                visible: root.seam || divider.lit }
            MouseArea {
                id: drag
                anchors.fill: parent
                hoverEnabled: root.seam
                cursorShape: root.across ? Qt.SplitHCursor : Qt.SplitVCursor
                property real start
                property real first
                onPressed: mouse => { const p = mapToItem(root, mouse.x, mouse.y); start = root.across ? p.x : p.y
                    first = root.extents()[divider.index]; divider.forceActiveFocus(Qt.MouseFocusReason) }
                onPressedChanged: dragGrip.track(this, pressed)
                onPositionChanged: mouse => {
                    if (!pressed) return
                    const p = mapToItem(root, mouse.x, mouse.y)
                    root.move(divider.index, first + (root.across ? p.x : p.y) - start - root.extents()[divider.index])
                }
                onReleased: root.keep()
                onDoubleClicked: root.even()
            }
        }
    }
}
