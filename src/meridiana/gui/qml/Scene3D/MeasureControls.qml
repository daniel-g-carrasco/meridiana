pragma ComponentBehavior: Bound
import QtQuick

Item {
    id: root
    objectName: "ifcMeasures"
    required property SectionControls controls
    required property Component pill
    required property var words
    readonly property var scene: controls.scene
    readonly property var ruler: scene.inspector.ruler
    readonly property var tokens: controls.styleTokens
    property bool opened: false
    property string mode: "distance"
    property var preview: null
    signal focusRequested()

    function toggle() {
        scene.sectionBox.cancelTool()
        opened = !opened
        focusRequested()
    }
    function choose(name) {
        ruler.cancel()
        mode = name
        preview = null
        focusRequested()
    }
    function place(x,y) {
        const hit = controls.targetAt(x,y,"measure")
        if (hit) ruler.place(mode, hit)
        preview = null
    }
    function handles(event) {
        return opened && [Qt.Key_Escape,Qt.Key_Backspace,Qt.Key_Delete,Qt.Key_Return,Qt.Key_Enter].includes(event.key)
    }
    function key(event) {
        if (!handles(event)) return false
        if (event.key === Qt.Key_Escape) {
            if (ruler.draft.length || ruler.editing >= 0) ruler.cancel()
            else opened = false
        } else if (event.key === Qt.Key_Delete) ruler.reset()
        else if (event.key === Qt.Key_Backspace) ruler.back()
        else if (mode === "area" && ruler.editing < 0 && ruler.draft.length >= 3) ruler.finish()
        event.accepted = true
        return true
    }
    onOpenedChanged: {
        preview = null
        ruler.cancel()
        if (opened) scene.selectHit(null)
    }
    Connections {
        target: root.scene.sectionBox
        function onToolChanged() { if (root.scene.sectionBox.tool) root.opened = false }
        function onGestureChanged() { root.preview = null }
        function onActiveChanged() { root.preview = null }
    }
    Connections {
        target: root.scene
        function onPoseChanged() { root.preview = null }
    }
    HoverHandler {
        id: hover
        enabled: root.opened
        cursorShape: Qt.CrossCursor
        onPointChanged: rest.restart()
        onHoveredChanged: if (!hovered) root.preview = null
    }
    Timer {
        id: rest
        interval: 45
        onTriggered: {
            if (hover.hovered && root.opened && !root.scene.sectionBox.gesture && !root.scene.moving) {
                const p = hover.point.position
                root.preview = root.controls.targetAt(p.x,p.y,"measure")
            }
        }
    }

    function screen(points) {
        const pose = scene.pose, w = scene.width, h = scene.height
        if (!w || !h || !pose || !points.every(p => scene.sectionBox.includes(p))) return []
        const pixels = points.map(p => scene.project(p))
        return pixels.every(p => !!p) ? pixels : []
    }
    component Stroke: Rectangle {
        required property var a
        required property var b
        x: a[0]; y: a[1]-height/2
        width: Math.hypot(b[0]-a[0], b[1]-a[1])
        height: 2
        transformOrigin: Item.Left
        rotation: Math.atan2(b[1]-a[1],b[0]-a[0])*180/Math.PI
        color: root.scene.accent
        antialiasing: true
    }
    component Mark: Rectangle {
        required property var at
        property string kind: "vertex"
        x: at[0]-width/2; y: at[1]-height/2
        width: 9; height: width
        color: root.scene.accent
        border.color: root.tokens.colors.panel
        radius: kind === "face" || kind === "midpoint" ? width/2 : 1
        rotation: kind === "edge" || kind === "face" ? 45 : 0
    }
    component Trace: Item {
        id: trace
        required property var pixels
        property bool closed: false
        property var kinds: []
        Repeater {
            model: Math.max(0, trace.pixels.length - (trace.closed ? 0 : 1))
            delegate: Stroke {
                required property int index
                a: trace.pixels[index] || [0,0]
                b: trace.pixels[(index+1)%trace.pixels.length] || [0,0]
            }
        }
        Repeater {
            model: trace.pixels
            delegate: Mark {
                required property var modelData
                required property int index
                at: modelData
                kind: trace.kinds[index] || "vertex"
            }
        }
    }
    function amount(row) {
        const numbers = row.values.map(v => v.toLocaleString(Qt.locale(), 'f', row.decimals))
        return row.reference + "  " + numbers.join(" · ") + " " + row.unit
    }
    Repeater {
        model: root.ruler.rows
        delegate: Item {
            id: record
            required property int index
            required property var modelData
            z: root.ruler.editing === index ? 1 : 0
            readonly property var pixels: root.screen(modelData.points)
            visible: pixels.length > 0
            readonly property bool span: modelData.mode === "distance"
            readonly property var a: pixels[modelData.mode === "angle" ? 1 : 0] || [0,0]
            readonly property var b: span && pixels.length ? pixels[1] : a
            readonly property bool fits: Math.abs(b[0]-a[0]) > label.width+20 || Math.abs(b[1]-a[1]) > label.height+20
            readonly property bool onLeft: a[0] > root.width/2
            readonly property real cx: fits ? (a[0]+b[0])/2 :
                a[0] + (onLeft ? -1 : 1)*(label.width/2+24)
            readonly property real cy: fits ? (a[1]+b[1])/2 : a[1]
            Stroke {
                visible: !record.fits
                a: record.a
                b: [record.cx,record.cy]
            }
            Trace {
                pixels: record.pixels
                kinds: record.modelData.kinds
                closed: record.modelData.mode === "area"
            }
            Loader {
                id: label
                objectName: "measurePill" + record.index
                sourceComponent: root.pill
                x: record.fits ? record.cx-width/2 : Math.max(0,Math.min(root.width-width,record.cx-width/2))
                y: record.cy-height/2
                width: Math.min(root.width, caption.implicitWidth + 2*root.tokens.space.M)
                height: root.tokens.size.CONTROL
                onLoaded: item.ground = Qt.binding(() => root.tokens.colors.panel)
                Text {
                    id: caption
                    z: 1
                    anchors.centerIn: parent
                    width: Math.max(0, label.width - 2*root.tokens.space.M)
                    horizontalAlignment: Text.AlignHCenter
                    fontSizeMode: Text.Fit
                    text: root.amount(record.modelData)
                    font: label.item ? label.item.font : Qt.font({family:root.tokens.fontFamily})
                    color: root.ruler.editing === record.index ? root.scene.accent : root.tokens.colors.text
                }
                MouseArea {
                    anchors.fill: parent
                    z: 2
                    enabled: root.opened
                    cursorShape: Qt.PointingHandCursor
                    onClicked: {
                        root.choose(record.modelData.mode)
                        root.ruler.edit(record.index)
                    }
                }
            }
        }
    }
    Trace {
        // The moving endpoint must never cover the fixed value while editing.
        z: -1
        pixels: root.screen(root.ruler.draft.concat(root.preview ? [root.preview.point] : []))
        kinds: root.preview ? Array(root.ruler.draft.length).fill("").concat([root.preview.kind]) : []
    }
    Rectangle {
        z: 2
        anchors.bottom: parent.bottom
        anchors.bottomMargin: root.tokens.space.S
        anchors.horizontalCenter: parent.horizontalCenter
        visible: root.opened
        color: root.tokens.colors.panel
        border.color: root.tokens.colors.line
        radius: root.tokens.radius.CONTROL
        readonly property real pad: root.tokens.space.S
        width: Math.min(options.implicitWidth + 2*pad, Math.max(0,root.width-2*pad))
        height: options.height+2*pad
        MouseArea { anchors.fill: parent; hoverEnabled: true }
        Flow {
            id: options
            x: parent.pad; y: x
            width: Math.max(0, root.width-4*x)
            spacing: root.tokens.space.XS
            Repeater {
                model: ["point","distance","elevation","angle","area"]
                delegate: SceneChoice {
                    required property string modelData
                    button: root.controls.button
                    name: "measure_" + modelData
                    label: root.words[modelData]
                    selected: root.mode === modelData
                    onChosen: root.choose(modelData)
                }
            }
            SceneChoice {
                button: root.controls.button
                visible: root.mode === "area" && root.ruler.editing < 0
                enabled: root.ruler.draft.length >= 3
                name: "measureFinish"; label: root.words.finish
                onChosen: root.ruler.finish()
            }
            SceneChoice {
                button: root.controls.button
                name: "measureClear"; label: root.words.clear
                enabled: root.ruler.rows.length + root.ruler.draft.length > 0
                onChosen: root.ruler.reset()
            }
            Text {
                height: root.tokens.size.CONTROL
                verticalAlignment: Text.AlignVCenter
                font.family: root.tokens.fontFamily
                font.pixelSize: root.tokens.text.label.size
                color: root.ruler.invalid ? root.tokens.colors.danger : root.tokens.colors.text
                text: root.ruler.invalid ? root.words.invalid : root.ruler.scale(root.mode)
            }
        }
    }
}
