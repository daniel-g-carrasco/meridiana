"""Checks parity and real Quick gestures: R30, R125-130, R138, R153, R335, R345; the one table of R793 (Daniel
10/12/2026, variant A: one row per check, ordered by a click on a heading, no views nor «This phase» and «This
object», the counts a sign and a number, what «Ready for delivery» added in the Report phase)."""
import os
from pathlib import Path
import random
import unittest

import _setup
from _fixtures import capannone
from PySide6.QtCore import QPoint, QPointF, QSize, Qt, QUrl
from PySide6.QtGui import QColor
from PySide6.QtQml import QQmlComponent, QQmlEngine
from PySide6.QtQuick import QQuickWindow
from PySide6.QtTest import QTest
from shiboken6 import delete

from meridiana.core.rules import checks
from meridiana.app import jobs
from meridiana.i18n import setup
from meridiana.app.checks_job import gather_session
from meridiana.gui.backend.checks import ChecksBackend, install_checks
from meridiana.app.session import ProjectSession
from quick.aiuti.differential import canonical_project, normalized

setUpModule = _setup.keep_global_state


def sample():
    return [checks.Item("fail", "layout", "Falda: errore di posa", "Riferimento della verifica", ("subfield", "s1"),
                        ("edit", "subfield", "s1", {"params.shade_free": True}), "Evita le ombre",
                        "Il dettaglio spiega il risultato e descrive come correggere la posa dei moduli."),
            checks.Item("warn", "strings", "Verificare le stringhe", "Fonte", ("phase", "plant"),
                        ("compute",), "Calcola", "Calcolare i risultati prima della consegna."),
            checks.Item("info", "rules", "Nota per la relazione", "Fonte della nota", ("site",), detail="Nota completa."),
            checks.Item("ok", "layout", "Verifica superata", target=("subfield", "s1"))]


def visual_item(root, name):
    if root.objectName() == name:
        return root
    for child in root.childItems():
        found = visual_item(child, name)
        if found is not None:
            return found
    return None


def drawn_rows(view):
    """The rows the table's view draws, top to bottom (a delegate taken away, index -1, waits for its deleteLater)."""
    content = view.property('contentItem')
    return sorted((d for d in content.childItems() if d.objectName().startswith('checks-row-') and d.isVisible()
                   and d.property('index') >= 0), key=lambda d: d.y())


class ChecksTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = _setup.qt_or_skip()
        setup("it")

    def setUp(self):
        self.session = ProjectSession(capannone())
        self.backend = ChecksBackend(self.session)
        self.backend.feed.cancel()          # the rows of the sample, not those of the job (it has not started yet)
        self.backend.show_items(sample(), [checks.Item("info", "defaults", "Valore predefinito")])
        self.addCleanup(self.backend.close)

    def scene(self, width=1366, height=900, dark=False):
        engine = QQmlEngine()
        tokens = install_checks(engine, self.backend, {"theme": "dark" if dark else "light"})
        warnings = []
        engine.warnings.connect(lambda errors: warnings.extend(e.toString() for e in errors))
        component = QQmlComponent(engine)
        component.setData(b'import QtQuick\nimport Meridiana.Checks\nChecksPage { backend: checksBackend }', QUrl())
        self.assertFalse(component.isError(), "\n".join(e.toString() for e in component.errors()))
        root = component.create()
        self.assertIsNotNone(root, "\n".join(e.toString() for e in component.errors()))
        root.setParent(engine)
        window = QQuickWindow()
        window.setMinimumSize(QSize(width, height))
        window.resize(width, height)
        root.setWidth(width)
        root.setHeight(height)
        root.setParentItem(window.contentItem())
        window.show()
        self.assertTrue(QTest.qWaitForWindowExposed(window))
        # Windows constrains the initial show to the work area at high DPI.
        # An explicit resize after exposure preserves the requested test viewport.
        window.resize(width, height)
        QTest.qWait(100)

        def cleanup():
            window.close()
            delete(root)
            delete(window)
            delete(engine)
            self.assertEqual(warnings, [])
        self.addCleanup(cleanup)
        return root, window, tokens

    # --- the rows (no QML)

    def test_one_row_per_check_the_worst_first_what_passed_hidden(self):
        self.assertEqual([(r["itemIndex"], r["level"], r["symbol"], r["rank"]) for r in self.backend.rows],
                         [(0, "fail", "symbol:fail", 0), (1, "warn", "symbol:warn", 1), (2, "info", "symbol:info", 2)])
        self.assertEqual(self.backend.shownLevels, ["fail", "warn", "info"])
        self.assertEqual(self.backend.counts, {"fail": 1, "warn": 1, "info": 1, "ok": 1})
        self.assertEqual(self.backend.currentIndex, -1, "the check in hand is chosen by hand, never the first by itself")
        # «Object»: the object, the phase where it is decided, the site
        objects = {r["itemIndex"]: r["object"] for r in self.backend.rows}
        self.assertEqual(objects[1], "Impianto")
        self.assertTrue(objects[2])
        self.backend.toggleLevel("ok")
        self.assertEqual([r["itemIndex"] for r in self.backend.rows], [0, 1, 2, 3])
        self.assertEqual(self.backend.shownLevels, list(checks.LEVELS))

    def test_the_selection_s_checks_come_first(self):
        self.backend.toggleLevel("ok")
        self.backend.showRelated("subfield", "s1")
        self.assertEqual([r["itemIndex"] for r in self.backend.rows], [0, 3, 1, 2])
        self.assertEqual([r["related"] for r in self.backend.rows], [True, True, False, False])

    def test_the_report_phase_adds_the_values_still_at_their_default(self):
        # R793: what «Ready for delivery» added to the other views (checks.defaults_in_use), in the Report phase
        self.assertNotIn("Valore predefinito", [r["text"] for r in self.backend.rows])
        self.backend.setPhase("report")
        self.assertIn("Valore predefinito", [r["text"] for r in self.backend.rows])
        self.assertEqual(self.backend.counts["info"], 2)
        self.backend.setPhase("model")
        self.assertNotIn("Valore predefinito", [r["text"] for r in self.backend.rows])

    def test_selecting_a_check_says_only_the_current_row(self):
        rows, state = [], []
        self.backend.rowsChanged.connect(lambda: rows.append(True))
        self.backend.changed.connect(lambda: state.append(True))
        self.backend.selectRow(1)
        self.assertEqual(self.backend.currentIndex, 1)
        self.assertEqual((rows, state), ([], []), "selecting a check rebuilds neither the rows nor the head")

    def test_detail_persists_filters_and_marks(self):
        self.backend.toggleDetail(0)
        self.assertTrue(next(row for row in self.backend.rows if row["itemIndex"] == 0)["expanded"])
        self.backend.setLevels(["warn"])
        self.assertEqual([r["itemIndex"] for r in self.backend.rows], [1])
        self.assertEqual(self.backend.currentIndex, -1, "the check in hand went with its level")
        self.backend.setLevels([])
        self.assertTrue(next(row for row in self.backend.rows if row["itemIndex"] == 0)["expanded"])
        self.assertEqual(next(m for m in self.backend.marks if m["kind"] == "subfield")["level"], "fail")

    def test_a_mark_shows_its_check_even_when_its_level_is_hidden(self):
        self.backend.toggleLevel("fail")
        self.assertNotIn(0, [r["itemIndex"] for r in self.backend.rows])
        revealed = []
        self.backend.revealRequested.connect(revealed.append)
        self.backend.show_mark("subfield", "s1")
        self.assertEqual((self.backend.currentIndex, revealed), (0, [0]))
        self.assertIn("fail", self.backend.shownLevels)

    def test_gather_identical_core_and_live_plant(self):
        from meridiana.core.energy import system, plant
        results, _, _ = jobs.layout_of(self.session.project)
        project = self.session.project
        arrays = system.arrays_of(project, results)
        inverter = system.combined(system.inverters_of(project, sum(a.p_stc for a in arrays)))
        live = plant.build(project, results)
        expected = checks.gather(project, results, {}, inverter, bool(system.inverter_entries(project.energy)))
        expected += checks.plant_items(live)
        expected.sort(key=lambda item: checks.LEVELS.index(item.level))
        actual, _, notes = gather_session(project, results, {}, live)
        self.assertEqual(normalized(expected), normalized(actual))
        self.assertTrue(notes)

    def test_async_refresh_stale_result_and_dispose(self):
        self.backend.refresh()
        self.assertTrue(_setup.wait_until(self.app, lambda: not self.backend.busy, 30))
        self.assertFalse(self.backend.error)
        self.assertTrue(self.backend.items)
        # an answer that is not of the inputs in hand (here: of none) is never shown, and the checks are asked again
        feed = self.backend.feed
        wrong = dict(feed.result, items=[], extras=[], notes="wrong")
        feed._asked = None
        feed._done(wrong, False)
        self.assertTrue(self.backend.items)
        self.assertTrue(feed.busy(), "asked again")
        feed.cancel()
        self.backend.close()
        self.assertNotIn(self.backend._session_changed, self.session.listeners)

    def test_fix_preview_take_back_keep_and_intervening_edit(self):
        before = canonical_project(self.session.project)
        self.backend.requestFix(0)
        self.assertTrue(self.backend.preview["applied"])
        self.assertTrue(self.session.subfield("s1").params["shade_free"])
        self.backend.answerPreview(False)
        self.assertEqual(canonical_project(self.session.project), before)
        self.assertFalse(self.session.undo.can_redo())
        self.backend.requestFix(0)
        self.backend.answerPreview(True)
        self.assertTrue(self.session.undo.can_undo())
        self.session.undo.undo()
        self.backend.requestFix(0)
        self.session.edit("Rename", lambda p: setattr(p, "name", "New name"))
        self.assertFalse(self.backend.preview)
        self.backend.answerPreview(False)
        self.assertEqual(self.session.project.name, "New name")

    def test_compute_waits_for_confirmation_and_copy(self):
        called = []
        self.backend.computeRequested.connect(lambda: called.append(True))
        self.backend.requestFix(1)
        self.assertFalse(called)
        self.backend.answerPreview(False)
        self.assertFalse(called)
        self.backend.requestFix(1)
        self.backend.answerPreview(True)
        self.assertEqual(called, [True])
        self.backend.copyText(0)
        self.assertEqual(self.app.clipboard().text(), sample()[0].text + "\n" + sample()[0].detail + "\n" + sample()[0].source)

    def test_fill_relayout_energy_fixes_and_undo(self):
        # the project made ready through session.edit, as the program changes it: a project written behind the
        # session's back leaves its photo behind (MERIDIANA_CHECK_PHOTO, R598 step 2), and the fix's own edit says so
        def s1(project):
            return next(sf for sf in project.subfields if sf.id == "s1")

        def ready(project):
            s1(project).filled = False
            project.energy["strings"] = {"auto": True}
        self.session.edit("Ready", ready)
        fixes = [("action", "fill", "subfield", "s1"), ("action", "relayout", "subfield", "s1"),
                 ("energy", "strings", None)]
        for fix in fixes:
            if fix[1] == "relayout":
                self.session.edit("Manual", lambda p: setattr(s1(p), "manual", True))
            before = canonical_project(self.session.project)
            self.backend.show_items([checks.Item("warn", "layout", "Fix", fix=fix, fix_label="Fix")])
            self.backend.requestFix(0)
            self.assertTrue(self.backend.preview)
            self.backend.answerPreview(False)
            self.assertEqual(canonical_project(self.session.project), before)
            self.session._check_photo()         # the fix and its cancel leave the photo the project in hand

    def test_tooltips_of_the_eye_say_where_it_goes(self):
        eyes = {r["itemIndex"]: r["eyeTip"] for r in self.backend.rows}
        self.assertIn("pianta", eyes[0])
        self.assertIn("Impianto", eyes[1])
        self.assertTrue(self.backend.labels["copyNotesTip"].startswith("Copia le note per la relazione"))

    # --- the page

    def test_scrolling_does_not_read_the_full_python_rows_for_each_index(self):
        import sys
        self.backend.show_items([checks.Item('fail', 'layout', f'Check {i}') for i in range(160)])
        root, _window, _tokens = self.scene(900, 500)
        reads = []

        def count(frame, event, arg):
            if event == 'call' and frame.f_code.co_name == 'rows' and frame.f_code.co_filename.endswith('checks.py'):
                reads.append(1)
        previous = sys.getprofile()
        sys.setprofile(count)
        try:
            self.backend.selectRow(159)
            QTest.qWait(100)
        finally:
            sys.setprofile(previous)
        self.assertLessEqual(len(reads), 4, 'Scroll from the retained QML rows, without converting all Python rows repeatedly')
        view = visual_item(root, 'checks-view')
        self.assertEqual(self.backend.currentIndex, 159)
        self.assertGreater(view.property('contentY'), 0)

    def test_tools_leave_the_cells_and_each_other_clear(self):
        from PySide6.QtQuick import QQuickItem
        from meridiana.gui.backend.ink import INK_ALPHA
        from meridiana.gui.style.design import Radius, Size
        from quick._command_geometry import command_records, scene_box, shadow_records
        rows = [checks.Item("fail", "layout", f"Check {n}", "Long reference " * 12,
                            ("subfield", "s1"), ("compute",), "Compute") for n in range(24)]
        self.backend.show_items(rows)
        root, window, _ = self.scene(900, 260)
        view = visual_item(root, "checks-view")
        self.backend.selectRow(8)
        self.assertTrue(_setup.wait_for(lambda: visual_item(root, "checks-eye-8") is not None, 1000))
        view.setProperty("contentY", 220)
        QTest.qWait(140)  # wait: the shadow and both row commands must be painted at the final scroll offset
        eye, fix = (visual_item(root, f"checks-{name}-8") for name in ("eye", "fix"))
        self.assertTrue(eye.isVisible() and fix.isVisible())
        records = list(shadow_records(window, view, visual_item(root, "topUndershoot"), visual_item(root, "bottomUndershoot")))
        records.extend(command_records(window, eye, Size.CHIP))
        for record in records:
            with self.subTest(kind=record["kind"], name=record["name"]):
                self.assertTrue(record["ok"], record)
        self.assertEqual(eye.property("background").property("radius"), Radius.CONTROL)
        self.assertLess(scene_box(fix)[2], scene_box(eye)[0])
        for width in (900, 320):
            root.setWidth(width)
            QTest.qWait(70)  # wait: the table lays out the new column widths on the next frames
            view.setProperty("contentX", max(0, view.property("contentWidth") - view.width()))
            QTest.qWait(50)  # wait: let the virtual columns paint after horizontal scrolling
            for column in range(4):
                cell = visual_item(root, f"checks-cell-8-{column}")
                if cell and cell.isVisible() and cell.width() > 0:
                    with self.subTest(width=width, column=column):
                        self.assertLess(scene_box(cell)[2], scene_box(fix)[0])
        # Include the painted symbol: an icon can be off centre in a perfectly square hit area.
        icon = next(i for i in eye.findChildren(QQuickItem) if i.property("iconName") == "eye")
        image_item = next(i for i in icon.childItems() if i.inherits("QQuickImage"))
        grab = image_item.grabToImage()
        self.assertTrue(_setup.wait_for(lambda: not grab.image().isNull(), 3000))
        image = grab.image()
        ratio = window.devicePixelRatio()
        ink = [(x, y) for x in range(image.width()) for y in range(image.height())
               if image.pixelColor(x, y).alpha() >= INK_ALPHA]
        self.assertTrue(ink)
        for axis in (0, 1):
            values = [point[axis] for point in ink]
            middle = (min(values) + max(values) + 1) / 2
            target = (scene_box(eye)[axis] + scene_box(eye)[axis + 2]) * ratio / 2
            self.assertAlmostEqual(round(scene_box(image_item)[axis] * ratio) + middle, target, delta=.5)

    def test_real_quick_keyboard_and_pointer(self):
        root, window, _ = self.scene()
        window.grabWindow()                 # the rows laid in their places before the pointer comes
        table = visual_item(root, "checks-list")
        row = visual_item(root, "checks-row-0")
        centre = row.mapToScene(QPointF(row.width() / 2, 12))
        # a click chooses the check and opens its detail; the detail is under the row
        QTest.mouseClick(window, Qt.MouseButton.LeftButton, pos=QPoint(round(centre.x()), round(centre.y())))
        _setup.wait_for(lambda: self.backend.currentIndex == 0, 2000)
        self.assertEqual(self.backend.currentIndex, 0)
        self.assertTrue(self.backend.rows[0]["expanded"])
        self.assertTrue(table.hasActiveFocus())
        QTest.keyClick(window, Qt.Key.Key_Space)
        self.assertFalse(self.backend.rows[0]["expanded"])
        QTest.keyClick(window, Qt.Key.Key_Down)
        self.assertEqual(self.backend.currentIndex, 1)
        QTest.keyClick(window, Qt.Key.Key_Backtab)
        self.assertEqual(self.backend.currentIndex, 0)
        shown = []
        self.backend.focusRequested.connect(shown.append)
        eye = visual_item(root, "checks-eye-0")
        self.assertIsNotNone(eye, "the eye on the row chosen")
        centre = eye.mapToScene(eye.boundingRect().center())
        QTest.mouseClick(window, Qt.MouseButton.LeftButton, pos=QPoint(round(centre.x()), round(centre.y())))
        self.assertEqual(shown[-1], ["subfield", "s1"])
        before = canonical_project(self.session.project)
        table.forceActiveFocus()
        QTest.keyClick(window, Qt.Key.Key_Period, Qt.KeyboardModifier.ControlModifier)
        self.assertTrue(self.backend.preview)
        drop = root.findChild(type(root), "checks-preview-drop")
        # Wait for the preview's layout to reach a rendered frame before hit testing it.
        frames = []
        window.frameSwapped.connect(lambda: frames.append(True))
        window.requestUpdate()
        self.assertTrue(_setup.wait_until(self.app, lambda: bool(frames) and drop.isVisible(), 5))
        center = drop.mapToScene(drop.boundingRect().center())
        QTest.mouseClick(window, Qt.MouseButton.LeftButton, pos=QPoint(round(center.x()), round(center.y())))
        self.assertFalse(self.backend.preview)
        self.assertEqual(canonical_project(self.session.project), before)
        # Esc lets the check in hand go (R663)
        table.forceActiveFocus()
        QTest.keyClick(window, Qt.Key.Key_Escape)
        self.assertEqual(self.backend.currentIndex, -1)

    def test_a_click_on_a_heading_orders_by_its_column(self):
        self.backend.toggleLevel("ok")
        root, window, _ = self.scene(1100, 500)
        table = visual_item(root, "checks-list")
        header = visual_item(root, "tableHeader")
        window.grabWindow()
        lefts = table.property("lefts").toVariant()
        point = header.mapToScene(QPointF(lefts[1] + 20, header.height() / 2))
        QTest.mouseClick(window, Qt.MouseButton.LeftButton, pos=QPoint(round(point.x()), round(point.y())))
        QTest.qWait(50)
        view = visual_item(root, "checks-view")
        texts = [self.backend.rows[d.property("source")]["text"] for d in drawn_rows(view)]
        self.assertEqual(texts, sorted(texts, key=str.lower))
        QTest.mouseClick(window, Qt.MouseButton.LeftButton, pos=QPoint(round(point.x()), round(point.y())))
        QTest.qWait(50)
        again = [self.backend.rows[d.property("source")]["text"] for d in drawn_rows(view)]
        self.assertEqual(again, list(reversed(texts)))

    def test_the_counts_are_a_sign_and_a_number_with_no_frame(self):
        root, window, tokens = self.scene()
        count = visual_item(root, "checks-filter-fail")
        QTest.mouseMove(window, QPoint(window.width() - 4, window.height() - 4))   # no hover on a count
        QTest.qWait(50)
        image = window.grabWindow()
        dpr = image.devicePixelRatio()
        # R793: no ground and no outline round a count, lit or not: the panel's colour at its edges
        ground = QColor(tokens.colors["panel"])
        for x, y in ((count.width() / 2, 1), (count.width() / 2, count.height() - 2), (1, count.height() / 2)):
            pos = count.mapToScene(QPointF(x, y))
            colour = image.pixelColor(int((pos.x() + .5) * dpr), int((pos.y() + .5) * dpr))
            for actual, target in zip(colour.getRgb()[:3], ground.getRgb()[:3], strict=True):
                self.assertLessEqual(abs(actual - target), 2, (x, y))
        sign = visual_item(root, "checks-count-sign-fail")
        self.assertGreater(sign.width(), 0)
        center = count.mapToScene(count.boundingRect().center())
        QTest.mouseClick(window, Qt.MouseButton.LeftButton, pos=QPoint(round(center.x()), round(center.y())))
        # R664: a click on a lit count hides its level
        self.assertNotIn("fail", self.backend.shownLevels)
        self.assertNotIn("fail", [r["level"] for r in self.backend.rows])
        ok = visual_item(root, "checks-filter-ok")
        center = ok.mapToScene(ok.boundingRect().center())
        QTest.mouseClick(window, Qt.MouseButton.LeftButton, pos=QPoint(round(center.x()), round(center.y())))
        self.assertIn("ok", self.backend.shownLevels)

    def test_narrow_large_text_layout(self):
        root, window, tokens = self.scene(420, 640)
        tokens.configure({"textSize": "large"})
        self.backend.toggleDetail(0)
        QTest.qWait(50)
        for name in ("checks-filter-fail", "checks-filter-ok", "checks-notes", "checks-list"):
            item = visual_item(root, name)
            left = item.mapToScene(QPointF()).x()
            self.assertGreaterEqual(left, 0, name)
            self.assertLessEqual(left + item.width(), window.width(), name)
        self.assertFalse(window.grabWindow().isNull())
        if os.environ.get("MERIDIANA_CHECKS_PHOTOS"):
            folder = Path("build/quick-foto/proprieta")
            folder.mkdir(parents=True, exist_ok=True)
            window.grabWindow().save(str(folder / "checks-narrow-large.png"))

    def test_empty_message_fits(self):
        self.backend.show_items([])
        self.assertEqual(self.backend.emptyMessage, 'Ancora niente di calcolato.')
        root, window, tokens = self.scene(420, 220)
        tokens.configure({'textSize': 'large'})
        QTest.qWait(50)
        table = visual_item(root, 'checks-list')
        content = table.property('contentItem')
        empty = next(i for i in content.childItems() if i.property('title') == self.backend.emptyMessage)
        self.assertTrue(empty.isVisible())
        top = empty.mapToScene(QPointF()).y()
        self.assertGreaterEqual(top, 0)
        self.assertLessEqual(top + empty.height(), window.height())
        self.backend.show_items([checks.Item('ok', 'rules', 'Superata')])
        self.assertEqual(self.backend.emptyMessage, 'Tutte le verifiche superate')
        self.backend.show_items(sample())
        self.backend.setLevels(['fail'])
        self.backend.toggleLevel('fail')
        self.assertEqual(self.backend.emptyMessage, 'Nessuna verifica corrisponde a questo filtro.')

    def test_scroll_fades_follow_the_viewport_and_only_cover_hidden_content(self):
        self.backend.show_items([checks.Item('fail', 'layout', f'Verifica {n}') for n in range(24)])
        root, window, _ = self.scene(900, 260)
        # R624: the rows dissolve at an edge with more checks beyond it (the table's own soft ends)
        view = visual_item(root, 'checks-view')
        fades = visual_item(root, 'edgeFades')
        self.assertIsNotNone(fades, 'the table brings the common soft ends')

        def ends():
            return fades.property('topBand') > 0, fades.property('bottomBand') > 0
        view.setProperty('contentY', 0)
        _setup.wait_for(lambda: ends() == (False, True), 5000)
        self.assertEqual(ends(), (False, True))
        view.setProperty('contentY', 80)
        _setup.wait_for(lambda: ends() == (True, True), 5000)
        self.assertEqual(ends(), (True, True))
        view.setProperty('contentY', view.property('contentHeight') - view.height())
        _setup.wait_for(lambda: ends() == (True, False), 5000)
        self.assertEqual(ends(), (True, False))

    @unittest.skipUnless(os.environ.get("MERIDIANA_CHECKS_PHOTOS"), "Explicit native screenshot matrix")
    def test_native_screenshots(self):
        folder = Path("build/quick-foto/proprieta")
        folder.mkdir(parents=True, exist_ok=True)
        for dark in (False, True):
            for width, height in ((1366, 900), (1600, 960), (1920, 1080)):
                with self.subTest(dark=dark, width=width):
                    root, window, tokens = self.scene(width, height, dark)
                    self.backend.toggleDetail(0)
                    QTest.qWait(100)
                    name = f"checks-{'dark' if dark else 'light'}-{width}-x{window.devicePixelRatio():g}"
                    image = window.grabWindow()
                    self.assertEqual((image.width(), image.height()),
                                     (round(width * image.devicePixelRatio()), round(height * image.devicePixelRatio())))
                    self.assertTrue(image.save(str(folder / (name + ".png"))))
                    window.close()


