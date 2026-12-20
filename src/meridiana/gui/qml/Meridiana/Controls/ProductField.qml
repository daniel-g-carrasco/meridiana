import QtQuick
import QtQuick.Templates as T
import Meridiana.Theme

// R629 (Daniel 15/11/2026, the mix «E+D»): the one field that searches a product, the same in the three rows of
// «Products» (Module, Inverter, Battery) and in the module of a sub-field. Closed, it says what the project has (the
// window bar's words, `text`; `emptyText` when it has none); a click drops its list: the products of the project
// («In the project», the check on the one a click on the catalogue replaces, `counts` the number of units beside each),
// the sub-fields' «As the project» (`asProject`), the catalogue's products for what is typed (searched by `source` off
// the window's thread, answered with its `found`), at the foot «Catalogue» and «New product…». A click on a product of
// the catalogue replaces the one with the check (`taken`); after «Add a model» (`canAdd`, the inverters) it adds one
// (`added`): «Add a model» searches at once the models of the maker of the one checked (`maker` of an entry), the
// words in the field to change (Daniel 10/12/2026: «sparisce il tasto e non succede nulla»). Up and Down move over the
// list, Return takes, Esc empties what is typed and then closes.
Item {
    id: root
    objectName: "productField:" + kind
    // the products' backend: search(kind, words), found(kind, words, rows, matching, every), texts
    property var source: null
    property string kind: "modules"
    property string text: ""
    property string emptyText: ""
    property var entries: []
    property var asProject: null
    property bool counts: false
    property bool canAdd: false
    property string accessibleName: ""
    property string tip: ""
    signal picked(var key)
    signal taken(var record)
    signal added(var record)
    signal counted(var key, int units)
    signal catalogueAsked()
    signal newAsked(bool addingModel)
    readonly property var texts: source ? source.texts : ({})
    readonly property bool open: list.visible
    property bool adding: false
    property var results: []
    property int matching: 0
    property int every: 0
    property string answered: ""
    // the entry Return takes (an index of `items`)
    property int current: -1
    readonly property string typed: input.text.trim()
    readonly property var checkedEntry: entries.find(e => e.checked) || null
    readonly property string resultsTitle: adding ? texts.oneMore
        : canAdd && entries.length > 1 && checkedEntry ? texts.insteadOf.replace("{name}", checkedEntry.name) : texts.fromCatalog
    function count(n) { return Number(n).toLocaleString(Qt.locale(), 'f', 0) }
    // what the list shows, in its order: {kind: "entry" | "result" | "group" | "add" | "note", ...}
    readonly property var items: {
        const out = []
        if (asProject) out.push({kind: "entry", key: "project", name: texts.asProject, line: asProject.name, checked: asProject.checked === true})
        if (entries.length > 0) {
            out.push({kind: "group", text: texts.inProject})
            for (const e of entries) out.push({kind: "entry", key: e.key, name: e.name, line: e.line,
                                               checked: e.checked === true && !adding, units: counts ? e.count : undefined})
            if (canAdd && !adding) out.push({kind: "add", text: texts.addModel})
        }
        const recent = source && source.recent ? source.recent[kind] || [] : []
        if (typed === "" && recent.length) {
            out.push({kind: "group", text: texts.recent})
            for (const r of recent) out.push({kind: "result", name: r.name, line: r.line, record: r.record})
        }
        if (adding && typed === "") out.push({kind: "group", text: resultsTitle}, {kind: "note", text: texts.search})
        if (typed !== "") {
            const known = answered === typed
            out.push({kind: "group", text: resultsTitle + (known ? " · " + texts.count.replace("{n}", count(matching)).replace("{all}", count(every)) : "")})
            if (!known) out.push({kind: "note", text: texts.searching})
            else if (results.length === 0) out.push({kind: "note", text: texts.none})
            for (const r of known ? results : []) out.push({kind: "result", name: r.name, line: r.line, record: r.record})
        }
        return out
    }
    readonly property var takeable: items.map((item, i) => item.kind === "entry" || item.kind === "result" || item.kind === "add" ? i : -1).filter(i => i >= 0)
    // the results come: the first is the one Return takes
    onResultsChanged: { const first = items.findIndex(item => item.kind === "result"); if (first >= 0) current = first }
    function step(direction) {
        if (!takeable.length) return
        const at = takeable.indexOf(current)
        current = takeable[at < 0 ? (direction > 0 ? 0 : takeable.length - 1) : Math.max(0, Math.min(takeable.length - 1, at + direction))]
        lines.show(current)
    }
    function take(index) {
        const item = items[index]
        if (!item) return
        if (item.kind === "add") {
            adding = true; current = -1
            const maker = String((checkedEntry || entries[0] || {}).maker || "").trim()
            input.text = maker !== "" ? maker + " " : ""
            input.cursorPosition = input.text.length
            input.forceActiveFocus()
            if (maker !== "" && source) source.search(kind, input.text)
            return
        }
        if (item.kind === "entry") {
            picked(item.key)
            if (canAdd && entries.length > 1) {
                adding = false
                input.forceActiveFocus()
                return
            }
        }
        else if (item.kind === "result") {
            if (adding) added(item.record); else taken(item.record)
            source.remember(kind, item.record)
        }
        else return
        list.close()
        input.focus = false
    }
    implicitWidth: Theme.size.READING / 2
    implicitHeight: input.implicitHeight
    Connections {
        target: root.source
        function onFound(kind, words, rows, matching, every) {
            if (kind !== root.kind || !list.visible || words.trim() !== root.typed) return
            root.matching = matching; root.every = every; root.answered = words.trim(); root.results = rows
        }
    }
    Timer { id: wait; interval: AppMetrics.searchWait; onTriggered: if (root.source) root.source.search(root.kind, input.text) }
    TextField {
        id: input
        objectName: "productSearch:" + root.kind
        anchors.fill: parent
        leftPadding: AppMetrics.productLens
        rightPadding: Theme.size.COMPACT
        // closed, the product the field stands for, as a combo box shows its choice; open, the hint is dimmed
        placeholderText: root.text !== "" ? root.text : root.emptyText
        placeholderTextColor: root.text !== "" && !list.visible ? Theme.colors.text : Theme.colors.muted
        Accessible.name: root.accessibleName
        Accessible.description: root.tip
        onPressed: if (!list.visible) list.open()
        onTextEdited: { if (!list.visible) list.open(); root.current = -1; wait.restart() }
        Keys.onDownPressed: { if (!list.visible) list.open(); root.step(1) }
        Keys.onUpPressed: root.step(-1)
        Keys.onReturnPressed: root.take(root.current)
        Keys.onEnterPressed: root.take(root.current)
        Keys.onEscapePressed: event => {
            if (text !== "") { text = ""; root.answered = ""; root.results = [] }
            else if (root.adding) root.adding = false
            else { list.close(); focus = false }
            event.accepted = true
        }
        Icon { name: "search"; color: Theme.colors.text2; width: Theme.icon.CONTROL; height: width
            x: Math.round((AppMetrics.productLens - width) / 2 + Theme.space.XXS); anchors.verticalCenter: parent.verticalCenter }
        Arrow { x: Math.round(parent.width - Theme.size.COMPACT / 2 - width / 2); y: Math.round((parent.height - height) / 2)
            active: input.hovered || input.activeFocus || list.visible }
        HoverHandler { id: hover }
        ToolTip { visible: hover.hovered && root.tip !== "" && !list.visible; text: root.tip }
    }
    Popup {
        id: list
        objectName: "productList:" + root.kind
        align: "end"
        width: Math.max(root.width, AppMetrics.productList)
        height: Math.min(ControlMetrics.menuTall, lines.contentHeight + foot.height) + topPadding + bottomPadding
        onClosed: { input.text = ""; root.adding = false; root.results = []; root.answered = ""; root.current = -1 }
        contentItem: Item {
            implicitHeight: lines.contentHeight + foot.height
            Flickable {
                id: lines
                width: parent.width
                height: parent.height - foot.height
                contentHeight: column.implicitHeight
                clip: true
                boundsBehavior: Flickable.StopAtBounds
                T.ScrollBar.vertical: ScrollBar { fades: false; visible: size < 1 }
                function show(index) {
                    const item = shownItems.itemAt(index)
                    if (!item) return
                    if (item.y < contentY) contentY = item.y
                    else if (item.y + item.height > contentY + height) contentY = item.y + item.height - height
                }
                Column {
                    id: column
                    width: lines.width
                    Repeater {
                        id: shownItems
                        model: root.items
                        Item {
                            id: line
                            required property var modelData
                            required property int index
                            readonly property bool takeable: modelData.kind === "entry" || modelData.kind === "result"
                            objectName: "productItem:" + modelData.kind
                            width: column.width
                            height: modelData.kind === "group" ? AppMetrics.productGroup
                                  : modelData.kind === "entry" || modelData.kind === "result" ? AppMetrics.productEntry
                                  : modelData.kind === "add" ? addModel.implicitHeight + 2 * AppMetrics.productActionGap : Theme.size.CONTROL
                            Rectangle {
                                anchors.fill: parent
                                visible: line.takeable
                                radius: ControlMetrics.menuItemRadius
                                color: root.current === line.index ? Theme.colors.select_bg : press.containsMouse ? Theme.colors.hover : "transparent"
                            }
                            MouseArea {
                                id: press
                                anchors.fill: parent
                                enabled: line.takeable || line.modelData.kind === "add"
                                hoverEnabled: true
                                onClicked: root.take(line.index)
                            }
                            Label {
                                visible: line.modelData.kind === "group" || line.modelData.kind === "note"
                                x: ControlMetrics.menuItemPadH + Theme.space.S; width: parent.width - 2 * x
                                anchors.bottom: parent.bottom; anchors.bottomMargin: line.modelData.kind === "group" ? Theme.space.XS : 0
                                anchors.top: line.modelData.kind === "note" ? parent.top : undefined
                                verticalAlignment: line.modelData.kind === "note" ? Text.AlignVCenter : Text.AlignBottom
                                text: line.modelData.kind === "group" ? String(line.modelData.text || "").toLocaleUpperCase() : line.modelData.text || ""
                                textStyle: line.modelData.kind === "group" ? "caption" : "secondary"
                                color: Theme.colors.muted; elide: Text.ElideRight
                            }
                            Button {
                                id: addModel
                                visible: line.modelData.kind === "add"
                                objectName: "productAddModel"
                                x: ControlMetrics.menuItemPadH; anchors.verticalCenter: parent.verticalCenter
                                flat: true; iconName: "plus"; text: line.modelData.text || ""
                                onClicked: root.take(line.index)
                            }
                            CheckMark {
                                visible: line.takeable && line.modelData.checked === true
                                x: ControlMetrics.menuItemPadH + Theme.space.XXS; anchors.verticalCenter: parent.verticalCenter
                            }
                            Column {
                                visible: line.takeable
                                x: ControlMetrics.menuItemPadH + Theme.icon.CONTROL + Theme.space.S
                                anchors.verticalCenter: parent.verticalCenter
                                width: parent.width - x - ControlMetrics.menuItemPadH - (units.visible ? units.width + Theme.space.S : 0)
                                Label { width: parent.width; text: line.modelData.name || ""; textStyle: "strong"; elide: Text.ElideRight }
                                Label { width: parent.width; text: line.modelData.line || ""; textStyle: "secondary"; color: Theme.colors.text2
                                    elide: Text.ElideRight; visible: text !== "" }
                            }
                            NumberField {
                                id: units
                                objectName: "productUnits"
                                visible: line.modelData.units !== undefined
                                width: AppMetrics.productCount
                                anchors.right: parent.right; anchors.rightMargin: ControlMetrics.menuItemPadH; anchors.verticalCenter: parent.verticalCenter
                                decimals: 0; minimum: 1; maximum: 999
                                value: line.modelData.units || 1
                                Accessible.name: root.texts.units
                                onValueEdited: value => root.counted(line.modelData.key, Math.round(value))
                            }
                        }
                    }
                }
            }
            Item {
                id: foot
                anchors.bottom: parent.bottom
                width: parent.width
                height: Theme.line.HAIR + footRow.implicitHeight + 2 * AppMetrics.productActionGap
                Rectangle { width: parent.width; height: Theme.line.HAIR; color: Theme.colors.line_soft }
                Row {
                    id: footRow
                    x: ControlMetrics.menuItemPadH; y: Theme.line.HAIR + AppMetrics.productActionGap
                    spacing: Theme.space.XS
                    Button { objectName: "productCatalogue"; flat: true; text: root.texts.catalogue || ""
                        onClicked: { list.close(); root.catalogueAsked() } }
                    Button { objectName: "productNew"; flat: true; text: root.texts.newProduct || ""
                        onClicked: { const add = root.adding; list.close(); root.newAsked(add) } }
                    Button { objectName: "productAssistant"; flat: true; text: "Meridio"
                        onClicked: { list.close(); root.source.askAssistant() } }
                }
            }
        }
    }
}
