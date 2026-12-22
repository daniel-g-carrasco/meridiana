import QtQuick
import QtQuick.Layouts
import QtQuick.Window
import Casa.Theme
import Casa.Controls as M

// The bar at the foot of the window (plan of 10/12/2026, point 9: until then a row written inside Workbench.qml, in
// the kit as in Meridiana). Four sections, in this order: the hint or the notice of a save, the job in progress
// (WorkBar), what the selection measures (`measure`) and the buttons (the panels' and the host's `buttons`). A rule
// (M.BarRule, variant A) stands only between two sections that are shown: none is left alone when a job ends.
// Workbench.qml puts it as the window's footer and gives it the window's parts; its objectNames are the ones the tests
// and the guides look for.
Item {
    id: bar
    objectName: "statusBar"
    property var shell: null
    property var workspace: null
    // the menu of the panels, opened by a right click on a panel's button
    property var panelMenu: null
    // «Undo» of the last arrangement of the cards, shown while it can be undone
    property bool undoShown: false
    signal undoArrange()
    // the sentence at the left and the kind of the notice of a save: the scaffold's, unless the host words its own
    property string hint: shell ? shell.notice || shell.summary : ""
    property string noticeKind: shell ? shell.noticeKind : ""
    // what the selection measures (Meridiana's measure_label): its section is shown while it has words
    property string measure: ""
    // the host's buttons: beside «Save as» for a notice (Meridiana's «Retry»), after the panels' (help, assistant).
    property alias noticeButtons: noticeRow.data
    property alias buttons: extraButtons.data
    // the room after the last button, to the window's side
    property real endMargin: Theme.layout.EDGE
    readonly property bool hintShown: statusHint.text !== "" || statusNoticeIcon.visible
        || statusSaveAs.visible || statusNoticeClose.visible || arrangeUndo.visible || noticeRow.visibleChildren.length > 0
    readonly property bool jobShown: statusProgress.visible
    readonly property bool measuresShown: measureLabel.visible
    readonly property bool buttonsShown: statusPanelLeft.visible || statusPanelBottom.visible || statusPanelRight.visible
        || extraButtons.visibleChildren.length > 0
    // R645 (Daniel 15/11/2026: «il testo e i simboli fuori scheda vorrei che avessero margine sopra quanto ne hanno
    // sotto»): a control's height and Theme.layout.FOOT above and under it, and no gap over it (the cards end at its
    // top): its signs 8 from the cards and 8 from the window's foot (until R645 19 and 10, until 23/11/2026 10 and 10)
    height: Theme.size.CONTROL + 2 * Theme.layout.FOOT
    readonly property real spacing: Theme.space.XXS
    // the line of the bar's words (plan of 10/12/2026, point 8): the hint, the job's words, the measure and the text
    // buttons stand on it, the signs in the middle. Fixed by the bar's height and its words' font with the rule of a
    // field's words (ControlMetrics.textBaseline), not by the layout's baseline: that moved with what was in the bar
    // (the hint went 2.5 px up when a job came, its button being the tallest)
    readonly property real wordsLine: M.ControlMetrics.textBaseline(height, wordMetrics, Screen.devicePixelRatio)
    FontMetrics { id: wordMetrics; font: statusHint.font }
    // Anchor each section to the window, never to the width of a transient sibling.
    readonly property real step: Theme.size.CONTROL + spacing
    readonly property int panelCount: Number(statusPanelLeft.visible) + Number(statusPanelBottom.visible)
                                      + Number(statusPanelRight.visible)
    readonly property real panelStart: width - endMargin - step * panelCount
        - extraButtons.width + (panelCount && !extraButtons.width ? spacing : 0)
    readonly property real hintRoom: Math.max(Theme.size.PLACEHOLDER + Theme.size.CONTROL, Math.floor(width / 5))
    readonly property real fullJob: Theme.size.READING + Theme.size.PROGRESS
    readonly property real fullHint: Theme.size.READING + Theme.icon.CONTROL
    // Spare room beside a full progress row belongs to the selection, even before the selection is made.
    readonly property real preferredMeasure: Math.min(Theme.size.READING,
        Math.max(Math.floor(width / 7), panelStart - Math.max(hintRoom, fullHint) - fullJob - 2 * Theme.space.L))
    readonly property real buttonsStart: buttonsShown ? buttonRule.x : width - endMargin
    readonly property real sectionGap: jobRule.width + 2 * spacing
    // With wide actions, reserve the controls (including Cancel and the other jobs) before
    // splitting the remaining space between the notice, the job's words and the measurement.
    readonly property bool jobWithActions: jobShown && actions.width > 0
    readonly property real noticeBase: statusHint.x + actions.width + sectionGap
    readonly property real jobMinimum: statusProgress.Layout.minimumWidth
    readonly property real labelRoom: 2 * Theme.size.PLACEHOLDER
    readonly property real spare: buttonsStart - spacing - noticeBase - jobMinimum - sectionGap
    readonly property real measureWidth: jobWithActions ? Math.min(preferredMeasure,
        Math.max(0, Math.floor(spare / 3), spare - labelRoom)) : preferredMeasure
    // Borrow from the empty measure slot only when the two remaining labels are squeezed.
    readonly property real jobEnd: jobWithActions && !measuresShown
        ? Math.min(buttonsStart - spacing, Math.max(measureRule.x - spacing, noticeBase + jobMinimum + labelRoom))
        : measureRule.x - spacing
    readonly property real preferredJobStart: Math.max(hintRoom, jobEnd - fullJob,
        Math.min(fullHint, jobEnd - labelRoom))
    readonly property real jobStart: jobWithActions
        ? Math.min(Math.ceil((noticeBase + jobEnd - jobMinimum) / 2), Math.max(preferredJobStart, noticeBase + hintRoom))
        : preferredJobStart
    readonly property real hintEnd: jobShown ? jobRule.x : measuresShown ? measureRule.x : buttonsStart
    component Fade: NumberAnimation { duration: Theme.motion.FAST; easing.type: Theme.motion.EASE }
    component Divider: M.BarRule {
        air: Theme.space.L - bar.spacing
        anchors.verticalCenter: parent.verticalCenter
    }
    M.Icon { id: statusNoticeIcon; objectName: "statusNoticeIcon"; x: Theme.layout.EDGE
        anchors.verticalCenter: parent.verticalCenter
        visible: bar.noticeKind === "done" || bar.noticeKind.startsWith("error")
        name: bar.noticeKind.startsWith("error") ? "symbol:fail" : "symbol:ok"; dimDisabled: false
        width: Theme.icon.CONTROL; height: width; opacity: visible ? statusHint.opacity : 0
        Behavior on opacity { Fade {} } }
    M.CopyLabel { id: statusHint; objectName: "statusHint"
        x: statusNoticeIcon.x + (statusNoticeIcon.visible ? statusNoticeIcon.width + Theme.space.XS : 0)
        y: bar.wordsLine - baselineOffset; text: bar.hint
        width: Math.max(0, actions.x - x - bar.spacing)
        textStyle: "secondary"; elide: Text.ElideRight
        color: bar.noticeKind.startsWith("error") ? Theme.colors.danger : Theme.colors[spec.tone]
        opacity: bar.noticeKind === "done" && bar.shell.noticeFading ? 0 : 1
        Behavior on opacity { NumberAnimation { duration: Theme.motion.SLOW; easing.type: Theme.motion.EASE } }
        HoverHandler { id: statusHintHover }
        M.ToolTip { visible: statusHintHover.hovered && statusHint.truncated; text: statusHint.text } }
    RowLayout {
        id: actions
        x: bar.hintEnd - width; height: bar.height; spacing: bar.spacing
        M.Button { id: statusSaveAs; objectName: "statusSaveAs"; flat: true; textStyle: "status"; text: bar.shell ? bar.shell.words.saveAs : ""
            visible: bar.noticeKind === "error"; padding: Theme.space.S
            Layout.alignment: Qt.AlignTop; Layout.topMargin: bar.wordsLine - baselineOffset
            onClicked: { bar.shell.dismissNotice(); bar.shell.trigger("save_as") } }
        RowLayout { id: noticeRow; objectName: "statusNoticeButtons"; visible: children.length > 0; spacing: bar.spacing
            Layout.alignment: Qt.AlignVCenter }
        M.Button { id: statusNoticeClose; objectName: "statusNoticeClose"; flat: true; iconName: "x"; tip: bar.shell ? bar.shell.words.close : ""
            visible: bar.noticeKind.startsWith("error"); padding: Theme.space.S; Layout.alignment: Qt.AlignVCenter
            onClicked: bar.shell.dismissNotice() }
        M.Button { id: arrangeUndo; objectName: "arrangeUndo"; flat: true; textStyle: "status"; text: bar.shell ? bar.shell.words.undo : ""
            visible: bar.undoShown; padding: Theme.space.S; onClicked: bar.undoArrange()
            Layout.alignment: Qt.AlignTop; Layout.topMargin: bar.wordsLine - baselineOffset }
    }
    Divider { id: jobRule; objectName: "statusRuleJob"; x: bar.jobStart - width - bar.spacing
        visible: bar.hintShown && bar.jobShown; opacity: statusProgress.opacity }
    WorkBar { id: statusProgress; fileBusy: bar.noticeKind === "busy"
        x: bar.jobStart; y: bar.wordsLine - baselineOffset; width: Math.max(0, bar.jobEnd - x) }
    Divider { id: measureRule; objectName: "statusRuleMeasures"; x: measureLabel.x - width - bar.spacing
        visible: bar.measuresShown && (bar.hintShown || bar.jobShown); opacity: measureLabel.opacity }
    M.CopyLabel { id: measureLabel; objectName: "statusMeasure"; visible: bar.measure !== "" || opacity > 0
        x: bar.buttonsStart - width - bar.spacing; y: bar.wordsLine - baselineOffset
        width: bar.measureWidth
        // Keep the last reading until its fade ends.
        Binding on text { when: bar.measure !== ""; value: bar.measure; restoreMode: Binding.RestoreNone }
        textStyle: "secondary"; elide: Text.ElideRight
        opacity: bar.measure !== "" ? 1 : 0; Behavior on opacity { Fade {} }
        HoverHandler { id: measureHover }
        M.ToolTip { visible: measureHover.hovered && measureLabel.truncated; text: measureLabel.text } }
    Divider { id: buttonRule; objectName: "statusRuleButtons"; x: bar.panelStart - width - bar.spacing
        visible: bar.buttonsShown && (bar.hintShown || bar.jobShown || bar.measuresShown) }
    component PanelButton: StatusButton {
        required property int position
        required property bool available
        x: bar.panelStart + position * bar.step; anchors.verticalCenter: parent.verticalCenter
        width: Theme.size.CONTROL; enabled: available; active: seen
        Accessible.checkable: true; Accessible.checked: seen
        visible: available || opacity > 0
        opacity: available ? 1 : 0; Behavior on opacity { Fade {} }
        contextActions: bar.panelMenu
    }
    PanelButton { id: statusPanelLeft; objectName: "statusPanelLeft"; position: 0
        available: !!bar.workspace && (bar.workspace.has("left") || bar.workspace.edgeCards("left").titles.length > 0)
        iconName: "panel-left"; tip: bar.workspace ? bar.shell.sideTip("left", bar.workspace.edgeCards("left")) : ""
        seen: !!bar.workspace && bar.workspace.has("left"); onClicked: bar.workspace.toggleEdge("left") }
    PanelButton { id: statusPanelBottom; objectName: "statusPanelBottom"; position: Number(statusPanelLeft.visible)
        available: !!bar.workspace && (bar.workspace.has("bottom") || bar.workspace.edgeCards("bottom").titles.length > 0)
        iconName: "panel-bottom"; tip: bar.workspace ? bar.shell.sideTip("bottom", bar.workspace.edgeCards("bottom")) : ""
        seen: !!bar.workspace && bar.workspace.has("bottom"); onClicked: bar.workspace.toggleEdge("bottom") }
    PanelButton { id: statusPanelRight; objectName: "statusPanelRight"; position: Number(statusPanelLeft.visible) + Number(statusPanelBottom.visible)
        available: !!bar.workspace && (bar.workspace.has("right") || bar.workspace.edgeCards("right").titles.length > 0)
        iconName: "panel-right"; tip: bar.workspace ? bar.shell.sideTip("right", bar.workspace.edgeCards("right")) : ""
        seen: !!bar.workspace && bar.workspace.has("right"); onClicked: bar.workspace.toggleEdge("right") }
    RowLayout { id: extraButtons; objectName: "statusButtons"; spacing: bar.spacing
        // The padlock precedes permanent actions. Keep those actions at the
        // window edge even when the padlock's reserved place is empty.
        anchors.right: parent.right; anchors.rightMargin: bar.endMargin
        anchors.verticalCenter: parent.verticalCenter }
}
