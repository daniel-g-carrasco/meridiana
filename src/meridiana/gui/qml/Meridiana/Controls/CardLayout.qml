import QtQuick
import Meridiana.Theme
Item {
    id: root
    property string title: ""
    // R528: false when something under the head says the title already (the tabs of the cards in a group)
    property bool titleShown: true
    property bool closable: false
    property string closeTip: ""
    property alias headerExtra: extras.data
    // R597, R564: the «?» of the card stands where a section's does, at the right end of its head (before the cross):
    // one place for every «?» of a head. `helpKey` is what it explains, `helpShown` whether the card has one now.
    property string helpKey: ""
    property bool helpShown: helpKey !== ""
    property string helpName: "cardHelp"
    readonly property Item helpAnchor: help
    // R632: the head's row left of the «?» and the cross, where the title stands: a band laid there (the docked cards'
    // tabs, Shell/DockPanel.qml) takes the title's place, and the row is as tall as the taller of the two
    readonly property Item headRow: extras
    // the title's words in the head (Shell/DockPanel.qml lays on them the grip that carries a docked card)
    readonly property Item titleItem: titleLabel
    default property alias content: body.data
    readonly property Item bodyItem: body
    property bool flush: false
    property string subtitle: ""
    property string subtitleName: ""
    property color subtitleColor: Theme.colors.muted
    property var job: null
    property alias tools: toolsRow.data
    property alias headRows: extraHead.data
    property alias footRows: foot.data
    readonly property Item flushItem: body
    readonly property real seamY: seam.y
    signal closed()
    // R518: inside an M.Dialog the window is the frame: no ground, no line, no title (the window's), no margins
    property bool bare: false
    readonly property real titleHeight: Math.ceil(Theme.measureText(title, "title").height)
    implicitHeight: bare ? body.childrenRect.height : body.y + body.childrenRect.height + (flush ? (foot.shown ? foot.height + 2 * headInset + Theme.line.HAIR : 0) : _side)
    implicitWidth: Theme.size.READING
    // over the hit area a panel lays on its title to carry it (DockPanel's TitleDrag): what takes a click in the head
    // (the «?» beside the title, the cross) takes it, the title's text lets it through
    // the bars' margin at the left too (ControlMetrics.headInset)
    readonly property real titleX: headInset
    // The title bar (Daniel 18/12/2026: «le barre del titolo, qualsiasi elemento contengano, che sia testo, dei tasti,
    // linguette, ecc, devono avere le stesse dimensioni, e da tutti gli elementi ci devono essere gli stessi spazi»):
    // every bar is ControlMetrics.headBar high, a control's height with headInset above and under it. Every thing in it
    // is a control high and in its middle (the title's words in the middle of their box, the tabs, the preview's tools,
    // the «?», the cross: their boxes, the hover's ground included), the first and the last headInset from the sides,
    // ControlMetrics.headGap between two. The title or a group's tabs take the room the others leave. The rows under
    // the bar (a subtitle, a job, a band of the user's own) stand headInset under it.
    readonly property real headInset: ControlMetrics.headInset
    readonly property real headTop: headInset
    readonly property real headGap: ControlMetrics.headGap
    readonly property real controlHeight: Theme.size.CONTROL
    readonly property bool separateTools: bodyMargin >= 0 && titleShown && toolsRow.implicitHeight > controlHeight
    readonly property real toolWidth: separateTools ? 0 : toolsRow.implicitWidth
    // what stands right of the title or the tabs, each with the gap before it
    readonly property real _trail: (toolWidth > 0 ? toolWidth + headGap : 0) + (help.visible ? help.width + headGap : 0)
                                   + (closable ? close.width + headGap : 0)
    Item { id: heading; parent: root; x: root.titleX; width: parent.width-2*x; z: 2
        y: root.headTop
        visible: !root.bare
        height: !root.bare && (root.title || root.closable || extras.children.length > 1 || toolsRow.implicitWidth > 0) ? root.controlHeight : 0
        Row { id: extras
            readonly property bool cardHead: true
            // what the card's own puts beside the title (headerExtra), each with the gap before it
            readonly property real othersWidth: {
                let room = 0
                for (const child of children) if (child !== titleLabel && child.visible && child.width > 0) room += child.width + spacing
                return room
            }
            width: Math.max(0, parent.width - root._trail); height: parent.height; spacing: root.headGap
            Label { id: titleLabel; text: root.title; textStyle: "title"; color: Theme.colors.text
                width: Math.max(0, extras.width - extras.othersWidth); height: extras.height; verticalAlignment: Text.AlignVCenter
                elide: Text.ElideRight; visible: text !== "" && root.titleShown }
        }
        Row { id: toolsRow; objectName: "cardToolsRow"
            readonly property real cardTitleBaseline: !root.separateTools && titleLabel.visible
                ? extras.y + titleLabel.y + titleLabel.baselineOffset - y : -1
            parent: root.separateTools ? toolBand : heading
            x: root.separateTools ? toolBand.width - width
                                  : (help.visible ? help.x : root.closable ? close.x : heading.width + root.headGap) - root.headGap - width
            y: (parent.height - height) / 2; spacing: root.headGap
        }
        HelpMark { id: help; objectName: root.helpName; visible: !root.bare && root.helpShown
            width: root.controlHeight; height: root.controlHeight
            x: (root.closable ? close.x - root.headGap : parent.width) - width
            helpKey: root.helpKey; helpPlace: "card" }
        Button { id: close; objectName: "cardClose"; x: parent.width-width
            width: root.controlHeight; height: root.controlHeight
            visible: root.closable; compact: true; flat: true; focusPolicy: Qt.NoFocus
            tip: root.closeTip; Accessible.name: root.closeTip
            iconName: "control:close"
            onClicked: root.closed() }
    }
    // Room between the heading and the body for a band of the user's own (R528: the docked cards' tabs).
    property real bodyTop: 0
    // R637: the same margin between the card's border and its body on the four sides, at the top from the head's row
    // (Shell/DockPanel.qml: ControlMetrics.cardMargin); unset (-1), the card's own padding (Theme.layout.PAD)
    property real bodyMargin: -1
    readonly property real _side: root.bare ? 0 : bodyMargin >= 0 ? bodyMargin : Theme.layout.PAD
    // While an edge of the workspace is dragged the body keeps the size it had (Shell/DockPanel.qml, held): the card
    // follows the pointer and clips it, and what it holds is laid out again once, at the release. Unset (-1), the body
    // follows the card. (Meridiana d338e66f, R37)
    property real bodyWidth: -1
    property real bodyHeight: -1
    Item { id: body; parent: root; x: root.flush ? 0 : root._side
        readonly property bool flushZone: root.flush
        y: root.flush ? seam.y + seam.height : (root.bare ? 0 : seam.hasHead ? headerStack.y + headerStack.height + root.headInset : root._side + root.bodyTop)
        width: root.bodyWidth >= 0 ? root.bodyWidth : Math.max(0, parent.width-2*x)
        height: root.bodyHeight >= 0 ? root.bodyHeight : Math.max(0, (root.flush ? footLine.y : parent.height-root._side)-y) }

    readonly property bool working: !!job && job.id !== undefined
    property bool showJob: false
    onWorkingChanged: if (!working) showJob = false
    Timer { running: root.working; interval: Theme.motion.SIGN; onTriggered: root.showJob = root.working }
    Column { id: headerStack; parent: root
        x: root.headInset; width: Math.max(0, parent.width - 2*x)
        y: heading.height ? heading.y + heading.height + root.bodyTop + (height ? root.headInset : 0) : root.headInset + root.bodyTop
        spacing: Theme.space.S
        Item { id: toolBand; width: parent.width; height: root.separateTools ? toolsRow.implicitHeight : 0 }
        Label { visible: !root.showJob && text !== ""; text: root.subtitle; width: parent.width
            objectName: root.subtitleName; textStyle: "secondary"; color: root.subtitleColor; elide: Text.ElideRight }
        Loader { active: root.showJob; visible: active; width: parent.width
            sourceComponent: WorkWords { row: root.job; cancelHost: toolsRow } }
        // never hidden by itself: a row hidden by its parent stays hidden for the column that lays it, so once all
        // were hidden none came back (Quotario 11/12/2026); empty, it is 0 high and the column above skips it
        Column { id: extraHead; readonly property bool cardHead: true; width: parent.width; spacing: Theme.space.S }
    }
    Rectangle { id: seam; parent: root; objectName: "cardSeam"
        readonly property bool hasHead: heading.height > 0 || headerStack.implicitHeight > 0
        y: hasHead ? headerStack.y + headerStack.height + root.headInset : 0
        width: parent.width; height: root.flush && (hasHead || root.showJob) ? (root.showJob ? ControlMetrics.progressThread : Theme.line.HAIR) : 0
        color: Theme.colors.line
        Loader { anchors.fill: parent; active: root.showJob
            sourceComponent: ProgressBar { seam: true
                indeterminate: !root.job?.determinate; value: root.job?.fraction || 0 } }
    }
    Rectangle { id: footLine; parent: root; width: parent.width; color: Theme.colors.line
        height: foot.shown ? Theme.line.HAIR : 0
        y: foot.shown ? foot.y - root.headInset - height : parent.height }
    // as the head's rows: never hidden by itself, `shown` while a button in it is
    Row { id: foot; parent: root; readonly property bool shown: implicitWidth > 0; spacing: Theme.space.S
        anchors.right: parent.right; anchors.rightMargin: root.headInset
        anchors.bottom: parent.bottom; anchors.bottomMargin: root.headInset }
}
