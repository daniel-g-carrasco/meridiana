import QtQuick
import QtQuick.Dialogs as D
import Meridiana.Theme
import Meridiana.Controls as M

// The 3D's tools in the shared tools over a view (M.ViewTools, Daniel 14/12/2026: A with B's column): a row at the top
// left; when the view is narrow, a column if it holds more; the rest in «…». What stays longest: Home, Fit, the zoom,
// the projection, the section, its reset, the pin of Home; the three views go first. `cubeStowed`: the view is too small
// for the cube, and «…» shows and hides it.
M.ViewTools {
    id: root
    objectName: "sceneToolbar"
    required property var viewport
    property bool showViews: false
    property bool orthographic: false
    property bool cubeStowed: false
    property bool cubeShown: true
    signal cubeRequested()
    moreName: "sceneViewMore"
    moreTip: qsTr("More commands")
    signal homeRequested()
    signal orthographicRequested(bool enabled)
    signal fitRequested()
    signal setHomeRequested()
    signal viewRequested(string mode)
    D.FileDialog {
        id: picker
        title: qsTr("Open IFC")
        fileMode: D.FileDialog.OpenFiles
        nameFilters: ["IFC (*.ifc *.IFC *.ifczip *.IFCZIP *.ifcZIP)"]
        onAccepted: { for (const url of selectedFiles) root.viewport.inspector.openFile(url) }
    }
    ViewButton { objectName: "sceneViewPlan"; iconName: "plan"; tip: qsTr("Plan"); visible: root.showViews
        toolRank: 8; toolGroup: "views"; toolPair: "views"; onClicked: root.viewRequested("plan") }
    ViewButton { objectName: "sceneView3d"; iconName: "3d"; tip: qsTr("3D"); checked: true; visible: root.showViews
        toolRank: 8; toolGroup: "views"; toolPair: "views"; onClicked: root.viewRequested("3d") }
    ViewButton { objectName: "sceneViewBoth"; iconName: "both"; tip: qsTr("Side by side"); visible: root.showViews
        toolRank: 8; toolGroup: "views"; toolPair: "views"; onClicked: root.viewRequested("both") }
    ViewButton {
        objectName: "openIfc"; iconName: "folder-open"; tip: qsTr("Open IFC"); toolRank: 1
        visible: root.viewport.ifcViewer
        onClicked: picker.open()
    }
    ViewButton {
        objectName: "removeIfc"; iconName: "x"; tip: qsTr("Remove"); toolRank: 7
        visible: root.viewport.ifcViewer && root.viewport.inspector.models.length > 0
        enabled: !root.viewport.inspector.loading
        menu: M.Menu {
            id: removeMenu
            Instantiator {
                model: root.viewport.inspector.models
                delegate: M.MenuItem {
                    required property int index
                    required property string modelData
                    objectName: "removeIfc" + index
                    text: modelData
                    onTriggered: root.viewport.inspector.removeModel(index)
                }
                onObjectAdded: (index, item) => removeMenu.insertItem(index, item)
                onObjectRemoved: (index, item) => removeMenu.removeItem(item)
            }
        }
    }
    ViewButton {
        objectName: "stopIfc"; iconName: "stop"; tip: qsTr("Cancel IFC loading"); toolRank: 0
        visible: root.viewport.ifcViewer && root.viewport.inspector.loading
        onClicked: root.viewport.inspector.cancel()
    }
    ViewButton {
        objectName: "inspectIfc"; iconName: "info"; tip: qsTr("IFC properties"); toolRank: 7
        visible: !root.viewport.ifcViewer && root.viewport.sceneBackend.hasIfcContext
        checkable: true; checked: root.viewport.inspectIfc
        onClicked: root.viewport.inspectIfc = !root.viewport.inspectIfc
    }
    ViewButton { objectName: "sceneHome"; iconName: "house"; tip: qsTr("Go to Home") + " (Home)"; toolRank: 0; onClicked: root.homeRequested() }
    ViewButton {
        objectName: "sceneParallel"; iconName: "parallel"; tip: qsTr("Parallel projection"); toolRank: 3
        checkable: true; checked: root.orthographic
        // State belongs to the camera, including changes made outside this button.
        onClicked: root.orthographicRequested(!root.orthographic)
    }
    ViewButton { objectName: "sceneFit"; iconName: "fit"; tip: qsTr("Fit to the drawing") + " (F)"; toolRank: 1; onClicked: root.fitRequested() }
    ViewButton { objectName: "sceneSetHome"; iconName: "pin"; tip: qsTr("Set this view as Home"); toolRank: 6; onClicked: root.setHomeRequested() }
    ViewButton {
        objectName: "measureIfc"; iconName: "measure"; tip: qsTr("Measure"); toolGroup: "section"
        visible: root.viewport.ifcViewer && root.viewport.inspector.models.length > 0
        checkable: true; checked: root.viewport.measures.opened
        onClicked: root.viewport.measures.toggle()
    }
    ViewButton {
        objectName: "sectionToggle"; iconName: "section_toggle"; tip: qsTr("Section box"); toolRank: 4; toolGroup: "section"
        enabled: root.viewport.sectionBox.available; checkable: true
        checked: root.viewport.sectionBox.active
        onClicked: root.viewport.requestCommand("section_toggle")
    }
    ViewButton {
        objectName: "sectionLook"; iconName: "eye"; toolRank: 4; toolGroup: "section"
        tip: root.viewport.previousView ? qsTr("Return to previous view") : qsTr("Look at section")
        visible: root.viewport.sectionBox.active
        checkable: true; checked: !!root.viewport.previousView
        onClicked: root.viewport.lookAtSection()
    }
    ViewButton {
        objectName: "sectionRotate"; iconName: "section_rotate"; toolGroup: "section"
        tip: qsTr("Rotate section box by dragging in the view")
        visible: root.viewport.sectionBox.active
        checkable: true; checked: root.viewport.sectionTool === "rotate"
        onClicked: root.viewport.startSectionTool("rotate")
    }
    ViewButton {
        objectName: "sectionAlign"; iconName: "section_align"; toolGroup: "section"
        tip: qsTr("Align to edge or face")
        visible: root.viewport.sectionBox.active && root.viewport.sceneBackend.hasIfcContext
        checkable: true; checked: root.viewport.sectionTool === "align"
        onClicked: root.viewport.startSectionTool("align")
    }
    ViewButton {
        objectName: "sectionReset"; iconName: "section_reset"; tip: qsTr("Reset section box"); toolRank: 5; toolGroup: "section"
        enabled: root.viewport.sectionBox.changed
        onClicked: root.viewport.requestCommand("section_reset")
    }
    ViewButton { objectName: "sceneZoomIn"; iconName: "zoom_in"; tip: root.viewport.sceneBackend.viewTips.zoomIn
        toolRank: 2; toolGroup: "section"; toolPair: "zoom"; onClicked: root.viewport.requestCommand("zoom_in") }
    ViewButton { objectName: "sceneZoomOut"; iconName: "zoom_out"; tip: root.viewport.sceneBackend.viewTips.zoomOut
        toolRank: 2; toolGroup: "section"; toolPair: "zoom"; onClicked: root.viewport.requestCommand("zoom_out") }
    ViewButton { objectName: "sceneCube"; iconName: "view_cube"; tip: qsTr("Orientation cube"); toolMenuOnly: true
        toolGroup: "cube"; toolToggle: true; checked: root.cubeShown; visible: root.cubeStowed; onClicked: root.cubeRequested() }
}
