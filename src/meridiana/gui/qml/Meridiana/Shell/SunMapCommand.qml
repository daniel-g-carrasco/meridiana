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
    }
    onClicked: sun.toggle()
}
