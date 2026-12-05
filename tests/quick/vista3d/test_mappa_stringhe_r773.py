"""R773 (Daniel 27/11/2026, «come mai non vedo l'irraggiamento sui moduli? viene forse coperto dal colore di
stringatura?»; his choice of 28/11/2026, P6a): with the sun map on, the modules never take the strings' colours, only
the strings' lines stay over them; with the map off the Plant's look is the one of R730 (each string's modules tinted).

The map's figures of the modules come after the pitches' (the last process of the map's job computes them): they are
held back here, so that the picture is the one of a big model while they are on their way. The modules then show
their own colour (the same as in Modelling, where no string is drawn), not the strings' tints.

`python -m quick.vista3d.test_mappa_stringhe_r773 --render FOLDER` writes the pictures and the measures."""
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

    from _fixtures import clear_sky_meteo, east_west_strings, write_cache
    from meridiana import i18n
    from meridiana.app import irradiance_job as job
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
    project = east_west_strings()
    session = ProjectSession(project)
    results, keys, _ = jobs.layout_of(project)
    session.layout_done(session.generation, results, keys)
    work = WorkBackend(session)
    sun = SunMap(work.center, session, out)
    plan = PlanMapBackend(sun, work.center)
    solar = SceneSunMap(plan)
    register_type()
    held = []
    real = sun._partial

    def partial(key, value):                # the modules' figures held back until the picture is taken
        if key == job.MODULES:
            held.append((key, value))
            return
        real(key, value)
    sun._partial = partial

    def setup(engine, scene):
        solar.follow(scene)
        engine.rootContext().setContextProperty("sunScene", solar)

    host = Offscreen(session, out / "scene", SOURCE, SIZE, setup=setup)
    try:
        if host.rhi is None or old_opengl(host.rhi):
            return NO_RHI
        view, scene = host.view, host.backend

        def wait_for(condition, seconds=180):
            end = time.monotonic() + seconds
            while not condition():
                settle(app, .05)
                host.grab()
                if sun.error or time.monotonic() > end:
                    raise AssertionError(sun.error or "the scene did not settle")

        def shot(name):
            host.grab()
            host.grab().save(str(out / f"{name}.png"))

        def wires():
            """R776: how the strings' lines and signs are drawn, and whether anything else is drawn around them."""
            out = {"others": sorted(o.objectName() for o in host.root.findChildren(QObject)
                                    if o.objectName().startswith(("strings3d", "stringMarks3d"))
                                    and o.objectName() not in ("strings3d", "stringMarks3d"))}
            for name in ("strings3d", "stringMarks3d"):
                w = host.root.findChild(QObject, name)
                out[name] = {"visible": bool(w.property("visible")), "width": w.property("pixelWidth"),
                             "shade": w.property("shade")}
            return out

        view.setProperty("reducedMotion", True)
        view.setProperty("showTools", False)
        view.setProperty("userMoved", True)
        scene.setSun(2026, 3, 21, 12)
        wait_for(lambda: scene.moduleCount > 0)
        js(view, f"cameraState = {json.dumps(camera(180, -89.5, [17.0, 8.0, -10.0], 12.0, ortho=True))}")
        settle(app, .3)
        # the points: on the middle modules of each string, towards their corners, away from the lines and signs
        where = {(sfid, m.key): m for sfid, r in results.items() for m in r.modules}
        points = []
        for run in project.energy["strings"]["runs"][:4]:
            m = where[tuple(run["modules"][len(run["modules"]) // 2 - 2].split("/", 1))]
            quad = nearshade.modules_corners([m])[0]
            centre = quad.mean(axis=0)
            for corner in quad:
                p = centre + 0.35 * (corner - centre)
                points.append(data(view, f"projectPoint({json.dumps([float(p[0]), float(p[2]) + .03, float(-p[1])])})")[:2])
        measures = {"points": points}
        shot("1-modellazione")                          # no strings: the modules' own colour
        scene.setPhase("plant")
        wait_for(lambda: scene.property("stringsShown"))
        settle(app, .3)
        shot("2-impianto-mappa-spenta")
        measures["wires_off"] = wires()
        plan.setOn(True)
        wait_for(lambda: sun.done and held and not plan.drawing
                 and host.root.findChild(QObject, "sunMap3D-b1:0") is not None)
        settle(app, .3)
        shot("3-impianto-mappa-accesa-moduli-in-arrivo")
        measures["wires_on"] = wires()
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
    return image[int(at[1]), int(at[0]), :3].astype(int)


class StringsUnderTheMap(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.out = Path(cls.tmp.name)
        env = dict(os.environ, PYTHONPATH=os.pathsep.join(str(p) for p in (ROOT / "src", ROOT / "tests")),
                   QT_QPA_PLATFORM="offscreen", QT_QUICK_BACKEND="rhi", QSG_RENDER_LOOP="basic")
        done = subprocess.run([sys.executable, "-m", "quick.vista3d.test_mappa_stringhe_r773", "--render", str(cls.out)],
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

    def colours(self, name):
        return [read(self.out, name, p) for p in self.measures["points"]]

    def test_the_map_on_leaves_the_modules_their_own_colour(self):
        self.assertEqual(self.measures["warnings"], [])
        own, tinted, mapped = (self.colours(n) for n in ("1-modellazione", "2-impianto-mappa-spenta",
                                                         "3-impianto-mappa-accesa-moduli-in-arrivo"))
        same = sum(int(np.max(abs(a - b))) <= 3 for a, b in zip(own, mapped, strict=True))
        self.assertGreaterEqual(same, len(own) - 2, f"with the map on, the modules' own colour: {own} {mapped}")

    def test_the_map_off_keeps_the_strings_tints(self):
        own, tinted = (self.colours(n) for n in ("1-modellazione", "2-impianto-mappa-spenta"))
        apart = sum(int(np.max(abs(a - b))) > 20 for a, b in zip(own, tinted, strict=True))
        self.assertGreaterEqual(apart, len(own) - 2, "the Plant's look with the map off (R730)")


    def test_the_lines_over_the_map_take_the_plans_style(self):
        """R776 (Daniel 28/11/2026, «fai le linee di stringatura un po' più visibili e carine, seguendo sempre il nostro
        stile», then «non mi piace che abbiano contorni neri, non troppo più spessi»): with the map on, the lines and
        the signs StringLines.MAP_WIDTH wide, in the string's own colour, nothing drawn around them; with the map
        off, R730's look."""
        from meridiana.app.interface.view_colours import Annotation, StringLines, Strings3D
        on, off = self.measures["wires_on"], self.measures["wires_off"]
        self.assertLess(Annotation.STRING_PATH, StringLines.MAP_WIDTH)
        self.assertLess(StringLines.MAP_WIDTH, StringLines.WIDTH)
        self.assertEqual((on["strings3d"]["width"], on["strings3d"]["shade"]), (StringLines.MAP_WIDTH, 1.0))
        self.assertEqual(on["stringMarks3d"]["width"], StringLines.MAP_WIDTH)
        self.assertEqual(on["others"], [], "no outline or halo around the lines and the signs")
        self.assertEqual((off["strings3d"]["width"], off["strings3d"]["shade"]),
                         (Annotation.STRING_PATH, Strings3D.DARK))
        self.assertEqual(off["stringMarks3d"]["width"], Annotation.STRING_SIGN)


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--render":
        folder = Path(sys.argv[2])
        folder.mkdir(parents=True, exist_ok=True)
        sys.exit(render(folder))
    unittest.main()
