import QtQuick
import QtQuick.Layouts
import Casa.Theme
import Casa.Controls as M

// Files without a progress provider get a single indeterminate row. A real job
// takes precedence, including its completion tick while the file service catches up.
RowLayout {
    id: bar
    objectName: "statusProgress"
    spacing: Theme.space.S
    property bool fileBusy: false
    readonly property var rows: work.rows
    readonly property var current: rows.length ? rows[0] : fileBusy && !held ? {id: "file"} : null
    property var displayed: null
    property var held: null
    visible: !!displayed
    enabled: !!current && !held
    opacity: 0

    // QML timers advance with frames. At startup a whole file operation
    // may fit between two frames, even though its deadline has passed.
    property double started: 0
    function due() { return started && Date.now() - started >= Theme.motion.PATIENCE }
    function showCurrent(row) {
        if (!row) return
        const heldBefore = !!held
        stay.stop()
        farewell.stop()
        held = null
        displayed = row
        bar.ensurePolished()
        minimum.restart()
        // A late first frame must not spend its only chance to draw at opacity zero.
        const late = row.id === "file" ? 0 : Date.now() - started - Theme.motion.PATIENCE
        arrival.stop()
        opacity = heldBefore ? 1 : Math.max(opacity, Math.min(1, late / Math.max(1, Theme.motion.FAST)))
        if (opacity < 1) arrival.start()
    }
    function complete() {
        held = Object.assign({}, held, {deferTick: false})
        stay.restart()
    }
    function finish() {
        if (held?.deferTick && !minimum.running) complete()
        if (!current && !held && displayed && !minimum.running) farewell.start()
    }
    onCurrentChanged: {
        if (current) {
            if (!started) started = Date.now()
            if (held || farewell.running || ((!displayed || displayed.id === "file") && due())) showCurrent(current)
            else if (displayed) displayed = current
        } else {
            started = 0
            finish()
        }
    }
    Connections {
        target: bar.Window.window
        enabled: !!bar.current && !bar.displayed
        function onAfterAnimating() { if (bar.due()) bar.showCurrent(bar.current) }
    }
    onRowsChanged: if (rows.length < 2) others.close()
    Timer { interval: Theme.motion.PATIENCE; running: !!bar.current && !bar.displayed
        onTriggered: bar.showCurrent(bar.current) }
    // Keep the row even if it ends in the frame after it was first drawn.
    Timer { id: minimum; interval: Theme.motion.PATIENCE; onTriggered: bar.finish() }
    Connections {
        target: work
        ignoreUnknownSignals: true
        function onEnded(id, state) {
            if (state !== "done" || !bar.current || String(bar.current.id) !== id) return
            if (!bar.displayed && bar.due()) bar.showCurrent(bar.current)
            if (!bar.displayed) return
            bar.held = Object.assign({}, bar.displayed, {done: true, fraction: 1, deferTick: minimum.running})
            if (!minimum.running) stay.restart()
        }
    }
    Timer { id: stay; interval: Theme.motion.NORMAL + Theme.highlight.HOLD; onTriggered: farewell.start() }
    NumberAnimation { id: arrival; target: bar; property: "opacity"; to: 1
        duration: Theme.motion.FAST; easing.type: Theme.motion.EASE }
    NumberAnimation { id: farewell; target: bar; property: "opacity"; to: 0
        duration: Theme.motion.FAST; easing.type: Theme.motion.EASE
        onFinished: { bar.displayed = null; bar.held = null } }
    // the line of the first row's words: the status bar sets them on the line of its own (Shell/StatusBar.qml)
    // Reading first.y here can force the same layout to run again as a job arrives.
    // Pin the row at the top so its own baseline is already in bar coordinates.
    baselineOffset: first.baselineOffset

    M.WorkRow { id: first; row: bar.held || bar.displayed || ({}); named: true; inline: true; Layout.fillWidth: true
        Layout.alignment: Qt.AlignTop }
    M.Pill {
        id: more
        objectName: "statusProgressMore"
        variant: "count"; level: "info"; checkable: false
        visible: bar.rows.length > 1
        text: String(Math.max(0, bar.rows.length - 1)); tip: work.texts.others
        Layout.alignment: Qt.AlignVCenter
        onClicked: others.opened ? others.close() : others.open()
        M.Popup {
            id: others
            objectName: "statusProgressList"
            above: true
            // sized from its list: M.Popup does not follow its contentItem's implicit size (it stayed 8 x 8, unseen)
            width: list.implicitWidth + leftPadding + rightPadding
            height: list.implicitHeight + topPadding + bottomPadding
            // the list is laid out once shown: placed again with its size, above the pill
            onWidthChanged: if (visible) place()
            onHeightChanged: if (visible) place()
            contentItem: Column {
                id: list
                spacing: Theme.space.XS
                Repeater {
                    model: bar.rows.slice(1)
                    M.WorkRow { required property var modelData; row: modelData; inline: true }
                }
            }
        }
    }
}
