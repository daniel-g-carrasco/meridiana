import QtQuick

Item {
    id: root
    required property var backend
    function matrix(values) {
        return Qt.matrix4x4(values[0], values[1], values[2], values[3],
                           values[4], values[5], values[6], values[7],
                           values[8], values[9], values[10], values[11],
                           values[12], values[13], values[14], values[15]);
    }

    visible: !!root.backend && !root.backend.equalEarth
    Repeater {
        // A model that adds and removes parts one by one (R466): the Images that stay are not made again.
        // The sharper tiles draw over the coarser ones still on show while the new ones arrive.
        model: root.backend ? root.backend.tileModel : null
        delegate: Image {
            required property string url
            required property var clipRect
            required property var quad
            required property int zoom
            width: 1
            height: 1
            z: zoom
            source: url
            sourceClipRect: Qt.rect(clipRect[0], clipRect[1], clipRect[2], clipRect[3])
            smooth: true
            // r24-fasi (studio 41, S3): not asynchronous. Qt's loader thread would call the provider's Python
            // (it needs the GIL) while the window's thread, holding the GIL, removes a loading Image in the
            // model's endRemoveRows and waits for that thread: test_integration stopped for good. The images
            // come decoded and in the scene graph's format from the decoders' threads, so the provider only
            // hands them over.
            asynchronous: false
            transform: Matrix4x4 { matrix: root.matrix(quad) }
        }
    }
}
