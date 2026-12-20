import QtQuick
import Meridiana.Theme
import Meridiana.View3D
import Meridiana.Plan as Plan

// The real 3D view in the window's slot; the Loader around it gives it its size.
// R23 F6 (docs/studio/39-contratto-backend-qml.md): the scene controls (backend/scene_part.SceneControls) are bound
// here, their requests answered here; the backend never holds this view nor writes its properties.
Viewport {
    id: view
    sceneBackend: sceneBackendObject
    moduleTipSource: typeof planBackend !== "undefined" ? planBackend : null
    readonly property QtObject controls: typeof sceneControls !== "undefined" ? sceneControls : null
    readonly property var groundMaps: {
        const maps = sunMapActive && controls && controls.groundMap && moduleTipSource ? moduleTipSource.maps : null
        return maps && !maps.equalEarth && maps.sourceKey !== "none" ? maps : null
    }
    Plan.MapCredit {
        parent: view.markLayer
        objectName: "groundCredit"
        maps: view.groundMaps
    }
    property bool applyingControls: false
    commandsLinked: controls !== null
    // the 3D meets the bottom of the views' card (Daniel 14/12/2026, «bordo a bordo»): the card's hair line lies on
    // the bar's last row, so the bar keeps that much less above its controls and they stand as far from the 3D
    // drawing as from the line
    roomBelow: -Theme.line.HAIR
    navigationStyle: controls ? controls.navigationStyle : "autocad"
    orbitMode: controls ? controls.orbitMode : "turntable"
    pivotMode: controls ? controls.pivotMode : "cursor"
    pivotHint: controls ? controls.pivotHint : true
    edgeQuality: controls ? controls.edgeQuality : "full"
    showViewSelector: controls ? controls.viewSelector : false
    placing: controls ? controls.placing : false        // R554: the plan's tool «3D object», fed from the 3D view too
    measuring: controls ? controls.measuring : false    // study 46: the plan's tool Measure, in the 3D view too
    // R355: picking a roof corner must not switch the plan to Move.
    selectRoof: typeof planBackend !== "undefined" && !!planBackend && planBackend.phase === "modelling"
                && planBackend.tool === "select" && ["building", "pitch"].includes(planBackend.selectionState.kind)
    sceneMeasure: controls ? controls.measure : null
    // the plan's tool and snaps, applied at a change (the user writes them too: a binding would be broken)
    function applyControls() {
        if (!controls) return
        applyingControls = true
        moveMode = controls.moveMode
        editVertices = controls.moveMode
        snaps = controls.snaps
        applyingControls = false
    }
    Component.onCompleted: {
        applyControls()
        if (sunMap) sunMap.setActive(sunMapActive)
    }
    Connections {
        target: view.controls
        function onSectionRequested(command) {
            if (view.visible && view.onShow) view.sectionAction(command)
        }
        function onToolChanged() { view.applyControls() }
        function onFitRequested() { view.frameSelection() }
        function onZoomRequested(direction) { view.zoomBy(direction) }
    }
    Binding { target: view.controls; property: "viewFocused"; value: view.visible && view.activeFocus; when: view.controls !== null }
    // R598: the 3D on show (Workbench says whether its phase shows the views, `onShow`): a 3D not on show makes no
    // scene, no outline and no strings; what it left to make is made when it is shown again
    property bool onShow: true
    sunMap: typeof sunScene !== "undefined" ? sunScene : null
    readonly property bool sunMapActive: visible && onShow
    onSunMapActiveChanged: if (sunMap) sunMap.setActive(sunMapActive)
    Component.onDestruction: if (sunMap) sunMap.setActive(false)
    Binding { target: view.sceneBackend; property: "shown"; value: view.visible && view.onShow; when: !!view.sceneBackend }
    onCommandRequested: command => { if (controls) controls.viewButton(command) }
    onViewRequested: mode => { if (controls) controls.viewWanted(mode) }
    onPlaceRequested: (how, point, bits, mpp) => { if (controls) controls.viewPlace(how, point[0], point[1], point[2], bits, mpp) }
    onMoveModeChanged: if (controls && !applyingControls) controls.viewTool(moveMode || editVertices)
    onEditVerticesChanged: if (controls && !applyingControls) controls.viewTool(moveMode || editVertices)
    onSnapsChanged: if (controls && !applyingControls) controls.viewSnaps(snaps)
    // the checks' marks on the scene, made here (properties_part made them from Python and kept them). R616: at
    // Theme.stack.MARK, under the cube and the tools (on the view at z 5 they passed over them). R641: beside the view's
    // input and over it (in the scene's canvas, under it, they took no pointer: no hand, no tooltip, no click)
    Loader {
        parent: view.markLayer; z: Theme.stack.MARK
        visible: !view.sectionBox.active
        Component.onCompleted: if (typeof inspectors !== "undefined" && inspectors)
            setSource("../Checks/SceneMarks.qml", {view: view, backend: inspectors})
    }
}
