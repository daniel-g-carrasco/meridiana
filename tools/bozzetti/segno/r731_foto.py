"""R731 sketches (22/11/2026): the real window with «Choose automatically» running on a synthetic plant of 2000 modules,
photographed in the form of the sign of a job that Daniel chose (B, 22/11/2026): the row of the status bar's one bar,
and the same row under the command that started the job; sketch A (the status bar's row only) was made with a switch
since removed. No client data (tests/_fixtures.synthetic_plant).

    python tools/bozzetti/segno/r731_foto.py OUT [--at-ms 700] [--platform offscreen]
"""
import argparse
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / 'src'), str(ROOT / 'tests'), str(ROOT / 'tests' / 'quick')]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('out', type=Path)
    ap.add_argument('--at-ms', type=int, default=700)
    ap.add_argument('--width', type=int, default=1600)
    ap.add_argument('--height', type=int, default=960)
    args = ap.parse_args()
    from PySide6.QtCore import Qt
    from _fixtures import synthetic_plant
    from meridiana.app import jobs
    from meridiana.gui.application import QuickWindow, create_app
    from meridiana.gui.capture import grab
    from quick.gestures import pump, wait_for
    from meridiana import i18n
    create_app()
    i18n.setup('it')
    args.out.mkdir(parents=True, exist_ok=True)
    for form in ('B',):
        with tempfile.TemporaryDirectory() as temporary:
            host = QuickWindow(synthetic_plant(80, 25), Path(temporary), real_views=True, theme={'theme': 'light'})
            results, keys, _ = jobs.layout_of(host.bridge.session.project)
            host.bridge.accept_layout(0, results, keys)
            host.window.setFlags(Qt.WindowType.Window | Qt.WindowType.FramelessWindowHint)
            host.window.show()
            host.window.resize(args.width, args.height)
            pump(150)
            host.shell.trigger('phase_plant')
            plant = host.parts.controllers['plant']
            wait_for(lambda plant=plant: not plant.busy, 60)
            host.parts.controllers['plantActions'].openSection('inverter')
            work = host.parts.controllers['work']
            pump(300)
            plant.sizeInverters('SolarEdge')
            pump(args.at_ms)
            image = grab(host.window)
            image.save(str(args.out / f'r731-{form}.png'))
            print(form, 'searching' if plant.searching else 'ended', [r['title'] for r in work.rows])
            plant.cancelSearch()
            host.close()
            pump(100)


if __name__ == '__main__':
    main()
