import QtQuick
import QtQuick.Controls as C
import Meridiana.Theme
import "PillPlace.js" as Place

// R534: the field written over a view, one for all of them: the length of a plan's side (SideEditor, R336), the
// height of a corner in the 3D view. The ground and the ink of the plan's pills (label_bg, label_fg), the outline
// of the selection (sel) as wide as a focus, the radius of the plan's labels, the size of their text with digits all
// as wide as each other (as ViewPill), Theme.space.XXS above and below, the unit after the value. Before it, a
// number in a disc (the side's, as its pill) or a short word saying what the value is (the corner's «Quota da
// terra»). The 3D view's field was a white box with an accent border, three times as wide as its number, without a
// word or a unit (Daniel 07/11/2026: «non c'entra nulla a livello grafico con quanto c'è altrove»).
Rectangle {
    id: root
    // view_colours.PHOTO, as the plan and the scene give it (planColors, overlayColors)
    property var colours: ({label_bg: Theme.colors.overlay.glass, label_fg: Theme.colors.overlay.ink, sel: Theme.colors.overlay.pick})
    readonly property color ink: colours.label_fg
    readonly property color ground: colours.label_bg
    property string badge: ""
    property string label: ""
    property string unit: "m"
    property string sample: "0,00"
    // An editable dimension replaces an existing pill. Keep its centre and height and grow equally
    // on either side, up to the nearest edge. Beyond that the input scrolls under the cursor.
    property var pillBox: null
    property real badgeWidth: disc
    property var fallbackCentre: null
    readonly property real centreX: pillBox ? pillBox.x + pillBox.width / 2 : fallbackCentre?.x ?? 0
    readonly property real centreY: pillBox ? pillBox.y + pillBox.height / 2 : fallbackCentre?.y ?? 0
    readonly property real unitGap: unit === "°" ? 0 : metrics.advanceWidth(" ")
    readonly property real prefix: badge !== "" ? Theme.space.XXS + badgeWidth + Theme.space.XS
                                  : label !== "" ? labelText.x + labelText.implicitWidth + Theme.space.XS : Theme.space.S
    readonly property real suffix: unitGap + unitText.implicitWidth + Theme.space.S
    readonly property real digits: Math.max(metrics.advanceWidth(field.text), Theme.space.XXS)
    property real initialWidth: 0
    property alias text: field.text
    property alias input: field
    readonly property real disc: height-2*Theme.space.XXS
    readonly property font textFont: Qt.font({family: Theme.fontFamily, pixelSize: Theme.annotation.LABEL_SIZE, features: {"tnum": 1}})
    signal accepted()
    signal canceled()
    signal focusLost()
    height: pillBox ? pillBox.height : Place.height(metrics.height, 0, Theme.annotation.LABEL_PAD)
    // A compact side can be just its number. Leave at least one editable digit beside it.
    readonly property real minimum: Math.max(pillBox ? pillBox.width : 0, prefix + metrics.advanceWidth("0") + suffix)
    width: pillBox ? Math.max(minimum, Math.min(prefix + digits + suffix, 2 * Math.min(centreX, parent.width - centreX)))
                   : prefix + Math.max(initialWidth, metrics.advanceWidth(sample)) + suffix
    // A standalone field belongs to its layout. Only a dimension owns its position.
    Binding {
        when: !!root.parent && !!(root.pillBox || root.fallbackCentre)
        root.x: Math.max(0, Math.min(root.parent.width - root.width, root.centreX - root.width / 2))
        root.y: Math.max(0, Math.min(root.parent.height - root.height, root.centreY - root.height / 2))
    }
    radius: pillBox ? height / 2 : Theme.radius.PLAN_LABEL
    color: Qt.rgba(ground.r,ground.g,ground.b,1)
    border.width: Theme.line.FOCUS
    border.color: colours.sel
    function edit(value, select) {
        field.text=value
        initialWidth = digits
        field.forceActiveFocus()
        if (select !== false) field.selectAll()
    }
    FontMetrics { id: metrics; font: root.textFont }
    Rectangle {
        objectName: "overlayFieldBadge"
        visible: root.badge !== ""
        x: Theme.space.XXS; y: Theme.space.XXS; width: root.badgeWidth; height: root.disc; radius: height/2
        color: root.ink
        Icon {
            anchors.fill: parent
            badgeText: root.badge
            badgeFont: Qt.font({family: Theme.fontFamily, pixelSize: Theme.annotation.LABEL_SIZE,
                                weight: Theme.annotation.WEIGHT})
            color: root.ground
        }
    }
    Text {
        id: labelText
        objectName: "overlayFieldLabel"
        visible: root.label !== ""
        x: Theme.space.S
        anchors.baseline: field.baseline
        text: root.label; font: root.textFont; color: root.ink; opacity: .72
    }
    TextInput {
        id: field
        objectName: "overlayFieldInput"
        property alias textActions: textCommands
        TextActions { id: textCommands; editor: field; focusExit: () => root.focusLost(); numericPolicy: ({unit: root.unit, kind: root.unit === "m" ? "length" : "", minimum: -1e12, maximum: 1e12, decimals: 8}) }
        C.ContextMenu.menu: TextMenu { actions: textCommands }
        function openTextMenu(x, y) { const menu = C.ContextMenu.menu; if (!menu.visible) menu.popup(field, x, y) }
        ContextTap { onRequested: position => field.openTextMenu(position.x, position.y) }
        TapHandler { acceptedButtons: Qt.LeftButton; gesturePolicy: TapHandler.DragThreshold; onLongPressed: field.openTextMenu(point.position.x, point.position.y) }

        TextKeys { id: textKeys; editor: field; actions: textCommands; enabled: field.textKeysEnabled }
        property bool textKeysEnabled: true
        function handleTextKey(event) { if (textKeys.handle(event)) C.ContextMenu.menu.popup(field, 0, field.height) }
        Keys.forwardTo: [textKeys]

        readonly property real room: Math.max(0, root.width - root.prefix - root.suffix)
        width: root.pillBox ? Math.min(room, root.digits) : room
        x: root.prefix + (room - width) / 2
        horizontalAlignment: TextInput.AlignHCenter
        clip: true
        height: root.height; verticalAlignment: TextInput.AlignTop
        topPadding: ControlMetrics.textBaseline(height, metrics, Screen.devicePixelRatio) - metrics.ascent       // R582: as every field's
        color: root.ink; font: root.textFont; selectByMouse: true
        selectionColor: Qt.rgba(root.ink.r,root.ink.g,root.ink.b,64/255)
        selectedTextColor: root.ink
        // the paste's error said while the field has the focus: a tooltip, not a ring (the loader holds the condition)
        Loader { active: textCommands.pasteError !== "" && field.activeFocus
            sourceComponent: ToolTip { parent: root; text: textCommands.pasteError; visible: root.visible } }
        Keys.onReturnPressed: function(event) { root.accepted(); event.accepted=true }
        Keys.onEnterPressed: function(event) { root.accepted(); event.accepted=true }
        Keys.onEscapePressed: function(event) { root.canceled(); event.accepted=true }
        // Esc closes the field before the window's Esc (Shell/Workbench), wherever it opens: the plan and the 3D view
        // take it for their own fields, a panel's preview (Plant/TypicalPreview) has nothing above it that does
        Keys.onShortcutOverride: function(event) { if (event.key === Qt.Key_Escape) event.accepted = true }
        onActiveFocusChanged: if (!activeFocus && root.visible) {
            if (textCommands.menuActive) textCommands.pendingExit = true
            else { textCommands.pendingExit = false; root.focusLost() }
        }
    }
    Text {
        id: unitText
        x: field.x + field.width + root.unitGap
        anchors.baseline: field.baseline
        text: root.unit; font: root.textFont; color: root.ink
    }
}
