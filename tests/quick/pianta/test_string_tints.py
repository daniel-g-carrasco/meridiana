"""R743: in the plan the colour of a module's string is the module's own shape at every level of detail, and the fill
of the rows drawn from far (R707) is the very outline of their modules. Rows of stacked or east-west modules were
filled with a rectangle around the row, turned along its diagonal: the strings' colours stood off the modules under
them. Pure scene and an image painted from it, no window."""
import unittest

import numpy as np
import shapely
from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QColor, QImage, QPainter, QPolygonF

from meridiana.gui.application import create_app
from _fixtures import generated
from meridiana.app import jobs
from meridiana.app.session import ProjectSession
from meridiana.app.view import plan_levels
from meridiana.gui.backend.plan_edit import PlanEditor
from meridiana.gui.backend.plan_paths import ROW_JOIN, row_outlines
from meridiana.gui.backend.plan_scene import scene_of

LAYOUTS = [dict(mounting=mounting, stack=stack, azimuth=azimuth, portrait=portrait)
           for mounting in ("tilted_anchored", "east_west") for stack in (1, 2) for azimuth in (30, 75)
           for portrait in (True, False)]
LEVELS = {"module": plan_levels.MODULE * 1.5, "string": (plan_levels.MODULE + plan_levels.STRING) / 2,
          "field": (plan_levels.STRING + plan_levels.FIELD) / 2, "building": (plan_levels.FIELD + plan_levels.COLOUR_GONE) / 2}


def setUpModule():
    create_app()


def strung(params):
    """A building of the generator with its sub-field laid with `params`, every module in a string of 8 along its row."""
    project = generated(1, 1, 0)
    project.subfields[0].params.update(tilt=30.0, **params)
    results, _keys, _ = jobs.layout_of(project)
    sfid = project.subfields[0].id
    rows = {}
    for m in results[sfid].modules:
        rows.setdefault(m.rid, []).append(f"{sfid}/{m.key}")
    project.energy["strings"] = {"runs": [{"inverter": 1, "mppt": 1, "modules": refs[at:at + 8]}
                                          for refs in rows.values() for at in range(0, len(refs), 8)]}
    session = ProjectSession(project)
    editor = PlanEditor(session)
    editor.set_results(results)
    editor.set_phase("plant")
    return editor, scene_of(project, results)["modules"]


def painted(rings, box, scale):
    """The rings filled in white on black, without smoothing, `scale` pixels a metre: a mask."""
    x0, y0, x1, y1 = box
    image = QImage(int((x1 - x0) * scale) + 4, int((y1 - y0) * scale) + 4, QImage.Format_Grayscale8)
    image.fill(0)
    painter = QPainter(image)
    painter.setPen(Qt.NoPen)
    painter.setBrush(QColor("white"))
    for ring in rings:
        painter.drawPolygon(QPolygonF([QPointF((x - x0) * scale + 2, (y - y0) * scale + 2) for x, y in ring]),
                            Qt.WindingFill)
    painter.end()
    bits = np.frombuffer(image.constBits(), dtype=np.uint8).reshape(image.height(), image.bytesPerLine())
    return bits[:, :image.width()] > 127


def grown(mask):
    """The mask and the pixels next to it: what a pixel of rounding may move."""
    out = mask.copy()
    out[1:] |= mask[:-1]
    out[:-1] |= mask[1:]
    out[:, 1:] |= out[:, :-1].copy()
    out[:, :-1] |= out[:, 1:].copy()
    return out


class StringTints(unittest.TestCase):
    def test_each_module_s_tint_is_the_module_at_every_level(self):
        for params in LAYOUTS:
            editor, modules = strung(params)
            for level, pixels in LEVELS.items():
                with self.subTest(**params, level=level):
                    editor.wiring_scene(1.0)       # the router's size: the module's shorter side
                    size = editor._wiring_scene.size
                    scene = editor.wiring_scene(size / pixels)
                    fills = [np.asarray(o["points"]) for o in scene["objects"] if o["kind"] == "string_fill"]
                    self.assertEqual(len(fills), len(modules), "every module of a string has its colour")
                    quads = np.asarray([m["points"] for m in modules])
                    for fill in fills:
                        near = np.abs(quads.mean(axis=1) - fill.mean(axis=0)).sum(axis=1).argmin()
                        # the same corners, in any order
                        gap = max(np.hypot(*(quads[near] - p).T).min() for p in fill)
                        self.assertLess(gap, .01, "a string's colour off its module by 1 cm or more")

    def test_the_rows_from_far_are_their_modules_outline(self):
        for params in LAYOUTS:
            with self.subTest(**params):
                _editor, modules = strung(params)
                laid = shapely.union_all([shapely.Polygon(m["points"]) for m in modules])
                rows = row_outlines(modules)
                filled = shapely.union_all([shapely.Polygon(r["points"]) for r in rows])
                self.assertLess(laid.difference(filled).area, 1e-6, "a module out of its row's fill")
                closed = laid.buffer(ROW_JOIN / 2 + .005, join_style="mitre")
                self.assertLess(filled.difference(closed).area, 1e-6, "a row's fill beyond its modules and their clamps")
                for row in rows:
                    for p in row["points"]:
                        self.assertLess(float(shapely.Point(p).distance(laid.boundary)), .01)

    def test_the_colours_and_the_rows_under_them_paint_the_same_pixels(self):
        """From far (Building, a module a few pixels): the strings' colours over the rows' fill. Every module of these
        layouts is in a string, so the two masks are the
        same but for a pixel of rounding on their edges."""
        for params in LAYOUTS:
            with self.subTest(**params):
                editor, modules = strung(params)
                editor.wiring_scene(1.0)
                size = editor._wiring_scene.size
                pixels = LEVELS["building"]
                scene = editor.wiring_scene(size / pixels)
                tints = [o["points"] for o in scene["objects"] if o["kind"] == "string_fill"]
                rows = [r["points"] for r in row_outlines(modules)]
                every = np.asarray([p for ring in tints for p in ring])
                box = (*every.min(axis=0) - 1, *every.max(axis=0) + 1)
                a, b = painted(tints, box, pixels / size), painted(rows, box, pixels / size)
                apart = (a & ~grown(b)).sum() + (b & ~grown(a)).sum()
                self.assertLess(apart, .002 * b.sum(), f"{apart} pixels of {b.sum()} where the colours leave the rows")


if __name__ == "__main__":
    unittest.main()
