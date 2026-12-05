import QtQuick
import Meridiana.Theme
import Meridiana.Controls as M

// R629 (Daniel 15/11/2026, the mix «E+D»): the products of the project at the top of the Plant panel, three rows alike
// (Module, Inverter, Battery), each the field that searches (M.ProductField), their labels in one column. The module
// of the project is the one of the sub-fields «as the project» and of those drawn from now on; the inverters are the
// models of the plant, how many units each; the battery the storage's, how many systems in parallel.
Column {
    id: root
    objectName: "plant-products"
    required property var products
    required property var actions
    readonly property var rows: products.rows
    readonly property real labels: Math.max(moduleRow.words, inverterRow.words, batteryRow.words)
    spacing: Theme.space.S
    PlantFormRow {
        id: moduleRow
        readonly property real words: Theme.measureText(label, "body").width
        width: parent.width; label: root.products.tr("Module"); labelWidth: root.labels
        M.ProductField {
            width: parent.width
            source: root.products; kind: "modules"; accessibleName: moduleRow.label
            text: root.rows.modules
            entries: root.products.modules
            onPicked: key => root.products.useModule(key, {})
            onTaken: record => root.products.useModule("", record)
            onCatalogueAsked: root.products.askCatalogue("modules", [])
            onNewAsked: addingModel => root.products.askNew("modules", [], addingModel)
        }
    }
    PlantFormRow {
        id: inverterRow
        readonly property real words: Theme.measureText(label, "body").width
        width: parent.width; label: root.products.tr("Inverter"); labelWidth: root.labels
        M.ProductField {
            width: parent.width
            source: root.products; kind: "inverters"; accessibleName: inverterRow.label
            text: root.rows.inverters; emptyText: root.rows.noInverter
            entries: root.products.inverters; counts: true; canAdd: true
            onPicked: key => root.products.checkInverter(key)
            onAdded: record => plantBackend.addInverter(record)
            onCounted: (key, units) => root.products.setInverterCount(key, units)
            onTaken: record => root.products.useInverter(record)
            onCatalogueAsked: root.products.askCatalogue("inverters", [])
            onNewAsked: addingModel => root.products.askNew("inverters", [], addingModel)
        }
    }
    PlantFormRow {
        id: batteryRow
        readonly property real words: Theme.measureText(label, "body").width
        width: parent.width; label: root.products.tr("Battery"); labelWidth: root.labels
        M.ProductField {
            width: parent.width
            source: root.products; kind: "batteries"; accessibleName: batteryRow.label
            text: root.rows.batteries; emptyText: root.rows.noBattery
            entries: root.products.batteries; counts: true
            onTaken: record => root.products.useBattery(record)
            onCounted: (key, units) => root.products.setBatteryUnits(units)
            onCatalogueAsked: root.products.askCatalogue("batteries", [])
            onNewAsked: addingModel => root.products.askNew("batteries", [], addingModel)
        }
    }
}
