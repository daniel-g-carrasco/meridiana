pragma Singleton
import QtQuick
import Meridiana.Theme

QtObject {
    signal popupOpening(var next)
    readonly property real inset: Theme.layout.PAD
    readonly property var pageSize: ({properties: {width: 380, height: 700}})
    readonly property real pageLeast: Theme.size.READING
    readonly property var dialogSize: ({message: {width: 640}, compare: {width: 900, height: 660},
        file: {shortcuts: [640, 560], update: [520, 0], report_bug: [680, 640], about: [600, 0], other: [560, 0]}})

    // The first line's painted middle, also for a wrapped caption or a replacement contentItem.
    // baselineOffset belongs to the live text, so its padding and vertical alignment are included.
    function firstLineMiddle(words) {
        const width = words.width - (words.leftPadding || 0) - (words.rightPadding || 0)
        const ink = Theme.textBlockInk(words.text, width, words.textStyle, words.condensed || false)
        return words.y + words.baselineOffset + (ink.top + ink.firstBottom) / 2
    }
    function textMiddleOffset(words) {
        const ink = Theme.textBlockInk(words.text, words.width, words.textStyle, words.condensed)
        return words.baselineOffset + (ink.top + ink.bottom) / 2
    }
    readonly property real viewButton: Theme.size.CONTROL
    readonly property real viewPlainWidth: viewButton    // SceneToolbar uses the same square as ToolButton.
    readonly property real viewArrow: Theme.space.XL
    // A row command and its split variant share the same leading square.
    // In a table the compact tools leave air above and below their hit target.
    readonly property real rowButtonMargin: Theme.space.XXS
    readonly property real rowButtonSide: Theme.icon.CONTROL + 2 * Theme.space.XS
    function rowButtonHeight(rowHeight) {
        return Math.max(0, Math.min(rowButtonSide, rowHeight - 2 * rowButtonMargin))
    }
    function rowCommandWidth(available) {
        return Math.max(0, Math.min(rowButtonSide, available - viewArrow))
    }
    function rowButtonTop(rowHeight) { return (rowHeight - rowButtonHeight(rowHeight)) / 2 }
    readonly property real fieldInset: Theme.space.M + 2
    // A common value column, independent of the caption and of the length of the value.
    function labelColumn(width) { return Math.round(Math.min(width, Theme.size.READING) * 0.39) }
    function numericKind(kind) { return ["number", "money", "percent"].includes(kind) }
    readonly property int arrowDepth: 4
    // Software clips in whole logical pixels, even at 2x. Snap shared edges, never
    // the two neighbours' heights independently, so the stem cannot skip a scanline.
    function movingEdge(offset, progress) {
        return progress >= 1 ? offset : Math.round(offset * progress)
    }
    readonly property real branchLine: 1.5
    readonly property real chevronBox: 20
    // Meet the centre of the round join of control:chevron-down (controls.py).
    function branchTop(box) { return (box.height - chevronBox) / 2 + chevronBox * 12.5 / 20 }
    readonly property color treeInk: Theme.colors.muted
    readonly property real clipboardSize: Theme.icon.CONTROL
    readonly property var previewForm: ({formWidth: 350, previewWidth: 390, stackedBelow: 600, previewHeight: 340})
    readonly property real previewDialogWidth: previewForm.formWidth + previewForm.previewWidth + Theme.space.S + 2 * dialogPad
    readonly property real dialogPad: Theme.space.XL
    readonly property real dialogGap: Theme.space.M
    readonly property real dialogButtonGap: Theme.space.M
    readonly property real dialogEdge: 16
    readonly property real dialogHold: 2 * Theme.size.CONTROL
    readonly property real dialogGrip: Theme.space.S
    readonly property var dialogLeast: ({width: dialogWidth.narrow, body: 3 * Theme.size.CONTROL})
    readonly property real workPhase: 200
    readonly property real progressThread: Theme.line.FOCUS
    readonly property real progressGap: Theme.space.XS
    readonly property var dialogWidth: ({narrow: 420, normal: 560, wide: 720, page: 1200})
    readonly property real scrollLane: Theme.size.SCROLLBAR
    readonly property real scrollGap: Theme.space.XXS
    // GTK 4 GtkScrolledWindow (surface units), GtkEventControllerScroll (velocity history).
    readonly property bool linux: !!wheelClock && wheelClock.linux
    readonly property bool touchpad: linux && !!wheelClock && wheelClock.touchpad
    readonly property real touchpadScale: touchpad ? 2.5 : 1
    readonly property int touchpadHistory: linux ? 150 : coastWithin
    readonly property Component scrollingMaker: Component { Scrolling { } }
    function watchTouchpad(view) {
        if (linux) return scrollingMaker.createObject(view, {flickable: view, touchpadOnly: true})
        return null
    }
    // R654, R741: how far a notch of the wheel (15 degrees) scrolls every area (Scrolling.qml): the system's lines a
    // notch (Windows' setting, 3 by default) times wheelLine, what Qt's Flickable did over its content (measured
    // 15/11/2026 and 22/11/2026, Qt 6.12: 72 px at 3 lines, 96 px at 4 on Daniel's PC)
    readonly property real wheelLine: 24
    readonly property real wheelNotch: Qt.styleHints.wheelScrollLines * wheelLine
    // R741: the slowing down after a flick and after the touchpad's fingers leave, px/s², and the fastest flick, px/s
    // (Qt's own, measured 22/11/2026); the fingers go on only if they moved in the last coastWithin ms at
    // coastMinimum px/s at least (stopped, then lifted: the content stays)
    readonly property real flickDeceleration: 1500
    readonly property real flickMaximum: 2500
    readonly property real coastWithin: 100
    readonly property real coastMinimum: 100
    // R752: the coast after the touchpad's fingers slows down as GTK's (gtkscrolledwindow.c, DECELERATION_FRICTION):
    // the speed falls as e^(-coastFriction t), the content goes speed / coastFriction further and seems still after
    // about 1.5 s (measured against GTK 4 on lucciola, 22/11/2026: 0.21, 0.47, 0.64, 0.84, 0.96 of the way at 57, 157,
    // 257, 457, 785 ms; e^(-4t) gives 0.20, 0.47, 0.64, 0.84, 0.96)
    readonly property real coastFriction: 4
    readonly property real titleLine: inset
    readonly property real titleGap: inset
    readonly property real headPad: inset
    readonly property real cardMargin: Theme.space.L + Theme.line.HAIR
    // The title bars of the cards (Daniel 18/12/2026: «direi 8», «8 geometrico», then «le barre del titolo, qualsiasi
    // elemento contengano, che sia testo, dei tasti, linguette, ecc, devono avere le stesse dimensioni, e da tutti gli
    // elementi ci devono essere gli stessi spazi»): every bar headBar high, a control's height with headInset above
    // and under it; every thing in it a control high, the first and the last headInset from the sides, headGap between
    // two (CardLayout). The rows under a bar stand headInset under it; the foot's row the same over its line.
    // The measure of the tests reads them from the card (tests/casa/_geometry.py, head_margins).
    readonly property real headInset: Theme.space.M
    readonly property real headGap: Theme.space.M
    readonly property real headBar: Theme.size.CONTROL + 2 * headInset
    // every bar's thumb (ScrollBar): at rest and under the pointer. GNOME (libadwaita 1.8) has 3 and 8 px: 4 keeps
    // the thumb on whole pixels, the same air at its two sides, in the 10 px lane and in a card's margin (R704)
    readonly property real marginThumb: Theme.space.XS
    readonly property real marginThumbHover: Theme.space.M
    readonly property real panelGap: Theme.space.S
    readonly property real heldShare: 1 / 4
    readonly property real menuPad: Theme.space.XS
    readonly property real menuItemRadius: Theme.radius.INNER
    readonly property real menuItemPadV: Theme.space.S
    readonly property real menuInset: Theme.space.L
    readonly property real menuItemPadH: menuInset - menuPad
    // a row of a tree or a list (20/11/2026): a menu entry's shape, menuPad in from the sides with its radius, chosen
    // in select_bg and lit in hover under the pointer; the tables keep their band across the columns
    readonly property real rowInset: menuPad
    // The edges (Daniel 21/11/2026, Quotario's Categories: «grossi problemi ad avere margini simmetrici e armonizzati...
    // armonizziamoli e centralizziamoli»), one rule for every card, panel and page: what a body holds stands on its two
    // lines, cardMargin in from the border: a field, a button, the lit row of a list or a tree without a frame of its
    // own (rowGround). In a row the words and the marks start rowPad in from its ground, the figures end rowPad before
    // it. A bar scrolls beside what it scrolls, never over it: in the card's margin for a body without a frame
    // (ScrollBar.inMargin), in its lane (scrollLane) inside a frame, scrollBreath past the last column of a table.
    // Every lane of a bar takes the ground of the band beside it (a table's heading, its totals): never a strip of the
    // content's ground inside a band (tests/casa/test_lanes_ground.py).
    readonly property real rowPad: rowInset + Theme.space.S
    // Inner gradients for scrolling edges (EdgeFades). Level 0 keeps the base libadwaita tint and depth.
    // Levels 1 and 2 make the gradient more visible (Daniel 21/11/2026).
    property int shadeLevel: 1
    // an edge of the workbench or a divider is being dragged (Shell/Workbench.qml): what costs and does not follow the
    // width by itself (a DataTable's heights and wrapped texts) waits for the release
    property bool resizing: false
    readonly property real shadeStrength: [1, 1.8, 2.6][shadeLevel]
    readonly property real shadeDepth: [4, 6, 8][shadeLevel]
    readonly property real scrollBreath: Theme.space.S
    function rowGround(framed) { return framed ? rowInset : 0 }
    readonly property real rowRadius: menuItemRadius
    function rowFill(chosen, hovered, enabled) {
        return chosen ? Theme.colors.select_bg : hovered && enabled ? Theme.colors.hover : "transparent"
    }
    readonly property real menuCheck: Theme.space.L
    readonly property real menuColumnGap: Theme.space.XXL
    readonly property real menuWide: 620
    readonly property real menuTall: 420
    readonly property real reboundReach: Theme.space.L
    readonly property int growLines: 6
    readonly property real viewMark: 20
    readonly property real helpMark: 20
    readonly property real focusGrow: 6
    readonly property real pixelEpsilon: 1 / 64
    readonly property real helpBubble: 264
    readonly property real helpExamples: 420
    // a note on a thing of the window (NotePopup): a little wider than the help, for a few lines of writing
    readonly property real noteBubble: 320
    readonly property real helpFoot: Theme.space.XS
    readonly property int helpLines: 8
    readonly property real pointer: 10
    readonly property real toolPad: Theme.space.XS + 1
    readonly property int tipEnter: 90
    readonly property int tipExit: 60
    readonly property int tipDelay: 700
    readonly property real tipRight: 2
    readonly property real tipBelow: 21
    readonly property real tipAbove: 4
    readonly property real tipEdge: Theme.space.S
    readonly property real tipGap: Theme.space.XS
    // The scene position of a view's scrolled content, without its vertical scroll: a row's own place in the content
    // added to it gives the row's place in the scene, whose fractions TreeBranch snaps (one walk per view)
    function scrollBase(content) {
        let left = content ? content.x : 0, top = 0
        for (let item = content ? content.parent : null; item; item = item.parent) { left += item.x; top += item.y }
        return Qt.point(left, top)
    }
    function pixelSnap(scene, local, dpr) {
        return (Math.round((scene + local) * dpr) - scene * dpr) / dpr
    }
    function textBaseline(height, metrics, dpr) {
        const ratio = dpr > 0 ? dpr : 1
        return Math.round((height + metrics.tightBoundingRect("H").height) / 2 * ratio) / ratio
    }
    function besidePointer(at, width, height, room) {
        let x = at.x + tipRight, y = at.y + tipBelow
        if (x + width > room.x + room.width - tipEdge) x = at.x - tipRight - width
        if (y + height > room.y + room.height - tipEdge) y = at.y - tipAbove - height
        x = Math.max(room.x + tipEdge, Math.min(x, room.x + room.width - tipEdge - width))
        y = Math.max(room.y + tipEdge, Math.min(y, room.y + room.height - tipEdge - height))
        return Qt.point(x, y)
    }
    function besideMenu(frameAt, frameWidth, width, height, room) {
        let x = frameAt.x + frameWidth + tipGap
        if (x + width > room.x + room.width - tipEdge) x = frameAt.x - tipGap - width
        x = Math.max(room.x + tipEdge, Math.min(x, room.x + room.width - tipEdge - width))
        const y = Math.max(room.y + tipEdge, Math.min(0, room.y + room.height - tipEdge - height))
        return Qt.point(x, y)
    }
    function roomOf(item, clipped) {
        let room = null
        for (let node = item; node; node = node.parent) {
            if (!(node.parent === null || (clipped && node.clip))) continue
            const corner = item.mapFromItem(node, 0, 0), next = Qt.rect(corner.x, corner.y, node.width, node.height)
            if (!room) { room = next; continue }
            const left = Math.max(room.x, next.x), top = Math.max(room.y, next.y)
            room = Qt.rect(left, top, Math.max(0, Math.min(room.x + room.width, next.x + next.width) - left),
                           Math.max(0, Math.min(room.y + room.height, next.y + next.height) - top))
        }
        return room || Qt.rect(0, 0, item.width, item.height)
    }
    function words(text) {
        return String(text || "").replace(/&(?!&)/g, "").replace(/[\s.…:]+$/u, "").replace(/\s+/g, " ").trim().toLocaleLowerCase()
    }
    function tipAdds(tip, shown, cut) {
        return words(tip) !== "" && (cut === true || words(tip) !== words(shown))
    }
}
