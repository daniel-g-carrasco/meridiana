// SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick
import "CameraMath.js" as Cam
import "Navigation.js" as Nav

Item {
    id: root
    objectName: "sceneNavigation"
    required property IfcScene scene
    required property var styles
    required property string navigationStyle
    required property string orbitMode
    required property string pivotMode
    required property bool pivotHint
    required property bool reducedMotion
    required property int duration
    property bool touchpad: false
    // A linked editor may already have registered these keys in its command registry.
    property bool sectionShortcuts: true
    property var sectionAction: name => scene.sectionBox.command(name)
    Shortcut {
        sequence: "Ctrl+Shift+X"
        enabled: root.sectionShortcuts && root.visible && root.scene.sectionBox.available
        onActivated: root.sectionAction("section_toggle")
    }
    Shortcut {
        sequence: "Ctrl+Shift+Y"
        enabled: root.sectionShortcuts && root.visible && root.scene.sectionBox.changed
        onActivated: root.sectionAction("section_reset")
    }
    property var pick: (x, y) => scene.hitAt(x, y)
    property var selection: scene.selectedBounds.centre || scene.inspector.selection.scenePoint || []
    property var nav: Nav.create(styles[navigationStyle] || styles.autocad)
    property var pressedHit: null
    property var orbitPoint: null
    property var depthPoint: null
    property var hintPoint: null
    // The pivot shown under a pointer that does not move follows what lies under it (app-template docs/22,
    // «Puntatore fermo»): the pointer's last point in the view and whether its host shows the pivot there are kept,
    // and the pivot is looked for there again after a release and once the camera rests from a wheel, a flight or a
    // pinch. A host that loses the pointer sets hintPoint to null: nothing is looked for until it moves again.
    property point hintAt: Qt.point(0, 0)
    property bool hintShown: false
    readonly property int hintRest: 180
    function hintHere(flags) {
        hintPoint = pivotHint && hintShown && Nav.previewsOrbit(nav, flags) ? pivotAt(pick(hintAt.x, hintAt.y)) : null
    }
    onPoseChanged: if (hintPoint) hintLater.restart()
    Timer { id: hintLater; interval: root.hintRest; onTriggered: if (root.hintPoint) root.hintHere(root.nav.mods) }
    property bool orbiting: false
    property bool spaceHeld: false
    property var startPose: null
    property var endPose: null
    property real progress: 0
    readonly property var pose: scene.pose
    signal applied(var state)
    signal interacted()
    signal clicked(var action)
    signal command(string name)
    signal fitAll()

    function stop() {
        flight.stop()
        panRest.stop()
        depthPoint = null
    }
    function go(state, animate) {
        stop()
        if (!animate || reducedMotion || duration <= 0) { applied(state); return }
        startPose = Cam.copy(pose)
        endPose = state
        progress = 0
        flight.start()
    }
    onProgressChanged: if (startPose && endPose)
        applied(progress === 1 ? endPose : Cam.between(startPose, endPose, progress))
    NumberAnimation { id: flight; target: root; property: "progress"; from: 0; to: 1; duration: root.duration }
    Timer { id: panRest; interval: 180; onTriggered: root.depthPoint = null }

    function mods(flags) {
        const result = []
        if (flags & Qt.ControlModifier) result.push("ctrl")
        if (flags & Qt.ShiftModifier) result.push("shift")
        if (flags & Qt.AltModifier) result.push("alt")
        if (spaceHeld) result.push("space")
        return result
    }
    function button(flag) { return flag === Qt.LeftButton ? "left" : flag === Qt.RightButton ? "right" : "middle" }
    function reset() {
        Nav.reset(nav)
        orbiting = spaceHeld = false
        hintPoint = pressedHit = depthPoint = null
    }
    function begin(mouse, hit = undefined) {
        stop()
        pressedHit = hit === undefined ? pick(mouse.x, mouse.y) : hit
        actions(Nav.press(nav, button(mouse.button), mods(mouse.modifiers), mouse.x, mouse.y))
    }
    function move(mouse, preview = true) {
        const flags = mods(mouse.modifiers)
        actions(Nav.move(nav, mouse.x, mouse.y, flags))
        hintAt = Qt.point(mouse.x, mouse.y)
        hintShown = preview
        if (mouse.buttons) hintPoint = null
        else hintHere(flags)
    }
    function release(mouse) {
        const flags = mods(mouse.modifiers)
        const additive = mouse.button === Qt.LeftButton && Nav.same(flags, ["shift"]) &&
                         Nav.same(nav.held, ["left"]) && !nav.moved
        const events = Nav.release(nav, button(mouse.button), flags, mouse.x, mouse.y)
        if (!events.length && additive) events.push(Nav.action("select", "once", mouse.x, mouse.y, flags))
        actions(events)
        if (!nav.held.length) {
            pressedHit = null
            hintAt = Qt.point(mouse.x, mouse.y)
            if (contains(hintAt)) hintHere(flags)
            else hintPoint = null
        }
    }
    function doubleClick(mouse) {
        actions(Nav.doubleClick(nav, button(mouse.button), mods(mouse.modifiers), mouse.x, mouse.y))
    }
    function surface(hit) {
        // The solar host also draws a wide, pickable lawn below the federation.
        return hit && hit.name !== "ground" ? hit.point : null
    }
    function pivotAt(hit) {
        if (pivotMode === "selection" && selection.length && scene.sectionBox.includes(selection))
            return selection.slice()
        if (pivotMode === "centre") return pose.target.slice()
        return surface(hit) || scene.focusPoint()
    }
    function actions(list) {
        for (const a of list) {
            if (a.phase === "begin") {
                stop()
                const hit = nav.held.length ? pressedHit : pick(a.x, a.y)
                orbitPoint = pivotAt(hit)
                depthPoint = surface(hit) || scene.focusPoint()
                orbiting = a.kind === "orbit"
            } else if (a.phase === "move") {
                interacted()
                // Angles follow a fraction of the logical viewport. Pan follows the
                // projected surface one logical pixel for each pixel of the pointer.
                const h = Math.max(1, height)
                if (a.kind === "orbit") {
                    const gain = 180 / (h * Cam.DEGREES_PER_PIXEL)
                    applied(Cam.orbit(pose, a.dx * gain, a.dy * gain, orbitPoint, orbitMode))
                } else if (a.kind === "pan") {
                    applied(Cam.pan(pose, a.dx, a.dy, width, h, depthPoint, scene.nearest))
                } else applied(scene.zoomed(-a.dy * 12 / h, pose.target))
            } else if (a.phase === "end") {
                orbiting = false
                depthPoint = null
            } else if (a.kind === "fit") fitAll()
            else if (a.kind === "recentre") scene.requested(Cam.recentre(pose, pivotAt(pressedHit)), true)
            else clicked(a)
        }
    }
    function scroll(event) {
        flight.stop()
        const route = Nav.wheelAction([event.angleDelta.x, event.angleDelta.y],
            [event.pixelDelta.x, event.pixelDelta.y], event.phase !== Qt.NoScrollPhase,
            false, !!(event.modifiers & Qt.ControlModifier), touchpad || event.device?.type === PointerDevice.TouchPad)
        event.accepted = true
        hintAt = Qt.point(event.x, event.y)
        if (!route[1] && !route[2]) return
        interacted()
        if (route[0] === "pan") {
            if (!depthPoint) depthPoint = scene.focusPoint()
            applied(Cam.pan(pose, route[1], route[2], width, height, depthPoint, scene.nearest))
            panRest.restart()
        } else {
            stop()
            const hit = pick(event.x, event.y)
            applied(scene.zoomed(route[2], surface(hit) || scene.focusPoint()))
        }
    }
    PinchHandler {
        target: null
        acceptedDevices: PointerDevice.TouchPad | PointerDevice.TouchScreen
        rotationAxis.enabled: false
        xAxis.enabled: false
        yAxis.enabled: false
        onActiveChanged: root.stop()
        onScaleChanged: delta => {
            if (!(delta > 0)) return
            root.interacted()
            const p = centroid.position
            const point = Cam.zoomPoint(root.pose, p.x, p.y, root.width, root.height, null)
            const focus = root.scene.focusPoint()
            const anchor = Cam.norm(Cam.sub(point, focus)) <= root.scene.radius ? point : focus
            root.applied(root.scene.zoomed(Math.log(delta)/Math.log(1/Cam.ZOOM_STEP), anchor))
        }
    }
    function key(event) {
        if (event.key === Qt.Key_Escape && scene.previousView) scene.returnView()
        else if (event.modifiers & (Qt.AltModifier | Qt.MetaModifier)) return false
        else if (event.key === Qt.Key_Plus || event.key === Qt.Key_Equal) command("zoom_in")
        else if (event.key === Qt.Key_Minus) command("zoom_out")
        else if (event.modifiers & Qt.ControlModifier) return false
        else if (event.key === Qt.Key_Space) {
            if (!event.isAutoRepeat) { spaceHeld = true; depthPoint = null }
        } else if (event.key === Qt.Key_F) command("fit")
        else if (event.key === Qt.Key_Home) scene.home()
        else return false
        event.accepted = true
        return true
    }
    function keyUp(event) {
        if (event.key === Qt.Key_Space && !event.isAutoRepeat) { reset(); event.accepted = true }
    }
}
