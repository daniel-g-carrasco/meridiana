"""R741 (Daniel 22/11/2026: «lo scrolling nel report è troppo lento. È normale inoltre che non abbia inerzia?», Linux,
touchpad): one way of scrolling for every area (Controls/Scrolling.qml, made by M.ScrollBar for its list).

Measured before (22/11/2026, Qt 6.12, offscreen, synthetic events): a notch 72 px (3 lines of 24) in a glide of Qt's own; ten touchpad
events of 12 px moved the content 71 px (Qt's Flickable lost the first ones) and it stopped dead when the fingers
left. Here: a notch is ControlMetrics.wheelNotch (the system's lines times 24), the touchpad at GTK pace on Linux and one to one elsewhere and going on after the end of the gesture
until it slows down, nothing going on with less motion, and every area that scrolls in the window has it."""
import os
import tempfile
import time
import unittest
from pathlib import Path

import _setup
from PySide6.QtCore import QMetaObject, QPoint, QPointF, Qt, QUrl
from PySide6.QtGui import QGuiApplication, QInputDevice, QPointingDevice, QWheelEvent
from PySide6.QtQml import QQmlComponent
from PySide6.QtQuick import QQuickView

from meridiana.gui.backend.controls import install_controls
from quick.gestures import TOUCHPAD_PACE as PACE, pump

if os.environ.get("QT_QPA_PLATFORM") == "offscreen":
    os.environ.setdefault("QSG_RENDER_LOOP", "basic")

setUpModule = _setup.keep_global_state
LINE = 24           # ControlMetrics.wheelLine: a notch is the system's lines times it
# the strips that scroll sideways only, not areas that scroll up and down: name and reason
SIDEWAYS = {"phaseToolbar": "the phase bar, its tools sideways when the window is narrow"}
QML = b'''import QtQuick
import Meridiana.Controls as M
Item { width: 400; height: 400
  M.ScrollPage { objectName: "page"; anchors.fill: parent
    Repeater { model: 200; Rectangle { width: 300; height: 30; color: index % 2 ? "#ddd" : "#bbb" } } } }'''
_PAD = []


def pad():
    if not _PAD:
        _PAD.append(QPointingDevice("r741 touchpad", 741, QInputDevice.DeviceType.TouchPad,
                                    QPointingDevice.PointerType.Finger,
                                    QInputDevice.Capability.Position | QInputDevice.Capability.Scroll
                                    | QInputDevice.Capability.PixelScroll, 5, 0))
    return _PAD[0]


def flickables(root):
    out, pending = [], [root]
    while pending:
        node = pending.pop()
        if node.inherits("QQuickFlickable"):
            out.append(node)
        pending.extend(node.childItems())
    return out


def scrolling_of(flick):
    """The list's Scrolling: made with the list as its parent, it lands in the list's content (a Flickable's data)."""
    owners = [flick] + [flick.property("contentItem")]
    return next((c for o in owners if o is not None for c in o.children() if c.inherits("QQuickWheelHandler")
                 and c.property("speed") is not None and c.property("bounces") is not None), None)


