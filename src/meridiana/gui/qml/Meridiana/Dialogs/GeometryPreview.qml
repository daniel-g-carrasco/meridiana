import QtQuick
import QtQuick.Window
import Meridiana.Theme
import Meridiana.Controls as M
import Meridiana.DialogPreview

// The previews of «Edificio da modello» and «Pensilina per parcheggio»: the drawing is the item's (DialogPreview), the
// measures on it are the plan's sides' pills where the item places them, and a click on one opens the plan's field in
// its place, with the side's number and the unit, as on the plan (Plan/SideEditor): M.MeasurePills, the same piece
// as the Plant's typical layout.
// R555 (12) (Daniel 09/11/2026: «la casella per scrivere una misura compare in basso a destra senza motivo: va scritta
// dentro la pillola della misura già presente, e quelle pillole sono le stesse della pianta»): the pills were painted
// by the item in a look of their own, and the field was a common text field in a popup of its own, 120 px wide.
Item {
    id: root
    property var backend
    property alias editingSide: measures.editingKey
    function closeField() { measures.close() }
    DialogPreview {
        id: drawing; anchors.fill: parent
        visible: root.backend && root.backend.kind !== "ifc"
        Image { anchors.fill: parent; source: drawing.source; cache: false; asynchronous: false }
        backend: root.backend
        deviceScale: Screen.devicePixelRatio
        colors: Theme.colors
        textFont: Qt.font({family: Theme.fontFamily, pixelSize: Theme.text.body.size})
        editingKey: measures.editingKey
        onEditRequested: (key, value, x, y) => measures.edit(key, value)
        M.MeasurePills {
            id: measures
            anchors.fill: parent
            pills: drawing.pills
            colours: drawing.pillColors
            fieldName: "dialog_measure"
            accept: (key, text) => root.backend.editMeasure(key, text)
        }
    }
    IfcPreview { anchors.fill: parent; visible: root.backend && root.backend.kind === "ifc"; backend: root.backend }
}
