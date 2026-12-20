import QtQuick
import QtQuick.Controls.Basic as C
import QtQuick.Layouts
import QtQuick.Dialogs
import Meridiana.Theme
import Meridiana.Controls as M
import "Outline.js" as Outline

// The report's page: its head (title, the state of the numbers, the page and the zoom, the report's job in the head's
// line) and the preview of the pages, the kit's M.CardLayout and M.PagedPreview. In the workbench the pages meet the
// card's edges (flush, Daniel 09/12/2026); alone, with its contents and its inspector beside the pages (the tests, the
// gallery), it keeps the margins of a card.
M.CardLayout {
    id: root
    property var backend
    // The phase toolbar supplies these commands when embedded in the main shell.
    property bool showCommands: true
    property bool showInspector: true
    readonly property var words: backend ? backend.labels : ({})
    // the contents in a card of the page (the page alone, the tests); in the workbench they are a card of their own
    // (Workbench.qml, «contents», Daniel 21/11/2026)
    property bool showContents: true
    readonly property var outlineNodes: backend ? Outline.flat(Outline.nodesOf(Outline.rowsOf(backend.outline))) : []
    readonly property bool jobs: typeof work !== "undefined" && work !== null
    flush: !showContents && !showInspector
    title: words.title || ""
    // R598: the report's job in the head (its words in the subtitle's line, the head's line its bar), as in the status bar
    job: jobs ? work.slots.report || null : null
    function rows() {
        return (backend ? backend.pages : []).map(page => ({"source": page.source, "ratio": page.ratio, "page": page.page}))
    }
    function sourceOf(page) {
        const found = (backend ? backend.pages : []).find(row => String(row.page) === String(page))
        return found ? found.source : ""
    }
    // The pages are drawn by a job and handed over once (backend/report_pages.py): a page near the view asks for itself
    // at its width in device pixels (M.PagedPreview.pageSource) and shows the drawing when the job says it is there.
    // Meanwhile it keeps the one it had, so a zoom never shows a blank page; a page that comes back near the view at
    // the same width asks again (its drawing went with its Image).
    property int drawnTurn: 0
    readonly property var drawing: ({shown: {}, seen: {}, wanted: [], handing: ""})
    function pageDrawing(page, widthPx) {
        root.drawnTurn                      // read: the Images follow a page handed over
        const key = page.source, want = key + "/" + widthPx, state = root.drawing
        if (key === "") return ""
        if (state.handing !== "") {
            if (state.handing === want) state.shown[key] = want
        } else {
            if (state.seen[key] === widthPx) delete state.shown[key]
            state.seen[key] = widthPx
            state.wanted.push(want); askSoon.ask()
        }
        return state.shown[key] ? "image://reportpage/" + state.shown[key] : ""
    }
    M.Later { id: askSoon; onTriggered: {
        const wanted = root.drawing.wanted.splice(0)
        if (root.backend) for (const want of wanted) root.backend.drawPage(want)
    } }
    Connections {
        target: root.backend; ignoreUnknownSignals: true
        function onPageDrawn(done) { root.drawing.handing = done; root.drawnTurn++; root.drawing.handing = "" }
        function onPageAsked(page) { sheets.goToPage(page, false) }
    }
    property string pageTextTarget: ""
    M.Menu {
        id: reportPageMenu
        property string targetKey: ""
        onAboutToShow: targetKey = root.pageTextTarget
        M.MenuItem { text: textEditing.labels.page; enabled: !reportText.busy && reportText.canCopy(reportPageMenu.targetKey); onTriggered: reportText.request(reportPageMenu.targetKey, true) }
        M.MenuItem { text: textEditing.labels.readPage; enabled: !reportText.busy; onTriggered: reportText.request(reportPageMenu.targetKey, false) }
    }
    Connections {
        target: reportText
        function onReadReady() { if (root.visible) pageTextDialog.open() }
        function onErrorOccurred(message) { if (root.backend) root.backend.pageTextError(message) }
    }
    M.Dialog {
        id: pageTextDialog
        title: textEditing.labels.readPage
        implicitWidth: M.ControlMetrics.dialogWidth.wide
        acceptText: ""
        rejectText: textEditing.labels.close
        M.ReadableText { width: parent.width; text: reportText.text || textEditing.labels.noPageText; wrapMode: TextEdit.Wrap }
    }
    // R598: a new preview comes in a page per turn of the window (pageSet), then whole (pagesChanged)
    Connections {
        target: root.backend; ignoreUnknownSignals: true
        function onPagesReplacing() { sheets.rememberLocation(); root.backend.setReplacingPages(true) }
        function onPagesChanged() {
            reportText.cancel(); root.drawing.shown = {}; root.drawing.seen = {}
            sheets.pages = root.rows()
            restored.ask()
        }
        function onPageTextCancelled() { reportText.cancel() }
        function onPageSet(i, page) { sheets.setPage(i, {"source": page.source, "ratio": page.ratio, "page": page.page}) }
    }
    // The index follows only the restored location, after the new layout has settled.
    M.Later { id: restored; onTriggered: { sheets.restoreLocation(); if (root.backend) root.backend.setReplacingPages(false) } }
    implicitWidth: M.AppMetrics.pageSize.report.width
    implicitHeight: M.AppMetrics.pageSize.report.height
    clip: true
    onVisibleChanged: { if (backend) backend.setActive(visible); if (!visible) reportText.cancel() }
    Component.onCompleted: { sheets.pages = rows(); if (backend) { backend.setActive(visible); backend.setShownPage(sheets.currentPage) } }
    Component.onDestruction: if (backend) backend.setActive(false)

    // alone, the page is its own ground; in the workbench the centre's card is
    Rectangle { parent: root; anchors.fill: parent; z: -1; visible: !root.flush; color: Theme.colors.panel }

    M.Dialog {
        id: staleExport; objectName: "reportStaleDialog"
        title: root.words.staleTitle || ""
        acceptText: root.words.computeExport || ""; rejectText: root.words.exportCancel || ""
        // R607: «export as it is» on the window's row of buttons (at its left), not a button of its own in the body
        actions: [{text: root.words.exportAnyway || ""}]
        onActionTriggered: { staleExport.close(); root.backend.exportAsItIs() }
        M.ReadableText { wrapMode: Text.WordWrap; text: root.words.staleBody || "" }
        onAccepted: root.backend.recomputeThenExport()
        onRejected: root.backend.dropExport()
    }
    Connections { target: root.backend; ignoreUnknownSignals: true; function onRecomputeAsked() { staleExport.open() } }
    FileDialog {
        id: attachmentsDialog
        title: root.words.add || ""
        fileMode: FileDialog.OpenFiles
        nameFilters: ["PDF (*.pdf)"]
        onAccepted: root.backend.addAttachments(selectedFiles)
    }
    FileDialog {
        id: exportDialog
        title: root.words.export || ""
        fileMode: FileDialog.SaveFile
        defaultSuffix: "pdf"
        nameFilters: ["PDF (*.pdf)"]
        onAccepted: root.backend.exportPdf(selectedFile.toString())
    }

    tools: [
        M.CopyLabel {
            objectName: "reportStatus"
            anchors.verticalCenter: parent.verticalCenter
            text: root.backend ? (root.backend.error || (root.backend.ready ? root.backend.status : "")) : ""
            color: root.backend && root.backend.error ? Theme.colors.danger : Theme.colors.muted
            textStyle: "secondary"
            visible: text !== ""
            width: Math.min(implicitWidth, root.width * 0.4)
            elide: Text.ElideRight
        },
        // R510: the page's number and the zoom in a bar that stays put, never in a tip that rides on the page;
        // R743 (Daniel 22/11/2026): on the title's row, at its right, so that the pages have the room
        M.PreviewTools { preview: sheets; labels: root.words; anchors.verticalCenter: parent.verticalCenter },
        M.Button { visible: root.showCommands; anchors.verticalCenter: parent.verticalCenter; text: root.words.preview || ""; enabled: root.backend && root.backend.ready && !root.backend.busy; onClicked: root.backend.requestPreview() },
        M.Button { visible: root.showCommands; anchors.verticalCenter: parent.verticalCenter; text: root.words.export || ""; enabled: root.backend && root.backend.ready && !root.backend.busy; onClicked: exportDialog.open() }
    ]
    // R437: the numbers and the report exported last, against the project as it is now, in the subtitle's place
    headRows: M.CopyLabel {
        objectName: "reportYearState"; width: parent.width; textStyle: "secondary"; elide: Text.ElideRight
        readonly property var exported: root.backend ? root.backend.exportState : undefined
        text: exported ? [exported.numbers, exported.exported].filter(t => t).join("  ·  ") : ""
        visible: text !== ""
        color: exported && (exported.stale || exported.behind) ? Theme.colors.danger : Theme.colors.muted
    }
    GridLayout {
        anchors.fill: parent
        columns: root.showInspector && root.width >= 850 ? 3 : 2
        columnSpacing: Theme.space.L
        rowSpacing: Theme.space.M
        M.Card {
            objectName: "reportOutlinePanel"
            title: root.words.contents || ""
            closable: true; closeTip: root.words.closeContents || ""
            bodyMargin: M.ControlMetrics.cardMargin
            visible: root.showContents && root.backend && root.backend.outlineOpen
            Layout.preferredWidth: Math.min(280, root.width * 0.28)
            Layout.fillHeight: true
            Layout.rowSpan: root.showInspector && root.width < 850 ? 2 : 1
            onClosed: root.backend.setOutlineOpen(false)
            ReportContents { anchors.fill: parent; backend: root.backend }
        }
        ColumnLayout {
            Layout.fillWidth: true
            Layout.fillHeight: true
            Layout.minimumWidth: 240
            Layout.preferredHeight: root.width >= 850 ? 600 : 320
            spacing: Theme.space.XS
            M.Button {
                objectName: "reportOutlineToggle"
                text: root.words.contents || ""
                visible: root.showContents && root.backend && !root.backend.outlineOpen
                onClicked: root.backend.setOutlineOpen(true)
            }
            // Keep the empty state a sibling of the viewport, outside the scrollable paper.
            Item {
                Layout.fillWidth: true
                Layout.fillHeight: true
                // R509: the pages fill the column up to 822 points, times the zoom; each is drawn from the PDF in the
                // device pixels of the width it has once the zoom has settled, the old drawing scaled meanwhile.
                M.PagedPreview {
                    id: sheets
                    objectName: "reportPreviewFrame"
                    anchors.fill: parent
                    borderColor: Theme.colors.card_line
                    labels: root.words
                    paperWidth: 822
                    total: root.backend && root.backend.pageCount ? root.backend.pageCount : count
                    outlineNodes: root.outlineNodes
                    pageSource: root.pageDrawing
                    pageMenu: reportPageMenu
                    onMenuRequested: page => root.pageTextTarget = root.sourceOf(page)
                    onShownPageChanged: page => { if (root.backend) root.backend.setShownPage(page) }
                }
                M.EmptyState {
                    objectName: "reportEmpty"
                    anchors.centerIn: parent
                    width: parent.width
                    visible: !root.backend || !root.backend.ready
                    iconName: "file-text"
                    title: root.words.emptyTitle || ""
                    description: root.backend && root.backend.problem ? root.backend.problem : root.words.empty || ""
                    actionText: root.words.compute || ""
                    busyText: root.words.computing || ""
                    job: root.jobs ? work.slots.year || ({}) : ({})
                    onTriggered: root.backend.command("compute")
                }
            }
        }
        ReportInspector {
            visible: root.showInspector
            backend: root.backend
            Layout.preferredWidth: 340
            Layout.fillHeight: true
            Layout.fillWidth: root.width < 850
        }
    }
}
