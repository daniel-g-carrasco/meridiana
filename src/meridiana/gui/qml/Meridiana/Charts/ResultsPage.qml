import QtQuick
import QtQuick.Controls
import Meridiana.Theme
import Meridiana.Controls as M
import Meridiana.ChartBackend 1.0

// Daniel 18/12/2026 (the results as the Checks, the Report and the views): the page meets the card's edges. At the top
// the figures, at the card's margin; then the charts' section edge to edge, as a docked card's body: a line, the head
// (the tabs where a title stands, the switch between chart and table where the commands stand, as the Checks' counts),
// a line, and the tab: its charts at the margin, its table from edge to edge with the Checks' headings.
M.ScrollPage {
    leftMargin: 0; air: 0; airInside: true; spacing: 0; implicitHeight: 0
    barOverContent: true
    id: root
    objectName: "results-scroll"
    readonly property real margin: M.ControlMetrics.cardMargin
    // one switch for the charts of the tab in view, in the section's head
    property bool tableMode: false
    property var pageData: ({})
    readonly property bool productionPage: pageData.kind === "production"
    property var productionJob: productionPage && typeof work !== "undefined" && work
                                ? work.slots.year || work.slots.weather_auto || ({}) : ({})
    property int currentIndex: 0
    property int displayedIndex: 0
    property Item displayedPage: null
    // a year's page greys on the controller's `stale`, told alone (charts_controller._session_changed); a page of no
    // year (storage) never does
    property bool stale: pageData.stale !== undefined && typeof results !== "undefined" && results.stale
    property var visited: [0]
    signal actionRequested(string action)
    readonly property var tabs: pageData.tabs || []
    ChartServices { id: services }

    function select(index) {
        currentIndex = index
        if (visited.indexOf(index) < 0) visited = visited.concat([index])
        const loader = pages.itemAt(index)
        if (loader && loader.status === Loader.Ready && loader.item.prepared) reveal(index, loader.item)
    }
    function reveal(index, page) { displayedIndex = index; displayedPage = page }
    onPageDataChanged: {
        if (currentIndex >= tabs.length) { currentIndex = 0; displayedIndex = 0 }
    }
    // R625: a page made in the background (Workbench.qml warms it while hidden) can have had a tile thrown away by Qt
    // half made («Cannot create delegate»): shown with a tile missing, the tiles are made again from the same data.
    // Only when the tile is still missing a while later: a tile still being made in the background is missing too,
    // and making the tiles again then threw it away half made, the very loss this mends (on Linux)
    Timer { id: mendCheck; interval: Theme.motion.PATIENCE * 5; onTriggered: root.mendTiles(true) }
    function mendTiles(confirmed) {
        const wanted = (root.pageData.tiles || []).length
        if (!root.visible || tiles.shown.length >= wanted) return
        if (confirmed !== true) { mendCheck.restart(); return }
        console.warn("ResultsPage: tiles made again,", tiles.shown.length, "of", wanted, "were made")
        tileRepeater.model = []
        tileRepeater.model = Qt.binding(() => root.tilesMade ? Math.max(root.tilesKept, root.tileCount) : 0)
    }
    // Keep the preloaded shell and create the nested tab loaders on first show.
    // Once opened, the delegates stay when another phase is shown.
    property bool tabsOpened: false
    function pageShown() {
        if (!visible) return
        tabsOpened = true
        mendTiles()
    }
    onVisibleChanged: if (visible) Qt.callLater(pageShown)
    // the tiles are made once the page is whole, a turn of events after it, not a slice at a time with it: a page
    // warmed in the background whose results changed (or that was closed) half way through threw away the tiles
    // still being made («Cannot create delegate», «Object or context destroyed during incubation», on Linux)
    property bool tilesMade: false
    readonly property int tileCount: (root.pageData.tiles || []).length
    property int tilesKept: 0
    onTileCountChanged: tilesKept = Math.max(tilesKept, tileCount)
    Component.onCompleted: Qt.callLater(() => {
        root.tilesMade = true
        root.pageShown()
        mendCheck.restart()
    })
    component Copy: M.CopyLabel {
        textFormat: Text.PlainText
        wrapMode: Text.Wrap
        font.family: Theme.fontFamily
        font.pixelSize: Theme.type.BODY
        color: Theme.colors.text
    }
    Column {
        id: contents
        width: root.width
        spacing: 0
        Column {
            id: figures
            objectName: "result-figures"
            x: root.margin
            width: Math.max(0, parent.width - 2 * x)
            topPadding: root.margin
            bottomPadding: root.margin
            spacing: M.ControlMetrics.cardMargin
        M.WeatherSourceBadge {
            weatherSource: root.pageData.weather_source || ""
            availableWidth: figures.width
            state: root.stale ? "stale" : ""
        }
        Copy {
            width: parent.width
            text: root.pageData.basis ? root.pageData.basis.text : ""
            visible: text.length > 0
            color: root.stale ? Theme.colors.muted : Theme.colors.text
            M.ToolTip { visible: basisHover.hovered && text !== ""; text: root.pageData.basis ? root.pageData.basis.tip || "" : "" }
            HoverHandler { id: basisHover }
        }
        Grid {
            id: tiles
            width: parent.width
            spacing: Theme.space.M
            property var members: []
            // the tiles of the results in hand: the ones kept past their number are hidden and measure nothing
            readonly property var shown: members.filter(tile => tile && tile.index < root.tileCount)
            readonly property real labelHeight: shown.reduce((height, tile) => Math.max(height, tile ? tile.labelContentHeight : 0), 0)
            // whole pixels (R596): the text heights of Linux are fractions, and the second row stood on a fraction
            readonly property real tileHeight: Math.ceil(shown.reduce((height, tile) => Math.max(height, tile ? tile.desiredHeight : 0), 0))
            readonly property real wantedWidth: shown.reduce((width, tile) => Math.max(width, tile ? tile.numberWidth : 0), 165)
            columns: Math.max(1, Math.min(5, (root.pageData.tiles || []).length,
                                        Math.floor((width + spacing) / (wantedWidth + spacing))))
            Repeater {
                id: tileRepeater
                readonly property bool mendsItself: true     // mendTiles; PhaseLoader.integrity leaves it alone
                // the number of tiles, not the array: new results with as many tiles keep the tiles made (a new array
                // threw away the tiles still being made in the background, «Cannot create delegate»); each reads its own
                // never fewer than were made: a tile thrown away while Qt was still making it in the background lost the
                // making («Object or context destroyed during incubation»); a tile past the results' number is hidden
                model: root.tilesMade ? Math.max(root.tilesKept, root.tileCount) : 0
                onItemAdded: (index, item) => tiles.members = tiles.members.concat([item])
                onItemRemoved: (index, item) => tiles.members = tiles.members.filter(tile => tile !== item)
                delegate: Rectangle {
                    id: tile
                    required property int index
                    readonly property var modelData: (root.pageData.tiles || [])[index] || ({})
                    objectName: "result-tile-" + index
                    visible: index < root.tileCount
                    readonly property real labelContentHeight: tileLabel.implicitHeight
                    readonly property real desiredHeight: tileContent.implicitHeight + 2 * Theme.space.M
                    readonly property var valueParts: {
                        const value = modelData.value || "–"
                        const at = value.lastIndexOf(" ")
                        return at > 0 && /[0-9]/.test(value.slice(0, at)) && !/[0-9]/.test(value.slice(at+1))
                            ? [value.slice(0, at), value.slice(at+1)] : [value, ""]
                    }
                    readonly property real numberWidth: figure.implicitWidth + unit.implicitWidth + Theme.space.XS + 2*Theme.space.L
                    // whole pixels (R596): a fraction moved every tile after the first, and its «?», on half a pixel
                    width: Math.floor((tiles.width - (tiles.columns - 1) * tiles.spacing) / tiles.columns)
                    height: tiles.tileHeight
                    color: Theme.colors.field
                    radius: Theme.radius.CARD
                    M.HelpMark { x: Math.round(parent.width - width - Theme.space.S); y: Theme.space.S
                        visible: !!tile.modelData.help; helpKey: tile.modelData.help || ""; helpPlace: "tile" }
                    Column {
                        id: tileContent
                        x: Theme.space.L; y: Theme.space.M
                        width: parent.width - 2 * x
                        spacing: Theme.space.XXS
                        // D7 (Linux 14/11/2026: «Tasso interno di rendimento» touched its «?»): the label ends
                        // Theme.space.S before the help mark's zone, as the mark stands Theme.space.S from the tile's side
                        Copy { id: tileLabel; width: parent.width-(tile.modelData.help ? M.ControlMetrics.helpMark + 2*Theme.space.S - Theme.space.L : 0); height: tiles.labelHeight; text: tile.modelData.label || ""; color: Theme.colors.text2; font.pixelSize: Theme.type.SMALL }
                        Item {
                            width: parent.width; height: figure.implicitHeight
                            Copy { copyText: (tile.modelData.label || "") + "\t" + tile.valueParts.join(" "); id: figure; objectName: "tile-value-" + tile.index; text: tile.valueParts[0]; font.features: M.AppMetrics.tabularFigures; font.pixelSize: Theme.type.DISPLAY; font.weight: Font.DemiBold; color: root.stale ? Theme.colors.muted : Theme.colors.text }
                            Copy { copyText: (tile.modelData.label || "") + "\t" + tile.valueParts.join(" "); id: unit; objectName: "tile-unit-" + tile.index; x: figure.width + Theme.space.XS; anchors.baseline: figure.baseline; text: tile.valueParts[1] }
                        }
                        Copy {
                            id: detail
                            objectName: "tile-detail-" + tile.index
                            property string more: tile.modelData.more || ""
                            width: parent.width; height: Math.max(implicitHeight, detailMetrics.height*2)
                            text: tile.modelData.detail || ""; font.pixelSize: Theme.type.SMALL; color: Theme.colors.text2
                            FontMetrics { id: detailMetrics; font: detail.font }
                            HoverHandler { id: detailHover }
                            M.ToolTip { visible: detailHover.hovered && text !== ""; text: tile.modelData.more || "" }
                        }
                    }
                }
            }
        }
        Copy {
            width: parent.width
            // R740: an empty page with tabs says why in its charts' empty state, not twice
            text: root.pageData.kind === "production" && !root.pageData.empty || root.pageData.empty && root.tabs.length > 0 ? "" : root.pageData.status || ""
            visible: text.length > 0
            color: Theme.colors.text2
        }
        M.Button {
            objectName: "results-empty-action"
            visible: root.tabs.length === 0 && !!root.pageData.empty && !!root.pageData.action
            text: root.pageData.action === "choose_battery" ? (services.labels.chooseBattery || services.labels.source) : services.labels.calculate
            onClicked: root.actionRequested(root.pageData.action)
        }
        Loader {
            id: calculation
            width: parent.width
            active: root.productionPage
            visible: active && root.productionJob.id !== undefined
            sourceComponent: M.WorkRow {
                objectName: "results-production-job"
                row: root.productionJob
            }
        }
        }
        // the charts' section, edge to edge of the card (its tables meet the edges: flushZone)
        Item {
          id: chartCard
          objectName: "result-chart-card"
          readonly property bool flushZone: true
          readonly property real bodyMargin: root.margin
          width: parent.width
          height: chartContents.implicitHeight
          visible: root.tabs.length > 0 && !(calculation.visible && root.pageData.empty)
          // the charts of the tab in view: the switch shows when one of them can be a table
          readonly property bool switchable: {
              const tab = root.tabs[root.currentIndex]
              return !!tab && (tab.charts || []).some(chart => chart.kind !== "message" && !!chart.table)
          }
          Column {
           id: chartContents
           objectName: "result-card-contents"
           width: parent.width
           spacing: 0
        Rectangle { objectName: "result-head-line"; width: parent.width; height: Theme.line.HAIR; color: Theme.colors.line
            visible: figures.visible && figures.height > 0 }
        Item {
            id: head
            objectName: "result-head"
            width: parent.width
            // a title bar (Daniel 18/12/2026, «le barre del titolo, qualsiasi elemento contengano, ... devono avere le
            // stesse dimensioni, e da tutti gli elementi ci devono essere gli stessi spazi»): ControlMetrics.headBar high,
            // the tabs and the switch a control high, headInset from the sides, headGap between them; the tabs take the
            // room the switch leaves, as a group's tabs in a card's head (DockPanel). Its numbers are a card's
            // (CardLayout), under the same names: the measure of the tests reads them here (tests/quick/aiuti/testate.py)
            readonly property real headInset: M.ControlMetrics.headInset
            readonly property real headGap: M.ControlMetrics.headGap
            readonly property real controlHeight: Theme.size.CONTROL
            height: M.ControlMetrics.headBar
        M.Segments {
            id: tabBar
            objectName: "result-tabs"
            x: head.headInset
            anchors.verticalCenter: parent.verticalCenter
            height: head.controlHeight
            width: Math.max(0, parent.width - 2 * x - (tableSwitch.visible ? tableSwitch.width + head.headGap : 0))
            visible: root.tabs.length > 0
            model: root.tabs.map(tab => tab.title)
            currentIndex: root.currentIndex
            onActivated: index => root.select(index)
            Repeater {
                model: root.tabs
                Item {
                    required property int index
                    objectName: "result-tab-" + index
                    x: tabBar.padding + tabBar.segmentX(index)
                    width: tabBar.segmentWidth(index); height: tabBar.height
                }
            }
        }
        M.Segments {
            id: tableSwitch
            objectName: "chartSwitch"
            anchors.right: parent.right; anchors.rightMargin: head.headInset
            anchors.verticalCenter: parent.verticalCenter
            height: head.controlHeight
            visible: chartCard.switchable
            model: [services.labels.graph, services.labels.table]
            currentIndex: root.tableMode ? 1 : 0
            onActivated: index => root.tableMode = index === 1
            Item { objectName: "tableButton"; x: tableSwitch.padding+tableSwitch.segmentX(1); width: tableSwitch.segmentWidth(1); height: tableSwitch.height }
            Item { objectName: "graphButton"; x: tableSwitch.padding; width: tableSwitch.segmentWidth(0); height: tableSwitch.height }
        }
        }
        Rectangle { objectName: "result-tabs-line"; width: parent.width; height: Theme.line.HAIR; color: Theme.colors.line }
        Item {
            id: tabBody
            visible: root.tabs.length > 0
            width: parent.width
            // R495: the room under the tabs down to the page's foot, every line above it counted. Whole pixels, so a sum
            // of fractions never leaves the bar on for half a pixel.
            readonly property real availableHeight: Math.max(Theme.size.CHART_MIN_HEIGHT, Math.floor(root.height - chartCard.y
                - chartContents.y - tabBody.y))
            implicitHeight: root.displayedPage ? root.displayedPage.implicitHeight : availableHeight
            height: implicitHeight
            Repeater {
                id: pages
                model: root.tabsOpened ? root.tabs : []
                delegate: M.WholeLoader {
                    id: pageLoader
                    required property var modelData
                    required property int index
                    width: tabBody.width
                    wanted: root.visited.indexOf(index) >= 0
                    // The initial Production tab without results holds a message and no chart data.
                    asynchronous: !(index === 0 && root.productionPage && root.pageData.empty)
                    visible: index === root.displayedIndex || index === root.currentIndex || opacity > 0
                    opacity: index === root.displayedIndex ? 1 : 0
                    Behavior on opacity { NumberAnimation { duration: Theme.reducedMotion ? 0 : Theme.motion.QUICK } }
                    onLoaded: if (index === root.currentIndex && item.prepared) root.reveal(index, item)
                    sourceComponent: Column {
                        id: pageContent
                        width: pageLoader.width
                        spacing: 0
                        property Item firstChart: null
                        // R495: what the page shows besides its charts (the note, the provenance) takes its room
                        // first; the charts share the rest, each never under its own minimum.
                        readonly property real besides: (pageNote.visible ? pageNote.height : 0)
                            + (pagePedigree.visible && pagePedigree.height > 0 ? pagePedigree.height + 2 * root.margin : 0)
                        readonly property bool prepared: (pageLoader.modelData.charts || []).length === 0 ||
                            (firstChart !== null && firstChart.status === Loader.Ready && firstChart.item.readyForDisplay)
                        onPreparedChanged: if (prepared && pageLoader.status === Loader.Ready && pageLoader.index === root.currentIndex) root.reveal(pageLoader.index, pageContent)
                        Repeater {
                            id: chartItems
                            model: pageLoader.modelData.charts || []
                            onItemAdded: (index, item) => { if (index === 0) pageContent.firstChart = item }
                            delegate: M.WholeLoader {
                                id: chartLoader
                                required property var modelData
                                required property int index
                                property bool wasVisible: false
                                readonly property bool intersects: {
                                    const offset = root.contentY
                                    const position = contents.y + chartCard.y + chartContents.y + tabBody.y + chartLoader.y
                                    return pageLoader.status === Loader.Ready
                                        && (pageLoader.index === root.displayedIndex || pageLoader.index === root.currentIndex)
                                        && position + height >= offset && position < offset + root.height
                                }
                                width: pageLoader.width
                                height: Math.max(item ? item.minimumHeight : Theme.size.CHART_MIN_HEIGHT + Theme.size.CONTROL + M.ControlMetrics.titleGap,
                                    Math.floor((tabBody.availableHeight - pageContent.besides) / Math.max(1, chartItems.count)))
                                wanted: wasVisible
                                // Software and D3D11 can lose a chart delegate during nested incubation.
                                // The tab still loads in slices and each chart is built only when first visible.
                                asynchronous: GraphicsInfo.api !== GraphicsInfo.Software && GraphicsInfo.api !== GraphicsInfo.Direct3D11
                                    && chartLoader.modelData.kind !== "message"
                                onIntersectsChanged: activation.restart()
                                Component.onCompleted: activation.restart()
                                Timer {
                                    id: activation
                                    interval: 16
                                    onTriggered: if (chartLoader.intersects) chartLoader.wasVisible = true
                                }
                                // two charts of a tab one above the other: a line between them, as between two rows
                                Rectangle { visible: chartLoader.index > 0; width: parent.width; height: Theme.line.HAIR
                                    color: Theme.colors.line; z: 1 }
                                sourceComponent: Chart {
                                    objectName: "chart-" + chartLoader.modelData.id
                                    chartData: chartLoader.modelData
                                    inset: root.margin
                                    switchShown: false
                                    tableMode: root.tableMode
                                    emptyTitle: root.productionPage && root.pageData.empty
                                                ? root.pageData.status || chartLoader.modelData.message : ""
                                    onActionRequested: action => root.actionRequested(action)
                                }
                            }
                        }
                        M.ReadableText { id: pageNote; x: root.margin; width: parent.width - 2 * root.margin
                            text: pageLoader.modelData.note || ""; visible: text.length > 0 }
                        Item { width: 1; height: root.margin; visible: pagePedigree.visible && pagePedigree.height > 0 }
                        Pedigree {
                            id: pagePedigree
                            x: root.margin
                            width: parent.width - 2 * root.margin
                            records: pageLoader.modelData.records || []
                            sourceKinds: root.pageData.source_kinds || ({})
                            limits: pageLoader.modelData.records ? (root.pageData.limits || []) : []
                            limitsTitle: root.pageData.limits_title || ""
                            limitsIntro: root.pageData.limits_intro || ""
                            viewport: root.flickable
                            renderingEnabled: pageLoader.status === Loader.Ready && pageLoader.index === root.displayedIndex
                        }
                        Item { width: 1; height: root.margin; visible: pagePedigree.visible && pagePedigree.height > 0 }
                    }
                }
            }
        }
          }
        }
        Loader {
            x: root.margin
            width: parent.width - 2 * root.margin
            active: root.tabs.length === 0 && (root.pageData.records || []).length > 0
            sourceComponent: Pedigree {
                records: root.pageData.records || []
                sourceKinds: root.pageData.source_kinds || ({})
                limits: root.pageData.limits || []
                limitsTitle: root.pageData.limits_title || ""
                limitsIntro: root.pageData.limits_intro || ""
                viewport: root.flickable
            }
        }
    }
}
