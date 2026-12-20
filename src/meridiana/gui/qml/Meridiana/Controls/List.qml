import QtQuick
import QtQuick.Templates as T
import Meridiana.Theme
Surface {
    id: root
    property bool framed: true
    // 20/11/2026: the rows of the tree (Tree.qml): the density chosen in the appearance settings, the inset shape
    property real rowHeight: Math.ceil(Theme.measureText("Ag", "body").height) + Theme.rowAir
    property alias model: view.model
    property alias currentIndex: view.currentIndex
    readonly property alias count: view.count
    property string textRole: "text"
    property string iconRole: "icon"
    property alias view: view
    signal activated(int index)
    implicitHeight: root.rowHeight * Math.min(6, view.count)+2
    implicitWidth: Theme.size.READING / 2
    activeFocusOnTab: true
    Accessible.role: Accessible.List
    Keys.onPressed: event => {
        if (event.key === Qt.Key_Home) { view.currentIndex = 0; root.activated(0); event.accepted = true }
        else if (event.key === Qt.Key_End) { view.currentIndex = view.count - 1; root.activated(view.currentIndex); event.accepted = true }
    }
    Keys.onDownPressed: { view.incrementCurrentIndex(); root.activated(view.currentIndex) }
    Keys.onUpPressed: { view.decrementCurrentIndex(); root.activated(view.currentIndex) }
    Keys.onReturnPressed: root.activated(view.currentIndex)
    surfaceKind: "control"
    fill: framed ? Theme.colors.card : "transparent"
    borderWidth: framed ? Theme.line.HAIR : 0
    rounded: framed
    ListView { id: view; objectName: "surfaceScroll"; anchors.fill: parent; anchors.margins: root.frameThickness
        anchors.rightMargin: root.innerLane ? root.frameThickness + Theme.size.SCROLLBAR : 0; clip: true; currentIndex: -1; boundsBehavior: Flickable.StopAtBounds
        onCurrentIndexChanged: if (currentIndex >= 0) positionViewAtIndex(currentIndex, ListView.Contain)
        delegate: MenuItem { required property var model; required property int index
            readonly property var rowData: model.modelData !== undefined ? model.modelData : model
            width: view.width; height: root.rowHeight; topPadding: 0; bottomPadding: 0
            // the edges' rule (ControlMetrics): the ground on the body's lines without a frame, the words rowPad in
            leftPadding: ControlMetrics.rowGround(root.frameThickness > 0) + ControlMetrics.rowPad
            rightPadding: ControlMetrics.rowGround(root.frameThickness > 0) + ControlMetrics.rowPad
            contentItem: Item {
                Icon { id: rowIcon; visible: parent.parent.iconName !== ""; name: parent.parent.iconName; width: Theme.icon.LIST; height: width; anchors.verticalCenter: parent.verticalCenter }
                Label { x: rowIcon.visible ? rowIcon.width+Theme.space.S : 0; width: parent.width-x; height: parent.height; text: parent.parent.text; elide: Text.ElideRight; enabled: root.enabled }
            }
            background: Rectangle { x: ControlMetrics.rowGround(root.frameThickness > 0); width: parent.width - 2 * x; radius: ControlMetrics.rowRadius
                color: ControlMetrics.rowFill(parent.highlighted, parent.hovered, root.enabled) }
            text: typeof rowData === "string" ? rowData : rowData[root.textRole] || ""
            iconName: typeof rowData === "string" ? "" : rowData[root.iconRole] || ""
            highlighted: view.currentIndex === index
            onPressed: { root.forceActiveFocus(Qt.MouseFocusReason); view.currentIndex = index }
            onClicked: root.activated(index)
        }
        T.ScrollBar.vertical: ScrollBar { fades: false; parent: root; flickable: view; inMargin: !root.innerLane
            x: root.innerLane ? root.width-width-root.frameThickness : root.width
            y: root.frameThickness; height: root.height-2*y }
    }
    EdgeFades { flickable: view; ground: root.fill; spansSurface: !root.framed }
}
