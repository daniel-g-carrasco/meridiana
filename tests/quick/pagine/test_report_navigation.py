"""Report navigation over synthetic pages, using the real Quick controls."""
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import _setup
from _fixtures import capannone
from PySide6.QtCore import QObject, QPointF, Qt, QUrl
from PySide6.QtQuick import QQuickView
from PySide6.QtTest import QTest

from meridiana.app.platform import config
from meridiana.app.session import ProjectSession
from meridiana.gui.backend.controls import install_controls
from meridiana.gui.backend.report import ReportBackend
from meridiana.gui.capture import grab


setUpModule = _setup.keep_global_state


class Navigation(unittest.TestCase):
    def setUp(self):
        self.app = _setup.quick_app()
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.cfg = config.Config()
        self.config_path = Path(self.temp.name) / "config.json"
        self.backend = ReportBackend(ProjectSession(capannone()), self.cfg,
                                     paths={"cache": self.temp.name, "config_file": self.config_path})
        self.addCleanup(self.backend.close)
        # The project has no computed year. Activate the real page without warming a PDF worker.
        self.enterContext(patch.object(self.backend.center, "warm"))
        self.backend._pages = [{"source": "", "ratio": 1.4, "page": str(i)} for i in range(1, 9)]
        self.backend._count = 8
        self.backend._outline = [dict(title="Overview", level=1, page=2),
                                 dict(title="Site", level=2, page=3),
                                 dict(title="Production", level=1, page=5)]
        self.view = QQuickView()
        # Destroy the QML bindings while the report and its work controller are still alive.
        self.addCleanup(_setup.dispose, self.view)
        self.theme = install_controls(self.view.engine())
        self.view.rootContext().setContextProperty("work", self.backend._own_work)
        self.view.setInitialProperties({"backend": self.backend, "showInspector": False})
        self.view.setSource(QUrl.fromLocalFile(str(
            _setup.ROOT / "src/meridiana/gui/qml/Meridiana/Report/ReportPage.qml")))
        self.assertEqual(self.view.status(), QQuickView.Status.Ready,
                         [e.toString() for e in self.view.errors()])
        self.view.setResizeMode(QQuickView.ResizeMode.SizeRootObjectToView)
        self.view.resize(1100, 760)
        self.view.show()
        self.assertTrue(_setup.wait_for(self.view.isExposed, 3000))
        self.root = self.view.rootObject()
        _setup.turn_events(self.app, 80)

    def item(self, name):
        item = self.root.findChild(QObject, name)
        self.assertIsNotNone(item, name)
        return item

    def click(self, item):
        point = item.mapToScene(QPointF(item.width() / 2, item.height() / 2)).toPoint()
        QTest.mouseClick(self.view, Qt.LeftButton, Qt.NoModifier, point)

    def test_outline_wraps_a_long_subheading_and_the_second_line_opens_its_page(self):
        title = "Expected photovoltaic production by month and by generator"
        self.backend._outline[1]["title"] = title
        self.backend.pagesChanged.emit()
        tree = self.item("reportOutline")
        view = tree.findChild(QObject, "surfaceScroll")
        rows = view.property("contentItem").childItems

        def row(index):
            return next(item for item in rows() if item.property("index") == index)

        chapter, subheading = row(0), row(1)
        labels = [item.property("contentItem").childItems()[1] for item in (chapter, subheading)]
        heading, wrapped = labels
        self.assertEqual(chapter.height(), tree.property("rowHeight"))
        self.assertEqual(heading.property("lineCount"), 1)
        self.assertEqual(wrapped.property("text"), title)
        self.assertFalse(wrapped.property("truncated"))
        self.assertEqual(wrapped.property("lineCount"), 2)
        self.assertGreater(subheading.height(), chapter.height())
        self.assertGreater(wrapped.mapToScene(QPointF()).x(), heading.mapToScene(QPointF()).x())
        # Reused delegates need a layout pass after the subheading grows.
        view.forceLayout()
        point = wrapped.mapToScene(QPointF(5, wrapped.height() * 0.75)).toPoint()
        QTest.mouseClick(self.view, Qt.LeftButton, Qt.NoModifier, point)
        self.assertTrue(_setup.wait_for(lambda: self.item("exportPreview").property("currentPage") == 3, 2000))

    def test_preview_shadows_follow_both_limits_inside_the_frame(self):
        self.theme.configure({"reducedMotion": True})
        preview = self.item("exportPreview")
        flick = preview.property("contentItem")
        top = preview.findChild(QObject, "topUndershoot")
        bottom = preview.findChild(QObject, "bottomUndershoot")
        first = flick.property("originY")
        last = first + flick.property("contentHeight") - flick.height()
        self.assertTrue(_setup.wait_for(lambda: bottom.opacity() == 1, 2000))

        def shade_at(y):
            flick.setProperty("contentY", y)
            return top.opacity(), bottom.opacity()

        self.assertEqual(shade_at(first), (0, 1))
        pale, _ = shade_at(first + 1)
        darker, _ = shade_at(first + 2)
        self.assertTrue(0 < pale < darker < 1, (pale, darker))
        self.assertEqual(shade_at(first), (0, 1))
        self.assertEqual(shade_at(last), (1, 0))
        self.assertAlmostEqual(shade_at(last - 1)[1], pale)
        self.assertEqual(shade_at(last), (1, 0))
        full_height = flick.property("contentHeight")
        flick.setProperty("contentHeight", flick.height())
        self.assertEqual(shade_at(first + 1), (0, 0))
        flick.setProperty("contentHeight", full_height)
        shade_at(first + 20)
        _setup.turn_events(self.app, 50)
        shaded = grab(self.view)
        top.setOpacity(0)
        _setup.turn_events(self.app, 50)
        plain = grab(self.view)
        frame = preview.mapToScene(QPointF(0, 0))
        ratio = shaded.devicePixelRatio()
        centre_x = round((frame.x() + preview.width() / 2) * ratio)
        border_y = round(frame.y() * ratio)
        shadow_y = round((frame.y() + 1) * ratio)
        self.assertEqual(shaded.pixel(centre_x, border_y), plain.pixel(centre_x, border_y))

        def darkening(x, y):
            return plain.pixelColor(x, y).lightness() - shaded.pixelColor(x, y).lightness()

        # The frame is the kit's Surface: its rounded mask clips the shadow at the corner, where only the mask's
        # antialiased edge may let a trace through; a shadow left square would darken the corner as the middle.
        middle = darkening(centre_x, shadow_y)
        self.assertGreater(middle, 0)
        self.assertLessEqual(darkening(round((frame.x() + 1) * ratio), shadow_y), middle / 4)
        frame_top = preview.mapToScene(QPointF(0, 0)).y()
        self.assertAlmostEqual(top.mapToScene(QPointF(0, 0)).y(), frame_top + 1)
        self.assertAlmostEqual(bottom.mapToScene(QPointF(0, bottom.height())).y(), frame_top + preview.height() - 1)

    def test_preview_shadows_fade_even_when_one_scroll_step_crosses_the_band(self):
        self.theme.configure({"reducedMotion": False})
        preview = self.item("exportPreview")
        flick = preview.property("contentItem")
        first = flick.property("originY")
        last = first + flick.property("contentHeight") - flick.height()
        for name, limit, moved in (("topUndershoot", first, first + 24),
                                    ("bottomUndershoot", last, last - 24)):
            with self.subTest(edge=name):
                shadow = preview.findChild(QObject, name)
                flick.setProperty("contentY", limit)
                self.assertTrue(_setup.wait_for(lambda shadow=shadow: shadow.opacity() == 0, 2000))
                flick.setProperty("contentY", moved)
                self.assertTrue(_setup.wait_for(lambda shadow=shadow: 0 < shadow.opacity() < 1, 2000),
                                "The first scroll step made the shadow fully opaque")
                self.assertTrue(_setup.wait_for(lambda shadow=shadow: shadow.opacity() == 1, 2000))
                flick.setProperty("contentY", limit)
                self.assertTrue(_setup.wait_for(lambda shadow=shadow: 0 < shadow.opacity() < 1, 2000),
                                "The reverse scroll hid the shadow immediately")
                self.assertTrue(_setup.wait_for(lambda shadow=shadow: shadow.opacity() == 0, 2000))

    def test_production_job_stays_centred_in_the_visible_preview_when_resized(self):
        self.backend._pages.clear()
        self.backend._count = 0
        self.backend.pagesChanged.emit()
        self.backend.setOutlineOpen(True)
        cancelled = []
        job = self.backend.center.adopt("Production", cancel=lambda: cancelled.append(True), slot="year")
        job.progress(0.5, 1, "Calculating")
        self.addCleanup(job.end)
        preview = self.item("exportPreview")
        empty = self.item("reportEmpty")
        progress = empty.findChild(QObject, "emptyStateJob")
        self.assertTrue(_setup.wait_for(progress.isVisible, 2000), "The production job did not reach the preview")

        def centre(item):
            return item.mapToScene(QPointF(item.width() / 2, item.height() / 2))
        for width, zoom in ((720, 1), (1450, 2), (720, 1)):
            with self.subTest(width=width, zoom=zoom):
                self.view.resize(width, 760)
                preview.setProperty("zoom", zoom)
                self.assertTrue(_setup.wait_for(lambda width=width: self.root.width() == width, 2000))
                self.assertTrue(self.item("reportOutlinePanel").isVisible())
                self.assertTrue(progress.isVisible(), (empty.isVisible(), empty.property("job"), self.backend.ready))
                self.assertTrue(progress.findChild(QObject, "workCancel").isVisible())
                # the report's own job is in the head of the page (M.CardLayout.job): the year's is not shown there
                self.assertFalse(self.root.property("showJob"))
                self.assertAlmostEqual(centre(empty).x(), centre(preview).x(), delta=1)
                self.assertAlmostEqual(centre(empty).y(), centre(preview).y(), delta=1)
        self.click(progress.findChild(QObject, "workCancel"))
        self.assertTrue(_setup.wait_for(lambda: cancelled and not progress.isVisible(), 2000))

    def test_outline_click_scroll_follow_and_remember_closed(self):
        tree = self.item("reportOutline")
        self.assertEqual(tree.property("count"), 3)
        # The real shared tree's keyboard activation goes to the paragraph's page.
        tree.forceActiveFocus()
        QTest.keyClick(self.view, Qt.Key_Home)
        QTest.keyClick(self.view, Qt.Key_Down)
        preview = self.item("exportPreview")
        self.assertTrue(_setup.wait_for(lambda: preview.property("currentPage") == 3, 2000))
        animation = next(o for o in self.root.findChildren(QObject) if o.property("property") == "contentY")
        self.assertTrue(_setup.wait_for(lambda: not animation.property("running"), 2000))
        point = tree.mapToScene(QPointF(60, tree.property("rowHeight") * 2.5)).toPoint()
        QTest.mouseClick(self.view, Qt.LeftButton, Qt.NoModifier, point)
        self.assertTrue(_setup.wait_for(lambda: preview.property("currentPage") == 5, 2000),
                        (preview.property("currentPage"), tree.property("currentIndex"), point,
                         tree.property("rowHeight"), tree.height()))
        flick = preview.property("contentItem")
        flick.setProperty("contentY", 5 * 900)
        self.assertTrue(_setup.wait_for(lambda: tree.property("currentIndex") == 2, 2000))
        panel = self.item("reportOutlinePanel")
        panel.closed.emit()
        self.assertFalse(panel.property("visible"))
        self.assertFalse(config.load(self.config_path).report_outline_open)
        flick.setProperty("contentY", 0)
        self.assertEqual(preview.property("currentPage"), 1)
        self.assertEqual(tree.property("currentIndex"), 2)
        _setup.turn_events(self.app, 20)       # the button laid out where the card was, as a person sees it
        self.click(self.item("reportOutlineToggle"))
        self.assertTrue(panel.property("visible"))
        self.assertEqual(tree.property("currentIndex"), -1)
        self.assertTrue(config.load(self.config_path).report_outline_open)

    def test_chapter_click_lights_its_row_at_once_and_jumps_in_one_go(self):
        """Daniel 21/11/2026: «il cambio di capitolo produce strani movimenti dell'evidenziatura, ed è lento». Before,
        the preview scrolled through the pages between with an animation: the light went through every chapter on
        its way and every page swept was asked to be drawn. Now the click lights its row and the page comes in the
        same turn of the window."""
        import time
        tree = self.item("reportOutline")
        preview = self.item("exportPreview")
        lit, pages = [], []
        tree.currentIndexChanged.connect(lambda: lit.append(tree.property("currentIndex")))
        preview.currentPageChanged.connect(lambda: pages.append(preview.property("currentPage")))
        asked = []
        self.backend.pageAsked.connect(asked.append)
        point = tree.mapToScene(QPointF(60, tree.property("rowHeight") * 2.5)).toPoint()
        started = time.perf_counter()
        QTest.mouseClick(self.view, Qt.LeftButton, Qt.NoModifier, point)
        spent = time.perf_counter() - started
        self.assertEqual(asked, [5])
        self.assertEqual(tree.property("currentIndex"), 2)
        self.assertEqual(preview.property("currentPage"), 5)
        self.assertEqual(lit, [2], "the light went through other rows on its way")
        self.assertEqual(pages, [5], "the preview walked through the pages between")
        self.assertLess(spent, 0.1, spent)
        # the paragraph of a chapter starting on the same page as another keeps the row chosen
        self.backend._outline = [dict(title="Overview", level=1, page=2),
                                 dict(title="Site", level=2, page=2),
                                 dict(title="Production", level=1, page=5)]
        self.backend.pagesChanged.emit()
        _setup.turn_events(self.app, 20)
        tree.select(1)
        self.assertEqual(preview.property("currentPage"), 2)
        _setup.turn_events(self.app, 20)
        self.assertEqual(tree.property("currentIndex"), 1)

    def test_page_field_and_preview_keys(self):
        field = self.item("exportGoToPage")
        preview = self.item("exportPreview")
        field.forceActiveFocus()
        field.selectAll()
        QTest.keyClick(self.view, Qt.Key_5)
        QTest.keyClick(self.view, Qt.Key_Return)
        self.assertTrue(_setup.wait_for(lambda: preview.property("currentPage") == 5, 2000))
        self.assertEqual(field.property("text"), "5")
        self.assertIn("5", self.item("exportPageNumber").property("copyText"))
        field.forceActiveFocus()
        QTest.keyClick(self.view, Qt.Key_Home)
        self.assertEqual(preview.property("currentPage"), 5)
        field.selectAll()
        QTest.keyClick(self.view, Qt.Key_0)
        self.assertFalse(field.property("acceptableInput"))
        QTest.keyClick(self.view, Qt.Key_Return)
        self.assertEqual(preview.property("currentPage"), 5)
        preview.forceActiveFocus()
        for key, modifiers, page in [(Qt.Key_PageDown, Qt.NoModifier, 6),
                                     (Qt.Key_PageUp, Qt.NoModifier, 5),
                                     (Qt.Key_End, Qt.NoModifier, 8),
                                     (Qt.Key_Home, Qt.NoModifier, 1),
                                     (Qt.Key_End, Qt.ControlModifier, 8),
                                     (Qt.Key_Home, Qt.ControlModifier, 1)]:
            QTest.keyClick(self.view, key, modifiers)
            self.assertTrue(_setup.wait_for(lambda page=page: preview.property("currentPage") == page, 2000), page)
        self.assertEqual(field.property("text"), "1")
        self.theme.configure({"reducedMotion": True})
        QTest.keyClick(self.view, Qt.Key_End)
        self.assertEqual(preview.property("currentPage"), 8)

    def test_new_preview_keeps_the_paragraph_when_its_page_moves(self):
        tree = self.item("reportOutline")
        tree.forceActiveFocus()
        QTest.keyClick(self.view, Qt.Key_Home)
        QTest.keyClick(self.view, Qt.Key_Down)
        preview = self.item("exportPreview")
        self.assertTrue(_setup.wait_for(lambda: preview.property("currentPage") == 3, 2000))
        old_outline = list(self.backend.outline)
        self.backend._incoming_outline = [dict(title="Preface", level=1, page=2),
                                          dict(title="Overview", level=1, page=5),
                                          dict(title="Site", level=2, page=6),
                                          dict(title="Production", level=1, page=8)]
        self.backend._swap = (list(self.backend.pages), 0, 8, Path(self.temp.name))
        restored = []
        self.backend.replacingChanged.connect(
            lambda: restored.append(self.backend.shownPage) if not self.backend.replacingPages else None)
        self.backend._swap_step()
        self.assertEqual(self.backend.outline, old_outline)
        self.assertTrue(_setup.wait_for(lambda: self.backend._swap is None, 3000))
        self.assertTrue(_setup.wait_for(lambda: preview.property("currentPage") == 6, 2000))
        self.assertEqual(tree.property("currentIndex"), 2)
        self.assertEqual(restored, [6])
        self.backend._incoming_outline = [dict(title="Preface", level=1, page=2),
                                          dict(title="Overview", level=1, page=5),
                                          dict(title="Production", level=1, page=8)]
        self.backend._swap = (list(self.backend.pages), 0, 8, Path(self.temp.name))
        self.backend._swap_step()
        self.assertTrue(_setup.wait_for(lambda: self.backend._swap is None, 3000))
        self.assertTrue(_setup.wait_for(lambda: preview.property("currentPage") == 5, 2000))
        self.assertEqual(tree.property("currentIndex"), 1)
        # A different project must not inherit the old chapter or scroll position.
        self.backend._session_changed({"file"})
        self.assertTrue(_setup.wait_for(lambda: tree.property("count") == 0, 2000))
        self.assertTrue(_setup.wait_for(
            lambda: preview.property("contentItem").property("contentY") == 0, 2000))

    def test_navigation_is_translated_in_italian(self):
        from meridiana import i18n
        self.addCleanup(i18n.setup, i18n.language())
        i18n.setup("it")
        self.assertEqual(self.backend.labels["closeContents"], "Chiudi indice")
        self.assertEqual(self.backend.labels["goToPage"], "Vai alla pagina")
        self.assertEqual(self.backend.labels["pageOf"].format(n=3, total=8), "Pagina 3 di 8")

    def test_collapsing_the_current_paragraph_selects_its_chapter(self):
        tree = self.item("reportOutline")
        tree.forceActiveFocus()
        QTest.keyClick(self.view, Qt.Key_Home)
        QTest.keyClick(self.view, Qt.Key_Down)
        self.assertTrue(_setup.wait_for(lambda: self.item("exportPreview").property("currentPage") == 3, 2000))
        tree.toggle(0)
        self.assertEqual(tree.property("currentIndex"), 0)

    @unittest.skipUnless(os.environ.get("MERIDIANA_NAV_CAPTURE"), "opt-in offscreen photographs")
    def test_capture_synthetic_preview(self):
        from PySide6.QtGui import QFont, QPainter, QPdfWriter
        from meridiana.gui.backend import report_pages
        path = Path(self.temp.name) / "synthetic.pdf"
        writer = QPdfWriter(str(path))
        writer.setResolution(72)
        painter = QPainter(writer)
        for i in range(1, 9):
            if i > 1:
                writer.newPage()
            painter.setFont(QFont("Arial", 11))
            painter.drawText(40, 45, "MERIDIANA  /  SYNTHETIC EXAMPLE")
            painter.setFont(QFont("Arial", 22))
            painter.drawText(40, 110, {2: "Overview", 3: "Site", 5: "Production"}.get(i, "Technical report"))
            painter.setFont(QFont("Arial", 12))
            for line, text in enumerate(["Navigation example with invented data.",
                                         "Chapters and paragraphs follow the preview.",
                                         "No customer, project or professional profile is used."]):
                painter.drawText(40, 160 + 24 * line, text)
            painter.drawText(40, 740, f"Page {i} of 8")
        painter.end()
        self.backend._pages = report_pages.publish([
            dict(path=str(path), index=i, ratio=297 / 210, page=str(i + 1)) for i in range(8)])
        self.backend._data = {"sim": {}}
        self.backend.session.energy = {"sim": {}}
        self.backend.session.energy_key_computed = self.backend.session.expected_key()
        self.backend._state = None
        self.backend.contentChanged.emit()
        self.backend.changed.emit()
        self.backend.pagesChanged.emit()
        self.view.resize(1366, 900)
        _setup.turn_events(self.app, 100)
        tree = self.item("reportOutline")
        tree.forceActiveFocus()
        QTest.keyClick(self.view, Qt.Key_Home)
        QTest.keyClick(self.view, Qt.Key_Down)
        self.assertTrue(_setup.wait_for(lambda: self.item("exportPreview").property("currentPage") == 3, 2000))
        self.assertTrue(_setup.wait_for(lambda: bool(report_pages.drawn), 5000))
        folder = _setup.ROOT / "build/r36-relazione-indice"
        folder.mkdir(parents=True, exist_ok=True)
        scale = os.environ.get("QT_SCALE_FACTOR", "1")
        for mode in ("light", "dark"):
            self.theme.configure({"theme": mode})
            # Deliver a fresh preview in each theme. The image provider hands each
            # drawing over once; a second high-DPI offscreen grab can request it again.
            self.backend._pages = report_pages.publish([
                dict(path=str(path), index=i, ratio=297 / 210, page=str(i + 1)) for i in range(8)])
            self.backend.pagesChanged.emit()
            _setup.turn_events(self.app, 500)
            image = self.view.grabWindow()
            self.assertFalse(image.isNull())
            self.assertTrue(image.save(str(folder / f"report-{mode}-s{scale}.png")))

