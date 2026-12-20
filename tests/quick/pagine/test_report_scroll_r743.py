"""R743 (Daniel 22/11/2026: «scorrendo nella Relazione fa degli scatti di pagina strani, secondo me dovuti
all'evidenziatura del capitolo nella scheda Indice»). Measured on the Dell: the preview never moved by itself
(contentY monotonic), but the window stopped 80-220 ms while a page was drawn: QPdfDocument.render called from Python
keeps the interpreter for the whole render, and the window runs Python at each page passed (the contents' row, the
page handed over). Now the PDF's pages are drawn on Qt's own thread (report_pages._Renderers)."""
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch

import _setup
from _fixtures import capannone
from quick.gestures import TOUCHPAD_PACE
from PySide6.QtCore import QObject, QPoint, QPointF, QSize, Qt, QUrl
from PySide6.QtGui import QPainter, QPdfWriter, QWheelEvent
from PySide6.QtPdf import QPdfDocument
from PySide6.QtQuick import QQuickView
from PySide6.QtWidgets import QApplication

from meridiana.app.platform import config
from meridiana.app.session import ProjectSession
from meridiana.gui.backend import report_pages
from meridiana.gui.backend.controls import install_controls
from meridiana.gui.backend.report import ReportBackend


setUpModule = _setup.keep_global_state
PAGES = 12


def heavy_pdf(path):
    """Pages full of vector strokes, slow enough to draw to see whether the window waits for them."""
    writer = QPdfWriter(str(path))
    writer.setResolution(72)
    painter = QPainter(writer)
    for i in range(PAGES):
        if i:
            writer.newPage()
        for k in range(2000):
            painter.drawLine(20 + k % 550, 20 + (k * 7) % 800, 20 + (k * 13) % 550, 20 + (k * 3) % 800)
    painter.end()


class Scroll(unittest.TestCase):
    def setUp(self):
        self.app = _setup.quick_app()
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.pdf = Path(self.temp.name) / "heavy.pdf"
        heavy_pdf(self.pdf)

    def rows(self):
        return report_pages.publish([dict(path=str(self.pdf), index=i, ratio=297 / 210, page=str(i + 1))
                                     for i in range(PAGES)])

    def test_a_pdf_page_is_drawn_without_holding_the_window(self):
        pdf = QPdfDocument()
        pdf.load(str(self.pdf))
        started = time.perf_counter()
        pdf.render(0, QSize(2400, 3394))
        alone = time.perf_counter() - started
        pdf.close()
        self.assertGreater(alone, 0.06, "the page must be slow to draw for the test to tell")
        key = self.rows()[0]["source"]
        done = []
        report_pages._signals().done.connect(done.append)
        self.addCleanup(report_pages._signals().done.disconnect, done.append)
        report_pages.ask(f"{key}/2400")
        last, gaps, end = time.perf_counter(), [], time.perf_counter() + 10
        while not done and time.perf_counter() < end:
            self.app.processEvents()
            time.sleep(0.001)  # wait: the loop measures the frames' times, a turn of events every millisecond
            now = time.perf_counter()
            gaps.append(now - last)
            last = now
        self.assertEqual(done, [f"{key}/2400"])
        self.assertEqual(report_pages.take(done[0]).width(), 2400)
        # before: the window's Python waited the whole render (153 ms for 156 ms drawn, 22/11/2026)
        self.assertLess(max(gaps), alone / 2, (max(gaps), alone))

    def test_continuous_scroll_with_the_contents_open_moves_with_the_fingers_only(self):
        cfg = config.Config()
        backend = ReportBackend(ProjectSession(capannone()), cfg,
                                paths={"cache": self.temp.name, "config_file": Path(self.temp.name) / "c.json"})
        self.addCleanup(backend.close)
        backend._pages = self.rows()
        backend._count = PAGES
        backend._outline = [dict(title=f"Chapter {i}", level=1, page=i) for i in range(1, PAGES + 1)]
        view = QQuickView()
        self.addCleanup(_setup.dispose, view)
        install_controls(view.engine())
        report_pages.install(view.engine())
        view.setInitialProperties({"backend": backend, "showInspector": False})
        self.enterContext(patch.object(backend.center, "warm"))
        view.setSource(QUrl.fromLocalFile(str(
            _setup.ROOT / "src/meridiana/gui/qml/Meridiana/Report/ReportPage.qml")))
        self.assertEqual(view.status(), QQuickView.Status.Ready, [e.toString() for e in view.errors()])
        view.setResizeMode(QQuickView.ResizeMode.SizeRootObjectToView)
        view.resize(1200, 800)
        view.show()
        self.assertTrue(_setup.wait_for(view.isExposed, 3000))
        _setup.turn_events(self.app, 80)
        root = view.rootObject()
        preview = root.findChild(QObject, "exportPreview")
        tree = root.findChild(QObject, "reportOutline")
        self.assertTrue(tree.property("visible"))
        flick = preview.property("contentItem")
        asked, lit = [], []
        backend.pageAsked.connect(asked.append)
        tree.currentIndexChanged.connect(lambda: lit.append(tree.property("currentIndex")))
        centre = preview.mapToScene(QPointF(preview.width() / 2, preview.height() / 2))

        def wheel(pixels, phase):
            QApplication.sendEvent(view, QWheelEvent(centre, view.mapToGlobal(centre.toPoint()).toPointF(),
                                                     QPoint(0, pixels), QPoint(0, pixels), Qt.NoButton,
                                                     Qt.NoModifier, phase, False))

        ys = [flick.property("contentY")]
        wheel(0, Qt.ScrollBegin)
        for _ in range(220):
            wheel(-16, Qt.ScrollUpdate)
            _setup.turn_events(self.app, 1)
            ys.append(flick.property("contentY"))
        steps = [(b - a) / TOUCHPAD_PACE for a, b in zip(ys, ys[1:], strict=False)]
        self.assertTrue(all(0 <= s <= 16.01 for s in steps), [s for s in steps if not 0 <= s <= 16.01])
        self.assertAlmostEqual(ys[-1] - ys[0], 220 * 16 * TOUCHPAD_PACE, delta=1)
        # the light followed the pages, one row after the other, and never sent the preview anywhere
        self.assertGreaterEqual(len(lit), 2, lit)
        self.assertEqual(lit, sorted(lit))
        self.assertEqual(asked, [])
        wheel(0, Qt.ScrollEnd)


if __name__ == "__main__":
    unittest.main()
