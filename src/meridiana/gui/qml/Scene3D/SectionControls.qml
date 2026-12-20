pragma ComponentBehavior: Bound
import QtQuick
import "CameraMath.js" as Cam
import "SectionMath.js" as Box

FocusScope {
    id: root
    objectName: "sectionControls"
    required property IfcScene scene
    required property color fill
    required property var styleTokens
    required property Component button
    required property Component numberField
    required property var words
    property var otherHit: null
    readonly property SectionBox box: scene.sectionBox
    signal gestureStarted()

    function targetAt(x, y, mode = box.edgeMode ? "edge" : "face") {
        const other = otherHit ? otherHit(x, y) : null
        const hit = scene.hitAt(x, y, other, true)
        if (!hit?.normal) return null
        if (mode === "face") return hit
        const radius = 9
        let nearest = radius, edge = null, vertex = null, reach = radius
        for (const [a,b] of hit.edges) {
            const delta = Cam.sub(b,a)
            const span = box.active ? box.interval([a,delta], 0, 1) : [0,1]
            if (!span) continue
            const segment = span.map(t => Cam.add(a, Cam.scale(delta,t)))
            const pixels = segment.map(p => scene.project(p))
            const distance = Box.distanceToSegment([x,y], ...pixels)
            if (distance < nearest) {
                nearest = distance
                edge = segment
            }
            if (mode === "measure") {
                for (let i=0; i<2; ++i) {
                    const d = pixels[i] ? Math.hypot(pixels[i][0]-x,pixels[i][1]-y) : Infinity
                    if (d < reach) {
                        reach = d
                        vertex = {point:segment[i], edge:segment, kind:"vertex"}
                    }
                }
            }
        }
        const face = mode === "measure" ? Object.assign({kind:"face"},hit) : null
        if (!edge) return face
        const d = Cam.sub(edge[1],edge[0])
        const t = Cam.clamp(Cam.dot(Cam.sub(hit.point,edge[0]), d) / (Cam.dot(d,d) || 1),0,1)
        let snap = {edge:edge, point:Cam.add(edge[0], Cam.scale(d,t)), kind:"edge"}
        if (mode === "measure") {
            const mid = Cam.add(edge[0],Cam.scale(d,.5)), pixel = scene.project(mid)
            if (vertex) snap = vertex
            else if (pixel && Math.hypot(pixel[0]-x,pixel[1]-y) < radius)
                snap = {edge:edge, point:mid, kind:"midpoint"}
        }
        // Verify the actual target, too. The pointer can be beside an occluder.
        const pixel = scene.project(snap.point)
        if (!pixel) return face
        const obstacle = otherHit ? otherHit(...pixel) : null
        const front = scene.hitAt(...pixel, obstacle)
        const ray = scene.rayAt(...pixel)
        if (front && Cam.dot(Cam.sub(snap.point, front.point), ray[1]) > box.tolerance) return face
        if (mode === "edge") return {edge:snap.edge, point:snap.point}
        return Object.assign({},hit,{facePoint:hit.point},snap)
    }

    SectionHandles {
        id: handles
        anchors.fill: parent
        section: root.box
        ink: root.scene.accent
        fill: root.fill
        projector: {
            const pose = root.scene.pose, w = root.scene.width, h = root.scene.height
            return p => w && h && pose ? root.scene.project(p) : null
        }
        rayAt: (x, y) => root.scene.rayAt(x, y)
        onDragStarted: root.gestureStarted()
        onViewRequested: root.scene.lookAtSection()
    }
    SectionGuide {
        id: guide
        objectName: "sectionGuide"
        anchors.fill: parent
        visible: mouse.visible
        scene: root.scene
        fill: root.fill
        edges: handles.edges
    }
    Connections {
        target: root.scene
        function onPoseChanged() {
            if (root.box.turn) root.box.cancelTool()
            Qt.callLater(root.settlePointer)
        }
    }
    // What lies under a pointer that does not move is read again from its point when the camera moves under it (the
    // wheel goes to the view): the ring of Rotate lit, the target of Align looked for again after its pause
    // (app-template docs/22, «Puntatore fermo»). Before, the camera put them out until the pointer moved.
    function settlePointer() {
        guide.hot = mouse.containsMouse && !mouse.pressed && box.tool === "rotate" ? guide.pick(mouse.mouseX, mouse.mouseY) : -1
        box.targetHit = null
        if (mouse.containsMouse && box.tool === "align") probe.restart()
    }
    Timer {
        id: probe
        interval: 35
        onTriggered: if (mouse.containsMouse && root.box.tool === "align")
            root.box.targetHit = root.targetAt(mouse.mouseX, mouse.mouseY)
    }
    MouseArea {
        id: mouse
        anchors.fill: parent
        visible: root.box.active && root.box.tool !== ""
        cursorShape: root.box.tool === "align" ? Qt.CrossCursor :
            pressed ? Qt.ClosedHandCursor : guide.hot >= 0 ? Qt.OpenHandCursor : Qt.SizeHorCursor
        hoverEnabled: true
        preventStealing: true
        onPressed: event => {
            root.gestureStarted()
            if (root.box.tool === "rotate") {
                const index = guide.pick(event.x,event.y)
                if (index >= 0) root.box.selectAxis(index)
                root.box.beginTurn(event.x, event.y, index < 0 ? null : guide.bearing(event.x,event.y))
            }
        }
        function updateTurn(event) {
            root.box.moveTurn(event.x, event.y, !!(event.modifiers & Qt.ShiftModifier),
                              guide.bearing(event.x,event.y))
        }
        onPositionChanged: event => {
            if (root.box.turn) {
                updateTurn(event)
            } else if (root.box.tool === "rotate") {
                guide.hot = guide.pick(event.x,event.y)
            } else if (!probe.running) probe.start()
        }
        onExited: { guide.hot = -1; root.box.targetHit = null }
        onReleased: event => {
            if (root.box.turn) {
                updateTurn(event)
                root.box.endTurn()
            }
        }
        onClicked: event => {
            if (root.box.tool === "align") root.box.alignSection(root.targetAt(event.x, event.y))
        }
        onWheel: wheel => { wheel.accepted = !!root.box.turn }
        onCanceled: root.box.cancelTool()
    }
    Loader {
        id: palette
        anchors.fill: parent
        active: mouse.visible
        sourceComponent: Item {
            SectionPanel {
                box: root.box
                styleTokens: root.styleTokens
                button: root.button
                numberField: root.numberField
                words: root.words
            }
        }
    }
}
