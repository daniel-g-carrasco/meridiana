"""Render the joined section and sun map, and check the six sample points in the real viewport."""

import json
import math
import os
import sys
from pathlib import Path

import numpy as np

SOURCE = b"""import QtQuick
Item {
    property Item view: loader.item
    Loader { id: loader; anchors.fill: parent; source: "Meridiana/Shell/View3DHost.qml" }
}"""


def run(out):
    os.environ.update(QT_QPA_PLATFORM="offscreen", QT_QUICK_BACKEND="rhi", QSG_RENDER_LOOP="basic")
    from PySide6.QtCore import QObject
    from PySide6.QtWidgets import QApplication

    from _fixtures import clear_sky_meteo, mixed, write_cache
    from meridiana import i18n
    from meridiana.app import jobs
    from meridiana.app.exchange import ifc_import, ifc_worker
    from meridiana.app.session import ProjectSession
    from meridiana.app.sun_map import SunMap
    from meridiana.core.model import model
    from meridiana.gui.backend.plan_map import PlanMapBackend, palette
    from meridiana.gui.backend.scene_sun_map import SceneSunMap, register_type
    from meridiana.gui.backend.work import WorkBackend
    from quick.aiuti.scene_render import Offscreen
    from quick.vista3d._fidelity_support import data, js, pixels, settle

    app = QApplication([])
    i18n.setup("en")
    out.mkdir(parents=True, exist_ok=False)
    write_cache(clear_sky_meteo(), out)
    project = mixed()
    fixture = Path(__file__).resolve().parents[3] / "tests/data/ifc/r575-sintetico.ifc"
    found = ifc_worker.read(str(fixture), "direct", lambda *_: None, None, str(out / "ifc"))
    ids = ifc_import.apply(project, ifc_import.plan(found, project, "origin", None, name="Synthetic IFC"))
    body = next(b for b in project.buildings if b.id == ids[0])
    project.subfields.append(model.SubField("s_ifc", "IFC roof", ring=list(body.footprint), building=body.id,
                                             support=model.SupportPlane(enabled=True, z0=body.ridge())))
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

    host = Offscreen(session, out / "scene", SOURCE, (900, 650), setup=setup)
    if host.rhi is None:
        raise RuntimeError("No render target")
    view, scene = host.view, host.backend
    box = view.findChild(QObject, "sectionBox")
    light = view.findChild(QObject, "sun")
    events = []

    def wait_for(condition, seconds=120):
        from time import monotonic
        end = monotonic() + seconds
        while not condition():
            settle(app, .05)
            host.grab()
            if sun.error or monotonic() > end:
                raise AssertionError(sun.error or "The scene did not settle")

    def shot(name):
        host.grab()
        image = host.grab()
        assert image.save(str(out / f"{name}.png")), name
        return pixels(image)

    def project_point(world):
        return data(view, f"projectPoint({json.dumps(world)})")

    def read(image, world):
        x, y = project_point(world)
        return image[round(y), round(x), :3].astype(int)

    def pick(world):
        x, y = project_point(world)
        return data(view, f"hitAt({x}, {y})")

    def set_map(on):
        plan.setOn(on)
        if on:
            wait_for(lambda: sun.done and not plan.drawing and solar.moduleSource.isLocalFile()
                     and host.root.findChild(QObject, "sunMap3D-s_ifc") is not None)
        else:
            wait_for(lambda: not solar.on and not plan.drawing)

    def set_cut(active, limits=None):
        if limits is not None:
            js(box, f"limits = {json.dumps(limits)}")
        if box.property("active") != active:
            js(box, "toggle()")
        assert bool(box.property("active")) == active

    def check_light(cut, mapped):
        assert light.property("castsShadow"), (cut, mapped)
        assert (light.property("shadowFactor") == 0) == cut, (cut, mapped)      # R770: the map keeps the shadows
        assert bool(host.root.findChild(QObject, "buildings").property("castsShadows")) == (not cut)

    try:
        view.setProperty("reducedMotion", True)
        view.setProperty("showTools", False)
        view.setProperty("edgeQuality", "low")
        scene.setSun(2026, 6, 21, 14)
        wait_for(lambda: bool(scene.contextModels) and box.property("available"))
        s = math.sqrt(0.5)
        camera = dict(position=[43, 92, -10], target=[43, 1, -10], rotation=[s, -s, 0, 0], ortho=True, fov=60)
        view.setProperty("userMoved", True)
        js(view, f"cameraState = {json.dumps(camera)}")
        settle(app, .25)
        check_light(False, False)
        plain = shot("01-scena")
        view.setProperty("shadows", False)
        unlit = shot("01-scena-senza-ombre")
        view.setProperty("shadows", True)
        shadow_mask = np.max(abs(plain[:, :, :3].astype(int) - unlit[:, :, :3]), axis=2) > 15
        assert np.count_nonzero(shadow_mask) > 100, "The baseline must actually show shadows"

        set_map(True)
        check_light(False, True)
        mapped = shot("02-mappa")
        colours = [np.array([int(colour[i:i+2], 16) for i in (1, 3, 5)]) for colour in palette(sun.scale, "loss", 6)]

        def surface_points(sid):
            surface = sun.surfaces[sid]
            x0, y0, x1, y1 = surface.box
            y = (y0 + y1) / 2
            xs = [(1 - p) * x0 + p * x1 for p in (.27, .73)]
            return [[x, surface.height_at(x, y), -y] for x in xs]

        modules = [centre.tolist() for centre in scene.module_table[:, [3, 7, 11]] if 3 < centre[0] < 37]
        module_in = min(modules, key=lambda p: p[0])
        module_out = max(modules, key=lambda p: p[0])
        cases = {"falda": surface_points("b11:0"), "posa-ifc": surface_points("s_ifc"),
                 "moduli": [module_in, module_out]}
        for name, (inside, outside) in cases.items():
            limits = [-50, -30, -65, (inside[0] + outside[0]) / 2, 60, 45]
            set_cut(True, limits)
            check_light(True, True)
            cut_picture = shot("03-taglio-" + name)
            in_before, in_after = read(mapped, inside), read(cut_picture, inside)
            out_before, out_after = read(mapped, outside), read(cut_picture, outside)
            for sample in (in_before, out_before):
                assert any(np.max(abs(sample - colour)) <= 2 for colour in colours), (name, sample.tolist())
            assert np.max(abs(in_before - in_after)) <= 2, (name, in_before.tolist(), in_after.tolist())
            assert np.max(abs(out_before - out_after)) > 20, (name, out_before.tolist(), out_after.tolist())
            in_pick, out_pick = pick(inside), pick(outside)
            assert in_pick is not None and out_pick is None, (name, in_pick, out_pick)
            if name == "moduli":
                assert in_pick["name"] == "modules", in_pick
            # Turn the plane through the midpoint until the two samples fall on opposite sides from before.
            cosine, sine = math.cos(math.pi - .25), math.sin(math.pi - .25)
            axes = [[cosine, 0, sine], [0, 1, 0], [-sine, 0, cosine]]
            middle = (np.asarray(inside) + outside) / 2
            centre = (middle - np.asarray(axes[0]) * (limits[3] - limits[0]) / 2).tolist()
            js(box, f"orient({json.dumps(axes)}, {json.dumps(centre)})")
            oriented = shot("03-taglio-ruotato-" + name)
            np.testing.assert_allclose(read(oriented, outside), out_before, atol=2, rtol=0)
            assert np.max(abs(read(oriented, inside) - in_before)) > 20, name
            assert pick(inside) is None and pick(outside) is not None, name
            js(box, "reset()")
            set_cut(True, limits)
            events.append(dict(case=name, inside=in_after.tolist(), outside=out_after.tolist(), pick=in_pick["name"]))

        last_limits = data(box, "limits")
        set_map(False)
        check_light(True, False)
        only_box = shot("04-prima-spenta-mappa")
        assert pick(module_out) is None
        assert np.max(abs(read(only_box, module_in) - read(mapped, module_in))) > 20
        set_cut(False)
        check_light(False, False)
        restored_a = shot("05-ripristino-mappa-prima")
        assert pick(module_out)["name"] == "modules"

        set_map(True)
        set_cut(True, last_limits)
        check_light(True, True)
        set_cut(False)
        check_light(False, True)
        only_map = shot("06-prima-spento-cubo")
        for inside, outside in cases.values():
            for point in (inside, outside):
                np.testing.assert_array_equal(read(only_map, point), read(mapped, point))
        assert pick(module_out)["name"] == "modules"
        set_map(False)
        check_light(False, False)
        restored_b = shot("07-ripristino-cubo-prima")
        for restored in (restored_a, restored_b):
            for inside, outside in cases.values():
                for point in (inside, outside):
                    np.testing.assert_allclose(read(restored, point), read(plain, point), atol=2, rtol=0)
            shadow_difference = abs(restored[:, :, :3][shadow_mask].astype(int) - plain[:, :, :3][shadow_mask])
            assert np.mean(np.max(shadow_difference, axis=1) <= 3) > .98, "The original shadow pixels return"
        assert not host.warnings, host.warnings
        evidence = dict(renderer=host.rhi.backend().name, cases=events, orders=["map-first", "section-first"],
                        modules=scene.moduleCount, ifc_pieces=len(scene.contextModels), surfaces=len(sun.surfaces),
                        picking_restored=True, original_shadow_pixels=int(np.count_nonzero(shadow_mask)))
        (out / "esiti.json").write_text(json.dumps(evidence, indent=2), encoding="utf-8")
        print(json.dumps(evidence))
    finally:
        solar.close()
        host.close()
        plan.close()
        work.close()


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve())
