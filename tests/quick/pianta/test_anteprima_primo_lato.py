"""Daniel 22/11/2026 (R729): drawing a field of modules point by point, at the second side the yellow preview «sballata
e inconsistente»: the modules followed another direction than the first line drawn and changed at every move of the
pointer, while the field laid on closing followed the first line. «I pannelli devono seguire la prima linea.»

The preview and the lay are one calculation (manual.drawn_grid): the rows along the first side, the grid anchored to it
(the rows against it, the columns from its first point). While the first side stays, a move of the pointer changes only
which modules are inside; closing lays the modules of the last preview.

    python -m unittest quick.pianta.test_anteprima_primo_lato
"""
import math
import unittest

import _setup
from PySide6.QtWidgets import QApplication

from meridiana.core.layout import manual
from meridiana.core.model import model
from meridiana.gui.backend.plan import PlanController
from meridiana.gui.backend.plan_tools import DrawingMachine

setUpModule = _setup.keep_global_state
BEARING = 75.0                  # the first side, from North
A = (0.0, 0.0)
B = (40.0 * math.sin(math.radians(BEARING)), 40.0 * math.cos(math.radians(BEARING)))
# the pointer at the second side, then at the third: each ring holds the one before, so a module of a step is in the next
SECOND = [(39.5, 2.0), (40.0, -4.0), (40.5, -10.0), (41.0, -16.0)]
THIRD = [(30.5, -17.0), (20.0, -18.0), (9.5, -19.0), (-1.0, -20.0)]     # along the side from the last of SECOND


def project():
    p = model.Project(name='Primo lato')
    p.site = model.Site(lat=45.52, lon=9.04, address='')
    return p


def bearings(quads):
    """The bearings (0-180) of the sides of the modules."""
    out = set()
    for q in quads:
        for (x0, y0), (x1, y1) in zip(q, q[1:] + q[:1], strict=True):
            out.add(round(math.degrees(math.atan2(x1 - x0, y1 - y0)) % 180.0, 2) % 180.0)
    return out


def centres(quads):
    return [(sum(c[0] for c in q) / 4, sum(c[1] for c in q) / 4) for q in quads]


def within(point, others, tolerance=0.01):
    return any(math.dist(point, o) <= tolerance for o in others)


class FirstSide(unittest.TestCase):
    def setUp(self):
        QApplication.instance() or QApplication([])
        self.c = PlanController(project(), manage_layout=False)
        self.c.setTool('subfield')
        self.drawing = DrawingMachine(self.c.session.project)
        self.drawing.set_tool('subfield', fill='modules')
        self.drawing.click(A)
        self.drawing.click(B)

    def tearDown(self):
        self.c.close()

    def steps(self, points):
        """The modules of the preview at each pointer's position."""
        out = []
        for point in points:
            self.drawing.move(point)
            modules = self.drawing.preview['modules']
            self.assertFalse(modules.get('estimated', False))
            self.assertTrue(modules['quads'], point)
            out.append(modules['quads'])
        return out

    def assert_along_first_side(self, quads, where):
        self.assertEqual(bearings(quads), {BEARING, (BEARING + 90.0) % 180.0}, where)

    def test_the_preview_follows_the_first_side_and_stays_on_its_grid(self):
        for side, points in (('second', SECOND), ('third', THIRD)):
            if side == 'third':
                self.drawing.click(SECOND[-1])
            steps = self.steps(points)
            for point, quads in zip(points, steps, strict=True):
                self.assert_along_first_side(quads, (side, point))
            # anchored to the first side: a module of a step stands where it stood at the next, the ring only grew
            for before, after in zip(steps, steps[1:], strict=False):
                now = centres(after)
                self.assertTrue(all(within(c, now) for c in centres(before)))

    def test_closing_lays_the_modules_of_the_last_preview(self):
        self.drawing.move(SECOND[-1])
        self.drawing.click(SECOND[-1])
        last = self.steps(THIRD)[-1]
        self.drawing.click(THIRD[-1])
        command = self.drawing.finish()[0]
        self.c._run(lambda: [command])
        p = self.c.session.project
        sf = p.subfields[-1]
        self.assertTrue(sf.flush)
        laid = manual.corners(p, sf, manual.rows_now(p, sf))
        self.assertEqual(len(laid), len(last))
        mine = centres(laid)
        self.assertTrue(all(within(c, mine) for c in centres(last)))
        self.assert_along_first_side(laid, 'laid')


if __name__ == '__main__':
    unittest.main()
