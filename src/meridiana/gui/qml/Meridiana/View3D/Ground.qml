import QtQuick
import QtQuick3D
import Scene3D
import Meridiana.Theme
import Meridiana.Plan

Model {
    id: lawnModel
    required property var viewport
    readonly property var sceneBackend: viewport.sceneBackend
    // A standalone viewport has no plan. Only View3DHost supplies a live map.
    readonly property var maps: viewport.groundMaps ?? null
    visible: !viewport.ifcViewer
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
    pickable: visible && (viewport.sectionBox.active || viewport.inspectIfc)
    readonly property var area: maps ? maps.extent : [0, 0, 1, 1]
    readonly property bool mapped: !!maps && area[2] > 0 && area[3] > 0
    materials: [mapped ? photo : grass]
    SectionMaterial {
        id: grass
        section: viewport.sectionBox
        tint: sceneBackend.sceneColors.ground
        rough: 1
        cullMode: lawnModel.opened ? Material.NoCulling : Material.BackFaceCulling
    }
    SectionMaterial {
        id: photo
        section: grass.section
        tint: grass.tint
        rough: grass.rough
        cullMode: grass.cullMode
        // The plan may extend past the finite lawn. End the fade on whichever edge comes first.
        readonly property vector3d lawn: Qt.vector3d(sceneBackend.bounds.centre[0], sceneBackend.bounds.centre[2],
                                                    sceneBackend.bounds.groundHalf)
        readonly property color veil: Theme.colors.window
        readonly property matrix4x4 toWorld: clipTransform.inverted()
        readonly property vector4d footprint: Qt.vector4d(lawnModel.area[0], lawnModel.area[1],
                                                         lawnModel.area[2], lawnModel.area[3])
        property TextureInput aerial: TextureInput {
            texture: Texture {
                sourceItem: Item {
                    id: mosaic
                    readonly property int limit: lawnModel.mapped ? lawnModel.maps.textureLimit(lawnModel.viewport.Window.window) : 1
                    readonly property real ratio: limit / Math.max(lawnModel.area[2], lawnModel.area[3], 0.001)
                    width: Math.max(1, Math.round(lawnModel.area[2] * ratio))
                    height: Math.max(1, Math.round(lawnModel.area[3] * ratio))
                    layer.enabled: true
                    layer.textureSize: Qt.size(width, height)
                    MapTiles {
                        backend: lawnModel.mapped ? lawnModel.maps : null
                        x: -lawnModel.area[0] * mosaic.ratio
                        y: -lawnModel.area[1] * mosaic.ratio
                        scale: mosaic.ratio
                        transformOrigin: Item.TopLeft
                    }
                }
            }
        }
        fragmentShader: "ground.frag"
    }
}
