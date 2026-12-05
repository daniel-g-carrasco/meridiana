import QtQuick
import QtQuick3D

CustomMaterial {
    required property SectionBox section
    property color tint: "white"
    property real alpha: 1
    property real rough: 0.9
    property real metal: 0
    property bool vertexColours: false
    property bool instanced: false
    readonly property bool clipActive: section.active
    readonly property vector3d clipLow: section.lower
    readonly property vector3d clipHigh: section.upper

    readonly property matrix4x4 clipTransform: section.transform

    shadingMode: CustomMaterial.Shaded
    cullMode: Material.NoCulling
    sourceBlend: alpha < 1 ? CustomMaterial.SrcAlpha : CustomMaterial.NoBlend
    destinationBlend: alpha < 1 ? CustomMaterial.OneMinusSrcAlpha : CustomMaterial.NoBlend
    vertexShader: Qt.resolvedUrl(instanced ? "section-instance.vert" : "section.vert")
    fragmentShader: Qt.resolvedUrl("section.frag")
}
