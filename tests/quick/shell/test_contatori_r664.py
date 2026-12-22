"""R664 (Daniel 16/11/2026, the four counts at the head of the Checks: «di questi tre tasti è poco evidente quando sono
attivi e quando disattivi») and R793 (Daniel 10/12/2026, the plan of the touches, point 4: the counts a sign and a
number with no frame, still a toggle of their level; no views, no «This phase» nor «This object»; the title «Checks»
on the same margin as every other docked title). A count lit shows its level, off it is faded; nought to
count, faded and not a button. The title stays where it stands in every card: the counts sit on its line."""
import os
import tempfile
import unittest
from pathlib import Path

from PySide6.QtCore import QPointF
from PySide6.QtGui import QFontMetricsF
from PySide6.QtTest import QSignalSpy

import _setup
from meridiana.app import jobs
from meridiana.core.rules.types import Item
from meridiana.gui.application import QuickWindow, create_app
from quick.aiuti.differential import connected_fixture
from quick.gestures import pump, wait_for

if os.environ.get('QT_QPA_PLATFORM') == 'offscreen':
    os.environ.setdefault('QSG_RENDER_LOOP', 'basic')


class Counts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = _setup.qt_or_skip()
        create_app()
        project = connected_fixture()
        results, keys, _laid = jobs.layout_of(project)
        cls.folder = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        cls.host = QuickWindow(project, Path(cls.folder.name), real_views=True, theme={'theme': 'light'})
        cls.host.bridge.accept_layout(cls.host.bridge.session.generation, results, keys)
        cls.win = cls.host.window
        cls.win.show()
        pump(80)
        # Offscreen clamps the initial show to its screen: resized after showing, as the other window fixtures do
        cls.win.resize(1400, 860)
        pump(800)
        cls.host.bridge.request_checks()
        wait_for(lambda: not cls.host.bridge.checks_feed.busy())
        cls.win.runCommand('focus_checks')
        pump(500)

    @classmethod
    def tearDownClass(cls):
        cls.host.close()
        cls.folder.cleanup()

    def find(self, name, under=None):
        pending = [under or self.win.contentItem()]
        while pending:
            o = pending.pop()
            if o.objectName() == name and o.isVisible():
                return o
            pending.extend(o.childItems())
        return None

    def title_of(self, card):
        """The Label of the card's title: the visible item of the head whose text is the card's title."""
        title = card.property('title')
        pending = [card]
        while pending:
            o = pending.pop()
            if o.isVisible() and o.property('text') == title and o.property('textStyle') == 'title':
                return o
            pending.extend(o.childItems())
        return None

    def ink_top(self, image, card, label):
        """The first row of the title's ink below the card's top, in logical pixels (the grab's ratio taken off)."""
        dpr = image.devicePixelRatio()
        top = card.mapToScene(QPointF(0, 0))
        box = label.mapRectToScene(label.boundingRect())
        ground = image.pixelColor(int((box.x() - 4) * dpr), int((box.y() + 2) * dpr))
        for y in range(int((top.y() + 2) * dpr), int(box.bottom() * dpr)):
            for x in range(int(box.x() * dpr), int((box.x() + min(box.width(), 60)) * dpr)):
                if abs(image.pixelColor(x, y).lightness() - ground.lightness()) > 80:
                    return y / dpr - top.y()
        return None

    def test_report_counts_change_without_invalidating_filtered_rows(self):
        checks = self.host.parts.controllers['checks']
        original = (checks.items, checks.extras, checks.names)
        levels = checks.shownLevels
        checks.show_items([Item('fail', 'layout', 'Visible check')],
                          extras=[Item('info', 'defaults', 'Delivery default')])
        checks.setLevels(['fail'])
        self.win.runCommand('focus_checks')
        count = self.find('checks-filter-info')
        self.assertEqual(count.property('number'), 0)
        rows = QSignalSpy(checks.rowsChanged)
        try:
            checks.setPhase('report')
            self.assertEqual(count.property('number'), 1)
            self.assertEqual(rows.count(), 0)
            checks.setPhase('model')
            self.assertEqual(count.property('number'), 0)
            self.assertEqual(rows.count(), 0)
        finally:
            checks.setPhase('model')
            checks.setLevels(levels)
            checks.show_items(*original)

    def test_a_count_is_a_toggle_of_its_level(self):
        checks = self.host.parts.controllers['checks']
        self.assertEqual(checks.shownLevels, ['fail', 'warn', 'info'], 'what passed is hidden until its count is lit')
        counts = checks.counts
        for lv in ('fail', 'warn', 'info', 'ok'):
            count = self.find('checks-filter-' + lv)
            with self.subTest(level=lv):
                self.assertIsNotNone(count)
                if not counts.get(lv):
                    self.assertFalse(count.isEnabled(), 'nought to count: not a button')
                    continue
                face = count.property('contentItem')
                lit = face.property('opacity')
                checks.toggleLevel(lv)
                pump(60)
                self.assertNotEqual(face.property('opacity'), lit, 'on and off differ')
                checks.toggleLevel(lv)
                pump(60)
                self.assertEqual(face.property('opacity'), lit)

    def test_no_views_nor_scopes_in_the_head(self):
        for name in ('checks-views', 'checks-scopes', 'checks-phase', 'checks-object'):
            self.assertIsNone(self.find(name), name)

    def test_the_title_stands_where_every_card_s_title_stands(self):
        panel, project = self.find('checksPanel'), self.find('leftPanel')
        titles = [self.title_of(card) for card in (panel, project)]
        self.assertTrue(all(titles), titles)
        offsets = [t.mapToScene(QPointF()).y() - c.mapToScene(QPointF()).y()
                   for t, c in zip(titles, (panel, project), strict=True)]
        self.assertAlmostEqual(offsets[0], offsets[1], delta=.5)
        image = self.win.grabWindow()
        inks = [self.ink_top(image, c, t) for c, t in zip((panel, project), titles, strict=True)]
        self.assertIsNotNone(inks[0])
        self.assertAlmostEqual(inks[0], inks[1], delta=1)
        # The head's row stands the docked card's body margin from its border (ControlMetrics.headInset, Daniel
        # 18/12/2026): the tallest thing in it (the cross) sets its height, the title in its middle. Its ink depends on
        # the selected font.
        title = titles[0]
        heading = title.parentItem().parentItem()  # the title and counts sit in a vertically centred Flow
        self.assertAlmostEqual(heading.y(), panel.property('headInset'), delta=.5)
        middle = title.mapToItem(heading, QPointF(0, title.height() / 2)).y()
        self.assertAlmostEqual(middle, heading.height() / 2, delta=.5)
        caps = QFontMetricsF(title.property('font')).capHeight()
        self.assertAlmostEqual(inks[0], offsets[0] + title.property('baselineOffset') - caps, delta=1.5)

    def test_the_counts_sit_on_the_title_s_line_left_of_the_cross_and_never_move(self):
        panel = self.find('checksPanel')
        title = self.title_of(panel)
        counts = self.find('checks-counts')
        close = self.find('cardClose', panel)
        middle = title.mapToScene(QPointF(0, title.height() / 2)).y()
        box = counts.mapRectToScene(counts.boundingRect())
        self.assertAlmostEqual(box.center().y(), middle, delta=1)
        self.assertLess(box.right(), close.mapToScene(QPointF()).x())
        self.assertGreater(box.left(), title.mapRectToScene(title.boundingRect()).right())

        def places():
            return [round(o.mapToScene(QPointF()).y(), 1) for o in (title, counts)] + [round(counts.mapToScene(QPointF()).x(), 1)]
        before = places()
        checks = self.host.parts.controllers['checks']
        session = self.host.bridge.session
        for kind, oid in (('building', 'b1'), ('site', ''), ('building', 'b1')):
            session.select(kind, oid)
            pump(150)
            self.assertEqual(places(), before, (kind, oid))
        checks.show_items([Item('warn', 'layout', 'Fixture', target=('building', 'b1'), detail='Detail')])
        checks.selectRow(0)
        pump(150)
        self.assertEqual(places()[:2], before[:2], 'the title and the counts stay with a check in hand')


if __name__ == '__main__':
    unittest.main()
