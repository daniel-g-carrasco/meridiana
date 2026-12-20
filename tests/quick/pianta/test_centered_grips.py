"""Photograph Meridiana's actual plan grips on a synthetic roof."""
import os
import subprocess
import sys
import unittest
from pathlib import Path

from PySide6.QtCore import QObject, QPointF, QUrl
from PySide6.QtGui import QColor
from PySide6.QtQml import QQmlComponent
from PySide6.QtQuick import QQuickWindow  # noqa: F401
from PySide6.QtTest import QTest

from meridiana.gui.backend.ink import INK_ALPHA
from quick.pianta import test_edit_window as edit

FOLDER = Path(os.environ["SYMBOL_PHOTOS"]) if "SYMBOL_PHOTOS" in os.environ else None


def snapshot(window):
    window.update()
    QTest.qWait(70)  # wait: rasterise the new icon and the following background frame before differencing
    image = window.grabWindow()
    if image.isNull():
        raise AssertionError("The plan window returned an empty image")
    return image


def compare(window, face, ink, margin=2, compare_background=False):
    face.setProperty("color", QColor("white"))
    ink.setProperty("color", QColor("black"))
    ink.setProperty("duo", QColor(0, 0, 0, ink.property("duo").alpha()))
    shown = snapshot(window)
    ground = None
    if compare_background:
        ink.setOpacity(0)
        try:
            ground = snapshot(window)
        finally:
            ink.setOpacity(1)
    dpr = window.devicePixelRatio()
    centre = face.mapToScene(QPointF(face.width() / 2, face.height() / 2))
    cx, cy = centre.x() * dpr, centre.y() * dpr
    bounds = []
    radius = int(face.width() / 2 * dpr)
    for y in range(int(cy) - radius, int(cy) + radius + 1):
        for x in range(int(cx) - radius, int(cx) + radius + 1):
            if (x + .5 - cx)**2 + (y + .5 - cy)**2 > ((face.width() / 2 - margin) * dpr)**2:
                continue
            background = ground.pixelColor(x, y).red() if ground is not None else 255
            if background - shown.pixelColor(x, y).red() >= INK_ALPHA:
                bounds.append((x, y))
    if not bounds:
        raise AssertionError("No visible ink")
    xs, ys = zip(*bounds, strict=True)
    return ((min(xs) + max(xs) + 1) / 2 - cx, (min(ys) + max(ys) + 1) / 2 - cy)


def turned_badge(engine, window):
    component = QQmlComponent(engine)
    component.setData(b"""
        import QtQuick
        import Meridiana.Controls as M
        Rectangle {
            width: 180; height: 100; color: "white"; z: 1000
            Item {
                objectName: "plate"; x: 25.25; y: 30.625
                M.LengthPill { badge: "1"; badgeName: "turnDisc"; direction: 30; value: "16.4 m" }
            }
        }
    """, QUrl())
    panel = component.create()
    if panel is None:
        raise AssertionError(component.errorString())
    panel.setParentItem(window.contentItem())
    try:
        face = panel.findChild(QObject, "turnDisc")
        plate = panel.findChild(QObject, "plate")
        ink = next(child for child in plate.childItems() if child.property("badgeText") == "1")
        return compare(window, face, ink, margin=0, compare_background=True)
    finally:
        panel.setVisible(False)
        panel.setParentItem(None)
        panel.deleteLater()


def run():
    edit.setUpModule()
    case = edit.EditWindowTest()
    case.setUp()
    try:
        case.controller.editor.select("building", "b1")
        case.controller.setTool("move")
        from meridiana.gui.backend.tokens import install_theme

        dpr = case.window.devicePixelRatio()
        errors = []
        for mode in ("light", "dark"):
            install_theme(case.engine).configure({"theme": mode})
            if FOLDER is not None:
                snapshot(case.window).save(str(FOLDER / f"plan-{mode}-{dpr:g}.png"))
            for phase in range(4):
                if phase:
                    case.plan.panBy(.25 / dpr, .25 / dpr)
                for name in ("move", "rotate"):
                    face = case.visual("transformGripMouse" + name).parentItem()
                    ink = next(child for child in face.childItems() if child.property("name") == name)
                    dx, dy = compare(case.window, face, ink)
                    print(f"{dpr:g},{mode},{phase},{name},{dx:.3f},{dy:.3f}", flush=True)
                    if max(abs(dx), abs(dy)) > .50001:
                        errors.append((mode, phase, name, dx, dy))
            case.plan.panBy(-.75 / dpr, -.75 / dpr)
        if errors:
            raise AssertionError(errors)
        for mode in ("light", "dark"):
            install_theme(case.engine).configure({"theme": mode})
            dx, dy = turned_badge(case.engine, case.window)
            print(f"{dpr:g},{mode},turned measure,{dx:.3f},{dy:.3f}", flush=True)
            if max(abs(dx), abs(dy)) > .50001:
                errors.append((mode, "turned measure", dx, dy))
        if errors:
            raise AssertionError(errors)
    finally:
        case.tearDown()


class GripInk(unittest.TestCase):
    def test_grips_and_turned_badge_at_fractional_positions_in_both_themes(self):
        for scale in ("1", "1.25", "1.5", "2"):
            with self.subTest(scale=scale):
                process = subprocess.run(
                    [sys.executable, __file__], check=False, capture_output=True, text=True, timeout=100,
                    env={**os.environ, "QT_QPA_PLATFORM": "offscreen", "QT_SCALE_FACTOR": scale,
                         "QT_SCALE_FACTOR_ROUNDING_POLICY": "PassThrough",
                         "PYTHONPATH": os.pathsep.join(map(str, (edit.ROOT / "src", edit.ROOT / "tests")))},
                )
                self.assertEqual(process.returncode, 0, process.stdout + process.stderr)


if __name__ == "__main__":
    run()
