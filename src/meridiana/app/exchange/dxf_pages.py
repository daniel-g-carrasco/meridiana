"""Plan the plot in model coordinates. A view's frame on the sheet is always in millimetres."""

from __future__ import annotations

import math
from dataclasses import dataclass

# One A0 plotted at 100%, with room for an A4 portrait stamp and a technical column over it.
A0 = 1189, 841
EDGE = 5
INNER = 2 * EDGE
A4 = 210, 297
DIVIDER = A0[0] - EDGE - A4[0]
STAMP_TOP = EDGE + A4[1]
GUTTER = 15
SIDEBAR = (DIVIDER + GUTTER, STAMP_TOP + GUTTER, A4[0] - 2 * GUTTER, A0[1] - INNER - STAMP_TOP - 2 * GUTTER)
LEFT = INNER + 20
RIGHT = DIVIDER - 20
SUPPLEMENT = (LEFT, 30, RIGHT - LEFT, 750)
SPLIT = 193
SECTOR_SPLIT = 516
# Each rectangle is left, bottom, width, height. Reserve a strip for dimensions and drawing titles.
FULL = (65, 245, RIGHT - 100, 510)
SECTOR = (65, 55, RIGHT - 100, 402)
FINDER = (40, SECTOR_SPLIT + 38, 397, 230)
DETAIL = (25, 50, 100)
SCALES = DETAIL + (200, 250, 500, 1000, 2000, 5000, 10000)


@dataclass(frozen=True)
class Bounds:
    low: tuple[float, float]
    high: tuple[float, float]

    @classmethod
    def from_points(cls, points):
        x, y = zip(*points, strict=True)
        return cls((min(x), min(y)), (max(x), max(y)))

    @property
    def centre(self):
        return tuple((a + b) / 2 for a, b in zip(self.low, self.high, strict=True))

    @property
    def size(self):
        return tuple(b - a for a, b in zip(self.low, self.high, strict=True))

    def ratio(self, space, unit, scales=SCALES):
        """Denominator for a viewport including the footprint and a margin for the model labels."""
        required = max(d / (w - 30) for d, w in zip(self.size, space[2:], strict=True)) * 1000 / unit
        for n in scales:
            if required <= n + 1e-8:
                return n
        # The key map must still contain every building in unusually extensive imports.
        return scales[-1] * 2 ** math.ceil(math.log2(required / scales[-1]))


@dataclass(frozen=True)
class Panel:
    field: str
    key: str
    box: Bounds
    label: str
    corners: tuple = ()


@dataclass
class View:
    bounds: Bounds
    ratio: int
    panels: list[Panel]


def panels_of(writer):
    if not {"modules", "strings"} & writer.parts:
        return []
    panels = []
    for field, _result, module in writer._laid():
        label = writer.labels.get((field.id, module.key), "") if "strings" in writer.parts else ""
        if "modules" not in writer.parts and not label:
            continue
        corners = tuple(writer.frame(*point) for point in module.corners)
        panels.append(Panel(field.id, module.key, Bounds.from_points(corners), label, corners))
    return panels


def envelope(panels):
    return Bounds.from_points(point for panel in panels for point in (panel.box.low, panel.box.high))


def sectors(panels, unit, depth=0):
    """Split occupied extents, never a site-sized raster. Keep each whole module on at least one sheet.

    Prefer clear gaps, even for one remote shed. At depth 12 switch to balanced cuts
    to bound recursion for pathological spacing. Never group by project-wide grid cells.
    """
    if not panels:
        return
    bounds = envelope(panels)
    n = bounds.ratio(SECTOR, unit)
    # Large fields need fewer pages at 1:100. Use 1:50 for typical mounting sectors.
    limit = 100 if len(panels) > 400 else 50
    if n <= limit or len(panels) == 1:
        yield View(bounds, n, panels)
        return
    axis = max(range(2), key=lambda k: bounds.size[k] / SECTOR[k + 2])
    ordered = sorted(panels, key=lambda p: p.box.centre[axis])
    mid = len(ordered) // 2
    low = max(1, len(ordered) // 4)

    # A gap between successive centres may still pass through a wider panel.
    reach = -math.inf
    gaps = []
    for panel in ordered:
        reach = max(reach, panel.box.high[axis])
        gaps.append(reach)
    start = math.inf
    for i in range(len(ordered)-1, 0, -1):
        start = min(start, ordered[i].box.low[axis])
        gaps[i-1] = round((start - gaps[i-1]) / unit, 4)

    def score(i):
        return gaps[i-1], -abs(i-mid)

    i = max(range(1, len(ordered)), key=score)
    if depth >= 12 or gaps[i-1] < 2:
        i = max(range(low, len(ordered) - low + 1), key=score)
    yield from sectors(ordered[:i], unit, depth+1)
    yield from sectors(ordered[i:], unit, depth+1)
