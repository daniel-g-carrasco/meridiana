"""Move and rotate an object of the project with what belongs to it, and the arithmetic of the gestures that do
it (study 16, B; task 16b). No Qt: the plan and the 3D view collect the gestures, the session applies the change.

What moves with what (study 16, B.7):
- a building: its outline, the pitches drawn by hand on it, the sub-fields and the exclusions that cite it (the
  sub-fields of every variant, not only of the one in hand: the building is shared by the variants); turned, the
  sides keep their places, so the eave of a single pitch, the gable ends and the sub-fields' pitches stay; the bodies of
  an imported model (Building.group) move and turn together, as one, until the designer takes one out of its group;
- a sub-field: its outline and its rows by hand (task 16c); turned, its explicit azimuth turns as much (automatic,
  the layout finds it again), and so do its rows; the modules taken out by hand stay taken out. On a roof it moves
  freely (R426, Daniel 05/11/2026) and at the end it lies on the pitch that holds most of its area; one left astride a
  ridge is said (`straddle`, the checks) and split on demand (`split_on_pitches`), the parts moving together. It stays
  on its building, and one on the ground on the ground: what would leave is refused, with the reason;
- an exclusion: its outline; one that leaves its building (or comes onto one) belongs to the building now under
  its middle, or to the ground (`host`);
- a 3D object ("prop", R269): where it stands and its turn; it stands on the building now under it, or on the
  ground; it moves and turns with the building it stands on;
- a free pitch ("pitch", "<building>:<pitch id>"): its outline and the sub-fields on it; it stays on its building;
- a row of modules ("row", "<sub-field>/<row id>", task 16c): within its sub-field, by manual.translate (the
  sub-field becomes by hand); it keeps the orientation of its sub-field, so a turn is refused with the reason.

`translate`, `rotate` and `copy` give a function `change(project)` for `session.edit`: the snapshot and the undo
are the session's, and a change that raises leaves the project as it was. Angles are in degrees, anticlockwise
on the plan (East towards North), as AutoCAD's ROTATE; an azimuth (CEI 82-25, from South, positive towards West)
turned anticlockwise by a degrees becomes azimuth - a.

The gestures (`Gesture`): a base point and a second point, or a value typed («3» is 3 m along the direction of
the pointer, «3;2» 3 m East and 2 m North, Tab passes to the direction); the angle of a rotation from where it
started, in steps; the arrows of the keyboard."""

from __future__ import annotations

import math
from collections.abc import Callable
from dataclasses import dataclass, field, replace

from meridiana.core.geometry import roof_vertices
from meridiana.core.layout import layout, room
from meridiana.i18n import _

KINDS = ("building", "subfield", "exclusion", "pitch", "row", "prop")
DECIMALS = 4                    # 0,1 mm, as the outlines drawn and the copies (model.Project.duplicate)
OUTSIDE_TOLERANCE = 0.01        # m2 a sub-field or a free pitch may go further out of its building
STRADDLE_TOLERANCE = 0.1        # m2 on another pitch that do not count as lying on it (an outline a hair over a ridge)
SPLIT_LEAST = 0.5               # m2 under which a part of a split is no sub-field: as an outline drawn (`_polygon`)
NUDGE = {"": 0.10, "shift": 1.0, "ctrl": 0.01}      # the arrows: 10 cm, 1 m with Shift, 1 cm with Ctrl (PVsyst)
# Placement of imported bodies uses R and the wheel, independently of rotating a selection.
ANGLE_STEPS = {"": 15.0, "ctrl": 5.0, "shift": 90.0}
ROTATION_STEPS = {"": 5.0, "ctrl": 0.1, "shift": ANGLE_STEPS["shift"]}

Point = tuple[float, float]


# the objects

def _things(project, kind: str) -> list:
    return {"building": project.buildings, "subfield": project.subfields, "exclusion": project.exclusions,
            "prop": project.props}.get(kind, [])


def _free_pitch(project, oid: str):
    """(building, its free pitch as a dict, its place among the free pitches) for "<building>:<pitch id>", or for
    "<building>:<place in pitches()>", which is what the plan's items say (R303: found 02/11/2026, a pitch drawn by
    hand has no id, and a pitch picked on the plan could not be moved)."""
    bid, _sep, pid = oid.partition(":")
    b = project.building(bid)
    if b is None:
        return None
    for i, fp in enumerate(b.roof.free_pitches):
        if str(fp.get("id")) == pid:
            return b, fp, i
    if not pid.isdigit() or b.roof.type != "free":
        return None
    place, whole = -1, None
    for i, solved in enumerate(b.pitches()):    # the parts of a folded pitch all stand for that one pitch
        if solved.whole is None or solved.whole != whole:
            place += 1
        whole = solved.whole
        if i == int(pid):
            return (b, b.roof.free_pitches[place], place) if place < len(b.roof.free_pitches) else None
    return None


