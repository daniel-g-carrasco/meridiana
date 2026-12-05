"""R745: the sun's shadow of an east-west field on the ground, drawn by the 3D view, is the geometric one.

Daniel (22/11/2026): «c'e' qualcosa che non va con le ombre in est-ovest dei pannelli. Sembrano troppo piccole». The
shadow under the low east-west rows was a soft, banded spot, smaller than the sun and the modules make it. A depth
bias of a metre (Qt Quick 3D's shadowBias is in scene units, metres here) let the lawn within a metre of a module
along the sun's ray count as lit: the shadow of a module 0.3-1 m off the ground went missing near its foot.

A synthetic field on the ground (east-west, 10 degrees) is drawn from straight above as the window draws it
(Viewport.qml with SceneBackend, a QQuickRenderControl into a texture, as test_ifc_ombra_r603) with the shadows on and
off, at a few suns; the lawn darker with the shadows on is the drawn shadow, the modules' corners carried along the
sun's ray to the ground (core/energy/nearshade, the energy's own geometry) the geometric one, both outside the
modules' plan. `python -m quick.vista3d.test_ombre_est_ovest_r745 --render FOLDER` writes the pictures and the
measures (measures.json)."""
from pathlib import Path
import json
import math
import os
import subprocess
import sys
import tempfile
import unittest

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
SIZE = 800
SPAN = 20.0                     # metres of lawn across the picture
NO_RHI = 3
# 21 June morning (east), noon, evening (west); 21 December noon (low, south)
SUNS = (('giugno-08', 2026, 6, 21, 8.0), ('giugno-13', 2026, 6, 21, 13.0), ('giugno-18', 2026, 6, 21, 18.0),
        ('dicembre-12', 2026, 12, 21, 12.0))
THICKNESS = .035                # m, the modules' slab in the view (mesh.module_table)
HALF = .5                       # in the shadow: darker with the shadows on by half the full shadow's darkening or more


def field_project():
    from meridiana.core.model import model
    from meridiana.app import jobs
    from _fixtures import RHO
    p = model.Project(name='Est-ovest sintetico')
    p.site = model.Site(**RHO)
    p.subfields.append(model.SubField(id='s1', name='EO', ring=[[0, 0], [12, 0], [12, 9], [0, 9]], filled=True,
                                      params={'mounting': 'east_west', 'tilt': 10.0}))
    results, keys, _ = jobs.layout_of(p, {})
    return p, results, keys


def geometric(modules, sun: dict):
    """The shadow on the ground (z = 0) of the modules' quads along the sun's ray, and the modules' plan."""
    from shapely import Polygon, unary_union
    from meridiana.core.energy import nearshade
    corners = nearshade.modules_corners(modules)
    s = nearshade.sun_vectors([sun['bearing']], [sun['elevation']])[0]
    shade = []
    for m, quad in zip(modules, corners, strict=True):
        # the slab the view draws (core/geometry/mesh.module_table, "#Cube" THICKNESS thick about the module's plane)
        normal = nearshade.plane_axes(m.tilt, m.azimuth)[0]
        quad = np.r_[quad + normal * THICKNESS / 2, quad - normal * THICKNESS / 2]
        t = quad[:, 2] / s[2]
        shade.append(Polygon(np.c_[quad[:, 0] - t * s[0], quad[:, 1] - t * s[1]]).convex_hull)
    plan = unary_union([Polygon(np.asarray(m.corners, float)) for m in modules])
    return unary_union(shade), plan


def render(out: Path) -> int:
    os.environ.update({'QT_QPA_PLATFORM': 'offscreen', 'QT_QUICK_BACKEND': 'rhi', 'QSG_RENDER_LOOP': 'basic'})
    from PySide6.QtWidgets import QApplication
    from meridiana import i18n
    from meridiana.app.session import ProjectSession
    from quick.aiuti.scene_render import BARE_VIEWPORT, Offscreen, old_opengl
    from quick.vista3d._fidelity_support import data, settle
    app = QApplication.instance() or QApplication([])
    i18n.setup('it')
    project, results, keys = field_project()
    session = ProjectSession(project)
    session.layout_done(session.generation, results, keys)
    host = Offscreen(session, out / 'scene', BARE_VIEWPORT, (SIZE, SIZE))
    if host.rhi is None or old_opengl(host.rhi):
        return NO_RHI
    view, backend = host.view, host.backend
    view.setProperty('reducedMotion', True)
    settle(app, .3)
    fov = 30.0
    height = SPAN / 2 / math.tan(math.radians(fov / 2))
    above = {'position': [6.0, height, -4.5], 'rotation': [math.sqrt(.5), -math.sqrt(.5), 0, 0],
             'target': [6.0, 0.0, -4.5], 'fov': fov, 'ortho': False}
    view.setProperty('userMoved', True)
    view.setProperty('cameraState', dict(above, position=[6.5, height, -4.5]))
    settle(app, .3)
    view.setProperty('cameraState', above)
    settle(app, .5)

    def pixel(east, north):
        return data(view, f'projectPoint([{east}, 0, {-north}])')
    o, ex, ny = (np.asarray(pixel(*p)[:2], float) for p in ((0, 0), (1, 0), (0, 1)))
    affine = {'origin': o.tolist(), 'east': (ex - o).tolist(), 'north': (ny - o).tolist()}
    modules = results['s1'].modules
    from meridiana.core.energy import nearshade
    z = nearshade.modules_corners(modules)[..., 2]
    measures = {'affine': affine, 'suns': {}, 'modules': len(modules), 'warnings': host.warnings,
                'height_m': [round(float(z.min()), 3), round(float(z.max()), 3)]}
    for name, *when in SUNS:
        backend.setSun(*when)
        settle(app, .2)
        sun = dict(backend.property('sunData'))
        for shadows in (True, False):
            view.setProperty('shadows', shadows)
            settle(app, .2)
            for _ in range(3):
                image = host.grab()
            image.save(str(out / f'{name}-{"lit" if shadows else "unlit"}.png'))
        shade, plan = geometric(modules, sun)
        measures['suns'][name] = {'elevation': sun['elevation'], 'bearing': sun['bearing'],
                                  'geometric': shade.wkt, 'plan': plan.wkt}
    view.setProperty('shadows', True)
    (out / 'measures.json').write_text(json.dumps(measures), 'utf-8')
    host.close()
    return 0


