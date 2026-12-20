pragma ComponentBehavior: Bound
import QtQuick
import "CameraMath.js" as Cam
import "SectionMath.js" as Box

Item {
    id: root
    required property IfcScene scene
    required property var edges
    required property color fill
    readonly property SectionBox box: scene.sectionBox
    readonly property var colours: ["#ce3c35", "#178552", "#2063cd"]
    readonly property bool rotating: box.tool === "rotate"
    readonly property var frame: box.turn ? box.turn.before.frame : box.frame
    readonly property var pivot: visible ? box.turn ? box.turn.centre : box.centre() : null
    readonly property var centre: pivot ? scene.project(pivot) : null
    readonly property real radius: centre ? Cam.pixelSize(scene.pose, pivot, height)
        * Math.min(140, width * .27, height * .23) : 0
    property int hot: -1
    readonly property int focusAxis: hot >= 0 && !box.turn ? hot : box.turnAxis
    readonly property real degrees: box.turn ? box.angle : box.typedAngle
    readonly property real start: box.turn ? box.turn.start ?? 0 : 0
    readonly property var rings: rotating && centre ? [0,1,2].map(i =>
        Array.from({length: 97}, (_, k) => point(i, k * 360 / 96))) : []
    readonly property var labels: rings.map((path, i) => {
        // Put the letters on three different sides, away from ring intersections.
        let best = -Infinity, label = null
        for (const p of path) {
            if (!p) continue
            const dx = p[0]-centre[0], dy = p[1]-centre[1]
            const value = [-dx-dy, dx-dy, dy][i]
            if (value > best) { best = value; label = p }
        }
        return label
    })
    function point(i, angle) {
        return scene.project(Box.pointOnRing(pivot, frame, i, radius, angle))
    }
    function pick(x, y) {
        let best = 8, index = -1
        for (let i=0; i<rings.length; ++i) {
            const path = rings[i], label = labels[i]
            if (label && Math.hypot(label[0]-x, label[1]-y) <= 12) return i
            for (let k=1; k<path.length; ++k) {
                const distance = Box.distanceToSegment([x,y], path[k-1], path[k])
                if (distance < best) { best = distance; index = i }
            }
        }
        return index
    }
    function bearing(x, y) {
        if (!centre || Math.hypot(x-centre[0], y-centre[1]) < 4) return null
        const axis = Box.axis(frame, box.turnAxis)
        const ray = scene.rayAt(centre[0], centre[1])
        if (Math.abs(Cam.dot(ray[1], axis)) < .08) return null
        return Box.bearing(scene.rayAt(x, y), pivot, frame, box.turnAxis)
    }
    // The projected reference, live radial line and box all use the same local frame.
    readonly property var drawing: {
        if (!visible) return null
        const ghost = box.turn ? frame : box.draft
        const corners = ghost ? Array.from({length: 8},
            (_, i) => scene.project(Box.world(ghost, Box.corner(box.limits, i)))) : []
        const hit = box.preview?.hit
        const target = hit ? (hit.edge || hit.triangle || []).map(p => scene.project(p)) : []
        const axis = Box.axis(frame, focusAxis)
        const ends = rotating && centre ? [-1.25,1.25].map(d =>
            scene.project(Cam.add(pivot, Cam.scale(axis, radius*d)))) : []
        return {corners, target, ends, rings, centre, focusAxis,
                mark: hit ? scene.project(hit.point) : null,
                reference: ends.length ? point(focusAxis, start) : null,
                current: ends.length ? point(focusAxis, start + degrees) : null}
    }
    onDrawingChanged: canvas.requestPaint()
    Canvas {
        id: canvas
        anchors.fill: parent
        onPaint: {
            const ctx = getContext("2d"), d = root.drawing
            ctx.reset()
            if (!d) return
            function line(path, colour, weight, dash = false, shade = false) {
                if (!path.length || path.some(p => !p)) return
                ctx.beginPath()
                ctx.moveTo(...path[0])
                for (let i=1; i<path.length; ++i) ctx.lineTo(...path[i])
                if (shade) {
                    ctx.closePath()
                    ctx.fillStyle = "#50ffac38"
                    ctx.fill()
                }
                ctx.setLineDash(dash ? [5,4] : [])
                ctx.lineWidth = weight
                ctx.strokeStyle = colour
                ctx.stroke()
            }
            if (d.corners.length) {
                for (const edge of root.edges)
                    line(edge.map(i => d.corners[i]), root.scene.accent, 2, true)
            }
            if (d.mark) {
                line(d.target, "#ef8b16", d.target.length === 2 ? 5 : 2, false, d.target.length === 3)
                ctx.beginPath()
                ctx.arc(...d.mark, 5, 0, Math.PI*2)
                ctx.fillStyle = "#ef8b16"
                ctx.fill()
                ctx.strokeStyle = root.fill
                ctx.lineWidth = 2
                ctx.stroke()
            }
            if (!d.rings.length) return
            const i = d.focusAxis, colour = root.colours[i]
            for (let j=0; j<3; ++j) {
                if (j !== i) line(d.rings[j], root.colours[j], 2)
            }
            line(d.ends, colour, 2, true)
            line(d.rings[i], root.fill, 6)
            line(d.rings[i], colour, 4)
            line([d.centre, d.current], colour, 2)
            line([d.centre, d.reference], root.fill, 4, true)
            line([d.centre, d.reference], "#495766", 2, true)
            ctx.beginPath()
            ctx.arc(...d.centre, 4, 0, Math.PI*2)
            ctx.fillStyle = colour
            ctx.fill()
        }
    }
    Repeater {
        model: root.labels.length
        delegate: Rectangle {
            required property int index
            readonly property var p: root.labels[index]
            objectName: "ring" + "XYZ"[index]
            visible: !!p
            x: p ? p[0]-width/2 : 0
            y: p ? p[1]-height/2 : 0
            width: index === root.focusAxis ? 26 : 21
            height: width
            radius: width/2
            color: root.colours[index]
            border.color: root.fill
            border.width: 2
            Text {
                anchors.centerIn: parent
                text: "XYZ"[parent.index]
                color: "white"
                font.bold: true
                font.pixelSize: 13
            }
        }
    }
}
