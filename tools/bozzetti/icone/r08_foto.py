"""Photos of the R08 signs on the real window's bars (Daniel 23/11/2026): the Modelling's bar (Building, Pitch, Canopy,
Square) and the plan's Ortho during a real drawing gesture (a building's first side drawn, the pointer on the second),
the Report's Export bar (DOC, DXF, IFC4, CSV), light and dark, Thin and Normal stroke. No native input outside the
window: the window is driven from its backends and its own events; the project is the tests' warehouse, no client's
data.

    python tools/bozzetti/icone/r08_foto.py ROOT OUT [prefix]       ROOT: the checkout whose window is photographed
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
    from PySide6.QtCore import QObject, QPointF, Qt
    from PySide6.QtTest import QTest
    from _fixtures import capannone
    from meridiana import i18n
    from meridiana.gui.application import QuickWindow, create_app
    from meridiana.gui.capture import grab
    from quick.gestures import pump
    create_app()
    i18n.setup('it')
    for theme in ('light', 'dark'):
        for stroke in ('light', 'regular'):
            tone = ('chiaro' if theme == 'light' else 'scuro') + ('-sottile' if stroke == 'light' else '-normale')
            with tempfile.TemporaryDirectory() as temporary:
                host = QuickWindow(capannone(), Path(temporary), theme={'theme': theme, 'iconStroke': stroke},
                                   real_views=True)
                host.window.show()
                host.window.resize(1500, 900)
                pump(800)
                grab(host.window).save(str(out / f'{prefix}modellazione-{tone}.png'))
                # the real gesture: the building tool, Ortho on, a first side drawn, the pointer on the second
                plan = host.window.findChild(QObject, 'plan')
                controller = host.plan
                controller.setTool('building')
                if not controller.orthoEnabled:
                    controller.viewAction('ortho')
                pump(200)
                at = plan.mapToScene(QPointF(plan.width() * 0.35, plan.height() * 0.6))
                for dx, dy in ((0, 0), (220, 0)):
                    p = (at + QPointF(dx, dy)).toPoint()
                    QTest.mouseMove(host.window, p)
                    pump(60)
                    QTest.mouseClick(host.window, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, p)
                    pump(120)
                QTest.mouseMove(host.window, (at + QPointF(232, -150)).toPoint())
                pump(400)
                grab(host.window).save(str(out / f'{prefix}disegno-orto-{tone}.png'))
                QTest.keyClick(host.window, Qt.Key.Key_Escape)
                pump(200)
                host.shell.trigger('phase_report')
                pump(900)
                grab(host.window).save(str(out / f'{prefix}relazione-{tone}.png'))
                host.close()
                pump(200)


if __name__ == '__main__':
    main()
