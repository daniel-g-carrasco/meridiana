import QtQuick
import Meridiana.Controls as M
import Meridiana.Theme

M.Button {
    id: count
    required property string level
    required property int number
    required property var words
    property bool shown: true
    property string signName: ""
    property bool filter: false
    flat: true
    height: Theme.size.CHIP
    leftPadding: Theme.space.XS; rightPadding: Theme.space.S
    enabled: number > 0
    focusPolicy: Qt.TabFocus
    textShown: false
    text: number.toString()
    tip: words ? (filter && shown ? words.hideLevel : words.showLevel)
        .replace("{level}", words.levels[level]) + " (" + number + ")" : ""
    Accessible.name: tip
    Accessible.checkable: filter
    Accessible.checked: filter && shown
    contentItem: Row {
        spacing: M.AppMetrics.markGap
        opacity: count.number === 0 ? .45 : count.shown ? 1 : .5
        M.CheckMark {
            objectName: count.signName
            level: count.level
            width: Theme.icon.CONTROL; height: Theme.icon.CONTROL
            anchors.verticalCenter: parent.verticalCenter
        }
        M.Label {
            text: count.text; textStyle: count.shown ? "body" : "secondary"
            anchors.verticalCenter: parent.verticalCenter
            font.features: {"tnum": 1}
        }
    }
}
