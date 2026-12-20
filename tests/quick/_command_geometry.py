# SPDX-License-Identifier: GPL-3.0-or-later
"""Scene rectangles of actual controls, in physical pixels, also usable by a host."""
from PySide6.QtCore import QPointF


def scene_box(item):
    point = item.mapToScene(QPointF())
    return point.x(), point.y(), point.x() + item.width(), point.y() + item.height()


def sample(window, item, kind, actual, expected):
    # QQuickItem.window() can tie the window wrapper to a short-lived delegate in PySide.
    scale = window.devicePixelRatio()
    actual, expected = ([round(scale * v, 4) for v in group] for group in (actual, expected))
    error = max(abs(a - b) for a, b in zip(actual, expected, strict=True))
    return {'name': item.objectName(), 'kind': kind, 'actual': actual, 'expected': expected,
                'box': [round(scale * v, 4) for v in scene_box(item)], 'error': error, 'ok': error <= .5}


def command_records(window, button, side=None):
    """Check all four hover edges even for non-square buttons with captions."""
    background = button.property('background')
    if background is not None:
        yield sample(window, button, 'hover', scene_box(background), scene_box(button))
    if side is not None:
        yield sample(window, button, 'square', [button.width(), button.height()], [side, side])


def shadow_records(window, view, top, bottom):
    left, start, right, end = scene_box(view)
    for shade, edge, index in ((top, start, 1), (bottom, end, 3)):
        rect = scene_box(shade)
        yield sample(window, shade, 'shadow', [rect[0], rect[index], rect[2]], [left, edge, right])
