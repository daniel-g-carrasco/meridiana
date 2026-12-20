import QtQuick
import Meridiana.Controls as C
import Meridiana.Theme

Row {
    id: previewBar
    required property Item preview
    property var labels: ({})
    objectName: "exportPreviewBar"
    visible: preview.count > 0
    // things of a card's title bar: a control high, the bar's gap between two (ControlMetrics.headGap)
    spacing: C.ControlMetrics.headGap

    readonly property int total: preview.total || preview.count
    readonly property var pageWords: (labels.pageOf || "").replace("{total}", total).split("{n}")
    readonly property real titleBaseline: parent?.cardTitleBaseline >= 0 ? parent.cardTitleBaseline - y : -1

    FontMetrics { id: entryMetrics; font: pageEntry.font }
    FontMetrics { id: labelMetrics; font: beforePage.font }
    component PreviewLabel: C.CopyLabel {
        height: Theme.size.CONTROL
        verticalAlignment: Text.AlignTop
        topPadding: pageEntry.baselineOffset - labelMetrics.ascent
        textStyle: "secondary"
    }

    PreviewLabel {
        id: beforePage
        objectName: "exportPageNumber"
        color: Theme.colors.muted
        text: previewBar.pageWords[0].trim()
        visible: text !== ""
        copyText: (previewBar.labels.pageOf || "").replace("{n}", preview.currentPage).replace("{total}", previewBar.total)
    }
    C.TextField {
        id: pageEntry
        objectName: "exportGoToPage"
        height: Theme.size.CONTROL
        width: Math.ceil(entryMetrics.advanceWidth("0".repeat(String(Math.max(previewBar.total, preview.count)).length)))
            + leftPadding + rightPadding
        font.features: {"tnum": 1}
        horizontalAlignment: TextInput.AlignRight
        Accessible.name: previewBar.labels.goToPage || ""
        text: String(preview.currentPage)
        Binding on topPadding {
            when: previewBar.titleBaseline >= 0
            value: previewBar.titleBaseline - entryMetrics.ascent
        }
        validator: IntValidator { bottom: 1; top: Math.max(1, preview.count) }
        onAccepted: {
            if (acceptableInput) preview.goToPage(Number(text), false)
            preview.focusPages()
        }
        onActiveFocusChanged: if (!activeFocus) text = String(preview.currentPage)
        Connections {
            target: preview
            function onCurrentPageChanged() { if (!pageEntry.activeFocus) pageEntry.text = String(preview.currentPage) }
        }
    }
    PreviewLabel {
        objectName: "exportPageTotal"
        color: Theme.colors.muted
        text: (previewBar.pageWords[1] || "").trim()
        visible: text !== ""
        activeFocusOnTab: !beforePage.visible
        copyText: beforePage.copyText
    }
    C.ToolButton { objectName: "exportZoomOut"; mode: "icons"; iconName: "zoom_out"; Accessible.name: text; text: previewBar.labels.zoomOut || ""; enabled: preview.zoom > preview.minZoom + 0.001; onClicked: preview.zoomBy(1 / 1.25) }
    PreviewLabel {
        objectName: "exportZoom"
        width: Math.ceil(Theme.measureText("300 %", "secondary").width) + Theme.space.S
        horizontalAlignment: Text.AlignHCenter; font.features: {"tnum": 1}
        text: Math.round(preview.zoom * 100) + " %"
        TapHandler { onTapped: preview.zoomTo(1) }
    }
    C.ToolButton { objectName: "exportZoomIn"; mode: "icons"; iconName: "zoom_in"; Accessible.name: text; text: previewBar.labels.zoomIn || ""; enabled: preview.zoom < preview.maxZoom - 0.001; onClicked: preview.zoomBy(1.25) }
}
