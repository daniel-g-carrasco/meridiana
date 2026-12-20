import QtQuick
import Meridiana.Theme
Surface {
    id: root
    property alias title: face.title
    property alias titleShown: face.titleShown
    property alias closable: face.closable
    property alias closeTip: face.closeTip
    property alias headerExtra: face.headerExtra
    property alias helpKey: face.helpKey
    property alias helpShown: face.helpShown
    property alias helpName: face.helpName
    property alias helpAnchor: face.helpAnchor
    property alias headRow: face.headRow
    property alias titleItem: face.titleItem
    property alias bare: face.bare
    property alias titleHeight: face.titleHeight
    property alias titleX: face.titleX
    property alias headTop: face.headTop
    property alias headInset: face.headInset
    property alias bodyTop: face.bodyTop
    property alias bodyMargin: face.bodyMargin
    property alias bodyWidth: face.bodyWidth
    property alias bodyHeight: face.bodyHeight
    property alias flush: face.flush
    property alias subtitle: face.subtitle
    property alias subtitleName: face.subtitleName
    property alias subtitleColor: face.subtitleColor
    property alias headRows: face.headRows
    property alias footRows: face.footRows
    property alias tools: face.tools
    property alias job: face.job
    property alias flushItem: face.flushItem
    property alias seamY: face.seamY
    default property alias content: face.content
    contentItem: face.bodyItem
    contentHost: face
    readonly property Item faceItem: face
    property real layoutWidth: width
    property real layoutHeight: height
    signal closed()
    keepMaskOnResize: flush
    color: bare ? "transparent" : Theme.colors.panel
    border.color: Theme.colors.card_line
    border.width: bare ? 0 : Theme.line.HAIR
    implicitWidth: face.implicitWidth
    implicitHeight: face.implicitHeight
    CardLayout { id: face; parent: root.clippingItem; z: 2
        width: root.layoutWidth; height: root.layoutHeight; onClosed: root.closed() }
}
