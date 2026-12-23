"""Architectural layers of the plan. All geometry is in metres until Writer applies its frame.
Only annotation clearance is checked in file axes, where the words remain horizontal.
"""

from collections import Counter, defaultdict
import math
from weakref import proxy

import shapely
from shapely.geometry import Polygon, box

from meridiana.core.geometry import geo, mesh, roof_join, roofs
from meridiana.core.model import canopies, model
from meridiana.i18n import _, number


class Annotations:
    """One sparse index for both parts of the export, including arrows on overlapping bodies."""

    def __init__(self, writer):
        self.writer = proxy(writer)
        self.doc = writer.doc
        self.cell = writer.paper(20)
        self.compact_height = min(writer.paper(1.5), writer.u(0.15))
        self.used = defaultdict(list)
        if "MERIDIANA" not in self.doc.appids:
            self.doc.appids.new("MERIDIANA")

    def _reserve(self, bounds, area=None):
        left, bottom, right, top = bounds
        cells = [
            (x, y)
            for x in range(math.floor(left / self.cell), math.floor(right / self.cell) + 1)
            for y in range(math.floor(bottom / self.cell), math.floor(top / self.cell) + 1)
        ]
        for cell in cells:
            for a, b, c, d in self.used.get(cell, ()):
                if left <= c and right >= a and bottom <= d and top >= b:
                    return False
        if area is not None and not area.covers(box(*bounds)):
            return False
        for cell in cells:
            self.used[cell].append(bounds)
        return True

    def label(self, entity, ring, rows, compact=""):
        """Keep the description on the polyline even if there is no room for legible TEXT.
        Group 1000 has a 255-byte limit, and the whole XDATA must fit in 16 KiB.
        """
        rows = [(" ".join(str(words).split()), mm) for words, mm in rows if words]
        description = " | ".join(words for words, mm in rows)[:3000]
        entity.set_xdata("MERIDIANA", [(1000, description[i : i + 60]) for i in range(0, len(description), 60)])
        w = self.writer
        points = [w.frame(*q) for q in ring]
        xs, ys = zip(*points, strict=True)
        if min(max(xs) - min(xs), max(ys) - min(ys)) < self.compact_height:
            return
        area = Polygon(points)
        if not area.is_valid:
            area = area.buffer(0)
        if area.is_empty:
            return
        left, bottom, right, top = area.bounds
        centre = area.representative_point()
        y = centre.y
        for words, mm in rows:
            if not words:
                continue
            height = w.paper(mm)
            # Allow for wide capitals and fallback fonts. Bounded trials even for a stack of IFC bodies.
            width = height * (1 + sum(1.55 if c in "MW@" or ord(c) > 255 else 1.05 for c in words))
            factor = 1.0
            if width > right - left and compact:
                words, factor = compact, 0.7
                # A short height still fits on a one-metre plant even on a large site.
                height = self.compact_height
                width = height * (len(words) * factor + 0.6)
            if width > right - left or height * 1.8 > top - bottom or len(words) > 200:
                continue
            for cy in (y, centre.y + height * 2, centre.y - height * 2, (centre.y + top) / 2, (centre.y + bottom) / 2):
                bounds = (centre.x - width / 2, cy - height * 0.9, centre.x + width / 2, cy + height * 0.9)
                if self._reserve(bounds, area):
                    w.text(words, (centre.x, cy), height, "FV-TESTI", plan=False, attribs={"width": factor})
                    y = cy - height * 1.9
                    break

    def pitch(self, pitch):
        w = self.writer
        entity = w.ring(pitch.ring, "FV-FALDE")
        if pitch.tilt <= 0:
            return
        nominal = w.paper(8) / w.frame.scale
        xs, ys = zip(*pitch.ring, strict=True)
        if math.hypot(max(xs) - min(xs), max(ys) - min(ys)) * roofs.ARROW_ROOM >= nominal / 2:
            arrow = roofs.slope_arrow(pitch.ring, pitch.azimuth, nominal, nominal / 2)
            if arrow:
                x, y = zip(*(w.frame(*q) for line in arrow.lines for q in line), strict=True)
                gap = w.paper(0.4)
                if self._reserve((min(x) - gap, min(y) - gap, max(x) + gap, max(y) + gap)):
                    for line in arrow.lines:
                        w.ring(line, "FV-FALDE", closed=False)
        words = _("{tilt}°, az. {azimuth}°").format(tilt=number(pitch.tilt, 1), azimuth=number(pitch.azimuth, 1))
        self.label(entity, pitch.ring, [(words, 1.8)])


