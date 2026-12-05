"""Photos of the commands that take the approved R07 signs (Daniel 23/11/2026): Square in the Modelling, the load
Curve in the Consumption, DXF and IFC4 in the Report, light and dark, the same for the branch and for the base. No
native input: the window is driven from its backends; the project is the tests' warehouse, no client's data.

    python tools/bozzetti/icone/r07_foto.py ROOT OUT [prefix]       ROOT: the checkout whose window is photographed
"""
import sys
import tempfile
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve()
sys.path[:0] = [str(ROOT / 'src'), str(ROOT / 'tests'), str(ROOT / 'tests' / 'quick')]


def main():
    out = Path(sys.argv[2])
    prefix = sys.argv[3] if len(sys.argv) > 3 else ''
    out.mkdir(parents=True, exist_ok=True)
    import _setup  # noqa: F401  the tests' home: nothing of the user's profile is read or written
    from _fixtures import capannone
    from meridiana import i18n
    from meridiana.gui.application import QuickWindow, create_app
    from meridiana.gui.capture import grab
    from quick.gestures import pump
    create_app()
    i18n.setup('it')
    for theme in ('light', 'dark'):
        tone = 'chiaro' if theme == 'light' else 'scuro'
        with tempfile.TemporaryDirectory() as temporary:
            host = QuickWindow(capannone(), Path(temporary), real_views=True, theme={'theme': theme})
            host.window.show()
            host.window.resize(1500, 900)
            host.window.setPosition(360, 120)     # away from the pointer, which is not moved: no tooltip in the photos
            pump(600)
            grab(host.window).save(str(out / f'{prefix}modellazione-{tone}.png'))
            for phase, name in (('phase_consumption', 'consumi'), ('phase_report', 'relazione')):
                host.shell.trigger(phase)
                pump(800)
                grab(host.window).save(str(out / f'{prefix}{name}-{tone}.png'))
            host.close()
            pump(200)


if __name__ == '__main__':
    main()
