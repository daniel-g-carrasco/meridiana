#!/usr/bin/env python3
"""R752: a virtual touchpad on Linux (uinput, no libraries), so that a two-finger scroll goes through libinput and
the compositor and reaches the program as the fingers' do; repeatable gestures to record and compare.

    python3 tools/touchpad_virtuale.py gestures.json      # [{"kind": "scroll", "mm": 40, "ms": 600, ...}, ...]
    python3 tools/touchpad_virtuale.py --demo report      # the set of gestures of the recordings of R752

A gesture: {"kind": "scroll", "mm": distance of the fingers (+ up), "ms": its duration, "hold": ms still before
lifting, "pause": ms after, "repeat": n}; {"kind": "move", "dx": mm, "dy": mm, "ms": ms} one finger (the pointer);
{"kind": "wait", "ms": ms}. The device has the size and resolution of the Framework 13's touchpad (PIXA3854), it is
made at the start and destroyed at the end (also on Ctrl+C). Each gesture's start is printed with time.monotonic().
"""
import fcntl
import json
import os
import struct
import sys
import time

EV_SYN, EV_KEY, EV_ABS = 0, 1, 3
SYN_REPORT = 0
BTN_LEFT, BTN_TOOL_FINGER, BTN_TOUCH, BTN_TOOL_DOUBLETAP, BTN_TOOL_TRIPLETAP = 0x110, 0x145, 0x14a, 0x14d, 0x14e
ABS_X, ABS_Y, ABS_MT_SLOT, ABS_MT_POSITION_X, ABS_MT_POSITION_Y, ABS_MT_TRACKING_ID = 0, 1, 0x2f, 0x35, 0x36, 0x39
ABS_MT_TOOL_TYPE = 0x37
INPUT_PROP_POINTER, INPUT_PROP_BUTTONPAD = 0, 2
UI_SET_EVBIT, UI_SET_KEYBIT, UI_SET_ABSBIT, UI_SET_PROPBIT = 0x40045564, 0x40045565, 0x40045567, 0x4004556e
UI_DEV_SETUP, UI_ABS_SETUP, UI_DEV_CREATE, UI_DEV_DESTROY = 0x405c5503, 0x401c5504, 0x5501, 0x5502
BUS_I2C = 0x18
# about the Framework 13's touchpad: 116 x 73 mm at 11 units a mm
WIDTH, HEIGHT, RES = 1279, 799, 11
RATE_MS = 7.0                       # the report rate of an I2C touchpad (~140 Hz)