def _row(project, oid: str):
    """(sub-field, its rows now, the row) for "<sub-field>/<row>" (task 16c), or None."""
    from meridiana.core.layout import manual
    sfid, _sep, rid = oid.partition("/")
    sf = next((s for s in project.subfields if s.id == sfid), None)
    if sf is None or not (sf.filled or sf.manual):
        return None
    rows = manual.rows_now(project, sf)
    row = next((r for r in rows if r.id == rid), None)
    return (sf, rows, row) if row is not None and row.places else None


def outline(project, kind: str, oid: str) -> list[Point] | None:
    """The outline of the object, or None when there is no such object. A row's is the rectangle about its modules."""
    if kind == "pitch":
        found = _free_pitch(project, oid)
        return [tuple(map(float, q)) for q in found[1]["ring"]] if found else None
    if kind == "row":
        found = _row(project, oid)
        if found is None:
            return None
        from meridiana.core.layout import manual
        shape = manual.footprint(project, found[0], [found[2]]).minimum_rotated_rectangle
        return [tuple(map(float, q)) for q in list(shape.exterior.coords)[:-1]] if shape.geom_type == "Polygon" else None
    thing = next((x for x in _things(project, kind) if x.id == oid), None)
    if thing is None:
        return None
    if kind == "prop":                      # R269: the outline it covers on the plan
        return [tuple(map(float, q)) for q in thing.footprint()]
    return [tuple(map(float, q)) for q in (thing.footprint if kind == "building" else thing.ring)]


def members(project, oid: str) -> list[str]:
    """The buildings that move with a building, itself first: its model's bodies when it is in a group; the other
    bodies of the building it is a part of (R440); what stands on any of them (R352)."""
    b = project.building(oid)
    if b is None:
        return [oid]
    out = [oid]
    if b.group:
        out += [x.id for x in project.buildings if x.group == b.group and x.id != oid]
    whole = project.whole_of(b)
    out += [x.id for x in (whole, *project.parts_of(whole.id)) if x.id not in out]
    for host in list(out):
        out += [x.id for x in project.standing_on(host) if x.id not in out]
    return out


def centre(project, kind: str, oid: str) -> Point | None:
    """The middle of the object's outline (its centroid), of the whole model for a building in a group: where a rotation
    turns by default and the 3D gizmo stands."""
    ring = outline(project, kind, oid)
    if not ring or len(ring) < 3:
        return None
    from shapely.geometry import Polygon
    if kind == "building" and len(ids := members(project, oid)) > 1:
        import shapely
        c = shapely.union_all([Polygon(outline(project, kind, i)).buffer(0) for i in ids]).centroid
        return (float(c.x), float(c.y)) if not c.is_empty else ring[0]
    from shapely.ops import unary_union
    parts = _group_of(project, oid) if kind == "subfield" else []
    shape = unary_union([_polygon(x.ring) for x in parts]) if len(parts) > 1 else Polygon(ring)
    c = shape.centroid
    return (float(c.x), float(c.y)) if not c.is_empty else ring[0]


def height(project, kind: str, oid: str, point: Point) -> float:
    """The height of the object at a point of the plan: the roof of a building, of the building a sub-field or an
    exclusion lies on, the ground otherwise."""
    from . import model
    sfid = oid.partition("/")[0] if kind == "row" else oid
    sf = next((s for s in project.subfields if s.id == sfid), None) if kind in ("subfield", "row") else None
    if sf is not None and sf.support is not None and sf.support.enabled:
        return float(project.surface_of(sf).z(*point))
    if kind == "building":
        b = project.building(oid)
    elif kind == "pitch":
        b = project.building(oid.partition(":")[0])
    elif kind == "row":
        sf = next((s for s in project.subfields if s.id == oid.partition("/")[0]), None)
        b = project.building(sf.building) if sf is not None else None
    else:
        thing = next((x for x in _things(project, kind) if x.id == oid), None)
        b = project.building(thing.building) if thing is not None else None
    return float(model.roof_z(b, [point])[0]) if b is not None else 0.0


def moving(project, kind: str, oid: str) -> list[list[Point]]:
    """The outlines that move with the object, the object's first: what the plan shows while it moves."""
    own = outline(project, kind, oid)
    if own is None:
        return []
    out = [own]
    if kind == "building":
        for i in members(project, oid):
            b = project.building(i)
            if i != oid:
                out.append(outline(project, kind, i))
            out += [[tuple(map(float, q)) for q in fp["ring"]] for fp in b.roof.free_pitches]
            out += [[tuple(map(float, q)) for q in x.ring] for x in (*project.subfields, *project.exclusions)
                    if x.building == i]
        out += [[tuple(map(float, q)) for q in x.footprint()] for x in project.props if x.building == oid]    # R269
    elif kind == "pitch":
        b, _fp, index = _free_pitch(project, oid)
        out += [[tuple(map(float, q)) for q in sf.ring] for sf in project.subfields
                if sf.building == b.id and sf.pitch == index]
    elif kind == "subfield":
        out += [[tuple(map(float, q)) for q in x.ring] for x in _group_of(project, oid) if x.id != oid]
    return out


