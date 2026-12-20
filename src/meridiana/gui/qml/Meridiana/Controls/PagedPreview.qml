import QtQuick
import QtQuick.Controls.Basic as QQC
import QtQuick.Templates as T
import Meridiana.Controls as C
import Meridiana.Theme

Surface {
    id: root
    surfaceKind: "view"
    property var pages: []
    property var outlineNodes: []
    property var labels: ({})
    property real paperWidth: 1123
    property int total: count
    property var savedLocation: null
    property alias zoom: preview.zoom
    property alias minZoom: preview.minZoom
    property alias maxZoom: preview.maxZoom
    readonly property alias currentPage: preview.currentPage
    readonly property alias count: pageModel.count
    property var pageSource: (page, widthPx) => page ? page.source : ""
    // any menu, the kit's too (Meridiana 11/12/2026: typed as a Basic menu it refused C.Menu)
    property T.Menu pageMenu: null
    signal menuRequested(var page)
    signal shownPageChanged(int page)
    readonly property real deviceRatio: Screen.devicePixelRatio
    onDeviceRatioChanged: redraw.restart()
    property int renderWidth: 0
    function focusPages() { preview.forceActiveFocus(Qt.OtherFocusReason) }
    function zoomTo(value) { preview.zoomTo(value) }
    function zoomBy(factor) { preview.zoomBy(factor) }
    Timer { id: redraw; interval: Theme.motion.NORMAL
        onTriggered: root.renderWidth = Math.max(1, Math.round((preview.pageWidth - 2) * root.Screen.devicePixelRatio)) }
    Connections { target: preview; function onPageWidthChanged() { redraw.restart() } }
    function setPage(i, page) {
        if (i === 0 && count && savedLocation === null) rememberLocation()
        if (i < pageModel.count) pageModel.set(i, page)
        else pageModel.append(page)
    }
    onPagesChanged: { syncPages(); restoreSoon.ask() }
    Later { id: restoreSoon; onTriggered: root.restoreLocation() }
    Component.onCompleted: { syncPages(); redraw.restart() }
    function nodeAt(page) {
        let found = null
        for (const node of outlineNodes) if (node.page <= page) found = node
        return found
    }
    function rememberLocation() {
        scrollMove.stop()
        const node = nodeAt(preview.currentPage)
        savedLocation = {key: node ? node.key : "", parentKey: node ? node.parentKey : "", page: preview.currentPage}
    }
    function restoreLocation(outline) {
        const saved = savedLocation
        savedLocation = null
        if (pageModel.count === 0) {
            scrollMove.stop(); preview.contentItem.contentY = 0; preview.currentPage = 1
        } else if (saved) {
            const nodes = outline || outlineNodes
            const node = nodes.find(n => n.key === saved.key) || nodes.find(n => n.key === saved.parentKey)
            goToPage(node ? node.page : saved.page, false)
        }
    }
    function goToPage(number, animate) {
        // a page just arrived has no place in the column until the next frame (y 0): place them all first
        pageColumn.forceLayout()
        const index = Math.max(0, Math.min(pageRepeater.count - 1, Math.round(number) - 1))
        const row = pageRepeater.itemAt(index)
        if (!row) return
        scrollMove.stop()
        const top = Math.max(0, Math.min(row.y, preview.contentHeight - preview.availableHeight))
        if (animate === false || Theme.reducedMotion) {
            preview.contentItem.contentY = top
            if (top < row.y) preview.currentPage = Number(row.page) || index + 1
        } else {
            scrollMove.to = top
            scrollMove.start()
        }
    }
    Later { id: updatePageSoon; onTriggered: preview.updatePage() }
    // once the column has laid the pages at their new size (the flickable may have moved meanwhile)
    Later { id: placeAgain; onTriggered: { preview.restorePlace(); preview.placing = false; preview.updatePage() } }
    NumberAnimation {
        id: scrollMove; target: preview.contentItem; property: "contentY"
        duration: Theme.reducedMotion ? 0 : Theme.motion.NORMAL
        easing.type: Theme.motion.EASE
    }
    ListModel { id: pageModel }
    function syncPages() {
        const incoming = root.pages || []
        for (let i = 0; i < incoming.length; ++i) {
            if (i >= pageModel.count) pageModel.append(incoming[i])
            else pageModel.set(i, incoming[i])
        }
        if (pageModel.count > incoming.length) pageModel.remove(incoming.length, pageModel.count - incoming.length)
    }
    QQC.ScrollView {
        id: preview
        objectName: "exportPreview"
        // The host sets this viewport size. Its page column derives its width from the viewport.
        implicitWidth: 0
        anchors.fill: parent
        clip: true
        padding: root.frameThickness
        background: null
        activeFocusOnTab: true
        Keys.onPressed: event => {
            if (event.modifiers & (Qt.AltModifier | Qt.MetaModifier)) return
            let page = 0
            if (event.key === Qt.Key_PageDown) page = currentPage + 1
            else if (event.key === Qt.Key_PageUp) page = currentPage - 1
            else if (event.key === Qt.Key_Home) page = 1
            else if (event.key === Qt.Key_End) page = pageModel.count
            else return
            root.goToPage(page, true); event.accepted = true
        }
        // R509: the pages fill the column up to 822 points, times the zoom
        property real minZoom: 0.5
        property real maxZoom: 4
        property real zoom: 1
        // the sheet's width at 96 dpi: A4 landscape 1123, upright 794 (Meridiana's report: 822 points)
        readonly property real fitWidth: Math.max(120, Math.min(root.paperWidth, availableWidth - 2 * Theme.space.XL))
        readonly property real pageWidth: Math.round(fitWidth * zoom)
        property int currentPage: 1
        onCurrentPageChanged: root.shownPageChanged(currentPage)
        function zoomTo(value) {
            scrollMove.stop()
            const flick = contentItem, before = Math.max(1, pageWidth)
            const centreX = flick.contentX + width / 2, centreY = flick.contentY + height / 2
            zooming = true
            zoom = Math.max(minZoom, Math.min(maxZoom, value))
            const k = pageWidth / before
            flick.contentX = Math.max(0, Math.min(contentWidth - width, centreX * k - width / 2))
            flick.contentY = Math.max(0, Math.min(pageColumn.height - height, centreY * k - height / 2))
            zooming = false
            keepPlace()
        }
        // Daniel 18/12/2026 (Export: «ridimensionando i pannelli laterali la preview del documento scorre»): the place
        // one reads, the page at the top of the view and how far down it the view begins, is kept when the width
        // changes (a side panel resized, the window): the pages are drawn larger or smaller and the same line of the
        // same page stays at the top. A zoom keeps its own centre (zoomTo); a scroll is the new place to keep.
        property int keptIndex: 0
        property real keptShare: 0
        property bool zooming: false
        property bool placing: false
        // the pages' places from their ratios, as the column lays them, whatever the order the bindings follow
        function pageHeight(index) { return Math.round(pageWidth * pageModel.get(index).ratio) + 2 }
        function pageTop(index) {
            let y = pageColumn.topPadding
            for (let i = 0; i < index; ++i) y += pageHeight(i) + pageColumn.spacing
            return y
        }
        // a scroll: the rows are laid out, read them
        function keepPlace() {
            if (placing || zooming || !pageRepeater.count) return
            const top = contentItem.contentY
            let index = 0
            for (let i = 1; i < pageRepeater.count; ++i) {
                const row = pageRepeater.itemAt(i)
                if (!row || row.y > top) break
                index = i
            }
            const row = pageRepeater.itemAt(index)
            if (!row) return
            keptIndex = index
            keptShare = (top - row.y) / Math.max(1, row.height)
        }
        function restorePlace() {
            if (!pageModel.count) return
            const index = Math.min(keptIndex, pageModel.count - 1)
            const room = pageTop(pageModel.count - 1) + pageHeight(pageModel.count - 1) + pageColumn.bottomPadding
            scrollMove.stop()
            contentItem.contentY = Math.max(0, Math.min(room - contentItem.height, pageTop(index) + keptShare * pageHeight(index)))
        }
        onPageWidthChanged: {
            if (zooming || !pageModel.count) return
            placing = true
            restorePlace()
            placeAgain.ask()
        }
        function zoomBy(factor) { zoomTo(zoom * factor) }
        function updatePage() {
            pageColumn.forceLayout()
            const middle = contentItem.contentY + height / 2
            let found = 1
            for (let i = 0; i < pageRepeater.count; ++i) {
                const row = pageRepeater.itemAt(i)
                if (row && row.y <= middle) found = Number(row.page) || i + 1
            }
            currentPage = found
        }
        Connections {
            target: preview.contentItem
            function onContentYChanged() { preview.updatePage(); preview.keepPlace() }
            function onMovementStarted() { scrollMove.stop() }
        }
        contentWidth: Math.max(availableWidth, pageWidth + 2 * Theme.space.XL)
        QQC.ScrollBar.horizontal: C.ScrollBar {
            orientation: Qt.Horizontal; parent: preview
            x: root.frameThickness; y: preview.height - height - root.frameThickness
            width: preview.width - 2*x
            policy: preview.pageWidth + 2 * Theme.space.XL > preview.availableWidth ? QQC.ScrollBar.AsNeeded : QQC.ScrollBar.AlwaysOff
        }
        Connections {
            target: verticalBar.scrolling
            function onScrolled(to) { scrollMove.stop() }
        }
        QQC.ScrollBar.vertical: C.ScrollBar {
            id: verticalBar
            onPressedChanged: if (pressed) scrollMove.stop()
            framed: true; shadowFrame: null; parent: preview; x: preview.width - width - root.frameThickness; y: root.frameThickness; height: preview.height - 2*y }
        Column {
            id: pageColumn
            width: preview.contentWidth - Theme.space.XL
            onHeightChanged: preview.updatePage()
            topPadding: Theme.space.L
            bottomPadding: Theme.space.XL
            spacing: Theme.space.XL
            // Ctrl and the wheel zoom the pages; the wheel alone scrolls them
            WheelHandler {
                acceptedModifiers: Qt.ControlModifier
                target: null
                onWheel: (event) => preview.zoomBy(event.angleDelta.y > 0 ? 1.25 : 1 / 1.25)
            }
            Repeater {
                id: pageRepeater
                model: pageModel
                onCountChanged: updatePageSoon.ask()
                delegate: Item {
                    id: pageRow
                    required property int index
                    required property string source
                    required property real ratio
                    required property var page
                    objectName: "exportPreviewPage"
                    activeFocusOnTab: !!root.pageMenu
                    QQC.ContextMenu.menu: root.pageMenu
                    QQC.ContextMenu.onRequested: position => root.menuRequested(pageRow.page)
                    ContextTap { enabled: !!root.pageMenu; menu: root.pageMenu; onRequested: root.menuRequested(pageRow.page) }
                    Keys.onMenuPressed: event => {
                        if (root.pageMenu) { root.menuRequested(pageRow.page); root.pageMenu.popup(pageRow); event.accepted = true }
                    }
                    width: preview.pageWidth
                    height: Math.round(width * ratio) + 2
                    anchors.horizontalCenter: parent.horizontalCenter
                    // only the pages near the view are drawn
                    readonly property bool near: y + height > preview.contentItem.contentY - preview.height
                                                 && y < preview.contentItem.contentY + 2 * preview.height
                    Rectangle {
                        anchors.fill: parent
                        color: "white"
                        border.color: Theme.colors.line
                        Image {
                            objectName: "exportPreviewImage"
                            anchors.fill: parent
                            anchors.margins: 1
                            source: pageRow.near && root.renderWidth > 0 ? root.pageSource({source: pageRow.source, page: pageRow.page, ratio: pageRow.ratio}, root.renderWidth) : ""
                            retainWhileLoading: true
                            asynchronous: false
                            fillMode: Image.PreserveAspectFit
                            smooth: true
                            mipmap: true
                            cache: false
                            Accessible.name: (root.labels.pageOf || "").replace("{n}", pageRow.page).replace("{total}", root.total)
                        }
                    }
                }
            }
        }
    }
}
