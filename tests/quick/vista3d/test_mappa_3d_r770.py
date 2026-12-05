"""R770 and R773: the 3D view with the sun map on, as the window draws it (View3DHost.qml with SceneSunMap, a
QQuickRenderControl into a texture, as test_ombre_est_ovest_r745).

R770 (Daniel 27/11/2026, «con l'irraggiamento attivo perdo le ombre»; his choice the same evening: no shadow only on
what the map colours, the shadows kept on the ground, the buildings and all the map does not colour): with the map on
the sun keeps its shadow; the lawn in the shed's shadow is darker with the shadows on, the map on the roof is not.

R773 (Daniel 27/11/2026, «come mai non vedo l'irraggiamento sui moduli?»): the modules coloured by the map had no
outline, and on a roof of their own class they were lost; they take the plan's outline (the theme's module line), and
lose it from far as the plan does (app/view/plan_levels).

`python -m quick.vista3d.test_mappa_3d_r770 --render FOLDER` writes the pictures and the measures (measures.json)."""
from pathlib import Path
import json
import os
import subprocess
import sys
import tempfile
import unittest

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
NO_RHI = 3
SIZE = (900, 650)
SHADOW = (20.0, 32.0)           # m east, north: the lawn north of the shed, in its shadow at noon on 21 December
ROOF = (10.0, 15.0)             # m east, north: on the shed's flat roof, coloured by the map


SOURCE = b"""import QtQuick
Item {
    property Item view: loader.item
    Loader { id: loader; anchors.fill: parent; source: "Meridiana/Shell/View3DHost.qml" }
}"""


def render(out: Path) -> int:
    os.environ.update({"QT_QPA_PLATFORM": "offscreen", "QT_QUICK_BACKEND": "rhi", "QSG_RENDER_LOOP": "basic"})
    import time

    from PySide6.QtCore import QObject
    from PySide6.QtWidgets import QApplication

    from _fixtures import clear_sky_meteo, mixed, write_cache
    from meridiana import i18n
    from meridiana.app import jobs
    from meridiana.app.session import ProjectSession
    from meridiana.app.sun_map import SunMap
    from meridiana.core.energy import nearshade
    from meridiana.gui.backend.plan_map import PlanMapBackend
    from meridiana.gui.backend.scene_sun_map import SceneSunMap, register_type
    from meridiana.gui.backend.work import WorkBackend
    from quick.aiuti.scene_render import Offscreen, camera, old_opengl
    from quick.vista3d._fidelity_support import data, js, settle

    app = QApplication.instance() or QApplication([])
    i18n.setup("it")
    write_cache(clear_sky_meteo(), out)
    project = mixed()
    session = ProjectSession(project)
    results, keys, _ = jobs.layout_of(project)
    session.layout_done(session.generation, results, keys)
    work = WorkBackend(session)
    sun = SunMap(work.center, session, out)
    plan = PlanMapBackend(sun, work.center)
    solar = SceneSunMap(plan)
    register_type()

    def setup(engine, scene):
        solar.follow(scene)
        engine.rootContext().setContextProperty("sunScene", solar)

    host = Offscreen(session, out / "scene", SOURCE, SIZE, setup=setup)
    try:
        if host.rhi is None or old_opengl(host.rhi):
            return NO_RHI
        view, scene = host.view, host.backend
        light = view.findChild(QObject, "sun")

        def wait_for(condition, seconds=180):
            end = time.monotonic() + seconds
            while not condition():
                settle(app, .05)
                host.grab()
                if sun.error or time.monotonic() > end:
                    raise AssertionError(sun.error or "the scene did not settle")

        def shot(name):
            host.grab()
            image = host.grab()
            image.save(str(out / f"{name}.png"))
            return name

        def pixel(world):
            return [round(v, 2) for v in data(view, f"projectPoint({json.dumps(world)})")[:2]]

        def look(state):
            js(view, f"cameraState = {json.dumps(state)}")
            settle(app, .3)

        view.setProperty("reducedMotion", True)
        view.setProperty("showTools", False)
        view.setProperty("userMoved", True)
        scene.setSun(2026, 12, 21, 12)
        wait_for(lambda: scene.moduleCount > 0)
        plan.setOn(True)
        wait_for(lambda: sun.done and not plan.drawing and solar.moduleSource.isLocalFile()
                 and host.root.findChild(QObject, "sunMap3D-b1:0") is not None)
        measures = {"shadow_factor": light.property("shadowFactor"),
                    "scene_shadow_factor": scene.property("sceneColors")["shadow_factor"], "pictures": {}}
        # the shed from above, and the lawn north of it
        look(camera(180, -89.5, [20.0, 0.0, -22.0], 30.0, ortho=True))
        for shadows in (True, False):
            view.setProperty("shadows", shadows)
            settle(app, .2)
            measures["pictures"][shot("tetto-" + ("ombre" if shadows else "senza-ombre"))] = {
                "shadow": pixel([SHADOW[0], 0.0, -SHADOW[1]]), "roof": pixel([ROOF[0], 9.5, -ROOF[1]])}
        view.setProperty("shadows", True)
        # the same without the map: the shadows on the lawn are the same
        plan.setOn(False)
        wait_for(lambda: not solar.on and not plan.drawing)
        settle(app, .3)
        measures["pictures"][shot("tetto-senza-mappa")] = {"shadow": pixel([SHADOW[0], 0.0, -SHADOW[1]])}
        plan.setOn(True)
        wait_for(lambda: solar.on and not plan.drawing and solar.moduleSource.isLocalFile())
        # the house's south pitch from near, its modules coplanar on a roof of their own class
        modules = results["s9"].modules
        corners = nearshade.modules_corners(modules)
        middle = corners.reshape(-1, 3).mean(axis=0)
        look(camera(0, -55, [float(middle[0]), float(middle[2]), float(-middle[1])], 4.5))
        found = []
        for quad in corners[:6]:
            centre = quad.mean(axis=0)
            sides = [(quad[i] + quad[(i + 1) % 4]) / 2 for i in range(4)]
            qt = [[float(p[0]), float(p[2]) + .02, float(-p[1])] for p in [centre, *sides]]
            found.append([pixel(p) for p in qt])
        measures["pictures"][shot("moduli-vicino")] = {"modules": found}
        measures["warnings"] = host.warnings
        (out / "measures.json").write_text(json.dumps(measures), "utf-8")
        return 0
    finally:
        solar.close()
        host.close()
        plan.close()
        work.close()