def centre_of(rings: list) -> Point:
    """The middle of some outlines together."""
    from shapely.ops import unary_union
    c = unary_union([_polygon(ring) for ring in rings]).centroid
    return (float(c.x), float(c.y))


def _group_of(project, oid: str) -> list:
    """The sub-field and those that move with it (R426): the parts of its split."""
    sf = next((s for s in project.subfields if s.id == oid), None)
    if sf is None:
        return []
    return [s for s in project.subfields if s.group == sf.group] if sf.group else [sf]


def drawn_ring(ring) -> list[list[float]]:
    """An outline as the drawing tools keep it: its points to 0.1 mm. The preview of an area drawn as modules lays
    this ring, the one the drawing will keep, so that what is seen while drawing is what is made (R551)."""
    return [[round(float(x), 4), round(float(y), 4)] for x, y in ring]


def host(project, ring):
    """The building under the middle of `ring` and what a sub-field keeps of the pitch there (the side of its eave
    on a gable or hip roof, model.Building.pitch_ref); (None, None) on the ground."""
    from shapely.geometry import Polygon
    point = Polygon([tuple(map(float, q)) for q in ring]).representative_point()
    for b in project.buildings:
        if Polygon(b.footprint).buffer(1e-6).contains(point):
            index = _largest_pitch(b, ring)
            return b, b.pitch_ref(index if index is not None else 0)
    return None, None


def _polygon(ring):
    from shapely.geometry import Polygon
    poly = Polygon([tuple(map(float, q)) for q in ring])
    return poly if poly.is_valid else poly.buffer(0)


def _on_each_pitch(b, ring) -> list[float]:
    """The area of `ring` on each of the building's pitches, in plan."""
    shape = _polygon(ring)
    return [float(shape.intersection(_polygon(p.ring)).area) for p in b.pitches()]


def _largest_pitch(b, ring) -> int | None:
    """Where in pitches() is the pitch that holds most of `ring`; None when none holds any."""
    areas = _on_each_pitch(b, ring)
    if not areas or max(areas) <= 0.0:
        return None
    return max(range(len(areas)), key=lambda i: areas[i])


@dataclass(frozen=True)
class Straddle:
    """A sub-field that lies on more than its pitch: `index` in pitches() is the plane it is computed on, `other_area`
    the m2 of it that stand on the others."""
    index: int
    other_area: float


def straddle(project, sf) -> Straddle | None:
    """Whether a sub-field lies on other pitches than its own, and how much of it: nothing on the ground, on a support
    plane of its own, on a single pitch, or for less than a hair (STRADDLE_TOLERANCE)."""
    from shapely.ops import unary_union
    if sf.support is not None and sf.support.enabled:
        return None
    b = project.building(sf.building)
    if b is None:
        return None
    pitches = b.pitches()
    if len(pitches) < 2 or len(sf.ring) < 3:
        return None
    index = b.pitch_index(sf.pitch)
    index = index if index is not None else 0
    others = unary_union([_polygon(p.ring) for i, p in enumerate(pitches) if i != index])
    shape = _polygon(sf.ring)
    other = float(shape.intersection(others).difference(_polygon(pitches[index].ring)).area)
    return Straddle(index, other) if other > STRADDLE_TOLERANCE else None


# the transformations

def shift(dx: float, dy: float) -> Callable[[float, float], Point]:
    return lambda x, y: (x + dx, y + dy)


def turn(cx: float, cy: float, degrees: float) -> Callable[[float, float], Point]:
    """Anticlockwise on the plan by `degrees` about (cx, cy)."""
    a = math.radians(degrees)
    c, s = math.cos(a), math.sin(a)
    return lambda x, y: (cx + c * (x - cx) - s * (y - cy), cy + s * (x - cx) + c * (y - cy))


def rotation_surface(project, kind, oid):
    """The support of a single roof field. Independent supports and groups rotate as a whole in plan."""
    if kind == "subfield":
        parts = _group_of(project, oid)
        if len(parts) == 1:
            sf = parts[0]
            if sf.building and not (sf.support and sf.support.enabled) and not straddle(project, sf):
                return project.surface_of(sf)
    return layout.Surface()


