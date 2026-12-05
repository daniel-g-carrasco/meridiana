"""Photos of the icons and of the optimizers' job on the real window (Daniel 22/11/2026: «portami le icone nuove su
Meridiana, e ottimizzatori e anello nei pulsanti piccoli»), the same for the branch and for the base, light and dark:
the Modelling with its bar, the Plant with an inverter with optimizers, the Settings > Appearance, and on the branch
the optimizers being changed (the ring on the small button, the row under them). No native input: the window is driven
from its backends; the project is the tests' warehouse with a SolarEdge inverter, no client's data.

    python tools/bozzetti/icone/r53_foto.py ROOT OUT [prefix]       ROOT: the checkout whose window is photographed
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
    from PySide6.QtCore import QObject, QPointF, QRect
    from _fixtures import capannone
    from meridiana import i18n
    from meridiana.app import jobs
    from meridiana.data import catalog
    from meridiana.gui.application import QuickWindow, create_app
    from meridiana.gui.capture import grab
    from quick.gestures import pump, wait_for
    create_app()
    i18n.setup('it')
    se = next(r for r in catalog.search('inverters', manufacturer='SolarEdge', limit=None) if r['model'] == 'SE50K')

    def crop(image, item, name, pad=8):
        ratio = image.devicePixelRatio()
        at = item.mapToScene(QPointF(0, 0))
        image.copy(QRect(int((at.x() - pad) * ratio), int((at.y() - pad) * ratio), int((item.width() + 2 * pad) * ratio),
                         int((item.height() + 2 * pad) * ratio))).save(str(out / f'{prefix}{name}.png'))

    def find(host, name):
        pending = [host.window.contentItem()]
        while pending:
            node = pending.pop()
            if node.objectName() == name and node.isVisible():
                return node
            pending.extend(node.childItems())
        return None

    for theme in ('light', 'dark'):
        tone = 'chiaro' if theme == 'light' else 'scuro'
        with tempfile.TemporaryDirectory() as temporary:
            host = QuickWindow(capannone(), Path(temporary), real_views=True, theme={'theme': theme})
            results, keys, _ = jobs.layout_of(host.bridge.session.project)
            host.bridge.accept_layout(0, results, keys)
            host.window.show()
            host.window.resize(1500, 900)
            host.window.setPosition(360, 120)     # away from the pointer, which is not moved: no tooltip in the photos
            pump(400)
            host.window.findChild(QObject, 'plan').fit()
            pump(300)
            grab(host.window).save(str(out / f'{prefix}modellazione-{tone}.png'))
            host.shell.trigger('phase_plant')
            plant = host.parts.controllers['plant']
            wait_for(lambda plant=plant: not plant.busy, 60)
            plant.addInverter(se)
            wait_for(lambda plant=plant: not plant.busy, 60)
            host.parts.controllers['plantActions'].openSection('inverter')
            plant.selectUnit(1)
            for _step in range(150):         # the panel made (R733: a big one may take a while)
                pump(100)
                if find(host, 'inverter-card-1') is not None:
                    break
            pump(400)
            grab(host.window).save(str(out / f'{prefix}impianto-{tone}.png'))
            card = find(host, 'inverter-card-1')
            if card is not None:
                crop(grab(host.window), card, f'impianto-scheda-{tone}')
            if hasattr(plant, 'optimizing'):
                # an optimizer chosen by hand, then «back to those Meridiana proposes» from its small button: the ring
                optimizer = next(r for r in catalog.search('optimizers', manufacturer='SolarEdge', limit=None)
                                 if r['model'] == 'S1000')
                plant.setOptimizer(0, optimizer, 2)
                wait_for(lambda plant=plant: plant.optimizing < 0 and not plant.busy, 60)
                pump(500)
                crop(grab(host.window), card, f'ottimizzatori-scelti-{tone}')
                plant.setOptimizer(0, {}, 1)
                image, seen = None, False
                for _step in range(300):
                    pump(5)
                    row, back = find(host, 'optimizers-row-1'), find(host, 'optimizers-back-1')
                    if (row is not None or (back is not None and back.property('ringed'))) and plant.optimizing >= 0:
                        image, seen = grab(host.window), True
                        break
                if image is not None and card is not None:
                    crop(image, card, f'ottimizzatori-in-corso-{tone}')
                    image.save(str(out / f'{prefix}ottimizzatori-in-corso-finestra-{tone}.png'))
                print(tone, 'row under the optimizers seen:', seen)
                wait_for(lambda plant=plant: plant.optimizing < 0 and not plant.busy, 60)
                pump(300)
                grab(host.window).save(str(out / f'{prefix}ottimizzatori-fatto-{tone}.png'))
            host.parts.controllers['filePart'].show_file('preferences:appearance')
            pump(800)
            grab(host.window).save(str(out / f'{prefix}aspetto-{tone}.png'))
            group = find(host, 'settingsIcons')
            if group is not None:
                crop(grab(host.window), group, f'aspetto-icone-{tone}')
            host.close()
            pump(200)


if __name__ == '__main__':
    main()
