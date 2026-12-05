"""Near shading from the scene, as PVsyst's 3D near shadings do: the obstacles (a chimney, roof plant, a
parapet, a tree, the other buildings) cast their shadows on the planes of the modules for a grid of sun
positions; the shaded share of the modules' area, read hour by hour, takes the direct and circumsolar light,
and the part of the sky the obstacles hide, integrated over the dome as the horizon's is, takes the diffuse.

An obstacle is a set of convex solids given by their corners: a vertical prism on a convex footprint, the
volume under a roof pitch; a footprint that is not convex is cut into triangles. The shadow of a convex
solid on a plane, along the sun's rays, is the convex hull of the shadows of its corners, once the solid is
cut by the plane: what lies behind the plane of the modules cannot shade their face. The modules of an
array lie on parallel planes (one for a roof, one per row of tilted tables), each with its own shadows.

The linear loss is the shaded share of the area. The electrical effect, once the modules are laid in strings,
follows the experimental model of Martinez-Moreno, Munoz and Lorenzo (Solar Energy Materials and Solar Cells
94, 2010, 2298-2303; pvlib.shading.direct_martinez): the direct light of a string is cut by its shaded share
and again by the share of its blocks (the cells behind one bypass diode) that the shadow touches. The blocks
are drawn on each module as pvlib's notes describe them: three strips along the long side, one per diode,
split in two halves in a module of half cells (its junction boxes apart). A module standing upright and
shaded from below has all its blocks touched; one of half cells keeps its upper half. PVsyst's partition
model, which loses a whole string for one shaded row of cells and then scales by a fraction, is an upper
bound by its own help's account: a parapet along the ends of the rows would cost half the direct light.
"""

from __future__ import annotations

import hashlib
import math
import time
from dataclasses import dataclass, field

import numpy as np

from meridiana.core.compute import resources
from meridiana.i18n import _
from .year_progress import QUIET

AZ_STEP, EL_STEP = 5.0, 4.0
AZIMUTHS = np.arange(0.0, 360.0, AZ_STEP)            # of the sun, from North clockwise
ELEVATIONS = np.arange(2.0, 90.0, EL_STEP)
CELL_LEVELS = 17                 # nine cohorts gave a 19% error in the partial-cell regression


@dataclass
class Solid:
    corners: np.ndarray             # (k, 3): x East, y North, z up, local metres
    name: str = ""
    panel: bool = False


@dataclass
class Shading:
    """What the simulation needs of an array's near shading."""
    table: np.ndarray               # shaded share of the modules: rows ELEVATIONS, columns AZIMUTHS
    sky: float                      # share of the isotropic sky the modules still see past the obstacles
    obstacles: list[str] = field(default_factory=list)
    keys: list = field(default_factory=list)          # the modules' keys, in the order of `modules`
    modules: np.ndarray | None = None                 # each module's shaded share, (modules, rows, columns)
    blocks: np.ndarray | None = None                  # the blocks of each module the shadow touches, same shape
    per_module: int = 3                               # blocks a module has
    block_fractions: np.ndarray | None = None          # uint16/65535, module x block x elevation x azimuth
    cell_histograms: dict = field(default_factory=dict)  # shaded module index -> block x cohort x solar grid
    cell_resolved: bool = False
    panels: np.ndarray | None = None  # panel-only baseline for incremental obstacle loss
    module_sky: np.ndarray | None = None  # local visible fractions of isotropic sky


def _pieces(ring) -> list[list[int]]:
    """The ring itself when it is convex, else its triangles; as indices into the ring."""
    n = len(ring)
    turns = set()
    for i in range(n):
        (ax, ay), (bx, by), (cx, cy) = ring[i - 1], ring[i], ring[(i + 1) % n]
        cross = (bx - ax) * (cy - by) - (by - ay) * (cx - bx)
        if abs(cross) > 1e-12:
            turns.add(cross > 0)
    if len(turns) <= 1:
        return [list(range(n))]
    from meridiana.core.geometry.mesh import triangulate
    return [list(t) for t in triangulate([tuple(p) for p in ring])]


def prism(ring, z0: float, z1: float, name: str = "") -> list[Solid]:
    """A vertical prism on a plan ring, from z0 up to z1."""
    ring = [(float(x), float(y)) for x, y in ring]
    if len(ring) < 3 or z1 <= z0:
        return []
    return [Solid(np.array([(*ring[i], z) for z in (z0, z1) for i in idx]), name) for idx in _pieces(ring)]


def under(ring3d, z_bottom: float, name: str = "") -> list[Solid]:
    """The volume between a plane polygon in space (a roof pitch) and the horizontal plane z_bottom."""
    pts = [(float(x), float(y), float(z)) for x, y, z in ring3d]
    if len(pts) < 3 or max(p[2] for p in pts) <= z_bottom + 1e-6:
        return []
    out = []
    for idx in _pieces([(x, y) for x, y, _z in pts]):
        top = [pts[i] for i in idx]
        out.append(Solid(np.array(top + [(x, y, z_bottom) for x, y, _z in top]), name))
    return out


def sun_vectors(azimuth, elevation) -> np.ndarray:
    """Towards the sun (N x 3), x East, y North, z up; azimuth from North clockwise, degrees."""
    a, e = np.radians(np.asarray(azimuth, dtype=float)), np.radians(np.asarray(elevation, dtype=float))
    return np.stack([np.sin(a) * np.cos(e), np.cos(a) * np.cos(e), np.sin(e)], axis=-1)


def plane_axes(tilt: float, azimuth: float) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """The normal of a plane of modules and two axes on it: e1 level along the rows, e2 up the slope.
    `azimuth` is CEI 82-25's: from South, + towards West."""
    from meridiana.core.geometry import geo
    fx, fy = geo.facing_vector(azimuth)
    b = math.radians(tilt)
    n = np.array([math.sin(b) * fx, math.sin(b) * fy, math.cos(b)])
    e1 = np.array([-fy, fx, 0.0])
    e2 = np.cross(n, e1)
    return n, e1, e2


def module_corners(pm) -> np.ndarray:
    """The four corners in space of a placed module (layout.PlacedModule): its plan footprint lifted to the
    plane through its centre with its tilt."""
    return modules_corners([pm])[0]


def modules_corners(modules: list) -> np.ndarray:
    """module_corners for every module at once, (modules, corners, 3); the modules all have the same number
    of corners (a placed module has four)."""
    from meridiana.core.geometry import geo
    xy = np.array([pm.corners for pm in modules], dtype=float)
    centre = np.array([pm.centre for pm in modules], dtype=float)
    z = np.array([pm.z for pm in modules], dtype=float)
    seen: dict = {}
    facing = np.array([seen.setdefault((pm.azimuth, pm.tilt), (*geo.facing_vector(pm.azimuth),
                                                                 math.tan(math.radians(pm.tilt))))
                       for pm in modules], dtype=float)
    fx, fy, t = facing[:, 0:1], facing[:, 1:2], facing[:, 2:3]
    zc = z[:, None] - ((xy[..., 0] - centre[:, 0:1]) * fx + (xy[..., 1] - centre[:, 1:2]) * fy) * t
    return np.concatenate([xy, zc[..., None]], axis=2)


