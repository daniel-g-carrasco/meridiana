"""The title bars, measured on the live window (Daniel 18/12/2026: «le barre del titolo, qualsiasi elemento
contengano, che sia testo, dei tasti, linguette, ecc, devono avere le stesse dimensioni, e da tutti gli elementi ci
devono essere gli stessi spazi»), with the model's measure (tests/quick/_bar_geometry.py, the copy of app-template's
tests/casa/_bar_geometry.py in impronte/geometria.json): every bar of every card, and the bar of the results' tabs
(Charts/ResultsPage.qml, «result-head», not a card), which keeps a card's numbers under the same names. Logical
pixels, compared in device pixels within half a pixel."""
from quick._bar_geometry import bar_rows, bounds, card_name, record, visible
from quick._bar_geometry import head_records as card_records

__all__ = ['head_records', 'visible']


def results_head(head):
    """The bar of the results' tabs, between two lines across the card's section edge to edge: the same rule as a
    card's bar, from the section's sides, with the numbers the head keeps as a card does."""
    section = head.property('parent').property('parent')      # the charts' section, edge to edge of the card
    sx, _, sr, _ = bounds(section)
    _, hy, _, hb = bounds(head)
    things = [i for i in head.childItems() if i.isVisible() and i.width() > 0 and i.height() > 0 and i.opacity() > 0]
    return bar_rows(things, sx, hy, sr, hb, head.property('headInset'), head.property('headGap'),
                    head.property('controlHeight'))


def head_records(window):
    """Every bar of every card shown in the window, and the results' head, in device pixels:
    {kind, name, actual, expected, box, ok}."""
    records = card_records(window)
    for node in visible(window.contentItem()):
        if node.objectName() == 'result-head' and node.height() > 0:
            records.extend(record(window, kind, card_name(node), actual, expected, bounds(node))
                           for kind, actual, expected in results_head(node))
    return records
