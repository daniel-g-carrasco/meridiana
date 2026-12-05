"""Measure the same orbit during the real sun map job and with its cached results.

On Windows use QT_QPA_PLATFORM=offscreen and QSG_RHI_BACKEND=d3d11. No visible window.
Run with --baseline against the old checkout by setting PYTHONPATH to its src and tests.
"""
import argparse
import json
import math
import os
import shutil
import sys
import time
from pathlib import Path
from unittest.mock import patch

import numpy as np


def statistics(values):
    return dict(samples=len(values), median_ms=float(np.median(values)),
                p95_ms=float(np.percentile(values, 95)), max_ms=float(max(values)),
                over_30_ms=sum(value > 30 for value in values))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--baseline", action="store_true")
    parser.add_argument("--disable-shadows", action="store_true",
                        help="Turn the time-of-day shadows off at the start of the orbit in the baseline")
    parser.add_argument("--project", type=Path, help="Existing project to read without saving")
    parser.add_argument("--weather-cache", type=Path, help="Existing local weather cache for --project")
    parser.add_argument("--mesh", type=Path, help="Replacement path for a relocated IFC context cache")
    parser.add_argument("--map-cache", type=Path, help="Copy an existing map cache into the benchmark output")
    parser.add_argument("--timeout", type=float, default=120, help="Seconds allowed for the map job")
    parser.add_argument("--step", type=float, choices=(.25, .5, 1.), default=.5, help="Finest map grid in metres")
    parser.add_argument("--frame-delay", type=float, default=.005, help="Pause between cold frames in seconds")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    os.environ.update(QT_QPA_PLATFORM="offscreen", QT_QUICK_BACKEND="rhi", QSG_RENDER_LOOP="basic")
    root = Path(__file__).resolve().parents[1]
    for folder in ("src", "tests"):
        sys.path.append(str(root / folder))
    from PySide6.QtCore import QObject
    from PySide6.QtGui import QImage
    from PySide6.QtWidgets import QApplication
    from _fixtures import clear_sky_meteo, mixed, write_cache
    from meridiana import i18n
    from meridiana.app import jobs
    from meridiana.app.exchange import ifc_import, ifc_worker
    from meridiana.app.session import ProjectSession
    from meridiana.app.sun_map import SunMap
    from meridiana.core.model import model
    from meridiana.gui.backend.plan_map import PlanMapBackend, palette
    from meridiana.gui.backend import scene_host
    from meridiana.gui.backend.work import WorkBackend
    from quick.vista3d import test_ifc_ombra_r603 as probe
    from quick.vista3d._fidelity_support import data, js, settle

    app = QApplication([])
    i18n.setup("en")
    output = args.output.resolve()
    if args.project:
        project, notice = model.Project.load(args.project, cache_dir=output)
        if notice:
            raise RuntimeError(notice)
        if args.mesh:
            project.resources["ifc_reference"]["context"]["mesh"] = str(args.mesh.resolve(strict=True))
    else:
        project = mixed()
        project.subfields[1].params["stand_off"] = 0.0  # Flush modules on the pitched roof.
        write_cache(clear_sky_meteo(), output)
        found = ifc_worker.read(str(probe.SAMPLE), "direct", lambda _f, _w: None, None, str(output / "ifc"))
        bodies = ifc_import.apply(project, ifc_import.plan(found, project, "origin", None, name="Synthetic IFC",
                                                          source_name="synthetic.ifc"))
        body = next(b for b in project.buildings if b.id == bodies[0])
        project.subfields.append(model.SubField("s_ifc", "IFC roof", ring=list(body.footprint), building=body.id,
                                                support=model.SupportPlane(enabled=True, z0=body.ridge())))
    session = ProjectSession(project)
    results, keys, _ = jobs.layout_of(project)
    session.layout_done(session.generation, results, keys)
    work = WorkBackend(session)
    store = output / "map-cache" if args.project or args.map_cache else None
    if args.map_cache:
        shutil.copytree(args.map_cache, store)
    sun = SunMap(work.center, session, args.weather_cache or output, store)
    sun.set_step(args.step)
    plan = PlanMapBackend(sun, work.center)
    original_install = scene_host.install
    views = []

    def configure(engine, scene):
        if not args.baseline:
            from meridiana.gui.backend.scene_sun_map import SceneSunMap, register_type
            register_type()
            solar = SceneSunMap(plan)
            solar.follow(scene)
            solar.setActive(True)
            views.append(solar)
            engine.rootContext().setContextProperty("testSunScene", solar)

    def with_map(source):
        return source if args.baseline else source.replace(b"showTools: false",
                                                             b"showTools: false; sunMap: testSunScene")

    if hasattr(probe, "SOURCE"):
        def install(engine, *params):
            scene = original_install(engine, *params)
            configure(engine, scene)
            return scene

        with patch.object(scene_host, "install", install), patch.object(probe, "SOURCE", with_map(probe.SOURCE)):
            host = probe.Offscreen(session, output / "scene")
    else:
        from quick.aiuti.scene_render import BARE_VIEWPORT, Offscreen
        host = Offscreen(session, output / "scene", with_map(BARE_VIEWPORT), (640, 640), setup=configure)
    if host.rhi is None:
        raise RuntimeError("Qt could not initialize a real RHI render target")
    host.view.setProperty("reducedMotion", True)
    host.view.setProperty("edgeQuality", "moving")
    host.backend.setSun(2026, 6, 21, 14.0)
    settle(app, .5)
    if args.mesh:
        wait_until = time.perf_counter() + 35
        while not host.backend.contextModels and time.perf_counter() < wait_until:
            settle(app, .15)
        if not host.backend.contextModels:
            raise RuntimeError("The IFC context did not load")
    js(host.view, "fitScene()")
    start_camera = data(host.view, "cameraState")
    host.view.setProperty("userMoved", True)

    def frame(number, zoom=1.0):
        angle = number * 0.04
        camera = dict(start_camera)
        x, y, z = camera["target"]
        px, py, pz = camera["position"]
        s, c = math.sin(angle), math.cos(angle)
        camera["position"] = [x + zoom * ((px - x) * c + (pz - z) * s), y + zoom * (py - y),
                              z + zoom * (-(px - x) * s + (pz - z) * c)]
        w, qx, qy, qz = camera["rotation"]
        sh, ch = math.sin(angle / 2), math.cos(angle / 2)
        camera["rotation"] = [ch * w - sh * qy, ch * qx + sh * qz, ch * qy + sh * w, ch * qz - sh * qx]
        host.view.setProperty("cameraState", camera)
        host.control.polishItems()
        host.control.beginFrame()
        host.control.sync()
        host.control.render()
        host.control.endFrame()

    for n in range(20):
        app.processEvents()
        frame(n)
    work.center.reset_stats()
    sun.set_on(True)
    cold, delays, progress = [], [], []
    origin = started = time.perf_counter()
    if args.disable_shadows:
        host.view.setProperty("shadows", False)
    while not (sun.done and not plan.drawing):
        app.processEvents()
        events = time.perf_counter()
        frame(len(cold))
        drawn = time.perf_counter()
        time.sleep(args.frame_delay)
        now = time.perf_counter()
        cold.append(1000 * (now - started))
        if cold[-1] > 30:
            delays.append(dict(elapsed_s=now - origin, all_ms=cold[-1],
                               events_ms=(events-started)*1000, drawing_ms=(drawn-events)*1000,
                               painted=sum(row["coloured"] for row in plan.model.rows),
                               modules=bool(views and views[0].moduleSource.isLocalFile())))
        started = now
        if not progress or now - origin >= progress[-1]["elapsed_s"] + 10:
            row = dict(elapsed_s=now-origin, levels=sum(s.shown is not None for s in sun.surfaces.values()),
                       fine=sum(s.fine for s in sun.surfaces.values()),
                       jobs=[{k: r[k] for k in ("fraction", "state", "left")} for r in work.center.rows()])
            progress.append(row)
            if args.project:
                print(json.dumps(row), flush=True)
        if sun.error or now - origin > args.timeout:
            frame(11, .66)
            host.grab().save(str(output / "anteprima-incompleta.png"))
            (output / "incompleto.json").write_text(json.dumps(dict(progress=progress, step=args.step,
                                                                    error=sun.error)), encoding="utf-8")
            for view in views:
                view.close()
            host.close()
            plan.close()
            work.close()
            raise RuntimeError(sun.error or "Sun map timed out")
    done_seconds = sum(cold) / 1000
    settle(app, .5)
    hot = work.center.stats()
    callbacks = {name: round(value * 1000, 3) for name, value in hot["by_name"].items()
                 if name.startswith("sun_map.")}

    def picture(name):
        frame(11, .66)
        image = host.grab()
        if not image.save(str(output / f"{name}.png")):
            raise RuntimeError(f"Could not save {name}")
        rgba = image.convertToFormat(QImage.Format.Format_RGBA8888)
        rgb = np.frombuffer(rgba.constBits(), dtype=np.uint8).reshape(-1, 4)[:, :3].astype(np.uint32)
        rgb = rgb @ np.array([65536, 256, 1], dtype=np.uint32)
        colours = palette(sun.scale, sun.quantity, len(sun.edges()) - 1)
        return int(np.count_nonzero(np.isin(rgb, [int(colour[1:], 16) for colour in colours])))

    pixels = {"loss": picture("loss")}
    other = {}
    if not args.baseline:
        texture_items = [node for node in host.root.findChildren(QObject) if node.objectName() == "sunMapTexture"]
        other["uploaded"] = sum(node.textureData().size() > 0 for node in texture_items)
        support = {sf.id for sf in project.subfields if sf.support is not None and sf.support.enabled}
        other["ifc_surfaces"] = sum(host.root.findChild(QObject, f"sunMap3D-{sid}") is not None for sid in support)
        other["module_table"] = views[0].moduleSource.isLocalFile()
        expected = sum(bool(sun.layers(sid)[0]) for sid in sun.surfaces)
        if (other["uploaded"] != expected or not other["ifc_surfaces"]
                or (host.backend.moduleCount > 0 and not other["module_table"])):
            raise AssertionError(other)
        handle = sun.handle
        for quantity in ("year", "hours"):
            sun.set_quantity(quantity)
            settle(app, .65)
            pixels[quantity] = picture(quantity)
        if host.backend.moduleCount:
            sun.set_colour("modules")
            settle(app, .65)
            pixels["modules_only"] = picture("modules")
        if min(pixels.values()) < 20 or sun.handle is not handle:
            raise AssertionError((pixels, "A change of presentation must show the palette without another map job"))
        sun.set_colour("auto")
        sun.set_quantity("loss")
        settle(app, .65)

    warm = []
    for n in range(150):
        started = time.perf_counter()
        app.processEvents()
        frame(n)
        warm.append(1000 * (time.perf_counter() - started))
    driver = host.rhi.driverInfo()
    report = dict(baseline=args.baseline, renderer=bytes(driver.deviceName).decode(),
                  modules=host.backend.moduleCount, surfaces=len(sun.surfaces), map_seconds=done_seconds,
                  ifc_pieces=len(host.backend.contextModels), step=args.step, progress=progress,
                  cold=statistics(cold), warm=statistics(warm[20:]), delayed_frames=delays, readings=other,
                  gui_callbacks_ms=callbacks, palette_pixels=pixels,
                  warnings=host.warnings, map_jobs=sun.counts)
    (output / "misure.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps({**report, "delayed_frames": sorted(delays, key=lambda row: -row["all_ms"])[:4]}))
    for view in views:
        view.close()
    host.close()
    plan.close()
    work.close()


if __name__ == "__main__":
    main()
