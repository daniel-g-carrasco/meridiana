"""Render and drive the same synthetic section scene in both viewport entry points."""
import argparse
import json
import math
import os
from pathlib import Path
import sys
import tempfile
from time import perf_counter
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[3]
SIZE = (1160, 760)
SOURCE = """import QtQuick
import Meridiana.View3D
Item {
    property Item view: VIEW
    CONTENT
}"""


def render(destination, entry):
    os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
    os.environ.update(QT_QUICK_BACKEND='rhi', QSG_RENDER_LOOP='basic')
    sys.path.insert(0, str(ROOT / 'tools'))
    from PySide6 import __version__ as qt_version
    from PySide6.QtCore import QCoreApplication, QEvent, QPointF, Qt, QObject
    from PySide6.QtGui import QKeyEvent, QMouseEvent
    from PySide6.QtWidgets import QApplication
    from meridiana import i18n
    from meridiana.core.energy import nearshade, system
    from meridiana.core.model import model
    from meridiana.gui.backend.scene_context import ContextGeometry
    from meridiana.gui.backend.scene_part import install as install_scene_controls
    from prisma_section_demo import fixture
    from quick.aiuti.scene_render import Offscreen, camera as looking, old_opengl
    from quick.vista3d._fidelity_support import data, js, pixels, settle
    import numpy as np

    app = QApplication([])
    i18n.setup('it')
    if entry == 'prisma':
        source = SOURCE.replace('VIEW', 'viewport').replace(
            'CONTENT', 'Viewport { id: viewport; anchors.fill: parent; sceneBackend: sceneBackendObject }')
    else:
        source = SOURCE.replace('VIEW', 'loader.item').replace(
            'CONTENT', 'Loader { id: loader; anchors.fill: parent; source: "Meridiana/Shell/View3DHost.qml" }')
    destination.mkdir(parents=True, exist_ok=False)

    with tempfile.TemporaryDirectory(prefix='prisma-render-') as temporary:
        cache = Path(temporary)
        session = fixture(cache / 'ifc')
        commands, commands_called = {}, []

        def trigger(command):
            commands_called.append(command)
            commands[command]()

        def configure(engine, scene):
            window = SimpleNamespace(scene=scene, shell=SimpleNamespace(trigger=trigger))
            commands.update(install_scene_controls(engine, session, cache, window).commands)

        host = Offscreen(session, cache / 'scene', source.encode(), SIZE,
                         setup=configure if entry == 'meridiana' else None)
        if host.rhi is None or old_opengl(host.rhi):
            host.close()
            raise RuntimeError('Qt Quick 3D RHI is unavailable')
        view, backend, window = host.view, host.backend, host.window
        box = view.findChild(QObject, 'sectionBox')
        mouse = Qt.MouseButton.LeftButton
        no_button = Qt.MouseButton.NoButton
        no_modifier = Qt.KeyboardModifier.NoModifier
        timings = []

        def mouse_event(kind, point, button=no_button, buttons=no_button):
            p = QPointF(*point)
            QCoreApplication.sendEvent(window, QMouseEvent(kind, p, p, p, button, buttons, no_modifier))

        def visual_item(parent, name):
            for item in parent.childItems():
                if item.objectName() == name:
                    return item
                child = visual_item(item, name)
                if child is not None:
                    return child
            return None

        def centre(item):
            return item.mapToScene(QPointF(item.width() / 2, item.height() / 2)).toTuple()

        def click(name):
            at = centre(view.findChild(QObject, name))
            mouse_event(QEvent.Type.MouseButtonPress, at, mouse, mouse)
            mouse_event(QEvent.Type.MouseButtonRelease, at, mouse)

        def limits():
            return data(box, 'limits')

        def capture(name):
            host.grab()
            image = host.grab()
            if not image.save(str(destination / (name + '.png'))):
                raise RuntimeError('Could not save ' + name)
            return pixels(image)

        try:
            settle(app, 0.35)
            view.setProperty('reducedMotion', True)
            view.setProperty('shadows', False)
            view.setProperty('edgeQuality', 'low')
            assert backend.moduleCount > 0 and backend.contextModels and box.property('available')
            host.grab()
            click('sectionToggle')
            assert box.property('active'), 'toolbar toggle'
            assert view.findChild(QObject, 'sectionToggle').property('checked')
            view.setProperty('shadows', True)
            sun = view.findChild(QObject, 'sun')
            assert sun.property('castsShadow') and sun.property('shadowFactor') == 0
            assert not view.findChild(QObject, 'buildings').property('castsShadows')
            view.setProperty('shadows', False)
            host.grab()
            initial = limits()
            scene_before = (backend.rebuilds, id(backend.triangles[0]), id(backend.module_table),
                            backend.modulesSource.toString())
            photo = session.photo()
            field = session.project.subfields[-1]
            laid = session.good_results()[field.id]
            obstacles_before = session.project.obstacle_prisms()
            shadow_before = nearshade.plan_shadow(system.obstacles_of(session.project, field), 240, 25, 0)
            assert shadow_before is not None and shadow_before.area > 0
            dirty = []
            instances = view.findChild(QObject, 'modulesTable')
            instances.instanceTableChanged.connect(lambda: dirty.append('instances'))
            geometries = [backend.geometry, backend.ghost_geometry, backend.lawn.geometry]
            geometries += [piece['geometry'] for piece in backend.contextModels]
            for geometry in geometries:
                if geometry is not None:
                    geometry.geometryNodeDirty.connect(lambda: dirty.append('geometry'))

            for face in range(6):
                js(box, 'reset()')
                host.grab()
                handle = visual_item(view, f'sectionFace{face}')
                assert handle.property('usable'), ('edge-on', face)
                start = centre(handle)
                world = data(handle, 'world')
                axis = face % 3
                world[axis] += 1.0 if face < 3 else -1.0
                target = data(view, f'projectPoint({world})')
                projected = data(handle, 'projected')
                end = [t + s - p for t, s, p in zip(target, start, projected, strict=True)]
                mouse_event(QEvent.Type.MouseButtonPress, start, mouse, mouse)
                assert data(box, 'gesture && gesture.face') == face, (face, start, data(box, 'gesture'))
                for step in range(1, 6):
                    fraction = step / 5
                    at = [a + (b-a)*fraction for a, b in zip(start, end, strict=True)]
                    t = perf_counter()
                    mouse_event(QEvent.Type.MouseMove, at, buttons=mouse)
                    dispatch = perf_counter()
                    host.grab()
                    timings.append(((dispatch-t)*1000, (perf_counter()-dispatch)*1000))
                if face == 5:
                    window.contentItem().forceActiveFocus()
                    view.forceActiveFocus()
                    QCoreApplication.sendEvent(window, QKeyEvent(QEvent.Type.KeyPress, Qt.Key.Key_Escape, no_modifier))
                    assert not data(box, 'gesture'), 'Escape cancels the drag'
                    assert limits() == initial
                else:
                    delta = np.asarray(limits()) - initial
                    assert abs(delta[face]) > 0.1 and np.count_nonzero(delta) == 1, (face, delta)
                mouse_event(QEvent.Type.MouseButtonRelease, end, mouse)

            assert (backend.rebuilds, id(backend.triangles[0]), id(backend.module_table),
                    backend.modulesSource.toString()) == scene_before
            assert session.photo() == photo
            assert not dirty, dirty
            assert session.good_results()[field.id] is laid
            assert session.project.obstacle_prisms() == obstacles_before
            shadow_after = nearshade.plan_shadow(system.obstacles_of(session.project, field), 240, 25, 0)
            assert shadow_before.equals_exact(shadow_after, 1e-9)

            # Close in on the fixture, with the same camera for full/X-ray/cut comparisons.
            camera = data(view, 'cameraState')
            direction = np.subtract(camera['position'], camera['target'])
            target = np.array([10., 1., -8.])
            camera['position'] = (target + direction / np.linalg.norm(direction) * 44).tolist()
            camera['target'] = target.tolist()
            js(view, 'cameraState = ' + json.dumps(camera))
            host.grab()
            js(box, 'limits = [-4, -3, -22, 23, 4.8, 16]')
            js(box, 'toggle()')
            full = capture('01-scena')
            js(box, 'toggle()')
            cut = capture('02-sezione')
            assert np.count_nonzero(np.max(np.abs(full.astype(int)-cut.astype(int)), axis=2)>20) > 1000
            view.setProperty('viewMode', 'xray')
            xray = capture('03-trasparenza')
            assert np.count_nonzero(np.max(np.abs(xray.astype(int)-cut.astype(int)), axis=2)>10) > 200
            view.setProperty('viewMode', 'shaded')
            js(view, 'cameraState = Object.assign({}, cameraState, {ortho: true})')
            capture('04-parallela')
            js(box, 'limits = [-6, -3, -5, 6, -1.4, 5]')
            capture('05-interrato')
            js(box, 'limits = [-4, -3, -22, 23, 4.8, 16]')

            def projected(world):
                return data(view, 'projectPoint(' + json.dumps(world) + ')')

            def at(world):
                x, y = projected(world)
                return data(view, f'hitAt({x},{y})')

            def pixel(image, world):
                x, y = projected(world)
                return image[round(y), round(x), :3].astype(int).tolist()

            # Orthographic plan eliminates perspective occlusions at the sample points.
            half_root = math.sqrt(0.5)
            top = dict(position=[10, 33, -5], target=[10, 1, -5],
                       rotation=[half_root, -half_root, 0, 0], fov=60, ortho=True)
            js(view, 'cameraState = ' + json.dumps(top))
            js(box, 'toggle()')
            top_full = pixels(host.grab())
            js(box, 'toggle()')
            top_cut = pixels(host.grab())
            centre_in = backend.module_table[0, [3, 7, 11]].tolist()
            centre_out = backend.module_table[12, [3, 7, 11]].tolist()
            world_points = dict(ground_in=[8, 0, -6], ground_out=[29, 0, 5],
                                building_in=[17, 4, -.25], building_out=[29, 4, -.25],
                                ifc_in=[13.4, .5, 12.], ifc_out=[-4.6, 1., 12.],
                                module_in=centre_in, module_out=centre_out)
            samples = {name: [pixel(top_full, world), pixel(top_cut, world)]
                       for name, world in world_points.items()}
            for name in ('ground', 'building', 'ifc', 'module'):
                outside_before, outside_after = samples[name + '_out']
                assert np.max(np.abs(np.subtract(outside_before, outside_after))) > 20, (name, samples)
                inside_before, inside_after = samples[name + '_in']
                assert np.max(np.abs(np.subtract(inside_before, inside_after))) < 16, (name, samples)
                assert np.max(np.abs(np.subtract(inside_after, outside_after))) > 20, (name, samples)
            assert samples['module_in'][1][2] > samples['module_in'][1][0], samples
            assert at(centre_in)['name'] == 'modules' and at(centre_in)['index'] == 0
            assert at(centre_out) is None
            assert at([8, 0, -6])['name'] == 'ground'
            assert at([29, 0, 5]) is None

            # A cross-wall ray meets a farther surface of the same buildings Model.
            side = dict(position=[-10, 2, -5], target=[20, 2, -5],
                        rotation=[half_root, 0, -half_root, 0], fov=60, ortho=False)
            js(view, 'cameraState = ' + json.dumps(side))
            js(box, 'toggle()')
            host.grab()
            perspective = next(node for node in view.findChildren(QObject)
                               if node.inherits('QQuick3DPerspectiveCamera'))
            assert abs(perspective.property('clipNear') - 0.3) < 1e-6
            near_wall = at([20, 2, -5])
            js(box, 'limits = [15, 1, -11, 33, 3, -1]')
            js(box, 'toggle()')
            host.grab()
            assert 24.9 < perspective.property('clipNear') < 25, perspective.property('clipNear')
            assert 43 < perspective.property('clipFar') < 43.1, perspective.property('clipFar')
            far_wall = at([20, 2, -5])
            assert near_wall['name'] == far_wall['name'] == 'buildings', (near_wall, far_wall)
            assert abs(near_wall['point'][0]-14) < .01 and abs(far_wall['point'][0]-32) < .01, (near_wall, far_wall)
            x, y = projected([20, 2, -5])
            mouse_event(QEvent.Type.MouseButtonPress, (x,y), mouse, mouse)
            mouse_event(QEvent.Type.MouseButtonRelease, (x,y), mouse)
            assert session.selection == ('building', 'demo-building'), session.selection
            js(box, 'limits = [-4, -3, -22, 23, 4.8, 16]')
            js(view, 'cameraState = ' + json.dumps(camera))
            host.grab()

            for name in ('buildings', 'buildingsFaint', 'modules', 'ground'):
                node = view.findChild(QObject, name)
                assert node is not None, name
            click('sectionToggle')
            assert not box.property('active') and limits() == [-4, -3, -22, 23, 4.8, 16]
            assert not view.findChild(QObject, 'sectionToggle').property('checked')
            click('sectionReset')
            assert limits() == initial and not box.property('active')

            # The planes lie in open air. Blue faces away from the camera, red faces it.
            top.update(position=[0, 26, 0], target=[0, 20, 0], ortho=False)
            js(view, 'cameraState = ' + json.dumps(top))
            positions = np.array([[-2, 20., 2], [2, 20., 2], [0., 20., -2]])
            red, blue = ContextGeometry(), ContextGeometry()
            red.setParent(backend)
            blue.setParent(backend)
            red.set_indexed(positions, np.array([[0, 1, 2]]))
            blue.set_indexed(positions + [0, .00004, 0], np.array([[2, 1, 0]]))
            backend.contextSlots.show([
                dict(name='test-red-face', geometry=red, colour=[1, 0, 0, 1], position=[0, 0, 0], turn=0),
                dict(name='test-blue-face', geometry=blue, colour=[0, 0, 1, 1], position=[0, 0, 0], turn=0),
            ])
            # A narrow depth range needs more device depth for the same view-space offset.
            js(box, 'limits = [-7, 19, -7, 7, 21, 7]; toggle()')
            point = [-.5, 20, .5]
            both = pixel(capture('07-interfaccia'), point)
            assert both[0] > both[2] + 35, both
            js(box, 'limits = [-7, 20.000105, -7, 7, 21, 7]')
            rear_only = pixel(capture('08-faccia-interna'), point)
            assert rear_only[2] > rear_only[0] + 35, rear_only
            js(box, 'limits = [-7, 19, -7, 7, 21, 7]')
            # The margin is a fraction of a pixel's size at that depth (0.5 mm here, bounded by the narrow frustum):
            # a rear face 2 mm nearer, a quarter of a pixel at 6 m, is a separate surface and wins.
            blue.set_indexed(positions + [0, .002, 0], np.array([[2, 1, 0]]))
            separate = pixel(capture('09-facce-distinte'), point)
            assert separate[2] > separate[0] + 35, separate

            # The same pair seen nearly edge-on (3 and 5 degrees), in two triangulations, stays red in every pose
            # 0.25 mm apart. A fixed 0.2 mm was below the rasterizer's rounding of the depth there: thin IFC layers
            # flickered between materials on every graphics card (04/12/2026).
            grazing = looking(0, 80, [0, 20, 0], 1)
            forward = np.subtract(grazing['target'], grazing['position'])
            forward /= np.linalg.norm(forward)
            across = np.cross(forward, [0, 1, 0])
            across /= np.linalg.norm(across)

            def plane(receding, half_across, half_receding, cells, normal):
                steps = cells + 1
                grid = np.array([[0, 20, 0] + a * across + b * receding
                                 for b in np.linspace(-half_receding, half_receding, steps)
                                 for a in np.linspace(-half_across, half_across, steps)])
                faces = []
                for r in range(cells):
                    for c in range(cells):
                        i = r * steps + c
                        j, k, m = i + 1, i + steps, i + steps + 1
                        faces += [[i, j, m], [i, m, k]] if (r + c) % 2 else [[i, j, k], [j, m, k]]
                faces = np.array(faces)
                a, b, c = grid[faces[0]]
                return grid, (faces if np.dot(np.cross(b - a, c - a), normal) > 0 else faces[:, ::-1])

            for angle in (3, 5):
                facing = (-math.sin(math.radians(angle)) * forward
                          + math.cos(math.radians(angle)) * np.cross(across, forward))
                receding = np.cross(facing, across)
                red.set_indexed(*plane(receding, 1.5, 1, 1, facing))
                blue_points, blue_faces = plane(receding, 1.7, 1.2, 3, -facing)
                blue.set_indexed(blue_points + facing * 1e-6, blue_faces)
                low, high = blue_points.min(axis=0) - .5, blue_points.max(axis=0) + .5
                js(box, f'limits = {json.dumps([*low.tolist(), *high.tolist()])}')
                inner = [([0, 20, 0] + a * across + b * receding).tolist()
                         for a in (-1.2, -.6, 0, .6, 1.2) for b in (-.7, 0, .7)]
                for step in range(16):
                    pose = dict(grazing, position=(np.array([0, 20, 0]) - forward * (6 + step * .00025)).tolist())
                    js(view, 'cameraState = ' + json.dumps(pose))
                    host.grab()
                    image = pixels(host.grab())
                    for world in inner:
                        colour = pixel(image, world)
                        assert colour[0] > colour[2] + 35, (angle, step, world, colour)
                capture(f'10-faccia-radente-{angle}')
            js(box, 'reset()')

            module_count, piece_count = backend.moduleCount, len(backend.contextModels)
            session.take(model.Project(), None, saved=False)
            assert not box.property('available') and not box.property('active')
            assert not host.warnings, host.warnings
            if entry == 'meridiana':
                assert commands_called == ['section_toggle', 'section_toggle', 'section_reset'], commands_called

            driver = host.rhi.driverInfo()
            summary = dict(entry=entry, qt=qt_version,
                           rhi=host.rhi.backend().name, device=bytes(driver.deviceName).decode(),
                           modules=module_count, ifc_pieces=piece_count, drag_buffer_changes=0, shadow_area=shadow_before.area,
                           unchanged_scene=True, drag_frames=len(timings), sample_pixels=samples,
                           same_mesh_pick=[near_wall, far_wall],
                           dispatch_ms_max=max(t[0] for t in timings),
                           render_readback_ms_median=float(np.median([t[1] for t in timings])))
            (destination / 'report.json').write_text(json.dumps(summary, indent=2), encoding='utf-8')
            print(json.dumps(summary))
        finally:
            host.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('destination', type=Path)
    parser.add_argument('--entry', choices=('prisma', 'meridiana'), default='prisma')
    args = parser.parse_args()
    render(args.destination, args.entry)
