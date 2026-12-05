"""Real-window acceptance check. Run each host separately with PYTHONPATH=src;tests."""
import argparse
import json
import math
import os
import tempfile
import time
from pathlib import Path

os.environ.setdefault('QSG_RENDER_LOOP', 'basic')

import numpy as np
from PySide6 import __version__
from PySide6.QtCore import QCoreApplication, QEvent, QObject, QPointF, Qt, QUrl
from PySide6.QtGui import QKeyEvent, QMouseEvent
from PySide6.QtQml import QQmlApplicationEngine, QQmlComponent
from PySide6.QtQuickControls2 import QQuickStyle
from PySide6.QtWidgets import QApplication

from meridiana import i18n
from meridiana.app.exchange import ifc_import, ifc_worker
from meridiana.app.session import ProjectSession
from meridiana.core.model.model import Project
from meridiana.gui.backend import scene_host
from meridiana.gui.backend.tokens import install_theme
from meridiana.gui import translator
from nucleo.test_ifc_inspection import floors
from quick.vista3d._fidelity_support import click, data, js, pixels


def wait(app, predicate, timeout=30):
    until = time.monotonic() + timeout
    while time.monotonic() < until:
        app.processEvents()
        if predicate():
            return
        time.sleep(.015)  # wait: between two looks at the condition of a real window's check
    raise AssertionError('Timed out waiting for ' + str(predicate))