class Touchpad:
    def __init__(self):
        self.fd = os.open('/dev/uinput', os.O_WRONLY | os.O_NONBLOCK)
        for ev in (EV_SYN, EV_KEY, EV_ABS):
            fcntl.ioctl(self.fd, UI_SET_EVBIT, ev)
        for key in (BTN_LEFT, BTN_TOOL_FINGER, BTN_TOUCH, BTN_TOOL_DOUBLETAP, BTN_TOOL_TRIPLETAP):
            fcntl.ioctl(self.fd, UI_SET_KEYBIT, key)
        for prop in (INPUT_PROP_POINTER, INPUT_PROP_BUTTONPAD):
            fcntl.ioctl(self.fd, UI_SET_PROPBIT, prop)
        for code, top, res in ((ABS_X, WIDTH, RES), (ABS_Y, HEIGHT, RES), (ABS_MT_SLOT, 4, 0),
                               (ABS_MT_POSITION_X, WIDTH, RES), (ABS_MT_POSITION_Y, HEIGHT, RES),
                               (ABS_MT_TRACKING_ID, 65535, 0), (ABS_MT_TOOL_TYPE, 2, 0)):
            fcntl.ioctl(self.fd, UI_SET_ABSBIT, code)
            # struct uinput_abs_setup: __u16 code (+2 padding), struct input_absinfo (value min max fuzz flat res)
            fcntl.ioctl(self.fd, UI_ABS_SETUP, struct.pack('<HxxiiiiiI', code, 0, 0, top, 0, 0, res))
        name = b'Meridiana virtual touchpad'
        # struct uinput_setup: struct input_id (bustype vendor product version), char name[80], __u32 ff_effects_max
        fcntl.ioctl(self.fd, UI_DEV_SETUP, struct.pack('<HHHH80sI', BUS_I2C, 0x093a, 0x7274, 1, name, 0))
        fcntl.ioctl(self.fd, UI_DEV_CREATE)
        self.tracking = 100
        time.sleep(1.0)                   # libinput and the compositor take the new device

    def close(self):
        try:
            fcntl.ioctl(self.fd, UI_DEV_DESTROY)
        finally:
            os.close(self.fd)

    def emit(self, kind, code, value):
        os.write(self.fd, struct.pack('<qqHHi', 0, 0, kind, code, value))

    def frame(self, points):
        """points: [(x, y)] in device units for the fingers down now, [] to lift them all."""
        n = len(points)
        for slot in range(2):
            self.emit(EV_ABS, ABS_MT_SLOT, slot)
            if slot < n:
                if not getattr(self, 'down', 0) > slot:
                    self.tracking += 1
                    self.emit(EV_ABS, ABS_MT_TRACKING_ID, self.tracking)
                self.emit(EV_ABS, ABS_MT_POSITION_X, round(points[slot][0]))
                self.emit(EV_ABS, ABS_MT_POSITION_Y, round(points[slot][1]))
            elif getattr(self, 'down', 0) > slot:
                self.emit(EV_ABS, ABS_MT_TRACKING_ID, -1)
        if n:
            self.emit(EV_ABS, ABS_X, round(points[0][0]))
            self.emit(EV_ABS, ABS_Y, round(points[0][1]))
        self.emit(EV_KEY, BTN_TOUCH, 1 if n else 0)
        self.emit(EV_KEY, BTN_TOOL_FINGER, 1 if n == 1 else 0)
        self.emit(EV_KEY, BTN_TOOL_DOUBLETAP, 1 if n == 2 else 0)
        self.emit(EV_SYN, SYN_REPORT, 0)
        self.down = n

    def run(self, fingers, start, end, ms, hold=0):
        """fingers from start to end (mm offsets of the first finger from the middle), evenly in ms."""
        steps = max(1, round(ms / RATE_MS))
        x0, y0 = WIDTH / 2, HEIGHT / 2

        def at(k):
            f = k / steps
            dx = (start[0] + (end[0] - start[0]) * f) * RES
            dy = (start[1] + (end[1] - start[1]) * f) * RES
            return [(x0 + dx + i * 25 * RES, y0 + dy) for i in range(fingers)]
        t = time.monotonic()
        for _ in range(3):                    # fingers down and still a moment, as a hand does
            self.frame(at(0))
            t += RATE_MS / 1000
            _sleep_until(t)
        for k in range(1, steps + 1):
            self.frame(at(k))
            t += RATE_MS / 1000
            _sleep_until(t)
        for _ in range(round(hold / RATE_MS)):
            self.frame(at(steps))
            t += RATE_MS / 1000
            _sleep_until(t)
        self.frame([])


def _sleep_until(t):
    left = t - time.monotonic()
    if left > 0:
        time.sleep(left)


DEMO = {
    # 20 s in the Relazione: slow, fast, with a stop, then 20 quick ones; the fingers going up scroll down
    'report': [{'kind': 'scroll', 'mm': 30, 'ms': 900, 'pause': 800, 'repeat': 3},
               {'kind': 'scroll', 'mm': 35, 'ms': 180, 'pause': 1500, 'repeat': 3},
               {'kind': 'scroll', 'mm': 30, 'ms': 400, 'hold': 300, 'pause': 600, 'repeat': 2},
               {'kind': 'scroll', 'mm': -30, 'ms': 250, 'pause': 900, 'repeat': 2},
               {'kind': 'scroll', 'mm': 25, 'ms': 160, 'pause': 250, 'repeat': 20}],
    'plant': [{'kind': 'scroll', 'mm': 20, 'ms': 600, 'pause': 800, 'repeat': 2},
              {'kind': 'scroll', 'mm': -20, 'ms': 600, 'pause': 800, 'repeat': 2},
              {'kind': 'scroll', 'mm': 25, 'ms': 160, 'pause': 1200, 'repeat': 2},
              {'kind': 'scroll', 'mm': -25, 'ms': 160, 'pause': 1200, 'repeat': 2},
              {'kind': 'scroll', 'mm': 15, 'ms': 150, 'pause': 300, 'repeat': 10},
              {'kind': 'scroll', 'mm': -15, 'ms': 150, 'pause': 300, 'repeat': 10}],
}


def play(pad, gestures):
    for g in gestures:
        for _ in range(int(g.get('repeat', 1))):
            print(json.dumps({'t': round(time.monotonic() * 1000, 1), 'g': g}), flush=True)
            if g['kind'] == 'scroll':
                pad.run(2, (0, g['mm'] / 2), (0, -g['mm'] / 2), g['ms'], g.get('hold', 0))
            elif g['kind'] == 'move':
                pad.run(1, (0, 0), (g['dx'], g['dy']), g['ms'])
            time.sleep((g.get('pause', 0) if g['kind'] != 'wait' else g['ms']) / 1000)


def main(argv):
    gestures = DEMO[argv[2]] if argv[1:2] == ['--demo'] else json.load(open(argv[1]))
    pad = Touchpad()
    try:
        play(pad, gestures)
    finally:
        pad.close()


if __name__ == '__main__':
    main(sys.argv)
