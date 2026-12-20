import QtQuick
import QtQuick.Shapes
import Meridiana.Controls as M
import Meridiana.Theme

// One screen-sized target for the plan and the scene. The contrast stroke follows the view palette.
Shape {
    id: mark
    required property string kind
    required property point centre
    required property var colors
    readonly property color ink: colors.guide
    readonly property color outline: colors.halo
    readonly property real diameter: Theme.annotation.HIT_POINT + 2 * Theme.annotation.HALO_EXTRA
    readonly property string svg: M.ViewMarks.path(kind === "close" ? "vertex" : kind, centre, diameter/2)
    preferredRendererType: Shape.CurveRenderer
    M.ViewPath {
        surface: mark
        pen: Theme.annotation.STROKE + Theme.annotation.HALO_EXTRA * 2
        strokeColor: mark.outline
        PathSvg { path: mark.svg }
    }
    M.ViewPath {
        surface: mark
        pen: Theme.annotation.STROKE + Theme.annotation.HALO_EXTRA / 2
        strokeColor: mark.ink
        PathSvg { path: mark.svg }
    }
}
