"""Modules preview (R791, variant B). A single laid row stands alone, otherwise two typical rows.
Plan and section share the column from the layout. Their scales are independent and the plan's
scale is fixed over the full tilt range. Coordinates are logical pixels, downwards.

Dimensions a..b carry their witness lines and the actual edges to light. The view fits the
label on the dimension or its extension using the current font. Results have no write target.
"""
from __future__ import annotations

import math

from meridiana.core.geometry import mesh, roofs
from meridiana.core.layout import layout
from meridiana.i18n import number

# the form's fields the drawing reads and writes (properties_schema.subfield_schema, defaults_schema)
FIELDS = ('params.portrait', 'params.stack', 'params.tilt', 'params.azimuth', 'params.gap', 'params.stack_gap',
          'params.table_gap', 'params.table_modules', 'params.edge', 'params.pitch', 'params.flush_row_gap')

# px of the drawing
PAD = 10                # the area's outline from the drawing's sides, the section's from its line
MIN_GAP = 4             # minimum horizontal gap between modules or tables, and ground offset
EDGE_BAND = 44          # the band along the left edge of the area: its measure's pill stands on it
PLAN_TOP = 35           # space for the clamp dimension and its witnesses
PILL_ROW = 20           # the room of a row of pills: below the front row, under the ground of the section
COMPASS = 15            # the compass's radius
ARROW_OFFSET = 10       # normal distance from the section to its downhill symbol
SHOWN_ALONG = 3         # at most this many modules along a table in the plan
CONTINUOUS = 4          # modules along a continuous row in the plan
PLAN_SHARE = .40        # the plan's least height, of the width
PLAN_MOST = .70         # and its most
TABLES_SHARE = .18      # the section's room for the tables, of the width


def _plan_modules(table_modules: int) -> tuple[int, int]:
    """(modules per table, tables per row) drawn: two tables of up to SHOWN_ALONG modules, or one continuous row."""
    if table_modules <= 0:
        return CONTINUOUS, 1
    return max(1, min(SHOWN_ALONG, table_modules)), 2


def drawing(params: layout.Params, module: layout.Module, fields: dict, lat: float, lon: float, width: float,
            surface: layout.Surface | None = None, *, azimuth=None, single=False) -> dict:
    """The drawing of the form on show: `params` the layout's parameters the form shows, `fields` its fields by key
    ({value, enabled}, of FIELDS those it has). The azimuth is the field's (the automatic one resolved by the form);
    the pitch the layout's rule for these parameters at the site, the same the next rows take."""
    if azimuth is None:
        azimuth = float(fields.get('params.azimuth', {}).get('value') or 0.)
    editable = frozenset(key for key, field in fields.items() if field.get('enabled', True))
    out = scheme(params, module, azimuth, None, width, editable, surface=surface, lat=lat, lon=lon, single=single)
    for m in out['measures']:
        # Edit the number in the form. The dimension line always reports the pitch actually laid,
        # even if a shorter pitch was requested or the field still has its initial suggestion.
        value = fields.get(m['key'], {}).get('value')
        if isinstance(value, (int, float)) and not isinstance(value, bool):
            m['value'] = _texts(m['key'], value, m['unit'])['value']
    return out


def _texts(key: str, value: float, unit: str) -> dict:
    """The field's text and the pill's of a measure, as the dialogs' previews write theirs: the angles with one decimal,
    the azimuth with its sign, the lengths in m with two; the unit only in the field that opens."""
    decimals = 1 if unit == '°' else 2
    return dict(value=number(value, decimals),
                text=number(value, decimals, sign=key == 'params.azimuth') + ('°' if unit == '°' else ''))


