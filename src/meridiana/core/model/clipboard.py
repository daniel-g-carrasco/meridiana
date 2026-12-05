"""Copy, cut and paste of a sub-field, a building, an exclusion or a 3D object (R432). No Qt: the plan collects the
gestures, the session applies the change.

What is taken is a copy of the object, with what belongs to it: a sub-field with the parts of its split (R426), a
building with what stands on it. A paste has its centre at the point given and new ids.

A sub-field takes the pitch, the tilt and the azimuth of where it falls, by the same rule as a move (move.py, R426:
the pitch that holds most of its area): the module and the mounting stay, unless that mounting cannot stand there, and
the modules are laid again on the new plane. One that falls half off a roof is refused with the reason: nothing is
pasted in silence. Strings are not copied: the modules pasted are in no string, and the checks of the Plant say so.

`cut` also takes the strings' references to what goes. Paste after a cut joins the cut in one undo step in the plan."""

from __future__ import annotations

import copy
from dataclasses import dataclass, field

from meridiana.core.layout import layout
from . import model, move
from meridiana.i18n import _



@dataclass
class Clip:
    kind: str                       # "subfield", "building", "exclusion", "prop"
    subfields: list = field(default_factory=list)
    building: object = None
    exclusions: list = field(default_factory=list)
    props: list = field(default_factory=list)
    modules: dict = field(default_factory=dict)     # the modules its sub-fields use, for a project without them
    centre: tuple = (0.0, 0.0)
    source: tuple = ("", "")        # (kind, id) as it was taken
    planes: dict = field(default_factory=dict)      # sub-field id -> (tilt, azimuth) of the plane it was taken on
    kept_rows: bool = False         # the last paste kept the rows by hand (a plane alike), for its note
    # kind "modules" (Daniel 27/11/2026, point 7): each module's (dx, dy, azimuth, turned) from their middle, its
    # corners from that middle for the preview, and where they were taken (sub-field id, key) for a cut
    items: list = field(default_factory=list)
    shapes: list = field(default_factory=list)
    refs: list = field(default_factory=list)
    cut_step: object = None         # the undo step of the cut, until a paste joins it


def take(project, kind: str, oid: str) -> Clip:
    """A copy of the object, for later; ValueError for what cannot be taken."""
    clip = Clip(kind, source=(kind, oid))
    if kind == "subfield":
        clip.subfields = copy.deepcopy(move._group_of(project, oid))
        if not clip.subfields:
            raise ValueError(_("there is no such object to move"))
    elif kind == "building":
        b = project.building(oid)
        if b is None:
            raise ValueError(_("there is no such object to move"))
        clip.building = copy.deepcopy(b)
        clip.subfields = copy.deepcopy([s for s in project.subfields if s.building == oid])
        clip.exclusions = copy.deepcopy([e for e in project.exclusions if e.building == oid])
        clip.props = copy.deepcopy([x for x in project.props if x.building == oid])
    elif kind == "exclusion":
        clip.exclusions = copy.deepcopy([e for e in project.exclusions if e.id == oid])
        if not clip.exclusions:
            raise ValueError(_("there is no such object to move"))
    elif kind == "prop":
        clip.props = copy.deepcopy([x for x in project.props if x.id == oid])
        if not clip.props:
            raise ValueError(_("there is no such object to move"))
    else:
        raise ValueError(_("Select a sub-field, a building, an exclusion or a 3D object first."))
    clip.modules = {s.module: copy.deepcopy(project.modules[s.module]) for s in clip.subfields
                    if s.module in project.modules}
    clip.planes = {s.id: _plane(project, s) for s in clip.subfields}
    clip.centre = move.centre_of(_own_rings(clip))
    return clip


def take_many(project, oids: list) -> Clip:
    """Several sub-fields selected together (R439, R759): each with the parts of its split, each part once."""
    seen, parts = set(), []
    for oid in oids:
        for s in move._group_of(project, oid):
            if s.id not in seen:
                seen.add(s.id)
                parts.append(s)
    if not parts:
        raise ValueError(_("there is no such object to move"))
    clip = Clip("subfield", source=("subfield", parts[0].id), subfields=copy.deepcopy(parts))
    clip.modules = {s.module: copy.deepcopy(project.modules[s.module]) for s in clip.subfields
                    if s.module in project.modules}
    clip.planes = {s.id: _plane(project, s) for s in clip.subfields}
    clip.centre = move.centre_of(_own_rings(clip))
    return clip


