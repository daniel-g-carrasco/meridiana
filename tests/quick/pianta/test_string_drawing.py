"""R467: the string being drawn by hand and the string labels, pure scene and installed window."""
import math
import unittest

from PySide6.QtCore import QPointF, QRectF
from PySide6.QtTest import QTest

import _setup
from meridiana.app.session import ProjectSession
from meridiana.gui.backend.plan_edit import PlanEditor
from quick.aiuti.puntini import assert_dots_follow, dots_layer, drawn_dots
from quick.pianta import test_edit
from quick.pianta import test_edit_window as edit

setUpModule = edit.setUpModule


def rows_of(result):
    rows = {}
    for m in result.modules:
        rows.setdefault(round(m.centre[1], 3), []).append(m)
    return [sorted(r, key=lambda m: m.centre[0]) for _y, r in sorted(rows.items())]


class DraftScene(unittest.TestCase):
    def setUp(self):
        self.session = ProjectSession(test_edit.project())
        self.editor = PlanEditor(self.session)
        self.result = self.session.project.fill(self.session.project.subfields[0])
        self.editor.set_results({"s1": self.result})
        self.editor.set_phase("plant")
        self.row = rows_of(self.result)[0][:4]

    def draft_of(self, count):
        e = self.editor
        e.start_draft()
        for m in self.row[:count]:
            e.click(m.centre)
        return e.wiring_scene(.02)

    def test_draft_modules_look_like_a_finished_string_and_only_the_last_is_outlined(self):
        scene = self.draft_of(3)
        fills = [o for o in scene["objects"] if o.get("draft") and o["kind"] == "string_fill"]
        self.assertEqual(len(fills), 3)
        self.assertEqual({o["stroke"] for o in fills}, {"transparent"}, "no outline on every module")
        self.assertEqual({o["fill"][-2:] for o in fills}, {f"{140:02x}"}, "the alpha of a finished string")
        current = [o for o in scene["objects"] if o["kind"] == "string_current"]
        self.assertEqual(len(current), 1)
        self.assertEqual(current[0]["fill"], "transparent")
        last = self.row[2].corners
        self.assertEqual(current[0]["points"], [[float(x), -float(y)] for x, y in last])
        red = [o["points"] for o in scene["objects"] if o["kind"] == "unwired"]
        for m in self.row[:3]:
            self.assertNotIn([[float(x), -float(y)] for x, y in m.corners], red, "being wired: not red")

    def test_draft_connects_the_modules_without_arrowheads(self):
        scene = self.draft_of(3)
        self.assertNotIn("string_arrow", {o["kind"] for o in scene["objects"]})
        self.assertTrue(any(o["kind"] == "string_line" and o.get("draft") for o in scene["objects"]))

    def test_numbers_carry_the_string_direction(self):
        scene = self.draft_of(3)
        numbers = [x for x in scene["labels"] if x["kind"] == "number" and x.get("draft")]
        self.assertEqual([x["number"] for x in numbers], [1, 2, 3])
        a, b = self.row[0].centre, self.row[2].centre
        along = ((b[0]-a[0]) / math.dist(a, b), (b[1]-a[1]) / math.dist(a, b))
        for x in numbers:
            self.assertAlmostEqual(math.hypot(x["dirX"], x["dirY"]), 1.0)
            self.assertAlmostEqual(x["dirX"]*along[0]+x["dirY"]*along[1], 1.0, places=6)

    def test_selected_and_unselected_strings_show_their_routes_without_arrowheads(self):
        rows = rows_of(self.result)
        self.session.project.energy["strings"] = {"runs": [
            {"inverter": 1, "mppt": 1, "modules": ["s1/" + m.key for m in rows[0][:4]]},
            {"inverter": 1, "mppt": 2, "modules": ["s1/" + m.key for m in rows[1][:4]]}]}
        self.editor.chosen_string = 0
        objects = self.editor.wiring_scene(.02)["objects"]
        self.assertNotIn("string_arrow", {o["kind"] for o in objects})
        self.assertEqual({o["run"] for o in objects if o["kind"] == "string_line"}, {0, 1})


