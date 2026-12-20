pragma ComponentBehavior: Bound
import QtQuick

Loader {
    required property Component button
    id: choice
    required property string label
    required property string name
    property bool selected: false
    signal chosen()
    sourceComponent: choice.button
    onLoaded: {
        item.objectName = name
        item.focusPolicy = Qt.NoFocus
        item.text = Qt.binding(() => choice.label)
        item.active = Qt.binding(() => choice.selected)
        item.clicked.connect(() => choice.chosen())
    }
}
