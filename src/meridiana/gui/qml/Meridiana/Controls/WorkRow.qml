import QtQuick
import QtQuick.Layouts
import Meridiana.Theme

ColumnLayout {
    property alias row: words.row
    property alias named: words.named
    property alias inline: words.inline
    property alias job: words.job
    property alias ownCancel: words.ownCancel
    property alias cancelText: words.cancelText
    property alias leftWidest: words.leftWidest
    visible: job.id !== undefined
    spacing: ControlMetrics.progressGap
    baselineOffset: words.y + words.baselineOffset
    WorkWords { id: words; objectName: "workWords"; Layout.fillWidth: true }
    ProgressBar { objectName: words.inline ? "" : words.barName; visible: !words.inline; Layout.fillWidth: true
        indeterminate: !words.job.determinate; value: words.job.fraction || 0 }
}