def render(args):
    QQuickStyle.setStyle('Basic')
    app = QApplication([])
    i18n.setup('it')
    translator.install(app, i18n.qt_catalogue())
    directory = Path(args.output)
    directory.mkdir(parents=True, exist_ok=False)
    with tempfile.TemporaryDirectory(prefix='prisma-test-') as folder:
        cache = Path(folder)
        names = ('West',) if args.oriented else ('West', 'East')
        paths = [cache / (name+'.ifc') for name in names]
        for i, path in enumerate(paths):
            floors(path, east=10000+i*12000)
            if args.oriented:
                text = path.read_text(encoding='utf-8')
                text = (text.replace('#6=IFCDIRECTION', '#206=IFCDIRECTION((0.45,0.,0.893028554975));\n#6=IFCDIRECTION')
                        .replace('#31=IFCAXIS2PLACEMENT3D(#30,#6,#7)', '#31=IFCAXIS2PLACEMENT3D(#30,#206,#7)')
                        .replace('#131=IFCAXIS2PLACEMENT3D(#130,#6,#7)', '#131=IFCAXIS2PLACEMENT3D(#130,#206,#7)')
                        .replace('#137=IFCSLAB', '#140=IFCCOLOURRGB($,0.9,0.15,0.1);\n'
                                 '#141=IFCSURFACESTYLERENDERING(#140,0.,$,$,$,$,$,$,.NOTDEFINED.);\n'
                                 '#142=IFCSURFACESTYLE($,.BOTH.,(#141));\n'
                                 '#143=IFCEXTRUDEDAREASOLID(#33,#5,#6,500.);\n'
                                 '#144=IFCSTYLEDITEM(#143,(#142),$);\n'
                                 "#145=IFCSHAPEREPRESENTATION(#8,'Body','SweptSolid',(#143));\n"
                                 '#146=IFCPRODUCTDEFINITIONSHAPE($,$,(#145));\n#137=IFCSLAB')
                        .replace('#132,#36', '#132,#146').replace('#40,0.5', '#40,0.'))
                path.write_text(text, encoding='utf-8')
        if args.revit:
            paths = [Path(args.revit)]
        session = ProjectSession(Project(name='IFC'))
        if args.host == 'meridiana':
            for i, path in enumerate(paths):
                found = ifc_worker.read(str(path), 'direct', lambda *_: None, None, str(cache/'ifc'))
                plan = ifc_import.plan(found, session.project, 'origin', source_name=path.name, at=(i*12., 0.))
                assert ifc_import.apply(session.project, plan), (plan.taken, found.keys())
        if args.host == 'prisma':
            host = scene_host.SceneWindow(session, cache/'scene', title='Prisma')
            engine, window, scene, theme, warnings = host.engine, host.window, host.backend, host.theme, host.warnings
            host.view.setProperty('ifcViewer', True)
        else:
            engine = QQmlApplicationEngine()
            warnings = []
            engine.warnings.connect(lambda errors: warnings.extend(e.toString() for e in errors))
            scene = scene_host.install(engine, session, cache/'scene')
            theme = install_theme(engine, {'theme': 'light'})
            source = ('import QtQuick\nimport QtQuick.Window\nWindow { property Item view: viewport.item; '
                      'Loader { id: viewport; source: "Meridiana/Shell/View3DHost.qml"; anchors.fill: parent } }')
            component = QQmlComponent(engine)
            component.setData(source.encode(), QUrl.fromLocalFile(str(scene_host.QML_ROOT / 'TestInspection.qml')))
            window = component.create()
            assert window, [e.toString() for e in component.errors()]
        screen = app.screens()[args.screen]
        window.setFlags(window.flags() | Qt.WindowType.WindowDoesNotAcceptFocus | Qt.WindowType.WindowTransparentForInput)
        window.setScreen(screen)
        window.setGeometry(screen.geometry().x()+36, screen.geometry().y()+42, 1000, 660)
        window.setOpacity(.02)
        window.show()
        view = window.property('view')
        def button(name):
            item = view.findChild(QObject, name)
            assert item and item.isVisible(), name
            pos = item.mapToScene(QPointF(item.width()/2, item.height()/2))
            click(window, *pos.toTuple())
            app.processEvents()
        try:
            if args.host == 'prisma':
                for path in paths:
                    scene.inspector.openFile(QUrl.fromLocalFile(str(path)))
            wait(app, lambda: len({e['file'] for e in scene._context}) == len(paths), 90)
            wait(app, lambda: not scene.inspector.loading and window.isExposed())
            started = time.monotonic()
            wait(app, lambda: time.monotonic() - started > .35)
            window.grabWindow()
            if args.host == 'meridiana':
                button('inspectIfc')
            assert view.property('inspectIfc'), warnings
            orthographic = data(view, 'cameraState.ortho')
            button('sceneParallel')
            assert data(view, 'cameraState.ortho') != orthographic, (orthographic, warnings)
            button('sceneFit')
            before = data(view, 'cameraState.position')
            button('sceneZoomIn')
            wait(app, lambda: data(view, 'cameraState.position') != before)
            button('sceneFit')
            wait(app, lambda: window.isExposed())
            def settle():
                start = time.monotonic()
                wait(app, lambda: time.monotonic() - start > .28)
                window.grabWindow()
            def select_point(x, y):
                click(window, x, y)
                app.processEvents()
                return scene.inspector.selected
            def photograph(name):
                image = window.grabWindow()
                assert not image.isNull() and image.save(str(directory/(name+'.png')))
            report = dict(host=args.host, qt=__version__, screen=screen.name(),
                          renderer=window.rendererInterface().graphicsApi().name, picks=[])
            if args.oriented:
                report.update(oriented_section(app, window, view, scene, session, button, select_point, settle, photograph))
            elif args.revit:
                settle()
                # Native coordinates of a visible original IFC triangle at the clicked pixel.
                def wanted(selected):
                    return bool(selected and (not args.target_guid or selected['reference']['globalId'] == args.target_guid)
                                and any(' · ' in row[0] for row in selected['rows']))
                for y in range(130, 510, 27):
                    for x in range(290, 780, 28):
                        picked = select_point(x, y)
                        if wanted(picked):
                            break
                    else:
                        continue
                    break
                assert wanted(picked), scene.error
                ref = picked['reference']
                import ifcopenshell
                import ifcopenshell.geom
                import ifcopenshell.util.element
                import ifcopenshell.util.shape
                source_model = ifcopenshell.open(str(paths[0]))
                element = source_model.by_id(ref['step'])
                assert element.GlobalId == ref['globalId'] and element.Name == picked['title']
                psets = ifcopenshell.util.element.get_psets(element)
                common = [(name, prop) for name, props in psets.items() for prop, val in props.items()
                          if [f'{name} · {prop}', str(val)] in picked['rows'] and prop != 'id']
                assert common, (element, picked)
                settings = ifcopenshell.geom.settings()
                settings.set('use-world-coords', True)
                shape = ifcopenshell.geom.create_shape(settings, element)
                v = ifcopenshell.util.shape.get_vertices(shape.geometry)
                f = ifcopenshell.util.shape.get_faces(shape.geometry)
                from shapely.geometry import Point, Polygon
                pos = np.array(picked['sourcePoint'])
                # Distance to the exported triangles, independently tessellated by IfcOpenShell.
                errors = []
                for triangle in v[f]:
                    normal = np.cross(triangle[1]-triangle[0], triangle[2]-triangle[0])
                    length = np.linalg.norm(normal)
                    if length < 1.e-12:
                        continue
                    normal /= length
                    delta = float((pos-triangle[0]) @ normal)
                    keep = [k for k in range(3) if k != np.argmax(abs(normal))]
                    if Polygon(triangle[:, keep]).buffer(1.e-5).covers(Point((pos-delta*normal)[keep])):
                        errors.append(abs(delta))
                assert errors and min(errors) < .002, (pos, min(errors, default=None))
                report.update(schema=source_model.schema, exporter=source_model.header.file_name.preprocessor_version,
                              matching_properties=common, matched_surface_error_m=min(errors), ifcopenshell=ifcopenshell.version)
                report['picks'].append(picked)
                photograph('revit-properties')
            else:
                def spot(path, expected):
                    e = next(e for e in scene._context if e['file'] == path.name)
                    # The fixtures' two slabs share a colour and XY centre.
                    layer_centre = np.array(e['position'])
                    state = dict(position=(layer_centre+[0., 12., 0.]).tolist(), target=layer_centre.tolist(),
                                 rotation=[math.sqrt(.5), -math.sqrt(.5), 0., 0.], fov=60, ortho=True)
                    js(view, 'userMoved=true; cameraState='+json.dumps(state))
                    settle()
                    x,y = data(view, 'projectPoint('+json.dumps(layer_centre.tolist())+')')
                    picked = select_point(x, y)
                    assert picked and picked['reference']['step'] == expected, (path, expected, picked, data(view, f'hitAt({x},{y})'), warnings)
                    assert view.findChild(QObject, 'ifcProperties').isVisible()
                    return picked
                top = spot(paths[0], 137)
                photograph('upper')
                button('sectionToggle')
                assert data(view,'sectionBox.active')
                e = next(e for e in scene._context if e['file'] == paths[0].name)
                limits = e['position'][1]
                bounds = data(view, 'sectionBox.limits')
                target = np.array([(bounds[0]+bounds[3])/2, bounds[4], (bounds[2]+bounds[5])/2])
                angle = math.radians(35)
                state = dict(position=(target+[0., 12*math.sin(angle), 12*math.cos(angle)]).tolist(),
                             target=target.tolist(), rotation=[math.cos(angle/2), -math.sin(angle/2), 0., 0.],
                             fov=60, ortho=True)
                js(view, 'cameraState='+json.dumps(state))
                settle()
                def visual(item):
                    if item.objectName() == 'sectionFace4':
                        return item
                    return next((found for child in item.childItems() if (found := visual(child))), None)
                handle = visual(view)
                assert handle and handle.property('usable')
                start = np.array(handle.mapToScene(QPointF(handle.width()/2, handle.height()/2)).toTuple())
                world = data(handle, 'world')
                world[1] = limits
                end = start + np.array(data(view, f'projectPoint({world})')) - data(handle, 'projected')
                left, none = Qt.MouseButton.LeftButton, Qt.MouseButton.NoButton
                for kind, xy, event_button, buttons in (
                    (QEvent.Type.MouseButtonPress, start, left, left),
                    (QEvent.Type.MouseMove, end, none, left),
                    (QEvent.Type.MouseButtonRelease, end, left, none),
                ):
                    point = QPointF(*xy)
                    QCoreApplication.sendEvent(window, QMouseEvent(kind, point, point, point, event_button,
                                                                 buttons, Qt.KeyboardModifier.NoModifier))
                assert abs(data(view, 'sectionBox.limits[4]') - limits) < .05
                report['upper_face_drag_m'] = bounds[4] - data(view, 'sectionBox.limits[4]')
                lower = spot(paths[0], 37)
                assert ['Pset_Test · Code','L-04'] in lower['rows']
                assert ['Qto_Test · Height','500.0'] in lower['rows']
                photograph('lower-section')
                other = spot(paths[1], 37)
                assert lower['reference']['step'] == other['reference']['step']
                assert lower['reference']['source'] != other['reference']['source']
                assert lower['reference']['instance'] != other['reference']['instance']
                report['picks'] = [top, lower, other]
                photograph('second-source')
            assert not warnings, warnings
            (directory/'result.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
            print(report['renderer'], args.host, [p['title'] for p in report['picks']], flush=True)
        except AssertionError:
            if warnings:
                print('\n'.join(warnings), flush=True)
            raise
        finally:
            if args.host == 'prisma':
                host.close()
            else:
                window.close()
                scene.close()
                window.deleteLater()
                engine.deleteLater()
            QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)
            del theme