def take_modules(project, results: dict, refs: list) -> Clip:
    """Modules picked one by one (sub-field id, key), from the layouts in `results`: their places to each other,
    their facing; a module of no layout is left out. ValueError when none is left."""
    picked = []
    for sfid, key in dict.fromkeys(tuple(r) for r in refs):
        result = results.get(sfid)
        m = next((m for m in getattr(result, "modules", []) if m.key == key), None)
        if m is None:
            continue
        row = next((r for r in result.rows if r.id == m.rid), None)
        picked.append((sfid, key, m, row.azimuth if row is not None else 0.0, bool(m.turned)))
    if not picked:
        raise ValueError(_("Select the modules first: a click, Shift+click or a window."))
    cx = sum(m.centre[0] for _s, _k, m, _a, _t in picked) / len(picked)
    cy = sum(m.centre[1] for _s, _k, m, _a, _t in picked) / len(picked)
    clip = Clip("modules", source=("module", picked[0][0]), centre=(cx, cy))
    clip.items = [(round(m.centre[0] - cx, 6), round(m.centre[1] - cy, 6), az, turned)
                  for _s, _k, m, az, turned in picked]
    clip.shapes = [[[float(x) - cx, float(y) - cy] for x, y in m.corners] for _s, _k, m, _a, _t in picked]
    clip.refs = [(s, k) for s, k, _m, _a, _t in picked]
    return clip


def module_target(project, point):
    """The sub-field modules are pasted into (manual.landing, Daniel 28/11/2026): the one under the point, or the area
    drawn as modules beside it; None where a new area is made for them (manual.paste_free). ValueError with the reason
    where nothing is under the point to lay on."""
    from meridiana.core.layout import manual
    target, _host, why = manual.landing(project, point)
    if why:
        raise ValueError(why)
    return target


def _own_rings(clip: Clip) -> list:
    """The outlines that give the centre: the object itself, not what stands on it."""
    if clip.kind == "subfield":
        return [s.ring for s in clip.subfields]
    if clip.kind == "building":
        return [clip.building.footprint]
    if clip.kind == "exclusion":
        return [e.ring for e in clip.exclusions]
    return [x.footprint() for x in clip.props]


def rings(clip: Clip, point) -> list[list[list[float]]]:
    """The outlines of what would be pasted with its centre at `point`, the object's first."""
    if clip.kind == "modules":
        return [[[float(point[0]) + x, float(point[1]) + y] for x, y in shape] for shape in clip.shapes]
    f = move.shift(float(point[0]) - clip.centre[0], float(point[1]) - clip.centre[1])
    out = [move.moved(ring, f) for ring in _own_rings(clip)]
    if clip.kind == "building":
        out += [move.moved(x.ring, f) for x in (*clip.subfields, *clip.exclusions)]
        out += [move.moved(x.footprint(), f) for x in clip.props]
    return out


def _landing(project, ring):
    """Where an outline falls: (building or None for the ground, place in its pitches() or None, why it cannot stand
    there or "")."""
    from shapely.ops import unary_union
    from meridiana.i18n import number
    shape = move._polygon(ring)
    best, roof, most = None, None, move.OUTSIDE_TOLERANCE
    for b in project.buildings:
        top = unary_union([move._polygon(b.footprint), *(move._polygon(p.ring) for p in b.pitches())])
        on = float(shape.intersection(top).area)
        if on > most:
            best, roof, most = b, top, on
    if best is None:
        return None, None, ""
    off = float(shape.difference(roof).area)
    if off > move.OUTSIDE_TOLERANCE:
        return best, None, _("it does not fit on {name}: {area} m² would stand off its roof").format(
            name=best.name, area=number(off, 1))
    return best, move._largest_pitch(best, ring), ""


def refused(project, clip: Clip, point, results=None) -> str:
    """Why it cannot be pasted at `point`, or "". A sub-field has a plane to find and may not fall over another one
    (R759: a paste where it was copied made a double); modules go into the sub-field under the point; the others
    stand anywhere."""
    if clip.kind == "modules":
        from meridiana.core.layout import manual
        try:
            target = module_target(project, point)
            if target is None:
                manual.paste_free(project, clip.items, point)
            else:
                manual.paste_modules(project, target.id, clip.items, point, (results or {}).get(target.id))
        except ValueError as error:
            return str(error)
        return ""
    if clip.kind != "subfield":
        return ""
    from meridiana.i18n import number
    for ring in rings(clip, point):
        why = _landing(project, ring)[2]
        if why:
            return why
        shape = move._polygon(ring)
        for other in project.subfields:
            if len(other.ring) >= 3:
                over = float(shape.intersection(move._polygon(other.ring)).area)
                if over > move.OUTSIDE_TOLERANCE:
                    return _("it would lie over «{name}» ({area} m²): move the pointer where the place is "
                             "free").format(name=other.name or other.id, area=number(over, 1))
    return ""


