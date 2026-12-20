#!/usr/bin/env python3
"""R752: what a log of MERIDIANA_SCROLL_LOG (or of tools/scorrimento_gtk.py) says, gesture by gesture.

    python3 tools/analizza_scorrimento.py LOG [--area exportPreview]

A gesture runs from a ScrollBegin to the next one. For each: the fingers' pixels (the events' sum), the content's way
while the fingers are down and after they left (the coast), how long it kept moving after, the largest step of a frame,
the frames longer than 25 ms, the steps of the content in frames with no event and no motion of ours (jumps nothing
explains), the time from an event to the frame that shows it. At the end the totals.
"""
import json
import sys


def load(path):
    return [json.loads(line) for line in open(path, encoding='utf8') if line.strip()]


def gestures(rows, area=None):
    rows = sorted(rows, key=lambda r: r['t'])
    out, cur, last_y = [], None, None
    pending = []                                 # events not yet shown by a frame
    prev_qt = None
    for r in rows:
        if r['r'] == 'event':
            # the same event sent again scaled by meridiana_ifc_qt/touchpad.TouchpadPace: counted apart
            again = bool(r.get('qt_ms')) and r.get('qt_ms') == prev_qt
            prev_qt = r.get('qt_ms')
            if again:
                if cur and cur['end'] is None:
                    cur['scaled'] += -r['px'][1]
                continue
            ph = r.get('phase')
            if ph == 'ScrollBegin':
                cur = {'t0': r['t'], 'px': 0., 'n': 0, 'contact': 0., 'after': 0., 'end': None, 'max_step': 0.,
                       'long': 0, 'unexplained': 0., 'lat': [], 'last_move': None, 'gaps': [], 'scaled': 0.}
                out.append(cur)
            elif ph == 'ScrollEnd' and cur:
                cur['end'] = r['t']
            elif cur and cur['end'] is None:
                # GTK's surface pixels; Qt's pixels in a gesture (none: a fraction carried to the next), a wheel's angle
                d = -(r['dy'] if 'dy' in r else r['px'][1] if ph != 'NoScrollPhase' else r['ad'][1] / 8)
                cur['px'] += d
                cur['n'] += 1
                if d:
                    pending.append(r['t'])
        elif r['r'] == 'frame' and cur:
            if r.get('dt') and r['dt'] > 25 and r['t'] - cur['t0'] < 4000:
                cur['long'] += 1
                cur['gaps'].append(round(r['dt']))
            mine = [a for a in r['areas'] if area is None or area in a['a']]
            if not mine:
                continue
            a = mine[0]
            if last_y is not None and a.get('a') == last_y[0]:
                step = a['y'] - last_y[1]
                if step:
                    cur['max_step'] = max(cur['max_step'], abs(step))
                    if cur['end'] is None:
                        cur['contact'] += step
                        if not pending and not a.get('m'):
                            cur['unexplained'] += abs(step)
                    else:
                        cur['after'] += step
                    cur['last_move'] = r['t']
                    if pending:
                        cur['lat'].append(r['t'] - pending[0])
                    pending.clear()
            last_y = (a.get('a'), a['y'])
    return out


def report(gs):
    keys = ('px', 'contact', 'after', 'max_step', 'long', 'unexplained')
    print('n  fingers_px(scaled)  contact  after  coast_ms  max_step  long_frames  unexplained  latency_ms(med)  gaps')
    for i, g in enumerate(gs):
        coast = round(g['last_move'] - g['end']) if g['end'] and g['last_move'] and g['last_move'] > g['end'] else 0
        lat = sorted(g['lat'])
        med = round(lat[len(lat) // 2], 1) if lat else None
        print(i, f"{g['px']:.0f}({g['scaled']:.0f})", round(g['contact'], 1), round(g['after'], 1), coast,
              *(round(g[k], 1) if isinstance(g[k], float) else g[k] for k in keys[3:]), med, g['gaps'][:6])
    if gs:
        ratio = sum(g['contact'] for g in gs) / (sum(g['px'] for g in gs) or 1)
        print(f"contact/fingers {ratio:.2f}; after/contact {sum(g['after'] for g in gs) / (sum(g['contact'] for g in gs) or 1):.2f}; "
              f"max step {max(g['max_step'] for g in gs):.0f}; long frames {sum(g['long'] for g in gs)}; "
              f"unexplained {sum(g['unexplained'] for g in gs):.0f}")


if __name__ == '__main__':
    area = sys.argv[sys.argv.index('--area') + 1] if '--area' in sys.argv else None
    report(gestures(load(sys.argv[1]), area))