def read(out: Path, name: str, at) -> np.ndarray:
    from PySide6.QtGui import QImage
    from quick.vista3d._fidelity_support import pixels
    image = pixels(QImage(str(out / f"{name}.png")))
    x, y = at
    return image[int(y), int(x), :3].astype(int)


class SunMap3DTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.out = Path(cls.tmp.name)
        env = dict(os.environ, PYTHONPATH=os.pathsep.join(str(p) for p in (ROOT / "src", ROOT / "tests")),
                   QT_QPA_PLATFORM="offscreen", QT_QUICK_BACKEND="rhi", QSG_RENDER_LOOP="basic")
        done = subprocess.run([sys.executable, "-m", "quick.vista3d.test_mappa_3d_r770", "--render", str(cls.out)],
                              cwd=ROOT, env=env, capture_output=True, text=True, timeout=400)
        if done.returncode == NO_RHI:
            cls.tmp.cleanup()
            raise unittest.SkipTest("Qt Quick has no RHI here, or an OpenGL below 3.3: the 3D is not drawn off screen")
        if done.returncode != 0:
            cls.tmp.cleanup()
            raise AssertionError(f"the pictures were not made ({done.returncode}):\n{done.stderr[-3000:]}")
        cls.measures = json.loads((cls.out / "measures.json").read_text("utf-8"))

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_the_sun_keeps_its_shadow_off_the_map(self):
        m = self.measures
        self.assertEqual(m["warnings"], [])
        self.assertEqual(m["shadow_factor"], m["scene_shadow_factor"], "the sun's shadow with the map on")
        lit, unlit = m["pictures"]["tetto-ombre"], m["pictures"]["tetto-senza-ombre"]
        lawn = read(self.out, "tetto-ombre", lit["shadow"]), read(self.out, "tetto-senza-ombre", unlit["shadow"])
        self.assertGreater(int(np.max(lawn[1] - lawn[0])), 15, f"the lawn in the shed's shadow: {lawn}")
        plain = read(self.out, "tetto-senza-mappa", m["pictures"]["tetto-senza-mappa"]["shadow"])
        self.assertLessEqual(int(np.max(abs(plain - lawn[0]))), 3, f"the lawn's shadow without the map: {plain}")
        roof = read(self.out, "tetto-ombre", lit["roof"]), read(self.out, "tetto-senza-ombre", unlit["roof"])
        self.assertLessEqual(int(np.max(abs(roof[1] - roof[0]))), 2, f"the map on the roof: {roof}")

    def test_the_coloured_modules_have_the_plans_outline(self):
        from meridiana.app.interface import theme_colors
        line = theme_colors.OVERLAY["module_line"]
        want = np.array([int(line[i:i + 2], 16) for i in (1, 3, 5)])
        outlined = 0
        for centre, *sides in self.measures["pictures"]["moduli-vicino"]["modules"]:
            inside = read(self.out, "moduli-vicino", centre)
            for side in sides:
                # a pixel in from the side's middle, towards the centre
                d = np.subtract(centre, side)
                at = np.add(side, d / max(np.hypot(*d), 1e-9) * 1.0)
                edge = read(self.out, "moduli-vicino", at)
                if np.max(abs(edge - want)) <= 12 and np.max(abs(inside - want)) > 30:
                    outlined += 1
        self.assertGreaterEqual(outlined, 18, "the sides of six modules in the theme's module line, the inside not")

    def test_the_coloured_modules_show_their_class_as_it_is(self):
        """Neither lit nor shadowed: the inside of a module is one of the scale's colours, to the unit."""
        from meridiana.gui.backend.plan_map import palette
        colours = [np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)]) for c in palette("amber", "loss", 6)]
        for centre, *_sides in self.measures["pictures"]["moduli-vicino"]["modules"]:
            inside = read(self.out, "moduli-vicino", centre)
            self.assertLessEqual(min(int(np.max(abs(inside - c))) for c in colours), 2, inside)


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--render":
        folder = Path(sys.argv[2])
        folder.mkdir(parents=True, exist_ok=True)
        sys.exit(render(folder))
    unittest.main()
