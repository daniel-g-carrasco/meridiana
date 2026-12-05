import QtQuick
import Meridiana.Theme
import Meridiana.Controls as M

// A command of the window in a panel (ui/style.wrap_button): its own words and tooltip, one under the other on more
// lines rather than widen a narrow panel. R731: `busy` while the job it started runs: its words say so (`busyText`)
// and it cannot start the job twice; the job's row is in the status bar's one bar.
M.Button {
    id: root
    required property string command
    required property var actions
    property bool busy: false
    property string busyText: ""
    readonly property var words: actions.commandWords[command] || ({})
    enabled: !busy
    text: busy && busyText ? busyText : words.text || ""
    tip: words.tip || ""
    implicitHeight: Math.max(Theme.size.CONTROL, word.contentHeight + 2 * Theme.space.XS)
    height: implicitHeight
    contentItem: M.Label {
        id: word
        text: root.text; font: root.font; enabled: root.enabled
        wrapMode: Text.Wrap; horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter
    }
}
