import QtQuick
import "CameraMath.js" as Cam
import "SectionMath.js" as Box

QtObject {
    id: root
    objectName: "sectionBox"
    property var initial: null
    property var limits: null
    property var frame: Box.identity()
    property bool oriented: false
    property bool active: false
    property bool opened: false
    property int activeFace: 5
    function faceView(pose, aspect) {
        return Box.faceView(pose, frame, limits, activeFace, aspect)
    }
    property var gesture: null
    readonly property bool available: !!initial
    readonly property bool changed: !!limits && !!initial && (oriented || limits.some((v, i) => v !== initial[i]))
    // Expand the render bounds by the same tolerance used for ray queries (scene metres).
    readonly property real tolerance: 0.0001
    readonly property vector3d lower: limits ? Qt.vector3d(limits[0]-tolerance, limits[1]-tolerance,
                                                          limits[2]-tolerance) : Qt.vector3d(0, 0, 0)
    readonly property vector3d upper: limits ? Qt.vector3d(limits[3]+tolerance, limits[4]+tolerance,
                                                          limits[5]+tolerance) : Qt.vector3d(0, 0, 0)
    readonly property var clipBounds: active ? [[lower.x, lower.y, lower.z], [upper.x, upper.y, upper.z]] : []

    readonly property matrix4x4 transform: {
        const a = frame.axes, offset = Box.direction(frame, frame.origin)
        return Qt.matrix4x4(...a[0], -offset[0], ...a[1], -offset[1], ...a[2], -offset[2], 0, 0, 0, 1)
    }

    function world(point) { return Box.world(frame, point) }
    function faceCentre(face) { return world(Box.faceCentre(limits, face)) }
    function centre() { return world(Box.centre(limits)) }
    function localRay(ray) { return [Box.local(frame, ray[0]), Box.direction(frame, ray[1])] }
    function along(ray, point, face) {
        return Box.along(localRay(ray), Box.local(frame, point), face % 3)
    }
    function setContent(bounds) {
        if (!bounds || bounds.length !== 6) {
            clear()
            return
        }
        cancelTool()
        past = []
        future = []
        if (!changed)
            limits = bounds.slice()
        initial = bounds.slice()
        activeFace = 5
    }
    function clear() {
        cancelTool()
        past = []
        future = []
        active = false
        opened = false
        gesture = null
        limits = null
        initial = null
        frame = Box.identity()
        oriented = false
    }
    function toggle() {
        if (!available) return
        cancelDrag()
        active = !active
        if (active) opened = true
    }
    function reset() {
        if (!available) return
        cancelDrag()
        limits = initial.slice()
        frame = Box.identity()
        oriented = false
    }
    function includes(point) {
        return !active || Box.includes(clipBounds, Box.local(frame, point))
    }
    function interval(ray, near, far) {
        return Box.interval(clipBounds, localRay(ray), near, far)
    }
    function depthRange(position, forward, near, far) {
        if (clipBounds.length !== 2) return [near, far]
        const extent = Math.max(1, ...position.map(Math.abs), ...frame.origin.map(Math.abs))
        return Box.depthRange(clipBounds, Box.local(frame, position), Box.direction(frame, forward), near, far, extent)
    }
    function beginDrag(face, point, ray) {
        if (!active) return false
        const start = along(ray, point, face)
        if (start === null) return false
        gesture = { face: face, point: point, start: start, before: snapshot() }
        return true
    }
    function moveDrag(ray) {
        if (!gesture) return
        const face = gesture.face
        const value = along(ray, gesture.point, face)
        if (value === null) return
        const next = gesture.before.limits.slice()
        const wanted = next[face] + value - gesture.start
        next[face] = face < 3 ? Math.min(wanted, next[face+3]-Box.MIN_SPAN)
                              : Math.max(wanted, next[face-3]+Box.MIN_SPAN)
        limits = next
    }
    function endDrag() {
        if (gesture && limits.some((v, i) => v !== gesture.before.limits[i])) remember(gesture.before)
        gesture = null
    }
    function cancelDrag() {
        if (gesture) restore(gesture.before)
        gesture = null
    }

    property string tool: ""
    property var turn: null
    property int turnAxis: 2
    property int turnStep: 5
    property real angle: 0
    property real typedAngle: 0
    property bool edgeMode: false
    property bool inverted: false
    property bool placeFace: true
    property int side: -1
    property var targetHit: null
    readonly property var preview: tool === "align" && targetHit
        ? Box.target(snapshot(), targetHit, edgeMode, turnAxis, side, inverted, placeFace) : null
    readonly property var draft: tool === "rotate" && !turn && typedAngle
        ? rotationFrame(snapshot(), typedAngle) : preview ? preview.frame : null
    property var past: []
    property var future: []
    readonly property bool undoAvailable: past.length > 0 && !turn && !gesture
    readonly property bool redoAvailable: future.length > 0 && !turn && !gesture
    function snapshot() {
        return {frame: root.frame, oriented: root.oriented, limits: root.limits.slice()}
    }
    function restore(state) {
        frame = state.frame
        oriented = state.oriented
        limits = state.limits
    }
    function remember(before) {
        past = past.concat([before])
        future = []
    }
    function undoBox() {
        if (!undoAvailable) return
        cancelTool()
        future = future.concat([snapshot()])
        restore(past[past.length - 1])
        past = past.slice(0, -1)
    }
    function redoBox() {
        if (!redoAvailable) return
        cancelTool()
        past = past.concat([snapshot()])
        restore(future[future.length - 1])
        future = future.slice(0, -1)
    }
    onEdgeModeChanged: {
        side = -1
        targetHit = null
    }
    function startTool(name) {
        const previous = tool
        cancelTool()
        if (previous !== name && active) tool = name
    }
    function cancelTool() {
        if (turn) restore(turn.before)
        turn = null
        angle = 0
        typedAngle = 0
        targetHit = null
        cancelDrag()
        tool = ""
    }
    function command(name) {
        cancelTool()
        if (!available) return
        if (name === "section_reset") {
            if (changed) remember(snapshot())
            reset()
        } else if (name === "section_toggle") toggle()
        else if (name === "section_undo") undoBox()
        else if (name === "section_redo") redoBox()
    }

    function beginTurn(x, y, bearing) {
        if (!active || turn) return
        turn = {before: snapshot(), x: x, y: y, centre: centre(), start: bearing,
                last: bearing, raw: 0, moved: false}
    }
    function moveTurn(x, y, free, bearing) {
        if (!turn) return
        if (!turn.moved && Math.hypot(x-turn.x, y-turn.y) < 3) return
        turn.moved = true
        if (turn.start == null) {
            turn.raw = (x - turn.x) * Cam.DEGREES_PER_PIXEL
        } else {
            if (bearing == null) return
            turn.raw += Box.unwrap(bearing - turn.last)
            turn.last = bearing
        }
        showTurn(free)
    }
    function showTurn(free) {
        if (!turn) return
        angle = free ? turn.raw : Box.snapped(turn.raw, turnStep)
        frame = angle ? rotationFrame(turn.before, angle) : turn.before.frame
        oriented = !!angle || turn.before.oriented
    }
    function endTurn() {
        if (!turn) return
        const before = turn.before
        turn = null
        if (angle !== 0) {
            remember(before)
            cancelTool()
        } else restore(before)
    }
    function rotationFrame(before, degrees) {
        const local = Box.axis(before.frame, turnAxis)
        return Box.rotated(before.frame, before.limits, Cam.axisAngle(local, degrees),
                           Box.world(before.frame, Box.centre(before.limits)))
    }
    function applyAngle(degrees) {
        if (!active || turn || !Number.isFinite(degrees) || degrees === 0) return
        const before = snapshot()
        frame = rotationFrame(before, degrees)
        oriented = true
        remember(before)
        cancelTool()
    }
    function alignSection(hit) {
        if (!active) return
        const before = snapshot()
        const result = Box.target(before, hit, edgeMode, turnAxis, side, inverted, placeFace)
        if (!result) return
        frame = result.frame
        if (!edgeMode) activeFace = result.face
        oriented = true
        remember(before)
        cancelTool()
    }
    function selectAxis(i) {
        if (turn) return
        turnAxis = i
        if (edgeMode && side === i) side = -1
    }
    function takesKey(event) {
        if (!active) return false
        const key = event.key
        // Ctrl+Shift+Y belongs to Reset section, even when Redo is available.
        if (event.modifiers & Qt.ControlModifier)
            return event.modifiers === Qt.ControlModifier && (key === Qt.Key_Z || key === Qt.Key_Y)
        if (!gesture && !tool) return false
        return key === Qt.Key_Escape || key === Qt.Key_Return || key === Qt.Key_Enter ||
            (!!turn && key === Qt.Key_Shift) ||
            (!turn && (tool === "rotate" || (tool === "align" && edgeMode))
                && key >= Qt.Key_X && key <= Qt.Key_Z)
    }
    function handleKey(event) {
        if (!takesKey(event)) return false
        const key = event.key
        if (event.modifiers & Qt.ControlModifier) {
            if (key === Qt.Key_Z) undoBox()
            else redoBox()
        } else if (key === Qt.Key_Escape) cancelTool()
        else if (key === Qt.Key_Shift) showTurn(true)
        else if (key >= Qt.Key_X && key <= Qt.Key_Z) selectAxis(key - Qt.Key_X)
        else if (turn) endTurn()
        else if (gesture) endDrag()
        else if (preview) alignSection(targetHit)
        else if (tool === "rotate") applyAngle(typedAngle)
        event.accepted = true
        return true
    }
}