def compare(out: Path, name: str, measures: dict) -> dict:
    """The drawn shadow against the geometric one, on the lawn outside the modules' plan: areas in m2, the mean gap
    of the outline (the two shapes' difference over the geometric outline's length) in cm."""
    from PySide6.QtGui import QImage
    from shapely import contains_xy, from_wkt
    from quick.vista3d._fidelity_support import pixels
    lit = pixels(QImage(str(out / f'{name}-lit.png'))).astype(float)[..., :3].mean(-1)
    unlit = pixels(QImage(str(out / f'{name}-unlit.png'))).astype(float)[..., :3].mean(-1)
    a = measures['affine']
    m = np.array([a['east'], a['north']]).T                     # pixel = origin + m @ (east, north)
    inv = np.linalg.inv(m)
    ys, xs = np.mgrid[0:lit.shape[0], 0:lit.shape[1]]
    world = (np.c_[xs.ravel() + .5, ys.ravel() + .5] - np.asarray(a['origin'])) @ inv.T
    px_area = abs(np.linalg.det(inv))
    sun = measures['suns'][name]
    shade, plan = from_wkt(sun['geometric']), from_wkt(sun['plan'])
    near_plan = plan.buffer(.05)         # the modules' antialiased rims (2 pixels) left out
    lawn = ~contains_xy(near_plan, world[:, 0], world[:, 1])
    want = contains_xy(shade, world[:, 0], world[:, 1]) & lawn
    darker = (unlit - lit).ravel()
    deep = contains_xy(shade.difference(near_plan).buffer(-.1), world[:, 0], world[:, 1])
    full = float(np.median(darker[deep])) if deep.any() else float(np.percentile(darker[lawn], 99.9))
    drawn = (darker > HALF * max(full, 8.0)) & lawn
    geo_area = float(want.sum() * px_area)
    drawn_area = float(drawn.sum() * px_area)
    xor = float((drawn ^ want).sum() * px_area)
    outline = shade.difference(near_plan).length or 1.0
    return {'elevation': round(sun['elevation'], 1), 'bearing': round(sun['bearing'], 1),
            'geometric_m2': round(geo_area, 3), 'drawn_m2': round(drawn_area, 3),
            'ratio': round(drawn_area / geo_area, 3) if geo_area else None,
            'outline_gap_cm': round(100 * xor / outline, 1), 'full_darkening': round(full, 1), 'pixel_cm': round(100 * math.sqrt(px_area), 2)}


class EastWestShadowTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.out = Path(cls.tmp.name)
        env = dict(os.environ, PYTHONPATH=os.pathsep.join(str(p) for p in (ROOT / 'src', ROOT / 'tests')),
                   QT_QPA_PLATFORM='offscreen', QT_QUICK_BACKEND='rhi', QSG_RENDER_LOOP='basic')
        done = subprocess.run([sys.executable, '-m', 'quick.vista3d.test_ombre_est_ovest_r745', '--render',
                               str(cls.out)], cwd=ROOT, env=env, capture_output=True, text=True, timeout=300)
        if done.returncode == NO_RHI:
            cls.tmp.cleanup()
            raise unittest.SkipTest('Qt Quick has no RHI here, or an OpenGL below 3.3: the 3D is not drawn off screen')
        if done.returncode != 0:
            cls.tmp.cleanup()
            raise AssertionError(f'the pictures were not made ({done.returncode}):\n{done.stderr[-3000:]}')
        cls.measures = json.loads((cls.out / 'measures.json').read_text('utf-8'))

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_the_drawn_shadow_is_the_geometric_one(self):
        self.assertEqual(self.measures['warnings'], [])
        for name in self.measures['suns']:
            with self.subTest(name):
                found = compare(self.out, name, self.measures)
                # before R745: 23, 0, 1 and 71 % of the geometric area, the outline 4-10 cm off
                self.assertGreater(found['geometric_m2'], .5, found)
                self.assertLess(found['outline_gap_cm'], 2.0, found)
                # the area: within 5 % where the shadow off the modules is wide; the high summer sun's is a strip a
                # few centimetres wide, where half a pixel of edge (1.25 cm) is already 8 %
                self.assertAlmostEqual(found['ratio'], 1.0, delta=.05 if found['geometric_m2'] > 2 else .1, msg=found)


if __name__ == '__main__':
    if len(sys.argv) == 3 and sys.argv[1] == '--render':
        folder = Path(sys.argv[2])
        folder.mkdir(parents=True, exist_ok=True)
        code = render(folder)
        if code == 0 and os.environ.get('R745_REPORT'):
            found = json.loads((folder / 'measures.json').read_text('utf-8'))
            print(json.dumps({n: compare(folder, n, found) for n in found['suns']}, indent=1))
        sys.exit(code)
    unittest.main()
