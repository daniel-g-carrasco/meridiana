"""R731 sketches of the sign of a job on a command that is only a sign (Daniel 22/11/2026): the toolbar in «icons» mode,
«Choose automatically» running on the synthetic plant of 2000 modules: the job's ring around the sign (S1, chosen by
Daniel on 22/11/2026; S2, the ring in place of the sign, was made with a switch since removed), light and dark. Each photo cropped around the inverter commands and enlarged three times.

    python tools/bozzetti/segno/r731_piccoli.py OUT
"""
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / 'src'), str(ROOT / 'tests'), str(ROOT / 'tests' / 'quick')]


def main():
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    from PySide6.QtCore import QPointF, QRect, Qt
    from _fixtures import synthetic_plant
    from meridiana import i18n
    from meridiana.app import jobs
    from meridiana.gui.application import QuickWindow, create_app
    from meridiana.gui.capture import grab
    from quick.gestures import in_current_phase, pump, wait_for
    create_app()
    i18n.setup('it')
    for theme, name in (('light', 'S1-chiaro'), ('dark', 'S1-scuro')):
        with tempfile.TemporaryDirectory() as temporary:
            host = QuickWindow(synthetic_plant(80, 25), Path(temporary), real_views=True, theme={'theme': theme})
            results, keys, _ = jobs.layout_of(host.bridge.session.project)
            host.bridge.accept_layout(0, results, keys)
            host.window.setFlags(Qt.WindowType.Window | Qt.WindowType.FramelessWindowHint)
            host.window.show()
            host.window.resize(1600, 960)
            host.window.setProperty('toolbarMode', 'icons')
            pump(150)
            host.shell.trigger('phase_plant')
            plant = host.parts.controllers['plant']
            wait_for(lambda plant=plant: not plant.busy, 60)
            pending, tools = [host.window.contentItem()], []
            while pending:
                node = pending.pop()
                if node.objectName() == 'tool_inverter_auto' and node.isVisible() and in_current_phase(host.window, node):
                    tools.append(node)
                pending.extend(node.childItems())
            tool = tools[0]
            pump(200)
            plant.sizeInverters('SolarEdge')
            pump(700)
            image = grab(host.window)
            ratio = image.devicePixelRatio()
            at = tool.mapToScene(QPointF(0, 0))
            box = QRect(int((at.x() - 120) * ratio), int((at.y() - 10) * ratio), int(320 * ratio), int((tool.height() + 20) * ratio))
            crop = image.copy(box)
            crop.scaled(crop.width() * 3, crop.height() * 3, Qt.AspectRatioMode.KeepAspectRatio,
                        Qt.TransformationMode.SmoothTransformation).save(str(out / f'r731-{name}.png'))
            print(name, plant.searching, tool.property('busy'), tool.property('tip'))
            plant.cancelSearch()
            host.close()
            pump(100)


if __name__ == '__main__':
    main()
