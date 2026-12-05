import QtQuick

// «Later, if I am still there»: what an element asks to do at the next turn of the events. An object that is the
// element's own, so it goes with the element and what was asked goes with it. The one Qt.callLater of the kit is here,
// on this object's own signal: Qt keeps the object with the call and skips it, saying nothing, once the object is gone.
// A function given to Qt.callLater outlives its element instead: an anonymous one runs in a context already gone and
// Qt says «ReferenceError ... during delayed function evaluation» (27/11/2026: a tooltip destroyed as a modal window
// came). Asked several times in one turn it runs once, at the place of the last ask, with what else was asked in the
// turn: Qt.callLater's own timing. A Timer of interval 0 was its first form: it rides on Qt's animation clock, and in
// Quotario's bill of 1,002 items each frame took seconds after a row was placed with it (28/11/2026).
//     Later { id: tidy; onTriggered: root.tidyUp() }          tidy.ask()
// In a Popup, whose children are its content:  property Later tidy: Later { onTriggered: root.tidyUp() }
// No element of the kit calls Qt.callLater itself (tests/casa/test_later.py).
QtObject {
    id: later
    signal triggered()
    function ask() { Qt.callLater(later.triggered) }
}
