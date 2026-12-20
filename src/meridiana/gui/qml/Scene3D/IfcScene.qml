pragma ComponentBehavior: Bound
import QtQuick
import QtQuick3D
import "CameraMath.js" as Cam

View3D {
    id: root
    required property var inspector
    required property var pieces
    required property SectionBox sectionBox
    required property color accent
    required property var centre
    required property real radius
    property var pose: Cam.create()
    property var savedHome: null
    property var previousView: null
    property var selectedBounds: inspector.selectionBounds || ({})
    property var visibleBounds: ({})
    readonly property real focusRadius: selectedBounds.radius || visibleBounds.radius || radius
    readonly property real nearest: Math.max(1e-6, Math.min(0.5, focusRadius * 0.0002))
    readonly property real reach: Math.max(Cam.CLIP, Cam.norm(Cam.sub(pose.position, centre)) + 2 * radius)
    function focusPoint() {
        if (sectionBox.active && sectionBox.changed) return sectionBox.centre()
        return selectedBounds.centre || visibleBounds.centre || centre
    }
    function lookAtSection() {
        if (!sectionBox.active || sectionBox.gesture || sectionBox.turn) return
        sectionBox.cancelTool()
        if (!previousView) previousView = Cam.copy(pose)
        requested(sectionBox.faceView(pose, aspect), true)
    }
    function returnView() {
        if (!previousView) return
        const saved = previousView
        previousView = null
        requested(saved, true)
    }
    Connections {
        target: root.sectionBox
        function onActiveChanged() { if (!root.sectionBox.active) root.returnView() }
        function onInitialChanged() { root.previousView = null }
    }
    property bool fitDepth: true
    property vector3d sunDirection: Qt.vector3d(0, 1, 0)
    property bool solar: false
    property real shadowFloor: 0
    property real shadeLevel: 1
    property real sunLevel: 0
    readonly property bool sectionDepthPriority: sectionBox.active && !pose.ortho
    readonly property real aspect: Math.max(1, width) / Math.max(1, height)
    readonly property var depth: {
        if (pose.ortho) return [-reach, reach]
        const d = Math.max(0, Cam.dot(Cam.sub(centre, pose.position), Cam.forward(pose)))
        return sectionBox.depthRange(pose.position, Cam.forward(pose),
            fitDepth ? Math.max(radius * 0.0001, d - radius * 1.5) : 0.3,
            fitDepth ? d + radius * 2 : Cam.CLIP)
    }
    readonly property alias cameraPosition: perspective.position
    readonly property alias cameraRotation: perspective.rotation
    readonly property alias magnification: parallel.horizontalMagnification
    // Camera motion is temporary. Keep the exact buffers resident for the settling frame.
    readonly property bool moving: settle.active
    Timer {
        id: settle
        interval: 180
        // restart() briefly clears running. Keep the exact meshes hidden throughout a gesture.
        property bool active: false
        function extend() {
            active = true
            restart()
        }
        function finish() {
            stop()
            active = false
        }
        onTriggered: finish()
    }
    onPoseChanged: settle.extend()
    camera: pose.ortho ? parallel : perspective
    PerspectiveCamera {
        id: perspective
        frustumCullingEnabled: !root.solar
        position: Qt.vector3d(...root.pose.position)
        rotation: Qt.quaternion(...root.pose.rotation)
        fieldOfView: root.pose.fov
        clipNear: root.depth[0]
        clipFar: root.depth[1]
    }
    OrthographicCamera {
        id: parallel
        frustumCullingEnabled: !root.solar
        position: perspective.position
        rotation: perspective.rotation
        horizontalMagnification: root.height / (2 * Cam.halfHeight(root.pose))
        verticalMagnification: horizontalMagnification
        clipNear: -root.reach
        clipFar: root.reach
    }

    // Hosts may animate changes, or use them immediately.
    signal requested(var state, bool animate)
    function frameScene(animate = true) {
        const bounds = visibleBounds
        requested(Cam.fit(pose, bounds.centre || centre, bounds.radius || radius, aspect), animate)
        if (!animate) settle.finish()
    }
    // A JSON boundary keeps native vectors and QObject handles out of view documents.
    function captureView(): string {
        if (!sectionBox.available || sectionBox.gesture || sectionBox.turn) return ""
        return JSON.stringify({camera: Cam.copy(pose),
            section: Object.assign(sectionBox.snapshot(), {active: sectionBox.active})})
    }
    function restoreView(text: string) {
        const state = JSON.parse(text)
        sectionBox.cancelTool()
        sectionBox.past = []
        sectionBox.future = []
        sectionBox.restore(state.section)
        sectionBox.active = state.section.active
        sectionBox.opened = sectionBox.active
        requested(state.camera, false)
    }
    function navigateView(command: string, args: string): bool {
        if (sectionBox.gesture || sectionBox.turn || sectionBox.tool) return false
        const options = JSON.parse(args)
        switch (command) {
        case "fit_scene": frameScene(false); break
        case "set_projection": projectParallel(options.orthographic); break
        case "orient_view": orientView(options.bearing, options.elevation); break
        case "set_section":
            if (!sectionBox.available) return false
            if (sectionBox.active !== options.active) sectionBox.command("section_toggle")
            break
        case "reset_section": sectionBox.command("section_reset"); break
        case "rotate_section":
            if (!sectionBox.active) return false
            sectionBox.selectAxis("XYZ".indexOf(options.axis))
            sectionBox.applyAngle(options.degrees)
            break
        case "align_section": {
            if (!sectionBox.active || width <= 0 || height <= 0) return false
            const hit = hitAt(options.x * width, options.y * height, null, true)
            if (!hit) return false
            const before = sectionBox.frame
            sectionBox.edgeMode = false
            sectionBox.placeFace = true
            sectionBox.inverted = false
            sectionBox.side = -1
            sectionBox.alignSection(hit)
            return before !== sectionBox.frame
        }
        default: return false
        }
        return true
    }
    function saveHome() { savedHome = Cam.copy(pose) }
    function home() { requested(savedHome ? Cam.copy(savedHome) : Cam.view(pose, "home", centre, radius, aspect), true) }
    function orientView(b, e) { requested(Cam.orient(pose, b, e), true) }
    function projectParallel(enabled) { requested(Object.assign(Cam.copy(pose), {ortho: enabled}), false) }
    function frameSelection() {
        if (selectedBounds.centre && sectionBox.includes(selectedBounds.centre))
            requested(Cam.fit(pose, selectedBounds.centre, selectedBounds.radius, aspect), true)
        else frameScene()
    }
    function zoomed(steps, point) {
        // Limit the accumulated distance, not the number of input packets.
        const depth = Math.max(nearest, Cam.dot(Cam.sub(pose.target, pose.position), Cam.forward(pose)))
        const maxDepth = Math.max(radius * 100, 4 * radius / aspect, depth)
        const scale = Cam.clamp(Math.pow(Cam.ZOOM_STEP, steps), nearest / depth, maxDepth / depth)
        return Cam.zoom(pose, Math.log(scale) / Math.log(Cam.ZOOM_STEP), point, 0)
    }
    function zoomBy(steps) { requested(zoomed(steps * Math.log(1.2)/Math.log(1/Cam.ZOOM_STEP), pose.target), false) }
    function rayAt(x, y) { return Cam.ray(pose, x, y, width, height) }
    function project(point) { return Cam.project(pose, point, width, height) }
    function interval(ray, other) {
        const facing = Cam.dot(ray[1], Cam.forward(pose))
        if (facing <= 0) return null
        const near = camera.clipNear / facing
        let far = camera.clipFar / facing
        if (other) far = Math.min(far, Cam.dot(Cam.sub(other.point, ray[0]), ray[1]) + 0.00001)
        return sectionBox.active ? sectionBox.interval(ray, near, far) : [near, far]
    }
    function hitAt(x, y, other = null, face = false) {
        const ray = rayAt(x, y), span = interval(ray, other)
        if (!span || span[0] > span[1]) return other
        const object = face ? inspector.castFace(ray[0], ray[1], span[0], span[1])
                            : inspector.cast(ray[0], ray[1], span[0], span[1])
        return object.name ? object : other
    }
    function selectHit(hit) { inspector.selectHit(hit || {}) }

    Model {
        readonly property var point: root.inspector.selection.scenePoint
        visible: !!point && root.sectionBox.includes(point)
        source: "#Sphere"
        position: point ? Qt.vector3d(point[0], point[1], point[2]) : Qt.vector3d(0, 0, 0)
        readonly property real unit: point ? Cam.pixelSize(root.pose, point, root.height) * 0.09 : 0
        scale: Qt.vector3d(unit, unit, unit)
        castsShadows: false; receivesShadows: false; pickable: false
        materials: DefaultMaterial { lighting: DefaultMaterial.NoLighting; diffuseColor: root.accent }
    }
    // Instanced models may span many copies. Test their joint bounding sphere, including the
    // layer translation, before submitting the table. Off-camera solar casters must survive.
    // Each active delegate observes one snapshot, including the two sphere margins.
    readonly property var frustum: {
        const t = pose.ortho ? 0 : Math.tan(pose.fov * Math.PI / 360)
        return {position: pose.position, sight: Cam.forward(pose), side: Cam.right(pose),
                vertical: Cam.up(pose), aspect: aspect, slope: t,
                half: pose.ortho ? Cam.halfHeight(pose) : 0,
                near: camera.clipNear, far: camera.clipFar,
                marginY: Math.hypot(1, t), marginX: Math.hypot(1, t * aspect)}
    }
    function inView(sphere) {
        if (!sphere || solar) return true
        const f = frustum
        const v = Cam.sub(sphere.slice(0, 3), f.position)
        const z = Cam.dot(v, f.sight), r = sphere[3]
        if (z + r < f.near || z - r > f.far) return false
        const h = f.half + z * f.slope
        return Math.abs(Cam.dot(v, f.vertical)) <= h + r * f.marginY
            && Math.abs(Cam.dot(v, f.side)) <= h * f.aspect + r * f.marginX
    }
    // A single instance uses the same vertex path as a translated array.
    InstanceList { id: identity; instances: [InstanceListEntry {}] }
    Repeater3D {
        model: root.pieces
        delegate: Model {
            required property string pieceName
            required property var pieceGeometry
            required property var pieceColour
            required property bool pieceSelected
            readonly property var colour: pieceSelected ? [root.accent.r, root.accent.g, root.accent.b, 1] : pieceColour
            required property vector3d piecePosition
            required property real pieceTurn
            required property bool pieceShown
            required property var pieceCopies
            required property int pieceDetail
            required property var pieceSphere
            instancing: pieceCopies || identity
            objectName: pieceName
            geometry: pieceGeometry
            visible: pieceShown && (pieceDetail === 0 || (pieceDetail < 0) === root.moving) && root.inView(pieceSphere)
            position: piecePosition
            eulerRotation.y: pieceTurn
            pickable: false; castsShadows: !root.sectionBox.active; receivesShadows: true
            materials: IfcSurface {
                section: root.sectionBox
                lighting: root
                objectName: "ifcSurface"
                rgba: colour
                cullMode: pieceDetail < 0 || (root.sectionDepthPriority && opacity === 1)
                          ? Material.BackFaceCulling : Material.NoCulling
            }
            // Draw the rear faces with slightly lower depth priority.
            // Both passes use the original positions for the section test.
            Model {
                geometry: pieceGeometry
                instancing: pieceCopies || identity
                visible: pieceDetail >= 0 && root.sectionDepthPriority && colour[3] === 1
                pickable: false; castsShadows: false; receivesShadows: false
                materials: IfcSurface {
                    section: root.sectionBox
                    lighting: root
                    rgba: colour
                    cullMode: Material.FrontFaceCulling
                    rearSectionFace: true
                }
            }
        }
    }
}
