"""The layout by hand (task 16c; study 16, C): the rows of a sub-field as the designer's objects, drawn, moved,
lengthened, taken away, exploded into their modules, turned. No Qt: the plan collects the gestures, the session
applies the change; every function gives a `change(project)` for `session.edit`, as move.py does, so that the snapshot
and the undo are the session's and a change that raises leaves the project as it was.

The automatic layout stays the first gesture (Daniel, 23/10/2026): a sub-field is laid with «Lay the modules», then
corrected. The first gesture on a row makes the sub-field «by hand» (`SubField.manual`): its rows, those of its last
layout (`Result.rows`), are kept in the file and laid as they are; the pitch, the fire-brigade rules and the shadows
no longer make them again but are checked (checks.manual_items). «Lay again automatically» (`relayout`) gives them
back to the generator, as PVsyst warns: «Any changes on rows will be lost if you generate the zone again».

Invariants (study 16, C.3): one module, one orientation and one tilt for a sub-field (a row keeps where its places
are, the sub-field says what is on them); the rows and the modules exploded stay in their sub-field: a move that
takes them further out of it is refused, with the reason. A row drawn over the edge or an exclusion is kept (PV*SOL
draws it red, the designer may be right): the checks say it."""

from __future__ import annotations
from meridiana.core.rules import registry

import copy
from collections.abc import Callable

from meridiana.core.geometry import geo
from . import layout, room
from meridiana.i18n import _, ngettext

SAME_SIZE = 0.02                # m: a new module this close in both sides keeps the rows by hand (Daniel, 23/10/2026)
DECIMALS = 4                    # 0,1 mm, as the outlines (move.DECIMALS)


# what a sub-field is made of

def _subfield(project, sfid: str):
    sf = next((s for s in project.subfields if s.id == sfid), None)
    if sf is None:
        raise ValueError(_("there is no such sub-field"))
    return sf


def rows_now(project, sf, result=None) -> list[layout.Row]:
    """The rows of a sub-field as they are now: its own by hand, else those of its layout in hand (`result`, when
    it is that sub-field's and not an error), else those of a layout made here."""
    if sf.manual:
        return sf.hand_rows()
    if result is not None and not isinstance(result, Exception) and getattr(result, "rows", None) is not None:
        if result.rows or result.count == 0:
            return [layout.Row.of(r.as_dict()) for r in result.rows]
    if not sf.filled:
        return []
    return [layout.Row.of(r.as_dict()) for r in project.fill(sf, shade=_shade()).rows]


def carried(before: list, after: list, keys, reach: float) -> list[str]:
    """The keys of the modules of `after` that stand where the modules of `before` keyed in `keys` stood: for each, the
    module of `after` nearest to its middle, at most `reach` away (a module's width). How the modules taken out by
    hand, and those put back on an obstacle, follow a sub-field laid again (R418's alignment, «Lay again», a module or
    the defaults laid again): an east-west half pair taken out stays taken out (Daniel 28/11/2026)."""
    import shapely
    from shapely.geometry import Polygon
    wanted = set(keys)
    points = [pm.centre for pm in before if pm.key in wanted]
    if not after or not points:
        return []
    tree = shapely.STRtree([Polygon(pm.corners) for pm in after])
    found = tree.query_nearest(shapely.points(points), max_distance=reach, all_matches=False)
    return sorted({after[i].key for i in found[1].tolist()})


def removed_on_alignment(project, sf, alignment: str, result=None) -> list[str]:
    """The modules taken out by hand of a sub-field that changes its alignment (R418): their keys say where they stood
    in the rows of the old way, so they become those of the modules that take their place in the new one (`carried`),
    at most a module's width away (rows further apart than the pitch move across). Lays the sub-field once, only
    when something was taken out."""
    whole = copy.deepcopy(sf)
    whole.removed = []
    whole.params.pop("target_kwp", None)
    params = project.fill_params(whole)
    module, surface = project.module_of(whole), project.surface_of(whole)
    rows = result.rows if result is not None and not isinstance(result, Exception) else project.fill(whole, shade=_shade()).rows
    before = layout.modules_of(rows, module, params, surface)
    whole.params["alignment"] = alignment
    return carried(before, project.fill(whole, shade=_shade()).modules, sf.removed, module.width)


def _laid_again(project, sf, after, rows: list[layout.Row] | None) -> tuple[list[str], list[str]]:
    """The modules taken out by hand and those put back on an obstacle of `sf`, carried onto `after` (the sub-field
    as it will be) laid again: on `rows` (a grid made again), or by the automatic layout when None."""
    if not sf.removed and not sf.kept:
        return [], []
    surface = project.surface_of(sf)
    before = layout.modules_of(sf.hand_rows() if sf.manual else rows_now(project, sf), project.module_of(sf),
                               project.fill_params(sf), surface)
    if rows is not None:
        new = layout.modules_of(rows, project.module_of(after), project.fill_params(after), surface)
    else:
        whole = copy.deepcopy(after)
        whole.rows, whole.manual, whole.removed, whole.kept, whole.filled = [], False, [], [], True
        try:
            new = project.fill(whole, shade=_shade()).modules
        except ValueError:
            return [], []
    reach = project.module_of(sf).width
    return carried(before, new, sf.removed, reach), carried(before, new, sf.kept, reach)


def _shade():
    from meridiana.core.energy import system           # the layout out of the shadows needs them; the model does not load them
    return system.shadow_exclusions


def frame(project, sf, rows: list[layout.Row] | None = None,
          params: layout.Params | None = None) -> tuple[layout.Frame, layout.Sizes, layout.Params]:
    """The work frame of the sub-field's rows (that of its rows, or the one its automatic layout would take), the
    sizes of a row (on the plane of its surface) and the parameters (`params`, or the sub-field's)."""
    from shapely.geometry import Polygon
    p = params or project.fill_params(sf)
    surface = project.surface_of(sf)
    tilt = layout.mount_tilt(surface, p)
    if rows:
        azimuth = rows[0].azimuth
    else:
        area = Polygon([tuple(map(float, q)) for q in sf.ring]).buffer(0)
        azimuth = layout.row_azimuth(area, surface, p)
    size = layout.Sizes.of(project.module_of(sf), p, tilt, surface=surface)
    return layout.row_frame(azimuth, size), size, p


def footprint(project, sf, rows: list[layout.Row], params: layout.Params | None = None):
    """The plan shape of the modules of `rows` (shapely), as the layout would lay them."""
    from shapely.geometry import MultiPolygon, Polygon
    placed = layout.modules_of(rows, project.module_of(sf), params or project.fill_params(sf), project.surface_of(sf))
    return MultiPolygon([Polygon(m.corners) for m in placed]) if placed else MultiPolygon()


def corners(project, sf, rows: list[layout.Row], params: layout.Params | None = None) -> list:
    """The plan corners of each module of `rows`: what the plan draws while a row is drawn or moved."""
    placed = layout.modules_of(rows, project.module_of(sf), params or project.fill_params(sf), project.surface_of(sf))
    return [m.corners for m in placed]


def trouble(project, sf, rows: list[layout.Row], params: layout.Params | None = None) -> bool:
    """Whether the modules of `rows` go out of the area the layout would use (the sub-field less its edge band) or
    onto an exclusion with its clearance: the row drawn red (PV*SOL), kept all the same."""
    from shapely.geometry import Polygon
    shape = footprint(project, sf, rows, params)
    if shape.is_empty:
        return False
    area = Polygon([tuple(map(float, q)) for q in sf.ring]).buffer(0)
    usable = layout.usable_area(area, project.fill_params(sf), project.exclusions_of(sf))
    return bool(layout.off(layout.footprints(corners(project, sf, rows, params)), usable).any())


def near(project, sf, rows: list[layout.Row], quads, skip=frozenset()) -> list:
    """The plan corners of the modules of `rows` (those taken out by hand and those keyed in `skip` left out) whose
    place comes within a centimetre of the box of `quads`: what modules there can lie on, without laying every module
    of a sub-field of thousands for one module moved (an arrow, PIANO_POSA_R00 P1)."""
    import numpy as np
    quads = np.asarray(quads, dtype=float).reshape(-1, 4, 2)
    if not rows or not len(quads):
        return []
    f, size, p = frame(project, sf, rows)
    halves = 2 if size.east_west else 1
    reach = max(size.along, size.across) + size.depth + 0.01
    x0, y0 = quads[:, :, 0].min() - 0.01, quads[:, :, 1].min() - 0.01
    x1, y1 = quads[:, :, 0].max() + 0.01, quads[:, :, 1].max() + 0.01
    box = ((x0, y0), (x1, y0), (x1, y1), (x0, y1))
    out = []
    for row in rows:
        if not row.places:
            continue
        span = max(row.places) + reach              # no module of the row is further than this from its origin
        if row.x + span < x0 or row.x - span > x1 or row.y + span < y0 or row.y - span > y1:
            continue
        own = layout.row_frame(row.azimuth, size)
        along = size.across if row.turned else size.along
        u_o, v0 = own.to_work(row.x, row.y)
        work = [own.to_work(x, y) for x, y in box]
        umin, umax = min(u for u, _v in work), max(u for u, _v in work)
        vmin, vmax = min(v for _u, v in work), max(v for _u, v in work)
        if v0 + size.depth < vmin or v0 > vmax:
            continue
        keep = [i for i, u in enumerate(row.places) if u_o + u + along >= umin and u_o + u <= umax]
        if keep:
            out.append(layout.Row(row.id, row.x, row.y, row.azimuth, [row.places[i] for i in keep],
                                  [row.slot_key(i * halves + h) for i in keep for h in range(halves)], row.turned))
    if not out:
        return []
    placed = layout.modules_of(out, project.module_of(sf), project.fill_params(sf), project.surface_of(sf),
                               set(sf.removed) | set(skip))
    return [m.corners for m in placed]


def lies_over(project, sf, rows: list[layout.Row], new: list[layout.Row], params: layout.Params | None = None) -> str:
    """Why the modules of the rows `new` (with `params`, else the sub-field's) cannot lie where they are, or "": out of
    the room of the sub-field (room.out_of: the roof for one drawn as modules, its outline for any other; the
    acceptance on a roof from IFC, 28/11/2026, found a row of east-west pairs laid half over the edge of an area), on
    the modules of `rows` still in the sub-field (those taken out by hand left out: a row drawn in a sub-field already
    full of modules was laid over them, Daniel 27/11/2026, point 4), or on the modules of another sub-field on its
    surface (room.on_others, PIANO_POSA_R00 P1)."""
    mine = corners(project, sf, new, params)
    if not mine:
        return ""
    out = room.out_of(project, sf, mine)
    if out:
        return (ngettext("{n} module of the row would leave the roof: draw it shorter or elsewhere",
                         "{n} modules of the row would leave the roof: draw it shorter or elsewhere", out)
                if sf.flush else
                ngettext("{n} module of the row would leave the area of the sub-field: draw it shorter or elsewhere",
                         "{n} modules of the row would leave the area of the sub-field: draw it shorter or elsewhere",
                         out)).format(n=out)
    if rows:
        if room.on_own(mine, near(project, sf, rows, mine)):
            return _("The row would lie over modules already laid: draw it where the sub-field is free.")
    return room.reason_others(project, room.on_others(project, sf, mine))


