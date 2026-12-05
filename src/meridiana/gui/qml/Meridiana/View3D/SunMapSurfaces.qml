import QtQuick
import QtQuick3D
import Meridiana.SunMap3D 1.0

Node {
    id: root
    property var mapView: null
    property var section: null

    Repeater3D {
        model: root.mapView ? root.mapView.planMap.surfaces : null

        delegate: Node {
            id: row
            required property string sid
            required property string source
            required property bool stale

            Loader3D {
                active: row.source !== "" && !row.stale
                sourceComponent: Model {
                    objectName: "sunMap3D-" + row.sid
                    geometry: tile.mesh
                    pickable: false
                    castsShadows: false
                    receivesShadows: false
                    property string pictureSource: row.source
                    property string uploadedSource: ""
                    visible: uploadedSource !== ""
                    function refresh() {
                        if (pictureSource !== uploadedSource && root.mapView.upload(tile, row.sid, pictureSource))
                            uploadedSource = pictureSource
                    }
                    onPictureSourceChanged: if (tile) refresh()
                    Component.onCompleted: refresh()
                    materials: CustomMaterial {
                        shadingMode: CustomMaterial.Unshaded
                        cullMode: Material.NoCulling
                        sourceBlend: CustomMaterial.SrcAlpha
                        destinationBlend: CustomMaterial.OneMinusSrcAlpha
                        readonly property bool clipping: !!root.section && root.section.active
                        readonly property vector3d clipLow: root.section ? root.section.lower : Qt.vector3d(0, 0, 0)
                        readonly property vector3d clipHigh: root.section ? root.section.upper : Qt.vector3d(0, 0, 0)
                        readonly property matrix4x4 clipTransform: root.section ? root.section.transform : Qt.matrix4x4()
                        property TextureInput picture: TextureInput {
                            texture: Texture {
                                textureData: SunMapTile { id: tile; objectName: "sunMapTexture" }
                                minFilter: Texture.Nearest
                                magFilter: Texture.Nearest
                                generateMipmaps: false
                            }
                        }
                        vertexShader: "sun_map_surface.vert"
                        fragmentShader: "sun_map_surface.frag"
                    }
                }
            }
        }
    }
}
