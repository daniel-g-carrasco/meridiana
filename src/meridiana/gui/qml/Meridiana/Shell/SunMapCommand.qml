import QtQuick
import Meridiana.Controls as M
import Meridiana.Plan as P

M.SplitButton {
    id: button
    required property var sun
    objectName: "tool_sun_map"
    text: sun.texts.button
    iconName: "sun"
    tip: sun.texts.tip
    checked: sun.on
    menu: options
    P.SunMapPanel {
        id: options
        objectName: "sunMapPopup"
        parent: button
        y: button.height
        sun: button.sun
        // The kit's split button keeps its arrow only for a menu with an entry to choose (SplitGround.menuAvailable
        // asks the menu for its items): this menu is a panel, which always has what to show, and answers as one entry
        readonly property int count: 1
        function itemAt(index) { return entry }
        property QtObject entry: QtObject { readonly property bool enabled: true; function triggered() {} }
    }
    onClicked: sun.toggle()
}