def new_id(rows: list[layout.Row]) -> str:
    """An id for a new row, «f» and a number past every row's and every key's: the keys of the modules exploded
    out of a row keep its id, and a new row must not take them."""
    used = 0
    for r in rows:
        for text in [r.id] + [k.partition(":")[0] for k in r.keys]:
            if text.startswith("f") and text[1:].isdigit():
                used = max(used, int(text[1:]))
    return f"f{used + 1}"


def _store(sf, rows: list[layout.Row], project=None) -> None:
    sf.rows = [r.as_dict() for r in rows]
    sf.manual = True
    sf.filled = True
    if project is not None:
        refresh_outline(project, sf)


def refresh_outline(project, sf) -> None:
    """A sub-field that is its modules (R445) keeps its outline flush with them: made again from its rows, less the
    modules taken out by hand, after every change of them. Nothing for the others."""
    if sf.flush and sf.rows:
        ring = outline(project, sf, sf.hand_rows(), sf.removed)
        if ring:
            sf.ring = ring


def take(project, sfid: str, result=None) -> Callable:
    """The change that makes a sub-field by hand, with the rows of its layout (`result`); nothing if it is already."""
    sf = _subfield(project, sfid)
    rows = None if sf.manual else [r for r in rows_now(project, sf, result) if r.places]

    def change(p):
        sf = _subfield(p, sfid)
        if not sf.manual:
            _store(sf, rows or [], p)
    return change


def _hand(project, sfid: str, result) -> list[layout.Row]:
    """The rows a change works on: the sub-field's by hand, or those of its layout (rows without places left out)."""
    sf = _subfield(project, sfid)
    return [r for r in rows_now(project, sf, result) if r.places or sf.manual]


def _row(rows: list[layout.Row], rid: str) -> layout.Row:
    found = next((r for r in rows if r.id == rid), None)
    if found is None:
        raise ValueError(_("there is no such row"))
    return found


# drawing a row