def rotation_frame(project, kind, oid):
    surface = rotation_surface(project, kind, oid)
    if surface.tilt:
        return layout.Frame.of(surface.azimuth, surface.tilt, True)
    return None


def rotation(project, kind, oid, cx, cy, degrees):
    frame = rotation_frame(project, kind, oid)
    if frame is None:
        return turn(cx, cy, degrees)
    rotate = turn(*frame.to_work(cx, cy), degrees)
    return lambda x, y: frame.to_plan(*rotate(*frame.to_work(x, y)))


def moved(ring, f, *, subfield=False) -> list[list[float]]:
    """A projected grid edge must stay straight within layout.EPS in its pitch frame.
    Rounding its corners to tenths of a millimetre can exclude an entire first row.
    """
    digits = 10 if subfield else DECIMALS
    return [[round(p[0], digits), round(p[1], digits)] for p in (f(float(x), float(y)) for x, y in ring)]


def turned_azimuth(azimuth: float, degrees: float) -> float:
    """An azimuth (from South, positive towards West) after a turn of `degrees` anticlockwise on the plan, in
    (-180, 180]."""
    a = (float(azimuth) - degrees) % 360.0
    a = a - 360.0 if a > 180.0 else a
    return round(a, DECIMALS) + 0.0


def _subfield(raw_ring, params: dict, f, degrees: float):
    """A sub-field's outline and its params moved: the explicit azimuth turned with it."""
    ring = moved(raw_ring, f, subfield=True)
    if degrees and params.get("azimuth") is not None:
        params = {**params, "azimuth": turned_azimuth(params["azimuth"], degrees)}
    return ring, params


def moved_rows(rows: list, f, degrees: float, frame=None) -> list:
    """The rows by hand of a sub-field (layout.Row.as_dict) moved with it: each origin through `f`, each azimuth
    turned as much (task 16c)."""
    out = []
    for raw in rows or []:
        x, y = f(float(raw["x"]), float(raw["y"]))
        row = {**raw, "x": round(x, DECIMALS), "y": round(y, DECIMALS)}
        if degrees:
            row["azimuth"] = (round(frame.turned_heading(raw["azimuth"], degrees), DECIMALS) if frame
                              else turned_azimuth(raw["azimuth"], degrees))
        out.append(row)
    return out


def _outside(ring, shape) -> float:
    from shapely.geometry import Polygon
    poly = Polygon([tuple(map(float, q)) for q in ring])
    if not poly.is_valid:
        poly = poly.buffer(0)
    return float(poly.difference(shape).area)


def _keep_on_its_ground(project, sf, before) -> None:
    """A sub-field on a roof stays on its building: no further out of it than it was (a sub-field drawn a hair over the
    eave can still move). On the ground it stays on the ground."""
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    if sf.support is not None and sf.support.enabled:
        return
    b = project.building(sf.building)
    if b is None:
        if sf.building is not None:
            return
        middle = Polygon([tuple(map(float, q)) for q in sf.ring]).representative_point()
        for other in project.buildings:
            if Polygon(other.footprint).contains(middle):
                raise ValueError(_("a sub-field on the ground cannot go onto a building: draw it on its roof"))
        return
    shape = unary_union([_polygon(b.footprint), *(_polygon(p.ring) for p in b.pitches())])
    if _outside(sf.ring, shape) > _outside(before, shape) + OUTSIDE_TOLERANCE:
        raise ValueError(_("the sub-field would leave its building: it moves on its roof only"))


def _lay_on_pitch(b, sf, index: int, limit: float | None = None, flat: float | None = None) -> None:
    """A sub-field put on pitches()[index]: what faces the plane it left turns as much, a level roof and a sloped one
    have their own mounting; tilted rows and east-west pairs stay only up to the slope limit (`limit`, D5)."""
    from . import model
    limit = model.SLOPE_LIMIT if limit is None else limit
    flat = model.FLAT_SLOPE if flat is None else flat
    pitches = b.pitches()
    now = b.pitch_index(sf.pitch)
    old = pitches[now if now is not None else 0]
    new = pitches[index]
    sf.pitch = b.pitch_ref(index)
    degrees = float(old.azimuth) - float(new.azimuth)
    if abs(degrees) > 1e-9:
        if sf.params.get("azimuth") is not None:
            sf.params = {**sf.params, "azimuth": turned_azimuth(sf.params["azimuth"], degrees)}
        if sf.rows:
            middle = _polygon(sf.ring).centroid
            sf.rows = moved_rows(sf.rows, turn(float(middle.x), float(middle.y), degrees), degrees)
    mounting = sf.params.get("mounting")
    if (old.tilt > flat) != (new.tilt > flat) and mounting in ("coplanar", "tilted_anchored"):
        sf.params = {**sf.params, "mounting": model.proposed_mounting(float(new.tilt), flat)}
    elif mounting and model.fitted(mounting, float(new.tilt), limit, flat) != mounting:     # D5, as the paste
        sf.params = {**sf.params, "mounting": model.fitted(mounting, float(new.tilt), limit, flat)}


