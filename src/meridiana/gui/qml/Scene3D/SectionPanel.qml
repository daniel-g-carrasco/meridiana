pragma ComponentBehavior: Bound
import QtQuick

Rectangle {
    id: root
    required property SectionBox box
    required property var styleTokens
    required property Component button
    required property Component numberField
    required property var words
    readonly property bool rotate: box.tool === "rotate"
    readonly property bool edge: !rotate && box.edgeMode
    readonly property real degrees: rotate ? (box.turn ? box.angle : box.typedAngle) : box.preview?.angle ?? 0
    readonly property int axis: rotate || edge ? box.turnAxis : box.preview?.side ?? box.side
    readonly property int gap: styleTokens.space.XS
    readonly property int pad: styleTokens.space.S
    readonly property int control: styleTokens.size.CONTROL
    color: styleTokens.colors.panel
    border.color: styleTokens.colors.line
    radius: styleTokens.radius.CONTROL
    width: Math.max(0, Math.min(parent.width - 2*pad, options.implicitWidth + 2*pad))
    height: options.height + 2*pad
    anchors.bottom: parent.bottom
    anchors.bottomMargin: pad
    anchors.horizontalCenter: parent.horizontalCenter
    MouseArea { anchors.fill: parent; hoverEnabled: true }

    component Choice: SceneChoice { button: root.button }
    component Caption: Text {
        color: root.styleTokens.colors.text
        font.family: root.styleTokens.fontFamily
        font.pixelSize: root.styleTokens.text.label.size
        height: root.control
        verticalAlignment: Text.AlignVCenter
    }
    Flow {
        id: options
        x: root.pad; y: root.pad
        width: Math.max(0, root.parent.width - 4*root.pad)
        spacing: root.gap
        enabled: !root.box.turn
        Choice {
            visible: !root.rotate
            name: "alignFace"; label: root.words.face
            selected: !root.edge
            onChosen: root.box.edgeMode = false
        }
        Choice {
            visible: !root.rotate
            name: "alignEdge"; label: root.words.edge
            selected: root.edge
            onChosen: root.box.edgeMode = true
        }
        Caption { visible: root.edge; text: root.words.axis }
        Repeater {
            model: root.rotate || root.edge ? 3 : 0
            delegate: Choice {
                required property int index
                name: "axis" + label; label: "XYZ"[index]
                selected: root.box.turnAxis === index
                onChosen: root.box.selectAxis(index)
            }
        }
        Repeater {
            model: root.rotate ? [1,5,15] : []
            delegate: Choice {
                required property int modelData
                name: "snap" + modelData; label: modelData + "°"
                selected: root.box.turnStep === modelData
                onChosen: root.box.turnStep = modelData
            }
        }
        Loader {
            id: input
            active: root.rotate
            visible: active
            width: root.control * 4
            sourceComponent: root.numberField
            onLoaded: {
                item.objectName = "angleInput"
                item.unit = "°"
                item.stepSize = Qt.binding(() => root.box.turnStep)
                item.accepted.connect(() => root.box.applyAngle(root.box.typedAngle))
            }
            readonly property real typed: item?.acceptableInput ? item.currentValue : 0
            onTypedChanged: root.box.typedAngle = typed
        }
        Choice {
            visible: root.rotate
            name: "applyAngle"; label: root.words.apply
            enabled: root.box.typedAngle !== 0
            onChosen: root.box.applyAngle(root.box.typedAngle)
        }
        Caption { visible: !root.rotate; text: root.words.side }
        Choice {
            visible: !root.rotate && !root.edge
            name: "sideAuto"; label: root.words.autoSide
            selected: root.box.side < 0
            onChosen: root.box.side = -1
        }
        Repeater {
            model: root.rotate ? 0 : 3
            delegate: Choice {
                required property int index
                visible: !root.edge || index !== root.box.turnAxis
                name: "side" + label; label: "XYZ"[index]
                selected: root.box.side === index || (root.edge && root.box.side < 0
                    && index === (root.box.turnAxis+1)%3)
                onChosen: root.box.side = index
            }
        }
        Choice {
            visible: !root.rotate
            name: "alignInvert"; label: root.words.invert
            selected: root.box.inverted
            onChosen: root.box.inverted = !root.box.inverted
        }
        Choice {
            visible: !root.rotate && !root.edge
            name: "orientOnly"; label: root.words.orient
            selected: !root.box.placeFace
            onChosen: root.box.placeFace = false
        }
        Choice {
            visible: !root.rotate && !root.edge
            name: "atPoint"; label: root.words.place
            selected: root.box.placeFace
            onChosen: root.box.placeFace = true
        }
        Caption {
            objectName: "sectionAngle"
            width: Math.max(implicitWidth, root.control*3)
            horizontalAlignment: Text.AlignHCenter
            font.bold: true
            text: !root.rotate && !root.box.preview ? "" :
                "XYZ"[root.axis] + "  " + (root.degrees >= 0 ? "+" : "")
                + root.degrees.toLocaleString(Qt.locale(), 'f', 2) + "°"
        }
    }
}
