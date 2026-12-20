# SPDX-License-Identifier: GPL-3.0-or-later
"""The title bars, measured on a live window (Daniel 18/12/2026: «le barre del titolo, qualsiasi elemento contengano,
che sia testo, dei tasti, linguette, ecc, devono avere le stesse dimensioni, e da tutti gli elementi ci devono essere
gli stessi spazi»). Every bar ControlMetrics.headBar high; every thing in it a control high and headInset under the
bar's top; the first and the last headInset from the sides, headGap between two; the foot's row headInset from its
line, the right and the bottom. The numbers are read from the card. Logical pixels, compared in device pixels within
half a pixel.

One module a host adopts as it is, with tools/impronte.py (Meridiana measures its own bars with it): it needs only the
command geometry beside it and the kit's reader of class names."""
import itertools

import _setup

from ._command_geometry import scene_box as bounds

# what a test reads of a meta-object, never through item.metaObject() (tests/casa/test_meta_objects.py)
class_name = _setup.shared('gui.backend.surface').class_name
CONTAINERS = ('QQuickRow', 'QQuickRowLayout', 'QQuickFlow')


def visible(item):
    if item.isVisible():
        yield item
        for child in item.childItems():
            yield from visible(child)


def ancestors(item):
    while item:
        yield item
        item = item.property('parent')


def card_name(card):
    return next((i.objectName() for i in ancestors(card) if i.objectName() and not i.objectName().startswith('surface')),
                card.property('title') or 'card')


def bar_things(row):
    """The things of a bar's row, each a box: what a container (a Row, a RowLayout) holds, at any depth."""
    found = []
    for child in sorted(row.childItems(), key=lambda i: i.x()):
        if not child.isVisible() or child.width() <= 0 or child.height() <= 0 or child.opacity() == 0:
            continue
        if child.inherits('QQuickMouseArea'):
            continue
        if class_name(child).startswith(CONTAINERS) or (child.objectName() == '' and not child.inherits('QQuickControl')
                                                         and child.childItems() and not child.inherits('QQuickText')
                                                         and class_name(child).startswith('QQuickItem')):
            found.extend(bar_things(child))
        else:
            found.append(child)
    return found


def bar_rows(things, x, y, right, under, inset, gap, control):
    """[(kind, actual, expected)] of one bar from x to right, from y to under: its height, each box, the sides, the
    gaps. Also for a bar that is not a card's (a host's own band of tabs)."""
    things = sorted(things, key=lambda i: bounds(i)[0])
    if not things:
        return []
    boxes = [bounds(i) for i in things]
    rows = [('bar', [under - y], [inset + control + inset])]
    for _left, top, _end, foot in boxes:
        rows.append(('bar-thing', [top - y, foot - top], [inset, control]))
    rows.append(('bar-sides', [boxes[0][0] - x, right - boxes[-1][2]], [inset, inset]))
    if len(boxes) > 1:
        rows.append(('bar-gaps', [b[0] - a[2] for a, b in itertools.pairwise(boxes)], [gap] * (len(boxes) - 1)))
    return rows


def head_margins(card, design=None):
    """The title bar of a card (ControlMetrics, read from the card): every thing of the bar a control high, headInset
    under the card's top and over the bar's foot, the first and the last headInset from the sides, headGap between two;
    what is under the bar (a row of the head, the seam, the body) headInset under it, so every bar is headBar high. The
    foot's row headInset from its line, the right and the bottom. In logical pixels: [(kind, actual, expected)]."""
    inset, gap, control = card.property('headInset'), card.property('headGap'), card.property('controlHeight')
    x, y, right, bottom = bounds(card)
    head = card.property('headRow').property('parent')
    stack = next(i for i in card.childItems() if class_name(i).startswith('QQuickColumn'))
    seam = next(i for i in card.childItems() if i.objectName() == 'cardSeam')
    body = card.property('bodyItem')
    if not (head.height() or stack.height()):
        return []
    limit = bounds(seam)[1] if card.property('flush') else bounds(body)[1]
    if head.height():
        things = bar_things(head)
        rows_under = [i for i in visible(stack) if i is not stack and i.height() > 0]
        under = bounds(stack)[1] if stack.height() and rows_under else limit
    else:
        # a head without a title: its first row is the bar (Quotario's search)
        first = next((i for i in visible(stack) if i is not stack and i.height() > 0
                      and not class_name(i).startswith('QQuickColumn')), None)
        things = bar_things(first) if first is not None and class_name(first).startswith(CONTAINERS) else (
            [first] if first is not None else [])
        under = limit if first is None or bounds(stack)[3] - bounds(first)[3] < 1 else bounds(first)[3] + inset
    rows = bar_rows(things, x, y, right, under, inset, gap, control)
    if not rows:
        return rows
    foot = next((i for i in card.childItems() if class_name(i).startswith('QQuickRow') and i.property('shown')), None)
    line = next((i for i in card.childItems() if i is not seam and class_name(i).startswith('QQuickRectangle')
                 and i.height() > 0 and foot is not None and abs(bounds(i)[3] + inset - bounds(foot)[1]) < 20), None)
    if foot is not None and foot.width() > 0:
        _, fy, fr, fb = bounds(foot)
        above = fy - bounds(line)[3] if line is not None else inset
        rows.append(('foot', [above, right - fr, bottom - fb], [inset] * 3))
    return rows


def record(window, kind, name, actual, expected, box):
    """One measure in device pixels, as the records of _geometry.measure(): {kind, name, actual, expected, box, ok}."""
    dpr = window.devicePixelRatio()
    actual = [round(v * dpr, 3) for v in actual]
    expected = [round(v * dpr, 3) for v in expected]
    return {'kind': kind, 'name': name, 'actual': actual, 'expected': expected, 'box': [round(v * dpr) for v in box],
            'ok': all(abs(a - b) <= .5 for a, b in zip(actual, expected, strict=True))}


def head_records(window, design=None):
    """Every bar of every card shown in the window (head_margins), as the records of _geometry.measure()."""
    records = []
    for seam in visible(window.contentItem()):
        if seam.objectName() != 'cardSeam':
            continue
        card = seam.property('parent')
        if card.property('bare') or not card.width() or card.opacity() == 0:
            continue
        for kind, actual, expected in head_margins(card):
            records.append(record(window, kind, card_name(card), actual, expected, bounds(card)))
    return records