def scheme(params: layout.Params, module: layout.Module, azimuth: float, spacing: tuple[float, float, float] | None,
           width: float, editable=frozenset(), *, surface: layout.Surface | None = None, lat=45., lon=9., single=False) -> dict:
    """Use one column of the real layout for both views, facing down the drawing (azimuth zero).
    The compass alone turns. A flush table is measured along its surface in the layout's work frame."""
    surface = surface or layout.Surface()
    tilt = layout.mount_tilt(surface, params)
    # Rotate to the section's axes and keep the support's slope relative to the row.
    plane = layout.Surface(tilt=surface.tilt, azimuth=surface.azimuth - azimuth)
    size = layout.Sizes.of(module, params, tilt, surface=plane)
    if spacing is None:
        spacing = layout.spacing(size, params, azimuth, lat, lon)
    # Fit the pair of rows at any tilt, never the current footprint. The flat rows bound a fixed pitch,
    # aisle or GCR. For a shadow, the outer span projects the two flat rows and the upright shadow on the
    # same axis, so it cannot exceed their diagonal. Both extremes use the layout's own spacing rule.
    flat = layout.Sizes.of(module, params, 0.)
    upright = layout.Sizes.of(module, params, 90.)
    flat_pitch = layout.spacing(flat, params, azimuth, lat, lon)[1]
    shadow = layout.spacing(upright, params, azimuth, lat, lon)[0]
    envelope = max(flat.depth + flat_pitch, math.hypot(2 * flat.depth, shadow))

    frame = layout.row_frame(0., size)
    clearance, work_pitch, limit = spacing
    shift_x, pitch = frame.to_plan(0., work_pitch)
    sample = layout.Row('sample', 0., 0., 0., [0.])
    next_row = layout.Row('next', shift_x, pitch, 0., [0.])
    placed = layout.modules_of([sample, next_row], module, params, plane)
    count = len(placed) // 2
    column = placed[:count]
    lift = placed[count].z - placed[0].z
    profile, outlines = [], []
    for part in column:
        edges = mesh.module_edges(part, size.along, size.across, midplane=True)
        points = [(float(x), float(-z), float(y)) for x, y, z in edges[:, 0]]
        # The mesh's first edge is the high edge. Use midpoints for a section
        # through the module and the four vertices for its footprint.
        high = tuple((a + b) / 2 for a, b in zip(points[0], points[1], strict=True))
        low = tuple((a + b) / 2 for a, b in zip(points[2], points[3], strict=True))
        profile.append((low[1:], high[1:]))
        outlines.append([(x, y) for x, y, _ in points])
    depth = max(x for part in profile for x, _ in part) - min(x for part in profile for x, _ in part)
    measures: list[dict] = []

    def measure(key, a, b, value, unit='m', *, kind='length', witnesses=(), cue=()):
        measures.append(dict(key=key, a=list(a), b=list(b), unit=unit, kind=kind, witnesses=list(witnesses),
                             cue=list(cue), editable=key in FIELDS and key in editable, **_texts(key, value, unit)))

    rows = 1 if single else 2
    plan, height, cues = _plan(params, size, profile, outlines, pitch, shift_x, envelope, azimuth, width, rows, measure)
    mid_x = (min(x for part in outlines for x, _ in part) + max(x for part in outlines for x, _ in part)) / 2
    section, bottom = _section(params, size, profile, depth, pitch, lift, clearance, work_pitch, limit,
                               plane, mid_x, width, height, rows, cues, measure)
    return dict(width=width, height=bottom, plan=plan, section=section, measures=measures)


def _symbol(centre, direction, length):
    """QVariantList coordinates for the same two polylines as the plan and DXF."""
    norm = math.hypot(*direction)
    arrow = roofs.centred_arrow(centre, tuple(d / norm for d in direction), length)
    return [[list(point) for point in line] for line in arrow.lines]


