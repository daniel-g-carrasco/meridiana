"""The one bar of the heavy jobs in the status bar (R598, docs/studio/48-lavori-pesanti.md, chapters 4 and 5): one job
and two, Cancel, the year adopted from shell_compute, and the guard of the window while a job runs in its process."""
import tempfile
import time
import unittest
from pathlib import Path

import shiboken6
from PySide6.QtCore import QPointF, QUrl
from PySide6.QtQml import QQmlComponent, QQmlEngine
from PySide6.QtQuick import QQuickItem

import _setup
from _fixtures import capannone
from meridiana.app.work import sample
from meridiana.gui.application import QuickWindow, create_app
from meridiana.gui.style.design import Motion, Size, Space
from meridiana.i18n import _
from quick.aiuti.finestra_libera import settled, window_stays_free
from quick.gestures import click, item, point, wait_for_layout
from quick.aiuti.tempi import timed


class WorkBar(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = _setup.qt_or_skip()
        create_app()
        cls.folder = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        cls.host = QuickWindow(capannone(), Path(cls.folder.name), theme={'theme': 'light'})
        cls.work = cls.host.work
        cls.center = cls.work.center
        cls.win = cls.host.window
        cls.win.resize(1400, 900)
        cls.win.show()

    @classmethod
    def tearDownClass(cls):
        cls.host.close()
        cls.folder.cleanup()

    def setUp(self):
        # the checks too (app/checks_job.Feed): asked after the year or the layout of the test before, their job
        # joined the next test's on a loaded machine (a second row, the pill shown, 27/11/2026); quiet for a moment,
        # not at the first poll that finds no row
        feed, since = self.host.bridge.checks_feed, []

        def quiet():
            # the bar too: the row of a job that ended well stays a moment with its tick (the kit, 11/12/2026)
            if self.host.bridge.busy or feed.busy() or self.work.rows or self.bar().isVisible():
                since.clear()
                return False
            since[:] = since or [time.perf_counter()]
            return time.perf_counter() - since[0] >= 0.5
        self.assertTrue(_setup.wait_for(quiet, 60000), 'the opening of the window and the checks have ended')

    def tearDown(self):
        for row in list(self.center.rows()):
            handle = self.center.find(row['id'])
            if handle is not None and not handle.adopted:
                self.center.cancel(handle)

    def bar(self, name='statusProgress'):
        return item(self.win, name)

    def submit(self, request=None, slot=None):
        got = {'partial': [], 'done': []}
        handle = self.center.submit(sample.kind(), request or {'steps': 60, 'pause': 0.05}, slot=slot,
                                    on_partial=lambda k, d: got['partial'].append(k),
                                    on_done=lambda r, stale: got['done'].append(r))
        return handle, got

    def test_one_job_shows_past_the_wait_with_what_it_does_its_bar_and_cancel(self):
        start = time.perf_counter()
        handle, _got = self.submit()
        self.assertFalse(self.bar().isVisible(), 'not before Theme.motion.PATIENCE')
        self.assertTrue(_setup.wait_for(lambda: self.bar().isVisible()))
        shown = time.perf_counter() - start
        delay = Motion.PATIENCE / 1000
        self.assertGreaterEqual(shown, delay - 0.01)
        self.assertLess(shown, delay + 0.10)
        self.assertEqual(self.bar('statusProgressText').property('text'), _('Counting'))
        self.assertFalse(self.bar('statusProgressPhase').isVisible(), 'a phase that is the title is not said twice')
        self.assertTrue(_setup.wait_for(lambda: self.bar('statusProgressBar').property('value') > 0))
        self.assertFalse(self.bar('statusProgressBar').property('indeterminate'))
        self.assertTrue(self.bar('statusProgressPercent').property('text').endswith(' %'))
        self.assertTrue(self.bar('statusProgressCancel').isVisible())
        self.assertFalse(self.bar('statusProgressMore').isVisible())
        # Cancel takes effect at once. The row fades after its minimum display time.
        cancel = self.bar('statusProgressCancel')
        clicked = time.perf_counter()
        click(self.app, self.win, point(cancel))
        self.assertEqual(handle.state, 'cancelled')
        self.assertFalse(cancel.isEnabled())
        self.assertLess(time.perf_counter() - clicked, 0.05)
        self.assertIsNone(self.bar().property('held'))
        self.assertTrue(_setup.wait_for(lambda: not self.bar().isVisible()))

    def test_two_jobs_the_first_and_a_pill_that_opens_the_others(self):
        first, _got = self.submit(slot='first')
        second, _got2 = self.submit(slot='second')
        self.assertTrue(_setup.wait_for(lambda: self.bar().isVisible() and len(self.work.rows) == 2))
        pill = self.bar('statusProgressMore')
        self.assertTrue(pill.isVisible())
        # laid out (the Row places a child shown at its next polish): beside the first row's Cancel
        cancel = self.bar('statusProgressCancel')
        self.assertTrue(_setup.wait_for(lambda: point(pill).x() > point(cancel).x() + cancel.width() / 2))
        self.assertEqual(pill.property('text'), '1')
        listing = self.bar('statusProgressList')
        self.assertFalse(listing.property('opened'))
        click(self.app, self.win, point(pill))
        self.assertTrue(_setup.wait_for(lambda: listing.property('opened')))
        rows = [i for i in every_item(self.win) if i.objectName() == 'workCancel' and i.isVisible()]
        self.assertEqual(len(rows), 1, 'one row in the list: the other job')
        click(self.app, self.win, point(rows[0]))
        self.assertEqual(second.state, 'cancelled')
        self.assertEqual(first.state in ('waiting', 'running'), True)
        self.assertTrue(_setup.wait_for(lambda: not listing.property('opened')))
        self.assertFalse(pill.isVisible())

    def test_the_bar_says_the_job_its_phase_its_percentage_and_the_time_left(self):
        now = [1000.0]
        clock, self.center.clock = self.center.clock, lambda: now[0]
        self.addCleanup(setattr, self.center, 'clock', clock)
        handle = self.center.adopt('Sun map', cancel=lambda: None, slot='adopted')
        self.addCleanup(handle.end)
        handle.progress(0, 100, 'preview')
        self.assertTrue(_setup.wait_for(lambda: self.bar().isVisible()))
        self.assertEqual(self.bar('statusProgressText').property('text'), _('Sun map'))
        self.assertEqual(self.bar('statusProgressPhase').property('text'), _('preview'))
        self.assertTrue(self.bar('statusProgressPhase').isVisible())
        # R607: the column of the time is kept empty while there is none (the time that comes moves nothing)
        self.assertEqual(self.bar('statusProgressLeft').property('text'), '', 'no time before 5 s of data: none made up')
        now[0] += 6
        handle.progress(60, 100, 'finest tiles')
        self.assertTrue(_setup.wait_for(lambda: self.bar('statusProgressLeft').property('text') != ''))
        self.assertEqual(self.bar('statusProgressLeft').property('text'), '· ' + _('about {n} s').format(n=4))
        self.assertEqual(self.bar('statusProgressPhase').property('text'), _('finest tiles'))
        self.assertEqual(self.bar('statusProgressPercent').property('text'), '60 %')
        self.win.resize(1400, 900)  # show() may have clamped the initial size to the offscreen display
        # At full width the whole row fits. In a narrow window Casa reserves
        # the percentage and Cancel, shortens the title and drops the estimate.
        settled(self.win)
        wait_for_layout(self.win)
        for name in ('statusProgressText', 'statusProgressPercent', 'statusProgressLeft', 'statusProgressCancel'):
            self.assertTrue(self.bar(name).isVisible(), name)
            self.assertFalse(self.bar(name).property('truncated'), name)
        try:
            self.win.resize(800, 900)
            help_button = self.bar('statusHelp')
            cancel = self.bar('statusProgressCancel')
            self.assertTrue(_setup.wait_for(lambda: self.win.width() == 800
                                            and right(cancel) <= point(help_button).x() - help_button.width() / 2))
            wait_for_layout(self.win)
            title = self.bar('statusProgressText')
            self.assertTrue(title.isVisible())
            self.assertGreater(title.width(), 0)
            self.assertEqual(self.bar('statusProgressLeft').isVisible(), title.parentItem().width() >= Size.READING)
            for name in ('statusProgressPercent', 'statusProgressCancel'):
                part = self.bar(name)
                self.assertTrue(part.isVisible(), name)
                self.assertLessEqual(right(part), 800, name)
                if part.property('truncated') is not None:
                    self.assertFalse(part.property('truncated'), name)
        finally:
            self.win.resize(1400, 900)
            settled(self.win)               # the window laid out again before the next test (the guard) measures

    def test_a_job_that_ended_well_leaves_a_tick_and_an_end_not_told_leaves_none(self):
        """The kit's bar (11/12/2026): the row of a job that ended well stays with its thread turned into a tick, then
        goes. The kit reports an adopted job without an explicit outcome as unspecified. Only an explicit
        success gets the tick, never an unspecified outcome or failure."""
        from meridiana.gui.backend.work import finish
        ends = []
        self.work.ended.connect(lambda row, state: ends.append(state))

        def run(end):
            handle = self.center.adopt('Sun map', cancel=lambda: None, slot='adopted')
            handle.progress(40, 100, 'preview')
            self.assertTrue(_setup.wait_for(lambda: self.bar().isVisible()))
            end(handle)
            _setup.wait_for(lambda: self.bar().property('held') is not None, 400)
            return self.bar().property('held') is not None
        self.assertTrue(run(lambda handle: finish(handle, 'done')), 'a job that ended well keeps its row with the tick')
        self.assertTrue(_setup.wait_for(lambda: self.bar('statusProgressDone').isVisible(), 3000))
        self.assertFalse(self.bar('statusProgressCancel').property('enabled'))
        self.assertTrue(_setup.wait_for(lambda: not self.bar().isVisible(), 6000), 'the tick goes by itself')
        self.assertFalse(run(lambda handle: handle.end()), 'an end not told is not ticked')
        self.assertTrue(_setup.wait_for(lambda: not self.bar().isVisible(), 3000))
        self.assertFalse(run(lambda handle: finish(handle, 'failed')), 'a failure is not ticked')
        self.assertEqual(ends[-3:], ['done', 'unspecified', 'failed'])

    def test_a_page_shows_the_row_of_its_own_job_by_its_slot(self):
        component = QQmlComponent(self.host.engine)
        component.setData(b'import QtQuick\nimport Meridiana.Controls as M\nM.WorkRow { row: work.slots.mine }',
                          QUrl('file:///work_row_of_a_page.qml'))
        row = component.create()
        self.assertIsNotNone(row, component.errorString())
        QQmlEngine.setObjectOwnership(row, QQmlEngine.ObjectOwnership.CppOwnership)
        row.setParentItem(self.win.contentItem())      # in a page of the window
        self.addCleanup(lambda: shiboken6.isValid(row) and (row.setParentItem(None), row.deleteLater()))
        self.assertFalse(row.property('visible'), 'no job in the slot: the row is hidden')
        handle, _got = self.submit(slot='mine')
        self.assertTrue(_setup.wait_for(lambda: 'mine' in self.work.slots))
        self.assertEqual(self.work.slots['mine']['id'], handle.id)
        self.assertTrue(row.property('visible'), (row.property('row'), row.property('job'), self.host.warnings[-3:]))
        self.assertEqual(row.findChild(QQuickItem, 'workText').property('text'), _('Counting'))
        self.center.cancel(handle)
        self.assertTrue(_setup.wait_for(lambda: not row.property('visible')))
        self.assertNotIn('mine', self.work.slots)

    def test_the_year_is_adopted_and_cancelled_from_the_same_bar(self):
        bridge = self.host.bridge
        step = _('Production: {what} ({n} of {total})').format(what='the sun', n=2, total=8)
        bridge._busy, bridge._progress = True, {'fraction': 0.25, 'text': step}
        bridge.progressChanged.emit()
        bridge.stateChanged.emit()
        self.assertTrue(_setup.wait_for(lambda: self.bar().isVisible()))
        self.assertEqual(self.bar('statusProgressText').property('text'), _('Production'))
        phase = self.bar('statusProgressPhase').property('text')
        self.assertTrue(phase.startswith('the sun (2 ') and phase.endswith(' 8)'), phase)
        self.assertEqual(self.bar('statusProgressPercent').property('text'), '25 %')
        self.assertAlmostEqual(self.bar('statusProgressBar').property('value'), 0.25)
        click(self.app, self.win, point(self.bar('statusProgressCancel')))
        self.assertFalse(bridge.computing, 'the bar\'s Cancel is the year\'s cancelCompute')
        self.assertTrue(_setup.wait_for(lambda: not self.bar().isVisible()))
        self.assertEqual(self.center.rows(), [])

    def test_a_real_year_shows_in_the_one_bar(self):
        bridge = self.host.bridge
        bridge.recompute()
        self.assertTrue(_setup.wait_for(lambda: any(r['slot'] == 'year' and r['title'] in (_('Production'), _('Computing…'))
                                                    for r in self.work.rows), 10000))
        self.assertTrue(_setup.wait_for(lambda: not bridge.busy, 120000), bridge.error)
        self.assertTrue(_setup.wait_for(lambda: not self.work.rows, 5000))

    @timed('no call of the window over its few ms')
    def test_the_window_stays_free_while_a_job_runs_in_its_process(self):
        settled(self.win)                   # the window still from the tests before (study 48, chapter 5)
        with window_stays_free(self.center) as seen:
            _handle, got = self.submit({'steps': 30, 'pause': 0.03})
            self.assertTrue(_setup.wait_for(lambda: got['done'], 30000))
        self.assertGreater(seen.calls, 30, seen)
        print(f'\n  guard, sample job in a process: {seen}')
        # the guard is red when one delivery on the window's thread takes 20 ms
        with self.assertRaises(AssertionError) as caught:
            with window_stays_free(self.center, strict=True):
                got = {'done': []}
                self.center.submit(sample.kind(), {'steps': 5, 'pause': 0.02}, on_partial=lambda k, d: work(0.02),
                                   on_done=lambda r, stale: got['done'].append(r))
                self.assertTrue(_setup.wait_for(lambda: got['done'], 30000))
        self.assertIn('count.on_partial', str(caught.exception))
        print(f'  guard, 20 ms on the window: {caught.exception}')

    def test_what_is_left_waiting_comes_after_a_rest_not_after_a_period_each(self):
        """The pieces of a result (the views told of a layout one by one): the next turn as soon as the window has
        had as long as the last one took, not a period later (seventeen pieces 50 ms apart: the deletion ended
        0,56 s later than before the jobs, measured on screen)."""
        from meridiana.gui.backend import work as work_backend
        self.assertEqual(work_backend.rest_after(0.5), work_backend.REST_MS)
        self.assertEqual(work_backend.rest_after(12.0), 12)
        self.assertEqual(work_backend.rest_after(400.0), work_backend.PERIOD_MS)
        settled(self.win)
        at = []

        def piece():                        # over a turn's budget: one piece a turn
            work(0.004)
            at.append(time.perf_counter())
        for index in range(8):
            self.center.piece(f'rest.{index}', piece)
        self.assertTrue(_setup.wait_for(lambda: len(at) == 8, 10000))
        gaps = sorted((b - a) * 1000 for a, b in zip(at, at[1:], strict=False))
        self.assertLess(gaps[len(gaps) // 2], work_backend.PERIOD_MS / 2, gaps)


class WordsAndBar(unittest.TestCase):
    """Daniel 27/11/2026 («Anteprima della relazione pagina 1 di 26», a wide gap, the bar, «81 %»: «dovrebbe essere
    molto minore tra il testo di caricamento e la barra, come fanno altri caricamenti»): in the status bar the bar
    stands a Theme.space.S after the words of every job, with a phase or without, short or long (then cut at
    ControlMetrics.workPhase), with a percentage or without; a count that runs in the phase does not move it."""
    setUpClass = classmethod(WorkBar.setUpClass.__func__)
    tearDownClass = classmethod(WorkBar.tearDownClass.__func__)
    setUp, tearDown, bar = WorkBar.setUp, WorkBar.tearDown, WorkBar.bar

    def gap(self):
        bar = self.bar('statusProgressBar')
        phase = self.bar('statusProgressPhase')
        words = phase if phase.isVisible() else self.bar('statusProgressText')
        end = words.mapToScene(QPointF(words.width(), 0)).x()
        return bar.mapToScene(QPointF(0, 0)).x() - end, bar, words

    def test_the_bar_stands_one_step_after_the_words_of_every_job(self):
        handle = self.center.adopt('Report preview', cancel=lambda: None, slot='adopted')
        self.addCleanup(handle.end)
        handle.progress(1, 26, 'page 1 of 26')
        self.assertTrue(_setup.wait_for(lambda: self.bar().isVisible()))
        lefts = {}
        for done, total, phase in ((1, 26, 'page 1 of 26'), (21, 26, 'page 21 of 26'), (3, 0, 'reading'),
                                   (5, 26, ''), (7, 26, 'reading the file, with more processes together, then the '
                                                         'roofs, the obstacles, the inner floors and the ground')):
            with self.subTest(phase=phase, total=total):
                handle.progress(done, total, phase)
                self.assertTrue(_setup.wait_for(lambda p=phase: self.bar('statusProgressPhase').property('text') == p))
                settled(self.win)
                gap, bar, words = self.gap()
                # Casa measures the actual layout gap separately from the space for digits.
                self.assertAlmostEqual(gap, Space.S, delta=1)
                self.assertLessEqual(words.width() - words.property('contentWidth'), 12)
                lefts[phase] = round(bar.mapToScene(QPointF(0, 0)).x())
        self.assertEqual(lefts['page 1 of 26'], lefts['page 21 of 26'], 'a count that runs does not move the bar')


def right(part):
    """The right edge of an item in the window."""
    return point(part).x() + part.width() / 2


def work(seconds):
    """`seconds` of computation on the calling thread (the window's, in the red case of the guard)."""
    end = time.perf_counter() + seconds
    while time.perf_counter() < end:
        pass


def every_item(window):
    out, pending = [], [window.contentItem()]
    while pending:
        node = pending.pop()
        out.append(node)
        pending.extend(node.childItems())
    overlay = window.contentItem().parentItem()
    if overlay is not None:
        pending = list(overlay.childItems())
        while pending:
            node = pending.pop()
            if node not in out:
                out.append(node)
                pending.extend(node.childItems())
    return out


if __name__ == '__main__':
    unittest.main()