def _settle_on_pitch(project, sf) -> None:
    """At the end of a move a sub-field on a roof lies on the pitch that holds most of its area (R426). A tie stays."""
    if sf.support is not None and sf.support.enabled:
        return
    b = project.building(sf.building)
    if b is None:
        return
    areas = _on_each_pitch(b, sf.ring)
    if len(areas) < 2 or max(areas) <= 0.0:
        return
    now = b.pitch_index(sf.pitch)
    now = now if now is not None else 0
    best = max(range(len(areas)), key=lambda i: areas[i])
    if areas[best] > areas[now] + 1e-9:
        _lay_on_pitch(b, sf, best, *_limits(project))


def _limits(project) -> tuple[float, float]:
    """The slope limit and the slope of a flat roof of the project's defaults (D5; Daniel 28/11/2026)."""
    from . import model
    return model.slope_limit(project), model.flat_slope(project)


def _move_support(support, f, degrees: float) -> None:
    if support is not None:
        support.x0, support.y0 = f(support.x0, support.y0)
        support.azimuth = (support.azimuth - degrees + 180.0) % 360.0 - 180.0


def _apply(p, kind: str, oid: str, f, degrees: float) -> None:
    from shapely.geometry import Polygon
    if kind == "building":
        b = p.building(oid)
        if b is None:
            raise ValueError(_("there is no such object to move"))
        b.footprint = moved(b.footprint, f)
        for fp in b.roof.free_pitches:
            fp["ring"] = moved(fp["ring"], f)
        for sf in p.subfields:
            if sf.building == oid:
                sf.ring, sf.params = _subfield(sf.ring, sf.params, f, degrees)
                sf.rows = moved_rows(sf.rows, f, degrees)
                _move_support(sf.support, f, degrees)
        # the sub-fields of the other variants stand on the same building
        for v in p.variants:
            design = v.get("design")
            if not isinstance(design, dict):
                continue
            for raw in design.get("subfields") or []:
                if isinstance(raw, dict) and raw.get("building") == oid:
                    raw["ring"], params = _subfield(raw["ring"], raw.get("params") or {}, f, degrees)
                    if params != (raw.get("params") or {}):
                        raw["params"] = params
                    if raw.get("rows"):
                        raw["rows"] = moved_rows(raw["rows"], f, degrees)
                    if raw.get("support"):
                        support = raw["support"]
                        support["x0"], support["y0"] = f(support.get("x0", 0.0), support.get("y0", 0.0))
                        support["azimuth"] = (support.get("azimuth", 0.0) - degrees + 180.0) % 360.0 - 180.0
        for e in p.exclusions:
            if e.building == oid:
                e.ring = moved(e.ring, f)
        for x in p.props:                   # R269: the 3D objects on its roof
            if x.building == oid:
                x.at = moved([x.at], f)[0]
                if x.path is not None:
                    x.path = moved(x.path, f)
                x.rotation = round((float(x.rotation) + degrees) % 360.0, DECIMALS)
        return
    if kind == "subfield":
        parts = _group_of(p, oid)
        if not parts:
            raise ValueError(_("there is no such object to move"))
        frame = rotation_frame(p, kind, oid) if degrees else None
        for sf in parts:
            before = sf.ring
            heading_turn = degrees
            if frame:
                params = p.fill_params(sf)
                if params.mounting in layout.FLUSH:
                    sf.params = {**sf.params, "pitch_turn": (params.pitch_turn + degrees) % 360}
                elif params.mounting == "east_west":
                    heading_turn = 0
                    az = layout.row_azimuth(_polygon(before), p.surface_of(sf), params)
                    sf.params = {**sf.params, "azimuth": round(frame.turned_heading(az, degrees), DECIMALS)}
            sf.ring, sf.params = _subfield(sf.ring, sf.params, f, heading_turn)
            sf.rows = moved_rows(sf.rows, f, degrees, frame)
            _move_support(sf.support, f, degrees)
            _keep_on_its_ground(p, sf, before)
            if frame:
                building = p.building(sf.building)
                pitch = _polygon(building.pitches()[building.pitch_index(sf.pitch) or 0].ring)
                if _outside(sf.ring, pitch) > _outside(before, pitch) + OUTSIDE_TOLERANCE:
                    raise ValueError(_("Rotation would take the sub-field off its pitch"))
            else:
                _settle_on_pitch(p, sf)
        for sf in parts:                    # PIANO_POSA_R00 P1: not onto the modules of another sub-field
            room.refuse_others(p, sf)
        return
    if kind == "exclusion":
        e = next((x for x in p.exclusions if x.id == oid), None)
        if e is None:
            raise ValueError(_("there is no such object to move"))
        e.ring = moved(e.ring, f)
        b, _pitch = host(p, e.ring)
        e.building = b.id if b is not None else None
        return
    if kind == "prop":                      # R269
        x = p.prop(oid)
        if x is None:
            raise ValueError(_("there is no such object to move"))
        x.at = moved([x.at], f)[0]
        if x.path is not None:
            x.path = moved(x.path, f)
        x.rotation = round((float(x.rotation) + degrees) % 360.0, DECIMALS)
        x.building = p.prop_host(x.at)
        return
    if kind == "pitch":
        found = _free_pitch(p, oid)
        if found is None:
            raise ValueError(_("there is no such object to move"))
        b, fp, index = found
        before = fp["ring"]
        fp["ring"] = moved(fp["ring"], f)
        roof_vertices.forget_pitch_corners(b, index)      # R303: it no longer stands on what it was welded to
        shape = Polygon(b.footprint).buffer(0)
        if _outside(fp["ring"], shape) > _outside(before, shape) + OUTSIDE_TOLERANCE:
            raise ValueError(_("a free pitch stays on its building: this would take it out"))
        for sf in p.subfields:
            if sf.building == b.id and sf.pitch == index:
                sf.ring, sf.params = _subfield(sf.ring, sf.params, f, degrees)
                sf.rows = moved_rows(sf.rows, f, degrees)
                _move_support(sf.support, f, degrees)
        return
    raise ValueError(_("there is no such object to move"))


