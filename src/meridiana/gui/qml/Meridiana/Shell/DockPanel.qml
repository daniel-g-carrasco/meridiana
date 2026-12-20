import QtQuick
import Meridiana.Theme
import Meridiana.Controls as M

M.Card {
    id: panel
    property string panelId
    property string zone
    property bool opened: true
    property bool phaseAllowed: true
    property bool phaseLeaving: false
    property var workspace
    property var members: workspace ? workspace.tabMembers(zone) : []
    property bool stacked: workspace ? workspace.stackedHere(panel) : false
    // carried, a card is drawn (its picture goes with the pointer) even when it was a tab behind the one shown
    property bool selected: !workspace || stacked || moving || workspace.activePanel(zone) === panelId
    // one of the tabs of a group: a card carried is out of its group (Workbench.tabMembers) and shows its title
    readonly property bool grouped: !stacked && !floating && members.length > 1 && members.some(p => p.panelId === panelId)
    // Carried, it keeps its size: its picture is what goes with the pointer.
    property rect frozen
    readonly property rect placed: moving ? frozen : floating || !workspace ? Qt.rect(floatX,floatY,floatWidth,floatHeight) : workspace.place(panel)
    property real floatX: Theme.space.XXXL
    property real floatY: Theme.space.XXXL
    property real floatWidth: Theme.size.READING
    property real floatHeight: Theme.size.READING
    property bool floating: zone === "floating"
    property bool moving: workspace && workspace.draggedPanel === panelId
    clip: true
    // A docked card masks its content only when the content meets its edges (flush): otherwise nothing of it reaches
    // the corners. The mask would cost a layer for each card, and under the software renderer it draws the content
    // through a raster with the content's own items at opacity 0, which the tests' walks of the window read as hidden
    maskContent: flush
    layoutWidth: workspace && (workspace.draggedPanel!=="" || workspace.settling) ? placed.width : width
    layoutHeight: workspace && (workspace.draggedPanel!=="" || workspace.settling) ? placed.height : height
    // R37 (Daniel 21/11/2026: «il ridimensionamento delle schede è molto scattante in qualsiasi fase»): while an
    // edge of the workspace is dragged what the card holds keeps its size, laid out again once at the release. The
    // card itself, its head and its cross follow the pointer. Before, every pixel laid out the whole inspector again
    // (30-45 ms a step on the Plant inspector). Since the kit's live drag (r39): only when the steps measured cost too
    // much (Workbench.qml, workspace.holdContent); otherwise what the card holds follows the edge live.
    property size held
    readonly property bool holding: !!(workspace && workspace.resizing && workspace.holdContent)
    onHoldingChanged: if (holding) held=Qt.size(contentItem.width, contentItem.height)
    bodyWidth: holding ? held.width : -1
    bodyHeight: holding ? held.height : -1
    closable: true
    closeTip: L.closeCard
    color: Theme.colors.panel
    // Carried, its picture goes with the pointer, and the place it left closes (ui/dock_motion.py Reflow).
    M.PhaseFade {
        target: panel
        current: panel.opened && panel.phaseAllowed && (panel.floating || panel.selected)
        leaving: panel.phaseLeaving && panel.opened
        animated: !!(panel.workspace && panel.workspace.phaseTransition)
        suppressed: !!(panel.moving && panel.workspace && (panel.workspace.ghostReady || panel.workspace.landing))
    }
    z: floating ? 20 : 0
    x: placed.x
    y: placed.y
    width: placed.width
    height: placed.height
    onClosed: { opened=false; workspace.arrangementChanged() }
    DockMotion on x { settling: workspace && workspace.settling && !panel.moving }
    DockMotion on y { settling: workspace && workspace.settling && !panel.moving }
    DockMotion on width { settling: workspace && workspace.settling && !panel.moving }
    DockMotion on height { settling: workspace && workspace.settling && !panel.moving }
    // R637: what it holds stands ControlMetrics.cardMargin from its border on the four sides (from the head's row above)
    flush: workspace?.panelFlush?.(panelId) === true
    bodyMargin: M.ControlMetrics.cardMargin
    // R528: the cards grouped as tabs have the segmented control of Checks (Controls/Segments) at their head, under
    // the title, as wide as the body: a click brings a card forward, the card shown is the raised segment, a long
    // name is cut with the dots and its tooltip says it whole. A tab carried away takes its card out of the group,
    // as the title does for the card shown (Daniel: «come mai le linguette nel caso di schede sovrapposte non sono
    // di questo tipo?»).
    // R632 (Daniel 15/11/2026: «è possibile dare a queste linguette delle dimensioni più piccole (anche perché quando si
    // impilano scheda in basso, con Verifiche, diventano larghissime) e spostarle da lì mettendole nella riga sopra?
    // praticamente di fianco a "?" e alla "X"»): they stand in the head's row, where the title stands alone, as wide
    // as their words (the segments' own measure), the «?» and the cross at the right of the same row; the row of their
    // own under the head is gone. Where they do not fit (a narrow column, many cards) they share the room left of the
    // «?» in proportion to their words, a cut name ends with the dots and its tooltip says it whole, as before.
    // R528 (r23-f5): the tabs say the titles, the one shown raised: the head does not say it again beside them
    titleShown: !panel.grouped
    // R632: what the head's start takes, the title or the tabs: a page that lays its own tools in the head (Checks,
    // ChecksPage.titleWidth) starts them after it
    readonly property real headLead: panel.grouped ? groupTabs.width : Theme.measureText(title, "title").width
    Item {
        id: tabLane
        parent: panel.headRow
        // the lane whose tab is being carried stays until the release, its grip holding the pointer; left alone, its
        // card shows its title meanwhile, and the lane takes no room and draws nothing beside it (the kit's DockPanel)
        visible: panel.grouped || tabGrip.carrying
        opacity: panel.grouped ? 1 : 0
        width: panel.grouped ? panel.headRow.width : 0
        height: panel.grouped ? panel.headRow.height : 0
        // Daniel 18/12/2026 (the title bars all of one size, the same gap from every thing): the tabs are a control high
        // on one line, from the bar's start to the «?» or the cross, as the title they replace; a long name ends with
        // the dots and its tooltip says it whole (Segments; the kit's DockPanel)
        M.Segments {
            id: groupTabs; objectName: panel.panelId+"GroupTabs"
            width: tabLane.width; height: tabLane.height
            model: visible ? panel.members.map(p=>({text:p.title,tip:p.title})) : []
            currentIndex: panel.members.findIndex(p=>p.panelId===panel.panelId)
            onActivated: index => panel.workspace.selectPanel(panel.members[index].panelId)
            function indexAt(x) { for(let i=0;i<panel.members.length;i++) if(x-leftPadding<segmentX(i)+segmentWidth(i)) return i; return panel.members.length-1 }
            // Over the segments, leaving them the hover (their tooltip): a click chooses the segment under it, a press
            // carried past the theme's distance carries that segment's card (its picture, even if it is behind the
            // one shown, which stays). A DragHandler here took the click of the segment for a drag.
            Grip {
                id: tabGrip
                objectName: panel.panelId+"GroupTabsGrip"
                anchors.fill: parent; z: 1
                tabs: true
            }
        }
    }
    // R570: carried off its column it floats over the views: it keeps the pointer where its content does not take it
    M.PointerShield { parent: panel; enabled: panel.floating; radius: Theme.radius.CARD }
    // Daniel 18/12/2026 («il puntatore di spostamento compare solo sul punto che serve davvero a trascinare», the
    // kit's DockPanel): a card is carried from its title when it stands alone, from its own tab when it is in a group
    // (the segments' grip above); the four arrows show there and nowhere else, never on the rest of the head nor on
    // its commands. The rest of the head only opens the title's menu with the right button.
    Grip {
        objectName: panel.panelId + "TitleDrag"
        parent: panel.titleItem
        visible: !panel.grouped
        anchors.fill: parent
        onDoubleClicked: panel.workspace.floatPanel(panel.panelId)
    }
    MouseArea {
        objectName: panel.panelId + "HeadMenu"
        parent: panel.headRow.parent
        z: -1
        x: -parent.x
        y: -parent.y
        width: parent.x + parent.width
        height: parent.y + parent.height
        acceptedButtons: Qt.RightButton
        onPressed: mouse => { const p = mapToItem(panel.workspace, mouse.x, mouse.y); panel.workspace.titleMenuAt(p.x, p.y) }
    }
    // A press carries its card only past the theme's distance (Theme.space.M): a click on a tab only brings it forward.
    component Grip: MouseArea {
        property bool tabs: false
        property point start
        property var card
        property bool carrying: false
        cursorShape: Qt.SizeAllCursor
        acceptedButtons: Qt.LeftButton | Qt.RightButton
        preventStealing: true
        onPressed: mouse => {
            carrying = false
            start = mapToItem(panel.workspace, mouse.x, mouse.y)
            card = tabs ? panel.members[groupTabs.indexAt(mouse.x)] : panel
            if (mouse.button === Qt.RightButton) panel.workspace.titleMenuAt(start.x, start.y)
        }
        onPressedButtonsChanged: dragGrip.track(this, !!(pressedButtons & Qt.LeftButton), Qt.SizeAllCursor)
        onPositionChanged: mouse => {
            if (!(mouse.buttons & Qt.LeftButton) || !card) return
            const pos = mapToItem(panel.workspace, mouse.x, mouse.y)
            if (!carrying && Math.abs(pos.x-start.x) + Math.abs(pos.y-start.y) > Theme.space.M) {
                carrying = true
                panel.workspace.beginDrag(card, start)
            }
            if (carrying) panel.workspace.moveDrag(pos)
        }
        onReleased: mouse => {
            if (mouse.button !== Qt.LeftButton) return
            if (carrying) panel.workspace.finishDrag()
            else if (tabs && card) panel.workspace.selectPanel(card.panelId)
            carrying = false
        }
        onCanceled: {
            if (carrying) panel.workspace.cancelDrag()
            carrying = false
        }
    }
    MouseArea {
        parent: panel; visible: panel.floating
        anchors.right: parent.right; anchors.bottom: parent.bottom
        width: Theme.space.L; height: width; cursorShape: Qt.SizeFDiagCursor
        property point start
        property real oldWidth
        property real oldHeight
        onPressed: mouse => { start=mapToItem(panel.workspace,mouse.x,mouse.y); oldWidth=panel.width; oldHeight=panel.height }
        onPressedChanged: dragGrip.track(this, pressed)
        onPositionChanged: mouse => {
            if (!pressed) return
            const p=mapToItem(panel.workspace,mouse.x,mouse.y)
            panel.floatWidth=Math.max(Theme.size.PANEL_MIN,oldWidth+p.x-start.x)
            panel.floatHeight=Math.max(Theme.size.PANEL_MIN,oldHeight+p.y-start.y)
        }
    }
}