def where(project, clip: Clip, point) -> str:
    """Where a sub-field would fall, in a few words, for the hint and for the note of a paste."""
    if clip.kind == "modules":
        try:
            target = module_target(project, point)
        except ValueError as error:
            return str(error)
        return _("into «{name}»").format(name=target.name or target.id) if target is not None else _("in a new area")
    if clip.kind != "subfield":
        return ""
    b, index, why = _landing(project, rings(clip, point)[0])
    if why:
        return why
    return _("on the ground") if b is None else _("on {name}, pitch {n}").format(name=b.name, n=(index or 0) + 1)


def _fit_mounting(params: dict, tilt: float | None, limit: float = model.SLOPE_LIMIT,
                  flat: float = model.FLAT_SLOPE) -> None:
    """The mounting of a sub-field where it fell (`tilt`: None on the ground), as a move gives it (model.fitted, D5)."""
    mounting = params.get("mounting", layout.Params().mounting)
    fit = model.fitted(mounting, tilt, limit, flat)
    if fit != mounting:
        params["mounting"] = fit


def _plane(project, sf) -> tuple[float, float]:
    surface = project.surface_of(sf)
    return round(float(surface.tilt), 3), round(float(surface.azimuth), 3)


def _same_plane(a: tuple, b: tuple) -> bool:
    """Two planes the rows by hand lie on alike: as level, or as tilted and facing the same way (0,01 degrees)."""
    if a[0] <= 0.01 and b[0] <= 0.01:
        return True
    return abs(a[0] - b[0]) <= 0.01 and abs((a[1] - b[1] + 180.0) % 360.0 - 180.0) <= 0.01


def kept_layout(clip: Clip) -> bool:
    """Whether the last paste kept the rows by hand of the sub-fields (for the note of the paste)."""
    return clip.kept_rows


def _fresh_name(taken: set, name: str) -> str:
    return _("{name} (copy)").format(name=name) if name in taken else name


def _paste_subfields(p, clip: Clip, f, parts: list) -> list[str]:
    """Each part with a new id, on where it falls, its modules to lay again."""
    made = []
    names = {s.name for s in p.subfields}
    for module, spec in clip.modules.items():
        p.modules.setdefault(module, copy.deepcopy(spec))
    clip.kept_rows = False
    for source in parts:
        sf = copy.deepcopy(source)
        sf.id = p.new_id("s")
        sf.ring = move.moved(source.ring, f)
        sf.name = _fresh_name(names, source.name)
        sf.params = {k: v for k, v in sf.params.items() if k not in model.ELECTRICAL}
        b, index, why = _landing(p, sf.ring)
        if why:
            raise ValueError(why)
        sf.building = b.id if b is not None else None
        sf.pitch = b.pitch_ref(index if index is not None else 0) if b is not None else None
        # Daniel 27/11/2026, point 7: a sub-field with its rows by hand (one drawn as its modules, modules taken out,
        # rows drawn) lost them at every paste: laid again. On a plane alike they come with it, moved as a move does;
        # on another plane they are laid again, as before
        taken = clip.planes.get(source.id)
        sf.support = None
        alike = taken is not None and _same_plane(taken, _plane(p, sf))
        if source.manual and source.rows and source.support is None and alike:
            sf.rows = move.moved_rows(source.rows, f, 0.0)
            clip.kept_rows = True
        else:
            sf.manual, sf.rows, sf.removed = False, [], []
        _fit_mounting(sf.params, b.pitches()[index or 0].tilt if b is not None else None, model.slope_limit(p),
                      model.flat_slope(p))
        p.subfields.append(sf)
        made.append(sf.id)
    # the parts of one split stay together, each split on its own (several sub-fields pasted at once, R759)
    firsts, together = {}, {}
    for source, sid in zip(parts, made, strict=True):
        key = source.group or source.id
        firsts.setdefault(key, sid)
        together[key] = together.get(key, 0) + 1
    for source, sf in zip(parts, p.subfields[-len(made):], strict=True):
        key = source.group or source.id
        sf.group = firsts[key] if together[key] > 1 else ""
    return made


