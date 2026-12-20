pragma ComponentBehavior: Bound
import QtQuick
import QtQuick.Controls
import QtQuick.Shapes
import "CubeMath.js" as CubeMath

Control {
    id: root
    objectName: "viewCube"
    required property var styleTokens
    property var scene
    implicitWidth: 76
    width: implicitWidth
    height: width
    padding: 0
    font.family: root.styleTokens.fontFamily
    font.pixelSize: root.styleTokens.text.label.size
    font.weight: root.styleTokens.text.label.weight
    font.capitalization: Font.AllUppercase
    property real bearing: 30
    property real elevation: -35
    readonly property bool compact: true
    property bool dark: false
    property bool orthographic: false
    // The host supplies its colour, type and mixing tokens.
    property color faceColor: root.styleTokens.colors.panel
    property color edgeColor: root.styleTokens.colors.line_soft
    property color lineColor: root.styleTokens.colors.muted
    property color textColor: root.styleTokens.colors.text
    property color hoverColor: root.styleTokens.colors.hover
    palette.window: faceColor
    palette.windowText: textColor
    palette.button: faceColor
    palette.buttonText: textColor
    palette.text: textColor
    palette.highlight: hoverColor
    property var projectedCells: CubeMath.cells(bearing,elevation,64)
    property var basis: CubeMath.axes(bearing,elevation)
    // The part under the pointer, read from its point: the cube turns under a pointer that does not move (a click on
    // a face, an orbit, a flight) and the part lit and the hand follow it (app-template docs/22, «Puntatore fermo»).
    readonly property string hoverTarget: pointer.containsMouse ? hit(pointer.mouseX, pointer.mouseY) : ""
    readonly property var faceNames: [qsTr("Top"),qsTr("Bottom"),qsTr("N"),qsTr("S"),qsTr("E"),qsTr("W")]
    signal orientRequested(real bearing, real elevation)
    signal homeRequested()
    signal setHomeRequested()
    signal orthographicRequested(bool enabled)
    signal fitRequested()

    onOrientRequested: (b, e) => { if (scene) scene.orientView(b, e) }
    onFitRequested: if (scene) scene.frameSelection()
    onHomeRequested: if (scene) scene.home()
    onSetHomeRequested: if (scene) scene.saveHome()
    onOrthographicRequested: enabled => { if (scene) scene.projectParallel(enabled) }

    function hit(x,y) {
        let part = CubeMath.pick(projectedCells,x-width/2,y-height/2);
        return part ? "part:"+part.join(",") : "";
    }
    function activate(target, doubleClick) {
        let orientation;
        if (target.indexOf("part:") === 0) {
            orientation = CubeMath.lookingFrom(target.substring(5).split(",").map(Number),bearing);
            orientRequested(orientation[0],orientation[1]);
            if (doubleClick) fitRequested();
        }
    }
    function polygonPath(polygon) {
        let points = polygon.map(function(p) { return Qt.point(width/2+p[0],height/2+p[1]); });
        points.push(points[0]);
        return points;
    }
    function shade(cell) {
        let share = cell.normal === 0 ? 0 : cell.normal === 3 ? 0.09 : 0.17;
        return root.styleTokens.mix(faceColor, textColor, share);
    }
    readonly property real drawingOpacity: 1
    Repeater {
        model: root.projectedCells.length
        Shape {
            id: cell
            required property int index
            property var modelData: root.projectedCells[index]
            anchors.fill: parent
            opacity: root.drawingOpacity
            preferredRendererType: Shape.CurveRenderer
            ShapePath {
                strokeColor: root.styleTokens.mix(root.faceColor, root.textColor, 0.32); strokeWidth: 0.8
                fillColor: root.shade(cell.modelData)
                PathPolyline { path: root.polygonPath(cell.modelData.polygon) }
            }
            ShapePath {
                strokeWidth: 0
                fillColor: root.hoverTarget === "part:"+cell.modelData.part.join(",") ? root.hoverColor : "transparent"
                PathPolyline { path: root.polygonPath(cell.modelData.polygon) }
            }
        }
    }
    // Text remains crisp and fully opaque; it inherits the chosen application font.
    Repeater {
        model: root.projectedCells.length
        Text {
            required property int index
            property var modelData: root.projectedCells[index]
            visible: modelData.face && width>9 && height>7
            property var xs: modelData.polygon.map(function(p) {return p[0]})
            property var ys: modelData.polygon.map(function(p) {return p[1]})
            x: root.width/2+Math.min.apply(null,xs)
            y: root.height/2+Math.min.apply(null,ys)
            width: Math.max.apply(null,xs)-Math.min.apply(null,xs)
            height: Math.max.apply(null,ys)-Math.min.apply(null,ys)
            text: root.faceNames[modelData.normal]
            color: root.textColor
            font: root.font
            horizontalAlignment: Text.AlignHCenter
            verticalAlignment: Text.AlignVCenter
        }
    }
    MouseArea {
        id: pointer
        anchors.fill: parent
        hoverEnabled: true
        cursorShape: root.hoverTarget ? Qt.PointingHandCursor : Qt.ArrowCursor
        onPressed: function(mouse) { if (!root.hit(mouse.x,mouse.y)) mouse.accepted=false }
        onClicked: function(mouse) { root.activate(root.hit(mouse.x,mouse.y),false) }
        onDoubleClicked: function(mouse) { root.activate(root.hit(mouse.x,mouse.y),true) }
    }
}