def places_along(length: float, size: layout.Sizes, p: layout.Params) -> list[float]:
    """Where the places of a row `length` metres long start, from its origin: as many modules as fit with the gap
    between them, in tables of the sub-field's size (whole tables first) when it has them; at least one."""
    step = size.along + size.gap
    n = max(1, int((length + size.gap) // step + 1e-9))
    per = int(p.table_modules or 0)
    if per > 0:
        table_len = per * size.along + (per - 1) * size.gap
        tables = int((length + p.table_gap) // (table_len + p.table_gap) + 1e-9)
        if tables > 0:
            return [round(t * (table_len + p.table_gap) + k * step, 6) for t in range(tables) for k in range(per)]
    return [round(k * step, 6) for k in range(n)]


def line_azimuth(start, end, near: float, inside=None, either: bool = False) -> float:
    """The azimuth of a row whose front edge runs from `start` to `end`: square to the line, on the side closest to
    `near` (the sub-field's rows); `near` itself for a line of no length. When both sides are as close, or when
    either will do (`either`: an east-west pair faces both ways), the row goes from the line towards `inside` (the
    middle of the sub-field) rather than out of it."""
    import math
    dx, dy = float(end[0]) - float(start[0]), float(end[1]) - float(start[1])
    if math.hypot(dx, dy) < 1e-9:
        return near
    bearing = math.degrees(math.atan2(dx, dy))
    sides = [geo.bearing_to_azimuth(bearing + turn) for turn in (90.0, -90.0)]
    off = [abs((a - near + 180.0) % 360.0 - 180.0) for a in sides]
    if inside is not None and (either or abs(off[0] - off[1]) < 1e-6):
        tx, ty = float(inside[0]) - float(start[0]), float(inside[1]) - float(start[1])
        # the back of the row (away from the side it faces) towards the middle
        return round(max(sides, key=lambda a: -(geo.facing_vector(a)[0] * tx + geo.facing_vector(a)[1] * ty)), 6)
    return round(sides[0] if off[0] <= off[1] else sides[1], 6)


def line_row(project, sf, start, end, rows: list[layout.Row], rid: str | None = None,
             params: layout.Params | None = None) -> layout.Row:
    """The row from `start` to `end` (plan points): its front edge starts at `start` and runs along the line drawn
    (R280: the row follows the line, its modules square to it, facing the side of the sub-field's rows) as far as
    `end`, with the module, the gap, the tables of the sub-field (`params`, or its own). On a pitch the length is
    measured on it."""
    from shapely.geometry import Polygon
    f, size, p = frame(project, sf, rows, params)
    middle = Polygon([tuple(map(float, q)) for q in sf.ring]).centroid
    f = layout.row_frame(line_azimuth(start, end, f.azimuth, (middle.x, middle.y), size.east_west), size)
    us, vs = f.to_work(float(start[0]), float(start[1]))
    ue, _ve = f.to_work(float(end[0]), float(end[1]))
    length = abs(ue - us)
    places = places_along(length, size, p)
    span = places[-1] + size.along
    u0 = us if ue >= us else us - span
    x, y = f.to_plan(u0, vs)
    return layout.Row(rid or new_id(rows), x, y, f.azimuth, places)


def slope_of(project, sf) -> float | None:
    """The slope in degrees of the surface `sf` lies on (its pitch, or its own plane of an IFC placement area), None
    on the ground: what model.mountings_for asks (D5)."""
    if project.building(sf.building) is None and (sf.support is None or not sf.support.enabled):
        return None
    return float(project.surface_of(sf).tilt)


def drawing(project, sf, rows: list[layout.Row], east_west: bool = False):
    """The sub-field as a row drawn in it will lie there (PIANO_POSA_R00 P3, Daniel 28/11/2026, D1): one with modules
    keeps its mounting and its module, and an east-west row in one of another mounting is refused with the reason (its
    rows gave way before, the modules gone without a word); one with none takes, at its first drawing, the mounting
    and the module chosen in the defaults (an IFC placement area, a sub-field emptied), east-west with its tool. A
    mounting its surface cannot take (D5, model.mountings_for) gives way to the surface's; the East-west tool is
    refused there. (the sub-field to lay in, the mounting it takes or None when it keeps its own)."""
    from meridiana.core.model import model
    limit, slope = model.slope_limit(project), slope_of(project, sf)
    if any(r.places for r in rows):
        if east_west and project.fill_params(sf).mounting != "east_west":
            from meridiana.core.model import imported
            raise ValueError(_("«{name}» has modules of another mounting: convert it to east-west pairs in its "
                               "panel, or draw the pairs where the roof is free").format(
                name=imported.namer(project).subfield(sf) or sf.id))
        return sf, None
    if east_west:
        why = model.mounting_refused("east_west", slope, limit)
        if why:
            raise ValueError(why)
        mounting = "east_west"
    else:
        # «As the surface» (nothing chosen): what its slope proposes, a flat roof up to model.flat_slope
        chosen = project.default_params().get("mounting")
        own = model.proposed_mounting(slope, model.flat_slope(project))
        mounting = chosen if chosen and not model.mounting_refused(chosen, slope, limit) else own
    probe = copy.deepcopy(sf)
    probe.params["mounting"] = mounting
    probe.module = project.default_module()
    return probe, mounting


def _first(p, target, first: str | None, module) -> None:
    """The first laying of an empty area (drawing, D1): the defaults' mounting and module written into it, the mounting
    only when it is not the surface's own, as a file of before has it (model.new_subfield does the same)."""
    if first is None:
        return
    target.params["mounting"], target.module = first, module
    target.removed = []
    bare = copy.copy(target)
    bare.params = {k: v for k, v in target.params.items() if k != "mounting"}
    if p.fill_params(bare).mounting == first:
        target.params.pop("mounting")


def area_rows(project, sfid: str, ring, result=None):
    """An area drawn as modules (the «Layout» tool) where an area already is (landing, 1 or 2): the grid of the drawing
    in the area's room, with its mounting and module, an empty one the defaults' (D1). (the area as laid, the rows by
    hand it holds, the new rows, the mounting of a first laying or None). The preview and the drawing (draw_area)."""
    from shapely.geometry import Polygon
    sf = _subfield(project, sfid)
    rows = _hand(project, sfid, result) if sf.filled or sf.manual else []
    lay_in, first = drawing(project, sf, rows)
    probe = copy.deepcopy(lay_in)
    shape = Polygon(ring).buffer(0)
    if not sf.flush:                            # an area of its own outline: the drawing inside it
        shape = shape.intersection(Polygon(sf.ring).buffer(0))
    if shape.is_empty or shape.geom_type != "Polygon" or shape.area < 0.5:
        raise ValueError(_("Draw the modules inside the area of the sub-field."))
    if Polygon(ring).buffer(0).within(Polygon(sf.ring).buffer(1e-6)):
        probe.ring = [[float(x), float(y)] for x, y in ring]              # as drawn, its first side first
    else:
        from shapely.geometry.polygon import orient
        probe.ring = [[round(float(x), 4), round(float(y), 4)] for x, y in list(orient(shape).exterior.coords)[:-1]]
    used = int(new_id(rows)[1:])
    # the grid along the first side drawn, as a new area drawn as modules; where it lays none (east-west pairs on a
    # turned IFC area), the grid the automatic layout finds in the same outline
    laid = [r for r in drawn_grid(project, probe) if r.places] or [r for r in grid(project, probe) if r.places]
    fresh = [layout.Row(f"f{used + i}", r.x, r.y, r.azimuth, list(r.places), [], r.turned) for i, r in enumerate(laid)]
    if not fresh:
        raise ValueError(_("No module fits in what was drawn: draw it larger."))
    return lay_in, rows, fresh, first


def draw_area(project, sfid: str, ring, result=None) -> Callable:
    """The change that lays the grid of an area drawn as modules into the area under it (area_rows), as rows by hand,
    in one step. Refused, with the reason, where the modules would leave its room or lie on modules."""
    lay_in, rows, fresh, first = area_rows(project, sfid, ring, result)
    params = project.fill_params(lay_in) if first is not None else None
    why = lies_over(project, lay_in, rows, fresh, params)
    if why:
        raise ValueError(why)

    def change(p):
        target = _subfield(p, sfid)
        _first(p, target, first, lay_in.module)
        _store(target, rows + fresh, p)
    return change


def draw(project, sfid: str, start, end, result=None, east_west: bool = False) -> Callable:
    """The change that adds the row drawn from `start` to `end` to the sub-field, which becomes (or stays) by hand
    and laid; the change gives the new row's id. Its mounting and its module are the sub-field's, or at the first
    drawing the defaults' (`drawing`, D1); with `east_west` (the East-west tool, R279) the row is of east-west pairs,
    in a sub-field of pairs or without modules."""
    sf = _subfield(project, sfid)
    rows = _hand(project, sfid, result) if sf.filled or sf.manual else []
    lay_in, first = drawing(project, sf, rows, east_west)
    params = project.fill_params(lay_in) if first is not None else None
    row = line_row(project, lay_in, start, end, rows, params=params)
    why = lies_over(project, lay_in, rows, [row], params)
    if why:
        raise ValueError(why)

    def change(p):
        target = _subfield(p, sfid)
        _first(p, target, first, lay_in.module)
        _store(target, rows + [row], p)
        return row.id
    return change


# the rows by hand

def remove(project, sfid: str, rid: str, result=None) -> Callable:
    """The change that takes a row away, with the modules of it taken out by hand."""
    rows = _hand(project, sfid, result)
    gone = _row(rows, rid)
    f, size, _p = frame(project, _subfield(project, sfid), rows)
    keys = set(layout.row_keys(gone, size))

    def change(p):
        sf = _subfield(p, sfid)
        sf.removed = [k for k in sf.removed if k not in keys]
        _store(sf, [r for r in rows if r.id != rid], p)
    return change


def append(project, sfid: str, rid: str, result=None) -> Callable:
    """«Add a row at the back»: a row like `rid`, one pitch behind the last row of the sub-field (the pitch of its
    layout); the change gives its id."""
    sf = _subfield(project, sfid)
    rows = _hand(project, sfid, result)
    like = _row(rows, rid)
    f, size, p = frame(project, sf, rows)
    pitch = float(getattr(result, "pitch", 0.0) or 0.0) if result is not None and not isinstance(result, Exception) \
        else 0.0
    pitch = max(pitch, size.depth)
    own = layout.row_frame(like.azimuth, size)       # the frame of the row it is like
    u0, _v = own.to_work(like.x, like.y)
    back = max(own.to_work(r.x, r.y)[1] for r in rows if abs(r.azimuth - like.azimuth) < 1e-6)
    x, y = own.to_plan(u0, back + pitch)
    row = layout.Row(new_id(rows), x, y, like.azimuth, list(like.places), turned=like.turned)
    _stays(project, sf, rows, [], [row], "row", out=False)

    def change(q):
        _store(_subfield(q, sfid), rows + [row], q)
        return row.id
    return change


def resize(project, sfid: str, rid: str, point, result=None) -> Callable:
    """«Shorten or lengthen»: the end of the row dragged to `point`; its places as far as the point reaches along
    it, at least one; added places take the row's last step (the module and the gap for a row of one)."""
    sf = _subfield(project, sfid)
    rows = _hand(project, sfid, result)
    row = _row(rows, rid)
    f, size, p = frame(project, sf, rows)
    own = layout.row_frame(row.azimuth, size)
    u_o, _v = own.to_work(row.x, row.y)
    reach = own.to_work(float(point[0]), float(point[1]))[0] - u_o
    along = size.across if row.turned else size.along
    step = row.places[-1] - row.places[-2] if len(row.places) > 1 else along + size.gap
    places = [u for u in row.places if u + along <= reach + 1e-6] or row.places[:1]
    while places[-1] + step + along <= reach + 1e-6:
        places.append(round(places[-1] + step, 6))
    halves = 2 if size.east_west else 1
    keys = list(row.keys[:len(places) * halves])
    new = layout.Row(row.id, row.x, row.y, row.azimuth, places, keys, row.turned)
    _stays(project, sf, rows, [row], [new], "row", out=False)

    def change(q):
        _store(_subfield(q, sfid), [new if r.id == rid else r for r in rows], q)
    return change


def explode(project, sfid: str, rid: str | None = None, result=None) -> Callable:
    """«Explode»: each place of the row (of every row with `rid` None) becomes a row of one place where it was, with
    the keys its modules had: the strings and the modules taken out stay on them. The change gives the new ids."""
    sf = _subfield(project, sfid)
    rows = _hand(project, sfid, result)
    if rid is not None:
        _row(rows, rid)
    out, made = _exploded(project, sf, rows, rid)

    def change(q):
        _store(_subfield(q, sfid), out, q)
        return made
    return change


def _exploded(project, sf, rows: list[layout.Row], rid: str | None) -> tuple[list[layout.Row], list[str]]:
    """The rows with those to explode (`rid`, or all) made rows of one place each, and the ids of the new ones."""
    f, size, _p = frame(project, sf, rows)
    halves = 2 if size.east_west else 1
    out: list[layout.Row] = []
    made: list[str] = []
    number = int(new_id(rows)[1:])           # the ids of the new rows, past every row's and key's
    for row in rows:
        if (rid is not None and row.id != rid) or row.count <= 1:
            out.append(row)
            continue
        own = layout.row_frame(row.azimuth, size)
        u_o, v0 = own.to_work(row.x, row.y)
        for i, u in enumerate(row.places):
            x, y = own.to_plan(u_o + u, v0)
            one = layout.Row(f"f{number}", x, y, row.azimuth, [0.0],
                             [row.slot_key(i * halves + h) for h in range(halves)], row.turned)
            number += 1
            out.append(one)
            made.append(one.id)
    return out, made


def turn(project, sfid: str, rid: str, result=None) -> Callable:
    """Turn a module exploded by 90° about its middle (Aurora's double click): the module's other side along the
    row. A row of more places is turned only by its sub-field: refused, with the reason."""
    sf = _subfield(project, sfid)
    rows = _hand(project, sfid, result)
    row = _row(rows, rid)
    if row.count != 1:
        raise ValueError(_("only a module on its own turns: explode the row first"))
    f, size, p = frame(project, sf, rows)
    module = project.module_of(sf)
    before = layout.Sizes.of(module, p, size.tilt, row.turned)
    after = layout.Sizes.of(module, p, size.tilt, not row.turned)
    own = layout.row_frame(row.azimuth, size)
    u_o, v0 = own.to_work(row.x, row.y)
    cu, cv = u_o + before.along / 2, v0 + before.depth / 2
    x, y = own.to_plan(cu - after.along / 2, cv - after.depth / 2)
    new = layout.Row(row.id, x, y, row.azimuth, [0.0], list(row.keys), not row.turned)
    _stays(project, sf, rows, [row], [new], "module", out=False)

    def change(q):
        _store(_subfield(q, sfid), [new if r.id == rid else r for r in rows], q)
    return change


def _stays(project, sf, rows: list[layout.Row], old: list[layout.Row], new: list[layout.Row], what: str,
           out: bool = True) -> None:
    """A change of the rows `old` into `new` within the sub-field (room.py): refused, with the reason, when it takes
    their modules further out of their room (`out`: a move; a row drawn, lengthened or added over the edge is kept,
    drawn red), onto another module of the sub-field (`rows` all of them, those taken out by hand left out) or onto
    the modules of another sub-field on its surface (PIANO_POSA_R00, P1). `what`: "row" or "module"."""
    moved, before = corners(project, sf, new), corners(project, sf, old)
    if out and room.further_out(project, sf, moved, before):
        raise ValueError(_("a row stays in its sub-field: this would take it out") if what == "row" else
                         _("a module stays in its sub-field: this would take it out"))
    keys = {k for r in old for k in layout.row_keys(r, frame(project, sf, rows)[1])}
    if room.on_own(moved, near(project, sf, rows, moved, keys)):
        raise ValueError(_("no room for a module here: it would lie on the modules beside it"))
    why = room.reason_others(project, room.on_others(project, sf, moved))
    if why:
        raise ValueError(why)


def translate(project, sfid: str, rid: str, dx: float, dy: float, result=None) -> Callable:
    """Move a row (a module exploded is a row of one) `dx` m East and `dy` m North, within its sub-field: one that
    would take its modules further out of it is refused, with the reason (the keys stay: the strings follow)."""
    sf = _subfield(project, sfid)
    rows = _hand(project, sfid, result)
    row = _row(rows, rid)
    new = layout.Row(row.id, round(row.x + float(dx), DECIMALS), round(row.y + float(dy), DECIMALS), row.azimuth,
                     list(row.places), list(row.keys), row.turned)
    _stays(project, sf, rows, [row], [new], "row")

    def change(q):
        _store(_subfield(q, sfid), [new if r.id == rid else r for r in rows], q)
    return change


def _with_key(rows: list[layout.Row], key: str) -> layout.Row | None:
    """The row one of whose places holds the module `key`."""
    return next((r for r in rows for slot in range(max(len(r.keys), 2 * r.count)) if r.slot_key(slot) == key), None)


def move_module(project, sfid: str, key: str, dx: float, dy: float, result=None) -> Callable:
    """Move one module `dx` m East and `dy` m North, within its sub-field (R295): its row is exploded where it was and
    the module's place, a row of one now, moves. The keys stay, so the strings follow; on a place shared with another
    module (a pair facing east and west) the place moves whole. One that would leave the sub-field is refused."""
    sf = _subfield(project, sfid)
    rows = _hand(project, sfid, result)
    home = _with_key(rows, key)
    if home is None:
        raise ValueError(_("this module is not on a row of its sub-field"))
    alone = _exploded(project, sf, rows, home.id)[0] if home.count > 1 else rows
    row = _with_key(alone, key)
    new = layout.Row(row.id, round(row.x + float(dx), DECIMALS), round(row.y + float(dy), DECIMALS), row.azimuth,
                     list(row.places), list(row.keys), row.turned)
    _stays(project, sf, alone, [row], [new], "module")

    def change(q):
        _store(_subfield(q, sfid), [new if r.id == row.id else r for r in alone], q)
    return change


def delete_module(project, sfid: str, key: str, result=None) -> Callable:
    """Delete on a module: a module on its own (a row of one place and one module) goes with its row; any other is
    taken out by hand (SubField.removed), as before task 16c."""
    sf = _subfield(project, sfid)
    rid = None
    if sf.manual:
        f, size, _p = frame(project, sf, sf.hand_rows())
        for r in sf.hand_rows():
            if r.count == 1 and size.stack == 1 and not size.east_west and r.slot_key(0) == key:
                rid = r.id
    if rid is not None:
        return remove(project, sfid, rid, result)

    def change(p):
        target = _subfield(p, sfid)
        if key not in target.removed:
            target.removed.append(key)
        refresh_outline(p, target)
    return change


def delete_modules(project, sfid: str, keys: list[str], result=None) -> Callable:
    """Delete on many modules of a sub-field, as one change: as delete_module for each."""
    sf = _subfield(project, sfid)
    wanted = set(keys)
    gone: dict[str, layout.Row] = {}
    if sf.manual:
        f, size, _p = frame(project, sf, sf.hand_rows())
        if size.stack == 1 and not size.east_west:
            gone = {r.id: r for r in sf.hand_rows() if r.count == 1 and r.slot_key(0) in wanted}
    alone = {r.slot_key(0) for r in gone.values()}

    def change(p):
        target = _subfield(p, sfid)
        if gone:
            _store(target, [r for r in target.hand_rows() if r.id not in gone], p)
        target.removed = [k for k in target.removed if k not in alone]
        target.removed += [k for k in keys if k not in alone and k not in target.removed]
        refresh_outline(p, target)
    return change


def _fresh_key(rows: list[layout.Row], removed, rid: str) -> str:
    """A key «rid:n» no module of the sub-field has, nor one taken out (with its levels, «rid:n:level»)."""
    taken = {r.slot_key(slot) for r in rows for slot in range(max(len(r.keys), 2 * r.count))}
    taken.update(str(k).rsplit(":", 1)[0] for k in removed if str(k).count(":") >= 2)
    taken.update(str(k) for k in removed)
    n = 0
    while f"{rid}:{n}" in taken:
        n += 1
    return f"{rid}:{n}"


def add_module(project, sfid: str, point, result=None) -> Callable:
    """«Add a module» where the designer points (06/11/2026), one, never a whole row: a module taken out by hand
    under the point comes back; else the row whose line the point is on gets one place there, at the row's step from
    its nearest place (past an end or in a gap), the other modules keeping their keys and places; else a row of one
    module at the point, facing as the others. Refused on a module already there, with no room between two, or
    where the module would leave the sub-field."""
    from shapely.geometry import Point, Polygon
    sf = _subfield(project, sfid)
    here = Point(float(point[0]), float(point[1]))
    rows = _hand(project, sfid, result)
    if not rows:
        raise ValueError(_("lay the modules first: a module goes on a row of its sub-field"))
    placed = layout.modules_of(rows, project.module_of(sf), project.fill_params(sf), project.surface_of(sf))
    under = [m for m in placed if Polygon(m.corners).buffer(1e-6).contains(here)]
    back = next((m for m in under if m.key in sf.removed), None)
    if back is not None:
        def restore(q):
            target = _subfield(q, sfid)
            target.removed = [k for k in target.removed if k != back.key]
            refresh_outline(q, target)
        return restore
    # R445, decision 3: a module set aside on an obstacle or off the roof (drawn red) comes back with a click, the
    # designer's call; the checks say it stands on the obstacle
    aside = next((m for m in getattr(result, "blocked", None) or [] if Polygon(m.corners).buffer(1e-6).contains(here)),
                 None)
    if aside is not None and aside.key not in sf.kept:
        def keep(q):
            target = _subfield(q, sfid)
            if aside.key not in target.kept:
                target.kept.append(aside.key)
        return keep
    if under:
        raise ValueError(_("there is a module here already"))
    f, size, p = frame(project, sf, rows)
    halves = 2 if size.east_west else 1
    ordered = sorted(rows, key=lambda r: footprint(project, sf, [r]).distance(here))
    for row in ordered:
        if not row.places:
            continue
        own = layout.row_frame(row.azimuth, size)
        along = size.across if row.turned else size.along
        u_o, _v = own.to_work(row.x, row.y)
        start = own.to_work(here.x, here.y)[0] - u_o - along / 2
        steps = sorted(b - a for a, b in zip(row.places, row.places[1:], strict=False) if b - a > 1e-6)
        step = steps[0] if steps else along + size.gap
        near = min(row.places, key=lambda u: abs(u - start))
        place = round(near + round((start - near) / step) * step, 6)
        alone = layout.Row(row.id, row.x, row.y, row.azimuth, [place], [], row.turned)
        if not any(Polygon(c).buffer(1e-6).contains(here) for c in corners(project, sf, [alone])):
            continue        # the point is not on this row's line
        if any(abs(place - u) < along + size.gap - 1e-6 for u in row.places):
            raise ValueError(_("no room for a module here: it would lie on the modules beside it"))
        at = sum(1 for u in row.places if u < place)
        keys = [row.slot_key(slot) for slot in range(row.count * halves)]
        fresh = []
        for _half in range(halves):
            fresh.append(_fresh_key(rows + [layout.Row(row.id, 0, 0, 0, [], keys + fresh)], sf.removed, row.id))
        places = row.places[:at] + [place] + row.places[at:]
        keys = keys[:at * halves] + fresh + keys[at * halves:]
        new = layout.Row(row.id, row.x, row.y, row.azimuth, places, keys, row.turned)
        _stays(project, sf, rows, [row], [new], "module")

        def change(q, new=new):
            _store(_subfield(q, sfid), [new if r.id == new.id else r for r in rows], q)
        return change
    like = ordered[0]
    own = layout.row_frame(like.azimuth, size)
    along = size.across if like.turned else size.along
    u, v = own.to_work(here.x, here.y)
    probe = layout.Row("probe", *own.to_plan(u - along / 2, v), like.azimuth, [0.0], [], like.turned)
    shape = footprint(project, sf, [probe])
    dx, dy = here.x - shape.centroid.x, here.y - shape.centroid.y
    one = layout.Row(new_id(rows), round(probe.x + dx, DECIMALS), round(probe.y + dy, DECIMALS), like.azimuth, [0.0],
                     [], like.turned)
    _stays(project, sf, rows, [], [one], "module")

    def single(q):
        _store(_subfield(q, sfid), rows + [one], q)
    return single


def _lines(project, sf, rows: list[layout.Row]):
    """The modules of `rows` on their lines: rows facing the same way whose front edges are within LINE_TOLERANCE
    stand on one line, whatever row they belong to (a row exploded into rows of one module stays a line). Gives
    {(azimuth, turned): [[v, [(u, row index, place index)...]]...]} in the work frame of each facing, u and v sorted."""
    f, size, _p = frame(project, sf, rows)
    out: dict = {}
    for ri, row in enumerate(rows):
        own = layout.row_frame(row.azimuth, size)
        u_o, v = own.to_work(row.x, row.y)
        lines = out.setdefault((round(row.azimuth, 4), bool(row.turned)), [])
        line = next((ln for ln in lines if abs(ln[0] - v) <= layout.LINE_TOLERANCE), None)
        if line is None:
            line = [v, []]
            lines.append(line)
        line[1] += [(u_o + place, ri, pi) for pi, place in enumerate(row.places)]
    for lines in out.values():
        lines.sort(key=lambda ln: ln[0])
        for ln in lines:
            ln[1].sort()
    return out, size


def respace(project, sfid: str, gap: float | None = None, row_gap: float | None = None, keys=(),
            result=None) -> Callable:
    """The change that spaces the modules already laid of a sub-field (Daniel 27/11/2026, point 8, the requirement
    made precise): `gap` the free distance between the edges of the modules next to each other on a line, `row_gap`
    the free distance between the back edge of a line and the front edge of the next, both in metres on the plan
    across the work frame (on the slope for a flush row on a pitch). The first module of each line and the first line
    stay where they are; the others move, with their ids, their order, their facing and their strings: nothing is
    laid again and no module goes. With `keys` only the lines holding those modules (gap) or from the first of them
    on (row_gap). Refused with the reason, nothing changed, when a module would leave the sub-field's area (one by
    hand), the roof, or come onto an obstacle with its clearance. The parameter is written with the geometry, so the
    value shown is the one applied. The rows that move become rows by hand, if they were not."""
    sf = _subfield(project, sfid)
    rows = _hand(project, sfid, result)
    if not rows:
        raise ValueError(_("lay the modules first: a module goes on a row of its sub-field"))
    if (gap is not None and gap < 0) or (row_gap is not None and row_gap < 0):
        raise ValueError(_("a distance cannot be negative"))
    grouped, size = _lines(project, sf, rows)
    if size.east_west:
        raise ValueError(_("east-west pairs keep their spacing: change it on the sub-field laid again"))
    wanted = {str(k) for k in keys}

    def picked(ri, pi):
        """Whether the place `pi` of row `ri` holds a module asked for (its key, or a level of it: the key, «:» and the level)."""
        own = rows[ri].slot_key(pi)
        return not wanted or any(k == own or k.startswith(own + ":") for k in wanted)

    new_u: dict = {}           # (row index, place index) -> u
    new_v: dict = {}           # row index -> v
    for (_azimuth, turned), lines in grouped.items():
        along = size.across if turned else size.along
        depth = size.along if turned else size.depth
        chosen = [ln for ln in lines if any(picked(ri, pi) for _u, ri, pi in ln[1])]
        if gap is not None:
            for _v, entries in chosen:
                u = entries[0][0]
                for i, (_u, ri, pi) in enumerate(entries):
                    if i:
                        u += along + gap
                    new_u[(ri, pi)] = u
        if row_gap is not None and chosen:
            start = lines.index(chosen[0])
            v = lines[start][0]
            for i, (_line_v, entries) in enumerate(lines[start:]):
                if i:
                    v += depth + row_gap
                for _u, ri, _pi in entries:
                    new_v[ri] = v
    moved = []
    for ri, row in enumerate(rows):
        own = layout.row_frame(row.azimuth, size)
        u_o, v_o = own.to_work(row.x, row.y)
        us = [new_u.get((ri, pi), u_o + place) for pi, place in enumerate(row.places)]
        v = new_v.get(ri, v_o)
        first = min(us) if us else u_o
        x, y = own.to_plan(first, v)
        moved.append(layout.Row(row.id, round(x, DECIMALS), round(y, DECIMALS), row.azimuth,
                                [round(u - first, 6) for u in us], list(row.keys), row.turned))
    p = project.fill_params(sf)
    module, surface = project.module_of(sf), project.surface_of(sf)
    placed = layout.modules_of(moved, module, p, surface, set(sf.removed))
    if len(layout.overlapping([m.corners for m in placed])):
        raise ValueError(_("the modules would lie on each other: give the rows more room"))
    roof = room.host(project, sf) if sf.flush else None      # the roof less the perimeter distance (D4)
    if roof:
        before = {m.key for m in layout.set_aside(layout.modules_of(rows, module, p, surface, set(sf.removed)), roof,
                                                   p, project.exclusions_of(sf), set(sf.kept))[1]}
        after = layout.set_aside(placed, roof, p, project.exclusions_of(sf), set(sf.kept))[1]
        new = [m for m in after if m.key not in before]
        if new:
            raise ValueError(ngettext(
                "no room: {n} module would leave the roof or come onto an obstacle with its clearance; widen the room, "
                "move what is in the way or take modules out, then try again",
                "no room: {n} modules would leave the roof or come onto an obstacle with its clearance; widen the "
                "room, move what is in the way or take modules out, then try again", len(new)).format(n=len(new)))
    elif not sf.flush and room.further_out(project, sf, corners(project, sf, moved), corners(project, sf, rows)):
        raise ValueError(_("no room: the modules would leave the area of the sub-field; widen it or take modules out, "
                           "then try again"))
    why = room.reason_others(project, room.on_others(project, sf, [m.corners for m in placed]))
    if why:
        raise ValueError(why)

    def change(q):
        target = _subfield(q, sfid)
        if gap is not None:
            target.params["gap"] = gap
        if row_gap is not None and p.mounting in layout.FLUSH:
            target.params["flush_row_gap"] = row_gap
        elif row_gap is not None:           # tilted rows: the pitch written, front edge to front edge
            target.params["pitch_mode"], target.params["pitch"] = "value", round(size.depth + row_gap, 4)
        _store(target, moved, q)
    return change


GROW_SLACK = 0.25       # m past one pitch of its rows: an area drawn as modules takes what is laid beside it


def _surface_at(project, at):
    """The building and the index of its pitch under the point `at` (a flat roof: its one pitch), or (None, None)."""
    from shapely.geometry import Point, Polygon
    here = Point(float(at[0]), float(at[1]))
    b = next((b for b in project.buildings if len(b.footprint) >= 3
              and Polygon(b.footprint).buffer(1e-6).covers(here)), None)
    if b is None:
        return None, None
    return b, next((i for i, q in enumerate(b.pitches()) if len(q.ring) >= 3
                    and Polygon(q.ring).buffer(1e-6).covers(here)), 0)


def landing(project, at, prefer: str | None = None, footprint=None, grow: bool = True):
    """Where what is laid at the point `at` ends up: one rule for every gesture that lays modules, the row, the paste
    of modules, the area drawn as modules (Daniel 28/11/2026: «non può crearsi automaticamente quando inserisco la fila
    di pannelli? ... se c'è già area di posa eredita quella presente sotto? anche sugli altri comandi?»).
    (the sub-field it goes into or None; (building, index of the pitch) of the new area or None; why not, or "").
    1. the sub-field under `at` (`prefer`, the one selected, where two overlap): what is laid joins it and takes its
       mounting and module, an empty one those of the defaults (drawing, D1);
    2. else an area drawn as modules on the same surface that what is laid touches (its `footprint`, the modules'
       corners), or whose outline is within one pitch of its rows (front edge to front edge, layout.spacing) and
       GROW_SLACK of it (of `at` without a footprint): it grows, its outline following them. Touching two such areas is refused (areas never
       merge); near two, the nearest takes it;
    3. else the pitch or flat roof under `at`: a new area drawn as modules with the defaults, its outline on its modules;
    4. else nothing to lay on (the ground is laid by drawing its area): refused with the reason."""
    from shapely.geometry import Point, Polygon
    here = Point(float(at[0]), float(at[1]))
    open_ = [s for s in project.subfields if not s.fixed_rack and len(s.ring) >= 3]
    under = [s for s in open_ if Polygon(s.ring).buffer(1e-6).covers(here)]
    if under:
        return next((s for s in under if s.id == prefer), under[0]), None, ""
    b, index = _surface_at(project, at)
    if b is None:
        return None, None, _("Modules are laid on a roof or in a sub-field: start on one.")
    if not grow:                            # the area under the point alone (row_landing asks the rest with the row)
        return None, (b, index), ""
    laid = layout.footprints(footprint) if footprint is not None and len(footprint) else None
    from shapely.ops import unary_union
    what = unary_union(list(laid)) if laid is not None else here       # the distance from what is laid, or the point
    best, nearest, touched = None, None, []
    for s in open_:
        if not (s.flush and s.rows and s.building == b.id and (b.pitch_index(s.pitch) or 0) == index):
            continue
        if laid is not None and layout.into(laid, Polygon(s.ring).buffer(0)).any():
            touched.append(s)
            continue
        rows = s.hand_rows()
        f, size, p = frame(project, s, rows)
        step = layout.spacing(size, p, rows[0].azimuth, project.site.lat, project.site.lon)[1]
        gap = Polygon(s.ring).distance(what)
        if gap <= max(step, size.depth) + GROW_SLACK and (nearest is None or gap < nearest):
            best, nearest = s, gap
    if len(touched) > 1:
        return None, None, _("It would join «{a}» and «{b}»: areas are not merged; lay it in one of them.").format(
            a=touched[0].name or touched[0].id, b=touched[1].name or touched[1].id)
    if touched or best is not None:
        return (touched or [best])[0], None, ""
    return None, (b, index), ""


def row_landing(project, start, end, east_west: bool = False, prefer: str | None = None, *, new_area: bool = False):
    """Where a row drawn from `start` to `end` ends up (landing, with its modules as drawn on a new area for the areas
    it touches): (the sub-field it joins, or None for a new area made with it, draw_free). ValueError with the
    reason. The one answer of the preview and of the click."""
    sf, host, why = landing(project, start, prefer, grow=False)
    if why:
        raise ValueError(why)
    if new_area:
        if sf is not None:
            raise ValueError(_("Start the new area on free roof space beside the existing area."))
        return None  # free_row checks the whole footprint against obstacles and other areas
    if sf is not None:
        return sf
    draft, row = _free_draft(project, start, end, east_west)
    placed = layout.modules_of([row], project.module_of(draft), project.fill_params(draft), project.surface_of(draft))
    sf, host, why = landing(project, start, prefer, [m.corners for m in placed])
    if why:
        raise ValueError(why)
    return sf


def free_row(project, start, end, east_west: bool = False):
    """A row drawn on a roof pitch with no sub-field under its start (Daniel 27/11/2026, point 4, his decision): the
    sub-field it will make, not yet in the project (the project's defaults, the pitch under the start as its host),
    and the row from `start` to `end` in it. ValueError with the reason when the start is on no roof, or the row
    would leave the roof, lie on an obstacle with its clearance or over another sub-field: nothing is made then."""
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    sf, row = _free_draft(project, start, end, east_west)
    placed = layout.modules_of([row], project.module_of(sf), project.fill_params(sf), project.surface_of(sf))
    others = [Polygon(s.ring).buffer(0) for s in project.subfields if len(s.ring) >= 3]
    if others and layout.into(layout.footprints([m.corners for m in placed]), unary_union(others)).any():
        raise ValueError(_("The row would lie over another sub-field: start it inside that one, or draw it where "
                           "the roof is free."))
    room.refuse_others(project, sf, [m.corners for m in placed])
    return sf, row


def _free_draft(project, start, end, east_west: bool = False):
    """The row from `start` to `end` on the new area at `start` (_new_area), its modules on the roof and off the
    obstacles (ValueError with the reason): (the draft sub-field, the row)."""
    sf, host, pitches, index = _new_area(project, start)
    if east_west:
        from meridiana.core.model import model
        why = model.mounting_refused("east_west", float(pitches[index].tilt) if pitches else 0.0,
                                     model.slope_limit(project))
        if why:
            raise ValueError(why)
        sf.params["mounting"] = "east_west"
    row = line_row(project, sf, start, end, [])          # the first row of a new area: new_id names it
    p = project.fill_params(sf)
    placed = layout.modules_of([row], project.module_of(sf), p, project.surface_of(sf))
    aside = layout.set_aside(placed, room.host(project, sf) or host, p, project.exclusions_of(sf))[1]
    if aside:
        raise ValueError(ngettext(
            "{n} module of the row would leave the roof or lie on an obstacle with its clearance: draw it shorter "
            "or elsewhere", "{n} modules of the row would leave the roof or lie on an obstacle with its clearance: "
            "draw it shorter or elsewhere", len(aside)).format(n=len(aside)))
    return sf, row


def _new_area(project, at):
    """The area drawn as modules that would be made at `at` on the surface under it, not yet in the project (the
    project's defaults, the pitch under `at` as its host): (sub-field, host ring, pitches, index). ValueError with the
    reason where nothing is under it to lay on."""
    b, index = _surface_at(project, at)
    if b is None:
        raise ValueError(_("Modules are laid on a roof or in a sub-field: start on one."))
    pitches = b.pitches()
    host = pitches[index].ring if pitches and pitches[index].tilt > 0 and len(pitches[index].ring) >= 3 \
        else b.footprint
    sf = project.new_subfield("_row", "", [list(map(float, q)) for q in host], b.id, b.pitch_ref(index))
    return sf, host, pitches, index


def _made(q, draft, rows):
    """The area of a draft (_new_area) put into the project `q` with its rows by hand: a sub-field that is its modules
    (R445), with the defaults. Its id."""
    sf = q.new_subfield(q.new_id("s"), _("Sub-field {n}").format(n=len(q.subfields) + 1), draft.ring, draft.building,
                        draft.pitch)
    sf.params = dict(draft.params)
    sf.flush, sf.removed, sf.kept = True, [], []
    q.add_subfield(sf)
    _store(sf, rows, q)
    return sf.id


def paste_free(project, items: list, point) -> Callable:
    """Modules pasted where no area is (landing, 3): the change that makes their area drawn as modules on the surface
    under `point`, with the defaults, and pastes them into it (paste_modules), in one step; it gives the new id.
    Refused with the reason as paste_modules refuses."""
    draft = _new_area(project, point)[0]
    trial = copy.deepcopy(project)
    trial.subfields.append(copy.deepcopy(draft))
    paste_modules(trial, draft.id, items, point)            # its reasons, before anything is made

    def change(q):
        sid = _made(q, draft, [])
        paste_modules(q, sid, items, point)(q)
        return sid
    return change


def draw_free(project, start, end, east_west: bool = False) -> Callable:
    """The change that makes the sub-field of a row drawn on a free pitch (free_row) with that row, in one step: a
    sub-field that is its modules (R445), on that pitch, with the project's defaults. It gives the new id."""
    draft, row = free_row(project, start, end, east_west)

    return lambda q: _made(q, draft, [row])


def lone_module(project, sf, centre, azimuth: float, turned: bool, rid: str) -> layout.Row:
    """A row of one module of `sf` with its middle at `centre` (plan), facing `azimuth`: a module pasted (R759)."""
    f, size, p = frame(project, sf, [])
    own = layout.row_frame(azimuth, size)
    along = size.across if turned else size.along
    u, v = own.to_work(float(centre[0]), float(centre[1]))
    probe = layout.Row("probe", *own.to_plan(u - along / 2, v), azimuth, [0.0], [], turned)
    shape = footprint(project, sf, [probe])
    dx, dy = float(centre[0]) - shape.centroid.x, float(centre[1]) - shape.centroid.y
    return layout.Row(rid, round(probe.x + dx, DECIMALS), round(probe.y + dy, DECIMALS), azimuth, [0.0], [], turned)


def paste_modules(project, sfid: str, items: list, point, result=None) -> Callable:
    """The change that pastes modules taken elsewhere (Daniel 27/11/2026, point 7) into the sub-field `sfid`, which
    becomes (or stays) by hand: `items` are (dx, dy, azimuth, turned), each module's middle from the middle of those
    taken, so that they keep their places to each other around `point`. Each is a row of one module, facing as it
    did. Refused with the reason when one would leave the sub-field or lie on a module, there or pasted with it. The
    change gives the keys of the modules pasted."""
    sf = _subfield(project, sfid)
    rows = _hand(project, sfid, result) if sf.filled or sf.manual else []
    taken = [m.corners for m in layout.modules_of(rows, project.module_of(sf), project.fill_params(sf),
                                                  project.surface_of(sf), set(sf.removed))]
    sf, first = drawing(project, sf, rows)          # an empty area takes the defaults' mounting and module (D1)
    made: list[layout.Row] = []
    gone = layout.Row("removed", 0, 0, 0, [], [str(k) for k in sf.removed])   # their ids are not given again
    x, y = float(point[0]), float(point[1])
    for dx, dy, azimuth, turned in items:
        rid = new_id(rows + made + [gone])
        one = lone_module(project, sf, (x + float(dx), y + float(dy)), float(azimuth), bool(turned), rid)
        mine = corners(project, sf, [one])
        if room.further_out(project, sf, mine):
            raise ValueError(_("a module stays in its sub-field: this would take it out"))
        if room.on_own(mine, taken):
            raise ValueError(_("no room for a module here: it would lie on the modules beside it"))
        why = room.reason_others(project, room.on_others(project, sf, mine))
        if why:
            raise ValueError(why)
        taken += mine
        made.append(one)

    def change(q):
        target = _subfield(q, sfid)
        _first(q, target, first, sf.module)
        _store(target, rows + made, q)
        return [r.slot_key(0) for r in made]
    return change


def fill(project, sfid: str, on: bool = True) -> Callable:
    """«Fill» (`on`) and «Empty» (R564): the sub-field laid or not, its outline kept. Filled again, a sub-field laid
    automatically gets back the modules taken out by hand; one by hand keeps its rows and what was taken out."""
    _subfield(project, sfid)

    def change(p):
        sf = _subfield(p, sfid)
        sf.filled = on
        if on and not sf.manual:
            sf.removed = []
        if on:
            room.refuse_others(p, sf)
    return change


def relayout(project, sfid: str) -> Callable:
    """«Lay again automatically»: the rows by hand go; the generator lays the sub-field again from its parameters.
    A sub-field that is its modules (R445) is gridded again over its outline from its front row (`regrid`): it stays
    its modules. The modules taken out by hand, and those put back on an obstacle, stay so where a module of the new
    layout stands in their place (`carried`; Daniel 28/11/2026)."""
    sf = _subfield(project, sfid)
    if sf.fixed_rack:
        raise ValueError(_("Edit the grid in the fixed ground racks dialog."))
    rows = regrid(project, sf) if sf.flush else None
    removed, kept = _laid_again(project, sf, sf, rows)

    def change(p):
        sf = _subfield(p, sfid)
        if rows is not None:
            sf.removed, sf.kept = removed, kept
            _store(sf, rows, p)
            return
        sf.rows, sf.manual, sf.removed, sf.filled = [], False, removed, True
    return change


def row_of(result, key: str) -> str:
    """The id of the row a module is in, by its key; "" when it is not laid."""
    for m in getattr(result, "modules", None) or []:
        if m.key == key:
            return m.rid
    return ""


# a new module on rows by hand (Daniel, 23/10/2026: adapt within 2 cm, else ask)

def same_size(a: layout.Module, b: layout.Module, tolerance: float = SAME_SIZE) -> bool:
    return abs(a.length - b.length) <= tolerance + 1e-9 and abs(a.width - b.width) <= tolerance + 1e-9


# What stands on a place changes (PIANO_POSA_R00, P2; Daniel 28/11/2026, D3): the module, its orientation, the modules
# across a table, the tilt, the ridge and the aisle of the east-west pairs. The places by hand are seated again for it
# in both directions, in one place for every way of changing them (the module of a sub-field or of the project, a field
# of the panel, «Apply the defaults»); what then no longer fits in the room is taken out and counted.

UNIT_KEYS = ("portrait", "stack", "stack_gap", "tilt", "ew_ridge_gap", "ew_aisle")
RETUNE_KEYS = UNIT_KEYS + ("setback",)      # and the room: the distance from the perimeter of the roof (D4)


def _seated(project, sf, rows: list[layout.Row], old_module, old_params, new_module, new_params) -> list[layout.Row]:
    """The rows by hand with the places seated for a new unit: on every line (rows facing alike whose front edges
    are within a centimetre) the first module stays where it is and each next one keeps from the one before the
    distance of the new rule plus what the designer had left beyond the old one (a corridor stays a corridor, the gaps
    and the tables follow the rule); each line keeps from the lines in front of it that overlap it along the rows the
    new depth and the new clearance (layout.spacing) plus what was left beyond the old ones. Ids, keys and order stay:
    the strings follow their modules."""
    surface = project.surface_of(sf)
    lat, lon = project.site.lat, project.site.lon
    t_old, t_new = layout.mount_tilt(surface, old_params), layout.mount_tilt(surface, new_params)
    tol = layout.DISTANCE_TOLERANCE
    groups: dict = {}
    for ri, row in enumerate(rows):
        groups.setdefault((round(row.azimuth, 4), bool(row.turned)), []).append(ri)
    u_new: dict = {}
    v_new: dict = {}
    frames: dict = {}
    for (azimuth, turned), members in groups.items():
        old = layout.Sizes.of(old_module, old_params, t_old, turned, surface)
        new = layout.Sizes.of(new_module, new_params, t_new, turned, surface)
        before, after = layout.row_frame(azimuth, old), layout.row_frame(azimuth, new)
        frames[(azimuth, turned)] = after
        clear_old = layout.spacing(old, old_params, azimuth, lat, lon)[0]
        clear_new = layout.spacing(new, new_params, azimuth, lat, lon)[0]
        lines: list = []
        for ri in members:
            row = rows[ri]
            u_o, v = before.to_work(row.x, row.y)
            line = next((ln for ln in lines if abs(ln[0] - v) <= layout.LINE_TOLERANCE), None)
            if line is None:
                line = [v, []]
                lines.append(line)
            line[1] += [(u_o + u, ri, pi) for pi, u in enumerate(row.places)]
        lines.sort(key=lambda ln: ln[0])
        spans = []
        for _v, entries in lines:
            entries.sort()
            spans.append((entries[0][0], entries[-1][0] + old.along) if entries else (0.0, 0.0))
        seated: list = []
        for k, (v, entries) in enumerate(lines):
            fronts = [j for j in range(k) if spans[j][0] < spans[k][1] - tol and spans[j][1] > spans[k][0] + tol]
            here = max((seated[j] + new.depth + clear_new + max(0.0, v - lines[j][0] - old.depth - clear_old)
                        for j in fronts), default=v)
            seated.append(here)
            prev_old = prev_new = None
            for u, ri, pi in entries:
                if prev_old is None:
                    at = u
                else:
                    free = u - prev_old - old.along
                    table = old_params.table_modules > 0 and free >= old_params.table_gap - tol > old_params.gap
                    rule_old = old_params.table_gap if table else old_params.gap
                    rule_new = new_params.table_gap if table else new_params.gap
                    at = prev_new + new.along + rule_new + max(0.0, free - rule_old)
                u_new[(ri, pi)] = at
                prev_old, prev_new = u, at
                v_new[ri] = here
    out = []
    for ri, row in enumerate(rows):
        if not row.places:
            out.append(row)
            continue
        f = frames[(round(row.azimuth, 4), bool(row.turned))]
        us = [u_new[(ri, pi)] for pi in range(len(row.places))]
        first = min(us)
        x, y = f.to_plan(first, v_new[ri])
        out.append(layout.Row(row.id, round(x, DECIMALS), round(y, DECIMALS), row.azimuth,
                              [round(u - first, 6) for u in us], list(row.keys), row.turned))
    return out


def _room_left(project, sf, before: list[layout.Row], after: list[layout.Row], old_module, old_params, new_module,
               new_params, will=None) -> tuple[list[layout.Row], list[str], int]:
    """The rows seated for a new unit less what no longer fits (D3): the modules that went out of the room (the roof
    or the outline, the perimeter distance), onto an obstacle with its clearance, onto a module of the sub-field or of
    another one, and were not there before. A place left with none of its modules goes; one left in part keeps the
    others, its missing ones taken out by hand. (rows, keys taken out, how many modules went)."""
    import numpy as np
    surface = project.surface_of(sf)
    removed = set(sf.removed)
    was = layout.modules_of(before, old_module, old_params, surface, removed)
    now = layout.modules_of(after, new_module, new_params, surface, removed)
    if not now:
        return after, [], 0
    zone_before, zone = room.surface(project, sf), room.surface(project, will or sf)
    blocked = room.obstacles(project, sf, new_params)

    def misplaced(placed, zone) -> set:
        if not placed:
            return set()
        polys = layout.footprints([m.corners for m in placed])
        bad = layout.off(polys, zone) | layout.into(polys, blocked)
        return {m.key for m, b in zip(placed, bad.tolist(), strict=True) if b}

    gone = misplaced(now, zone) - misplaced(was, zone_before)
    corners = np.array([m.corners for m in now], dtype=float)
    for _i, j in layout.overlapping(corners).tolist():
        gone.add(now[j].key)                    # two of its own on each other: the later one goes
    for _other, theirs in room.neighbours(project, sf, room._box(corners)):
        pairs = layout.overlapping(corners, theirs)
        gone.update(now[i].key for i in np.unique(pairs[:, 0]).tolist())
    if not gone:
        return after, [], 0
    size = layout.Sizes.of(new_module, new_params, layout.mount_tilt(surface, new_params), surface=surface)
    halves = 2 if size.east_west else 1
    rows, taken = [], []
    for row in after:
        places, keys = [], []
        for pi, u in enumerate(row.places):
            slots = [row.slot_key(pi * halves + h) for h in range(halves)]
            mine = [k for slot in slots for k in [slot] + [f"{slot}:{n}" for n in range(1, size.stack)]]
            left = [k for k in mine if k not in gone and k not in removed]
            if not left:
                continue
            places.append(u)
            keys += slots
            taken += [k for k in mine if k in gone]
        if places:
            first = places[0]
            f = layout.row_frame(row.azimuth, size)
            u_o, v0 = f.to_work(row.x, row.y)
            x, y = f.to_plan(u_o + first, v0)
            rows.append(layout.Row(row.id, round(x, DECIMALS), round(y, DECIMALS), row.azimuth,
                                   [round(u - first, 6) for u in places], keys, row.turned))
    return rows, taken, len(gone)


def retune(project, sfid: str, module_id: str | None = None, values: dict | None = None, result=None) -> Callable:
    """The change of what stands on the places of a sub-field by hand (P2, D3): a new module (`module_id`) and new
    parameters of the unit or of the room (`values`, RETUNE_KEYS: orientation, modules across, tilt, east-west ridge
    and aisle, the distance from the perimeter). The
    rows are seated again (`_seated`), what then no longer fits in the room is taken out and counted, and the outline
    of a sub-field drawn as modules follows its modules; one step of undo. Refused, with the reason, when no module
    would be left. The change gives how many modules went. A sub-field laid automatically just takes the values."""
    import copy
    sf = _subfield(project, sfid)
    values = dict(values or {})
    rows = _hand(project, sfid, result) if sf.manual else []
    after_sf = copy.deepcopy(sf)
    if module_id is not None:
        after_sf.module = module_id
    after_sf.params = {**sf.params, **values}
    old_params, old_module = project.fill_params(sf), project.module_of(sf)
    new_params, new_module = project.fill_params(after_sf), project.module_of(after_sf)
    seated, taken, gone = rows, [], 0
    if rows:
        seated = _seated(project, sf, rows, old_module, old_params, new_module, new_params)
        seated, taken, gone = _room_left(project, sf, rows, seated, old_module, old_params, new_module, new_params,
                                         after_sf)
        if not any(r.places for r in seated):
            raise ValueError(_("no module of the new size fits in the room of the sub-field: nothing changed"))

    def change(p):
        target = _subfield(p, sfid)
        if module_id is not None:
            target.module = module_id
        target.params.update(values)
        if rows:
            target.removed = [k for k in target.removed if k not in taken] + list(taken)
            _store(target, seated, p)
        return gone
    return change


def _anchor(project, sf, rows: list[layout.Row]):
    """The front edge of the front row of `rows` (first_side's form): a sub-field drawn as modules gridded again
    starts where its rows started, and an outline tight on four rows gives four again."""
    rows = [r for r in rows if r.places]
    if not rows:
        return None
    f, size, _p = frame(project, sf, rows)
    first = min(rows, key=lambda r: (round(f.to_work(r.x, r.y)[1], 3), f.to_work(r.x, r.y)[0]))
    end = end_point(first, size)
    return (float(first.x), float(first.y), float(end[0]), float(end[1]))


OUTLINE_SLACK = 0.0025     # m: what the outline of a sub-field drawn as modules may cut of them (simplify, 0,1 mm)


def whole_outline(project, sf, rows: list[layout.Row] | None = None) -> list:
    """The outline of every module of the rows of a sub-field drawn as modules, those taken out by hand included,
    grown by OUTLINE_SLACK: where its grid is made again. Its own outline closes on what is laid, so a face of east-west
    pairs taken out would leave no room for the pairs (Daniel 28/11/2026)."""
    from shapely.geometry import Polygon
    rows = rows if rows is not None else sf.hand_rows()
    ring = outline(project, sf, rows) if rows else []
    zone = Polygon(ring or [tuple(map(float, q)) for q in sf.ring]).buffer(0).buffer(OUTLINE_SLACK, join_style="mitre")
    return [list(q) for q in zone.exterior.coords[:-1]] if zone.geom_type == "Polygon" else sf.ring


def regrid(project, sf, rows: list[layout.Row] | None = None, ring=None) -> list[layout.Row]:
    """The grid of a sub-field drawn as modules made again (R445): «Lay again», «Apply the defaults», a module of other
    sizes laid again; over `ring` (whole_outline of the sub-field as it was) and anchored at its front row, with the
    module and the mounting of `sf`."""
    rows = rows if rows is not None else sf.hand_rows()
    return grid(project, sf, ring=ring if ring is not None else whole_outline(project, sf, rows),
                anchor=_anchor(project, sf, rows))


def change_module(project, sfid: str, module_id: str, adapt: bool = True) -> Callable:
    """The change of a sub-field's module. By hand, «Adapt» (`adapt`) seats its rows for the new module and takes
    out what no longer fits (`retune`); «Lay again» grids a sub-field drawn as modules again over its outline with
    the new module (`regrid`), and gives any other back to the automatic layout. Laid automatically, it lays again."""
    sf = _subfield(project, sfid)
    if sf.manual and adapt:
        return retune(project, sfid, module_id=module_id)
    rows = None
    probe = copy.deepcopy(sf)
    probe.module = module_id
    if sf.manual and sf.flush:
        rows = regrid(project, probe, sf.hand_rows(), whole_outline(project, sf))
        if not rows:
            raise ValueError(_("no module of the new size fits in the room of the sub-field: nothing changed"))
    removed, kept = _laid_again(project, sf, probe, rows) if sf.manual else (list(sf.removed), list(sf.kept))

    def change(p):
        target = _subfield(p, sfid)
        target.module = module_id
        if not target.manual:
            return 0
        if rows is not None:
            target.removed, target.kept = removed, kept
            _store(target, rows, p)
        else:
            target.rows, target.manual, target.removed = [], False, removed
        return 0
    return change


def conversion(project, sfid: str, mounting: str, result=None) -> tuple[Callable, int, int]:
    """Another mounting for a sub-field laid by hand (Daniel 28/11/2026, D2: «tengo il contorno e rifaccio la posa»):
    its outline kept, its layout made again inside it with the new mounting (a sub-field drawn as modules gridded over
    the outline of all its modules; an area by hand laid as the automatic layout would, then kept by hand), the faces
    of east-west pairs truly East and West (the azimuth of the new mounting's own rule). The modules of the new layout
    that stand where one stood (a centimetre) keep its key, so its strings and its being taken out stay; the others
    are new, and the strings of the modules gone say so. Refused, with the reason, on a surface that cannot take the
    mounting (D5). (the change, the modules laid before, the modules laid after)."""
    import numpy as np
    from shapely.geometry import Point
    from meridiana.core.model import model
    sf = _subfield(project, sfid)
    why = model.mounting_refused(mounting, slope_of(project, sf), model.slope_limit(project))
    if why:
        raise ValueError(why)
    rows = _hand(project, sfid, result)
    module, params, surface = project.module_of(sf), project.fill_params(sf), project.surface_of(sf)
    old = layout.modules_of(rows, module, params, surface)              # those taken out by hand too: they stay so
    before = sum(1 for m in old if m.key not in set(sf.removed))
    probe = copy.deepcopy(sf)
    probe.params["mounting"] = mounting
    probe.params.pop("azimuth", None)
    if sf.flush:
        fresh = grid(project, probe, ring=whole_outline(project, sf, rows))
    else:
        whole = copy.deepcopy(probe)
        whole.rows, whole.manual, whole.removed, whole.kept, whole.filled = [], False, [], [], True
        fresh = [r for r in project.fill(whole, shade=_shade()).rows if r.places]
    if not fresh:
        raise ValueError(_("no module of the new mounting fits inside the outline: nothing changed"))
    used = int(new_id(rows)[1:])
    renamed = [layout.Row(f"f{used + i}", r.x, r.y, r.azimuth, list(r.places), [], r.turned)
               for i, r in enumerate(fresh)]
    new_params = project.fill_params(probe)
    size = layout.Sizes.of(module, new_params, layout.mount_tilt(surface, new_params), surface=surface)
    halves = 2 if size.east_west else 1
    laid = layout.modules_of(renamed, module, new_params, surface)
    centres = np.array([m.centre for m in old]) if old else np.zeros((0, 2))
    taken: dict = {}                    # the key of a module of the new layout -> the key of the one that stood there
    for m in laid:
        if not len(centres):
            break
        k = int(np.argmin(np.hypot(centres[:, 0] - m.centre[0], centres[:, 1] - m.centre[1])))
        if Point(*centres[k]).distance(Point(*m.centre)) <= 0.01 and old[k].key not in taken.values():
            taken[m.key] = old[k].key
    out = []
    for row in renamed:
        keys = [taken.get(row.slot_key(slot), row.slot_key(slot)) for slot in range(row.count * halves)]
        out.append(layout.Row(row.id, round(row.x, DECIMALS), round(row.y, DECIMALS), row.azimuth, row.places, keys,
                              row.turned))
    carried_out = [k for k in sf.removed if k in taken.values()]
    after = sum(1 for m in layout.modules_of(out, module, new_params, surface, set(carried_out)))

    def change(p):
        target = _subfield(p, sfid)
        target.params["mounting"] = mounting
        target.params.pop("azimuth", None)
        target.removed, target.kept = carried_out, [k for k in target.kept if k in taken.values()]
        _store(target, out, p)
        return after
    return change, before, after


def project_module(project, mid, record):
    """Keep explicit module choices, in the current design and in stored variants."""
    import copy

    def update(design):
        following = [sf for sf in design.subfields if sf.follows_module(design)]
        for sf in design.subfields:
            sf.module_override = not sf.follows_module(design)
        design.modules.setdefault(mid, copy.deepcopy(record))
        for sf in following:
            if sf.module != mid:
                change_module(design, sf.id, mid)(design)

    for variant in project.variants:
        if variant['id'] != project.variant:
            other = copy.copy(project)
            other.set_design(variant.get('design') or {})
            update(other)
            variant['design'] = other.design()
    update(project)
    project.layout_defaults['module'] = mid
    if mid == 'generic-450':
        project.layout_defaults.pop('module')


def apply_defaults(project, sfid: str) -> Callable:
    """«Apply the defaults» to a sub-field (R523): the module and the DEFAULT_KEYS of the project's defaults in place
    of its own (what it says of its strings and the power asked of it stay), the mounting chosen for its surface. A
    sub-field that is its modules is gridded again whole over its outline, as `relayout`; one by hand keeps its rows,
    adapted to the new module as `change_module`; an automatic one lays again from the parameters."""
    from meridiana.core.model import model
    sf = _subfield(project, sfid)
    module = project.default_module()
    params = {k: v for k, v in project.default_params().items() if k not in model.OWN_KEYS}
    mounting = model.chosen_mounting(params.pop("mounting", None), project.building(sf.building), sf.pitch,
                                     model.slope_limit(project), model.flat_slope(project))
    params = {"mounting": mounting, "alignment": params.pop("alignment", layout.NEW_ALIGNMENT), **params}
    own = {k: v for k, v in sf.params.items() if k not in model.DEFAULT_KEYS or k in model.OWN_KEYS}
    new_params = {**params, **own}
    same_mounting = project.fill_params(sf).mounting == new_params["mounting"]
    retuned = None
    if sf.manual and not sf.flush and same_mounting:
        # the rows by hand seated for the module and the unit of the defaults (P2), what no longer fits taken out
        unit = {k: new_params[k] for k in UNIT_KEYS if k in new_params}
        retuned = retune(project, sfid, module_id=module, values=unit)
    keep_rows = sf.hand_rows() if sf.flush and same_mounting else []
    after = copy.deepcopy(sf)
    after.params, after.module = dict(new_params), module
    rows = None
    if retuned is None and sf.flush:
        rows = regrid(project, after, keep_rows, whole_outline(project, sf)) if keep_rows else grid(project, after)
        if not rows:
            raise ValueError(_("no module of the defaults fits in this sub-field"))
    removed, kept = _laid_again(project, sf, after, rows) if retuned is None and sf.manual else ([], [])

    def change(p):
        target = _subfield(p, sfid)
        target.module_override = False
        if retuned is not None:
            retuned(p)
            target.params = dict(new_params)
            return
        target.params = dict(new_params)
        target.module = module
        if rows is not None:
            target.removed, target.kept = removed, kept
            _store(target, rows, p)
        elif target.manual:             # another mounting: laid again inside its outline (Daniel 28/11/2026, D2)
            target.rows, target.manual, target.removed = [], False, removed
    return change


def needs_asking(project, sfid: str, module_id: str) -> bool:
    """Whether a new module on a sub-field by hand differs from the one there by more than 2 cm in a side: then the
    designer is asked whether to adapt the rows or lay the sub-field again (Daniel, 23/10/2026)."""
    sf = _subfield(project, sfid)
    if not sf.manual or module_id == sf.module:
        return False
    import copy
    other = copy.copy(sf)
    other.module = module_id
    return not same_size(project.module_of(sf), project.module_of(other))


def length_of(row: layout.Row, size: layout.Sizes) -> float:
    """The length of a row from the start of its first place to the end of its last."""
    if not row.places:
        return 0.0
    along = size.across if row.turned else size.along
    return max(row.places) + along - min(row.places)


def end_point(row: layout.Row, size: layout.Sizes) -> tuple[float, float]:
    """The plan point at the end of the row's front edge: the grip that lengthens it."""
    own = layout.row_frame(row.azimuth, size)
    u_o, v0 = own.to_work(row.x, row.y)
    along = size.across if row.turned else size.along
    return own.to_plan(u_o + (row.places[-1] if row.places else 0.0) + along, v0)


# the sub-field as its modules (R445, format 27)

def grid_params(project, sf) -> layout.Params:
    """The parameters of the plain grid a sub-field drawn as modules is made of: no band inside it, rows from its
    front edge on one grid of straight columns (aligned, R418: a row no longer centred on its own room), no
    fire-brigade corridors (the rules are guides and checks there, decision 2), no power asked (laid out of the grid at
    the layout, R417) and no keeping out of the shadows (the designer takes modules out himself)."""
    import dataclasses
    return dataclasses.replace(project.fill_params(sf), edge=0.0, alignment="aligned", target_kwp=0.0,
                               shade_free=False, fire_rules=False)


def grid(project, sf, ring=None, anchor=None) -> list[layout.Row]:
    """The rows of a plain grid of the sub-field's modules filling `ring` (its outline): as many whole modules as
    fit on one grid of columns (R418), a row every pitch from the front; with `anchor` (first_side) the grid the first
    side drawn fixes. The obstacles are not taken out here: the modules on them are set aside at the layout
    (layout.set_aside), red and rimettibili."""
    ring = room.area(project, sf, ring if ring is not None else sf.ring)    # D4: from the perimeter of the roof
    if len(ring) < 3:
        return []
    result = layout.compute(ring, project.surface_of(sf), project.module_of(sf), grid_params(project, sf), [],
                            project.site.lat, project.site.lon, ballast_warning=registry.for_project(project).fire(project, sf).ballast_warning,
                            anchor=anchor)
    return [r for r in result.rows if r.places]


def first_side(project, sf):
    """R729 (Daniel 22/11/2026: «i pannelli devono seguire la prima linea»): a sub-field drawn as modules lays its
    rows along the first side drawn, its outline's first two points, and its grid starts there: the rows stand
    against that side, the columns from its first point. Sets the sub-field's azimuth and gives the anchor for grid;
    None (the azimuth left as it is) on a pitch whose flush modules follow the slope, or with no first side."""
    import math
    if len(sf.ring) < 2:
        return None
    (x0, y0), (x1, y1) = (tuple(map(float, q)) for q in sf.ring[:2])
    if math.hypot(x1 - x0, y1 - y0) < 0.01:
        return None
    p = project.fill_params(sf)
    if p.mounting in layout.FLUSH and project.surface_of(sf).tilt > 0:
        return None
    sf.params["azimuth"] = layout.side_azimuth((x0, y0), (x1, y1), east_west=p.mounting == "east_west")
    return (x0, y0, x1, y1)


def drawn_grid(project, sf) -> list[layout.Row]:
    """The rows of a sub-field just drawn as modules: its grid along the first side drawn (first_side). The one
    calculation of the preview while drawing (plan_tools), of the drawing (make_flush) and of its job (lay_job)."""
    return grid(project, sf, anchor=first_side(project, sf))


def outline(project, sf, rows: list[layout.Row], removed=()) -> list[list[float]]:
    """The outline of a sub-field that is its modules: flush with the outer modules of `rows` (those taken out by
    hand left out), the gaps between modules and rows closed, the corners of a grid kept and the steps of a stepped
    one (decision 1); the hull when the modules stand in parts apart. [] without modules."""
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    placed = layout.modules_of(rows, project.module_of(sf), project.fill_params(sf), project.surface_of(sf),
                               set(removed))
    if not placed:
        return []
    f, size, _p = frame(project, sf, rows)
    vs = sorted({round(f.to_work(r.x, r.y)[1], 4) for r in rows})
    pitch = min((b - a for a, b in zip(vs, vs[1:], strict=False) if b - a > 1e-6), default=size.depth)
    reach = 0.5 * max(pitch - size.depth, size.gap, 0.0) + 0.002
    union = unary_union([Polygon(m.corners) for m in placed])
    shape = union.buffer(reach, join_style="mitre").buffer(-reach, join_style="mitre").simplify(0.002)
    if shape.geom_type != "Polygon":
        shape = union.convex_hull
    if shape.is_empty or shape.geom_type != "Polygon":
        return []
    return [[round(x, DECIMALS), round(y, DECIMALS)] for x, y in shape.exterior.coords[:-1]]


def make_flush(project, sf, drawn=False) -> None:
    """Make `sf` a sub-field that is its modules, in place: a grid of rows over its outline, by hand from the start,
    the outline brought flush with them; `drawn`, the grid of an outline just drawn (drawn_grid). Called inside the
    change that draws it."""
    sf.flush = True
    sf.removed, sf.kept = [], []
    _store(sf, drawn_grid(project, sf) if drawn else grid(project, sf), project)
    room.refuse_others(project, sf)


def _fits(zone, u0: float, v0: float, along: float, depth: float) -> bool:
    from shapely.geometry import box
    return zone.covers(box(u0 + 1e-4, v0 + 1e-4, u0 + along - 1e-4, v0 + depth - 1e-4))


def reshape(project, sf, rows: list[layout.Row], ring, removed=(), pitch: float | None = None) -> tuple:
    """The rows of a sub-field that is its modules after its outline became `ring` (R445, phase B): the modules
    stay where they are; the places whose module no longer fits whole inside go, a row left empty goes with them;
    along every row that stays, places are added at its step past either end while a module fits; past the first and
    the last row, rows are added a pitch apart (`pitch` on the plan across the rows, else the rows' own) with the
    places of the row next to them, lengthened the same way. Returns (rows, keys added, keys gone)."""
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    f, size, _p = frame(project, sf, rows)
    zone = Polygon([f.to_work(float(x), float(y)) for x, y in ring]).buffer(0).buffer(layout.DISTANCE_TOLERANCE)
    # PIANO_POSA_R00 P1: a place on the modules of another sub-field beside is no place (room.py)
    beside = [Polygon([f.to_work(float(x), float(y)) for x, y in quad]).buffer(-layout.DISTANCE_TOLERANCE,
                                                                            join_style="mitre")
              for _other, quads in room.neighbours(project, sf, Polygon(ring).buffer(0)) for quad in quads]
    if beside:
        zone = zone.difference(unary_union(beside))
    halves = 2 if size.east_west else 1
    depth = size.depth
    gone: list[str] = []
    added: list[str] = []
    kept_rows: list[layout.Row] = []
    for row in rows:
        along = size.across if row.turned else size.along
        u_o, v0 = f.to_work(row.x, row.y)
        places, keys = [], []
        for i, u in enumerate(row.places):
            slots = [row.slot_key(i * halves + h) for h in range(halves)]
            if _fits(zone, u_o + u, v0, along, depth):
                places.append(u)
                keys.extend(slots)
            else:
                gone.extend(slots)
        if places:
            kept_rows.append(layout.Row(row.id, row.x, row.y, row.azimuth, places, keys, row.turned))
    vs = sorted({round(f.to_work(r.x, r.y)[1], 4) for r in rows})
    if pitch is None:
        pitch = min((b - a for a, b in zip(vs, vs[1:], strict=False) if b - a > 1e-6), default=None)
    if pitch is None:           # the rule of the sub-field (layout.spacing), without laying it out
        pitch = layout.spacing(size, project.fill_params(sf), rows[0].azimuth if rows else f.azimuth,
                               project.site.lat, project.site.lon)[1] if sf.manual else depth + size.gap

    def lengthened(row: layout.Row, taken: list[layout.Row]) -> layout.Row:
        along = size.across if row.turned else size.along
        u_o, v0 = f.to_work(row.x, row.y)
        steps = sorted(b - a for a, b in zip(row.places, row.places[1:], strict=False) if b - a > 1e-6)
        step = steps[0] if steps else along + size.gap
        places, keys = list(row.places), [row.slot_key(j) for j in range(row.count * halves)]
        for direction in (1, -1):
            u = (max(places) if direction > 0 else min(places)) + direction * step
            while _fits(zone, u_o + u, v0, along, depth):
                fresh = []
                for _h in range(halves):
                    fresh.append(_fresh_key(taken + [layout.Row(row.id, 0, 0, 0, [], keys + fresh)], removed, row.id))
                added.extend(fresh)
                if direction > 0:
                    places.append(u)
                    keys.extend(fresh)
                else:
                    places.insert(0, u)
                    keys[0:0] = fresh
                u += direction * step
        return layout.Row(row.id, row.x, row.y, row.azimuth, places, keys, row.turned)

    out = []
    for row in kept_rows:
        out.append(lengthened(row, rows + out))
    if not out:
        return out, added, gone
    for direction in (1, -1):
        like = max(out, key=lambda r: f.to_work(r.x, r.y)[1]) if direction > 0 else min(out, key=lambda r: f.to_work(r.x, r.y)[1])
        while True:
            along = size.across if like.turned else size.along
            u_o, v0 = f.to_work(like.x, like.y)
            v = v0 + direction * pitch
            if not zone.intersects(Polygon([(u_o, v), (u_o + 1, v), (u_o + 1, v + depth), (u_o, v + depth)])):
                break
            places = [u for u in like.places if _fits(zone, u_o + u, v, along, depth)]
            if not places:
                break
            first = places[0]
            x, y = f.to_plan(u_o + first, v)
            rid = new_id(rows + out)
            keys = []
            for _u in places:
                for _h in range(halves):
                    keys.append(_fresh_key(rows + out + [layout.Row(rid, 0, 0, 0, [], keys)], removed, rid))
            added.extend(keys)
            new = layout.Row(rid, round(x, DECIMALS), round(y, DECIMALS), like.azimuth, [u - first for u in places],
                             keys, like.turned)
            new = lengthened(new, rows + out)
            out.append(new)
            like = new
    return out, added, gone


def preview_shift(project, sf, side: int, distance: float, result=None) -> dict:
    """What dragging side `side` of a sub-field that is its modules by `distance` metres would do (R445, phase B): the
    outline it would have, the plan corners of the modules that would be added (green ghosts) and taken away (red),
    their numbers. A move that would fold the outline is refused with the reason."""
    from meridiana.core.geometry import sides
    ring = sides.shift(sf.ring, side, distance)
    rows = rows_now(project, sf, result)
    pitch = getattr(result, "pitch", None) if result is not None and not isinstance(result, Exception) else None
    new_rows, added, gone = reshape(project, sf, rows, ring, sf.removed, pitch)
    before = {m.key: m.corners for m in layout.modules_of(rows, project.module_of(sf), project.fill_params(sf),
                                                            project.surface_of(sf), set(sf.removed))}
    after = {m.key: m.corners for m in layout.modules_of(new_rows, project.module_of(sf), project.fill_params(sf),
                                                           project.surface_of(sf), set(sf.removed))}
    add = [after[k] for k in added if k in after]
    remove = [before[k] for k in gone if k in before]
    return {"ring": ring, "rows": new_rows, "add": add, "remove": remove, "added": len(add), "removed": len(remove)}


def reshape_to(project, sfid: str, ring, result=None) -> Callable:
    """The change that gives a sub-field that is its modules the outline `ring` (a vertex dragged or a side written,
    R418): its rows reshaped as for a side (`reshape`: the modules stay where they are, those that no longer fit go,
    new ones come on the same grid) and its outline brought flush with them again; one step of undo."""
    sf = _subfield(project, sfid)
    rows = rows_now(project, sf, result)
    pitch = getattr(result, "pitch", None) if result is not None and not isinstance(result, Exception) else None
    new_rows, _added, _gone = reshape(project, sf, rows, [tuple(map(float, q)) for q in ring], sf.removed, pitch)
    laid = {k for r in new_rows for k in layout.row_keys(r, frame(project, sf, new_rows)[1])} if new_rows else set()

    def change(q):
        target = _subfield(q, sfid)
        if not new_rows:
            raise ValueError(_("no module would be left: the sub-field is its modules"))
        target.removed = [k for k in target.removed if k in laid]
        target.kept = [k for k in target.kept if k in laid]
        _store(target, new_rows, q)
    return change


def shift_side(project, sfid: str, side: int, distance: float, result=None) -> Callable:
    """The change that moves side `side` of a sub-field that is its modules by `distance` metres, its rows reshaped
    (`reshape`) and its outline brought flush with them again; one step of undo."""
    sf = _subfield(project, sfid)
    found = preview_shift(project, sf, side, distance, result)
    rows = found["rows"]
    laid = {k for r in rows for k in layout.row_keys(r, frame(project, sf, rows)[1])} if rows else set()

    def change(q):
        target = _subfield(q, sfid)
        target.removed = [k for k in target.removed if k in laid]
        target.kept = [k for k in target.kept if k in laid]
        if not rows:
            raise ValueError(_("no module would be left: the sub-field is its modules"))
        _store(target, rows, q)
    return change