class RowsStayInPlaceTest(unittest.TestCase):
    """R450 (Daniel, 05/11: «un miscuglio tra tutte le schede»), for the table of R793: ordering by a column, hiding
    and showing levels and opening details never draws a row over another, never shows a row twice and every row
    shows its own check."""

    setUpClass = ChecksTest.__dict__['setUpClass']
    setUp, scene = ChecksTest.setUp, ChecksTest.scene

    def test_ordering_filtering_and_details_keep_rows_apart_and_each_in_its_place(self):
        items = []
        for n in range(6):
            items += [checks.Item('fail', 'layout', f'Ombreggiamento {n}', 'Fonte lunga della verifica ' * 3,
                                  ('subfield', 's1'), detail='Dettaglio della verifica.'),
                      checks.Item('warn', 'energy', f'Producibilità: note di calcolo {n}', 'Fonte', ('site',)),
                      checks.Item('info', 'rules', f'Nota {n}', 'Fonte della nota', ('site',)),
                      checks.Item('ok', 'strings', f'Stringhe {n}', target=('phase', 'plant'))]
        self.backend.show_items(items)
        root, _window, _ = self.scene(900, 320)
        table = visual_item(root, 'checks-list')
        view = visual_item(root, 'checks-view')
        chance = random.Random(450)
        for step in range(40):
            gesture = chance.choice(('sort', 'level', 'detail', 'scroll'))
            if gesture == 'sort':
                table.setProperty('sortColumn', chance.randrange(4))
                table.setProperty('sortAscending', chance.random() < .5)
            elif gesture == 'level':
                self.backend.toggleLevel(chance.choice(checks.LEVELS))
            elif gesture == 'detail' and self.backend.rows:
                self.backend.toggleDetail(chance.choice(self.backend.rows)['itemIndex'])
            view.setProperty('contentY', chance.uniform(0, max(0, view.property('contentHeight') - view.height())))
            QTest.qWait(chance.choice((0, 5, 40)))  # wait: random rests between the gestures, on purpose
            QTest.qWait(30)
            rows = self.backend.rows
            shown = drawn_rows(view)
            seen = []
            for delegate in shown:
                source = delegate.property('source')
                self.assertTrue(0 <= source < len(rows), (step, gesture))
                self.assertEqual(delegate.objectName(), f'checks-row-{source}', (step, gesture))
                seen.append(source)
            self.assertEqual(len(seen), len(set(seen)), f'step {step} ({gesture}): a row shown twice')
            for above, below in zip(shown, shown[1:], strict=False):
                self.assertGreaterEqual(below.y(), above.y() + above.height() - 0.5,
                                        f'step {step} ({gesture}): {below.objectName()} drawn over {above.objectName()}')
