import QtQuick
import QtQuick3D

CustomMaterial {
    required property SectionBox section
    required property var lighting
    required property var rgba
    readonly property bool clipActive: section.active
    readonly property vector3d clipLow: section.lower
    readonly property vector3d clipHigh: section.upper
    readonly property matrix4x4 clipTransform: section.transform
    shadingMode: CustomMaterial.Shaded; cullMode: Material.NoCulling
    property bool rearSectionFace: false
    property color tint: Qt.rgba(rgba[0], rgba[1], rgba[2], 1)
    property real opacity: rgba[3]
    property vector3d toSun: lighting.sunDirection
    property bool sunShadows: lighting.solar && !section.active
    property real shadowFloor: lighting.shadowFloor
    property real shadeLevel: lighting.shadeLevel
    property real sunLevel: lighting.sunLevel
    sourceBlend: opacity < 1 ? CustomMaterial.SrcAlpha : CustomMaterial.NoBlend
    destinationBlend: opacity < 1 ? CustomMaterial.OneMinusSrcAlpha : CustomMaterial.NoBlend
    vertexShader: Qt.resolvedUrl("context.vert"); fragmentShader: Qt.resolvedUrl("context.frag")
}