def _plan(params, size, profile, outlines, pitch, shift_x, envelope, azimuth, width, rows, measure):
    """The front row is below. Keep the two-row scale even when only one row is laid."""
    per, tables = _plan_modules(params.table_modules)
    margin = PAD + EDGE_BAND
    room_w = width - 2 * margin - 2 * PAD
    count = per * tables
    left = min(x for part in outlines for x, _ in part)
    right = max(x for part in outlines for x, _ in part)
    low = min(y for part in outlines for _, y in part)
    high = max(y for part in outlines for _, y in part)
    depth = high - low
    # Inclusive bounds of oblique footprints and the plan displacement between rows.
    extra = max(0., right - left - size.along) + (rows - 1) * abs(shift_x)
    bands = 62  # fixed scale allowance from the original two-row plan, including dimension lanes
    scale = (round(width * PLAN_MOST) - bands) / max(envelope, depth + (rows - 1) * pitch)
    # Each horizontal gap takes the larger of its true width and the minimum on screen.
    for clamps in (0, (per - 1) * tables):
        for joints in (0, tables - 1):
            fixed = (count - 1 - clamps - joints) * MIN_GAP
            span = count * size.along + extra + clamps * size.gap + joints * params.table_gap
            scale = min(scale, (room_w - fixed) / span)
    scale = max(0., scale)
    module_w = size.along * scale
    gap, table_gap = max(size.gap * scale, MIN_GAP), max(params.table_gap * scale, MIN_GAP)
    band = count * module_w + (count - tables) * gap + (tables - 1) * table_gap
    x0 = (width - band - extra * scale) / 2
    x0 -= min(0., (rows - 1) * shift_x) * scale
    bottom = PLAN_TOP + (depth + (rows - 1) * pitch) * scale
    height = max(round(bottom + (28 if tables > 1 else 18)), 4 * PILL_ROW)
    if rows > 1:
        height = max(height, round(max(bands + bottom - PLAN_TOP, width * PLAN_SHARE)) + 1)
    modules, arrows, xs = [], [], []
    for t in range(tables):
        start = x0 + t * (per * module_w + (per - 1) * gap + table_gap)
        xs.extend(start + i * (module_w + gap) for i in range(per))
    for row in range(rows):
        offset = (rows - row - 1) * shift_x * scale
        top = PLAN_TOP + row * pitch * scale
        for i, x in enumerate(xs):
            for j, ((_, za), (_, zb)) in enumerate(profile):
                corners = [[x + offset + (u - left) * scale, top + (high - v) * scale] for u, v in outlines[j]]
                px, py = zip(*corners, strict=True)
                x1, y1 = min(px), min(py)
                w, h = max(px) - x1, max(py) - y1
                face = (rows - row - 1) * len(profile) + j
                modules.append(dict(x=x1, y=y1, width=w, height=h, face=face, outline=corners + [corners[0]]))
                if zb - za <= 1e-8 or h < MIN_GAP:
                    continue
                lip = corners[:2]
                modules[-1]['lip'] = lip
                if i % per == 0 and j % size.stack == 0:
                    length = min(27., .6 * h, 2 * module_w)
                    direction = (px[2] + px[3] - px[0] - px[1], py[2] + py[3] - py[0] - py[1])
                    arrows.append(_symbol((sum(px) / 4, sum(py) / 4), direction, length))

    module_h = modules[0]['height']

    def gap_dimension(key, i, edge, y, value, inward):
        row = 0 if inward > 0 else rows - 1
        face = max(range(len(profile)), key=lambda j: max(v for _, v in outlines[j])) if inward > 0 else min(
            range(len(profile)), key=lambda j: min(v for _, v in outlines[j]))
        before, after = (modules[(row * count + column) * len(profile) + face] for column in (i - 1, i))
        a = before['x'] + before['width']
        b = after['x']
        measure(key, [a, y], [b, y], value,
                witnesses=[[[x, edge], [x, y]] for x in (a, b)],
                cue=[[[x, edge], [x, edge + inward * module_h]] for x in (a, b)] + [[[a, edge], [b, edge]]])

    if per > 1:
        gap_dimension('params.gap', 1, PLAN_TOP, 16, params.gap, 1)
    if tables > 1:
        gap_dimension('params.table_gap', per, bottom, bottom + 14, params.table_gap, -1)
    middle = PLAN_TOP + module_h / 2
    edge = x0 - EDGE_BAND
    measure('params.edge', [edge, middle], [x0, middle], params.edge,
            cue=[[[x, PLAN_TOP], [x, PLAN_TOP + module_h]] for x in (edge, x0)])
    nx, ny = width - 32, 27
    north = dict(x=nx, y=ny, radius=COMPASS, angle=-azimuth)
    measure('params.azimuth', [nx, ny + COMPASS], [nx, ny + 2 * COMPASS], azimuth, '°', kind='compass')
    back = PLAN_TOP + depth * scale
    end = x0 + band
    cues = dict(clearance=[[[x0, y], [end, y]] for y in (back, PLAN_TOP + pitch * scale)],
                pitch=[[[end + 6, back], [end + 6, bottom]]] +
                      [[[end, y], [end + 9, y]] for y in (back, bottom)])
    return dict(edge=[[edge, PLAN_TOP], [edge, bottom]], modules=modules,
                arrows=arrows, north=north), height, cues