def _check(project, kind: str, oid: str) -> None:
    if kind not in KINDS or outline(project, kind, oid) is None:
        raise ValueError(_("there is no such object to move"))


def translate(project, kind: str, oid: str, dx: float, dy: float) -> Callable:
    """The change that moves the object `dx` m East and `dy` m North, with what belongs to it. ValueError, with the
    reason in the designer's language, for an object that is not there; the change raises it for a move refused
    (session.edit then leaves the project as it was)."""
    _check(project, kind, oid)
    if kind == "row":                    # a row by hand, within its sub-field (task 16c: manual.translate)
        from meridiana.core.layout import manual
        sfid, _sep, rid = oid.partition("/")
        return manual.translate(project, sfid, rid, dx, dy)
    f = shift(float(dx), float(dy))
    ids = members(project, oid) if kind == "building" else [oid]
    return lambda p: [_apply(p, kind, i, f, 0.0) for i in ids][-1]


def rotate(project, kind: str, oid: str, cx: float, cy: float, degrees: float) -> Callable:
    """The change that turns the object by `degrees` anticlockwise about (cx, cy), with what belongs to it. A row
    keeps the orientation of its sub-field: refused, with the reason."""
    _check(project, kind, oid)
    if kind == "row":
        raise ValueError(_("a row turns with its sub-field; a module on its own turns with a double click"))
    f = rotation(project, kind, oid, float(cx), float(cy), float(degrees))
    ids = members(project, oid) if kind == "building" else [oid]
    return lambda p: [_apply(p, kind, i, f, float(degrees)) for i in ids][-1]


def copy(project, kind: str, oid: str, dx: float = 0.0, dy: float = 0.0, about: Point | None = None,
         degrees: float = 0.0) -> Callable:
    """The change that makes a copy of the object (model.Project.duplicate: the object alone, a sub-field without
    modules until asked), moved by (dx, dy) or turned by `degrees` about `about`; the change gives the copy's id."""
    _check(project, kind, oid)
    if kind == "pitch":
        raise ValueError(_("a free pitch is copied with its building"))
    if kind == "row":
        raise ValueError(_("a row is copied with «Add a row at the back»"))
    if degrees:
        f = rotation(project, kind, oid, *about, float(degrees)) if about is not None else None
    else:
        f = shift(float(dx), float(dy))

    def change(p):
        made = p.duplicate(kind, oid, (0.0, 0.0))
        g = f if f is not None else rotation(p, kind, made, *centre(p, kind, made), float(degrees))
        _apply(p, kind, made, g, float(degrees))
        return made
    return change


# a sub-field split on the ridge (R426, B)

def _parts_on_pitches(project, sf) -> list[tuple[int, list[list[float]]]]:
    """The parts of a sub-field by pitch, the largest first: (place in pitches(), outline), each a polygon of at least
    SPLIT_LEAST m2. A pitch cut in two by the outline gives two parts."""
    b = project.building(sf.building)
    if b is None or (sf.support is not None and sf.support.enabled):
        return []
    shape = _polygon(sf.ring)
    parts = []
    for i, pitch in enumerate(b.pitches()):
        found = shape.intersection(_polygon(pitch.ring))
        for poly in getattr(found, "geoms", [found]):
            if poly.geom_type == "Polygon" and poly.area >= SPLIT_LEAST:
                parts.append((poly.area, i, moved(list(poly.exterior.coords)[:-1], shift(0.0, 0.0))))
    parts.sort(key=lambda part: -part[0])
    return [(i, ring) for _area, i, ring in parts]


