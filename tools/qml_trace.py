"""Qt's QML profiler read without Qt Creator: where the time of a slow frame goes, by QML line and by thread.

PySide6 carries the profiler's side inside the program (plugins/qmltooling) but not its reader (qmlprofiler is in
Qt's own packages only). This is the reader, in plain Python: it speaks the debug connector's protocol
(qtdeclarative, src/qmldebug and src/plugins/qmltooling) to the service "CanvasFrameRate" of a window started with
the connector on (gesture_bench_qt.initialize, `qml_profile`), asks it to record and reads back:

- every binding, signal handler, JavaScript function and created object, with file, line and duration (the window's
  thread; a Python slot called from QML counts in the line that calls it);
- the scene graph's phases of every frame: polish, wait, sync and animations on the window's thread; sync, render
  and swap on the render thread; preprocess, updates, binding and render of every renderer (a layer has its own).

`summary` puts the two together around each long gap between two swaps. The recording slows the JavaScript it
measures (a note for every call): it tells where the time goes, never how long a gesture takes; the gaps are
measured without it.

    python tools/qml_trace.py <recording.qmltrace.gz> [--over 50] [--top 30]     the summary of a recording, again
"""
import argparse
import gzip
import json
import socket
import struct
import threading
from collections import Counter, defaultdict
from pathlib import Path

EVENT, RANGE_START, RANGE_DATA, RANGE_LOCATION, RANGE_END, COMPLETE, PIXMAP, SCENE, MEMORY = range(9)
RANGES = ('Painting', 'Compiling', 'Creating', 'Binding', 'HandlingSignal', 'Javascript')
# QQmlProfilerDefinitions::ProfileFeature: memory (1), pixmaps (2) and debug messages (11) are left out
FEATURES = sum(1 << bit for bit in (0, 3, 4, 6, 7, 8, 9, 10))
RENDERER, RENDER_LOOP, POLISH_AND_SYNC = 0, 3, 6          # QQmlProfilerDefinitions::SceneGraphFrameType
SERVICE = 'CanvasFrameRate'
STREAM_VERSION = 12                                       # QDataStream::Qt_4_7: sizes of 32 bits, nothing newer needed


def _string(text):
    data = text.encode('utf-16-be')
    return struct.pack('>I', len(data))+data


def _bytes(data):
    return struct.pack('>I', len(data))+data


class Reader:
    """A QDataStream read: big endian, strings as UTF-16 with their size in bytes."""

    def __init__(self, data):
        self.data, self.at = data, 0

    def left(self):
        return len(self.data)-self.at

    def take(self, form):
        value = struct.unpack_from(form, self.data, self.at)[0]
        self.at += struct.calcsize(form)
        return value

    def i32(self):
        return self.take('>i')

    def i64(self):
        return self.take('>q')

    def blob(self):
        size = self.take('>I')
        if size == 0xffffffff:
            return b''
        self.at += size
        return self.data[self.at-size:self.at]

    def string(self):
        return self.blob().decode('utf-16-be', 'replace')


class Profiler:
    """The connection to the window's debug connector. `start` and `stop` return at once; the answers are read on
    a thread of their own, and `complete` is set when the whole recording has arrived (the window's event loop must
    turn meanwhile: the engine hands its notes over from its own thread)."""

    def __init__(self, port=3768, host='127.0.0.1', timeout=10):
        self.messages, self.hello, self.complete = [], threading.Event(), threading.Event()
        self.socket = socket.create_connection((host, port), timeout)
        self.socket.settimeout(None)
        threading.Thread(target=self._read, daemon=True).start()
        # QQmlDebugConnection::socketConnected: the name, 0, the protocol, our services, the stream, many messages
        # in a packet
        self._send(_string('QDeclarativeDebugServer')+struct.pack('>ii', 0, 1)+struct.pack('>I', 1)+_string(SERVICE)
                   + struct.pack('>i?', STREAM_VERSION, True))
        if not self.hello.wait(timeout):
            raise TimeoutError('the QML debug connector did not answer')

    def _send(self, payload):
        self.socket.sendall(struct.pack('<i', len(payload)+4)+payload)        # QPacketProtocol: the size, little endian

    def _read(self):
        pending = b''
        while True:
            try:
                data = self.socket.recv(1 << 20)
            except OSError:
                return
            if not data:
                return
            pending += data
            while len(pending) >= 4:
                size = struct.unpack_from('<i', pending)[0]
                if len(pending) < size:
                    break
                self._packet(pending[4:size])
                pending = pending[size:]

    def _packet(self, payload):
        reader = Reader(payload)
        name = reader.string()
        if name == 'QDeclarativeDebugClient':
            if reader.i32() == 0:
                self.hello.set()
        elif name == SERVICE:
            while reader.left() >= 4:
                message = reader.blob()
                self.messages.append(message)
                if len(message) >= 12 and struct.unpack_from('>i', message, 8)[0] == COMPLETE:
                    self.complete.set()

    def start(self, features=FEATURES):
        """Record from now: every engine (-1), nothing sent before `stop` (flush interval 0), typed messages."""
        self.messages.clear()
        self.complete.clear()
        self._send(_string(SERVICE)+_bytes(struct.pack('>?iQI?', True, -1, features, 0, True)))

    def stop(self):
        self._send(_string(SERVICE)+_bytes(struct.pack('>?i', False, -1)))

    def close(self):
        self.socket.close()


