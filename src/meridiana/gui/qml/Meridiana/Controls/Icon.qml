import QtQuick
import Meridiana.Theme
Item {
    id: root
    property string name: ""
    property alias iconName: root.name
    // Rotate the ink after snapping its unrotated box on the scene axes.
    property real imageRotation: 0
    property bool inactive: false
    property bool dimDisabled: true
    // the provider's light or dark drawing (symbol:); a plan has its own (PlanSymbol), the theme's otherwise
    property bool dark: Theme.dark
    // an extra part of the provider's name: «round» draws a symbol on its enclosing centre (symbol:, R515)
    property string variant: ""
    // Use the raster ink for an icon centred in a button, disc or pill.
    property bool centerInFace: false
    property bool centerInk: centerInFace || badgeText !== ""
    property string badgeText: ""
    property font badgeFont
    property bool tabularBadge: false
    readonly property string drawingName: badgeText === "" ? name : "badge:" +
        encodeURIComponent(encodeURIComponent(JSON.stringify([badgeText, badgeFont.family,
            badgeFont.pixelSize * dpr, badgeFont.weight, tabularBadge])))
    // Qt anchors round the centre of an odd-sized parent in logical pixels.
    // Keep that centre exact until the image is positioned in device pixels.
    x: centerInFace ? (parent.width - width) / 2 : 0
    y: centerInFace ? (parent.height - height) / 2 : 0
    property color color: enabled ? Theme.colors.icon_ink : Theme.disabledText
    // the second layer of the Phosphor Duotone drawing (docs/30-icone.md): the theme's one colour; the stroke's own at
    // 20 %, as Phosphor draws it, when the icon is off or stands on the accent
    property color duo: root.inactive || (root.dimDisabled && !root.enabled) || Qt.colorEqual(root.color, Theme.colors.accent_fg)
                        ? Qt.alpha(root.color, 0.2) : Theme.colors.icon_duo
    // the stroke chosen in Appearance (docs/30-icone.md): Phosphor's Light ("light"), or from Theme.icon.LIGHT_FROM up
    readonly property string weight: dpr >= Theme.icon.LIGHT_MIN_DPR
        && (Theme.icon.STROKE === "light" || (Theme.icon.STROKE === "auto" && root.width >= Theme.icon.LIGHT_FROM))
        ? "light" : "regular"
    implicitWidth: Theme.icon.CONTROL
    implicitHeight: implicitWidth
    // Wayland can give the window a fractional DPR independently of the screen.
    readonly property real dpr: Window.window && Window.window.devicePixelRatio > 0
        ? Window.window.devicePixelRatio : 1
    readonly property int pixelWidth: Math.round(width * dpr)
    readonly property int pixelHeight: Math.round(height * dpr)
    readonly property point scene: {
        // Position changes include scrolling. Ancestor sizes/visibility are not
        // dependencies here: layouts can derive them from their child icons.
        for (let node = root; node; node = node.parent) { node.x; node.y; node.rotation; node.scale }
        return mapToItem(null, 0, 0)
    }
    Image {
        // Use the physical size in the URL to avoid rounding a logical QSize first.
        width: (root.centerInk ? sourceSize.width : root.pixelWidth) / root.dpr
        height: (root.centerInk ? sourceSize.height : root.pixelHeight) / root.dpr
        x: ControlMetrics.pixelSnap(root.scene.x, (root.width - width) / 2, root.dpr)
        y: ControlMetrics.pixelSnap(root.scene.y, (root.height - height) / 2, root.dpr)
        source: root.drawingName && root.pixelWidth > 0 && root.pixelHeight > 0
                ? "image://meridiana/" + root.drawingName + "/" + encodeURIComponent(root.color.toString())
                + "/" + (root.dark ? "dark" : "light") + "/" + (root.inactive || (root.dimDisabled && !root.enabled) ? "off" : "on")
                + "/" + (root.centerInk ? "ink" : root.variant) + "/" + encodeURIComponent(root.duo.toString()) + "/" + root.weight
                + "/" + root.pixelWidth + "x" + root.pixelHeight : ""
        rotation: root.imageRotation
        smooth: false
    }
    Accessible.ignored: true
}
