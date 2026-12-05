"""stringhe_3d_foto.py (22/11/2026, R730): photographs of the strings in the 3D as the program draws them, by Meridiana's
own 3D view (gui/backend/scene_host.SceneWindow, Direct3D 11) on a synthetic east-west plant whose strings cross from
one half of a ridge to the other and from one ridge to the next, with ends of different strings on modules side by
side. Views: grazing, high, from the east, from the west, and close to two ends that meet. With the sources of
another copy on PYTHONPATH it photographs that one (the «before»); the measures (crossings, clearance, time) need
string_routes.

    python tools/stringhe_3d_foto.py <out folder> [--views radente alta est ovest vicino] [--prefix dopo]

The window opens on the second screen when there is one, almost transparent; nothing of the user's is read or written.
"""
import argparse
import json
import math
import os
from pathlib import Path
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [os.environ.get('MERIDIANA_SRC') or str(ROOT / 'src'), str(ROOT / 'tests')]  # another copy: the «before»

VIEWS = {'radente': (215, -8, .62), 'alta': (200, -50, .75), 'est': (270, -20, .7), 'ovest': (90, -20, .7),
         'vicino': (215, -35, .12)}


def plant():
    from _fixtures import east_west_strings
    return east_west_strings()


def qmul(a, b):
    return (a[0]*b[0]-a[1]*b[1]-a[2]*b[2]-a[3]*b[3], a[0]*b[1]+a[1]*b[0]+a[2]*b[3]-a[3]*b[2],
            a[0]*b[2]-a[1]*b[3]+a[2]*b[0]+a[3]*b[1], a[0]*b[3]+a[1]*b[2]-a[2]*b[1]+a[3]*b[0])


def axis_angle(axis, deg):
    h = math.radians(deg) / 2
    return (math.cos(h),) + tuple(v * math.sin(h) for v in axis)


def look(bearing, elevation):
    """CameraMath.look."""
    return qmul(axis_angle((0, 1, 0), -bearing), axis_angle((1, 0, 0), elevation))


def rotate(q, v):
    return qmul(qmul(q, (0,) + tuple(v)), (q[0], -q[1], -q[2], -q[3]))[1:]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('out', type=Path)
    ap.add_argument('--views', nargs='*', default=list(VIEWS))
    ap.add_argument('--prefix', default='dopo')
    ap.add_argument('--width', type=int, default=1100)
    ap.add_argument('--height', type=int, default=760)
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    os.environ['QML_DISABLE_DISK_CACHE'] = '1'
    from PySide6.QtGui import QGuiApplication
    from PySide6.QtQml import QQmlExpression, QQmlEngine
    from PySide6.QtQuick import QQuickWindow, QSGRendererInterface
    from PySide6.QtQuickControls2 import QQuickStyle

    from meridiana import i18n
    from meridiana.app import jobs
    from meridiana.app.session import ProjectSession
    from meridiana.core.geometry import mesh
    from meridiana.gui.backend.scene_host import SceneWindow
    from quick.gestures import pump, wait_for
    QQuickWindow.setGraphicsApi(QSGRendererInterface.GraphicsApi.Direct3D11)
    QQuickStyle.setStyle('Basic')
    app = QGuiApplication([])
    i18n.setup('it')
    session = ProjectSession(plant())
    results, keys, _ = jobs.layout_of(session.project, {})
    session.layout_done(session.generation, results, keys)
    good = session.good_results()
    summary = {'shots': []}
    try:
        from meridiana.app.view import string_routes as sr
    except ImportError:
        sr = None
    if sr is not None:
        started = time.perf_counter()
        made = sr.scene(session.project, good)
        summary['scene_ms'] = round((time.perf_counter() - started) * 1000, 1)
        routes, faces = sr.routes(session.project, good)
        summary.update(strings=len(routes), legs=sum(len(r.legs) for r in routes), jumps=sum(sum(r.jump) for r in routes),
                       crossings=sr.crossings(routes, faces), **sr.clearance(routes), lines=len(made['lines']))
    # the close view: where the last module of the first string and the first of the second meet
    runs = session.project.energy['strings']['runs']
    where = {(sfid, m.key): m for sfid, r in good.items() for m in r.modules}
    ends = [where[tuple(runs[0]['modules'][-1].split('/', 1))], where[tuple(runs[1]['modules'][0].split('/', 1))]]
    close = [sum(v) / 2 for v in zip(*(mesh.to_qt(m.centre[0], m.centre[1], m.z) for m in ends), strict=True)]
    with tempfile.TemporaryDirectory(prefix='meridiana-r730-', ignore_cleanup_errors=True) as cache:
        host = SceneWindow(session, Path(cache), args.width, args.height)
        screens = QGuiApplication.screens()
        other = [s for s in screens if s != QGuiApplication.primaryScreen()]
        place = (other or screens)[0].availableGeometry()
        host.window.setPosition(place.x() + 40, place.y() + 40)
        host.window.setOpacity(0.02)
        host.window.show()
        backend, view = host.backend, host.view
        pump(2500)
        backend.setPhase('plant')
        wait_for(lambda: backend.stringsShown, 30)
        pump(500)

        def expr(text):
            e = QQmlExpression(QQmlEngine.contextForObject(view), view, text)
            value = e.evaluate()
            value = value[0] if isinstance(value, tuple) else value
            if e.hasError():
                raise RuntimeError(e.error().toString())
            return value
        for vname in args.views:
            bearing, elevation, zoom = VIEWS[vname]
            expr('fitScene()')
            pump(1200)
            state = json.loads(expr('JSON.stringify(cameraState)'))
            q = look(bearing, elevation)
            f = rotate(q, (0, 0, -1))
            target = close if vname == 'vicino' else [17.0, 8.4, -10.0]      # Qt axes
            dist = math.dist(state['position'], state['target']) * zoom
            state.update(target=target, rotation=list(q), position=[t - fi * dist for t, fi in zip(target, f, strict=True)])
            for _ in range(2):                       # the second after the fit's flight has surely ended
                expr('cameraState = JSON.parse(' + json.dumps(json.dumps(state)) + ')')
                pump(600)
            frames = []
            for _ in range(3):                       # the same picture three times: the view is steady
                started = time.perf_counter()
                frames.append(host.window.grabWindow())
                summary.setdefault('grab_ms', []).append(round((time.perf_counter() - started) * 1000, 1))
            path = args.out / f'{args.prefix}-{vname}.png'
            frames[-1].save(str(path))
            summary['shots'].append(path.name)
            print(path, flush=True)
        (args.out / f'{args.prefix}.json').write_text(json.dumps(summary, indent=2), encoding='utf-8')
        print(json.dumps(summary), flush=True)
        host.close()
        app.processEvents()
    return 0 if summary.get('crossings', 0) == 0 else 1


if __name__ == '__main__':
    raise SystemExit(main())