def can_split(project, sf) -> bool:
    """Whether «Split on the ridge» has at least two parts to make."""
    return len(_parts_on_pitches(project, sf)) > 1


def split_on_pitches(project, oid: str) -> Callable:
    """The change that divides a sub-field along the lines between the pitches: one sub-field per part, each on its
    pitch, moving together (`SubField.group`). The largest keeps the id, so what cites it stays good; all keep the
    module and the parameters, and lay automatically: rows by hand stand on one plane and go, as with «Lay again
    automatically», and Undo brings them back. ValueError, with the reason, when there is nothing to split. The change
    gives the ids of the parts."""
    sf = next((s for s in project.subfields if s.id == oid), None)
    if sf is None:
        raise ValueError(_("there is no such object to move"))
    if not can_split(project, sf):
        raise ValueError(_("this sub-field lies on one pitch: there is nothing to split"))

    def change(p):
        whole = next(s for s in p.subfields if s.id == oid)
        b = p.building(whole.building)
        parts = _parts_on_pitches(p, whole)
        whole.group = whole.group or whole.id
        whole.manual, whole.rows, whole.removed = False, [], []
        name = whole.name
        made = []
        for place, (index, ring) in enumerate(parts):
            part = whole if place == 0 else replace(whole, id=p.new_id("s"), params=dict(whole.params), rows=[],
                                                    removed=[])
            part.ring = ring
            part.name = _("{name}, pitch {n}").format(name=name, n=index + 1)
            if place:
                p.subfields.append(part)
            _lay_on_pitch(b, part, index, *_limits(p))
            made.append(part.id)
        return made
    return change


def leave_group(project, oid: str) -> Callable:
    """The change that lets a part of a split move on its own."""
    if not any(s.id == oid for s in project.subfields):
        raise ValueError(_("there is no such object to move"))

    def change(p):
        next(s for s in p.subfields if s.id == oid).group = ""
    return change


# the gestures

def parse(text: str) -> float | None:
    """A number as the designer types it, with the comma or the point; None when it is not one (yet)."""
    t = text.strip().replace(",", ".")
    if t in ("", "-", ".", "-."):
        return None
    try:
        value = float(t)
    except ValueError:
        return None
    return value if math.isfinite(value) else None


def typed_offset(distance: str, direction: str, pointer: Point) -> Point | None:
    """What was typed for a move: «3» is 3 m along `pointer` (the vector from the base point to the pointer, East
    if it has no length), «3;2» 3 m East and 2 m North; with a direction typed (Tab), the distance along that
    bearing from North. None when nothing usable was typed."""
    head, sep, tail = distance.partition(";")
    if sep:
        east, north = parse(head), parse(tail)
        if east is None and north is None:
            return None
        return (east or 0.0, north or 0.0)
    length = parse(head)
    bearing = parse(direction)
    if length is None:
        return None
    if bearing is not None:
        b = math.radians(bearing)
        return (length * math.sin(b), length * math.cos(b))
    n = math.hypot(*pointer)
    ux, uy = (pointer[0] / n, pointer[1] / n) if n > 1e-9 else (1.0, 0.0)
    return (length * ux, length * uy)


def angle_of(centre_: Point, start: Point, point: Point) -> float:
    """The angle from the direction centre -> start to the direction centre -> point, anticlockwise, in
    (-180, 180]."""
    a = math.atan2(start[1] - centre_[1], start[0] - centre_[0])
    b = math.atan2(point[1] - centre_[1], point[0] - centre_[0])
    d = math.degrees(b - a) % 360.0
    return d - 360.0 if d > 180.0 else d


def stepped(value: float, step: float) -> float:
    """`value` to the nearest multiple of `step` (none: as it is)."""
    return round(value / step) * step if step > 0 else value


def angle_step(mods: set) -> float:
    """Common plan and scene increments. Ctrl takes precedence over Shift."""
    return ROTATION_STEPS["ctrl" if "ctrl" in mods else "shift" if "shift" in mods else ""]


