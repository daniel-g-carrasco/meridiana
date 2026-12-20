import QtQuick
import QtQuick.Shapes
import Meridiana.Controls as M
import Meridiana.Plan
import "../View3D/GizmoMath.js" as Gizmo
import Meridiana.Theme

// The real plan in the window's slot, with the little the Workbench asks of what stands there.
Item {
    id: host
    property string tool: "select"
    property alias zoom: plan.zoom
    property string statusText: plan.statusText
    property string cursorText: plan.cursorText
    property string measureText: plan.backend.measureText
    property string viewMode: "both"        // bound by Workbench.qml (R23 F6: plan_part wrote the plan's from Python)
    readonly property Item view: plan       // the plan itself, for the tools that read its camera (gesture_trace.py)
    function fit() { plan.fit() }
    function northUp() { plan.bearing=0 }
    onToolChanged: if (planBackend.tool !== tool) planBackend.setTool(tool === "rectangle" ? "building" : tool)
    Connections { target: planBackend; function onStateChanged() { host.tool = planBackend.tool } }
    // the sun map of the window (backend/plan_map.py), where the window has one
    readonly property var sunMapBridge: typeof sunMap !== "undefined" ? sunMap : null
    Plan { id: plan; anchors.fill: parent; backend: planBackend; viewMode: host.viewMode; sun: host.sunMapBridge }
    // A height change stays at the same east/north position. An object follows
    // the current drag, without waiting for the throttled solid rebuild.
    Shape {
        id: preview
        objectName: "sceneMovePreview"
        parent: plan
        readonly property var scene: host.Window.window ? host.Window.window.sceneItem : null
        readonly property var drag: host.visible && scene && scene.visible ? scene.gizmoDrag : null
        readonly property var corner: host.visible && scene && scene.visible && scene.vertexIndex >= 0
                                      && scene.vertexMoved ? scene.vertexOrigin : null
        visible: !!drag || !!corner
        z: Theme.stack.MARK
        preferredRendererType: Shape.CurveRenderer
        readonly property var paths: drag ? drag.rings.filter(r => r.length).map(r =>
            r.concat([r[0]]).map(p => projected(p))) : []
        function projected(p) {
            if (drag.handle !== "rz") return plan.screen(p[0], p[1])
            const x = drag.centre[0], y = -drag.centre[2]
            const q = Gizmo.quarter(p[0]-x, p[1]-y, drag.normal)
            const a = delta[2] * Math.PI / 180
            return plan.screen(x + (p[0]-x)*Math.cos(a) + q[0]*Math.sin(a),
                               y + (p[1]-y)*Math.cos(a) + q[1]*Math.sin(a))
        }
        readonly property point pivot: drag ? plan.screen(drag.centre[0], -drag.centre[2])
                                           : corner ? plan.screen(corner[0], -corner[2]) : Qt.point(0,0)
        readonly property var delta: drag ? scene.gizmoValue : [0,0,0]
        readonly property point offset: drag ? displacement() : Qt.point(0,0)
        function displacement() {
            const p = plan.screen(delta[0], delta[1])
            return Qt.point(p.x-plan.panX, p.y-plan.panY)
        }
        x: offset.x
        y: offset.y
        M.ViewPath {
            surface: preview; dashed: true; halo: true
            PathMultiline { paths: preview.paths }
        }
        M.ViewPath {
            surface: preview; dashed: true; strokeColor: planBackend.planColors.sel
            PathMultiline { paths: preview.paths }
        }
        M.ViewPath {
            surface: preview; dashed: true; strokeColor: planBackend.planColors.sel
            PathAngleArc {
                centerX: preview.pivot.x; centerY: preview.pivot.y
                radiusX: preview.corner ? Theme.annotation.HIT_POINT : 0
                radiusY: radiusX; startAngle: 0; sweepAngle: 360
            }
        }
    }
    // R23 F6 (docs/studio/39): the side of the selection highlighted on the plan, made here (properties_part made it
    // from Python and kept it); the inspectors' request to frame bounds answered here. R616: a mark of the drawing,
    // under the bars over the plan (it had their z and, made after them, passed over all of them)
    Loader {
        parent: plan; anchors.fill: parent; z: Theme.stack.MARK
        Component.onCompleted: if (typeof inspectors !== "undefined" && inspectors) setSource("../Properties/SideHighlight.qml", {view: plan, backend: inspectors})
    }
    Connections {
        target: typeof inspectors !== "undefined" ? inspectors : null
        function onFitBoundsRequested(bounds) { plan.fitBounds(bounds) }
    }
}
