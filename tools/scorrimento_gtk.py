#!/usr/bin/env python3
"""R752: the native reference for the recordings of scrolling: a GTK 4 window with a tall list in a ScrolledWindow
that writes, as MERIDIANA_SCROLL_LOG does, its scroll events and, at each frame, the content's position. Run it in
the GNOME runtime of the same session (flatpak run --command=python3 org.gnome.Sdk//50 tools/scorrimento_gtk.py
LOG) and play the same gestures of tools/touchpad_virtuale.py over it."""
import json
import sys
import time

import gi
gi.require_version('Gtk', '4.0')
from gi.repository import Gio, GLib, Gtk  # noqa: E402


def now():
    return round(time.perf_counter() * 1000, 3)


def main(path, seconds):
    out = open(path, 'a', encoding='utf8')
    rows = []

    def add(record, **fields):
        rows.append(json.dumps({'t': now(), 'r': record, **fields}, separators=(',', ':')))

    # no name on the bus: run from the GNOME runtime, the sandbox lets it own none
    app = Gtk.Application(application_id='io.github.daniel_g_carrasco.ScrollReference',
                          flags=Gio.ApplicationFlags.NON_UNIQUE)

    def activate(app):
        win = Gtk.ApplicationWindow(application=app, title='Scroll reference')
        win.set_default_size(1400, 850)
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        for i in range(600):
            box.append(Gtk.Label(label=f'Riga {i}', xalign=0, margin_top=6, margin_bottom=6, margin_start=12))
        sw = Gtk.ScrolledWindow(child=box)
        win.set_child(sw)
        adj = sw.get_vadjustment()
        scroll = Gtk.EventControllerScroll(flags=Gtk.EventControllerScrollFlags.VERTICAL)
        scroll.set_propagation_phase(Gtk.PropagationPhase.CAPTURE)    # sees it before the ScrolledWindow
        scroll.connect('scroll', lambda c, dx, dy: (add('event', dy=dy, unit=c.get_unit().value_nick), False)[1])
        scroll.connect('scroll-begin', lambda c: add('event', phase='ScrollBegin'))
        scroll.connect('scroll-end', lambda c: add('event', phase='ScrollEnd'))
        sw.add_controller(scroll)
        last = {'y': None, 't': None}

        def tick(widget, clock):
            y, t = adj.get_value(), now()
            dt = None if last['t'] is None else round(t - last['t'], 3)
            last['t'] = t
            add('frame', dt=dt, areas=[{'a': 'gtk', 'y': round(y, 2), 'ch': adj.get_upper(),
                                        'h': adj.get_page_size(), 'm': ''}] if y != last['y'] else [])
            last['y'] = y
            return True
        sw.add_tick_callback(tick)

        def flush():
            out.write(''.join(r + '\n' for r in rows))
            rows.clear()
            out.flush()
            return True
        GLib.timeout_add(250, flush)
        GLib.timeout_add(int(seconds * 1000), lambda: (flush(), app.quit()))
        win.present()
    app.connect('activate', activate)
    app.run([])


if __name__ == '__main__':
    main(sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 60)