def _projected_vertices(solid: Solid, n, d: float, axes: np.ndarray, suns: np.ndarray):
    """Vertices of a convex solid's shadow, clipped to the front of the receiving plane."""
    v = solid.corners
    dist = v @ n - d
    front = dist > 1e-7
    if not front.any():
        return None
    vf, df = v[front], dist[front]
    back = ~front
    cross = np.zeros((0, 3))
    if back.any():
        vb, db = v[back], dist[back]
        t = df[:, None] / (df[:, None] - db[None, :])                    # (front, back)
        cross = (vf[:, None, :] + (vb[None, :, :] - vf[:, None, :]) * t[..., None]).reshape(-1, 3)
    ns = suns @ n                                                         # > 0 for every sun given
    proj = vf[None, :, :] - suns[:, None, :] * (df[None, :, None] / ns[:, None, None])
    uv = proj @ axes.T                                                    # (suns, front, 2)
    if len(cross):
        on_plane = np.broadcast_to(cross @ axes.T, (len(suns), len(cross), 2))
        uv = np.concatenate([uv, on_plane], axis=1)
    return uv


def _projection_hulls(uv):
    import shapely

    # the hull of the points as a line's vertices: the same polygon as from a multipoint, without a point
    # geometry for each corner
    return shapely.convex_hull(shapely.linestrings(uv) if uv.shape[1] >= 2 else shapely.multipoints(uv))


def _hulls(solid: Solid, n, d: float, axes: np.ndarray, suns: np.ndarray):
    uv = _projected_vertices(solid, n, d, axes, suns)
    return None if uv is None else _projection_hulls(uv)


def needed_cells(azimuth, elevation) -> np.ndarray:
    """The cells of the grid that the hourly sun positions given read (at() interpolates between four),
    and every other cell of the whole dome for the diffuse: the rest of the table is not computed."""
    mask = np.zeros((len(ELEVATIONS), len(AZIMUTHS)), dtype=bool)
    mask[::2, ::2] = True
    az = np.mod(np.asarray(azimuth, dtype=float), 360.0)
    el = np.asarray(elevation, dtype=float)
    up = el > 0
    az, el = az[up], el[up]
    j0 = np.floor(az / AZ_STEP).astype(int) % len(AZIMUTHS)
    i0 = np.floor(np.clip((el - ELEVATIONS[0]) / EL_STEP, 0.0, len(ELEVATIONS) - 1.0)).astype(int)
    for di in (0, 1):
        for dj in (0, 1):
            mask[np.minimum(i0 + di, len(ELEVATIONS) - 1), (j0 + dj) % len(AZIMUTHS)] = True
    return mask


def block_boxes(rect, layout: tuple[int, int] = (3, 1)) -> list[tuple[float, float, float, float]]:
    """The blocks of a module drawn on its rectangle (u0, v0, u1, v1): `layout` strips across the short side
    (one per bypass diode), each split into as many pieces along the long side (two for half cells)."""
    return [tuple(float(x) for x in b) for b in _block_rects(np.array([rect], dtype=float), layout)[0]]


def _block_rects(rects: np.ndarray, layout: tuple[int, int] = (3, 1)) -> np.ndarray:
    """block_boxes for many rectangles at once: (modules, blocks, 4), the blocks in block_boxes' order
    (strip by strip, each strip's pieces in turn)."""
    rects = np.asarray(rects, dtype=float).reshape(-1, 4)
    u0, v0, u1, v1 = (rects[:, c:c + 1] for c in range(4))
    strips, pieces = layout
    i = np.repeat(np.arange(strips), pieces)[None, :]
    j = np.tile(np.arange(pieces), strips)[None, :]
    du, dv = u1 - u0, v1 - v0
    # upright: the long side goes up the slope, the strips side by side along u; lying: the strips stacked
    upright = np.stack([u0 + du * i / strips, v0 + dv * j / pieces,
                        u0 + du * (i + 1) / strips, v0 + dv * (j + 1) / pieces], axis=-1)
    lying = np.stack([u0 + du * j / pieces, v0 + dv * i / strips,
                      u0 + du * (j + 1) / pieces, v0 + dv * (i + 1) / strips], axis=-1)
    return np.where((du <= dv)[..., None], upright, lying)


def blocks_of(cells: int, diodes: int | None = None, twin: bool | None = None) -> tuple[int, int]:
    """The blocks of a module: its bypass diodes and whether its half cells stand in two halves, when the
    source says (a PVsyst file does); otherwise three diodes, and half cells when it has more than 96."""
    halves = twin if twin is not None else bool(cells and cells > 96)
    return (int(diodes) if diodes else 3, 2 if halves else 1)


# The shaded area of a rectangle on the plane (a module, a run of modules) is measured in numpy from the
# shadow's rings, without cutting a polygon: by Green's theorem the area of a ring's region inside the slab
# va <= v <= vb and left of u = x is the sum over its edges of the integral of (u - x) dv along the part of
# the edge that lies in the slab and left of x (the pieces of the boundary on the slab's sides have dv = 0,
# those on u = x have u - x = 0, so only the edges count), in closed form for each edge; the area inside
# [a, b] x [va, vb] is the difference at b and at a, holes counted negative. Whether a shadow touches a block
# of cells is read on the convex hull of each solid: its u-range inside the block's slab against the block's.
# Many (ring, rectangle) pairs go through together, padded to the longest ring of their group.

CLIP_BUDGET = 100_000         # edge x rectangle terms held at once: bounds the memory of the measuring


def _polygon_parts(geometries):
    import shapely
    parts,owner=shapely.get_parts(geometries,return_index=True)
    while np.any(np.isin(shapely.get_type_id(parts),(6,7))):
        parts,parent=shapely.get_parts(parts,return_index=True)
        owner=owner[parent]
    poly=shapely.get_type_id(parts)==3
    return parts[poly],owner[poly]