def buildings(w, annotations):
    total = max(1, len(w.p.buildings))
    blocks = {}
    for i, body in enumerate(w.p.buildings):

        def checkpoint(share, i=i, body=body):
            w.tell(0.05 + 0.2 * (i + share) / total, body.name)

        checkpoint(0)
        if len(body.footprint) < 3:
            continue
        outline = w.ring(body.footprint, "FV-EDIFICI")
        height = _("h {h} m").format(h=number(body.height, 2))
        if body.base > 0:
            height += " " + _("from {h} m").format(h=number(body.base, 2))
        rows = [(body.name, 3.5), (height, 2.0)]
        pitches = [p for p in body.pitches() if len(p.ring) >= 3]
        if body.roof.type == "free" or len(pitches) > 1 or any(p.tilt > 0 for p in pitches):
            for j, pitch in enumerate(pitches):
                if j and j % 64 == 0:
                    checkpoint(0.1 + 0.5 * j / len(pitches))
                annotations.pitch(pitch)
            for a, z in roofs.ridges(pitches, body.height):
                w.ring([a, z], "FV-COLMI", closed=False)
            if len(pitches) > 1:
                w._hips_and_valleys(pitches, checkpoint)
        if body.parapet > 0 and body.roof.type == "flat":
            quads = model.parapet_quads(body.footprint)
            if quads:
                for poly in shapely.get_parts(shapely.unary_union([Polygon(q) for q in quads])):
                    for hole in poly.interiors:
                        w.ring(list(hole.coords)[:-1], "FV-PARAPETTI")
                rows.append((_("parapet h {h} m").format(h=number(body.parapet, 2)), 1.8))
        annotations.label(outline, body.footprint, rows)
        if body.canopy is not None:
            _canopy(w, body, blocks)


def _canopy(w, body, blocks):
    """Reuse the beams and columns as a unit, never the editable building outline or its labels."""
    structure = canopies.structure(body)
    if not structure:
        return
    x, y = body.footprint[0]
    rings = tuple(tuple((a - x, b - y) for a, b in item["ring"]) for item in structure)
    key = tuple(tuple((round(a, 8), round(b, 8)) for a, b in ring) for ring in rings)
    if key not in blocks:
        name = f"FV_PENSILINA_{len(blocks) + 1}"
        block = w.doc.blocks.new(name)
        for ring in rings:
            block.add_lwpolyline([(w.u(a), w.u(b)) for a, b in ring], close=True, dxfattribs={"layer": "0"})
        blocks[key] = name
    w.msp.add_blockref(
        blocks[key], w.frame(x, y), dxfattribs={"layer": "FV-PENSILINE", "rotation": math.degrees(w.frame.turn)}
    )
    w.count("FV-PENSILINE")


