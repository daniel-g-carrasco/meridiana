import QtQuick
import QtQuick.Templates as T
import Meridiana.Theme
T.Button {
    id: root
    property string tip: ""
    TextActions { id: descriptionCopy; target: root; readOnly: true; wholeText: textEditing.plainHtml(root.tip); copyLabel: textEditing.labels.description }
    // the menu of the tip's words (R683): opened by the right button and by the Menu key, not by Qt's ContextMenu,
    // whose touch handling let a pinch or a drag over a popup reach the button behind it (R570)
    // made at its first use: a menu made at once for every button of a page held the page up (Production and the
    // report stayed blank on a real screen)
    Component { id: descriptionMenuMaker; TextMenu { actions: descriptionCopy } }
    property var descriptionMenu: null
    // A host with its own context actions uses the same pointer and Menu key.
    property var contextActions: null
    function openDescriptionMenu(x, y) {
        if (contextActions) { contextActions.open(); return }
        if (!descriptionMenu) descriptionMenu = descriptionMenuMaker.createObject(root)
        descriptionMenu.popup(root, x, y)
    }
    TapHandler { acceptedButtons: Qt.RightButton; acceptedDevices: PointerDevice.Mouse | PointerDevice.TouchPad
        onTapped: eventPoint => root.openDescriptionMenu(eventPoint.position.x, eventPoint.position.y) }
    Keys.onMenuPressed: event => { root.openDescriptionMenu(0, root.height); event.accepted = true }
    property string iconName: ""
    // R731, sketch S1 (Daniel 22/11/2026, «da fare bene esteticamente [...] considerando contesto, scheda, spazi»): the job
    // this button started is in progress, `busyTip` its tooltip then (how to stop it). A button of its sign only wears
    // the job's ring round the sign (M.BusyRing, the size of the sign and its air, never more than the button), inside
    // the button, over nothing else, moving nothing; its sign is greyed and a click does not start the job again.
    property string busyTip: ""
    readonly property bool busy: busyTip !== ""
    readonly property bool ringed: busy && text === "" && iconName !== ""
    // Compact icon actions share the same square and all button states.
    property bool compact: false
    // R592: a button that opens a list of choices shows the full arrow (M.Arrow) after its text
    property bool menuArrow: false
    flat: false
    property bool groupHovered: false
    property bool groupMember: false
    property bool active: checked
    // R480 (Daniel 06/11/2026): a button that opens a menu. While the menu is open it stays pressed; a second click
    // closes it (the press closes the menu before the button hears it: Menu.closedAt says it was open); Esc and a
    // click outside close it as any menu. `menuBelow`: placed under the button, else where the menu says.
    property var menu: null
    property bool menuBelow: true
    // A shared popup can follow the whole split control, rather than its old owner.
    property Item menuAnchor: null
    readonly property bool menuShown: !!menu && menu.visible
    property bool menuAtPress: false
    // `menuOnPress`: opened at the press, as QToolButton's menu arrow (the tools' strips, test_integration)
    property bool menuOnPress: false
    // A menu made at its first use (PhaseSplitButton's): asked for before the press or the key that opens it
    signal menuWanted()
    onPressed: {
        if (!menu && menuOnPress) menuWanted()
        menuAtPress = !!menu && (menu.visible || Date.now() - (menu.closedAt || 0) < 400)
        if (menu && menuOnPress) { if (menu.visible) menu.close(); else if (!menuAtPress) openMenu() }
    }
    onClicked: if (menu && !menuOnPress) { if (menuAtPress) menu.close(); else openMenu() }
    function openMenu() {
        if (!menu) menuWanted()
        if (!menu) return
        if (menuAnchor) menu.parent = menuAnchor
        if (menuBelow && menu.parent) { const anchor = menuAnchor || root; const p = anchor.mapToItem(menu.parent, 0, anchor.height); menu.x = p.x; menu.y = p.y }
        if (menu.opener !== undefined) menu.opener = root
        menu.open()
    }
    // R555 (Daniel 13/11/2026: «il pulsante "Suggestions" ha la scritta che esce dai bordi»): the size follows the face
    // the button really has. `contentItem.implicitWidth` stayed bound to this file's own face, so a button that brings a
    // face of its own (Meridio's «Suggerimenti», a chevron and a word) kept the width of the plain text and let its
    // face out of the border; the control's implicitContent* follow whichever face is in place.
    implicitWidth: compact ? Theme.size.CHIP : Math.max(Theme.size.CONTROL, implicitContentWidth + leftPadding + rightPadding)
    implicitHeight: compact ? Theme.size.CHIP : Math.max(Theme.size.CONTROL, implicitContentHeight + 2 * Theme.space.XS)
    padding: compact ? Theme.space.XS : Theme.space.L
    topPadding: Math.min(padding, Theme.space.XS)
    bottomPadding: Math.min(padding, Theme.space.XS)
    hoverEnabled: true
    focusPolicy: Qt.StrongFocus
    // the style of its word: "strong" (13 px semibold) for a push button; "status" in the status bar, at the size of
    // the bar's words (plan of 10/12/2026, point 8: «Annulla» stood higher and heavier than its neighbours)
    property string textStyle: "strong"
    font.family: Theme.fontFamily
    font.pixelSize: (Theme.text[textStyle] || Theme.text.strong).size
    font.weight: (Theme.text[textStyle] || Theme.text.strong).weight
    // the baseline of its word, for a layout that sets texts and buttons on one line (Qt.AlignBaseline); a face of
    // its own gives its own contentItem.baselineOffset
    baselineOffset: contentItem ? contentItem.y + contentItem.baselineOffset : 0
    Accessible.name: text
    Accessible.description: tip
    // R598: no id inside the face, or Qt makes it even for a button that brings a face of its own (a deferred
    // delegate with an id is made at once): the Steppers' arrows, the head of every M.Section
    contentItem: Item {
        implicitWidth: children[0].implicitWidth
        implicitHeight: children[0].implicitHeight
        baselineOffset: children[0].y + children[0].children[1].y + children[0].children[1].baselineOffset
        Row { x: (parent.width - width) / 2; y: (parent.height - height) / 2; spacing: Theme.space.S
            // the icon in the kit's soft stroke (Icon's own colour, docs/30-icone.md), greyed while its job runs (R731)
            Icon { visible: root.iconName !== ""; name: root.iconName; centerInk: true; anchors.verticalCenter: parent.verticalCenter
                color: root.enabled && !root.busy ? Theme.colors.icon_ink : Theme.disabledText }
            Label { text: root.text; visible: text !== ""; font: root.font; enabled: root.enabled; anchors.verticalCenter: parent.verticalCenter }
            Arrow { visible: root.menuArrow; anchors.verticalCenter: parent.verticalCenter; active: root.hovered || root.menuShown }
        }
        // made only while the job runs (R598: most buttons never have one)
        Loader { active: root.ringed; anchors.centerIn: parent
            sourceComponent: BusyRing { objectName: "buttonRing"
                width: Math.min(Theme.icon.CONTROL + 2 * Theme.space.XS, root.width, root.height); height: width } }
    }
    background: Rectangle {
        radius: Theme.radius.CONTROL
        color: root.flat || !root.enabled ? "transparent" : Theme.colors.field
        Rectangle { anchors.fill: parent; radius: parent.radius
            color: !root.enabled ? "transparent" : root.down || root.menuShown || (root.flat && root.active) || (root.groupMember && root.hovered) ? Theme.colors.press : root.hovered || root.groupHovered ? Theme.colors.hover : "transparent" }
        Rectangle { anchors.fill: parent; radius: parent.radius; color: "transparent"
            border.width: Theme.focusRing(root) ? Theme.line.FOCUS : 0; border.color: Theme.colors.focus }
    }
    // R468: the tooltip only when it adds something to what the button shows (textShown: false for a face of its
    // own without the text; textCut: true when that face cuts the text).
    property bool textShown: true
    property bool textCut: false
    property bool ownToolTip: true
    readonly property string shownTip: busy ? busyTip : ControlMetrics.tipAdds(tip, textShown ? text : "", textCut) ? tip : ""
    // a click while the job runs does not reach the button's own handlers: the job is not started twice
    MouseArea { anchors.fill: parent; visible: root.busy; acceptedButtons: Qt.LeftButton }
    // R598: made only for a button that has a tooltip to show (most have none: a section's head, a number's steps), and
    // only when the pointer first comes (27/11/2026: made with every button it was half of a button's cost, 0.85 of
    // 1.56 ms on the laptop). Made, it stays; it opens after the hover goes on (`made`), so the first time waits the
    // same delay as the others.
    property bool tipMade: false
    onHoveredChanged: if (hovered) tipMade = true
    Loader { active: root.tipMade && root.ownToolTip && root.shownTip !== ""
        sourceComponent: Item { ToolTip { objectName: "controlTip"; parent: root; text: root.shownTip
            property bool made: false
            Component.onCompleted: made = true
            visible: made && root.hovered && root.shownTip !== "" && !root.menuShown } } }
}
