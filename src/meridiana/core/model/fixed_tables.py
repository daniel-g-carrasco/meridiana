"""Fixed ground racks built from the existing tilted module rows."""
from dataclasses import dataclass
import math

from meridiana.core.layout import layout
from meridiana.i18n import _, number

from . import model

MAX_TILT = 60


@dataclass(frozen=True)
class Spec:
    stack: int = 2
    columns: int = 3
    repeats: int = 1
    pitch: float = 5.0
    clearance: float = 0.9
    tilt: float = 15.0
    azimuth: float = 0.0
    portrait: bool = False
    gap: float = 0.02
    stack_gap: float = 0.02
    modules: bool = True

    def params(self) -> dict:
        return dict(mounting="ground", stack=self.stack, table_modules=self.columns, portrait=self.portrait,
                    pitch_mode="value", pitch=self.pitch, stand_off=self.clearance, tilt=self.tilt,
                    azimuth=self.azimuth, gap=self.gap, stack_gap=self.stack_gap, edge=0.0)

    @classmethod
    def from_field(cls, sf):
        row = sf.hand_rows()[0]
        p = sf.layout_params()
        return cls(p.stack, row.count, len(sf.rows), p.pitch, p.stand_off, p.tilt, row.azimuth,
                   p.portrait, p.gap, p.stack_gap, sf.filled)


def row_grid(columns: int, stack: int, repeats: int, size: layout.Sizes) -> float:
    """Physical grid width. Keep drafts bounded by their footprint and the total number of preview faces."""
    if any(type(n) is not int or n < 1 for n in (columns, stack, repeats)):
        raise ValueError(_("Enter whole numbers greater than zero for the module grid."))
    if not all(math.isfinite(n) and n > 0 for n in (size.along, size.across, size.depth)):
        raise ValueError(_("Invalid module dimensions"))
    width = columns * size.along + (columns - 1) * size.gap
    if columns * stack * repeats > 10000 or max(width, size.depth) > 1000:
        raise ValueError(_("The module grid exceeds the preview capacity or the maximum extent of 1,000 m."))
    return width


def outline(frame, at, width, depth):
    return [[at[0] + x, at[1] + y] for x, y in
            (frame.to_plan(u, v) for u, v in ((0, 0), (width, 0), (width, depth), (0, depth)))]


def draft(project, spec: Spec, at, mid, sid="preview", name=""):
    params = spec.params()
    p = layout.Params(**params)
    if not all(math.isfinite(v) for v in (p.azimuth, p.tilt, p.stand_off, p.gap, p.stack_gap, p.pitch)):
        raise ValueError(_("Invalid rack dimensions"))
    if not 0 <= p.tilt <= MAX_TILT or not 0.15 <= p.stand_off <= 100 or min(p.gap, p.stack_gap) < 0 or p.pitch <= 0:
        raise ValueError(_("Invalid rack dimensions"))
    sf = model.SubField(sid, name or _("Fixed ground racks"), [], module=mid, params=params,
                        filled=spec.modules, manual=True, fixed_rack=True)
    size = layout.Sizes.of(project.module_of(sf), p, p.tilt)
    width = row_grid(spec.columns, spec.stack, spec.repeats, size)
    if spec.repeats > 1 and spec.pitch < size.depth - 1e-6:
        raise ValueError(_("The racks overlap. Increase the row pitch to at least {minimum} m.").format(
            minimum=number(math.ceil((size.depth - 1e-6) * 100) / 100)))
    depth = size.depth + (spec.repeats - 1) * spec.pitch
    if depth > 1000:
        raise ValueError(_("The total depth exceeds 1,000 m."))
    frame = layout.row_frame(spec.azimuth, size)
    sf.ring = outline(frame, at, width, depth)
    places = [i * (size.along + p.gap) for i in range(spec.columns)]
    for i in range(spec.repeats):
        dx, dy = frame.to_plan(0, i * spec.pitch)
        sf.rows.append(layout.Row(f"r{i + 1}", at[0] + dx, at[1] + dy, spec.azimuth, places).as_dict())
    return sf, (width, size.depth, depth, spec.clearance + size.rise)


def put(project, spec, at, mid, record=None, replace_id=""):
    if record is not None:
        project.modules[mid] = dict(record)
    old = next((sf for sf in project.subfields if sf.id == replace_id and sf.fixed_rack), None)
    if replace_id and old is None:
        raise ValueError(_("The fixed rack is no longer in this variant."))
    sf, _dimensions = draft(project, spec, at, mid, old.id if old else project.new_id("s"), old.name if old else "")
    if old:
        sf.removed, sf.kept = old.removed, old.kept
        project.subfields[project.subfields.index(old)] = sf
    else:
        project.subfields.append(sf)
    return sf.id


def structure(project, sf):
    """Indicative posts and rails. There is no roof over the rack."""
    p = project.fill_params(sf)
    module = project.module_of(sf)
    if p.mounting != "ground":
        return []
    out = []
    for row in sf.hand_rows():
        if not row.places:
            continue
        size = layout.Sizes.of(module, p, p.tilt, row.turned)
        frame = layout.row_frame(row.azimuth, size)
        width = max(row.places) - min(row.places) + size.along
        post = min(0.10, width / 8, size.depth / 8)
        beam = min(0.12, size.depth / 8)

        def box(u, v, w, d, z0, z1, kind, frame=frame, row=row):
            x, y = frame.to_plan(u + min(row.places), v)
            out.append(dict(ring=outline(frame, (row.x + x, row.y + y), w, d),
                            z0=z0, z1=z1, kind=kind, id=sf.id, building=None, subfield=sf.id))

        for across in (size.depth * 0.23, size.depth * 0.77):
            front = across - beam / 2
            top = p.stand_off + front * math.tan(math.radians(p.tilt))
            bottom = max(0.01, top - 0.08)
            box(0, front, width, beam, bottom, top, "beam")
            for along in (width * 0.18, width * 0.82):
                box(along - post / 2, across - post / 2, post, post, 0, bottom, "column")
    return out