class _Rings:
    """The rings of an object array of geometries, flat: the coordinates of every ring one after the other,
    each ring's start, length and sign (+1 an outer ring, -1 a hole), and for each geometry where its rings
    start and how many it has (contiguous). Parts that are not polygons (the hull of collinear points)
    have no area and are left out."""

    def __init__(self, geoms: np.ndarray):
        import shapely
        parts, owner = _polygon_parts(geoms)
        rings = [shapely.get_exterior_ring(parts)]
        owners = [owner]
        signs = [np.ones(len(parts))]
        holes = shapely.get_num_interior_rings(parts)
        if holes.any():
            which = np.repeat(np.arange(len(parts)), holes)
            nth = np.arange(int(holes.sum())) - np.repeat(np.cumsum(holes) - holes, holes)
            rings.append(shapely.get_interior_ring(parts[which], nth))
            owners.append(owner[which])
            signs.append(-np.ones(len(which)))
        rings, owner, sign = np.concatenate(rings), np.concatenate(owners), np.concatenate(signs)
        order = np.argsort(owner, kind="stable")
        rings, owner, self.sign = rings[order], owner[order], sign[order]
        self.coords, ring_of = shapely.get_coordinates(rings, return_index=True)
        self.length = np.bincount(ring_of, minlength=len(rings))
        self.start = np.cumsum(self.length) - self.length
        self.count = np.bincount(owner, minlength=len(geoms))
        self.first = np.cumsum(self.count) - self.count

    def expand(self, geom: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """For a list of geometry indices, every (position in the list, ring) pair."""
        cnt = self.count[geom]
        at = np.repeat(np.arange(len(geom)), cnt)
        nth = np.arange(int(cnt.sum())) - np.repeat(np.cumsum(cnt) - cnt, cnt)
        return at, self.first[geom][at] + nth

    def _groups(self, ring: np.ndarray, width: int):
        """The rings in groups of one length, in chunks within the budget: (indices into `ring`, points)."""
        lengths = self.length[ring]
        for k in np.unique(lengths):
            sel = np.flatnonzero(lengths == k)
            step = max(1, CLIP_BUDGET // (int(k) * width))
            for s in range(0, len(sel), step):
                resources.checkpoint()
                part = sel[s:s + step]
                yield part, self.coords[self.start[ring[part]][:, None] + np.arange(k)[None, :]]

    def areas_in(self, geom: np.ndarray, rects: np.ndarray) -> np.ndarray:
        """The area of each geometry `geom[i]` inside the rectangle `rects[i]` (umin, vmin, umax, vmax)."""
        at, ring = self.expand(geom)
        out = np.zeros(len(geom))
        if not len(ring):
            return out
        area = np.empty(len(ring))
        for part, pts in self._groups(ring, 2):
            r = rects[at[part]]
            left = _area_left(pts, r[:, 1], r[:, 3], r[:, [0, 2]])
            area[part] = np.abs(left[:, 1] - left[:, 0])
        np.add.at(out, at, self.sign[ring] * area)
        return out

    def touches(self, geom: np.ndarray, rects: np.ndarray) -> np.ndarray:
        """Whether each convex geometry `geom[i]` meets each of the rectangles `rects[i]` (several a row,
        (n, m, 4)): the geometry's u-range inside the rectangle's slab of v against the rectangle's."""
        at, ring = self.expand(geom)
        out = np.zeros(rects.shape[:2], dtype=bool)
        # the blocks of a module side by side share one slab: then the u-range is read once a row
        one_slab = bool(np.all(rects[..., 1] == rects[:, :1, 1]) and np.all(rects[..., 3] == rects[:, :1, 3]))
        for part, pts in self._groups(ring, 1 if one_slab else rects.shape[1]):
            r = rects[at[part]]                                                # (rows, m, 4)
            lo, hi = _u_range(pts, r[..., 1], r[..., 3]) if not one_slab else _u_range(pts, r[:, :1, 1], r[:, :1, 3])
            out[at[part]] |= (lo <= r[..., 2]) & (hi >= r[..., 0])
        return out


def _area_left(pts: np.ndarray, va: np.ndarray, vb: np.ndarray, u: np.ndarray) -> np.ndarray:
    """For each ring (rows, vertices, 2; padded with repeated vertices) the signed area of its region
    inside the slab va <= v <= vb (rows) and left of u = x, for each x of `u` (rows, m): (rows, m)."""
    x1, y1 = pts[..., 0], pts[..., 1]
    x2, y2 = np.roll(x1, -1, axis=1), np.roll(y1, -1, axis=1)
    dx, dy = x2 - x1, y2 - y1
    # the part of each edge inside the slab, as a parameter range [s0, s1] (empty when s1 <= s0); a level
    # or a vertical edge divides by one and takes the other branch of the choice
    level = dy == 0
    dy_safe = np.where(level, 1.0, dy)
    ta, tb = (va[:, None] - y1) / dy_safe, (vb[:, None] - y1) / dy_safe
    in_slab = (y1 >= va[:, None]) & (y1 <= vb[:, None])
    s0 = np.where(level, np.where(in_slab, 0.0, 1.0), np.minimum(ta, tb))
    s1 = np.where(level, np.where(in_slab, 1.0, 0.0), np.maximum(ta, tb))
    s0, s1 = np.clip(s0, 0.0, 1.0)[..., None], np.clip(s1, 0.0, 1.0)[..., None]
    # and left of each x: a further range
    flat = (dx == 0)[..., None]
    tx = (u[:, None, :] - x1[..., None]) / np.where(flat, 1.0, dx[..., None])
    at_left = (x1[..., None] <= u[:, None, :])
    l0 = np.where(flat, np.where(at_left, 0.0, 1.0), np.where(dx[..., None] > 0, 0.0, tx))
    l1 = np.where(flat, np.where(at_left, 1.0, 0.0), np.where(dx[..., None] > 0, tx, 1.0))
    t0 = np.maximum(s0, np.clip(l0, 0.0, 1.0))
    t1 = np.minimum(s1, np.clip(l1, 0.0, 1.0))
    t1 = np.maximum(t1, t0)
    # the integral of (x(t) - u) dy over [t0, t1]: dy ((x1 - u)(t1 - t0) + dx (t1^2 - t0^2) / 2)
    terms = dy[..., None] * ((x1[..., None] - u[:, None, :]) * (t1 - t0) + dx[..., None] * (t1 * t1 - t0 * t0) / 2.0)
    return terms.sum(axis=1)


def _u_range(pts: np.ndarray, va: np.ndarray, vb: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """The u-range of each convex ring (rows, vertices, 2) inside each slab va <= v <= vb (rows, m): the
    vertices inside the slab and the crossings of the edges with its sides; (inf, -inf) when none."""
    x1, y1 = pts[..., 0][:, None, :], pts[..., 1][:, None, :]                # (rows, 1, vertices)
    x2, y2 = np.roll(x1, -1, axis=2), np.roll(y1, -1, axis=2)
    dx, dy = x2 - x1, y2 - y1
    va, vb = va[..., None], vb[..., None]
    inside = (y1 >= va) & (y1 <= vb)
    lo = np.where(inside, x1, np.inf).min(axis=2)
    hi = np.where(inside, x1, -np.inf).max(axis=2)
    level = dy == 0
    dy_safe = np.where(level, 1.0, dy)
    for side in (va, vb):
        t = (side - y1) / dy_safe
        valid = ~level & (t >= 0.0) & (t <= 1.0)
        xc = x1 + dx * t
        lo = np.minimum(lo, np.where(valid, xc, np.inf).min(axis=2))
        hi = np.maximum(hi, np.where(valid, xc, -np.inf).max(axis=2))
    return lo, hi


def _lit_suns(n: np.ndarray, needed: np.ndarray | None) -> tuple[np.ndarray, np.ndarray]:
    """Every cell of the sun grid as a direction (cells, 3), and the cells to compute: the sun in front of the
    plane of normal `n` (behind it there is no direct light to lose) and asked by `needed`, flat."""
    ee, aa = np.meshgrid(ELEVATIONS, AZIMUTHS, indexing="ij")
    suns_all = sun_vectors(aa.ravel(), ee.ravel())
    lit = suns_all @ n > 1e-6
    if needed is not None:
        lit &= needed.ravel()
    return suns_all, lit


def shading(modules: list, solids: list[Solid], tilt: float, azimuth: float,
            needed: np.ndarray | None = None, layout: tuple[int, int] = (3, 1), cell_count: int = 0, *, detail=QUIET) -> Shading:
    """The near shading of an array: `modules` are its placed modules (layout.PlacedModule), all with
    `tilt` and `azimuth`; `solids` what can shade them; `needed` the cells of the grid to compute
    (needed_cells), all of them when not given; `layout` the blocks of a module (block_boxes).

    Project the finite faces and solids onto each distinct receiver plane. Measure their union on the
    actual module rectangles, bypass blocks and cell cohorts. The panel-only reference attributes the
    incremental obstacle loss without multiplying the two masks."""
    import shapely
    table = np.zeros((len(ELEVATIONS), len(AZIMUTHS)))
    names = sorted({s.name for s in solids if s.name})
    if not modules or not solids:
        return Shading(table, 1.0, names)
    n = plane_axes(tilt, azimuth)[0]
    suns_all, lit = _lit_suns(n, needed)
    suns = suns_all[lit]
    areas = np.zeros(len(modules))
    panel_tables = None
    only_panels = all(s.panel for s in solids)
    per_module = np.zeros((len(modules), len(suns)), dtype=np.float32)
    touched = np.zeros((len(modules), len(suns)), dtype=np.float32)
    nb = layout[0] * layout[1]
    block_fraction = np.zeros((len(modules), nb, len(suns_all)), dtype=np.uint16)
    lit_indices = np.flatnonzero(lit)
    histograms = {}
    cells_per_block = cell_count // nb if cell_count and cell_count % nb == 0 else 0
    inset = np.array([1e-3, 1e-3, -1e-3, -1e-3])
    planes = module_planes(modules, tilt, azimuth)
    for i, plane in enumerate(planes, 1):
        plane_detail = detail.within(_("Plane {n} of {total}").format(n=i, total=len(planes)))
        mods_index, rects_a = plane.index, plane.rects
        mods = shapely.box(*rects_a.T)
        mods_area = shapely.area(mods)
        areas[mods_index] = mods_area
        tree = shapely.STRtree(mods)
        area_blocks = _block_rects(rects_a, layout)
        blocks = area_blocks + inset
        union = cast(solids, tilt, azimuth, plane.d, plane.bounds, needed, spin=plane.spin, detail=plane_detail)
        if union.panels is not None:
            if panel_tables is None:
                panel_tables = np.zeros((len(modules), len(ELEVATIONS), len(AZIMUTHS)), dtype=np.float32)
            panel_label = _("Shadows from neighbouring panels on modules")
            plane_detail.report(panel_label, 0, len(rects_a))
            for start, tables in shares(union.panels, rects_a):
                end = start + len(tables)
                panel_tables[mods_index[start:end]] = tables
                plane_detail.report(panel_label, end, len(rects_a))
        cells, shadow = union.cells, union.shadow
        if not len(cells):
            continue
        ci, mi = tree.query(shadow, predicate="intersects")
        if len(ci):
            pair = ci
            if union.geos:
                # Clip the union to each receiver once. Measurements of its cells do not need the
                # contours of all the neighbouring rows. Bound the number of GEOS objects in each call.
                cut = np.empty(len(ci), dtype=object)
                for start in plane_detail.counted(_("Clipping shadows to modules (batches)"), range(0, len(ci), 1024)):
                    batch = slice(start,start+1024)
                    # clip_by_rect can return the complementary area on a boundary-coincident hole.
                    cut[batch] = shapely.intersection(shadow[ci[batch]],mods[mi[batch]])
                rings, pair = _Rings(cut), np.arange(len(ci))
            else:
                rings = union.rings()
            share = rings.areas_in(pair, rects_a[mi]) / mods_area[mi]
            per_module[mods_index[mi], cells[ci]] = np.clip(share, 0.0, 1.0)
            # Real union area per bypass block, not only whether an obstacle touches it. Quantized to
            # 1/65535 to keep the annual geometric cache bounded without a material irradiance error.
            for b in plane_detail.counted(_("Measuring cell shadows (bypass blocks)"), range(nb)):
                block_area = rings.areas_in(pair, area_blocks[mi, b]) / (mods_area[mi] / nb)
                block_fraction[mods_index[mi], b, lit_indices[cells[ci]]] = np.rint(
                    np.clip(block_area, 0, 1) * 65535).astype(np.uint16)
                if cells_per_block:
                    # the cells one by one only where the shadow covers part of the block: a block it covers
                    # whole has every cell whole, one it leaves clear has every cell clear (R435: on the
                    # large plant of the trial the cells were four fifths of the shadows' time)
                    fractions = np.where(block_area[:, None] >= 1 - 1e-9, 1.0, 0.0).repeat(cells_per_block, axis=1)
                    partial = np.flatnonzero((block_area > 1e-9) & (block_area < 1 - 1e-9))
                    if len(partial):
                        # the grid of the cells on every pair's block, as before, then the partial ones: cell_boxes
                        # reads the grid off the first block it is given, and that must stay the first pair's
                        cell_rects = cell_boxes(area_blocks[mi, b], cells_per_block)[partial]
                        cell_area = (mods_area[mi[partial]] / nb / cells_per_block)[:, None]
                        cut = rings.areas_in(np.repeat(pair[partial], cells_per_block), cell_rects.reshape(-1, 4))
                        fractions[partial] = np.clip(cut.reshape(-1, cells_per_block) / cell_area, 0, 1)
                    hist = cell_histogram(fractions, CELL_LEVELS)
                    for local in np.unique(mi):
                        selected = mi == local
                        key = int(mods_index[local])
                        if key not in histograms:
                            histograms[key] = np.zeros((nb, CELL_LEVELS - 1, len(suns_all)), dtype=np.uint16)
                        histograms[key][b][:, lit_indices[cells[ci[selected]]]] = np.rint(
                            hist[selected, 1:].T * 65535).astype(np.uint16)
            for block in range(nb):
                touched[mods_index[mi], cells[ci]] += rings.areas_in(pair, blocks[mi, block]) > 1e-10
    table = np.zeros(len(suns_all))
    table[lit] = np.average(per_module, axis=0, weights=areas)
    table = table.reshape(len(ELEVATIONS), len(AZIMUTHS))
    each = np.zeros((len(modules), len(suns_all)), dtype=np.float32)
    each[:, lit] = per_module
    hit = np.zeros((len(modules), len(suns_all)), dtype=np.float32)
    hit[:, lit] = touched
    shape = (len(modules), len(ELEVATIONS), len(AZIMUTHS))
    each = each.reshape(shape)
    module_sky = np.array([diffuse_factor(t, tilt, azimuth, coarse=needed is not None) for t in each])
    return Shading(table, diffuse_factor(table, tilt, azimuth, coarse=needed is not None), names,
                   [pm.key for pm in modules], each, hit.reshape(shape), nb,
                   block_fraction.reshape(len(modules), nb, len(ELEVATIONS), len(AZIMUTHS)), histograms,
                   bool(cells_per_block), each if only_panels else panel_tables, module_sky)


# The light way (study 45, chapter 10): only the shaded share of rectangles on a plane (the tiles of a map, or
# modules), with the same hulls, the same unions and the same cutting as shading(), without its runs, blocks and
# touched blocks. The shadows of a plane are cast once and kept only where they reach; the rectangles are read in
# groups of constant memory. On a surface of a large model shading() held a geometry for every (solid, sun) pair
# and a table (pairs x solids) for the blocks: 4,5 GB for 773 tiles of 1 m, against 263 MB this way.

SHARE_CHUNK = 200               # rectangles read together: 200 x 1.584 cells x 4 bytes, and their pairs
# The shadows' mean vertices above which a plane's rectangles are cut with GEOS (shapely.intersection) rather than
# with _Rings.areas_in, whose numpy terms grow with the vertices of every ring. Study 45 [V]: on a surface of a
# large imported model the unions have 567 vertices on average (880 at most) and GEOS cut the same pairs in 8,1 s
# against 19,9 s; on the simple shadows of a parapet and a few roof plants (Rho) GEOS was level or slower. The
# shares differ by about 4e-13 between the two, so the modules' own shading() always cuts with _Rings.
GEOS_VERTICES = 100


@dataclass
class ModulePlane:
    """The modules of an array on one plane, as shading() groups them: the plane's true distance, the modules' indices, their rectangles on the plane's axes and the box the shadows must reach."""
    d: float
    index: np.ndarray
    rects: np.ndarray               # (modules, 4): umin, vmin, umax, vmax
    bounds: tuple
    spin: float = 0.0


def module_planes(modules: list, tilt: float, azimuth: float) -> list[ModulePlane]:
    """The planes of an array's placed modules with their rectangles, as shading() reads them: to cast their
    shadows (cast) and read the modules' shares (shares) the light way."""
    n, e1, e2 = plane_axes(tilt, azimuth)
    if not modules:
        return []
    corners = modules_corners(modules)
    distances = corners.mean(axis=1) @ n
    groups = {}
    for i, pm in enumerate(modules):
        groups.setdefault((round(float(distances[i]), 7), getattr(pm, "spin", 0.0)), []).append(i)
    out = []
    for (_distance, spin), group in groups.items():
        idx = np.array(group)
        uv = corners[idx] @ _axes(e1, e2, spin).T
        rects = np.concatenate([uv.min(axis=1), uv.max(axis=1)], axis=1)
        bounds = (*rects[:, :2].min(axis=0), *rects[:, 2:].max(axis=0))
        out.append(ModulePlane(float(distances[idx].mean()), idx, rects, bounds, spin))
    return out


def _axes(e1, e2, spin):
    angle = math.radians(spin)
    c, s = math.cos(angle), math.sin(angle)
    return np.stack([c * e1 + s * e2, -s * e1 + c * e2])


@dataclass
class Cast:
    """The shadows on one plane, cast once (cast): for the cells of the sun grid computed (`lit`, flat over
    ELEVATIONS x AZIMUTHS), those a shadow reaches (`cells`, indices among the lit ones) and that shadow, one
    geometry each on the plane's axes (`shadow`). `geos`: cut with GEOS, from the shadows' vertices."""
    tilt: float
    azimuth: float
    d: float
    lit: np.ndarray
    cells: np.ndarray
    shadow: np.ndarray
    solids: int = 0                 # the solids given, and those whose shadow reaches the plane's box
    used: int = 0
    vertices: float = 0.0           # mean vertices of the shadows
    geos: bool = False
    panels: Cast | None = field(default=None, repr=False)
    only_panels: bool = False
    other: Cast | None = field(default=None,repr=False)
    extra: Cast | None = field(default=None,repr=False)
    _rings: object = field(default=None, repr=False)

    _parts: object = field(default=None, repr=False)

    def rings(self) -> _Rings:
        if self._rings is None:
            self._rings = _Rings(self.shadow)
        return self._rings


def cast(solids: list[Solid], tilt: float, azimuth: float, d: float, bounds, needed: np.ndarray | None = None,
         *, spin: float = 0.0, detail=QUIET) -> Cast:
    """Union of all shadows; retain the module-only reference when there are two sources of loss."""
    import shapely
    panels = [s for s in solids if s.panel]
    others = [s for s in solids if not s.panel]
    common = tilt, azimuth, d, bounds, needed, spin
    if not panels or not others:
        out = _cast(solids, *common, detail=detail)
        out.only_panels = bool(panels)
        return out
    baseline = _cast(panels, *common, detail=detail)
    scene = _cast(others, *common, detail=detail)
    cells = np.union1d(baseline.cells, scene.cells)
    combined = np.empty(len(cells), dtype=object)
    combined[np.searchsorted(cells, baseline.cells)] = baseline.shadow
    combined[np.searchsorted(cells, scene.cells)] = scene.shadow
    both, a, b = np.intersect1d(baseline.cells, scene.cells, return_indices=True)
    combined[np.searchsorted(cells, both)] = shapely.union(baseline.shadow[a], scene.shadow[b])
    vertices = float(np.mean(shapely.get_num_coordinates(combined))) if len(cells) else 0.0
    return Cast(tilt, azimuth, d, scene.lit, cells, combined, len(solids), baseline.used + scene.used,
                vertices, vertices > GEOS_VERTICES, panels=baseline, other=scene)


def obstacle_increment(total):
    """The additional obstacle shadow after the panels. The two disjoint areas add to the union."""
    import shapely
    if total.extra is None:
        panel,other=total.panels,total.other
        _,p,o=np.intersect1d(panel.cells,other.cells,return_indices=True)
        geom=other.shadow.copy()
        geom[o]=shapely.difference(geom[o],panel.shadow[p])
        present=~shapely.is_empty(geom)
        geom=geom[present]
        vertices=float(shapely.get_num_coordinates(geom).mean()) if len(geom) else 0
        total.extra=Cast(total.tilt,total.azimuth,total.d,total.lit,other.cells[present],geom,
                         vertices=vertices,geos=vertices>GEOS_VERTICES)
    return total.extra


def _cast_bytes(cast):
    size = int(len(cast.shadow) * (256 + 80 * cast.vertices)) + cast.lit.nbytes
    return size + sum(_cast_bytes(c) for c in (cast.panels,cast.other,cast.extra) if c is not None)


_MAP_CASTS = resources.cache("shading",_cast_bytes)


def module_cast(scene_key, solids, tilt, azimuth, plane, needed):
    key = resources.fingerprint(scene_key, tilt, azimuth, plane.d, plane.bounds, plane.spin, needed)
    found = _MAP_CASTS.get(key)
    if found is None:
        start = time.perf_counter()
        found = cast(solids, tilt, azimuth, plane.d, plane.bounds, needed, spin=plane.spin)
        _MAP_CASTS.put(key, found, cost=time.perf_counter() - start)
    return found


def _cast(solids, tilt, azimuth, d, bounds, needed, spin, *, detail=QUIET):
    """The shadows of `solids` on the plane of `tilt` and `azimuth` (as plane_axes takes them) at the actual distance `d` (n.x) for every cell of the grid computed (needed_cells; all when None),
    within the box `bounds` (umin, vmin, umax, vmax on the plane's axes): as shading() makes them, one hull per solid
    and cell, the union of the hulls in the solids' order where several reach. Only the hulls that reach are kept."""
    import shapely
    n, e1, e2 = plane_axes(tilt, azimuth)
    axes = _axes(e1, e2, spin)
    suns_all, lit = _lit_suns(n, needed)
    suns = suns_all[lit]
    reach = shapely.box(*bounds) if bounds is not None else None
    count = np.zeros(len(suns), dtype=int)
    first = np.empty(len(suns), dtype=object)
    more: dict[int, list] = {}
    used = 0
    for s in detail.counted(_("Projecting shadows of solids"), solids):
        h = _hulls(s, n, d, axes, suns)
        if h is None:
            continue
        hit = np.flatnonzero(shapely.intersects(h, reach)) if reach is not None else np.arange(len(h))
        if not len(hit):
            continue
        used += 1
        for c in hit:
            if count[c] == 0:
                first[c] = h[c]
            else:
                more.setdefault(int(c), [first[c]]).append(h[c])
            count[c] += 1
    cells = np.flatnonzero(count > 0)
    shadow = first[cells]
    for i, c in enumerate(detail.counted(_("Combining shadows at sun positions"), cells)):
        if count[c] > 1:
            parts=np.asarray(more[int(c)],dtype=object)
            combine=shapely.union_all
            if len(parts)>=16 and shapely.geos_version>=(3,12,0):
                combine=getattr(shapely,"disjoint_subset_union_all",combine)
            shadow[i]=combine(parts)
    vertices = float(np.mean(shapely.get_num_coordinates(shadow))) if len(shadow) else 0.0
    return Cast(float(tilt), float(azimuth), d, lit, cells, shadow, len(solids), used, vertices,
                vertices > GEOS_VERTICES)


def _part_shares(shadows, rects, chunk):
    """Cut only the components that reach each tile. A roof-wide union can contain hundreds of disjoint panels."""
    import shapely

    if shadows._parts is None:
        parts,owner = _polygon_parts(shadows.shadow)
        shapely.prepare(parts)
        shadows._parts = (parts, owner, shapely.STRtree(parts), _Rings(parts), shapely.get_num_coordinates(parts))
    parts, owner, tree, rings, vertices = shadows._parts
    cells = np.flatnonzero(shadows.lit)[shadows.cells]
    grid = len(ELEVATIONS) * len(AZIMUTHS)
    for start in range(0, len(rects), chunk):
        resources.checkpoint()
        r = rects[start : start + chunk]
        tables = np.zeros((len(r), grid))
        boxes = shapely.box(*r.T)
        mi, ci = tree.query(boxes, predicate="intersects")
        if len(ci):
            area = shapely.area(boxes)
            whole = shapely.contains_properly(parts[ci], boxes[mi])
            np.add.at(tables, (mi[whole], cells[owner[ci[whole]]]), 1.0)
            mi, ci = mi[~whole], ci[~whole]
            small = vertices[ci] <= GEOS_VERTICES
            if small.any():
                hit = rings.areas_in(ci[small], r[mi[small]]) / area[mi[small]]
                np.add.at(tables, (mi[small], cells[owner[ci[small]]]), hit)
            large_q, large_c = mi[~small], ci[~small]
            for j in np.unique(large_q):
                ids = large_c[large_q == j]
                hit = shapely.area(shapely.intersection(parts[ids], boxes[j])) / area[j]
                np.add.at(tables[j], cells[owner[ids]], hit)
        yield start,np.clip(tables,0,1).astype(np.float32).reshape(len(r),len(ELEVATIONS),len(AZIMUTHS))


def shares(shadows: Cast, rects: np.ndarray, chunk: int = SHARE_CHUNK, geos: bool | None = None):
    """The shaded share of each rectangle (umin, vmin, umax, vmax on the plane's axes) for every cell of the grid,
    `chunk` rectangles at a time: yields (first rectangle, float32 tables of (rectangles, ELEVATIONS, AZIMUTHS)),
    the same numbers as Shading.modules for modules. A rectangle wholly inside a shadow is shaded whole without
    cutting; the others are cut as shading() cuts them, or with GEOS (`geos`, by default the cast's choice)."""
    import shapely
    rects = np.asarray(rects, dtype=float).reshape(-1, 4)
    use_geos = shadows.geos if geos is None else geos
    if use_geos and shadows.geos:
        yield from _part_shares(shadows,rects,chunk)
        return
    lit_index = np.flatnonzero(shadows.lit)
    grid = len(ELEVATIONS) * len(AZIMUTHS)
    rings = shadows.rings() if len(shadows.shadow) and not use_geos else None
    if len(shadows.shadow):
        shapely.prepare(shadows.shadow)
    for start in range(0, len(rects), chunk):
        resources.checkpoint()          # a stop asked: between two groups
        r = rects[start:start + chunk]
        tables = np.zeros((len(r), grid), dtype=np.float32)
        if len(shadows.shadow):
            boxes = shapely.box(r[:, 0], r[:, 1], r[:, 2], r[:, 3])
            area = shapely.area(boxes)
            ci, mi = shapely.STRtree(boxes).query(shadows.shadow, predicate="intersects")
            if len(ci):
                whole = shapely.contains_properly(shadows.shadow[ci], boxes[mi])
                tables[mi[whole], lit_index[shadows.cells[ci[whole]]]] = 1.0
                ci, mi = ci[~whole], mi[~whole]
            if len(ci):
                if use_geos:
                    cut = shapely.area(shapely.intersection(shadows.shadow[ci], boxes[mi]))
                else:
                    cut = rings.areas_in(ci, r[mi])
                tables[mi, lit_index[shadows.cells[ci]]] = np.clip(cut / area[mi], 0.0, 1.0)
        yield start, tables.reshape(len(r), len(ELEVATIONS), len(AZIMUTHS))


def _cache_bytes(sh):
    return (sum(a.nbytes for a in (sh.table, sh.modules, sh.blocks, sh.block_fractions,
                                   sh.panels if sh.panels is not sh.modules else None, sh.module_sky) if a is not None)
            + sum(a.nbytes for a in sh.cell_histograms.values()))


# the shadings kept, within the memory the machine can give (R435): the limit follows resources.Budget, and a
# shading that took a minute outlives the quick ones used after it (resources.Cache)
_CACHE = resources.cache("shading", _cache_bytes)


def _panels_reaching(modules, solids, tilt, azimuth):
    """Conservative bounds for every beam and diffuse direction sampled by the shadow table."""
    planes = module_planes(modules, tilt, azimuth)
    if not planes:
        return []
    normal, east, north = plane_axes(tilt, azimuth)
    corners = []
    for plane in planes:
        axes = _axes(east, north, plane.spin)
        u0, v0, u1, v1 = plane.bounds
        corners.extend(np.array([[u0, v0], [u0, v1], [u1, v0], [u1, v1]]) @ axes + plane.d * normal)
    return shadow_candidates(solids, corners, normal, min(plane.d for plane in planes), panels_only=True)


def shadow_candidates(solids, points, normal, plane_d, *, panels_only=False):
    """Keep every solid that can meet an upward grid ray from this receiver envelope."""
    lower = np.min(points, axis=0) - 1e-6
    upper = np.max(points, axis=0) + 1e-6
    slope = math.tan(math.radians(ELEVATIONS[0]))
    relevant = []
    for solid in solids:
        if solid.panel or not panels_only:
            pts = solid.corners
            if (pts @ normal).max() < plane_d - 1e-6:
                continue
            delta = np.maximum(lower[:2] - pts[:, :2].max(axis=0), pts[:, :2].min(axis=0) - upper[:2])
            distance = np.linalg.norm(np.maximum(delta, 0))
            if pts[:, 2].max() - lower[2] < distance * slope:
                continue
        relevant.append(solid)
    return relevant


def cached_shading(modules: list, solids: list[Solid], tilt: float, azimuth: float,
                   needed: np.ndarray | None = None, layout: tuple[int, int] = (3, 1), cell_count: int = 0, *, detail=QUIET) -> Shading:
    """shading(), kept for the same scene: a change of the money or of the losses does not cast the
    shadows again."""
    h = hashlib.sha1(np.array([tilt, azimuth, *layout, cell_count], dtype=float).tobytes())
    for pm in modules:
        h.update(str((pm.key, getattr(pm, "spin", 0.0))).encode())
        h.update(np.array([*np.ravel(pm.corners), *pm.centre, pm.z, pm.tilt, pm.azimuth], dtype=float).tobytes())
    # Keep the original result's source labels and panel-only/mixed representation, including an empty scene.
    h.update(resources.fingerprint(bool(solids), any(s.panel for s in solids), sorted({s.name for s in solids if s.name})))
    for sol in _panels_reaching(modules, solids, tilt, azimuth):
        h.update(sol.corners.tobytes())
        h.update(sol.name.encode())
        h.update(bytes([sol.panel]))
    if needed is not None:
        h.update(needed.tobytes())
    key = h.hexdigest()
    found = _CACHE.get(key)
    if found is not None:
        return found
    start = time.perf_counter()
    out = shading(modules, solids, tilt, azimuth, needed, layout, cell_count, detail=detail)
    _CACHE.put(key, out, cost=time.perf_counter() - start)
    return out


def block_shares(sh: Shading, modules, azimuth, elevation) -> np.ndarray:
    """Block shaded fractions, module x hour x block, read only for the requested time chunk."""
    if sh.block_fractions is None:
        raise ValueError('per-block shading areas are unavailable')
    table = sh.block_fractions.reshape(-1, len(ELEVATIONS), len(AZIMUTHS))
    rows = (np.asarray(modules)[:, None] * sh.per_module + np.arange(sh.per_module)).ravel()
    values = _read(table, rows, _weights(_corners(azimuth, elevation))) / 65535.0
    return np.clip(values.reshape(len(modules), sh.per_module, -1).transpose(0, 2, 1), 0, 1)


def cell_boxes(rects, count):
    """Infer a rectangular grid of equal cells within each block; manufacturer wiring is not known."""
    rects = np.asarray(rects)
    aspect = (rects[0, 2] - rects[0, 0]) / (rects[0, 3] - rects[0, 1])
    cols = min((k for k in range(1, count + 1) if count % k == 0), key=lambda k: abs(np.log(k * k / count / aspect)))
    rows = count // cols
    x, y = np.meshgrid(np.arange(cols), np.arange(rows))
    dx = (rects[:, 2] - rects[:, 0])[:, None] / cols
    dy = (rects[:, 3] - rects[:, 1])[:, None] / rows
    x0, y0 = rects[:, :1] + dx * x.ravel(), rects[:, 1:2] + dy * y.ravel()
    return np.stack([x0, y0, x0 + dx, y0 + dy], axis=-1)


def cell_histogram(fractions, levels=CELL_LEVELS):
    """Series-cell fractions at evenly spaced shadow levels; linear weights preserve shaded area."""
    f = np.clip(np.asarray(fractions), 0, 1)
    position = f * (levels - 1)
    low = np.floor(position).astype(int)
    high = np.minimum(low + 1, levels - 1)
    mix = position - low
    out = np.zeros((len(f), levels))
    row = np.broadcast_to(np.arange(len(f))[:, None], f.shape)
    np.add.at(out, (row, low), (1 - mix) / f.shape[1])
    np.add.at(out, (row, high), mix / f.shape[1])
    return out


def cell_cohorts(sh: Shading, module_index: int, azimuth, elevation):
    """Hour x bypass block x irradiance cohort; clear modules share the zero-shadow cohort."""
    hours = len(np.atleast_1d(azimuth))
    out = np.zeros((hours, sh.per_module, CELL_LEVELS))
    data = sh.cell_histograms.get(module_index)
    if data is not None:
        i0, i1, j0, j1, ti, tj, up = _corners(azimuth, elevation)
        c00, c01, c10, c11 = corner_cells(i0, i1, j0, j1)
        values = ((1 - ti) * ((1 - tj) * data[..., c00] + tj * data[..., c01])
                  + ti * ((1 - tj) * data[..., c10] + tj * data[..., c11])) * up / 65535
        out[..., 1:] = values.transpose(2, 0, 1)
    elif not sh.cell_resolved and sh.block_fractions is not None:
        # No usable cell count: preserve the block's mean shading instead of silently treating it as clear.
        fraction = block_shares(sh, [module_index], azimuth, elevation)[0]
        return cell_histogram(fraction.reshape(-1, 1)).reshape(hours, sh.per_module, CELL_LEVELS)
    out[..., 0] = np.maximum(0, 1 - out[..., 1:].sum(axis=2))
    return out / out.sum(axis=2, keepdims=True)


def at(table: np.ndarray, azimuth, elevation) -> np.ndarray:
    """The shaded share for the sun positions given (bilinear on the grid, round the circle)."""
    az = np.mod(np.asarray(azimuth, dtype=float), 360.0)
    el = np.asarray(elevation, dtype=float)
    fj = az / AZ_STEP
    j0 = np.floor(fj).astype(int) % len(AZIMUTHS)
    j1 = (j0 + 1) % len(AZIMUTHS)
    tj = fj - np.floor(fj)
    fi = np.clip((el - ELEVATIONS[0]) / EL_STEP, 0.0, len(ELEVATIONS) - 1.0)
    i0 = np.floor(fi).astype(int)
    i1 = np.minimum(i0 + 1, len(ELEVATIONS) - 1)
    ti = fi - i0
    v = (1 - ti) * ((1 - tj) * table[i0, j0] + tj * table[i0, j1]) + ti * ((1 - tj) * table[i1, j0] + tj * table[i1, j1])
    return np.where(el > 0, v, 0.0)




def _corners(azimuth, elevation):
    """The four cells of the grid around each sun position, and the weights, as at() reads them."""
    az = np.mod(np.asarray(azimuth, dtype=float), 360.0)
    el = np.asarray(elevation, dtype=float)
    fj = az / AZ_STEP
    j0 = np.floor(fj).astype(int) % len(AZIMUTHS)
    j1 = (j0 + 1) % len(AZIMUTHS)
    tj = fj - np.floor(fj)
    fi = np.clip((el - ELEVATIONS[0]) / EL_STEP, 0.0, len(ELEVATIONS) - 1.0)
    i0 = np.floor(fi).astype(int)
    i1 = np.minimum(i0 + 1, len(ELEVATIONS) - 1)
    return i0, i1, j0, j1, fi - i0, tj, el > 0


READ_CHUNK = 256                # modules whose tables are read at the hours together: 256 x 8,760 x 8 bytes


def electrical(sh: Shading, strings: list[list[str]], azimuth, elevation) -> np.ndarray:
    """For each hour, the share of the array's direct light the strings lose beyond the linear shade:
    Martinez-Moreno's (1 - F_ES) = (1 - F_GS) (1 - N_SB / (N_TB + 1)) for each string, F_GS its shaded share,
    N_SB the blocks of its modules the shadow touches, N_TB all its blocks. Modules in no string add
    nothing. The strings' modules are read from the tables a few hundred at a time and summed per string."""
    hours = len(np.atleast_1d(azimuth))
    if sh.modules is None or sh.blocks is None or not strings:
        return np.zeros(hours)
    index = {k: i for i, k in enumerate(sh.keys)}
    groups = [g for g in ([index[k] for k in keys if k in index] for keys in strings) if g]
    weights = _weights(_corners(azimuth, elevation))
    extra = np.zeros(hours)
    chunk: list[list[int]] = []
    for g in groups:
        chunk.append(g)
        if sum(len(x) for x in chunk) >= READ_CHUNK or g is groups[-1]:
            lens = np.array([len(x) for x in chunk])
            starts = np.concatenate([[0], np.cumsum(lens)[:-1]])
            rows = np.concatenate(chunk)
            f = np.clip(_read(sh.modules, rows, weights), 0.0, 1.0)
            f_mean = np.add.reduceat(f, starts, axis=0) / lens[:, None]
            shaded_blocks = np.add.reduceat(_read(sh.blocks, rows, weights), starts, axis=0)
            total_blocks = sh.per_module * lens
            extra += (lens[:, None] * (1.0 - f_mean) * shaded_blocks / (total_blocks[:, None] + 1.0)).sum(axis=0)
            chunk = []
    return extra / len(sh.keys)


def rows_electrical(shaded, stack: int = 1, upright: bool = True, layout: tuple[int, int] = (3, 1)) -> np.ndarray:
    """The electrical effect of the shade of a row on the next, as a share of the shaded rows' direct light
    beyond the linear loss, for strings running along the rows (their modules all alike). The row in front
    shades a table from below over the share `shaded` of its height: the lowest module of a stack first.
    An upright module touched has all its strips touched (in a module of half cells, the lower half first);
    one lying down has its strips touched from the lowest. Martinez-Moreno's (1 - F_ES) = (1 - F_GS)
    (1 - N_SB / N_TB), the +1 of a long string left out."""
    f = np.clip(np.asarray(shaded, dtype=float), 0.0, 1.0)
    strips, pieces = layout
    out = np.zeros_like(f)
    for k in range(max(1, stack)):
        fk = np.clip(f * stack - k, 0.0, 1.0)
        if upright:
            touched = strips * np.ceil(pieces * fk - 1e-9).clip(0, pieces)
        else:
            touched = pieces * np.ceil(strips * fk - 1e-9).clip(0, strips)
        out += (1.0 - fk) * touched / (strips * pieces)
    return out / max(1, stack)


def corner_cells(i0, i1, j0, j1):
    """Flat angular cells read by a bilinear sample, including the azimuth wrap."""
    width = len(AZIMUTHS)
    return i0 * width + j0, i0 * width + j1, i1 * width + j0, i1 * width + j1


def _weights(corners):
    """The bilinear reading of at() as a sparse matrix (cells of the grid x hours): four weights an hour,
    none for the hours with the sun below the horizon."""
    from scipy.sparse import csc_matrix
    i0, i1, j0, j1, ti, tj, up = corners
    w = len(AZIMUTHS)
    hours = len(np.atleast_1d(i0))
    cells = np.stack(corner_cells(i0, i1, j0, j1)).ravel()
    weights = np.stack([(1 - ti) * (1 - tj), (1 - ti) * tj, ti * (1 - tj), ti * tj]) * up[None, :]
    hour = np.tile(np.arange(hours), 4)
    return csc_matrix((weights.ravel(), (cells, hour)), shape=(len(ELEVATIONS) * w, hours))


def _read(table: np.ndarray, rows, corners) -> np.ndarray:
    """The values of some modules' tables at the sun positions of `corners` (_corners or _weights):
    (modules, hours), each module's grid as a row of cells times the weights of the hours."""
    weights = corners if not isinstance(corners, tuple) else _weights(corners)
    return np.asarray(table.reshape(len(table), -1)[rows] @ weights)


def diffuse_factor(table: np.ndarray, tilt: float, azimuth: float, coarse: bool = False) -> float:
    """The share of the isotropic sky the modules still see past the obstacles: the shaded share of each
    direction of the dome, weighted by cos(theta) on the plane and by the solid angle, as for the horizon.
    `coarse`: only every other cell, the ones needed_cells always asks for."""
    n, _e1, _e2 = plane_axes(tilt, azimuth)
    ee, aa = np.meshgrid(ELEVATIONS, AZIMUTHS, indexing="ij")
    if coarse:
        ee, aa, table = ee[::2, ::2], aa[::2, ::2], table[::2, ::2]
    s = sun_vectors(aa, ee)
    w = np.clip(s @ n, 0.0, None) * np.cos(np.radians(ee))
    total = float(w.sum())
    return float(1.0 - (w * table).sum() / total) if total > 0 else 1.0


def plan_shadow(solids: list[Solid], azimuth: float, elevation: float, z: float):
    """The shadow of the solids on the horizontal plane at height z, for the plan (one geometry, or None)."""
    import shapely
    if elevation <= 0 or not solids:
        return None
    sun = sun_vectors([azimuth], [elevation])
    flat = (np.array([0.0, 0.0, 1.0]), np.array([1.0, 0.0, 0.0]), np.array([0.0, 1.0, 0.0]))
    hulls = [h[0] for s in solids if (h := _hulls(s, flat[0], z, np.stack(flat[1:]), sun)) is not None]
    return shapely.union_all(np.array(hulls, dtype=object)) if hulls else None