def save(path, messages):
    with gzip.open(path, 'wb') as stream:
        for message in messages:
            stream.write(struct.pack('<I', len(message))+message)


def load(path):
    with gzip.open(path, 'rb') as stream:
        data = stream.read()
    messages, at = [], 0
    while at < len(data):
        size = struct.unpack_from('<I', data, at)[0]
        messages.append(data[at+4:at+4+size])
        at += 4+size
    return messages


def parse(messages):
    """The messages as ranges (start, end, depth, kind, (file, line, column, name), own time), all in ns, and the
    scene graph's frames (end, type, [durations])."""
    functions = {}                  # a JavaScript function is described once, by its id
    stack, ranges, scene, inputs, other = [], [], [], [], Counter()

    def close(end):
        start, kind, ident, own, inside = stack.pop()
        where = functions.get(ident) if ident else own
        ranges.append((start, end, len(stack), kind, tuple(where or ('', 0, 0, '')), end-start-inside))
        if stack:
            stack[-1][4] += end-start

    for raw in messages:
        reader = Reader(raw)
        at, message = reader.i64(), reader.i32()
        sub = reader.i32() if reader.left() >= 4 else -1
        if message == RANGE_START:
            stack.append([at, sub, reader.i64() if reader.left() >= 8 else 0, None, 0])
        elif message in (RANGE_LOCATION, RANGE_DATA):
            if message == RANGE_LOCATION:
                file, line = reader.string(), reader.i32()
                values = {0: file, 1: line, 2: reader.i32() if reader.left() >= 4 else 0}
            else:
                values = {3: reader.string()}
            ident = reader.i64() if reader.left() >= 8 else 0
            if ident:
                target = functions.setdefault(ident, ['', 0, 0, ''])
            elif stack:
                target = stack[-1][3] = stack[-1][3] or ['', 0, 0, '']
            else:
                continue
            for index, value in values.items():
                target[index] = value
        elif message == RANGE_END:
            # the engine's and the JavaScript's notes are merged by time: an end may come before the one it holds
            depth = next((i for i in range(len(stack)-1, -1, -1) if stack[i][1] == sub), None)
            if depth is not None:
                while len(stack) > depth:
                    close(at)
        elif message == SCENE:
            values = []
            while reader.left() >= 8:
                values.append(reader.i64())
            scene.append((at, sub, values))
        elif message == EVENT and sub in (1, 2):
            inputs.append((at, reader.i32() if reader.left() >= 4 else -1))
        else:
            other[message] += 1
    ranges.sort()
    return dict(ranges=ranges, scene=scene, inputs=inputs, other=dict(other), open=len(stack))


def place(where, kind):
    file, line, _, name = where
    name = ' '.join(name.split())
    return f"{Path(file).name or '?'}:{line} {RANGES[kind] if 0 <= kind < len(RANGES) else kind} {name[:60]}".strip()


