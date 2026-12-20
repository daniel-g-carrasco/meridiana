import QtQuick
import QtQuick.Shapes
import Meridiana.Theme

// A single silhouette, also where an intermediate twig meets the continuing stem.
Item {
    id: branch
    objectName: "treeBranch"
    required property bool twig
    required property bool last
    required property color ink
    // One moving edge, from the arrow (step zero) through the children in display order.
    // The row already clips the content to its current height. Keep the final arc intact.
    property real progress: 1
    property int step: 0
    property int steps: 1
    readonly property real revealed: Math.max(0, Math.min(1, progress * steps - step))
    readonly property real line: ControlMetrics.branchLine
    readonly property real bend: Theme.radius.CARD
    implicitWidth: bend + line / 2
    readonly property real dpr: Screen.devicePixelRatio
    readonly property point origin: {
        // A scrolling contentItem, a reused delegate and a moved panel all shift the pixel grid.
        let left = 0, top = 0
        for (let item = branch; item; item = item.parent) {
            left += item.x
            top += item.y
        }
        return Qt.point(left, top)
    }
    readonly property real topPx: Math.round(origin.y * dpr)
    readonly property real bottomPx: Math.round((origin.y + height) * dpr)
    readonly property real middle: (topPx + bottomPx) / (2 * dpr) - origin.y
    readonly property real base: middle + line / 2
    readonly property real tangent: middle - bend

    function contour(top, bottom) {
        const w = line, outer = implicitWidth, inner = outer - w
        if (!twig) return "M0 " + top + "H" + w + "V" + bottom + "H0Z"
        // Concentric quarter circles end at their common centre's x: no horizontal tail.
        let path = "M0 " + top + "H" + w + "V" + tangent
                 + "A" + inner + " " + inner + " 0 0 0 " + outer + " " + (base - w)
                 + "V" + base + "A" + outer + " " + outer + " 0 0 1 "
        if (last) return path + "0 " + tangent + "Z"
        const join = tangent + Math.sqrt(w * (2 * outer - w))
        return path + w + " " + join + "V" + bottom + "H0Z"
    }

    Loader {
        width: branch.width
        height: branch.height * branch.revealed
        visible: height > 0
        clip: branch.revealed < 1
        sourceComponent: GraphicsInfo.api === GraphicsInfo.Software ? softwareContour : rasterContour
    }
    Component {
        id: softwareContour
        Shape {
            preferredRendererType: Shape.CurveRenderer
            ShapePath {
                strokeColor: "transparent"
                fillColor: branch.ink
                PathSvg { path: branch.contour(0, branch.height) }
            }
        }
    }
    Component {
        id: rasterContour
        Item {
            Image {
                // Use the physical pixel grid and one transparent column at either side.
                readonly property real leftPx: Math.floor(branch.origin.x * branch.dpr) - 1
                readonly property int pixelsWide: Math.ceil((branch.origin.x + branch.width) * branch.dpr) - leftPx + 1
                readonly property int pixelsHigh: Math.max(1, branch.bottomPx - branch.topPx)
                x: leftPx / branch.dpr - branch.origin.x
                y: branch.topPx / branch.dpr - branch.origin.y
                width: pixelsWide / branch.dpr
                height: pixelsHigh / branch.dpr
                smooth: false
                source: {
                    if (branch.height <= 0) return ""
                    const svg = '<svg xmlns="http://www.w3.org/2000/svg" width="' + pixelsWide + '" height="' + pixelsHigh
                              + '" viewBox="' + x + ' ' + y + ' ' + width + ' ' + height
                              + '"><path fill="' + branch.ink + '" d="' + branch.contour(y, y + height) + '"/></svg>'
                    return "data:image/svg+xml," + encodeURIComponent(svg)
                }
            }
        }
    }
}