class OneArea(unittest.TestCase):
    reduced = False

    @classmethod
    def setUpClass(cls):
        cls.app = _setup.qt_or_skip()
        cls.view = QQuickView()
        install_controls(cls.view.engine(), {"theme": "light", "reducedMotion": cls.reduced})
        component = QQmlComponent(cls.view.engine())
        component.setData(QML, QUrl())
        cls.root = component.create()
        assert cls.root is not None, component.errorString()
        cls.view.setContent(QUrl(), component, cls.root)
        cls.view.resize(400, 400)
        cls.view.show()
        pump(150)
        cls.flick = flickables(cls.root)[0]

    @classmethod
    def tearDownClass(cls):
        cls.view.close()
        cls.view.deleteLater()
        pump(20)

    def send(self, angle=0, pixel=0, phase=Qt.NoScrollPhase, stamp=0):
        at = QPointF(200, 200)
        args = (at, QPointF(self.view.mapToGlobal(QPoint(200, 200))), QPoint(0, pixel), QPoint(0, angle), Qt.NoButton,
                Qt.NoModifier, phase, False)
        touch = pixel != 0 or phase != Qt.NoScrollPhase
        event = QWheelEvent(*args, Qt.MouseEventNotSynthesized, pad()) if touch else QWheelEvent(*args)
        event.setTimestamp(stamp)
        QGuiApplication.sendEvent(self.view, event)

    @staticmethod
    def notch():
        return QGuiApplication.styleHints().wheelScrollLines() * LINE

    def y(self):
        return self.flick.property("contentY")

    def start(self, y=0):
        QMetaObject.invokeMethod(scrolling_of(self.flick), "stop")
        self.flick.setProperty("contentY", y)
        pump(30)

    def still(self):
        """Waits until the content stops, and says where."""
        last, since = self.y(), time.monotonic()
        deadline = since + 5
        while time.monotonic() < deadline:
            pump(40)
            now = self.y()
            if abs(now - last) < .5 and not self.flick.property("moving"):
                if time.monotonic() - since > .25:
                    return now
            else:
                last, since = now, time.monotonic()
        self.fail("the content never stopped")

    def fingers(self, steps=10, px=-12, pause=8, lift=True):
        self.send(phase=Qt.ScrollBegin)
        for _ in range(steps):
            self.send(pixel=px, angle=px * 8, phase=Qt.ScrollUpdate)
            pump(pause)
        moved = self.y()
        if lift:
            self.send(phase=Qt.ScrollEnd)
        return moved

    def test_a_notch_of_the_wheel_goes_one_notch(self):
        self.start()
        self.send(angle=-120)
        self.assertAlmostEqual(self.still(), self.notch(), delta=.5)
        self.send(angle=-120)
        self.send(angle=-120)                   # the second adds to where the first is going
        self.assertAlmostEqual(self.still(), 3 * self.notch(), delta=.5)

    def test_the_touchpad_moves_at_platform_pace_and_goes_on_after_the_fingers(self):
        self.start()
        moved = self.fingers()
        self.assertAlmostEqual(moved, 120 * PACE, delta=.5, msg="the fingers' pixels, all of them")
        end = self.still()
        if self.reduced:
            self.assertAlmostEqual(end, moved, delta=.5, msg="with less motion it stops with the fingers")
        else:
            self.assertGreater(end, moved + 60, "it goes on after the fingers and slows down to a stop")

    def test_fingers_stopped_then_lifted_leave_the_content_where_it_is(self):
        self.start()
        moved = self.fingers(lift=False)
        pump(250)
        self.send(phase=Qt.ScrollEnd)
        self.assertAlmostEqual(self.still(), moved, delta=.5)

    def coast(self, groups, per_group, px, pause):
        """How far the content goes on after the fingers: `groups` bursts of `per_group` events, `pause` ms apart."""
        self.start()
        self.send(phase=Qt.ScrollBegin)
        for _ in range(groups):
            for _ in range(per_group):
                self.send(pixel=px, angle=px * 8, phase=Qt.ScrollUpdate)
            pump(pause)
        moved = self.y()
        self.send(phase=Qt.ScrollEnd)
        return self.still() - moved

    def test_r751_bursts_of_events_coast_as_the_same_fingers_one_by_one(self):
        # Wayland hands a busy window (the Plant panel with the Inverter open) its events in bursts: before R751 three
        # events in the same millisecond read as 1 ms steps, thousands of px/s and a coast as long as the area
        if self.reduced:
            return
        even = self.coast(12, 1, -6, 16)
        burst = self.coast(4, 3, -6, 48)
        self.assertLess(burst, 1.6 * even + 30, f"bursts {burst:.0f} px against {even:.0f} one by one")

    def test_r751_windows_inertia_of_the_system_is_not_doubled(self):
        # Windows' precision touchpad (meridiana_ifc_qt/touchpad.WindowsTouchpad): the steps go on, smaller, after the fingers
        # leave (the system's own coast) and the end comes WINDOWS_STREAM_MS after the last one: nothing more of ours
        self.start()
        self.send(phase=Qt.ScrollBegin)
        for px in [-10] * 10 + [-8, -6, -5, -4, -3, -2, -2, -1, -1]:
            self.send(pixel=px, angle=px * 6 // 5, phase=Qt.ScrollUpdate)
            pump(12)
        moved = self.y()
        pump(250)
        self.send(phase=Qt.ScrollEnd)
        self.assertAlmostEqual(self.still(), moved, delta=.5)

    def replay(self, name, at=1000, settle=True):
        """A gesture of the recording on lucciola (R752), with its times: where the fingers left it, and where it stopped
        (or, not `settle`, where it is as they leave)."""
        import json
        gesture = json.loads((Path(__file__).parent / "dati" / "scorrimento_r752.json").read_text("utf8"))["gestures"][name]
        phases = {"ScrollBegin": Qt.ScrollBegin, "ScrollUpdate": Qt.ScrollUpdate, "ScrollEnd": Qt.ScrollEnd}
        if at is not None:
            self.start(at)
        first, begin, lifted = self.y(), time.monotonic(), None
        for at, phase, pixel, angle, *stamp in gesture:
            while time.monotonic() - begin < at / 1000:
                pump(1)
            if phase == "ScrollEnd" and lifted is None:
                lifted = self.y()
            self.send(pixel=pixel, angle=angle, phase=phases[phase], stamp=stamp[0] if stamp else 0)
        fingers = -PACE * sum(e[2] for e in gesture)
        return fingers, lifted - first, (self.still() if settle else self.y()) - lifted

    def test_r752_fingers_during_the_coast_go_on_from_where_the_content_is(self):
        # recorded: a gesture begun while the coast of the one before was going jumped in one frame to the coast's end
        # (56 and 221 px); Qt Quick hands the handler no ScrollBegin without pixels, so nothing had stopped the coast
        if self.reduced:
            return
        self.replay("quick", settle=False)
        pump(60)
        self.assertTrue(scrolling_of(self.flick).property("running"), "coasting")
        before, steps = self.y(), []
        for pixel, angle in ((-2, -21), (-5, -52), (-1, -21)):
            last = self.y()
            self.send(pixel=pixel, angle=angle, phase=Qt.ScrollUpdate)
            steps.append(self.y() - last)
        self.assertEqual(steps, [n * PACE for n in (2, 5, 1)], f"from {before:.0f}")

    def test_r752_the_recorded_fingers_move_the_content_at_platform_pace(self):
        # Qt on Wayland rounds each event's pixels and carries the rest to the next: a slow gesture has events of 0 px
        # (77 of 125 here) with only their angle; read as a wheel's angle they moved the content 2.7 times the fingers
        for name in ("slow", "fast", "quick"):
            fingers, contact, _coast = self.replay(name)
            self.assertAlmostEqual(contact, fingers, delta=1, msg=f"{name}: {contact:.0f} px for {fingers} of the fingers")

    def test_r752_the_recorded_coast_is_in_measure(self):
        # the same gestures in GTK 4 on the same session (tools/scorrimento_gtk.py): after the fingers left, slow 0.3 of
        # their way, fast 1.5-1.8, over about 1.5 s. «burst»: the window stopped 57 ms and got those events together,
        # one of 47 px: measured on their delivery the speed came out double (1549 px/s against 765) and the coast
        # 498 px against 234 of GTK
        if self.reduced:
            return
        for name, least, most in (("slow", 0, .6), ("fast", 1.2, 2.0), ("burst", 1.2, 2.0)):
            fingers, _contact, coast = self.replay(name)
            self.assertTrue(least * fingers - 5 <= coast <= most * fingers + 5, f"{name}: coast {coast:.0f} after {fingers}")

    def test_r752_the_coast_slows_down_as_gtk(self):
        # e^(-4t): 0.47 of the way at 157 ms, 0.84 at 457, 0.96 at 785 (GTK measured on lucciola)
        if self.reduced:
            return
        self.replay("fast", settle=False)
        start, begin, way = self.y(), time.monotonic(), []
        for at in (.157, .457, .785):
            while time.monotonic() - begin < at:
                pump(2)
            way.append(self.y() - start)
        total = self.still() - start
        for (at, want), got in zip(((157, .47), (457, .84), (785, .96)), way, strict=True):
            self.assertAlmostEqual(got / total, want, delta=.12, msg=f"{got / total:.2f} of the way at {at} ms")

    def test_at_the_end_it_stops_there(self):
        end = self.flick.property("contentHeight") - self.flick.property("height")
        self.start(end - 30)
        self.fingers(px=-40)
        self.assertAlmostEqual(self.still(), end, delta=.5)


class OneAreaWithLessMotion(OneArea):
    reduced = True

    def test_a_notch_of_the_wheel_goes_one_notch(self):
        self.start()
        self.send(angle=-120)
        self.assertAlmostEqual(self.y(), self.notch(), delta=.5, msg="no glide: there at once")


class EveryArea(unittest.TestCase):
    """The census: every area that scrolls in the window's main pages has the one way of scrolling."""

    def test_every_area_that_scrolls_has_it(self):
        from _fixtures import capannone
        from meridiana.gui.application import QuickWindow, create_app
        _setup.qt_or_skip()
        create_app()
        folder = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        host = QuickWindow(capannone(), Path(folder.name), theme={"theme": "light"})
        self.addCleanup(folder.cleanup)
        self.addCleanup(host.close)
        win = host.window
        win.show()
        win.resize(1400, 800)
        seen, missing = 0, set()
        for phase in ("model", "plant", "production", "report"):
            win.showPhase(phase)
            pump(400)
            for flick in flickables(win.contentItem()):
                # an area that scrolls up and down (or would, with more in it)
                if not flick.isVisible() or not flick.property("interactive") or flick.objectName() in SIDEWAYS:
                    continue
                seen += 1
                if scrolling_of(flick) is None:
                    missing.add(f"{phase}: {flick.objectName() or flick.metaObject().className()}")
        self.assertGreater(seen, 0)
        self.assertEqual(sorted(missing), [], "an area that scrolls without the one way of scrolling")


if __name__ == "__main__":
    unittest.main()
