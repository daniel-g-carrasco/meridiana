"""R731 acceptance on the real window (platform «windows», on the Dell screen when there is one): «Choose automatically»
on the synthetic plant of 2000 modules, started by the program (no real input). Measured from the window's own frames
(frameSwapped): when the job's row is shown in the status bar and under the command, the longest gap between two frames
while the search runs, and after it. A photo at 0,7 s.

    python tools/bozzetti/segno/r731_collaudo.py OUT
"""
import json
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / 'src'), str(ROOT / 'tests'), str(ROOT / 'tests' / 'quick')]


def main():
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    from PySide6.QtGui import QGuiApplication
    from _fixtures import synthetic_plant
    from meridiana import i18n
    from meridiana.app import jobs
    from meridiana.gui.application import QuickWindow, create_app
    from meridiana.gui.capture import grab
    from quick.gestures import in_current_phase, pump, wait_for
    create_app()
    i18n.setup('it')
    screens = QGuiApplication.screens()
    screen = next((s for s in screens if 'dell' in (s.manufacturer() + s.model() + s.name()).lower()), screens[-1])
    folder = tempfile.mkdtemp()
    host = QuickWindow(synthetic_plant(80, 25), Path(folder), real_views=True, theme={'theme': 'light'})
    results, keys, _ = jobs.layout_of(host.bridge.session.project)
    host.bridge.accept_layout(0, results, keys)
    win = host.window
    win.setScreen(screen)
    geo = screen.availableGeometry()
    win.setGeometry(geo.x() + 40, geo.y() + 40, min(1600, geo.width() - 80), min(960, geo.height() - 80))
    win.show()
    pump(400)
    host.shell.trigger('phase_plant')
    plant = host.parts.controllers['plant']
    wait_for(lambda: not plant.busy, 60)
    host.parts.controllers['plantActions'].openSection('inverter')

    # the items looked for once, before the start: walking the whole tree at each look held the window (measured);
    # the panel's section is made in pieces (M.WholeLoader): the start waits for its command to be there and shown
    def look():
        found = {}
        pending = [win.contentItem()]
        while pending:
            node = pending.pop()
            if (node.objectName() in ('statusProgress', 'plant-sizing-row', 'plant-inverter-auto')
                    and in_current_phase(win, node)):
                found.setdefault(node.objectName(), []).append(node)
            pending.extend(node.childItems())
        return found
    wait_for(lambda: any(n.isVisible() for n in look().get('plant-inverter-auto', ())), 30)
    # on the 4K window the panel's sections are drawn well after their items exist (its own loading thread, the
    # family of R625): the start waits for it, so that the photo shows the command and its row
    pump(6000)
    found = look()
    grab(win).save(str(out / 'r731-collaudo-prima.png'))

    def visible(name):
        return any(node.isVisible() for node in found.get(name, ()))

    frames, seen = [], {}
    win.frameSwapped.connect(lambda: frames.append(time.perf_counter()))
    work = host.parts.controllers['work']
    # a watch: when the window has drawn nothing for 0,4 s, the window thread's stack, once per stop (what holds it)
    import threading
    import traceback
    main_id, stops, watching = threading.get_ident(), [], [True]

    def watch():
        told = 0.0
        while watching[0]:
            time.sleep(0.05)
            last = frames[-1] if frames else start
            if time.perf_counter() - last > 0.4 and last != told:
                told = last
                frame = sys._current_frames().get(main_id)
                stops.append(''.join(traceback.format_stack(frame)[-14:]) if frame else '')
    start = time.perf_counter()
    threading.Thread(target=watch, daemon=True).start()
    plant.sizeInverters('SolarEdge')
    photo, ended_at, shot = None, None, (0.0, 0.0)
    while plant.searching or time.perf_counter() - start < 1.0:
        pump(5)
        now = time.perf_counter() - start
        for name in ('statusProgress', 'plant-sizing-row'):
            if name not in seen and visible(name):
                seen[name] = round(now, 3)
        if photo is None and now >= 0.7:
            took = time.perf_counter()
            photo = grab(win)           # saved at the end; the grab's own time is left out of the gaps (`shot`)
            shot = (took, time.perf_counter())
        if ended_at is None and not plant.searching:
            ended_at = round(now, 3)
        if now > 60:
            break
    ended = time.perf_counter() - start
    pump(2500)
    watching[0] = False
    grab(win).save(str(out / 'r731-collaudo-dopo.png'))
    after_found = look()
    (out / 'r731-collaudo-stops.txt').write_text('\n=====\n'.join(stops), encoding='utf-8')
    photo.save(str(out / 'r731-collaudo.png'))
    gaps = [(round(b - start, 3), round((b - a) * 1000, 1)) for a, b in zip(frames, frames[1:], strict=False)
            if not (a <= shot[1] and b >= shot[0])]
    during = [g for g in gaps if g[0] <= ended]
    after = [g for g in gaps if g[0] > ended]
    report = dict(screen=screen.name() + ' ' + screen.model(), platform=QGuiApplication.platformName(),
                  rows=[r['title'] for r in work.rows], sign_s=seen, search_s=round(ended, 3),
                  frames=len(frames), longest_gap_during_ms=max((g[1] for g in during), default=None),
                  longest_gap_after_ms=max((g[1] for g in after), default=None),
                  gaps_over_50ms=[g for g in gaps if g[1] > 50][:12], stats=str(work.center.stats().get('longest_call')),
                  slow_calls={k: round(v, 3) for k, v in work.center.stats().get('by_name', {}).items() if v > 0.1},
                  found={k: len(v) for k, v in found.items()}, sizing_ended_s=ended_at, warnings=list(host.warnings)[-8:],
                  command_shown_after=any(n.isVisible() for n in after_found.get('plant-inverter-auto', ())))
    (out / 'r731-collaudo.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
    print(json.dumps(report, indent=2))
    host.close()
    pump(200)


if __name__ == '__main__':
    main()
