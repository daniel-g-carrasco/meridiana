import QtQuick
import Meridiana.Theme

// R741 (Daniel 22/11/2026: «lo scrolling nel report è troppo lento. È normale inoltre che non abbia inerzia?», on Linux
// with the touchpad): the one way every area that scrolls answers the wheel, the touchpad and the finger, made by
// M.ScrollBar for its list (so every list, table, page and panel with a bar has it), as the native programs of Windows
// and GNOME do:
// - a notch of the wheel goes ControlMetrics.wheelNotch in a short glide (Theme.motion.FAST); notches that follow add
//   to where the glide is going;
// - the touchpad's pixels move the content at once, one to one (Qt's Flickable lost the first ones of every gesture
//   and moved 71 px for 120 of the fingers, measured 22/11/2026); when the fingers leave (the end of the gesture) the
//   content goes on at the speed it had and slows down as a flick does (ControlMetrics.flickDeceleration), unless the
//   system already sends its own: macOS's momentum phase; Windows' precision touchpad, whose own inertia is in the
//   stream that backend/touchpad.WindowsTouchpad ends WINDOWS_STREAM_MS after its last step, later than coastWithin;
// - a finger or a pen drags it, the Flickable's own flick with the same deceleration;
// - with less motion: no glide, no going on after the fingers, no flick;
// - at the top or the bottom (R530, Daniel 07/11/2026: «quando si arrivava al fondo di un qualsiasi scrolling, c'era
//   una sorta di rimbalzo»): a little overshoot, ControlMetrics.reboundReach in Theme.motion.FAST, and back in
//   Theme.motion.NORMAL, on a Translate of the content only (the bar and the fades stay where they are).
// The handler takes the event: the Flickable's own wheel never runs. At an end the event goes on to an area around.
WheelHandler {
    id: root
    property Flickable flickable: null
    readonly property bool scrolls: !!flickable && flickable.contentHeight > flickable.height + 1
    readonly property bool sideways: !!flickable && flickable.contentWidth > flickable.width + 1
    readonly property real top: flickable ? flickable.originY : 0
    readonly property real end: flickable ? flickable.originY + flickable.contentHeight - flickable.height : 0
    // where the content is going (the glide's or the coast's end), and whether it is still going
    readonly property real going: glide.running ? glide.to : coasting.running ? coasting.to : flickable ? flickable.contentY : 0
    readonly property bool running: glide.running || coasting.running
    readonly property string motion: glide.running ? "glide" : coasting.running ? "coast" : ""
    // the content was moved by the wheel or the touchpad, towards `to` (a list that followed the Flickable's own
    // movement, Meridio's conversation, the report's jump to a page, hears it here)
    signal scrolled(real to)
    target: null
    // a list with nothing to scroll lets the event go on (to the field or the list it stands in)
    blocking: scrolls || sideways
    acceptedDevices: PointerDevice.Mouse | PointerDevice.TouchPad
    property Translate shift: Translate { objectName: "reboundShift" }
    property int bounces: 0
    // the touchpad's speed, px/s: the pixels of the last coastWithin ms over the time they took. R751: not event by
    // event, since Wayland hands a busy window its events in bursts (the Plant panel with the Inverter open) and a
    // burst read one by one made 1 ms steps, a speed of thousands and a coast as long as the panel
    property real speed: 0
    property var _samples: []
    // R752: the time the system stamped on the event being delivered (backend/wheel_clock.py), else ours: the events
    // a busy window gets together carry the times of the fingers
    function clock() { const t = wheelClock ? wheelClock.time : 0; return t > 0 ? t : Date.now() }
    function sample(delta) {
        const now = clock(), recent = _samples.filter(s => now - s.t <= ControlMetrics.coastWithin)
        recent.push({t: now, d: delta})
        _samples = recent
        const span = now - recent[0].t
        let way = 0
        for (let i = span >= 16 ? 1 : 0; i < recent.length; i++) way += recent[i].d
        speed = way * 1000 / Math.max(16, span)
    }
    function kick(direction) {
        if (root.reach.running || Theme.reducedMotion) return
        root.reach.direction = direction
        bounces++
        root.reach.restart()
    }
    // the area that scrolls around this one: what this one can no longer move (at its end) moves it, as natively
    function outer() {
        for (let p = flickable ? flickable.parent : null; p; p = p.parent)
            if (p.contentY !== undefined && p.contentItem)
                for (const c of p.contentItem.data) if (c !== root && c.take !== undefined) return c
        return null
    }
    // One event of the wheel or the touchpad: true when an area took it.
    function take(event) {
        const view = flickable
        if (!view) return false
        if (event.phase === Qt.ScrollBegin) { stop(); speed = 0; _samples = []; return true }
        if (event.phase === Qt.ScrollEnd) { coast(); return true }
        if (event.phase === Qt.ScrollMomentum) { speed = 0; _samples = [] }   // the system goes on by itself
        const unit = ControlMetrics.wheelNotch / 120
        // R752: an event of a gesture (a phase) moves by its pixels only. Qt on Wayland rounds each event's pixels and
        // carries the rest to the next one: a slow gesture has events of 0 px with only their angle, which read as a
        // wheel's moved the content again for the fraction the next pixels carry (2.7 times the fingers, measured with
        // the touchpad on lucciola 22/11/2026)
        const gesture = event.phase !== Qt.NoScrollPhase
        const across = event.pixelDelta.x !== 0 ? -event.pixelDelta.x : gesture ? 0 : -event.angleDelta.x * unit
        if (across !== 0 && sideways)                               // sideways: at once, as Qt did
            view.contentX = Math.max(view.originX, Math.min(view.originX + view.contentWidth - view.width,
                                                            view.contentX + across))
        const pixels = event.pixelDelta.y !== 0
        // a notch is a mouse's wheel; smaller angles without pixels are a precision touchpad's, moved at once
        const notch = !pixels && event.phase === Qt.NoScrollPhase && Math.abs(event.angleDelta.y) % 120 === 0
        const delta = pixels ? -event.pixelDelta.y : gesture ? 0 : -event.angleDelta.y * unit
        if (delta === 0) return (across !== 0 || gesture) && (scrolls || sideways)
        // R752: fingers on the touchpad again while our coast goes: it stops where the content is. Qt Quick hands the
        // handler no ScrollBegin without pixels, and the first step went from the coast's end (56-221 px in a frame)
        if (gesture && coasting.running) { coasting.stop(); speed = 0; _samples = [] }
        const from = going
        if (!scrolls || (delta < 0 && from <= top) || (delta > 0 && from >= end)) {
            const around = outer()
            if (scrollLog) scrollLog.take(view, {phase: event.phase, delta: delta, from: from, how: around ? "outer" : "edge"})
            if (around) return around.take(event)
            if (scrolls) { stop(); kick(delta < 0 ? 1 : -1) }
            return scrolls
        }
        const to = Math.max(top, Math.min(end, from + delta))
        // a touchpad's pixels during a notch's glide go on with it (R751: they jumped to the glide's end)
        if ((notch || glide.running) && !Theme.reducedMotion) {
            view.cancelFlick(); coasting.stop()
            glide.stop(); glide.from = view.contentY; glide.to = to; glide.start()
        } else {
            stop()
            view.contentY = to
        }
        if (event.phase === Qt.ScrollUpdate) sample(delta)
        if (scrollLog) scrollLog.take(view, {phase: event.phase, delta: delta, from: from, to: to, speed: speed,
                                             how: glide.running ? "glide" : "set", y: view.contentY})
        scrolled(to)
        return true
    }
    function stop() { glide.stop(); coasting.stop(); if (flickable) flickable.cancelFlick() }
    // the fingers left: the content goes on at their last speed and slows down as GTK's (R752,
    // ControlMetrics.coastFriction: v / k further, still after about 1.5 s; before, an even slowing down of v²/2a
    // capped at a screen ended in 0.5 s). Not the Flickable's flick(): after it the list stayed «moving». No coast of
    // ours when the system gives its own (macOS's momentum; Windows' precision touchpad, whose steps go on and whose
    // end comes WINDOWS_STREAM_MS later, past coastWithin) nor when the fingers had stopped. At an edge it slows down
    // to a stop there, from the fingers' speed, in less time.
    function coast() {
        const now = clock()
        const moving = _samples.some(s => now - s.t <= ControlMetrics.coastWithin)
                       && Math.abs(speed) >= ControlMetrics.coastMinimum
        const v = Math.min(ControlMetrics.flickMaximum, Math.abs(speed)), k = ControlMetrics.coastFriction
        const way = Math.sign(speed)
        if (scrollLog) scrollLog.coast(flickable, {moving: moving, v: v * way, samples: _samples.length})
        speed = 0; _samples = []
        if (!moving || Theme.reducedMotion || !scrolls) return
        // R752: as GTK, v / k further on e^(-kt) (OutExpo is 1 - 2^(-10 t/T): k = 10 ln 2 / T), as far as the edge, where
        // it arrives at the fingers' speed on the same curve, shorter
        const to = Math.max(top, Math.min(end, flickable.contentY + way * v / k))
        const left = Math.abs(to - flickable.contentY)
        if (left < 1) return
        coasting.from = flickable.contentY; coasting.to = to
        coasting.duration = Math.round(1000 * 10 * Math.LN2 * Math.min(1 / k, left / v))
        coasting.start()
        if (scrollLog) scrollLog.coast(flickable, {from: coasting.from, to: to, ms: coasting.duration})
        scrolled(to)
    }
    onWheel: event => { event.accepted = take(event) }
    property NumberAnimation glide: NumberAnimation { target: root.flickable; property: "contentY"
        duration: Theme.reducedMotion ? 0 : Theme.motion.FAST; easing.type: Theme.motion.EASE }
    property NumberAnimation coasting: NumberAnimation { target: root.flickable; property: "contentY"
        easing.type: Theme.motion.EASE_COAST }
    property SequentialAnimation reach: SequentialAnimation {
        property int direction: 1
        NumberAnimation { target: root.shift; property: "y"; to: root.reach.direction * ControlMetrics.reboundReach
            duration: Theme.motion.FAST; easing.type: Theme.motion.EASE }
        NumberAnimation { target: root.shift; property: "y"; to: 0; duration: Theme.motion.NORMAL; easing.type: Theme.motion.EASE }
    }
    property Transition rebound: Transition {
        NumberAnimation { properties: "x,y"; duration: Theme.motion.NORMAL; easing.type: Theme.motion.EASE }
    }
    function attach() {
        if (!flickable) return
        flickable.boundsBehavior = Flickable.DragAndOvershootBounds
        flickable.boundsMovement = Flickable.FollowBoundsBehavior
        flickable.rebound = rebound
        flickable.flickDeceleration = Qt.binding(() => ControlMetrics.flickDeceleration)
        flickable.maximumFlickVelocity = Qt.binding(() => Theme.reducedMotion ? 0 : ControlMetrics.flickMaximum)
        const content = flickable.contentItem
        const list = []
        for (let i = 0; i < content.transform.length; i++) list.push(content.transform[i])
        if (list.indexOf(shift) < 0) { list.push(shift); content.transform = list }
        if (scrollLog) scrollLog.watch(root, flickable)            // R752: the diagnostic log, when it is on
    }
    Component.onCompleted: attach()
}