def summary(messages, over_ms=50., top=30, show=print):
    """Where the time went: the whole recording by line, then every gap between two swaps longer than `over_ms`
    with what each thread did in it."""
    data = parse(messages)
    ranges, scene = data['ranges'], data['scene']
    if not ranges and not scene:
        show('    QML profiler: nothing recorded')
        return dict(empty=True)
    first = min([r[0] for r in ranges[:1]]+[s[0] for s in scene[:1]])
    last = max([r[1] for r in ranges]+[s[0] for s in scene])
    own, calls, whole = defaultdict(int), Counter(), defaultdict(int)
    for start, end, depth, kind, where, mine in ranges:
        key = place(where, kind)
        own[key] += mine
        calls[key] += 1
        if depth == 0:
            whole[key] += end-start
    outer = [r for r in ranges if r[2] == 0]
    frames = sorted((at, values) for at, sub, values in scene if sub == RENDER_LOOP and len(values) >= 3)
    window = sorted((at, values) for at, sub, values in scene if sub == POLISH_AND_SYNC and len(values) >= 4)
    renderers = sorted((at, values) for at, sub, values in scene if sub == RENDERER and len(values) >= 4)

    def ms(ns):
        return round(ns/1e6, 1)

    def clipped(items, a, b):
        return [(max(s, a), min(e, b), item) for s, e, *item in items if e > a and s < b]

    total = dict(span_ms=ms(last-first), qml_ms=ms(sum(e-s for s, e, *_ in outer)), ranges=len(ranges),
                 frames=len(frames),
                 polish_ms=ms(sum(v[0] for _, v in window)), sync_wait_ms=ms(sum(v[1]+v[2] for _, v in window)),
                 animations_ms=ms(sum(v[3] for _, v in window)),
                 render_thread_ms=dict(sync=ms(sum(v[0] for _, v in frames)), render=ms(sum(v[1] for _, v in frames)),
                                       swap=ms(sum(v[2] for _, v in frames))))
    show(f"    QML profiler, {total['span_ms']} ms recorded: QML and JavaScript {total['qml_ms']} ms in {len(outer)}"
         f" calls from Qt ({len(ranges)} ranges); window thread polish {total['polish_ms']}, animations"
         f" {total['animations_ms']}, waiting for the sync {total['sync_wait_ms']}; render thread"
         f" {total['render_thread_ms']} in {len(frames)} frames")
    lines = [dict(where=key, own_ms=ms(value), calls=calls[key], outer_ms=ms(whole.get(key, 0)))
             for key, value in sorted(own.items(), key=lambda kv: -kv[1])[:top]]
    for line in lines:
        show(f"      {line['own_ms']:>8} ms own  {line['calls']:>6} calls  {line['where']}")
    gaps = []
    for (before, _), (at, (sync, render, swap)) in zip(frames, frames[1:], strict=False):
        if at-before <= over_ms*1e6:
            continue
        began = at-sync-render-swap                         # when the render thread took this frame
        inside = defaultdict(int)
        for start, _, _, kind, where, mine in ranges:
            if before <= start < at:                        # a range's own time counts where the range begins
                inside[place(where, kind)] += mine
        qml = sum(e-s for s, e, _ in clipped(outer, before, at))
        phases = [v for t, v in window if before < t <= at+1_000_000]
        drawn = [v for t, v in renderers if began <= t <= at]
        gap = dict(at_ms=ms(before-first), ms=ms(at-before), render_thread=dict(
                       idle_before_ms=ms(max(0, began-before)), sync=ms(sync), render=ms(render), swap=ms(swap)),
                   renderers=[dict(preprocess=ms(v[0]), updates=ms(v[1]), binding=ms(v[2]), render=ms(v[3])) for v in drawn],
                   window=dict(qml_ms=ms(qml), polish=ms(sum(v[0] for v in phases)), wait=ms(sum(v[1] for v in phases)),
                               sync=ms(sum(v[2] for v in phases)), animations=ms(sum(v[3] for v in phases))),
                   lines=[dict(where=k, ms=ms(v)) for k, v in sorted(inside.items(), key=lambda kv: -kv[1])[:6] if v > 5e5])
        gaps.append(gap)
        show(f"      gap {gap['ms']} ms at {gap['at_ms']}: render thread idle {gap['render_thread']['idle_before_ms']}"
             f" sync {gap['render_thread']['sync']} render {gap['render_thread']['render']} swap {gap['render_thread']['swap']}"
             f" | window: QML {gap['window']['qml_ms']} polish {gap['window']['polish']} animations"
             f" {gap['window']['animations']} wait+sync {round(gap['window']['wait']+gap['window']['sync'], 1)}"
             f" | renderers (preprocess/updates/render): "
             + ', '.join(f"{r['preprocess']}/{r['updates']}/{r['render']}" for r in gap['renderers']))
        for line in gap['lines']:
            show(f"          {line['ms']:>7} ms  {line['where']}")
    return dict(total=total, lines=lines, gaps=gaps, unread=data['other'], open=data['open'])


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('recording', type=Path)
    parser.add_argument('--over', type=float, default=50., help='the gaps between swaps listed, ms')
    parser.add_argument('--top', type=int, default=30)
    parser.add_argument('--json', type=Path, help='the summary written to a new JSON file as well')
    args = parser.parse_args()
    result = summary(load(args.recording), args.over, args.top)
    if args.json:
        if args.json.exists():
            raise FileExistsError(args.json)
        args.json.write_text(json.dumps(result, indent=1), encoding='utf8')


if __name__ == '__main__':
    main()