def _section(params, size, profile, depth, pitch, lift, clearance, work_pitch, limit, plane, mid_x,
             width, top, rows, cues, measure):
    """The left table is the one at the front of the plan. Project the module faces and their support."""
    canopy = params.mounting == 'canopy'
    left, right = PAD + EDGE_BAND, width - PAD
    room = round(width * TABLES_SHARE)
    x0 = min(x for part in profile for x, _ in part)
    end_x = x0 + depth + (rows - 1) * pitch
    z_values = [z + row * lift for row in range(rows) for part in profile for _, z in part]
    slope = (plane.z(mid_x, x0), plane.z(mid_x, end_x))
    if canopy:
        slope = (min(z_values),) * 2
    bottom_z, top_z = min(*z_values, *slope), max(*z_values, *slope)
    above = room * .5 if canopy else room - MIN_GAP
    scale = min((right - left) / max(pitch + depth, 1e-6), above / max(top_z - bottom_z, 1e-6))
    left += (right - left - (end_x - x0) * scale) / 2
    ground_offset = room * .5 if canopy else MIN_GAP
    base = top + PAD + room - ground_offset
    if rows == 1 and not canopy:
        base = round(top + 29 + (top_z - bottom_z) * scale) - MIN_GAP

    def point(row, x, z):
        return [left + (row * pitch + x - x0) * scale, base - (row * lift + z - bottom_z) * scale]

    start_ground, end_ground = point(0, x0, slope[0]), point(0, end_x, slope[1])
    ground_rise = end_ground[1] - start_ground[1]
    if canopy or abs(ground_rise) < 1e-8:
        ground = [[PAD, base + ground_offset], [right, base + ground_offset]]
    else:
        ground = [start_ground, end_ground]

    def ground_y(x):
        a, b = ground
        return a[1] + (b[1] - a[1]) * (x - a[0]) / max(b[0] - a[0], 1e-9)

    lane_base = max(p[1] for p in ground)
    bottom = lane_base + (18 if rows == 1 else 2 * PILL_ROW + PAD // 2)
    out = dict(top=top, divider=[[PAD, top], [right, top]], ground=ground, tables=[], posts=[], sun=None, arc=None, arrows=[], shadows=[])
    tables = out['tables']
    for row in range(rows):
        tables.extend([[point(row, *a), point(row, *b)] for a, b in profile])
        start = row * len(profile)
        foot = tables[start][0]
        high = tables[start + size.stack - 1][1]
        if not size.flush and abs(ground_rise) < 1e-8:
            out['shadows'].append([foot[0], depth * scale])
        for i in range(start, start + len(profile), size.stack):
            low, peak = tables[i][0], tables[i + size.stack - 1][1]
            length = math.dist(low, peak)
            if low[1] > peak[1] and length > MIN_GAP:
                dx, dy = (low[0] - peak[0]) / length, (low[1] - peak[1]) / length
                offset = -math.copysign(ARROW_OFFSET, dx)
                centre = ((low[0] + peak[0]) / 2 - dy * offset, (low[1] + peak[1]) / 2 + dx * offset)
                out['arrows'].append(_symbol(centre, (dx, dy), min(24., length * .35)))
        if size.east_west:
            rear_high = tables[start + len(profile) - 1][1]
            ridge = [(a + b) / 2 for a, b in zip(high, rear_high, strict=True)]
            out['posts'].extend([[[ridge[0], ground_y(ridge[0])], ridge], [high, rear_high]])
        elif not size.flush:
            for fraction in (.065, .90):
                x = foot[0] + fraction * (high[0] - foot[0])
                out['posts'].append([[x, ground_y(x)], [x, foot[1] + fraction * (high[1] - foot[1])]])

    first = tables[0][0]
    if canopy:
        mid = [(a + b) / 2 for a, b in zip(first, tables[-1][1], strict=True)]
        out['posts'].append([[mid[0], ground_y(mid[0])], mid])
    if not size.flush or canopy or size.tilt > 0:
        high = tables[size.stack - 1][1]
        radius = min(44, math.dist(first, high) * (.2 if size.east_west else .24))
        angle = math.degrees(math.atan2(first[1] - high[1], high[0] - first[0]))
        inherited = size.flush and (not canopy or plane.tilt > 0)
        cue = [[first, high]]
        # An oblique section still reports the tilt of the roof plane. Only
        # draw the arc if that angle is visible in this section.
        if not inherited or math.isclose(angle, size.tilt, abs_tol=1e-5):
            out['arc'] = dict(x=first[0], y=first[1], radius=radius, angle=angle)
            cue.append([first, [first[0] + radius, first[1]]])
        key, value = ('surface_tilt', size.tilt) if inherited else ('params.tilt', angle)
        measure(key, first, [first[0] - 29, first[1] - 9], value, '°', kind='tilt', cue=cue)
    if size.stack > 1:
        measure('params.stack_gap', tables[0][1], tables[1][0], params.stack_gap, kind='joint')
    if rows == 1:
        return out, bottom
    second = tables[len(profile)][0]
    if size.flush:
        measure('params.flush_row_gap', tables[len(profile) - 1][1], second, clearance, kind='joint')
        return out, bottom

    end = tables[size.stack][0] if size.east_west else tables[size.stack - 1][1]
    # The layout's shadow limit is referred to level rows. A sloping profile
    # already shows the real edges and the distance used by the layout.
    if not size.east_west and abs(lift) < 1e-8 and 0 < limit < 90:
        out['sun'] = [end, second]
        measure('limit_angle', end, second, limit, '°', kind='sun')
    written = params.pitch_mode == 'value' and not size.east_west
    lane = lane_base + PILL_ROW * .6
    for key, start, y, value in (('clearance', end, lane, clearance),
                                 ('params.pitch' if written else 'pitch', first, lane + PILL_ROW, work_pitch)):
        a, b = [start[0], y], [second[0], y]
        measure(key, a, b, value, witnesses=[[[x, ground_y(x)], [x, y]] for x in (a[0], b[0])],
                cue=[[start, a], [second, b]] + cues[key.removeprefix('params.')])
    return out, bottom