def _paste_building(p, clip: Clip, f) -> str:
    """The building with what stands on it, as it is: same roof, so its rows by hand stay, in no string."""
    b = copy.deepcopy(clip.building)
    b.id = p.new_id("b")
    b.name = _fresh_name({x.name for x in p.buildings}, b.name)
    p.buildings.append(b)
    for source in clip.subfields:
        sf = copy.deepcopy(source)
        sf.id, sf.building, sf.group = p.new_id("s"), b.id, ""
        sf.params = {k: v for k, v in sf.params.items() if k not in model.ELECTRICAL}
        p.subfields.append(sf)
    for module, spec in clip.modules.items():
        p.modules.setdefault(module, copy.deepcopy(spec))
    for source in clip.exclusions:
        e = copy.deepcopy(source)
        e.id, e.building = p.new_id("e"), b.id
        p.exclusions.append(e)
    for source in clip.props:
        x = copy.deepcopy(source)
        x.id, x.building = p.new_id("o"), b.id
        p.props.append(x)
    move._apply(p, "building", b.id, f, 0.0)
    return b.id


def paste(project, clip: Clip, point, results=None):
    """The change that pastes the clip with its centre at `point`; it gives the new ids, the object's first (for
    modules, the sub-field they went into)."""
    why = refused(project, clip, point, results)
    if why:
        raise ValueError(why)
    if clip.kind == "modules":
        from meridiana.core.layout import manual
        target = module_target(project, point)
        if target is None:                      # a new area drawn as modules for them, with the defaults
            made = manual.paste_free(project, clip.items, point)
            return lambda p: [made(p)]
        put = manual.paste_modules(project, target.id, clip.items, point, (results or {}).get(target.id))

        def into(p):
            put(p)
            return [target.id]
        return into
    f = move.shift(float(point[0]) - clip.centre[0], float(point[1]) - clip.centre[1])

    def change(p):
        if clip.kind == "subfield":
            return _paste_subfields(p, clip, f, clip.subfields)
        if clip.kind == "building":
            return [_paste_building(p, clip, f)]
        if clip.kind == "exclusion":
            e = copy.deepcopy(clip.exclusions[0])
            e.id = p.new_id("e")
            p.exclusions.append(e)
            move._apply(p, "exclusion", e.id, f, 0.0)
            return [e.id]
        x = copy.deepcopy(clip.props[0])
        x.id = p.new_id("o")
        p.props.append(x)
        move._apply(p, "prop", x.id, f, 0.0)
        return [x.id]
    return change


def drop(p, kind: str, oid: str) -> None:
    """An object off the project, with what stands on a building."""
    if kind == "building":
        p.buildings = [b for b in p.buildings if b.id != oid]
        p.subfields = [s for s in p.subfields if s.building != oid]
        p.exclusions = [e for e in p.exclusions if e.building != oid]
        p.props = [x for x in p.props if x.building != oid]
    else:
        attr = {"subfield": "subfields", "exclusion": "exclusions", "prop": "props"}.get(kind)
        if attr:
            setattr(p, attr, [x for x in getattr(p, attr) if x.id != oid])


def cut(clip: Clip, results=None):
    """The change that takes off the project what the clip holds, and the strings' references to it."""
    if clip.kind == "modules":
        return _cut_modules(clip, results)

    def change(p):
        gone = {s.id for s in clip.subfields}
        if clip.kind == "subfield":
            for sf in clip.subfields:
                drop(p, "subfield", sf.id)
        else:
            drop(p, *clip.source)
        strings = p.energy.get("strings")
        if gone and strings and strings.get("runs"):
            runs = [{**r, "modules": [m for m in r.get("modules", []) if m.partition("/")[0] not in gone]}
                    for r in strings["runs"]]
            if runs != strings["runs"]:
                from meridiana.core.energy import plant
                p.energy["strings"] = plant.touched(strings, runs)
    return change


def _cut_modules(clip: Clip, results=None):
    """Modules cut: taken out of their sub-fields as Delete does (manual.delete_modules), and out of the strings."""
    from meridiana.core.layout import manual
    by_field: dict = {}
    for sfid, key in clip.refs:
        by_field.setdefault(sfid, []).append(key)

    def change(p):
        for sfid, keys in by_field.items():
            manual.delete_modules(p, sfid, keys, (results or {}).get(sfid))(p)
        gone = {f"{s}/{k}" for s, k in clip.refs}
        strings = p.energy.get("strings")
        if strings and strings.get("runs"):
            runs = [{**r, "modules": [m for m in r.get("modules", []) if m not in gone]} for r in strings["runs"]]
            if runs != strings["runs"]:
                from meridiana.core.energy import plant
                p.energy["strings"] = plant.touched(strings, runs)
    return change
