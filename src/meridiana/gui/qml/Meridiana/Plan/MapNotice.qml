import QtQuick
import QtQuick.Templates as T
import Meridiana.Theme
import Meridiana.Controls as Controls

// Keep the plan usable. A single dismissible line moves its actions below the
// explanation when space is tight. The full background menu stays in the view bar.
Rectangle {
    id: root
    objectName: "mapNotice"
    property var maps: null                 // the MapController
    property string chooseText: ""
    property string importText: ""
    property string closeText: ""
    property real rightLimit: parent ? parent.width : 0
    readonly property int project: notice.project || 0
    readonly property string source: maps ? maps.choice || "" : ""
    onProjectChanged: closedText = ""
    onSourceChanged: closedText = ""
    onMessageChanged: if (!message) closedText = ""
    property string closedText: ""          // the message closed: it comes back only when another one comes
    signal chooseBackground()
    signal allowMaps()
    signal preferences(string section)
    signal requestLocalImage()
    readonly property var notice: maps ? maps.notice : ({})
    readonly property string message: notice.text || ""
    readonly property string command: notice.action || ""
    readonly property bool loading: notice.kind === "loading"
    property bool loadingVisible: false
    onLoadingChanged: loadingVisible = false
    Timer { interval: Theme.motion.PATIENCE; running: root.loading && !root.loadingVisible; onTriggered: root.loadingVisible = true }
    readonly property color ink: Theme.colors.overlay.ink
    readonly property real room: Math.max(0, rightLimit - x)
    readonly property real padding: Theme.space.M + Theme.space.XXS
    readonly property real gap: Theme.space.S
    readonly property real mainWidth: primary.visible ? primary.width + actions.spacing : 0
    readonly property real minimum: mainWidth + close.implicitWidth + padding
    // When a replacement map is already visible, keep its one-line switcher (R463).
    // If the map itself is missing, keep the full reason above the actions.
    readonly property bool replaced: !!notice.replaced
    readonly property bool stacked: !replaced && room < minimum + gap + textWidth
    readonly property real extra: room - minimum - (stacked ? 0 : gap + (replaced ? Math.min(textWidth, room / 3) : textWidth))
    visible: message !== "" && message !== closedText && room > 0 && (!loading || loadingVisible)
    width: Math.min(room, root.textWidth + padding + gap + actions.implicitWidth)
    height: stacked ? words.implicitHeight + Theme.space.S + Theme.size.CONTROL : Theme.size.CONTROL
    readonly property real textWidth: Math.ceil(measure.implicitWidth) + Theme.space.XXS
    Text {
        id: measure
        visible: false
        text: root.message
        textFormat: Text.PlainText
        font: words.font
        renderType: words.renderType
    }
    radius: Theme.radius.CONTROL
    color: Theme.colors.overlay.glass
    clip: true
    HoverHandler { cursorShape: Qt.ArrowCursor }
    TapHandler {}                           // a click on the line goes to no tool of the plan under it

    // PySide resolves inline component names against registered Python types when
    // reading childItems(). Keep this distinct from assistant_chat.Action.
    component MapNoticeButton: T.AbstractButton {
        id: action
        property string iconName: ""
        property string compact: ""
        hoverEnabled: true
        focusPolicy: Qt.NoFocus
        implicitHeight: Theme.size.CONTROL - 2 * Theme.space.XXS
        implicitWidth: iconName ? implicitHeight : Math.ceil(actionSize.advanceWidth) + 2 * Theme.space.S
        TextMetrics { id: actionSize; font: word.font; text: action.text }
        Accessible.name: text
        contentItem: Item {
            Text { id: word; visible: !action.iconName; anchors.centerIn: parent
                text: action.compact && action.width < action.implicitWidth ? action.compact : action.text
                width: Math.max(0, action.width - 2 * Theme.space.S); elide: Text.ElideRight
                font.family: Theme.fontFamily; font.pixelSize: Theme.text.secondary.size; font.weight: Font.DemiBold
                color: root.ink }
            Controls.Icon { visible: !!action.iconName; anchors.centerIn: parent; width: 14; height: 14
                name: action.iconName; color: root.ink; dimDisabled: false }
        }
        background: Rectangle { radius: Theme.radius.INNER
            color: action.down ? Theme.colors.overlay.press : action.hovered ? Theme.colors.overlay.hover : "transparent" }
    }

    Controls.CopyLabel {
        id: words
        objectName: "mapNoticeText"
        x: Theme.space.M
        y: root.stacked ? Theme.space.S : (root.height - height) / 2
        width: Math.max(0, root.width - root.padding - (root.stacked ? 0 : actions.implicitWidth + root.gap))
        text: root.message
        textFormat: Text.PlainText
        wrapMode: Text.Wrap
        maximumLineCount: root.stacked ? 4 : 1
        elide: Text.ElideRight
        font.family: Theme.fontFamily
        font.pixelSize: Theme.text.secondary.size
        color: root.ink
        HoverHandler { id: wordsHover }
        Controls.ToolTip { text: root.message; visible: wordsHover.hovered && words.truncated }
    }
    Row {
        id: actions
        anchors.right: parent.right
        anchors.bottom: parent.bottom
        anchors.margins: Theme.space.XXS
        spacing: Theme.space.XXS
        MapNoticeButton {
            id: primary
            objectName: root.command === "allow" ? "mapNoticeAllow" : root.command === "retry" ? "mapNoticeRetry" : "mapNoticeSettings"
            text: root.notice.label || ""
            compact: root.notice.compact || ""
            readonly property real available: root.room - close.implicitWidth - root.padding - actions.spacing
            visible: text !== "" && available >= height
            width: Math.min(implicitWidth, Math.max(height, available))
            Controls.ToolTip { text: parent.text; visible: parent.hovered && parent.width < parent.implicitWidth }
            onClicked: {
                if (root.command === "retry") root.maps.retryBackground()
                else if (root.command === "allow") root.allowMaps()
                else root.preferences(root.command)
            }
        }
        MapNoticeButton {
            id: choose
            objectName: "mapNoticeChoose"
            text: root.chooseText
            visible: !root.loading && root.extra >= implicitWidth + actions.spacing
            onClicked: root.chooseBackground()
        }
        MapNoticeButton {
            objectName: "mapNoticeImport"
            text: root.importText
            visible: !root.replaced && !!text && choose.visible && root.extra >= choose.implicitWidth + implicitWidth + 2 * actions.spacing
            onClicked: root.requestLocalImage()
        }
        MapNoticeButton {
            id: close
            objectName: "mapNoticeClose"
            iconName: "x"
            text: root.closeText
            Controls.ToolTip { text: parent.text; visible: parent.hovered }
            onClicked: root.closedText = root.message
        }
    }
}