def covers(rect, centre, radius=4.0):
    qx = min(max(centre.x(), rect.left()), rect.right())
    qy = min(max(centre.y(), rect.top()), rect.bottom())
    return (qx-centre.x())**2 + (qy-centre.y())**2 < radius**2


def mark_of(pill):
    """The state's sign of a string's pill: beside the pill (upright), not inside it (turned with it)."""
    return next((o for o in pill.parentItem().childItems() if o.metaObject().className().startswith('PlanSymbol')
                 and o.isVisible()), None)


class LabelsWindow(unittest.TestCase):
    setUp = edit.EditWindowTest.setUp
    tearDown = edit.EditWindowTest.tearDown
    visual = edit.EditWindowTest.visual

    def descendants(self, item):
        for child in item.childItems():
            yield child
            yield from self.descendants(child)

    def strings(self, count=8):
        rows = rows_of(self.result)
        self.session.edit('String fixture', lambda p: p.energy.update(strings={'runs': [
            {'inverter': 1, 'mppt': 1 + i, 'modules': ['s1/' + m.key for m in rows[i][:count]]} for i in range(3)]}))
        self.controller.setPhase('plant')
        return rows

    def dots(self):
        return [self.plan.screen(d['x'], d['y']) for d in self.controller.dots]

    def labels(self, kind):
        out = []
        for o in self.descendants(self.plan):
            if o.objectName().startswith(f'stringLabel-{kind}-'):
                out.append(o)
        return out

    def test_r514_the_state_disc_has_its_room_and_both_ends_are_alike(self):
        self.strings()
        c = self.controller
        c.set_string_details(c._module_tips, c._module_tip_default, c.editor.string_optimizers, {0: 'fail', 1: 'warn', 2: 'fail'})
        for zoom, kind in ((64, 'near'), (3, 'far')):
            self.plan.setProperty('zoom', zoom)
            self.plan.setProperty('panX', 300)
            self.plan.setProperty('panY', 500)
            QTest.qWait(250)
            # R707: from far the strings' names give way to one pill for each inverter, with its state alone
            pills = [o for o in self.labels('inverter' if kind == 'far' else 'name') if o.width() > o.height() and o.isVisible()]
            self.assertTrue(pills, kind)
            if kind == 'far':
                self.assertFalse([o for o in self.labels('name') if o.isVisible()], 'no name of a string from far')
            for pill in pills:
                parts = list(pill.childItems())
                dot = next((o for o in parts if o.metaObject().className() == 'QQuickRectangle' and o.isVisible()
                            and o.width() == o.height() and o.width() < pill.height()), None)
                self.assertEqual(dot is None, kind == 'far', 'a string has its colour in a disc, an inverter has none')
                text = next(o for o in parts if o.metaObject().className() == 'QQuickText')
                mark = mark_of(pill)
                corner = pill.mapFromItem(mark, QPointF(0, 0))         # beside the pill, upright: where it stands on it
                mark_x, mark_y = corner.x(), corner.y()
                h = pill.height()
                gap = pill.width() - mark_x - mark.width()
                self.assertAlmostEqual(mark_y, (h - mark.height()) / 2, delta=.01, msg=kind)        # in the middle
                self.assertAlmostEqual(gap, mark_y, delta=.01, msg=kind)                            # round the end
                # R577: both ends alike means each mark in the centre of its round end (the dot is smaller than the
                # disc: as far from the edge as the disc, it stood 3 px off the centre)
                if dot is not None:
                    self.assertAlmostEqual(dot.x() + dot.width() / 2, h / 2, delta=.01, msg=kind)
                self.assertAlmostEqual(mark_x + mark.width() / 2, pill.width() - h / 2, delta=.01, msg=kind)
                end = text.x() + text.property('contentWidth')
                self.assertLessEqual(end, mark_x + .01, (kind, text.property('text'), end, mark_x))   # never under

    def test_r580_the_strings_lines_lie_over_the_outlines_of_what_is_chosen(self):
        # the outline of a chosen sub-field cut the lines of its strings: the outlines of the selection and of the
        # hover lie over the strings' fills (a chosen module shows) and under their lines
        self.strings()
        layer = self.visual('worldLayer')
        self.assertIsNotNone(layer)
        order = [o.objectName() for o in layer.childItems()]
        marks = order.index('highlightLayer')
        for name in ('wireFills', 'unwiredBatch', 'draftFills'):
            self.assertLess(order.index(name), marks, name)
        for name in ('wiresBatch', 'optimizerBatch', 'draftWires', 'draftBand'):
            self.assertGreater(order.index(name), marks, name)

    def test_labels_lie_over_every_dot_and_cover_none(self):
        self.strings()
        self.controller.chooseString(1)
        for angle in (0, 30, 115):
            for zoom in (40, 64):
                self.plan.setProperty('bearing', angle)
                self.plan.setProperty('zoom', zoom)
                self.plan.setProperty('panX', 300)
                self.plan.setProperty('panY', 500)
                # the labels are laid out at the settled zoom, 300 ms after the last change (R541): wait for it,
                # not for a fixed time (read before it, a label only scaled could still lie on a dot)
                self.assertTrue(_setup.wait_until(edit.APP, lambda z=zoom: abs(self.plan.property('settledZoom') - z) < 1e-6,
                                                  5.0), (angle, zoom))
                # then the names laid out for that zoom: the chosen string's three (a fixed 50 ms read, under load,
                # the names of every string still shown before the layout)
                self.assertTrue(_setup.wait_until(edit.APP, lambda: len(self.labels('name')) == 3, 5.0),
                                (angle, zoom, len(self.labels('name'))))
                # and the numbers laid out with them: under load they came a turn after the names (a number of the
                # layout before over a dot, once on Windows); a number that stays on a dot still fails below
                def hits():
                    dots = self.dots()
                    return [d for label in self.labels('name') + self.labels('number')
                            for d in dots if covers(label.mapRectToScene(QRectF(0, 0, label.width(), label.height())), d)]
                _setup.wait_until(edit.APP, lambda: not hits(), 3.0)
                dots = self.dots()
                self.assertTrue(dots)
                # R706: the dots are a layer of the drawing; the labels' layer stands over the drawing's. R732: the
                # pills stay, so the three names can show before the dots of the chosen string are drawn: wait for those
                self.assertTrue(_setup.wait_until(edit.APP, lambda: len(drawn_dots(self.plan)) == len(self.controller.dots), 5.0),
                                (angle, zoom, len(drawn_dots(self.plan)), len(self.controller.dots)))
                assert_dots_follow(self, self.plan, self.controller.dots)
                dot_items = [dots_layer(self.plan)]
                def layer(item):
                    while item.parentItem() is not self.plan:
                        item = item.parentItem()
                    return item
                names, numbers = self.labels('name'), self.labels('number')
                self.assertEqual(len(names), 3, (angle, zoom))
                self.assertTrue(numbers)
                for label in names + numbers:
                    self.assertGreater(layer(label).z(), max(layer(d).z() for d in dot_items), 'labels over the dots')
                    rect = label.mapRectToScene(QRectF(0, 0, label.width(), label.height()))
                    hit = [d for d in dots if covers(rect, d)]
                    self.assertEqual(hit, [], (label.objectName(), angle, zoom, rect))
        self.assertFalse(self.warnings, self.warnings)

    def settled(self, angle, zoom, names=3):
        """The plan turned by `angle` at `zoom`, settled, its names laid out."""
        self.plan.setProperty('bearing', angle)
        self.plan.setProperty('zoom', zoom)
        self.plan.setProperty('panX', 300)
        self.plan.setProperty('panY', 500)
        self.assertTrue(_setup.wait_until(edit.APP, lambda: abs(self.plan.property('settledZoom') - zoom) < 1e-6, 5.0))
        self.assertTrue(_setup.wait_until(edit.APP, lambda: len(self.labels('name')) == names, 5.0),
                        (angle, zoom, len(self.labels('name'))))
        _setup.wait_until(edit.APP, lambda: False, .1)

    def leader_of(self, pill):
        """The leader drawn for a pill (`stringLeader` beside it), or None; its ends on the scene."""
        anchor = pill.parentItem()
        leader = next((o for o in self.descendants(anchor) if o.objectName() == 'stringLeader' and o.isVisible()), None)
        if leader is None:
            return None
        return anchor.mapToScene(leader.property('start')), anchor.mapToScene(leader.property('end'))

    def test_the_leader_joins_the_name_to_its_strings_first_dot_at_every_bearing(self):
        # Piano dei ritocchi del 10/12/2026, punto 3 (Daniel: «le linee tra pillole e stringhe fanno schifo»; variant A
        # «spillo» chosen): the leader's start was computed on the screen and drawn inside the turned pill, so with a
        # turned plan it ended beside the pill or across its head. Now every name is pinned to its string's first dot:
        # the leader leaves the edge of the name's coloured disc and ends on the dot, at every bearing.
        self.strings()
        self.controller.chooseString(1)
        line, unpinned = None, []
        for angle in (0, 30, 115, 200):
            self.settled(angle, 40)
            layer = next(o for o in self.descendants(self.plan) if o.objectName() == 'stringLabels')
            line, disc = layer.property('line'), layer.property('disc')
            for pill in self.labels('name'):
                record = pill.property('modelData')
                record = record.toVariant() if hasattr(record, 'toVariant') else record
                dot = self.plan.screen(record['item']['x'], record['item']['y'])
                ends = self.leader_of(pill)
                if ends is None:
                    unpinned.append((angle, pill.objectName()))
                    continue
                start, end = ends
                self.assertLess(math.hypot(end.x() - dot.x(), end.y() - dot.y()), 1.0, (angle, pill.objectName(), end, dot))
                centre = pill.mapToScene(QPointF(line / 2, line / 2))      # the coloured disc at the start of the pill
                self.assertAlmostEqual(math.hypot(start.x() - centre.x(), start.y() - centre.y()), disc / 2, delta=1.0,
                                       msg=(angle, pill.objectName(), start, centre))
                # out of the disc towards the dot, never back across the pill
                out = (start.x() - centre.x()) * (dot.x() - start.x()) + (start.y() - centre.y()) * (dot.y() - start.y())
                self.assertGreater(out, 0, (angle, pill.objectName()))
            for pill in self.labels('number'):
                ends = self.leader_of(pill)
                if ends is None:
                    continue
                record = pill.property('modelData')
                record = record.toVariant() if hasattr(record, 'toVariant') else record
                dot = self.plan.screen(record['item']['x'], record['item']['y'])
                start, end = ends
                # a number's leader stops short of its module's dot
                self.assertLess(math.hypot(end.x() - dot.x(), end.y() - dot.y()), 7, (angle, pill.objectName(), end, dot))
                self.assertGreater(math.hypot(start.x() - dot.x(), start.y() - dot.y()),
                                   math.hypot(end.x() - dot.x(), end.y() - dot.y()), (angle, pill.objectName()))
        self.assertIsNotNone(line)
        self.assertEqual(unpinned, [], 'every name has its pin')
        self.assertFalse(self.warnings, self.warnings)

    def test_the_state_sign_stands_upright_at_every_bearing(self):
        # Piano dei ritocchi del 10/12/2026, punto 2 (16.png: the green tick of a turned name was a 13 px image turned
        # with the pill and sampled without smoothing, its edge in steps): the sign never turns with its pill, and
        # stands in the middle of the pill's round end.
        self.strings()
        for angle in (30, 115):
            self.settled(angle, 40)
            pills = self.labels('name')
            self.assertTrue(any(abs(p.rotation()) > 1 for p in pills), (angle, 'the names are turned'))
            for pill in pills:
                mark = mark_of(pill)
                turned, node = 0.0, mark
                while node is not None:
                    turned += node.rotation()
                    node = node.parentItem()
                self.assertAlmostEqual(turned % 360, 0, delta=1e-6, msg=(angle, pill.objectName()))
                h = pill.height()
                end = pill.mapToScene(QPointF(pill.width() - h / 2, h / 2))
                middle = mark.mapToScene(QPointF(mark.width() / 2, mark.height() / 2))
                self.assertLess(math.hypot(end.x() - middle.x(), end.y() - middle.y()), .6, (angle, pill.objectName()))

    def test_numbers_stay_next_to_their_module(self):
        rows = self.strings(count=6)
        self.controller.chooseString(0)
        self.plan.setProperty('zoom', 64)
        QTest.qWait(180)
        for label in self.labels('number'):
            record = label.property('modelData')
            if hasattr(record, 'toVariant'):
                record = record.toVariant()
            module = rows[0][record['item']['number']-1]
            centre = self.plan.screen(*module.centre)
            actual = label.mapToScene(QPointF(label.width()/2, label.height()/2))
            self.assertLess((centre-actual).manhattanLength(), 40)

    def test_r555_a_name_is_the_sides_pill_and_gives_way_in_one_manner(self):
        # R555 (14) (Daniel 09/11/2026: «a un certo zoom le pillole delle stringhe perdono i segni a destra senza motivo
        # (lo spazio guadagnato è quasi nullo); più simili a quelle delle quote dei lati»). Before: between 6 and 14 px
        # a module the name lost its state for 3 px (70 -> 67), 22 px high against the sides' 19, and under 6 px it
        # was a bare disc of 12 px of its own drawing.
        self.strings()
        c = self.controller
        c.set_string_details(c._module_tips, c._module_tip_default, c.editor.string_optimizers, {0: 'ok', 1: 'warn', 2: 'fail'})
        size = c.property('moduleSize')
        widths, line = {}, None
        for level, pixels in (('near', 20), ('mid', 9), ('far', 4)):
            self.plan.setProperty('zoom', pixels / size)
            self.plan.setProperty('panX', 300)
            self.plan.setProperty('panY', 500)
            layer = next(o for o in self.descendants(self.plan) if o.objectName() == 'stringLabels')
            # laid out at the settled zoom: the level of this zoom, its names there
            # R707: a name for each string from the strings' scale; below it one pill for each inverter (the three
            # strings are one inverter's: one pill), with how many strings it has, and from far its name alone
            kind = 'name' if level == 'near' else 'inverter'
            _setup.wait_until(edit.APP, lambda layer=layer, level=level, kind=kind: layer.property('level') == level and any(
                o.isVisible() for o in self.labels(kind)), 5)
            self.assertEqual(layer.property('level'), level)
            line = layer.property('line')
            names = [o for o in self.labels(kind) if o.isVisible()]
            self.assertEqual(len(names), 3 if level == 'near' else 1, level)
            if level != 'near':
                self.assertFalse([o for o in self.labels('name') if o.isVisible()], level)
                said = names[0].property('value')
                self.assertEqual(('·' in said, said.startswith('Inverter 1')), (level == 'mid', True), said)
            for pill in names:
                kinds, meta = [], pill.metaObject()
                while meta is not None:
                    kinds.append(meta.className())
                    meta = meta.superClass()
                self.assertTrue(any(k.startswith('LengthPill') for k in kinds), ('the sides\' pill', kinds))
                self.assertAlmostEqual(pill.height(), line, delta=.01, msg=level)
                marks = [o for o in [mark_of(pill)] if o is not None]
                widths.setdefault(level, set()).add(round(pill.width(), 2))
                self.assertEqual(len(marks), 1, f'{level}: the state at the end of the name')
        self.assertGreater(min(widths['mid']), max(widths['far']), 'from far the inverter says its name alone')
        self.assertFalse(self.warnings, self.warnings)


if __name__ == "__main__":
    unittest.main()
