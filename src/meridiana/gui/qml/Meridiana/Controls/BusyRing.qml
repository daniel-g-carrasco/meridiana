import QtQuick
import QtQuick.Shapes
import Meridiana.Theme
// R731 (Daniel 22/11/2026: the sign of a job «deve essere gestita bene anche per i pulsanti piccoli»): the job's thread
// (M.ProgressBar) bent into a ring, for a command that is only a sign. The same thickness and colours as the thread:
// the track in the theme's soft line, what is done in the grey of the secondary text; `value` 0..1 when the job knows
// its amount, a quarter of the ring turning when it does not (`indeterminate`).
Item {
    id: root
    property real value: 0
    property bool indeterminate: true
    readonly property real thread: ControlMetrics.progressThread
    implicitWidth: Theme.icon.TILE
    implicitHeight: implicitWidth
    Shape {
        anchors.fill: parent
        preferredRendererType: Shape.CurveRenderer
        ShapePath {
            strokeColor: Theme.colors.line_soft; strokeWidth: root.thread; fillColor: "transparent"
            PathAngleArc { centerX: root.width / 2; centerY: root.height / 2
                radiusX: (Math.min(root.width, root.height) - root.thread) / 2; radiusY: radiusX
                startAngle: 0; sweepAngle: 360 }
        }
        ShapePath {
            strokeColor: Theme.colors.text2      // the job's, not the command's: it stays readable on a command made unavailable
            strokeWidth: root.thread; fillColor: "transparent"; capStyle: ShapePath.RoundCap
            PathAngleArc { id: run; centerX: root.width / 2; centerY: root.height / 2
                radiusX: (Math.min(root.width, root.height) - root.thread) / 2; radiusY: radiusX
                startAngle: -90 + (root.indeterminate ? spin.angle : 0)
                sweepAngle: root.indeterminate ? 90 : 360 * Math.max(0, Math.min(1, root.value)) }
        }
    }
    QtObject { id: spin; property real angle: 0 }
    NumberAnimation { target: spin; property: "angle"; running: root.indeterminate && root.visible && !Theme.reducedMotion
        from: 0; to: 360; duration: Theme.motion.SLOW * 3; loops: Animation.Infinite }
}