def oriented_section(app, window, view, scene, session, button, select, settle, photograph):
    def visual(item, name):
        if item.objectName() == name:
            return item
        return next((found for child in item.childItems() if (found := visual(child, name))), None)

    def drag(start, end, *, cancel=False, face=None):
        left, none = Qt.MouseButton.LeftButton, Qt.MouseButton.NoButton
        for kind, xy, event_button, buttons in (
            (QEvent.Type.MouseButtonPress, start, left, left),
            (QEvent.Type.MouseMove, end, none, left),
        ):
            point = QPointF(*xy)
            QCoreApplication.sendEvent(window, QMouseEvent(kind, point, point, point, event_button,
                                                         buttons, Qt.KeyboardModifier.NoModifier))
            if face is not None and kind == QEvent.Type.MouseButtonPress:
                gesture = data(view, 'sectionBox.gesture')
                assert gesture and gesture['face'] == face, (start, gesture, face)
        if cancel:
            event = QKeyEvent(QEvent.Type.KeyPress, Qt.Key.Key_Escape, Qt.KeyboardModifier.NoModifier)
            QCoreApplication.sendEvent(window, event)
        point = QPointF(*end)
        QCoreApplication.sendEvent(window, QMouseEvent(QEvent.Type.MouseButtonRelease, point, point, point, left,
                                                     none, Qt.KeyboardModifier.NoModifier))
        app.processEvents()

    button('sectionToggle')
    assert data(view, 'sectionBox.active')
    entry = next(e for e in scene._context if e['file'] == 'West.ifc' and 137 in e['geometry'].ifc_index.ids)
    index = entry['geometry'].ifc_index
    point = np.asarray(entry['position']) + (index.vertices.min(axis=0) + index.vertices.max(axis=0)) / 2
    angle = math.radians(47)
    state = dict(position=(point+[0., 9*math.sin(angle), 9*math.cos(angle)]).tolist(),
                 target=point.tolist(), rotation=[math.cos(angle/2), -math.sin(angle/2), 0., 0.],
                 fov=60, ortho=False)
    js(view, 'userMoved=true; cameraState='+json.dumps(state))
    settle()
    at = data(view, f'projectPoint({point.tolist()})')
    before = select(*at)
    assert before['reference']['step'] == 137, before
    model_before = session.photo(), scene.rebuilds
    camera = data(view, 'cameraState')

    button('sectionRotate')
    frame = data(view, 'sectionBox.frame')
    centre = data(view, 'sectionBox.centre()')
    size = data(view, 'sectionBox.limits')
    drag((440, 420), (526, 471), cancel=True)
    assert data(view, 'sectionBox.frame') == frame
    button('sectionRotate')
    drag((440, 420), (526, 471))
    assert data(view, 'sectionBox.frame') != frame
    assert np.allclose(data(view, 'sectionBox.centre()'), centre)
    assert data(view, 'sectionBox.limits') == size
    assert data(view, 'cameraState') == camera
    assert select(*at)['reference']['step'] == 137
    button('sectionReset')
    assert data(view, 'sectionBox.frame') == frame

    def pixel():
        # Take a sample beside the selection marker on the same slab.
        image = window.grabWindow()
        x, y = (int(v * image.devicePixelRatio()) for v in (at[0] + 18, at[1]))
        return pixels(image)[y, x, :3].astype(int)

    photograph('before-alignment')
    red = pixel()
    button('sectionAlign')
    click(window, 810, 180)  # empty background leaves the tool ready
    assert view.findChild(QObject, 'sectionAlign').property('checked')
    click(window, *at)
    app.processEvents()
    assert not view.findChild(QObject, 'sectionAlign').property('checked')
    assert scene.inspector.selected == before and data(view, 'cameraState') == camera
    frame = data(view, 'sectionBox.frame')
    axes = np.array(frame['axes'])
    expected = np.array([.45, .893028554975, 0.])
    axis = int(np.argmax(abs(axes @ expected)))
    assert abs(axes[axis] @ expected) > .99999, (axes, expected)
    assert np.allclose(axes @ axes.T, np.eye(3))
    assert select(*at)['reference']['step'] == 137
    limits = np.array(data(view, 'sectionBox.limits'))
    face = axis + (3 if axes[axis] @ expected > 0 else 0)
    assert abs((np.array(before['scenePoint']) - frame['origin']) @ axes[axis] - limits[face]) < .001
    handle = visual(view, f'sectionFace{face}')
    assert handle.property('usable')
    start = np.array(handle.mapToScene(QPointF(handle.width()/2, handle.height()/2)).toTuple())
    end_world = np.array(data(handle, 'world')) - .7 * expected
    end = start + np.array(data(view, f'projectPoint({end_world.tolist()})')) - data(handle, 'projected')
    drag(start, end, face=face)
    delta = np.array(data(view, 'sectionBox.limits')) - limits
    assert abs(abs(delta[face]) - .7) < .015 and np.count_nonzero(delta) == 1, delta
    settle()
    lower = select(*at)
    assert lower['reference']['step'] == 37, lower
    photograph('after-drag')
    blue = pixel()
    assert red[0] > red[2] + 25 and blue[2] > blue[0] + 25, (red, blue)
    assert data(view, 'cameraState') == camera
    inspect = view.findChild(QObject, 'inspectIfc')
    if inspect.isVisible():
        button('sectionReset')
        button('inspectIfc')
        assert not data(view, 'inspectIfc')
        button('sectionAlign')
        settle()
        click(window, *at)
        assert data(view, 'sectionBox.oriented')
        assert not scene.inspector.selected
        assert data(view, 'cameraState') == camera
    assert (session.photo(), scene.rebuilds) == model_before
    return dict(picks=[before, lower], aligned_axis=axes[axis].tolist(),
                face_drag_m=float(delta[face]), before_rgb=red.tolist(), after_rgb=blue.tolist())


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('host', choices=('meridiana','prisma'))
    parser.add_argument('output')
    parser.add_argument('--screen', type=int, required=True)
    fixture = parser.add_mutually_exclusive_group()
    fixture.add_argument('--revit')
    fixture.add_argument('--oriented', action='store_true')
    parser.add_argument('--target-guid')
    render(parser.parse_args())
