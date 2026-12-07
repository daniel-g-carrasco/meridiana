"""Plan geometry that the layout process prepares before publishing its results."""
from dataclasses import dataclass

import numpy as np

from meridiana.app.view.plan_wiring import joined


def records(results):
    modules = []
    for sfid, result in results.items():
        if isinstance(result, Exception):
            continue
        for module in result.modules:
            modules.append(dict(kind='module', oid=sfid, key=module.key, rid=module.rid,
                                points=[[float(x), -float(y)] for x, y in module.corners],
                                centre=[float(module.centre[0]), -float(module.centre[1])]))
    return modules


def boxes(modules):
    quads = np.asarray([m['points'] for m in modules], dtype=float).reshape(-1, 4, 2)
    return np.column_stack((quads.min(axis=1), quads.max(axis=1)))


@dataclass
class Drawing:
    modules: list
    bounds: np.ndarray
    paths: list
    rows: list
    outlines: dict


def prepare(results):
    modules = records(results)
    outlines = {}
    paths = joined(modules, outlines=outlines)
    return Drawing(modules, boxes(modules), paths, joined(row_outlines(modules), stroke='transparent'), outlines)


ROW_JOIN = 0.03             # m: the gaps a row's fill closes between two modules side by side (the clamps')


def row_outlines(modules):
    """The fill of each row of modules from far (R707: what the plan fills instead of every module when a module is a
    few pixels): the very outlines of its modules, those side by side in a line of the row joined across the clamps'
    gap. Never a rectangle around the row (R743: with modules stacked or east-west it stood out of them and off the
    strings' colours): a module out of the row's frame keeps its own outline."""
    rows = {}
    for module in modules:
        rows.setdefault((module['oid'], module.get('rid')), []).append(module['points'])
    out = []
    for quads in rows.values():
        q = np.asarray(quads, dtype=float).reshape(-1, 4, 2)
        u = q[0, 1] - q[0, 0]
        u = u / max(float(np.hypot(*u)), 1e-12)
        v = np.array([-u[1], u[0]])
        centres = q.mean(axis=1)
        if np.ptp(centres @ v) > np.ptp(centres @ u):    # u along the row: its lines' modules are joined along u
            u, v = v, -u
        s, t = q @ u, q @ v
        s0, s1, t0, t1 = s.min(1), s.max(1), t.min(1), t.max(1)
        x, y = q[..., 0], q[..., 1]
        area = .5 * np.abs((x * np.roll(y, -1, 1) - np.roll(x, -1, 1) * y).sum(1))
        framed = np.isclose((s1 - s0) * (t1 - t0), area, rtol=1e-6, atol=1e-8)
        out += [dict(points=q[i].tolist()) for i in np.flatnonzero(~framed)]
        if not framed.any():
            continue
        s0, s1, t0, t1 = (a[framed] for a in (s0, s1, t0, t1))
        order = np.lexsort((s0, np.round(t1, 3), np.round(t0, 3)))
        s0, s1, t0, t1 = s0[order], s1[order], t0[order], t1[order]
        # a run starts where the line changes or the gap to the module before is wider than the clamps'
        starts = np.flatnonzero(np.r_[True, (np.abs(np.diff(t0)) >= 1e-3) | (np.abs(np.diff(t1)) >= 1e-3)
                                      | (s0[1:] - s1[:-1] > ROW_JOIN)])
        a, b, c, d = s0[starts], np.maximum.reduceat(s1, starts), t0[starts], t1[starts]
        corners = np.stack([np.stack(pair, axis=-1) for pair in ((a, c), (b, c), (b, d), (a, d))], axis=1)
        out += [dict(points=ring.tolist()) for ring in corners[..., :1] * u + corners[..., 1:] * v]
    return out
