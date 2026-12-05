import QtQuick
import QtQuick.Templates as T
import QtQuick.Dialogs as D
import Meridiana.Theme
import Meridiana.Controls as M

Rectangle {
    id: root
    objectName: "sceneToolbar"
    required property var viewport
    property bool showViews: false
    property bool orthographic: false
    signal homeRequested()
    signal orthographicRequested(bool enabled)
    signal fitRequested()
    signal setHomeRequested()
    signal viewRequested(string mode)
    implicitWidth: row.width + 6
    width: Math.min(implicitWidth, parent ? Math.max(0, parent.width - 2*x) : implicitWidth)
    height: strip.height + 6
    color: Theme.colors.panel
    border.color: Theme.colors.line
    radius: Theme.radius.CONTROL
    D.FileDialog {
        id: picker
        title: qsTr("Open IFC")
        fileMode: D.FileDialog.OpenFiles
        nameFilters: ["IFC (*.ifc *.IFC)"]
        onAccepted: { for (const url of selectedFiles) root.viewport.inspector.openFile(url) }
    }
    // As the phase toolbar: scroll horizontally when the view cannot hold the row.
    M.HorizontalStrip {
        id: strip
        objectName: "sceneToolbarScroll"
        x: 3; y: 3
        width: Math.max(0, root.width - 6)
        height: row.height + (contentWidth > width ? scrollBar.implicitHeight : 0)
        contentWidth: row.width
        T.ScrollBar.horizontal: M.ScrollBar {
            id: scrollBar
            objectName: "sceneToolbarHorizontalBar"
        }
        Row {
            id: row
            spacing: 1
            Row {
                visible: root.showViews; spacing: 1
                ViewButton { iconName: "plan"; tip: qsTr("Plan"); onClicked: root.viewRequested("plan") }
                ViewButton { iconName: "3d"; tip: qsTr("3D"); checked: true; onClicked: root.viewRequested("3d") }
                ViewButton { iconName: "both"; tip: qsTr("Side by side"); onClicked: root.viewRequested("both") }
                Rectangle { width: 1; height: 16; color: Theme.colors.line; anchors.verticalCenter: parent.verticalCenter }
            }
            ViewButton {
                objectName: "openIfc"; iconName: "folder-open"; tip: qsTr("Open IFC")
                visible: root.viewport.ifcViewer
                onClicked: picker.open()
            }
            ViewButton {
                objectName: "stopIfc"; iconName: "stop"; tip: qsTr("Cancel IFC loading")
                visible: root.viewport.ifcViewer && root.viewport.inspector.loading
                onClicked: root.viewport.inspector.cancel()
            }
            ViewButton {
                objectName: "inspectIfc"; iconName: "info"; tip: qsTr("IFC properties")
                visible: !root.viewport.ifcViewer && root.viewport.sceneBackend.hasIfcContext
                checkable: true; checked: root.viewport.inspectIfc
                onClicked: root.viewport.inspectIfc = !root.viewport.inspectIfc
            }
            ViewButton { objectName: "sceneHome"; iconName: "house"; tip: qsTr("Go to Home") + " (Home)"; onClicked: root.homeRequested() }
            ViewButton {
                objectName: "sceneParallel"; iconName: "parallel"; tip: qsTr("Parallel projection")
                checkable: true; checked: root.orthographic
                // State belongs to the camera, including changes made outside this button.
                onClicked: root.orthographicRequested(!root.orthographic)
            }
            ViewButton { objectName: "sceneFit"; iconName: "fit"; tip: qsTr("Fit to the drawing") + " (F)"; onClicked: root.fitRequested() }
            ViewButton { objectName: "sceneSetHome"; iconName: "pin"; tip: qsTr("Set this view as Home"); onClicked: root.setHomeRequested() }
            Rectangle { width: 1; height: 16; color: Theme.colors.line; anchors.verticalCenter: parent.verticalCenter }
            ViewButton {
                objectName: "sectionToggle"; iconName: "section_toggle"; tip: qsTr("Section box")
                enabled: root.viewport.sectionBox.available; checkable: true
                checked: root.viewport.sectionBox.active
                onClicked: root.viewport.requestCommand("section_toggle")
            }
            ViewButton {
                objectName: "sectionRotate"; iconName: "section_rotate"
                tip: qsTr("Rotate section box by dragging in the view")
                visible: root.viewport.sectionBox.active
                checkable: true; checked: root.viewport.sectionTool === "rotate"
                onClicked: root.viewport.startSectionTool("rotate")
            }
            ViewButton {
                objectName: "sectionAlign"; iconName: "section_align"
                tip: qsTr("Align section box to an IFC face")
                visible: root.viewport.sectionBox.active && root.viewport.sceneBackend.hasIfcContext
                checkable: true; checked: root.viewport.sectionTool === "align"
                onClicked: root.viewport.startSectionTool("align")
            }
            ViewButton {
                objectName: "sectionReset"; iconName: "section_reset"; tip: qsTr("Reset section box")
                enabled: root.viewport.sectionBox.changed
                onClicked: root.viewport.requestCommand("section_reset")
            }
            ViewButton { objectName: "sceneZoomIn"; iconName: "zoom_in"; tip: root.viewport.sceneBackend.viewTips.zoomIn; onClicked: root.viewport.requestCommand("zoom_in") }
            ViewButton { objectName: "sceneZoomOut"; iconName: "zoom_out"; tip: root.viewport.sceneBackend.viewTips.zoomOut; onClicked: root.viewport.requestCommand("zoom_out") }
        }
    }
}
