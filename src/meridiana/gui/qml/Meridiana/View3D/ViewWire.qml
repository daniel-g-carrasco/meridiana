import QtQuick
import QtQuick3D
import Meridiana.Theme

// The strings in the 3D (R730): their own colours (the vertices'), unlit, of a width in pixels at each point's own
// depth and never under `metreWidth` (wire.vert), so that a string looks the same from every side and distance.
Model {
    id: wire
    property real pixelPerW: 0.001      // metres of a pixel at a depth of one metre (2 tan(fov/2) / height); ortho: of a pixel
    property bool ortho: false
    property real pixelWidth: Theme.annotation.STRING_PATH
    property real metreWidth: Theme.annotation.STRING_PATH_M
    // R776: the vertices' colour (the string's own) darkened by `shade`
    property real shade: 1
    castsShadows: false; receivesShadows: false; pickable: false
    materials: CustomMaterial {
        shadingMode: CustomMaterial.Unshaded; cullMode: Material.NoCulling
        property real pixelPerW: wire.pixelPerW
        property real orthoView: wire.ortho ? 1 : 0
        property real pixelWidth: wire.pixelWidth
        property real metreWidth: wire.metreWidth
        property real liftPixels: Theme.annotation.STRING_LIFT
        property real shade: wire.shade
        vertexShader: "wire.vert"; fragmentShader: "wire.frag"
    }
}
