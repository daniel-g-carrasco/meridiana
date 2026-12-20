import QtQuick

// A window has one independent popup. A submenu or a selector inside the
// current dialog needs its parent to stay alive. An unrelated tip never wins.
QtObject {
    id: guard
    required property var popup
    required property Item layer
    property bool tip: false
    property bool blocked: false
    property int veilsAtOpen: 0

    function inside(parent) {
        for (let item = parent; item; item = item.parent)
            if (item === popup.contentItem) return true
        return false
    }
    function dismiss() {
        if (tip) popup.held = true
        popup.close()
    }
    property Connections opening: Connections {
        target: guard.popup
        function onAboutToShow() {
            guard.blocked = false
            // A tip that cannot open must not displace a readable one.
            if (guard.tip && !guard.popup.mayOpen) return
            guard.veilsAtOpen = guard.veilCount()
            ControlMetrics.popupOpening(guard)
            if (guard.blocked && guard.popup.visible) guard.dismiss()
        }
        function onVisibleChanged() {
            if (!guard.popup.visible) guard.blocked = false
            else if (guard.blocked) guard.dismiss()
        }
    }
    property Connections others: Connections {
        target: guard.popup && guard.popup.visible ? ControlMetrics : null
        function onPopupOpening(next) {
            if (next === guard || guard.layer !== next.layer) return
            if (next.tip && !guard.tip) {
                next.blocked = true
                return
            }
            if (guard.inside(next.popup.parent)) return
            // A stray non-modal action cannot dismiss a confirmation.
            if (guard.popup.modal && !next.popup.modal) {
                next.blocked = true
                return
            }
            guard.dismiss()
        }
    }
    // A native modal window can also appear without a Casa opening signal.
    // Wait until Qt has finished changing the overlay before closing anything.
    function veilCount() {
        return layer ? layer.children.filter(child => child.objectName === "modalVeil").length : 0
    }
    property Connections modalWatch: Connections {
        target: guard.popup && guard.popup.visible && !guard.popup.modal ? guard.layer : null
        function onChildrenChanged() { if (guard.later) guard.later.ask() }
    }
    property Later later: Later {
        onTriggered: if (guard.popup && guard.popup.visible && guard.veilCount() > guard.veilsAtOpen) guard.dismiss()
    }
}