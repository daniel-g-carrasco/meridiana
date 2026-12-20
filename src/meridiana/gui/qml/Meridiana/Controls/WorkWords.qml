import QtQuick
import QtQuick.Layouts
import Meridiana.Theme

RowLayout {
    id: line
    property var row: ({})
    // `named` gives the status bar's first row the names the tests and the guides look for
    property bool named: false
    // the status bar's form: one line, the thread between the words
    property bool inline: false
    readonly property var job: row || ({})
    // in line, a job that ended well (`done` in the row the bar holds): the thread becomes a tick where it started,
    // what is said only of a job in progress (percentage, time left, Cancel) goes with it, and nothing moves
    readonly property bool done: !!job.done
    property real sign: 0       // 0 the thread, 1 the tick
    // A job that finishes just as its bar appears fills the thread first.
    readonly property bool tick: done && !job.deferTick
    onTickChanged: { becoming.stop(); sign = 0; if (tick) becoming.start() }
    NumberAnimation { id: becoming; target: line; property: "sign"; to: 1
        duration: Theme.reducedMotion ? 0 : Theme.motion.NORMAL; easing.type: Theme.motion.EASE }
    // the jobs' bridge (`work`, backend/work.py) is in every window; the gallery has none and words Cancel itself
    readonly property bool jobs: typeof work !== "undefined" && work !== null
    property string cancelText: (jobs && work.texts?.cancel) || Theme.tr("Cancel")
    // the widest time left, in the words of the bridge (the gallery and the tests give their own)
    property string leftWidest: jobs ? work.texts.leftWidest || "" : ""
    // false inside a window that stops the job with its own «Cancel» (found by itself, see Component.onCompleted)
    property bool ownCancel: true
    property Item cancelHost: null
    Component.onCompleted: {
        for (let up = parent; up; up = up.parent) {
            if (up.stopsJobs === undefined) continue
            const body = up
            ownCancel = Qt.binding(() => !body.stopsJobs)
            return
        }
    }
    // the widest the percentage can be: its number at a hundred, in the row's own words
    readonly property string widestPercent: (job.percent || "").replace(/\d+/, "100")
    readonly property string barName: named ? "statusProgressBar" : "workBar"
    // a column as wide as its widest words (TextMetrics: a measure that follows the font once it is in place; a
    // FontMetrics call was read once, before, and gave a pixel more until the text changed): the font's measure and the text's own differ by a fraction at some scales,
    // so the measure is rounded up with a hair to spare; only words wider still (more than 99 minutes) widen it
    // the words of a phase with every number as long as its longest and of its widest digit («pagina 1 di 26» measured
    // as «pagina 00 di 00»): a count that runs keeps the phase as wide, so the bar does not move
    function counted(text) {
        const runs = text.match(/[0-9]+/g) || []
        const longest = runs.reduce((most, run) => Math.max(most, run.length), 0)
        return text.replace(/[0-9]+/g, "0".repeat(longest))
    }
    function column(own, widest) {
        const room = Math.ceil(widest) + Theme.line.HAIR
        return own > room ? Math.ceil(own) : room
    }
    visible: job.id !== undefined
    spacing: Theme.space.S
    // the line of its words, for a bar that sets them on the line of its own (Shell/StatusBar.qml)
    baselineOffset: title.y + title.baselineOffset
    CopyLabel { id: title; objectName: line.named ? "statusProgressText" : "workText"; text: line.job.title || ""
        textStyle: "secondary"; Layout.alignment: Qt.AlignBaseline
        Layout.minimumWidth: line.cancelHost || line.named ? 0 : implicitWidth
        Layout.fillWidth: line.named
        Layout.maximumWidth: line.cancelHost ? Math.max(0, line.width / 2) : line.named ? Math.ceil(implicitWidth) + Theme.line.HAIR : implicitWidth
        elide: Text.ElideRight
        HoverHandler { id: titleHover }
        ToolTip { visible: titleHover.hovered && parent.truncated; text: line.job.title || "" } }
    CopyLabel { id: phase; objectName: line.named ? "statusProgressPhase" : "workPhase"; text: line.job.phase || ""
        visible: line.inline ? text !== "" : true; textStyle: "caption"; elide: Text.ElideRight
        // inline: its words (digits at their widest), up to the column's most; the bar takes what is left
        readonly property real words: Math.min(line.column(implicitWidth, phaseWidest.advanceWidth),
                                               ControlMetrics.workPhase)
        Layout.fillWidth: true; Layout.minimumWidth: 0
        Layout.preferredWidth: line.inline ? words : implicitWidth
        Layout.maximumWidth: line.inline ? words : Number.POSITIVE_INFINITY
        Layout.alignment: Qt.AlignBaseline
        TextMetrics { id: phaseWidest; font: phase.font; text: line.counted(phase.text) }
        HoverHandler { id: phaseHover }
        ToolTip { visible: phaseHover.hovered && phase.truncated; text: phase.text } }
    ProgressBar { id: thread; objectName: line.inline ? line.barName : ""; visible: line.inline
        Layout.fillWidth: true; Layout.minimumWidth: line.named ? Theme.size.CONTROL : Theme.size.PROGRESS; Layout.preferredWidth: Theme.size.PROGRESS
        Layout.alignment: Qt.AlignVCenter
        indeterminate: !line.job.determinate && !line.done; value: line.job.fraction || 0
        Binding { target: thread.background; property: "opacity"; value: 1 - line.sign }
        Binding { target: thread.contentItem; property: "opacity"; value: 1 - line.sign }
        CheckMark { objectName: line.named ? "statusProgressDone" : "workDone"; color: Theme.colors.text2
            anchors.verticalCenter: parent.verticalCenter; opacity: line.sign; visible: opacity > 0 } }
    CopyLabel { id: percent; objectName: line.named ? "statusProgressPercent" : "workPercent"; visible: !!line.job.determinate
        text: line.job.percent || ""; textStyle: "caption"; horizontalAlignment: Text.AlignRight; opacity: 1 - line.sign
        readonly property real column: line.column(implicitWidth, widest.advanceWidth)
        Layout.preferredWidth: column; Layout.minimumWidth: column; Layout.maximumWidth: column
        Layout.alignment: Qt.AlignBaseline
        TextMetrics { id: widest; font: percent.font; text: line.widestPercent } }
    CopyLabel { id: leftText; objectName: line.named ? "statusProgressLeft" : "workLeft"
        // kept for a job with a total (the only one that gets a time left): the estimate that comes moves nothing;
        // at the left of its column, next to the percentage
        visible: (!line.named || line.width >= Theme.size.READING) && (text !== "" || !!line.job.determinate)
        text: line.job.left ? "· " + line.job.left : ""; textStyle: "caption"; horizontalAlignment: Text.AlignLeft
        opacity: 1 - line.sign
        readonly property real column: line.column(implicitWidth, line.leftWidest ? leftMetrics.advanceWidth : 0)
        Layout.preferredWidth: column; Layout.minimumWidth: column; Layout.maximumWidth: column
        Layout.alignment: Qt.AlignBaseline
        TextMetrics { id: leftMetrics; font: leftText.font; text: "· " + line.leftWidest } }
    Button { id: cancel; parent: line.cancelHost || line; objectName: line.named ? "statusProgressCancel" : "workCancel"; flat: true
        text: line.cancelText; opacity: 1 - line.sign; enabled: !line.done
        // on the words' baseline (plan of 10/12/2026, point 8); in the status bar in the bar's own words
        textStyle: line.inline ? "status" : "strong"
        visible: line.ownCancel && !!line.job.cancellable && text !== ""; padding: Theme.space.S; Layout.alignment: Qt.AlignBaseline
        onClicked: if (line.jobs) work.cancel(line.job.id) }
}
