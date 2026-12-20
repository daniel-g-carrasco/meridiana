import QtQuick
import QtQuick.Window
import Meridiana.Theme

// A form's row: a label and its field (plan of 10/12/2026, point 1; until then three rows written by hand, Meridiana's
// PlantFormRow, PropertyEditor and SettingField, their labels 6 and 1 px off the field's words). Label and field on
// one line while they fit, the field under its label when the place is narrow (ui/properties.make_form, QFormLayout
// with WrapLongRows). The label's first line sits on the line of the field's words: the field's own baseline when
// it gives one (TextField, ComboBox, a Button), else the line a field of the row's height puts its words on
// (ControlMetrics.textBaseline, the rule of TextField and ComboBox). A label of more lines grows down, the field
// stays on its first line.
Item {
    id: root
    property string label: ""
    // the label's column is kept even without words (a check indented under the fields above)
    property bool labelShown: label !== ""
    // a column for the rows that go together; 0: as wide as the label's words (`wrapLabel`: up to 120 px at 13 px,
    // then the words wrap and the field stays)
    property real labelWidth: 0
    property bool wrapLabel: false
    // the width the label's words wrap at inside its column (PropertyForm's hints); 0: the column's
    property real wrapWidth: 0
    property real fieldMinimum: 80
    property real gap: Theme.space.S
    // between the label and the field put under it
    property real stackGap: Theme.space.XS
    property string textStyle: "body"
    property string tip: ""
    // the label's words are read and copied as any text (ReadableText); a stop of the Tab key only where asked
    property bool labelTabStop: false
    default property alias field: slot.data
    readonly property Item fieldItem: slot.children.length ? slot.children[0] : null
    readonly property real wanted: !labelShown ? 0 : labelWidth > 0 ? labelWidth
        : wrapLabel ? Math.min(words.implicitWidth, 120 * Theme.type.BODY / 13) : words.implicitWidth
    // stacked when the label, the gap and the field's least do not fit; a host may give its own rule
    property bool stacked: labelShown && wanted + gap + fieldMinimum > width
    readonly property real fieldHeight: fieldItem ? fieldItem.implicitHeight : Theme.size.CONTROL
    // where the field's words stand, from the field's top
    readonly property real fieldBaseline: fieldItem && fieldItem.baselineOffset > 0 ? fieldItem.baselineOffset
        : ControlMetrics.textBaseline(fieldHeight, labelMetrics, Screen.devicePixelRatio)
    readonly property real labelTop: fieldBaseline - words.baselineOffset
    // a label whose words stand higher than the field's top moves the field down, never out of the row
    readonly property real lift: stacked ? 0 : Math.max(0, -labelTop)
    implicitHeight: stacked ? words.implicitHeight + stackGap + fieldHeight
        : Math.max(labelShown ? labelTop + lift + words.implicitHeight : 0, lift + fieldHeight)
    FontMetrics { id: labelMetrics; font: words.font }
    ReadableText {
        id: words
        objectName: "formLabel"
        visible: root.labelShown
        x: 0
        y: root.stacked ? 0 : root.labelTop + root.lift
        readonly property real room: root.stacked ? root.width : root.wanted
        width: root.wrapWidth > 0 ? Math.min(room, root.wrapWidth) : room
        text: root.label; textStyle: root.textStyle; wrapMode: Text.Wrap
        activeFocusOnTab: root.labelTabStop
    }
    Item {
        id: slot
        x: root.stacked || !root.labelShown ? 0 : root.wanted + root.gap
        y: root.stacked ? words.height + root.stackGap : root.lift
        width: root.width - x
        height: root.fieldHeight
        HoverHandler { id: fieldHover }
        ToolTip { visible: fieldHover.hovered && root.tip !== ""; text: root.tip }
    }
}
