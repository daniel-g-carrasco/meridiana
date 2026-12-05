import QtQuick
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
    function orient(axes, centre) {
        const offset = Box.world({axes: axes, origin: [0, 0, 0]}, Box.centre(limits))
        frame = {axes: axes, origin: centre.map((v, i) => v - offset[i])}
        oriented = true
    }

    function setContent(bounds) {
        if (!bounds || bounds.length !== 6) {
            clear()
            return
        }
        cancelDrag()
        if (!changed)
            limits = bounds.slice()
        initial = bounds.slice()
    }
    function clear() {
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
        gesture = { face: face, point: point, start: start, before: limits.slice() }
        return true
    }
    function moveDrag(ray) {
        if (!gesture) return
        const face = gesture.face
        const value = along(ray, gesture.point, face)
        if (value === null) return
        const next = gesture.before.slice()
        const wanted = next[face] + value - gesture.start
        next[face] = face < 3 ? Math.min(wanted, next[face+3]-Box.MIN_SPAN)
                              : Math.max(wanted, next[face-3]+Box.MIN_SPAN)
        limits = next
    }
    function endDrag() { gesture = null }
    function cancelDrag() {
        if (gesture) limits = gesture.before
        gesture = null
    }
}