def nudge(key: str, mods: set, bearing: float = 0.0) -> Point | None:
    """The move of an arrow of the keyboard ("left", "right", "up", "down"): 10 cm, 1 m with Shift, 1 cm with
    Ctrl, along the screen: `bearing` is the plan's turn (degrees, Plan.qml's `bearing`, 0 with North up). With the
    plan turned the arrows moved along North and East, diagonally on the screen (Daniel 27/11/2026, point 5)."""
    d = NUDGE["shift"] if "shift" in mods else NUDGE["ctrl"] if "ctrl" in mods else NUDGE[""]
    found = {"left": (-d, 0.0), "right": (d, 0.0), "up": (0.0, d), "down": (0.0, -d)}.get(key)
    if found is None or not bearing:
        return found
    a = math.radians(bearing)
    c, s = math.cos(a), math.sin(a)
    sx, sy = found          # along the screen's right and up: Plan.qml's world() of those two directions
    return (round(sx * c - sy * s, 9), round(sx * s + sy * c, 9))


@dataclass
class Gesture:
    """A Move (or a Rotate) in progress on the plan: what it moves, where it started, what was typed. The plan
    gives it the points already snapped; it answers with the move or the turn they make.

    Move: a base point (`base`), then the pointer; the offset is pointer - base. Rotate: about `about` (the base
    point clicked, else the object's middle), from the direction of `start` (where the pointer was when the turn
    began, or the grip), in steps (`angle_step`); with snaps off, to 0,1°."""
    kind: str
    oid: str
    middle: Point
    mode: str = "move"                  # "move" or "rotate"
    base: Point | None = None
    about: Point | None = None
    start: Point | None = None
    copy: bool = False                  # C: the result is a copy
    grip: bool = False                  # begun from a grip: Enter and Space go round the modes (AutoCAD)
    fields: list = field(default_factory=lambda: ["", ""])     # move: distance (or «E;N»), direction; rotate: angle
    field_at: int = 0

    @property
    def typing(self) -> bool:
        return any(self.fields)

    def type(self, text: str) -> bool:
        """A character typed: digits, the comma or the point, the minus, and «;» in the distance."""
        if not text or not all(c.isdigit() or c in ",.-" or (c == ";" and self.mode == "move" and self.field_at == 0)
                               for c in text):
            return False
        self.fields[self.field_at] += text
        return True

    def tab(self) -> None:
        """Tab: from the distance to the direction and back (a move); a rotation has one field."""
        if self.mode == "move":
            self.field_at = 1 - self.field_at

    def backspace(self) -> bool:
        if self.fields[self.field_at]:
            self.fields[self.field_at] = self.fields[self.field_at][:-1]
            return True
        if self.field_at and not self.fields[1]:
            self.field_at = 0
            return True
        return False

    def clear(self) -> None:
        self.fields, self.field_at = ["", ""], 0

    def to_rotate(self, pointer: Point, pixels: float) -> None:
        """«R»: the turn begins about the base point clicked, or the middle; from where the pointer is, or East when
        the pointer is on the centre (closer than `pixels` metres)."""
        self.mode = "rotate"
        self.about = self.base if self.base is not None else self.middle
        far = math.dist(pointer, self.about) > max(pixels, 1e-6)
        self.start = pointer if far else (self.about[0] + 1.0, self.about[1])
        self.clear()

    def to_move(self) -> None:
        self.mode = "move"
        if self.base is None:
            self.base = self.about or self.middle
        self.clear()

    def cycle(self, pointer: Point, pixels: float) -> None:
        """Enter or Space on a grip: Move, Rotate, Move..."""
        if self.mode == "move":
            self.to_rotate(pointer, pixels)
        else:
            self.to_move()

    def offset(self, pointer: Point) -> Point:
        """The move as the pointer gives it (typed values win)."""
        base = self.base if self.base is not None else self.middle
        v = (pointer[0] - base[0], pointer[1] - base[1])
        if self.mode == "move" and self.typing:
            got = typed_offset(self.fields[0], self.fields[1], v)
            if got is not None:
                return got
        return v

    def angle(self, pointer: Point, step: float, frame=None) -> float:
        """The turn as the pointer gives it, in steps of `step` degrees (0: to 0,1°); a typed angle wins."""
        if self.typing:
            typed = parse(self.fields[0])
            if typed is not None:
                return typed
        about = self.about or self.middle
        if math.dist(pointer, about) < 1e-9:
            return 0.0
        start = self.start or (about[0] + 1.0, about[1])
        if frame:
            about, start, pointer = (frame.to_work(*p) for p in (about, start, pointer))
        value = angle_of(about, start, pointer)
        return round(stepped(value, step), 6) if step > 0 else round(value, 1)

    def label(self) -> str:
        """What was typed, as the plan writes it next to the pointer."""
        if self.mode == "rotate":
            return _("angle: {value}_°").format(value=self.fields[0])
        if self.field_at == 1:
            return _("direction: {value}_° from North").format(value=self.fields[1])
        return _("distance: {value}_").format(value=self.fields[0])
