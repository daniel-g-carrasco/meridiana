.pragma library
// One answer per right press, shared by every ContextTap of the program: the handlers of a press are told from the
// topmost item down, so the first one takes it, as Qt gives a QContextMenuEvent to the topmost item with a menu. The
// ContextTap that took it gives it back at the next turn of the events (its Later), when the press has reached every
// item; a press taken more than a second ago is over anyway (the ContextTap gone before its turn came).
var takenAt = 0

function take() {
    var now = Date.now()
    if (takenAt && now - takenAt < 1000)
        return false
    takenAt = now
    return true
}

function giveBack() {
    takenAt = 0
}
