// Scene.qml's lighting, ground, mesh and module materials, directly in a Quick window.
import QtQuick
import QtQuick.Controls
import QtQuick3D
import Scene3D
import Meridiana.Theme
import Meridiana.Controls as M
import Meridiana.Measure
import "CameraMath.js" as Cam
import "CubeMath.js" as CubeMath
import "Navigation.js" as Nav
import "GizmoMath.js" as Gizmo

Control {
    id: root
    objectName: "viewport3d"
    required property var sceneBackend
    property bool ifcViewer: false
    property bool inspectIfc: ifcViewer
    readonly property var inspector: sceneBackend.ifcInspector
    onInspectIfcChanged: if (!inspectIfc && inspector) inspector.select("", -1, [])
    Connections {
        target: root.inspector
        function onOpened() { root.fitScene() }
    }
    readonly property alias sectionBox: section
    SectionBox { id: section }
    property string sectionTool: ""
    onSectionToolChanged: sectionHoverChanged()
    property var sectionTurn: null
    readonly property bool sectionDepthPriority: section.active && !cameraState.ortho
    component IfcSurface: CustomMaterial {
        required property var rgba
        readonly property bool clipActive: section.active
        readonly property vector3d clipLow: section.lower
        readonly property vector3d clipHigh: section.upper
        readonly property matrix4x4 clipTransform: section.transform
        shadingMode: CustomMaterial.Shaded; cullMode: Material.NoCulling
        property bool rearSectionFace: false
        property color tint: Qt.rgba(rgba[0], rgba[1], rgba[2], 1)
        property real opacity: rgba[3]
        property vector3d toSun: sunLight.forward.times(-1)
        property bool sunShadows: sunLight.castsShadow && !section.active
        property real shadowFloor: 1 - sunLight.shadowFactor / 100
        property real shadeLevel: sceneBackend.sceneColors.light_shade
        property real sunLevel: sceneBackend.sceneColors.light_sun
        sourceBlend: opacity < 1 ? CustomMaterial.SrcAlpha : CustomMaterial.NoBlend
        destinationBlend: opacity < 1 ? CustomMaterial.OneMinusSrcAlpha : CustomMaterial.NoBlend
        vertexShader: "context.vert"; fragmentShader: "context.frag"
    }
    function syncSectionContent() {
        section.setContent(sceneBackend.sectionBounds || [])
    }
    function sectionAction(command) {
        cancelSectionTool()
        if (command === "section_reset") {
            section.reset()
        } else if (command === "section_toggle" && section.available) {
            if (!section.active && !section.opened) {
                const l = section.limits
                const size = Cam.sub(l.slice(3), l.slice(0, 3))
                const centre = Cam.add(l.slice(0, 3), Cam.scale(size, 0.5))
                go(Cam.fit(cameraState, centre, Cam.norm(size) / 2, width/Math.max(1,sceneHeight)), false)
                userMoved = true
            }
            section.toggle()
        }
    }
    Shortcut {
        sequence: "Ctrl+Shift+X"
        enabled: !root.commandsLinked && root.visible && section.available
        onActivated: root.sectionAction("section_toggle")
    }
    Shortcut {
        sequence: "Ctrl+Shift+Y"
        enabled: !root.commandsLinked && root.visible && section.changed
        onActivated: root.sectionAction("section_reset")
    }
    function sectionRay(x, y) { return Cam.ray(cameraState, x, y, width, sceneHeight) }
    function sectionGestureStarted() {
        forceActiveFocus()
        flight.stop()
        hoverRest.stop()
        measureRest.stop()
        placeMove.stop()
        measurePointer = null
        depthPoint = null
        sunMapPointer = ""
        moduleTipStale = true
    }
    function startSectionTool(tool) {
        const wasActive = sectionTool === tool
        cancelSectionTool()
        if (wasActive) return
        sectionGestureStarted()
        sectionTool = tool
    }
    function cancelSectionTool() {
        if (sectionTurn) {
            section.frame = sectionTurn.frame
            section.oriented = sectionTurn.oriented
            sectionTurn = null
        }
        sectionTool = ""
    }
    function turnSection(x, y) {
        const turn = sectionTurn
        const yaw = Cam.axisAngle(Cam.up(cameraState), (x - turn.x) * Cam.DEGREES_PER_PIXEL)
        const pitch = Cam.axisAngle(Cam.right(cameraState), (y - turn.y) * Cam.DEGREES_PER_PIXEL)
        const rotation = Cam.qmul(yaw, pitch)
        section.orient(turn.frame.axes.map(axis => Cam.rotate(rotation, axis)), turn.centre)
    }
    function alignSection(hit) {
        if (!hit.normal) return
        const axes = section.frame.axes
        const dots = axes.map(axis => Cam.dot(axis, hit.normal))
        const absolute = dots.map(Math.abs)
        const axis = absolute.indexOf(Math.max(...absolute))
        const side = dots[axis] < 0 ? -1 : 1
        const a = Cam.scale(axes[axis], side), b = hit.normal
        const cross = [a[1]*b[2] - a[2]*b[1], a[2]*b[0] - a[0]*b[2], a[0]*b[1] - a[1]*b[0]]
        const rotation = Cam.unit([1 + absolute[axis], ...cross])
        const centre = section.centre(), limits = section.limits
        const halfSize = (limits[axis + 3] - limits[axis]) / 2
        const shift = Cam.dot(Cam.sub(hit.point, centre), b) - halfSize
        section.orient(axes.map(axis => Cam.rotate(rotation, axis)), Cam.add(centre, Cam.scale(b, shift)))
        sectionTool = ""
    }
    property var sunMap: null
    readonly property bool sunMapShown: !!sunMap && sunMap.on
    // R776: how the strings' lines are drawn, from the style (view_colours: Strings3D, StringLines)
    readonly property var stringLook: sceneBackend.stringLook
    property string sunMapPointer: ""
    Connections {
        target: section
        function onActiveChanged() {
            if (!section.active) root.cancelSectionTool()
            root.sectionHoverChanged()
        }
        function onFrameChanged() { root.sectionHoverChanged() }
        function onLimitsChanged() { root.sectionHoverChanged() }
        function onGestureChanged() { root.sectionHoverChanged() }
    }
    function sectionHoverChanged() {
        sunMapPointer = ""
        moduleTipStale = true
        if (!section.gesture && !sectionTool && mouseArea && mouseArea.containsMouse && !mouseArea.pressed
                && (sunMapShown || (moduleTipEnabled && moduleTipSource)))
            hoverRest.restart()
    }
    // R616, R641: where a mark of the drawing laid over the scene from outside goes (the checks' marks, View3DHost), at
    // Theme.stack.MARK: over the view's input, which it takes where it lies (the hand, its tooltip, its click), under
    // the cube and the tools (Theme.stack.VIEW_BAR) that are siblings in it
    readonly property Item markLayer: mouseArea.parent
    property bool dark: Theme.dark
    property color panelColor: Theme.colors.card
    property color textColor: Theme.colors.text
    property color accentColor: Theme.colors.accent
    property bool reducedMotion: Theme.reducedMotion
    font.family: Theme.fontFamily
    font.pixelSize: Theme.text.body.size
    palette.window: panelColor
    palette.windowText: textColor
    palette.button: panelColor
    palette.buttonText: textColor
    palette.base: panelColor
    palette.text: textColor
    palette.highlight: accentColor
    property string navigationStyle: "autocad"
    property string orbitMode: "turntable"
    property string pivotMode: "cursor"
    property bool pivotHint: true
    // The edges (study 41, slice E; config edges_3d): "full" multisampled at the highest always, "moving" without
    // multisampling while the camera moves (orbit, pan, zoom, a flight) and full again once it has rested, "low"
    // without always. On the Dell at 4K the highest costs 25-28 ms of drawing a frame (docs/quick/stato/r24-3d.md).
    property string edgeQuality: "full"
    property bool moving: false
    readonly property bool edgesReduced: edgeQuality === "low" || (edgeQuality === "moving" && moving)
    onCameraStateChanged: {
        if (root.sunMapPointer) root.sunMapPointer = ""
        if (root.edgeQuality === "moving") { root.moving = true; movingRest.restart() }
        root.cameraResting = false; cameraRest.restart()
        root.moduleTipStale = true
    }
    // R603: the camera at rest, 180 ms after its last change. The sun's shadows keep their three cascades at rest only:
    // turning the view with a large IFC model (2.8 M triangles, 4K, Direct3D 11) that model's shadow pass with the
    // cascades cost the most of a frame (docs/quick/stato/r34-ombre3d.md, r35-ombre.md)
    property bool cameraResting: true
    onEdgeQualityChanged: { movingRest.stop(); root.moving = false }
    property bool touchpad: false
    property bool shadows: true
    property string viewMode: "shaded"
    property bool editVertices: false
    property bool moveMode: false
    // R554: the plan's tool «3D object» is on: a click places the object where the ray meets the scene or the ground
    property bool placing: false
    signal placeRequested(string how, var point, int bits, real mpp)
    // study 46: the plan's tool Measure is on. A click measures (backend/scene_measure.py); while the pointer moves
    // nothing is looked for, the span follows it on the screen; at rest the point under it is found, with its numbers
    property bool measuring: false
    property QtObject sceneMeasure: null
    readonly property QtObject measureBridge: sceneMeasure ? sceneMeasure.bridge : null
    readonly property int measureRevision: measureBridge ? measureBridge.revision : 0
    readonly property bool measureInHand: measuring && measureBridge ? measureBridge.inHand : false
    // measures made chosen with Select (a click on a pill): Delete, Ctrl+C and Esc are theirs
    readonly property bool measuresChosen: !measuring && measureBridge ? measureBridge.chosen > 0 : false
    function measureCopy(event) {
        return event.key === Qt.Key_C && (event.modifiers & Qt.ControlModifier) && !(event.modifiers & Qt.AltModifier)
    }
    property var measurePointer: null
    property int measureSeen: -1            // the bridge's revision when the pointer last moved
    property int measureMods: 0
    readonly property bool measureFollows: measuring && measurePointer !== null && measureSeen === measureRevision
    property int picks: 0                   // the view's picks, counted: the measuring tool's light work is tested on it
    property bool snaps: true
    property var gizmoData: JSON.parse(JSON.stringify(sceneBackend.gizmo))
    property var verticesData: JSON.parse(sceneBackend.verticesJson)
    property var hoverData: JSON.parse(sceneBackend.hoverDataJson)
    property QtObject moduleTipSource: null
    property bool moduleTipStale: true
    readonly property bool moduleTipEnabled: modulesVisible && !measuring && !placing && !editVertices
    onModuleTipEnabledChanged: {
        moduleTipStale = true
        if (moduleTipEnabled && moduleTipSource && mouseArea && mouseArea.containsMouse && !mouseArea.pressed)
            hoverRest.restart()
    }
    property var selectionCentre: JSON.parse(JSON.stringify(sceneBackend.selectionCentre))
    property var navStyles: JSON.parse(sceneBackend.navigationStylesJson)
    property var gizmoDrag: null
    property var gizmoValue: [0,0,0]
    property string gizmoHot: ""
    property string lastHandle: "x"
    property var heightDrag: null
    property var sweepStart: null
    property bool ctrlHeld: false
    property int hotCorner: -1
    property var sweepEnd: null
    property bool sweepRemove: false
    property bool showTools: true
    property bool showViewSelector: false
    signal viewRequested(string mode)
    property bool commandsLinked: false
    // the room the frame of the view leaves under it in the sun bar's ground (SunBar.roomBelow)
    property real roomBelow: 0
    signal commandRequested(string command)
    readonly property real sceneHeight: sceneCanvas.height
    readonly property real sunBarHeight: showTools && !ifcViewer ? sunBar.height : 0
    property bool modulesVisible: true
    property bool benchmark: false
    property var frameTimes: []
    property int renderedFrames: 0
    property var cameraState: Cam.create()
    property var nav: Nav.create(navStyles[navigationStyle])
    property var homeState: null
    property var orbitPoint: [0, 0, 0]
    property var depthPoint: null
    property var pressedHit: null
    property bool spaceHeld: false
    property bool orbiting: false
    property var hintPoint: null
    property int gestureFrames: 0
    property int vertexIndex: -1
    property string vertexCycle: ""
    property int lastVertexPick: -1
    property var vertexOrigin: null
    property real vertexStart: 0
    property real vertexDelta: 0
    property bool vertexMoved: false
    property var fieldAnchor: null
    property string fieldMode: "height"
    property bool fitted: false
    property bool userMoved: false
    property var animationFrom: null
    property var animationTo: null
    property real animationProgress: 0
    readonly property real bearing: Cam.bearing(cameraState)
    readonly property real elevation: Cam.elevation(cameraState)
    // R643: where the scene's North points on the screen, degrees clockwise from up, for the sign of North
    readonly property real screenNorth: CubeMath.screenNorth(bearing, elevation)
    readonly property var cameraPosition: Qt.vector3d(...cameraState.position)
    readonly property var cameraRotation: Qt.quaternion(...cameraState.rotation)
    // Let the frustum reject geometry beyond the cut before fragment shading.
    // Narrower perspective depth also distinguishes close surfaces in the IFC.
    readonly property var perspectiveDepth: cameraState.ortho ? [0.3, Cam.CLIP]
        : section.depthRange(cameraState.position, Cam.forward(cameraState), 0.3, Cam.CLIP)
    readonly property real magnification: sceneHeight / (2 * Cam.halfHeight(cameraState))
    readonly property real outlinePixel: {
        if (cameraState.ortho) return 2*Cam.halfHeight(cameraState)/Math.max(1,sceneHeight)
        let centre=JSON.parse(JSON.stringify(sceneBackend.selectionMiddle))
        let depth=Math.max(Cam.MIN_DISTANCE,Cam.dot(Cam.sub(centre,cameraState.position),Cam.forward(cameraState)))
        return 2*depth*Math.tan(Cam.radians(cameraState.fov)/2)/Math.max(1,sceneHeight)
    }
    // R730: metres of a pixel at a depth of one metre (perspective), or of a pixel (ortho): wire.vert multiplies by depth
    readonly property real wirePixel: cameraState.ortho ? 2*Cam.halfHeight(cameraState)/Math.max(1,sceneHeight)
                                                         : 2*Math.tan(Cam.radians(cameraState.fov)/2)/Math.max(1,sceneHeight)
    function ribbonPixel(edges) {
        if (cameraState.ortho) return 2*Cam.halfHeight(cameraState)/Math.max(1,sceneHeight)
        let centre=[0,0,0]
        for (let edge of edges) for (let point of edge) centre=Cam.add(centre,point)
        if (edges.length) centre=Cam.scale(centre,1/(edges.length*2))
        let depth=Math.max(Cam.MIN_DISTANCE,Cam.dot(Cam.sub(centre,cameraState.position),Cam.forward(cameraState)))
        return 2*depth*Math.tan(Cam.radians(cameraState.fov)/2)/Math.max(1,sceneHeight)
    }
    clip: true
    focus: true

    function go(state, animate) {
        flight.stop(); depthPoint = null
        if (!animate || reducedMotion) { cameraState = state; return }
        animationFrom = Cam.copy(cameraState); animationTo = state
        animationProgress = 0; flight.start()
    }
    function projectPoint(point) { return Cam.project(cameraState, point, width, root.sceneHeight) }
    // R554: the metres of a pixel at a point of the scene, for the reach of the plan's snaps
    function metresAt(point) {
        if (cameraState.ortho) return 2*Cam.halfHeight(cameraState)/Math.max(1,sceneHeight)
        let depth=Math.max(Cam.MIN_DISTANCE,Cam.dot(Cam.sub(point,cameraState.position),Cam.forward(cameraState)))
        return 2*depth*Math.tan(Cam.radians(cameraState.fov)/2)/Math.max(1,sceneHeight)
    }
    // R554: the point the tool «3D object» is given: on what the ray met at the press (a click) or under the pointer,
    // else on the ground; the plan's machine does the rest (backend/scene_part.SceneControls.viewPlace)
    function placeAt(how, x, y, mods) {
        let hit = how === "click" ? pressedHit : hitAt(x, y)
        let point = hit ? hit.point : section.active ? null : Cam.ground(cameraState, x, y, width, sceneHeight)
        if (!point || !section.includes(point)) return false
        placeRequested(how, point, bitsOf(mods), metresAt(point))
        return true
    }
    function bitsOf(mods) {
        return (mods.indexOf("ctrl") >= 0 ? 1 : 0) | (mods.indexOf("shift") >= 0 ? 2 : 0) | (mods.indexOf("alt") >= 0 ? 4 : 0)
    }
    // study 46: the measuring tool is given the pointer's ray and the metres of a pixel along it (fixed + spread *
    // distance), at a click or once the pointer has rested; the probe finds the point (backend/scene_measure.py)
    function measureAt(how, x, y, bits) {
        let ray = Cam.ray(cameraState, x, y, width, sceneHeight), tall = Math.max(1, sceneHeight)
        let fixed = cameraState.ortho ? 2*Cam.halfHeight(cameraState)/tall : 0
        let spread = cameraState.ortho ? 0 : 2*Math.tan(Cam.radians(cameraState.fov)/2)/tall
        if (section.active) {
            sceneMeasure.sectionAim(how === "click", ray[0], ray[1], fixed, spread, bits, section.oriented ? [...section.clipBounds, section.frame] : section.clipBounds)
            return
        }
        if (how === "click") sceneMeasure.click(ray[0], ray[1], fixed, spread, bits)
        else sceneMeasure.pointer(ray[0], ray[1], fixed, spread, bits)
    }
    function measureKey(event) {
        let name = MeasureKeys.name(event)
        return name !== "" && sceneMeasure.key(name, event.text, MeasureKeys.bits(event.modifiers))
    }
    function requestCommand(command) {
        if (commandsLinked) { commandRequested(command); return }
        if (command === "section_toggle" || command === "section_reset") { sectionAction(command); return }
        if (command === "fit") frameSelection()
        else if (command === "zoom_in") zoomBy(1)
        else if (command === "zoom_out") zoomBy(-1)
    }
    function frameSelection() {
        let bounds = sceneBackend.frameBounds()
        go(Cam.fit(cameraState, bounds.centre, bounds.radius, width/Math.max(1,sceneHeight)), true)
        userMoved = true
    }
    function fitScene() {
        go(Cam.fit(cameraState, sceneBackend.bounds.centre, sceneBackend.bounds.radius,
                   Math.max(1, width) / Math.max(1, sceneHeight)), fitted)
        fitted = true
        userMoved = false
    }
    function resizeFit() {
        if (!userMoved && width > 0 && sceneHeight > 0) {
            go(Cam.fit(cameraState, sceneBackend.bounds.centre, sceneBackend.bounds.radius, width/sceneHeight), false)
            fitted = true
        }
    }
    function zoomBy(steps) { flight.stop(); userMoved=true; cameraState=Cam.zoom(cameraState,steps*Math.log(1.2)/Math.log(1/Cam.ZOOM_STEP),cameraState.target) }
    function home() {
        go(homeState ? Cam.copy(homeState) : Cam.view(cameraState, "home", sceneBackend.bounds.centre,
           sceneBackend.bounds.radius, Math.max(1, width) / Math.max(1, sceneHeight)), true)
    }
    function mods(flags) {
        let result = []
        if (flags & Qt.ControlModifier) result.push("ctrl")
        if (flags & Qt.ShiftModifier) result.push("shift")
        if (flags & Qt.AltModifier) result.push("alt")
        if (spaceHeld) result.push("space")
        return result
    }
    function button(flag) { return flag === Qt.LeftButton ? "left" : flag === Qt.RightButton ? "right" : "middle" }
    function hitAt(x, y) {
        picks++
        const other = sceneHitAt(x, y)
        return !inspectIfc || measuring || placing ? other : ifcHitAt(x, y, other)
    }
    function ifcHitAt(x, y, other, face) {
        const ray = sectionRay(x, y), facing = Cam.dot(ray[1], Cam.forward(cameraState))
        const near = (cameraState.ortho ? parallel.clipNear : perspective.clipNear) / facing
        let far = (cameraState.ortho ? parallel.clipFar : perspective.clipFar) / facing
        if (other) far = Math.min(far, Cam.dot(Cam.sub(other.point, ray[0]), ray[1]) + 0.00001)
        const span = section.active ? section.interval(ray, near, far) : [near, far]
        if (!span || span[0] > span[1]) return other
        const object = face ? inspector.castFace(ray[0], ray[1], span[0], span[1])
                            : inspector.cast(ray[0], ray[1], span[0], span[1])
        return object.name ? object : other
    }
    function sceneHitAt(x, y) {
        if (section.active) {
            const ray = sectionRay(x, y), direction = ray[1]
            const facing = Cam.dot(direction, Cam.forward(cameraState))
            const near = (cameraState.ortho ? parallel.clipNear : perspective.clipNear) / facing
            const far = (cameraState.ortho ? parallel.clipFar : perspective.clipFar) / facing
            const span = section.interval(ray, near, far)
            if (!span) return null
            // Qt returns only the first hit per object/instance. Starting inside the slab
            // lets the same mesh contribute a later triangle after its first one is cut.
            const origin = Cam.add(ray[0], Cam.scale(direction, span[0]))
            for (const r of view.rayPickAll(Qt.vector3d(...origin), Qt.vector3d(...direction))) {
                const p = [r.scenePosition.x, r.scenePosition.y, r.scenePosition.z]
                if (section.includes(p) && Cam.dot(Cam.sub(p, ray[0]), direction) <= span[1] + section.tolerance)
                    return {point: p, name: r.objectHit.objectName, index: r.instanceIndex}
            }
            return null
        }
        let r = view.pick(x, y)
        return r.objectHit ? {point: [r.scenePosition.x, r.scenePosition.y, r.scenePosition.z],
                             name: r.objectHit.objectName, index: r.instanceIndex} : null
    }
    function pivotAt(x, y, hit) {
        if (pivotMode === "centre") return cameraState.target.slice()
        if (pivotMode === "selection" && root.selectionCentre.length)
            return Cam.keepInView(cameraState, root.selectionCentre, width, root.sceneHeight)
        return Cam.pivot(cameraState, x, y, width, sceneHeight, hit ? hit.point : null)
    }
    function actions(list) {
        for (let a of list) {
            if (a.phase === "begin") {
                flight.stop()
                let start=nav.start || [a.x,a.y]
                orbitPoint = pivotAt(start[0], start[1], pressedHit)
                depthPoint = pressedHit ? pressedHit.point : Cam.zoomPoint(cameraState,start[0],start[1],width,root.sceneHeight,null)
                orbiting = a.kind === "orbit"
            } else if (a.phase === "move") {
                userMoved = true
                gestureFrames++
                if (a.kind === "orbit") cameraState = Cam.orbit(cameraState, a.dx, a.dy, orbitPoint, orbitMode)
                if (a.kind === "pan") cameraState = Cam.pan(cameraState, a.dx, a.dy, width, sceneHeight, depthPoint)
                if (a.kind === "zoom") cameraState = Cam.zoom(cameraState, -a.dy / 40,cameraState.target)
            } else if (a.phase === "end") { orbiting = false; depthPoint = null }
            else if (a.kind === "fit") fitScene()
            else if (a.kind === "recentre") {
                let point=pressedHit ? pressedHit.point : Cam.ground(cameraState,a.x,a.y,width,sceneHeight)
                if (point) go(Cam.recentre(cameraState,point),true)
            }
            else if (a.kind === "select" && measuring) measureAt("click", a.x, a.y, bitsOf(a.mods || []))
            else if (a.kind === "select" && placing) placeAt("click", a.x, a.y, a.mods || [])
            else if ((a.kind === "select" || a.kind === "menu") && inspectIfc) {
                inspector.selectHit(pressedHit || {})
            } else if (a.kind === "select") {
                if (root.measuresChosen) root.measureBridge.clearSelection()     // a click elsewhere lets them go
                let h = pressedHit
                sceneBackend.pick(h ? h.name : "", h ? h.index : -1,
                                  h ? h.point[0] : 0, h ? h.point[1] : 0, h ? h.point[2] : 0)
            } else if (a.kind === "menu") {
                let h = pressedHit
                sceneBackend.pick(h ? h.name : "", h ? h.index : -1,
                                  h ? h.point[0] : 0, h ? h.point[1] : 0, h ? h.point[2] : 0)
                viewMenu.actions = sceneBackend.contextActions
                viewMenu.popup(a.x, a.y)
            }
        }
    }
    function alongVertical(x, y, point) {
        let ray = Cam.ray(cameraState, x, y, width, root.sceneHeight), d = ray[1], o = ray[0]
        let denom = 1 - d[1]*d[1]
        if (denom < 1e-9) return null
        let v = Cam.sub(o, point)
        return (v[1] - d[1] * Cam.dot(v, d)) / denom
    }
    function vertexAt(x, y, cycle) {
        if (!editVertices || section.active) return -1
        let near=Gizmo.pickPoints(cameraState,x,y,width,root.sceneHeight,verticesData.map(v=>v.point),12)
                      .filter(i => section.includes(verticesData[i].point))
        if (!near.length) return -1
        let first=projectPoint(verticesData[near[0]].point)
        near=near.filter(i=>{let p=projectPoint(verticesData[i].point);return Math.hypot(p[0]-first[0],p[1]-first[1])<2})
        let signature=near.join(","), chosen=near[0]
        if (signature===vertexCycle && near.indexOf(lastVertexPick)>=0)
            chosen=near[(near.indexOf(lastVertexPick)+(cycle ? 1 : 0))%near.length]
        if (cycle) { vertexCycle=signature;lastVertexPick=chosen }
        return chosen
    }
    // R534: the corner's field opens beside the corner it was opened from (the one clicked, or the first chosen when
    // a key starts it): with more corners chosen its value is that corner's, and their centre is where the
    // manipulator stands, so a field there would always cover it.
    function openField(point, value, mode, select) {
        fieldMode = mode; fieldAnchor = point.slice()
        vertexField.visible = true; vertexField.edit(value, select)
        if (!select) vertexField.input.cursorPosition = vertexField.text.length
    }
    function closeField() { vertexField.visible = false; fieldAnchor = null }
    // Where the field stands: under and to the right of its corner, or in the first of the other three corners'
    // places that keeps it inside the view and off the manipulator and the other chosen corners; failing them all,
    // just under or over the manipulator. A corner gone out of the view leaves the field at the view's edge, with what
    // is written in it (closing it would lose what is being typed; Esc or a click closes it). Read again at every
    // change of the camera, in the same frame.
    function fieldPlace(w, h) {
        let W = width, H = sceneHeight, gap = Theme.space.S + 7
        let at = fieldAnchor ? projectPoint(fieldAnchor) : null
        if (!at) return [Math.max(0, (W-w)/2), Math.max(0, H-h-Theme.space.S)]
        let circles = []
        if (moveMode && gizmoData.on) {
            let c = projectPoint(gizmoData.centre)
            if (c) circles.push([c[0], c[1], Gizmo.PIXELS+Theme.space.XS])
        }
        for (let v of verticesData) {
            if (!v.selected) continue
            let p = projectPoint(v.point)
            if (p && Math.hypot(p[0]-at[0], p[1]-at[1]) > 1) circles.push([p[0], p[1], 7])
        }
        let hits = (x, y) => circles.filter(c => {
            let dx = c[0]-Math.max(x, Math.min(c[0], x+w)), dy = c[1]-Math.max(y, Math.min(c[1], y+h))
            return dx*dx+dy*dy < c[2]*c[2]
        }).length
        let inside = (x, y) => x >= 0 && y >= 0 && x+w <= W && y+h <= H
        let places = [[at[0]+gap, at[1]+gap], [at[0]+gap, at[1]-gap-h], [at[0]-gap-w, at[1]+gap], [at[0]-gap-w, at[1]-gap-h]]
        if (circles.length && circles[0][2] > 7) {
            let g = circles[0]
            places.push([at[0]-w/2, g[1]+g[2]+Theme.space.XS], [at[0]-w/2, g[1]-g[2]-Theme.space.XS-h])
        }
        let best = null, score = 1e9
        places.forEach((p, i) => {
            let s = hits(p[0], p[1])*100 + (inside(p[0], p[1]) ? 0 : 50) + i
            if (s < score) { score = s; best = p }
        })
        return [Math.max(0, Math.min(W-w, best[0])), Math.max(0, Math.min(H-h, best[1]))]
    }
    function cancel(escape) {
        previewTimer.stop(); vertexIndex = -1; vertexOrigin = null
        transformTimer.stop(); gizmoDrag=null; sweepStart=null; sweepEnd=null
        transformField.visible=false
        closeField()
        if (escape && placing) placeRequested("escape", [0, 0, 0], 0, 0)       // R554: Esc ends the tool, as on the plan
        else if (escape) { if (sceneBackend.escapeSelection(moveMode || editVertices)==="tool") { moveMode=false; editVertices=false } }
        else sceneBackend.cancelEdit()
        Nav.reset(nav); orbiting = false; spaceHeld = false
    }
    onNavigationStyleChanged: Nav.setStyle(nav, navStyles[navigationStyle] || navStyles.autocad)
    onAnimationProgressChanged: if (animationFrom && animationTo) cameraState = Cam.between(animationFrom, animationTo, animationProgress)
    NumberAnimation { id: flight; target: root; property: "animationProgress"; from: 0; to: 1; duration: Theme.motion.SLOW }
    FrameAnimation {
        running: root.benchmark
        onTriggered: {
            root.frameTimes.push(frameTime * 1000)
            root.renderedFrames++
            root.cameraState = Cam.orbit(root.cameraState, 0.5, 0, root.cameraState.target, "turntable")
        }
    }
    onWidthChanged: resizeFit()
    onSceneHeightChanged: resizeFit()
    Component.onCompleted: { syncSectionContent(); fitScene() }
    Connections {
        target: sceneBackend
        function onSceneChanged() { section.cancelDrag() }
        function onFrameChanged() {
            root.syncSectionContent()
            if (!root.userMoved) root.resizeFit()
        }
        function onSectionSceneClosed() { section.clear() }
        ignoreUnknownSignals: true
        function onSelectionChanged() {  }
    }

    Item {
        id: sceneCanvas
        anchors.fill: parent
        anchors.bottomMargin: root.sunBarHeight
    Rectangle {
        anchors.fill: parent
        gradient: Gradient {
            GradientStop { position: 0; color: sceneBackend.sceneColors.sky_top }
            GradientStop { position: 1; color: sceneBackend.sceneColors.sky_bottom }
        }
    }
    View3D {
        id: view
        objectName: "sceneView"
        anchors.fill: parent
        environment: SceneEnvironment {
            objectName: "sceneEnvironment"
            backgroundMode: SceneEnvironment.Transparent
            antialiasingMode: root.edgesReduced ? SceneEnvironment.NoAA : SceneEnvironment.MSAA
            antialiasingQuality: SceneEnvironment.High
            debugSettings: DebugSettings { wireframeEnabled: !section.active && root.viewMode === "wireframe" }
        }
        camera: root.cameraState.ortho ? parallel : perspective
        PerspectiveCamera {
            id: perspective
            position: root.cameraPosition; rotation: root.cameraRotation
            fieldOfView: root.cameraState.fov
            clipNear: root.perspectiveDepth[0]; clipFar: root.perspectiveDepth[1]
        }
        OrthographicCamera {
            id: parallel
            position: root.cameraPosition; rotation: root.cameraRotation
            horizontalMagnification: root.magnification; verticalMagnification: root.magnification
            clipNear: -20000; clipFar: 20000
        }
        DirectionalLight { eulerRotation: Qt.vector3d(-35, 0, 0); brightness: 0.25 }
        DirectionalLight { eulerRotation: Qt.vector3d(-35, 120, 0); brightness: 0.25 }
        DirectionalLight { eulerRotation: Qt.vector3d(-35, -120, 0); brightness: 0.25 }
        DirectionalLight {
            id: sunLight
            objectName: "sun"
            eulerRotation: Qt.vector3d(-Math.max(sceneBackend.sunData.elevation, 2), 180-sceneBackend.sunData.bearing, 0)
            brightness: sceneBackend.sunData.elevation > 0 ? 1.25 : 0
            castsShadow: root.shadows && sceneBackend.sunData.elevation > 0
            // Keep Qt's lighting variant when the section changes state: the scene models skip the shadow pass and the
            // light applies no shadow factor. R770 (Daniel 27/11/2026): the sun map leaves the light as it is; what the
            // map colours (SunMapSurfaces, the modules' solarModules) is unlit, so no shadow falls on it, and the
            // ground, the buildings and the IFC model keep theirs.
            shadowMapQuality: Light.ShadowMapQualityVeryHigh
            shadowMapFar: Math.max(100, sceneBackend.bounds.radius * 6)
            // R603: while the camera moves one map for the whole view instead of three cascades (the IFC model casts and
            // receives at rest and in motion; docs/quick/stato/r35-ombre.md), at rest the cascades again
            // R745: the shadow's constants are the scene's (app/interface/view_colours.py D3)
            shadowFactor: section.active ? 0 : sceneBackend.sceneColors.shadow_factor
            shadowBias: sceneBackend.sceneColors.shadow_bias
            // IFC terrain casts and receives shadows. Half-float depth and off-centre PCF samples
            // can shade the terrain itself. Use more precision and a tighter filter at the same bias.
            use32BitShadowmap: sceneBackend.hasIfcContext
            csmNumSplits: root.cameraResting ? 2 : 0
            pcfFactor: sceneBackend.sceneColors.shadow_pcf * (sceneBackend.hasIfcContext ? 0.5 : 1)
            softShadowQuality: Light.PCF8
        }
        Model {
            id: lawnModel
            visible: !root.ifcViewer
            objectName: "ground"
            // R602: opened on an imported model's basements, on its terrain on the site (scene_lawn), in the scene's axes
            readonly property bool opened: !!sceneBackend.lawnGeometry
            source: opened ? "" : "#Rectangle"
            geometry: sceneBackend.lawnGeometry
            eulerRotation.x: opened ? 0 : -90
            // ui/qml/Scene.qml: under the scene (R66), as wide as the scene and its margin, so the sky shows.
            position: opened ? Qt.vector3d(0, 0, 0) : Qt.vector3d(sceneBackend.bounds.centre[0], 0, sceneBackend.bounds.centre[2])
            scale: opened ? Qt.vector3d(1, 1, 1) : Qt.vector3d(sceneBackend.bounds.groundHalf/50, sceneBackend.bounds.groundHalf/50, 1)
            castsShadows: false
            receivesShadows: true
            // R602: the walls of a dig on the site keep the order of the model's faces: both sides drawn
            pickable: visible && (section.active || root.inspectIfc)
            materials: SectionMaterial {
                section: root.sectionBox
                tint: sceneBackend.sceneColors.ground
                rough: 1
                cullMode: lawnModel.opened ? Material.NoCulling : Material.BackFaceCulling
            }
        }
        Model {
            objectName: "buildings"
            pickable: true; castsShadows: !section.active; receivesShadows: true
            geometry: sceneBackend.buildingGeometry
            materials: SectionMaterial {
                section: root.sectionBox
                vertexColours: true
                alpha: root.viewMode === "xray" ? 0.35 : 1
            }
        }
        // r21-ifc-vista: the bodies of an IFC import whose true geometry is shown: unseen, no shadow (they made grey
        // ghosts and shades over the model), still what is picked; the selection's outline shows the body chosen
        Model {
            objectName: "buildingsFaint"
            pickable: !root.inspectIfc && root.sectionTool !== "align"; castsShadows: false; receivesShadows: false
            geometry: sceneBackend.ghostGeometry
            materials: SectionMaterial {
                section: root.sectionBox
                vertexColours: true
                alpha: sceneBackend.ghostOpacity
            }
        }
        Model {
            readonly property var point: root.inspector.selection.scenePoint
            visible: !!point && section.includes(point)
            source: "#Sphere"
            position: point ? Qt.vector3d(point[0], point[1], point[2]) : Qt.vector3d(0, 0, 0)
            readonly property real unit: point ? Cam.pixelSize(root.cameraState, point, root.sceneHeight) * 0.09 : 0
            scale: Qt.vector3d(unit, unit, unit)
            castsShadows: false; receivesShadows: false; pickable: false
            materials: DefaultMaterial { lighting: DefaultMaterial.NoLighting; diffuseColor: root.accentColor }
        }
        // the true geometry of that import, as context: not picked; it casts the sun's shadow (R603: the bodies above
        // cast none, so nothing of the model did) and receives it, at rest and in motion: context.frag keeps the CAD look
        // of the file's colours and takes a face in the shadow down to the token d3 light_shade. R575 D3:
        // one Model per piece while the same model is shown (backend/scene_slots.py, ContextSlots): made again at
        // every change, its meshes left the scene with them and came back empty
        Repeater3D {
            model: sceneBackend.contextSlots
            delegate: Model {
                required property string pieceName
                required property var pieceGeometry
                required property var pieceColour
                required property vector3d piecePosition
                required property real pieceTurn
                required property bool pieceShown
                objectName: pieceName
                geometry: pieceGeometry
                visible: pieceShown
                position: piecePosition
                eulerRotation.y: pieceTurn
                pickable: false; castsShadows: !section.active; receivesShadows: true
                materials: IfcSurface {
                    rgba: pieceColour
                    cullMode: root.sectionDepthPriority && opacity === 1
                              ? Material.BackFaceCulling : Material.NoCulling
                }
                // Draw the rear faces with slightly lower depth priority.
                // Both passes use the original positions for the section test.
                Model {
                    geometry: pieceGeometry
                    visible: root.sectionDepthPriority && pieceColour[3] === 1
                    pickable: false; castsShadows: false; receivesShadows: false
                    materials: IfcSurface {
                        rgba: pieceColour
                        cullMode: Material.FrontFaceCulling
                        rearSectionFace: true
                    }
                }
            }
        }
        Loader3D {
            active: !!root.sunMap && root.sunMap.tilesActive
            visible: root.sunMapShown
            asynchronous: true
            source: "SunMapSurfaces.qml"
            onLoaded: {
                item.section = section
                item.mapView = root.sunMap
            }
        }
        ViewRibbon {
            objectName: "outline"
            haloName: "outlineHalo"
            haloCull: Material.FrontFaceCulling
            geometry: sceneBackend.outlineGeometry
            // Empty RibbonGeometry has one degenerate triangle. Preparing its materials with the scene
            // keeps first-use shader compilation out of the next pointer gesture.
            visible: !section.active
            pixelSize: root.outlinePixel
            ink: sceneBackend.selectionColor
        }
        // R730 (look B, Daniel 22/11/2026): the strings' modules tinted (modulesSource), over them a thin path a darker
        // shade of the string's colour, the jumps dashed, a small + and - in the end modules; of a width in pixels
        // at each point's own depth (ViewWire), the same from every side and distance, unlit
        // R776 (Daniel 28/11/2026: «più visibili e carine, seguendo il nostro stile», then «non mi piace che abbiano
        // contorni neri, non troppo più spessi»): with the sun map on the lines in the string's own colour (lightened
        // they were lost on the map's light classes) and a little wider, the + and - as wide, no outline; with the
        // map off as R730 chose them
        ViewWire {
            objectName: "strings3d"
            geometry: sceneBackend.stringGeometry
            visible: !section.active && sceneBackend.stringsShown
            pixelPerW: root.wirePixel; ortho: root.cameraState.ortho
            pixelWidth: root.sunMapShown ? root.stringLook.width : Theme.annotation.STRING_PATH
            shade: root.sunMapShown ? 1 : root.stringLook.dark
        }
        ViewWire {
            objectName: "stringMarks3d"
            geometry: sceneBackend.stringMarkGeometry
            visible: !section.active && sceneBackend.stringsShown
            pixelPerW: root.wirePixel; ortho: root.cameraState.ortho
            pixelWidth: root.sunMapShown ? root.stringLook.width : Theme.annotation.STRING_SIGN
            metreWidth: Theme.annotation.STRING_SIGN_M
        }
        // the optimizers and the hover: the native stroke over its light halo
        ViewRibbon {
            objectName: "optimizers3d"
            geometry: sceneBackend.optimizerGeometry
            visible: !section.active && sceneBackend.stringsShown
            pixelSize: root.outlinePixel
            ink: Theme.colors.overlay.optimizer_3d
        }
        ViewRibbon {
            objectName: "hoverOutline"
            geometry: sceneBackend.hoverGeometry
            visible: !section.active && root.hoverData.edges.length > 0 && !root.orbiting
            pixelSize: root.ribbonPixel(root.hoverData.edges)
            ink: root.hoverData.color
        }
        Model {
            // In the scene, not over it: a corner behind a solid is covered as the lines are (R401).
            objectName: "vertexDots"
            geometry: sceneBackend.vertexGeometry
            visible: !section.active && root.editVertices && root.verticesData.length > 0
            castsShadows: false; receivesShadows: false; pickable: false
            materials: CustomMaterial {
                shadingMode: CustomMaterial.Unshaded; cullMode: Material.NoCulling
                property real pixelSize: root.outlinePixel
                property vector2d viewPixels: Qt.vector2d(view.width, view.height)
                vertexShader: "dots.vert"; fragmentShader: "dots.frag"
            }
        }
        Model {
            id: moduleModel
            objectName: "modules"
            source: "#Cube"
            readonly property bool mapped: root.sunMapShown && root.sunMap.moduleSource.toString() !== ""
            visible: root.modulesVisible && sceneBackend.moduleCount > 0
            pickable: true; castsShadows: !section.active; receivesShadows: true
            instancing: FileInstancing {
                objectName: "modulesTable"
                // R773 (Daniel 28/11/2026): with the sun map on, never the strings' tints on the modules (their
                // lines stay): the map's colours, or the modules' own while those are on their way
                source: moduleModel.mapped ? root.sunMap.moduleSource
                        : root.sunMapShown ? sceneBackend.plainModulesSource : sceneBackend.modulesSource
            }
            materials: [mapped ? solarModules : ordinaryModules]
            SectionMaterial {
                id: ordinaryModules
                section: root.sectionBox
                instanced: true
                metal: 0.2
                rough: 0.35
                cullMode: Material.BackFaceCulling
            }
            CustomMaterial {
                id: solarModules
                shadingMode: CustomMaterial.Shaded
                readonly property bool clipActive: section.active
                readonly property vector3d clipLow: section.lower
                readonly property vector3d clipHigh: section.upper
                readonly property matrix4x4 clipTransform: section.transform
                // R773: the plan's outline of the modules, its width and its levels of detail (SceneSunMap.outline)
                readonly property real pixelPerW: root.wirePixel
                readonly property color lineColour: Theme.colors.overlay.module_line
                readonly property real outlineWidth: root.sunMap ? root.sunMap.outline.width : 0
                readonly property real outlineFull: root.sunMap ? root.sunMap.outline.full : 1
                readonly property real outlineGone: root.sunMap ? root.sunMap.outline.gone : 0
                vertexShader: "sun_map_section_instance.vert"
                fragmentShader: "sun_map_section_instance.frag"
            }
        }
        Repeater3D {
            // R554: one Model per model of the catalogue for the whole session (backend/scene_slots.py): made again
            // at every change, the last one of a model took its shared mesh out of the scene and it came back empty
            model: sceneBackend.decorationSlots
            delegate: Model {
                required property string slotName
                required property var slotGeometry
                required property url slotSource
                required property int slotCount
                objectName: slotName
                geometry: slotGeometry
                visible: slotCount > 0
                instancing: FileInstancing { source: slotSource }
                pickable: true; castsShadows: !section.active; receivesShadows: true
                materials: SectionMaterial { section: root.sectionBox; instanced: true; vertexColours: true }
            }
        }
    }

    SceneCorners { anchors.fill: parent; z: Theme.stack.VIEW_FRAME }
    SceneHandles { anchors.fill: parent; viewport: root; visible: !section.active }
    MouseArea {
        id: mouseArea
        objectName: "sceneInput"
        anchors.fill: parent
        acceptedButtons: Qt.LeftButton | Qt.MiddleButton | Qt.RightButton
        hoverEnabled: true
        // the plan's rule (Controls/ToolCursor.js): the cross with Measure or an object to place in hand, at once
        cursorShape: M.ToolCursor.shape(root.measuring || root.placing, root.spaceHeld)
        onPressed: mouse => {
            hoverRest.stop()
            // R534: the corner's field stays, with what is written in it, while the middle button turns or moves the
            // view; any other press closes it, as a click away from the plan's side field does.
            let keepField = vertexField.visible && mouse.button === Qt.MiddleButton
            if (vertexField.visible && !keepField) root.closeField()
            if (!keepField) root.forceActiveFocus()
            flight.stop()
            // study 46, Daniel's choice 2 (as in AutoCAD): Shift + right button with Measure in hand opens the snaps'
            // menu for the point being placed; the view does not hear the press (its release is no click either)
            if (root.measuring && mouse.button === Qt.RightButton && (mouse.modifiers & Qt.ShiftModifier)) {
                snapMenu.popup(mouse.x, mouse.y); return
            }
            root.pressedHit = root.hitAt(mouse.x, mouse.y)
            let index = root.vertexAt(mouse.x, mouse.y,mouse.button===Qt.LeftButton)
            if (mouse.button === Qt.RightButton && index >= 0) {
                sceneBackend.beginVertex(index,false)
                root.vertexOrigin=root.verticesData[index].point.slice()
                vertexMenu.popup(mouse.x,mouse.y); return
            }
            if (mouse.button === Qt.LeftButton && index >= 0 && !root.spaceHeld) {
                root.userMoved = true
                root.vertexIndex = index; root.vertexOrigin = root.verticesData[index].point.slice()
                root.heightDrag=Gizmo.beginHeight(root.cameraState,mouse.x,mouse.y,width,height,root.vertexOrigin)
                root.vertexDelta = 0; root.vertexMoved = false
                // R529: Ctrl adds or takes away, Shift adds
                sceneBackend.beginVertex(index, !!(mouse.modifiers & Qt.ControlModifier), !!(mouse.modifiers & Qt.ShiftModifier))
                return
            }
            if (!section.active && root.moveMode && root.gizmoData.on && mouse.button===Qt.LeftButton && !root.spaceHeld) {
                let centre=root.gizmoData.centre
                let handle=Gizmo.pick(root.cameraState,mouse.x,mouse.y,width,root.sceneHeight,centre,Gizmo.length(root.cameraState,centre,height))
                if (handle) {
                    root.gizmoDrag=Gizmo.begin(handle,root.cameraState,mouse.x,mouse.y,width,root.sceneHeight,centre)
                    if (root.gizmoDrag) { root.userMoved=true; root.lastHandle=handle; root.gizmoValue=[0,0,0]; sceneBackend.beginTransform(); return }
                }
            }
            if (!section.active && root.editVertices && mouse.button===Qt.LeftButton && !root.spaceHeld && !(mouse.modifiers & Qt.ShiftModifier)) {
                root.sweepEnd=[mouse.x,mouse.y]; root.sweepStart=root.sweepEnd
                root.sweepRemove=!!(mouse.modifiers & Qt.ControlModifier); return   // R529: Ctrl takes away
            }
            root.actions(Nav.press(root.nav, root.button(mouse.button), root.mods(mouse.modifiers), mouse.x, mouse.y))
        }
        onPositionChanged: mouse => {
            root.ctrlHeld=!!(mouse.modifiers & Qt.ControlModifier)
            if (root.editVertices && !mouse.buttons) {
                const corner=root.vertexAt(mouse.x,mouse.y,false)
                root.hotCorner=corner
                sceneBackend.hoverVertex(corner)
            }
            if (root.sweepStart) { root.sweepEnd=[mouse.x,mouse.y]; return }
            if (root.gizmoDrag) {
                root.gizmoValue=Gizmo.update(root.gizmoDrag,root.cameraState,mouse.x,mouse.y,width,height,root.mods(mouse.modifiers),root.snaps)
                if (!transformTimer.running) transformTimer.start()
                return
            }
            if (root.vertexIndex >= 0) {
                if (root.heightDrag) {
                    root.vertexDelta=Gizmo.updateHeight(root.heightDrag,root.cameraState,mouse.x,mouse.y,width,height,root.mods(mouse.modifiers),root.snaps)
                    root.vertexMoved = root.vertexMoved || Math.abs(root.vertexDelta) > 0.001
                    if (!previewTimer.running) previewTimer.start()
                }
                return
            }
            if (!section.active && root.moveMode && root.gizmoData.on) root.gizmoHot=Gizmo.pick(root.cameraState,mouse.x,mouse.y,width,root.sceneHeight,
                    root.gizmoData.centre,Gizmo.length(root.cameraState,root.gizmoData.centre,root.sceneHeight))
            root.actions(Nav.move(root.nav, mouse.x, mouse.y, root.mods(mouse.modifiers)))
            if (!mouse.buttons && root.measuring) {
                // study 46: no pick, no Python at a step of the pointer: the span follows it on the screen
                root.measurePointer = Qt.point(mouse.x, mouse.y); root.measureSeen = root.measureRevision
                root.measureMods = mouse.modifiers; measureRest.restart()
            }
            else if (!mouse.buttons && root.placing) { if (!placeMove.running) placeMove.start() }
            else if (!mouse.buttons) hoverRest.restart()
            if (!mouse.buttons && !root.measuring && Nav.previewsOrbit(root.nav, root.mods(mouse.modifiers))) {
                root.hintPoint = root.pivotAt(mouse.x, mouse.y, root.hitAt(mouse.x, mouse.y)); 
            } else if (root.hintPoint) { root.hintPoint = null;  }
        }
        onReleased: mouse => {
            if (root.sweepStart) {
                let a=root.sweepStart,b=root.sweepEnd,indices=[]
                for (let i=0;i<root.verticesData.length;i++) {
                    let p=root.projectPoint(root.verticesData[i].point)
                    if (p && p[0]>=Math.min(a[0],b[0]) && p[0]<=Math.max(a[0],b[0]) && p[1]>=Math.min(a[1],b[1]) && p[1]<=Math.max(a[1],b[1])) indices.push(i)
                }
                sceneBackend.selectVertices(indices,root.sweepRemove,!root.sweepRemove)
                root.sweepStart=null;root.sweepEnd=null;return
            }
            if (root.gizmoDrag) {
                transformTimer.stop()
                sceneBackend.commitTransform(...root.gizmoValue,!!(mouse.modifiers & Qt.ControlModifier))
                root.gizmoDrag=null;return
            }
            if (root.vertexIndex >= 0) {
                previewTimer.stop()
                if (root.vertexMoved) sceneBackend.commitVertex(root.vertexDelta)
                else root.openField(root.vertexOrigin, root.vertexOrigin[1].toLocaleString(Qt.locale(), "f", 2), "height", true)
                root.vertexIndex = -1; return
            }
            root.actions(Nav.release(root.nav, root.button(mouse.button), root.mods(mouse.modifiers), mouse.x, mouse.y))
        }
        onCanceled: root.cancel()
        // the measuring tool's pointer stays: its last point is found at rest, as if it had stopped there
        onExited: {
            hoverRest.stop(); placeMove.stop(); sceneBackend.hover("",-1,0,0,0)
            root.hintPoint=null; root.gizmoHot=""; root.sunMapPointer=""
        }
        onDoubleClicked: mouse => {
            // study 46: the double click ends the measure; its second release is not one more click
            if (root.measuring && mouse.button === Qt.LeftButton) {
                root.nav.swallow = "left"; root.sceneMeasure.doubleClick(MeasureKeys.bits(mouse.modifiers)); return
            }
            if (root.placing && mouse.button === Qt.LeftButton) { root.placeAt("double", mouse.x, mouse.y, root.mods(mouse.modifiers)); return }
            root.actions(Nav.doubleClick(root.nav, root.button(mouse.button), root.mods(mouse.modifiers), mouse.x, mouse.y))
        }
        onWheel: wheel => {
            hoverRest.stop()
            flight.stop()
            root.userMoved = true
            let a = Nav.wheelAction([wheel.angleDelta.x,wheel.angleDelta.y], [wheel.pixelDelta.x,wheel.pixelDelta.y],
                                    wheel.phase !== Qt.NoScrollPhase, false, !!(wheel.modifiers & Qt.ControlModifier), root.touchpad)
            if (a[0] === "pan") {
                if (root.depthPoint === null) root.depthPoint = Cam.zoomPoint(root.cameraState,wheel.x,wheel.y,width,root.sceneHeight,null)
                root.cameraState = Cam.pan(root.cameraState,a[1],a[2],width,height,root.depthPoint)
                panRest.restart()
            } else {
                let hit = root.hitAt(wheel.x,wheel.y)
                root.cameraState = Cam.zoom(root.cameraState, a[2], Cam.zoomPoint(root.cameraState,wheel.x,wheel.y,width,root.sceneHeight,hit ? hit.point : null))
            }
            root.gestureFrames++; wheel.accepted = true
        }
    }
    // over the view's input, so that with Select a click on a measure's pill chooses it (study 46, 3.6, as in the
    // plan); everywhere else the clicks go through to the view, and with Measure in hand the pills take none
    SceneOverlay {
        id: overlay
        objectName: "selectionOverlay"
        anchors.fill: parent
        viewport: root
    }
    SectionHandles {
        anchors.fill: parent
        z: Theme.stack.MARK + 1
        section: root.sectionBox
        ink: root.accentColor
        fill: root.panelColor
        projector: p => root.projectPoint(p)
        rayAt: (x, y) => root.sectionRay(x, y)
        onDragStarted: root.sectionGestureStarted()
    }
    MouseArea {
        anchors.fill: parent
        z: Theme.stack.MARK + 2
        visible: section.active && root.sectionTool !== ""
        cursorShape: root.sectionTool === "align" ? Qt.CrossCursor : Qt.SizeAllCursor
        acceptedButtons: Qt.LeftButton
        hoverEnabled: true
        preventStealing: true
        onPressed: mouse => {
            root.sectionGestureStarted()
            if (root.sectionTool === "rotate") {
                root.sectionTurn = {x: mouse.x, y: mouse.y, frame: section.frame,
                                    oriented: section.oriented, centre: section.centre(), moved: false}
            }
        }
        onPositionChanged: mouse => {
            const turn = root.sectionTurn
            if (!turn || (!turn.moved && Math.hypot(mouse.x - turn.x, mouse.y - turn.y) < 3)) return
            turn.moved = true
            root.turnSection(mouse.x, mouse.y)
        }
        onReleased: {
            const turn = root.sectionTurn
            root.sectionTurn = null
            if (turn && turn.moved) root.sectionTool = ""
        }
        onClicked: mouse => {
            if (root.sectionTool !== "align") return
            const other = root.sceneHitAt(mouse.x, mouse.y)
            const hit = root.ifcHitAt(mouse.x, mouse.y, other, true)
            if (hit) root.alignSection(hit)
        }
        onWheel: wheel => { wheel.accepted = !!root.sectionTurn }
        onCanceled: root.cancelSectionTool()
    }
    Timer {
        id: hoverRest; interval: 80
        onTriggered: {
            if (section.gesture || root.sectionTool) return
            let h=root.hitAt(mouseArea.mouseX,mouseArea.mouseY)
            sceneBackend.hover(h ? h.name : "",h ? h.index : -1,h ? h.point[0] : 0,h ? h.point[1] : 0,h ? h.point[2] : 0)
            root.sunMapPointer = h && root.sunMapShown ? root.sunMap.valuesAt(h.name, h.index, ...h.point) : ""
            if (root.cameraResting) root.moduleTipStale = false
        }
    }
    // R554: the object of the tool follows the pointer, a few times a second at most
    Timer { id: placeMove; interval: 30; onTriggered: if (root.placing) root.placeAt("move", mouseArea.mouseX, mouseArea.mouseY, root.mods(root.ctrlHeld ? Qt.ControlModifier : 0)) }
    // study 46: the pointer has rested, the measuring tool finds the point under it
    SnapMenu { id: snapMenu; measure: root.measureBridge; onClosed: root.forceActiveFocus() }
    Timer { id: measureRest; interval: Theme.motion.REST
        onTriggered: if (root.measuring && root.measurePointer)
            root.measureAt("move", root.measurePointer.x, root.measurePointer.y, MeasureKeys.bits(root.measureMods)) }
    Timer { id: panRest; interval: 180; onTriggered: root.depthPoint = null }
    // the camera at rest this long: the edges full again (edgeQuality "moving")
    Timer { id: movingRest; interval: 180; onTriggered: root.moving = false }
    // the camera at rest this long: the sun's shadow cascades back (cameraResting, R603)
    Timer {
        id: cameraRest; interval: 180
        onTriggered: {
            root.cameraResting = true
            if (root.moduleTipStale && root.moduleTipSource && root.moduleTipEnabled && mouseArea.containsMouse && !mouseArea.pressed)
                hoverRest.restart()
        }
    }
    PinchHandler {
        target: null
        acceptedDevices: PointerDevice.TouchPad | PointerDevice.TouchScreen
        rotationAxis.enabled: false
        xAxis.enabled: false
        yAxis.enabled: false
        onActiveChanged: { flight.stop(); root.depthPoint=null }
        onScaleChanged: delta => {
            if (!(delta>0)) return
            root.userMoved = true
            root.cameraState=Cam.zoom(root.cameraState,Math.log(delta)/Math.log(1/Cam.ZOOM_STEP),
                Cam.zoomPoint(root.cameraState,centroid.position.x,centroid.position.y,root.width,root.sceneHeight,null))
            root.gestureFrames++
        }
    }
    Timer { id: previewTimer; interval: 50; onTriggered: if (root.vertexIndex >= 0) sceneBackend.previewVertex(root.vertexDelta) }
    Timer { id: transformTimer; interval: 50; onTriggered: if (root.gizmoDrag) sceneBackend.previewTransform(...root.gizmoValue) }
    M.ToolTip {
        objectName: "sceneModuleTip"
        parent: mouseArea
        readonly property var key: sceneBackend.hoveredModule
        readonly property int revision: root.moduleTipSource ? root.moduleTipSource.moduleTipsRevision : 0
        readonly property string moduleText: {
            const current = revision
            return root.moduleTipSource && key.length === 2 && root.moduleTipEnabled && root.cameraResting
                   && !root.orbiting && !root.moduleTipStale && !sceneBackend.drawing
                   ? root.moduleTipSource.moduleTip(key[0], key[1]) : ""
        }
        readonly property string mapText: root.sunMapShown && !root.editVertices ? root.sunMapPointer : ""
        text: moduleText && mapText ? moduleText + "\n" + mapText : moduleText || mapText
        visible: text !== "" && mouseArea.containsMouse && !mouseArea.pressed
        placed: true
        shownAt: Qt.point(mouseArea.mouseX, mouseArea.mouseY)
    }
    M.ToolTip { objectName: "vertexTip"; parent: mouseArea; text: sceneBackend.vertexHelp; pressed: mouseArea.pressed
        visible: root.editVertices && root.hotCorner>=0 && mouseArea.containsMouse }
    M.PointerSign {
        // R412: with Ctrl a click takes one more corner, or gives back one already taken (R535: the plan's sign).
        objectName: "vertexPlus"
        visible: root.editVertices && root.ctrlHeld && mouseArea.containsMouse
        pointer: Qt.point(Math.round(mouseArea.mouseX), Math.round(mouseArea.mouseY))
        colours: sceneBackend.overlayColors
        sign: root.hotCorner>=0 && root.hotCorner<root.verticesData.length && root.verticesData[root.hotCorner].selected ? "remove" : "add"
    }
    Rectangle {
        visible: root.sweepStart!==null
        x: root.sweepStart ? Math.min(root.sweepStart[0],root.sweepEnd[0]) : 0
        y: root.sweepStart ? Math.min(root.sweepStart[1],root.sweepEnd[1]) : 0
        width: root.sweepStart ? Math.abs(root.sweepStart[0]-root.sweepEnd[0]) : 0
        height: root.sweepStart ? Math.abs(root.sweepStart[1]-root.sweepEnd[1]) : 0
        color: Theme.colors.overlay.sweep_fill; border.color: root.sweepRemove ? Theme.colors.overlay.remove_3d : root.accentColor
    }
    M.TextField {
        id: transformField
        objectName: "transformValue"
        visible:false;width:110;height:32
        x: root.width/2;y:root.height/2
        onAccepted: { sceneBackend.transformTyped(root.lastHandle,text);visible=false;root.forceActiveFocus() }
        Keys.onEscapePressed: root.cancel(true)
    }
    M.OverlayField {
        // R534: the plan's field over a view, with what it is and its unit, held by the corner it was opened from
        id: vertexField
        objectName: "vertexHeight"
        visible: false
        colours: sceneBackend.overlayColors
        readonly property int chosen: root.verticesData.filter(v=>v.selected).length
        label: root.fieldMode==="shift" ? sceneBackend.vertexFieldText.shift
               : chosen>1 ? sceneBackend.vertexFieldText.heights.replace("{n}", chosen) : sceneBackend.vertexFieldText.height
        readonly property var place: root.fieldPlace(width, height)
        x: place[0]; y: place[1]
        onAccepted: { sceneBackend.vertexHeight(text); root.closeField(); root.forceActiveFocus() }
        onCanceled: { root.cancel(false); root.forceActiveFocus() }
    }
    M.Menu {
        id: vertexMenu
        M.MenuItem { text: qsTr("Height above the ground…"); onTriggered: root.openField(root.vertexOrigin, root.vertexOrigin[1].toLocaleString(Qt.locale(), "f", 2), "height", true) }
        M.MenuItem { text: qsTr("Raise or lower by…"); onTriggered: root.openField(root.vertexOrigin, "+", "shift", false) }
        M.MenuItem { text: qsTr("Make it pitched"); onTriggered: sceneBackend.vertexAction("pitched") }
        M.MenuItem { text: qsTr("Weld with…"); onTriggered: sceneBackend.vertexAction("weld") }
        M.MenuItem { text: qsTr("Part"); onTriggered: sceneBackend.vertexAction("detach") }
        M.MenuItem { text: qsTr("Back on one plane"); onTriggered: sceneBackend.vertexAction("unfold") }
        M.MenuItem { text: qsTr("Choose all the corners"); onTriggered: sceneBackend.vertexAction("all") }
    }
    M.Menu {
        id: viewMenu
        objectName: "sceneContextMenu"
        M.TextActions { id: objectCopy; readOnly: true; wholeText: sceneBackend.selectionName }
        onAboutToShow: objectCopy.begin()
        onClosed: objectCopy.end()
        M.MenuItem { text: textEditing.labels.name; enabled: objectCopy.allowed("copy"); onTriggered: objectCopy.execute("copy") }
        // The entries are asked when the menu opens, not at every selection: made at each selectionChanged they
        // cost 40-230 ms of items (06/11/2026, R465).
        property var actions: []
        Instantiator {
            model: viewMenu.actions
            // R564: the common entry, as the plan's: a rule, a title (the canopy's in the Plant) or a command
            delegate: M.MenuEntry {
                required property var modelData
                objectName: modelData.header ? "sceneActionTitle" : "sceneAction_" + modelData.key
                entry: modelData
                onTriggered: {
                    if (modelData.key === "rename") { renameField.text=sceneBackend.selectionName; renameDialog.open() }
                    else if (modelData.key === "frame") root.requestCommand("fit")
                    else sceneBackend.contextCommand(modelData.key, "")
                }
            }
            onObjectAdded: (index, object) => viewMenu.insertItem(index, object)
            onObjectRemoved: (index, object) => viewMenu.removeItem(object)
        }
    }
    M.Dialog {
        id: renameDialog
        objectName: "sceneRename"
        parent: root
        homeY: Math.max(0,(root.sceneHeight-height)/2)
        implicitWidth: M.ControlMetrics.dialogSize.sceneRename.width
        title: qsTr("Rename")
        acceptText: qsTr("OK"); rejectText: qsTr("Cancel")
        M.TextField { id: renameField; objectName: "sceneRenameField"; onAccepted: renameDialog.accept() }
        onOpened: { renameField.forceActiveFocus(); renameField.selectAll() }
        onAccepted: sceneBackend.contextCommand("rename",renameField.text)
    }
    ViewCube {
        id: cube
        z: Theme.stack.VIEW_BAR
        anchors.right: parent.right; anchors.top: parent.top; anchors.margins: Theme.space.S
        bearing: root.bearing; elevation: root.elevation; dark: root.dark
        orthographic: root.cameraState.ortho
        onOrientRequested: (b,e) => { root.userMoved=true; root.go(Cam.orient(root.cameraState,b,e),true) }
        onHomeRequested: root.home()
        onFitRequested: root.fitScene()
        onSetHomeRequested: root.homeState = Cam.copy(root.cameraState)
        onOrthographicRequested: enabled => { let s=Cam.copy(root.cameraState); s.ortho=enabled; root.cameraState=s }
    }
    // The North sign stays under the cube, below the tools if their strip reaches it. Its angle is the projection
    // of scene North (-z) onto the screen; a click turns the camera North at the same elevation.
    M.NorthSign {
        id: northSign
        objectName: "sceneNorth"
        z: Theme.stack.VIEW_BAR
        x: cube.x + (cube.width - width) / 2
        y: Math.max(cube.y + cube.height, sceneTools.visible && sceneTools.x + sceneTools.width > x
                    ? sceneTools.y + sceneTools.height : 0) + Theme.space.S
        north: root.screenNorth
        tooltipText: turned ? qsTr("North: the white tip. Click to look North") : qsTr("Looking North: the white tip")
        onClicked: if (turned) { root.userMoved=true; root.go(Cam.orient(root.cameraState,0,root.elevation),true) }
    }
    IfcProperties {
        anchors.left: parent.left; anchors.bottom: parent.bottom; anchors.margins: Theme.space.S
        width: Math.min(350, parent.width * 0.56); height: Math.min(290, parent.height * 0.52)
        inspector: root.inspector
        z: Theme.stack.VIEW_BAR
    }
    SceneToolbar {
        id: sceneTools
        z: Theme.stack.VIEW_BAR
        visible: root.showTools
        x: 8; y: x+width > cube.x ? cube.y+cube.height+8 : 8
        viewport: root
        showViews: root.showViewSelector
        orthographic: root.cameraState.ortho
        onHomeRequested: cube.homeRequested()
        onOrthographicRequested: enabled => cube.orthographicRequested(enabled)
        onFitRequested: cube.fitRequested()
        onSetHomeRequested: cube.setHomeRequested()
        onViewRequested: mode => root.viewRequested(mode)
    }
    M.ReadableText {
        z: Theme.stack.VIEW_BAR
        anchors.right: parent.right; anchors.bottom: parent.bottom; anchors.margins: Theme.space.L
        font: root.font
        text: sceneBackend.error; color: Theme.colors.danger; width: Math.min(420,root.width/2)
        wrapMode: Text.Wrap
    }
    }
    Keys.onShortcutOverride: event => {
        if (event.key === Qt.Key_Escape || (root.measureInHand && MeasureKeys.heldWhilePlaced(event))) event.accepted=true
        // measures chosen with Select: Delete and Ctrl+C are theirs, not the window's
        else if (root.measuresChosen && (event.key === Qt.Key_Delete || root.measureCopy(event))) event.accepted=true
    }
    Keys.onPressed: event => {
        if (event.key === Qt.Key_Escape && (section.gesture || root.sectionTool)) {
            section.cancelDrag()
            root.cancelSectionTool()
            event.accepted = true
            return
        }
        if (event.key === Qt.Key_Control) root.ctrlHeld=true
        // study 46: the measuring tool first; a key it does not take (the arrows at rest) stays the view's
        if (root.measuring && root.measureKey(event)) { event.accepted=true; return }
        // study 46, 3.6: measures chosen with Select take Delete, Ctrl+C and Esc (the bridge's chosenKey, as the plan)
        if (root.measuresChosen && root.measureBridge.chosenKey(event.key === Qt.Key_C ? "C" : MeasureKeys.name(event),
                                                                 MeasureKeys.bits(event.modifiers))) {
            event.accepted=true; return
        }
        if (event.key === Qt.Key_Space) { if (!event.isAutoRepeat) { root.spaceHeld=true; root.depthPoint=null }; event.accepted=true }
        else if (event.key === Qt.Key_Escape) { root.cancel(true); event.accepted=true }
        else if (root.placing && (event.key === Qt.Key_Return || event.key === Qt.Key_Enter)) { root.placeRequested("enter", [0, 0, 0], 0, 0); event.accepted=true }
        else if (event.key === Qt.Key_F) { root.requestCommand("fit"); event.accepted=true }
        else if (event.key === Qt.Key_Home) { root.home(); event.accepted=true }
        else if (event.key === Qt.Key_Plus || event.key === Qt.Key_Equal) { root.requestCommand("zoom_in"); event.accepted=true }
        else if (event.key === Qt.Key_Minus) { root.requestCommand("zoom_out"); event.accepted=true }
        else if (event.key === Qt.Key_Delete) { sceneBackend.contextCommand("delete",""); event.accepted=true }
        else if (event.key === Qt.Key_Z && event.modifiers & Qt.ControlModifier) { sceneBackend.undo(); event.accepted=true }
        else if (event.key === Qt.Key_Y && event.modifiers & Qt.ControlModifier) { sceneBackend.redo(); event.accepted=true }
        else if (event.key === Qt.Key_F3) { root.snaps=!root.snaps; event.accepted=true }
        else if (!section.active && root.editVertices && root.verticesData.some(v=>v.selected) && event.text && /^[0-9+.,-]$/.test(event.text)) {
            let index=root.verticesData.findIndex(v=>v.selected)
            sceneBackend.beginVertex(index,false);root.vertexOrigin=root.verticesData[index].point.slice()
            root.openField(root.vertexOrigin, event.text, "height", false);event.accepted=true
        }
        else if (!section.active && root.editVertices && root.verticesData.some(v=>v.selected) && (event.key===Qt.Key_Up || event.key===Qt.Key_Down)) {
            // R356: the arrows raise or lower the corners chosen together, one undo step each
            let step=event.modifiers&Qt.ControlModifier ? 0.01 : event.modifiers&Qt.ShiftModifier ? 1 : 0.1
            sceneBackend.beginVertex(root.verticesData.findIndex(v=>v.selected),false)
            sceneBackend.commitVertex(event.key===Qt.Key_Up ? step : -step);event.accepted=true
        }
        else if (!section.active && root.moveMode && [Qt.Key_Left,Qt.Key_Right,Qt.Key_Up,Qt.Key_Down].indexOf(event.key)>=0) {
            let step=event.modifiers&Qt.ControlModifier ? 0.01 : event.modifiers&Qt.ShiftModifier ? 1 : 0.1
            sceneBackend.nudge(event.key===Qt.Key_Left ? -step : event.key===Qt.Key_Right ? step : 0,
                               event.key===Qt.Key_Down ? -step : event.key===Qt.Key_Up ? step : 0);event.accepted=true
        } else if (!section.active && root.moveMode && event.text && /^[0-9+.,-]$/.test(event.text)) {
            transformField.text=event.text;transformField.visible=true;transformField.forceActiveFocus();event.accepted=true
        }
    }
    Keys.onReleased: event => {
        if (event.key === Qt.Key_Control) root.ctrlHeld=false
        if (event.key === Qt.Key_Shift && root.measuring && root.measureBridge) root.measureBridge.release("Shift")
        if (event.key === Qt.Key_Space && !event.isAutoRepeat) { root.spaceHeld=false; Nav.reset(root.nav); event.accepted=true }
    }
    onActiveFocusChanged: if (!activeFocus) { spaceHeld=false; Nav.reset(nav); section.cancelDrag(); cancelSectionTool() }
    SunBar {
        id: sunBar
        z: Theme.stack.VIEW_BAR
        anchors.left: parent.left; anchors.right: parent.right; anchors.bottom: parent.bottom
        height: implicitHeight; visible: root.showTools && !root.ifcViewer
        backend: root.sceneBackend
        surfaceColor: root.commandsLinked ? Theme.colors.panel : Theme.colors.window
        roomBelow: root.commandsLinked ? root.roomBelow : 0
    }
}
