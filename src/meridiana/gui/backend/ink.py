# SPDX-License-Identifier: GPL-3.0-or-later
"""Position small raster symbols using their visible ink."""

import json
from urllib.parse import unquote

from PySide6.QtGui import QFont, QImage, QPainter, QPainterPath

# Keep visible antialiasing and the second ink. The two-pixel margin retains
# softer antialiasing outside the measured rectangle and keeps its parity.
# 30% duotone is ink, but lighter edge pixels are antialiasing.
# Use the same definition for fixed-size and tightly cropped icons.
INK_ALPHA = 64
_COVERAGE = bytes(INK_ALPHA) + bytes([1]) * (256 - INK_ALPHA)


def ink_bounds(image):
    """Return the exclusive pixel bounds of the visible ink, when present."""
    mask = image.convertToFormat(QImage.Format.Format_Alpha8)
    width = mask.width()
    stride = mask.bytesPerLine()
    data = bytes(mask.constBits())
    pixels = b''.join(data[y:y + width] for y in range(0, len(data), stride)).translate(_COVERAGE)
    cols = [x for x in range(width) if b'\1' in pixels[x::width]]
    if not cols:
        return None
    return (cols[0], pixels.find(b'\1') // width,
            cols[-1] + 1, pixels.rfind(b'\1') // width + 1)


def paint_badge(painter, rect, payload, color):
    """Draw the badge's glyphs in the same raster as a pictogram."""
    text, family, pixels, weight, tabular = json.loads(unquote(unquote(payload)))
    font = QFont(family)
    font.setPixelSize(max(1, round(pixels)))
    font.setWeight(QFont.Weight(weight))
    if tabular:
        font.setFeature(QFont.Tag.fromString("tnum"), 1)
    path = QPainterPath()
    path.addText(0, 0, font, text)
    shift = rect.center() - path.boundingRect().center()
    path.translate(shift)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.fillPath(path, color)


def crop_ink(image):
    """Keep a symmetric transparent margin around the rasterized symbol."""
    bounds = ink_bounds(image)
    if bounds is None:
        return image
    left, top, right, bottom = bounds
    return image.copy(left - 2, top - 2, right - left + 4, bottom - top + 4)


def centre_ink(image):
    """Centre ink in a fixed-size image for callers that need that size."""
    bounds = ink_bounds(image)
    if bounds is None:
        return image
    left, top, right, bottom = bounds
    width, height = image.width(), image.height()
    dx = round((width - left - right) / 2)
    dy = round((height - top - bottom) / 2)
    return image.copy(-dx, -dy, width, height) if dx or dy else image
