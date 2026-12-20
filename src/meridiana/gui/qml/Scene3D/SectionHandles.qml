import QtQuick
import "SectionMath.js" as Box

Item {
    id: root
    required property SectionBox section
    required property color ink
    required property color fill
    required property var projector
    required property var rayAt
    signal dragStarted()
    signal viewRequested()
    visible: section.active
    // Axis edges of the section box, projected into the same canvas as the six face handles.
    readonly property var edges: [[0,1],[2,3],[4,5],[6,7],[0,2],[1,3],[4,6],[5,7],[0,4],[1,5],[2,6],[3,7]]
    readonly property var corners: visible ? Array.from({length: 8},
        (_, i) => projector(section.world(Box.corner(section.limits, i)))) : []

    function handlePixel(point, index) {
        const p = projector(point), opposite = projector(section.faceCentre((index+3)%6))
        if (!p || !opposite) return p
        const dx = p[0]-opposite[0], dy = p[1]-opposite[1], distance = Math.hypot(dx, dy)
        if (distance < 0.001) return [p[0] + (index < 3 ? -15 : 15), p[1]]
        if (distance >= 30) return p
        const offset = (30-distance) / (2*distance)
        return [p[0]+dx*offset, p[1]+dy*offset]
    }

    Repeater {
        model: root.edges
        delegate: Rectangle {
            required property var modelData
            readonly property var a: root.corners[modelData[0]]
            readonly property var b: root.corners[modelData[1]]
            visible: !!a && !!b
            x: a ? a[0] : 0
            y: a ? a[1] : 0
            width: visible ? Math.hypot(b[0]-a[0], b[1]-a[1]) : 0
            height: 1
            rotation: visible ? Math.atan2(b[1]-a[1], b[0]-a[0])*180/Math.PI : 0
            transformOrigin: Item.Left
            color: root.ink
            opacity: 0.65
        }
    }
    Repeater {
        model: 6
        delegate: Item {
            id: handle
            required property int index
            readonly property var world: root.visible ? root.section.faceCentre(index) : null
            readonly property var projected: world ? root.projector(world) : null
            readonly property var pixel: world ? root.handlePixel(world, index) : null
            readonly property bool dragging: root.section.gesture && root.section.gesture.face === index
            readonly property bool usable: !!projected && root.section.along(root.rayAt(projected[0], projected[1]), world, index) !== null
            objectName: "sectionFace" + index
            visible: !!pixel && !root.section.tool
            z: dragging ? 2 : usable ? 1 : 0
            x: pixel ? pixel[0] - width/2 : 0
            y: pixel ? pixel[1] - height/2 : 0
            width: 24
            height: width
            Rectangle {
                anchors.centerIn: parent
                width: 14
                height: width
                radius: 2
                rotation: 45
                border.width: root.section.activeFace === handle.index ? 3 : 2
                border.color: root.ink
                color: handle.dragging || input.containsMouse ? root.ink : root.fill
                opacity: handle.usable || handle.dragging ? 1 : 0.35
            }
            MouseArea {
                id: input
                anchors.fill: parent
                acceptedButtons: Qt.LeftButton | Qt.RightButton
                property point offset
                hoverEnabled: true
                preventStealing: true
                cursorShape: pressed ? Qt.ClosedHandCursor : Qt.OpenHandCursor
                onPressed: mouse => {
                    root.section.activeFace = handle.index
                    root.dragStarted()
                    if (mouse.button === Qt.RightButton || !handle.usable) return
                    const p = mapToItem(root, mouse.x, mouse.y)
                    offset = Qt.point(handle.pixel[0]-handle.projected[0], handle.pixel[1]-handle.projected[1])
                    mouse.accepted = root.section.beginDrag(handle.index, handle.world,
                                                           root.rayAt(p.x-offset.x, p.y-offset.y))
                }
                onPositionChanged: mouse => {
                    if (!pressed || !handle.dragging) return
                    const p = mapToItem(root, mouse.x, mouse.y)
                    root.section.moveDrag(root.rayAt(p.x-offset.x, p.y-offset.y))
                }
                onDoubleClicked: mouse => {
                    root.section.cancelDrag()
                    root.section.activeFace = handle.index
                    root.viewRequested()
                }
                onClicked: mouse => { if (mouse.button === Qt.RightButton) root.viewRequested() }
                onReleased: if (handle.dragging) root.section.endDrag()
                onCanceled: root.section.cancelDrag()
            }
        }
    }
}