def folds(pitches, checkpoint):
    """Sweep sides along their supporting line. A split side meets each neighbour over just
    their common interval. A shared vertex, coplanar seam or step in height is not a fold.
    """
    lines = defaultdict(dict)
    for i, pitch in enumerate(pitches):
        if i % 128 == 0:
            checkpoint(0.6 + 0.2 * i / len(pitches))
        if pitch.tilt <= 0:
            continue
        ring = list(map(tuple, pitch.ring))
        if mesh.signed_area(ring) < 0:
            ring.reverse()
        fx, fy = geo.facing_vector(pitch.azimuth)
        for a, b in zip(ring, ring[1:] + ring[:1], strict=True):
            length = math.dist(a, b)
            if length < roof_join.SHARED_LEAST or abs(pitch.z(*a) - pitch.z(*b)) < 1e-6:
                continue
            # The interior is on the left. Test the fall normal to the side, not towards
            # an arbitrary point of a possibly concave face.
            dx, dy = (b[0] - a[0]) / length, (b[1] - a[1]) / length
            fall = dx * fy - dy * fx
            if abs(fall) < roof_join.LEVEL:
                continue
            axis = int(abs(dy) > abs(dx))
            forward = b[axis] > a[axis]
            if not forward:
                a, b = b, a
            slope = (b[1 - axis] - a[1 - axis]) / (b[axis] - a[axis])
            intercept = a[1 - axis] - slope * a[axis]
            # Coincident copies of the same IFC face must not multiply the active set.
            line = lines[axis, round(slope, 9), round(intercept, 6)]
            line[a, b, forward, fall > 0, pitch.z(*a), pitch.z(*b)] = pitch

    seen = set()
    for j, ((axis, _slope, _offset), edges) in enumerate(lines.items()):
        if j % 128 == 0:
            checkpoint(0.8 + 0.19 * j / len(lines))
        active = []
        for k, edge in enumerate(sorted(edges, key=lambda edge: edge[0][axis])):
            if k and k % 128 == 0:
                checkpoint(0.8 + 0.19 * (j + k / len(edges)) / len(lines))
            a, b, forward, down, _za, _zb = edge
            pitch = edges[edge]
            active = [e for e in active if e[0][axis] > a[axis]]
            for end, other_direction, other_down, other in active:
                if forward == other_direction or down != other_down:
                    continue
                z = min(b, end, key=lambda q: q[axis])
                if (a, z) in seen or math.dist(a, z) < roof_join.SHARED_LEAST:
                    continue
                if any(abs(pitch.z(*q) - other.z(*q)) > roof_join.PLANAR for q in (a, z)):
                    continue
                seen.add((a, z))
                yield a, z, "FV-COLMI" if down else "FV-COMPLUVI"
            active.append((b, forward, down, pitch))


def obstacles(w, annotations):
    names = model.exclusion_names(profile_id=w.p.regulatory_profile)
    total = len(w.p.exclusions) + len(w.p.props)

    def checkpoint(i):
        if i % 64 == 0:
            w.tell(0.25 + 0.05 * i / total, _("Obstacles and areas kept free"))

    def draw(ring, name, height, base=0.0):
        entity = w.ring(ring, "FV-OSTACOLI" if height > 0 else "FV-ESCLUSIONI")
        words, compact = name, ""
        if height > 0:
            top = number(height, 2)
            if base > 0:
                bottom = number(base, 2)
                words = _("{what} h {base} to {h} m").format(what=name, base=bottom, h=top)
                span = f"{bottom}–{top}"
            else:
                words = _("{what} h {h} m").format(what=name, h=top)
                span = top
            compact = _("h {h} m").format(h=span)
        annotations.label(entity, ring, [(words, 1.8)], compact)

    for i, e in enumerate(w.p.exclusions):
        checkpoint(i)
        if len(e.ring) < 3:
            continue
        draw(e.ring, names.get(e.kind, e.kind), e.obstacle_height(), e.base)
        if e.clearance > 0:
            grown = Polygon(e.ring).buffer(e.clearance, join_style="mitre")
            for poly in shapely.get_parts(grown):
                for boundary in (poly.exterior, *poly.interiors):
                    w.ring(list(boundary.coords)[:-1], "FV-ESCLUSIONI")

    # Project.prop_label counts the preceding props for each lookup. Count once in placement order.
    labels = model.prop_names()
    counts = Counter()
    for i, item in enumerate(w.p.props, len(w.p.exclusions)):
        checkpoint(i)
        counts[item.kind] += 1
        if not item.casts_shadow():
            continue
        try:
            ring, height = item.footprint(), item.measures()["height"]
        except ValueError:
            continue
        if len(ring) >= 3:
            draw(ring, f"{labels.get(item.kind, item.kind)} {counts[item.kind]}", height)
