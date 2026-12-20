import QtQuick
import QtQuick.Layouts
import Meridiana.Controls as M
import Meridiana.Theme

// R793 (Daniel 10/12/2026, variant A of the plan of the touches): the checks in the one table of the program, a click
// on a heading orders by it; no views, no «This phase» nor «This object» (the selection's checks come first by
// themselves), what «Ready for delivery» added is in the Report phase (ChecksBackend._source). In the head's row the
// four counts, a sign and its number with no frame, each showing or hiding its level (R664), and the copy of the
// notes (R345). The title stays where every card's stands: nothing taller than it is laid beside it.
Rectangle {
    id: root
    required property var backend
    objectName: "checks-page"
    color: Theme.colors.panel
    implicitWidth: M.AppMetrics.pageSize.checks.width
    implicitHeight: M.AppMetrics.pageSize.checks.height
    property bool askEnabled: true
    property var titlePanel: null
    property int menuIndex: -1
    // the rows read and converted once for each change, not at every binding (the QVariantList is copied each time)
    readonly property var rows: backend.rows
    function rowOf(itemIndex) {
        for (let i = 0; i < rows.length; ++i) if (rows[i].itemIndex === itemIndex) return i
        return -1
    }
    readonly property var menuRow: menuIndex >= 0 ? rows[rowOf(menuIndex)] || null : null
    // R632: the title's place in the head (the tabs of a group, or the title), and the drag area over it alone
    readonly property real titleWidth: (titlePanel && titlePanel.headLead !== undefined ? titlePanel.headLead
                                        : Theme.measureText(backend.title, "title").width) + Theme.space.XL
    // the counts stand in the head's row when they fit beside the title, else in a row of their own above the table
    readonly property bool headFits: !!titlePanel && titleWidth + headTools.implicitWidth <= titlePanel.headRow.width
    function drop() { backend.selectRow(-1) }
    Connections {
        target: typeof shell !== "undefined" ? shell : null
        function onEscapeRequested() { root.drop() }
    }
    Connections {
        target: root.backend
        function onScrollRequested(index) { const at = table.displayOf(root.rowOf(index)); if (at >= 0) table.view.positionViewAtIndex(at, ListView.Contain) }
        function onRevealRequested(index) {
            Qt.callLater(function() { if (root.visible) table.forceActiveFocus() })
        }
    }
    Row {
        id: headTools
        objectName: "checks-counts"
        parent: root.headFits ? root.titlePanel.headRow.parent : narrowRow
        x: root.headFits ? root.titlePanel.headRow.width - width : 0
        y: root.headFits ? (parent.height - height) / 2 : 0
        z: 100
        spacing: Theme.space.XS
        Repeater {
            model: ["fail", "warn", "info", "ok"]
            M.Button {
                id: count
                required property string modelData
                readonly property int number: root.backend.counts[modelData] || 0
                readonly property bool shown: root.backend.shownLevels.indexOf(modelData) >= 0
                objectName: "checks-filter-" + modelData
                flat: true
                height: Theme.size.CHIP
                leftPadding: Theme.space.XS; rightPadding: Theme.space.S
                enabled: number > 0                 // R664: nought to count, not a button
                focusPolicy: Qt.TabFocus
                textShown: false
                text: number.toString()
                // R664: what the click does, and how many
                tip: (shown ? root.backend.labels.hideLevel : root.backend.labels.showLevel)
                     .replace("{level}", root.backend.labels.levels[modelData]) + " (" + number + ")"
                Accessible.checkable: true
                Accessible.checked: shown
                contentItem: Row {
                    spacing: M.AppMetrics.markGap
                    // lit: the sign in its colour and the number in the text's; hidden: both faded, as a level off
                    opacity: count.number === 0 ? .45 : count.shown ? 1 : .5
                    M.CheckMark { objectName: "checks-count-sign-" + count.modelData; level: count.modelData
                        width: Theme.icon.CONTROL; height: Theme.icon.CONTROL; anchors.verticalCenter: parent.verticalCenter }
                    M.Label { text: count.text; textStyle: count.shown ? "body" : "secondary"; anchors.verticalCenter: parent.verticalCenter
                        font.features: {"tnum": 1} }
                }
                onClicked: root.backend.toggleLevel(modelData)
            }
        }
        M.Button { objectName: "checks-notes"; iconName: "copy_notes"; flat: true; anchors.verticalCenter: parent.verticalCenter
            compact: true; focusPolicy: Qt.TabFocus
            tip: root.backend.labels.copyNotesTip; onClicked: root.backend.copyNotes() }
    }
    ColumnLayout {
        id: columns
        anchors.fill: parent
        spacing: Theme.space.S
        // The table meets the frame. Notices and controls keep the title margin.
        readonly property real inset: root.titlePanel?.flush ? root.titlePanel.bodyMargin : 0
        // the counts, when the head is too narrow for them beside the title
        Item { id: narrowRow; Layout.fillWidth: true; visible: !root.headFits
            Layout.leftMargin: columns.inset; Layout.rightMargin: columns.inset
            implicitHeight: visible ? headTools.height : 0 }
        M.Label {
            Layout.fillWidth: true
            Layout.leftMargin: columns.inset; Layout.rightMargin: columns.inset
            visible: text !== ""
            text: root.backend.error || root.backend.summary
            wrapMode: Text.Wrap
        }
        Rectangle {
            Layout.fillWidth: true
            Layout.leftMargin: columns.inset; Layout.rightMargin: columns.inset
            visible: !!root.backend.preview.text
            implicitHeight: previewContents.implicitHeight + 2 * Theme.space.S
            color: Theme.colors.field
            radius: Theme.radius.CONTROL
            RowLayout {
                id: previewContents
                anchors.fill: parent; anchors.margins: Theme.space.S
                M.ReadableText { Layout.fillWidth: true; wrapMode: Text.Wrap; text: root.backend.preview.text || "" }
                M.Button { objectName: "checks-preview-keep"; text: root.backend.preview.keep || ""; onClicked: root.backend.answerPreview(true) }
                M.Button { objectName: "checks-preview-drop"; text: root.backend.preview.drop || ""; onClicked: root.backend.answerPreview(false) }
            }
        }
        Item {
            id: tableArea
            Layout.fillWidth: true
            Layout.fillHeight: true
            Layout.minimumHeight: 2 * Theme.size.NAV
            // the keys of the checks the table does not know (Space, the arrows sideways, Tab, Esc, Ctrl+.): the table
            // forwards every key here first, and keeps those not taken (the arrows up and down, Home, End, copy)
            Keys.onShortcutOverride: function(event) {
                event.accepted = event.key === Qt.Key_Escape && (!!root.backend.preview.text || root.backend.currentIndex >= 0) }
            Keys.onPressed: function(event) {
                const row = table.currentIndex >= 0 ? root.rows[table.currentIndex] : null
                if (event.key === Qt.Key_Escape) {
                    if (root.backend.preview.text) root.backend.answerPreview(false)
                    else root.drop()
                    event.accepted = true
                } else if (event.key === Qt.Key_Tab || event.key === Qt.Key_Backtab) {
                    // R663: Tab and Shift+Tab go from a check to the next one; past the last, the focus goes on
                    const at = table.currentIndex >= 0 ? table.displayOf(table.currentIndex) : -1
                    const next = at + (event.key === Qt.Key_Tab ? 1 : -1)
                    if (next >= 0 && next < table.count) { table.select(table.sourceOf(next)); event.accepted = true }
                } else if (!row) {
                    return
                } else if (event.key === Qt.Key_Space || event.key === Qt.Key_Left || event.key === Qt.Key_Right) {
                    if (row.detail && (event.key === Qt.Key_Space || (event.key === Qt.Key_Right) !== row.expanded))
                        root.backend.toggleDetail(row.itemIndex)
                    event.accepted = true
                } else if (event.key === Qt.Key_Period && (event.modifiers & Qt.ControlModifier)) {
                    root.backend.requestFix(row.itemIndex); event.accepted = true
                }
            }
            M.Table {
                id: table
                objectName: "checks-list"
                anchors.fill: parent
                viewName: "checks-view"
                // Tab and Shift+Tab reach the table's area before the window's chain of focus takes them
                Keys.forwardTo: [tableArea]
                rowName: "checks-row-"
                cellName: "checks-cell-"
                model: root.rows
                columns: [
                    {key: "sign", icon: "symbol", title: "", weight: 0, minWidth: Theme.icon.CONTROL + 2 * Theme.space.M,
                     sortable: true, sortKey: "rank"},
                    {key: "text", title: root.backend.labels.check, weight: 5, chars: 18, sortable: true},
                    {key: "object", title: root.backend.labels.object, weight: 2, chars: 8, sortable: true},
                    {key: "source", title: root.backend.labels.source, weight: 2, chars: 8, sortable: true}]
                Binding on currentIndex { value: root.rowOf(root.backend.currentIndex) }
                onRowActivated: index => { const row = root.rows[index]; if (row) root.backend.selectRow(row.itemIndex) }
                onRowTapped: (index, modifiers) => { const row = root.rows[index]; if (row && row.detail) root.backend.toggleDetail(row.itemIndex) }
                onRowDoubleClicked: index => { const row = root.rows[index]; if (row) root.backend.showPlace(row.itemIndex) }
                // R663: a click where there is no row lets the check in hand go
                onBackgroundTapped: root.drop()
                detailOf: row => row.expanded ? row.detail || "" : ""
                rowMenu: contextMenu
                onRowMenuRequested: index => { const row = root.rows[index]; root.menuIndex = row ? row.itemIndex : -1 }
                rowTools: Row {
                    readonly property var check: parent ? parent.rowData : null
                    spacing: Theme.space.XXS
                    M.Button { objectName: "checks-fix-" + (parent.check ? parent.check.itemIndex : -1)
                        visible: !!parent.check && parent.check.hasFix; flat: true
                        // R605: the row for several objects names its command («Fill all»), the others say «Fix…»
                        text: parent.check ? parent.check.fixText || root.backend.labels.fix : ""
                        height: Theme.size.CHIP; anchors.verticalCenter: parent.verticalCenter
                        tip: parent.check && !parent.check.fixText ? parent.check.fix_label || "" : ""
                        onClicked: root.backend.requestFix(parent.check.itemIndex) }
                    M.Button { objectName: "checks-eye-" + (parent.check ? parent.check.itemIndex : -1)
                        visible: !!parent.check && !!parent.check.place; flat: true; iconName: "eye"
                        compact: true; anchors.verticalCenter: parent.verticalCenter; anchors.alignWhenCentered: false
                        tip: parent.check ? parent.check.eyeTip || root.backend.labels.show : ""
                        onClicked: root.backend.showPlace(parent.check.itemIndex) }
                }
                emptyTitle: root.backend.emptyMessage
            }
        }
    }
    M.Menu {
        id: contextMenu
        // R662: an entry that does not apply is left out (MenuItem.shown): neither its width nor its icon count
        M.MenuItem { shown: !!root.menuRow && !!root.menuRow.place
            text: root.backend.labels.show; iconName: "eye"; onTriggered: root.backend.showPlace(root.menuIndex) }
        M.MenuItem { shown: !!root.menuRow && root.menuRow.hasFix
            text: (root.menuRow && root.menuRow.fixText) || root.backend.labels.fix; onTriggered: root.backend.requestFix(root.menuIndex) }
        M.MenuItem { shown: root.askEnabled
            text: root.backend.labels.ask; onTriggered: root.backend.ask(root.menuIndex) }
        M.MenuItem { text: root.backend.labels.copy; onTriggered: root.backend.copyText(root.menuIndex) }
    }
}
