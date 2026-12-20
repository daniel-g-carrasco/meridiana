import QtQuick
import QtQuick.Shapes
import Meridiana.Theme
import Meridiana.Controls as M

// R791 B. The layout supplies both projections, the slope symbols and the measured edges.
// Only type-dependent placement and the end marks live here. Edits use the form's own commit.
Item {
    id: root
    objectName: "typical-preview"
    property var backend
    readonly property var drawing: { root.backend.revision; return width > 0 ? root.backend.typical(width) : ({}) }
    readonly property bool shown: drawing.measures !== undefined
    visible: shown
    implicitHeight: shown ? drawing.height : 0
    readonly property color ink: Theme.colors.accent
    readonly property color paper: Theme.colors.plan.bg
    readonly property color guide: Theme.colors.muted
    readonly property color pick: Theme.dark ? Theme.colors.overlay.pick : Theme.colors.plan.guide

    function paths(lines) {
        return lines.map(line => line.map(p => Qt.point(p[0], p[1])))
    }

    Rectangle {
        anchors.fill: parent
        color: Theme.colors.card
        radius: Theme.radius.VIEW
        border.width: Theme.line.HAIR; border.color: Theme.colors.line_soft
        Rectangle {
            x: parent.border.width; y: x; width: parent.width - 2*x
            height: root.shown ? Math.max(0, root.drawing.section.top - y) : 0
            radius: parent.radius
            color: root.paper
        }
    }
    Loader {
        objectName: "typical-art"
        anchors.fill: parent
        asynchronous: true
        active: root.shown
        sourceComponent: Item {
            id: view
            objectName: "typical-dimensions"
            readonly property var plan: root.shown ? root.drawing.plan : null
            readonly property var side: root.shown ? root.drawing.section : null
            readonly property string lit: measures.editingKey || measures.hoveredKey
            readonly property var north: plan ? plan.north : null
            readonly property var arc: side ? side.arc : null
            FontMetrics { id: metrics; font.family: Theme.fontFamily; font.pixelSize: Theme.annotation.LABEL_SIZE }

            // Match a module's upper edge to its profile, without a handler per module.
            HoverHandler { id: pointer }
            readonly property int face: {
                if (!plan || lit || !pointer.hovered) return -1
                const p = pointer.point.position
                const r = plan.modules.find(m => m.lip && p.x >= m.x && p.x <= m.x+m.width
                                                       && p.y >= m.y && p.y <= m.y+m.height)
                return r ? r.face : -1
            }
            readonly property var highlight: {
                if (lit) return dimensions.cues[lit] || []
                if (!side || face < 0 || !side.tables[face]) return []
                const [a, b] = side.tables[face]
                const lines = plan.modules.filter(m => m.face === face && m.lip).map(m => m.lip)
                lines.push([[b[0]+(a[0]-b[0])*.19, b[1]+(a[1]-b[1])*.19], b])
                return root.paths(lines)
            }

            // A short dimension continues past the second mark. Reverse it if the panel ends there.
            // A joint on the slope has its own leader, clear of the downhill symbol.
            function place(m, a, b, w, h, room) {
                const gap = Theme.space.XS
                const mid = Qt.point((a.x+b.x)/2, (a.y+b.y)/2)
                let centre = mid
                if (m.kind === "compass" || m.kind === "tilt") centre = b
                else if (m.kind === "joint" || (m.kind === "sun" && Math.abs(b.x-a.x) < w + 2*gap)) {
                    centre = Qt.point(mid.x, Math.min(a.y, b.y) - h - 2*gap)
                } else if (m.kind === "length" && b.x-a.x < w + gap) {
                    const right = b.x + w + 2*gap < room.width
                    return M.PillPlace.beyond(right ? a : b, right ? b : a, w, h, 2*gap, [], [], room, Theme.space.XXS)
                }
                return M.PillPlace.inside(M.PillPlace.boxAt(centre, w, h), room, Theme.space.XXS)
            }

            readonly property var dimensions: {
                const pills = [], lines = [], guides = [], ticks = [], cues = {}
                const room = {x: 0, y: 0, width: width, height: height}
                const tick = Theme.annotation.STROKE
                for (const m of root.shown ? root.drawing.measures : []) {
                    const size = M.PillPlace.size(m.text, metrics, Theme)
                    const a = Qt.point(m.a[0], m.a[1]), b = Qt.point(m.b[0], m.b[1])
                    const box = place(m, a, b, size.width, size.height, room)
                    const c = Qt.point(box.x + size.width/2, box.y + size.height/2)
                    pills.push(Object.assign(box, {key: m.key, text: m.text, unit: m.unit, value: m.value,
                                                   editable: m.editable, muted: !m.editable}))
                    const span = [a, b]
                    cues[m.key] = root.paths(m.cue)
                    if (m.kind !== "tilt") cues[m.key].push(span)
                    guides.push(...root.paths(m.witnesses))
                    if (m.kind === "length" || m.kind === "joint") {
                        lines.push(span)
                        for (const p of span)
                            ticks.push([Qt.point(p.x-tick, p.y+2*tick), Qt.point(p.x+tick, p.y-2*tick)])
                    }
                    if (m.kind === "length") {
                        if (c.x > b.x || c.x < a.x) guides.push([c.x > b.x ? b : a, c])
                    } else if (m.kind === "joint" || m.kind === "sun") {
                        if (c.y < Math.min(a.y, b.y)) guides.push([Qt.point((a.x+b.x)/2, (a.y+b.y)/2), c])
                    } else if (m.kind === "tilt") {
                        const leader = [a, Qt.point(box.x + size.width, c.y)]
                        guides.push(leader)
                        cues[m.key].push(leader)
                    } else {
                        guides.push(span)
                    }
                }
                return {pills, lines, guides, ticks, cues}
            }
            Repeater {
                model: view.side ? view.side.shadows : []
                delegate: Rectangle {
                    required property var modelData
                    x: modelData[0]; y: view.side ? view.side.ground[0][1] : 0
                    width: modelData[1]; height: Theme.space.XS
                    radius: height/2
                    gradient: Gradient {
                        orientation: Gradient.Horizontal
                        GradientStop { position: 0; color: Qt.alpha(Theme.colors.plan.ink, .08) }
                        GradientStop { position: .55; color: Qt.alpha(Theme.colors.plan.ink, .28) }
                        GradientStop { position: 1; color: Qt.alpha(Theme.colors.plan.ink, .11) }
                    }
                }
            }
            Repeater {
                model: view.side && view.side.sun ? view.side.sun : []
                delegate: Rectangle {
                    required property var modelData
                    x: modelData[0] - radius; y: modelData[1] - radius
                    width: 2 * Theme.annotation.STROKE; height: width; radius: width/2
                    color: view.lit === "limit_angle" ? root.pick : root.guide
                }
            }
            Shape {
                id: art
                anchors.fill: parent
                preferredRendererType: Shape.CurveRenderer
                antialiasing: true
                ShapePath {
                    strokeColor: Theme.colors.line; strokeWidth: Theme.line.HAIR; fillColor: "transparent"
                    PathMultiline {
                        paths: view.plan ? root.paths([view.plan.edge, view.side.divider]) : []
                    }
                }
                ShapePath {
                    strokeColor: Qt.alpha(root.ink, .78); strokeWidth: Theme.line.HAIR
                    fillColor: Qt.alpha(root.ink, Theme.dark ? .08 : .055); joinStyle: ShapePath.RoundJoin
                    PathMultiline {
                        paths: view.plan ? root.paths(view.plan.modules.map(r => r.outline)) : []
                    }
                }
                ShapePath {
                    strokeColor: root.ink; strokeWidth: Theme.line.FOCUS; fillColor: "transparent"; capStyle: ShapePath.FlatCap
                    PathMultiline { paths: view.plan ? root.paths(view.plan.modules.filter(m => m.lip).map(m => m.lip)) : [] }
                }
                ShapePath {
                    strokeColor: "transparent"; fillColor: Qt.alpha(root.guide, .10)
                    PathPolyline {
                        path: {
                            if (!view.side || !view.side.sun) return []
                            const [a, b] = root.paths([view.side.sun])[0]
                            const [start, end] = root.paths([view.side.ground])[0]
                            const onGround = x => Qt.point(x, start.y + (end.y - start.y) * (x - start.x) / (end.x - start.x))
                            return [a, b, onGround(b.x), onGround(a.x), a]
                        }
                    }
                }
                M.ViewPath {
                    surface: art; ink: root.guide; dashed: true; pen: Theme.line.HAIR
                    PathMultiline { paths: view.side && view.side.sun ? root.paths([view.side.sun]) : [] }
                }
                ShapePath {
                    strokeColor: Qt.alpha(root.guide, .65); strokeWidth: Theme.line.HAIR; fillColor: "transparent"
                    PathMultiline { paths: view.dimensions.guides.concat(view.side ? root.paths([view.side.ground]) : []) }
                }
                ShapePath {
                    strokeColor: root.guide; strokeWidth: Theme.line.HAIR; fillColor: "transparent"
                    PathMultiline { paths: view.dimensions.lines.concat(view.side ? root.paths(view.side.posts) : []) }
                }
                ShapePath {
                    strokeColor: view.lit === "params.tilt" ? root.pick : root.ink
                    strokeWidth: Theme.annotation.STROKE; fillColor: Qt.alpha(root.ink, .13)
                    startX: view.arc ? view.arc.x : 0; startY: view.arc ? view.arc.y : 0
                    PathAngleArc {
                        moveToStart: false
                        centerX: view.arc ? view.arc.x : 0; centerY: view.arc ? view.arc.y : 0
                        radiusX: view.arc ? view.arc.radius : 0; radiusY: radiusX
                        startAngle: 0; sweepAngle: view.arc ? -view.arc.angle : 0
                    }
                }
                ShapePath {
                    strokeColor: root.ink; strokeWidth: 2 * Theme.annotation.STROKE
                    fillColor: "transparent"; capStyle: ShapePath.FlatCap
                    PathMultiline { paths: view.side ? root.paths(view.side.tables) : [] }
                }
                M.ViewPath {
                    surface: art; ink: root.ink
                    PathMultiline {
                        paths: view.plan ? root.paths([].concat(...view.plan.arrows, ...view.side.arrows)) : []
                    }
                }
                M.ViewPath {
                    surface: art; ink: root.pick; pen: Theme.line.FOCUS
                    PathMultiline { paths: view.highlight }
                }
                M.ViewPath {
                    surface: art; ink: root.guide
                    PathMultiline { paths: view.dimensions.ticks }
                }
            }
            M.NorthSign {
                enabled: false
                x: view.north ? view.north.x - side/2 : 0
                y: view.north ? view.north.y - side/2 : 0
                scale: view.north ? 2 * view.north.radius / side : 1
                north: view.north ? view.north.angle : 0
                ink: view.lit === "params.azimuth" ? Theme.colors.overlay.pick : Theme.colors.overlay.ink
            }
            M.MeasurePills {
                id: measures
                anchors.fill: parent
                pills: view.dimensions.pills.map(p => Object.assign({}, p, {lit: p.key === view.lit}))
                colours: ({label_bg: Qt.tint(root.paper, Theme.colors.overlay.glass),
                           label_fg: Theme.colors.overlay.ink, sel: Theme.colors.overlay.pick})
                tapToEdit: true
                pillPrefix: "typicalPill_"
                fieldName: "typical_measure"
                accept: (key, text) => root.backend.commit(key, text)
            }
        }
    }
}
