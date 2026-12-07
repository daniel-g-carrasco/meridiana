"""Immutable plan drawing data, in scene metres (East, minus North). No Qt."""
from __future__ import annotations

import math

import numpy as np

from meridiana.core.geometry import roofs
from meridiana.app.interface import view_colours
from meridiana.app.view import plan_modules
from meridiana.i18n import number

# The dashed outlines the plan draws joined (PlanController.outlineDashes) instead of a Shape each: the kinds that
# come after every fill of the outline layer but the modules set aside, so drawn after the whole layer they lie as
# they lay (the sub-fields' dashes lie under the obstacles' hatch, and keep their own Shape)
JOINED_DASHES = ('fire_guide', 'group')


def scene_of(project, results: dict, drawing=None) -> dict:
    objects, labels, segments = [], [], []

    def add(kind, oid, ring, stroke, fill='transparent', width=view_colours.Annotation.STROKE, closed=True, key='', **extra):
        points = [[float(x), -float(y)] for x, y in ring]
        if not points:
            return
        objects.append(dict(kind=kind, oid=oid, key=key, points=points, stroke=stroke,
                            fill=fill, width=width, closed=closed, **extra))
        if kind != 'slope':                 # R778: an arrow, left out from far, is nothing to snap to
            end = ring[1:] + ring[:1] if closed else ring[1:]
            segments.extend((tuple(a), tuple(b)) for a, b in zip(ring, end, strict=False))

    c, widths = view_colours.PHOTO, view_colours.WIDTHS
    for b in project.buildings:
        add('building', b.id, b.footprint, c['bld_stroke'], c['bld_fill'], widths['building'])
        for i, pitch in enumerate(b.pitches()):
            if pitch.tilt > 0:
                add('pitch', f'{b.id}:{i}', pitch.ring, c['pitch'], width=widths['pitch'])
                # R778: the arrow down the pitch stays on it; `span` (m) lets the plan leave out the ones too short on
                # screen (plan_levels.SLOPE_ARROW)
                xs, ys = zip(*pitch.ring, strict=True)
                arrow = roofs.slope_arrow(pitch.ring, pitch.azimuth, max(1., .25*min(max(xs)-min(xs), max(ys)-min(ys))))
                if arrow is not None:
                    for line in ([arrow.tail, arrow.tip], list(arrow.head)):
                        add('slope', b.id, line, c['pitch'], width=view_colours.Annotation.STROKE, closed=False,
                            span=arrow.length)
        # Ridges are already calculated in the shared roof core.
        for a, z in roofs.ridges(b.pitches(), b.height):
            add('ridge', b.id, [a[:2], z[:2]], c['pitch'], closed=False)
    for sf in project.subfields:
        add('subfield', sf.id, sf.ring, c['sub_stroke'], c['sub_fill'], widths['subfield'], dashed=True)
    for e in project.exclusions:
        # format 32: a raised obstacle (a duct, a rack) has its outline dashed, as the plan says «above» for a
        # sub-field; one that stands on the roof is drawn as before
        add('exclusion', e.id, e.ring, c['exclusion'], c['exclusion'] + '22', widths['exclusion'],
            **({'dashed': True} if e.raised() else {}))
    for prop in project.props:
        ring = prop.footprint()
        add('prop', prop.id, ring, c['prop'], c['prop'] + '33')
        x, y = prop.at[:2]
        for a, b in (((x - .3, y), (x + .3, y)), ((x, y - .3), (x, y + .3))):
            add('prop_mark', prop.id, [a, b], c['prop'], closed=False)
    # R445, decision 2: the fire-brigade rules as guides on the roofs subject to them (1 m from the edge, 1 m around
    # the vents, openings and plant), dashed, never a wall
    for bid, ring in project.fire_guides():
        add('fire_guide', bid, ring, c['guide'], width=widths['guide'], dashed=True)
    for sfid, result in results.items():
        if isinstance(result, Exception):
            continue
        for group in result.groups:
            add('group', sfid, group, c['guide'], width=widths['guide'], dashed=True)
        # R445, decision 3: the modules set aside on an obstacle or off the roof, red, a click puts them back
        for module in getattr(result, 'blocked', None) or []:
            add('blocked', sfid, [tuple(q) for q in module.corners], c['sweep_remove'], c['sweep_remove'] + '55',
                view_colours.Annotation.STROKE, key=module.key)
    modules = drawing.modules if drawing is not None else plan_modules.records(results)
    points = [p for item in objects for p in item['points']]
    if drawing is not None and modules:
        points.extend((drawing.bounds[:, :2].min(axis=0), drawing.bounds[:, 2:].max(axis=0)))
    else:
        points.extend(p for module in modules for p in module['points'])
    if points:
        a = np.asarray(points)
        low, high = a.min(axis=0), a.max(axis=0)
        bounds = [*low.tolist(), *np.maximum(1., high - low).tolist()]
    else:
        bounds = [-20., -20., 40., 40.]
    return dict(objects=objects, modules=modules, labels=labels, bounds=bounds, segments=segments)


def module_geometry(modules):
    """Six triangle vertices and eight line vertices per module, no polygon rasterisation."""
    quads = np.asarray([[(p.x(), p.y()) if hasattr(p, 'x') else p for p in m['points']]
                        for m in modules], dtype=np.float32).reshape(-1, 4, 2)
    return (np.ascontiguousarray(quads[:, [0, 1, 2, 0, 2, 3]].reshape(-1, 2)),
            np.ascontiguousarray(quads[:, [0, 1, 1, 2, 2, 3, 3, 0]].reshape(-1, 2)))


def side_labels(ring):
    """R276/R336: label centres in world coordinates, text in logical screen pixels."""
    return [dict(index=i, x=(a[0] + b[0]) / 2, y=-(a[1] + b[1]) / 2,
                 length=math.dist(a, b), text=f'{i + 1}  {number(math.dist(a, b))} m')
            for i, (a, b) in enumerate(zip(ring, ring[1:] + ring[:1], strict=True))]


def moved(before, after) -> bool:
    """R547: whether a module that is in both drawings is somewhere else (a layout that answers a change and moves
    modules: they fade in at their new place instead of jumping). Modules only taken out or added are not moved."""
    was = {(m['oid'], m['key']): m['points'][0] if m['points'] else None for m in before}
    return any(was.get((m['oid'], m['key']), at) != at
               for m in after for at in [m['points'][0] if m['points'] else None])


def lit_pens(colour: str, width: float, alpha: int) -> tuple[dict, dict]:
    """Fill and outline passes; the common view component supplies the only halo."""
    return (dict(stroke='transparent', width=width, fill=colour + f'{alpha:02x}',
                 dashed=False),
            dict(stroke=colour, width=width, fill='transparent', dashed=False))
