"""The actual map job and report export on the synthetic shed with obstacles."""
import os
import tempfile
import unittest
from pathlib import Path

import _setup
from _fixtures import capannone_rho, clear_sky_meteo, inverter_record, write_cache
from meridiana import i18n
from meridiana.app import jobs, pipeline
from meridiana.app.platform.config import Config
from meridiana.app.report.compose import compose
from meridiana.app.session import ProjectSession
from meridiana.app.sun_map import SunMap
from meridiana.gui.backend.report import ReportBackend
from meridiana.gui.backend.work import WorkBackend

setUpModule = _setup.keep_global_state


class SunMapExport(unittest.TestCase):
    def test_export_of_current_map_then_edit_with_map_off(self):
        from pypdf import PdfReader

        app = _setup.qt_or_skip()
        self.addCleanup(i18n.setup, i18n.language())
        i18n.setup("en")
        folder = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(folder.cleanup)
        root = Path(folder.name)
        project = capannone_rho()
        project.name = "Synthetic shed"
        project.report = {"off": ["register"], "revision": "R01"}
        project.subfields[0].filled = True
        project.energy = {"inverters": [{"record": inverter_record(), "count": 4, "name": "Test"}]}
        write_cache(clear_sky_meteo(), root)
        session = ProjectSession(project)
        session.results, session.layout_keys, _laid = jobs.layout_of(project)
        session.energy = pipeline.compute(project, session.results, root, fetch=False).as_dict()
        session.energy_key_computed = session.expected_key()
        work = WorkBackend(session)
        self.addCleanup(work.close)
        sun = SunMap(work.center, session, root)
        self.addCleanup(sun.close)
        backend = ReportBackend(session, Config(), paths={"cache": root}, center=work.center, sun_map=sun)
        self.addCleanup(backend.close)

        def export(name):
            path = root / name
            backend.exportPdf(str(path))
            self.assertTrue(_setup.wait_until(app, lambda: not backend.busy, seconds=120), backend.status)
            self.assertFalse(backend.error, backend.error)
            return path

        missing = PdfReader(export("missing.pdf"))
        self.assertTrue(any("missing or out of date" in page.extract_text() for page in missing.pages))
        sun.set_on(True)
        self.assertTrue(_setup.wait_until(app, lambda: sun.done or sun.error, seconds=120), sun.error)
        self.assertFalse(sun.error, sun.error)
        snapshot = sun.report_snapshot()
        self.assertIsNotNone(snapshot)
        self.assertGreater(max(float(a["loss"].max()) for a in snapshot["arrays"]), 2.0)
        self.assertEqual(len(snapshot["arrays"]), 1)
        array = snapshot["arrays"][0]
        annual = next(step.value for step in session.energy["sim"].chain if step.key == "near")
        average = float(array["year"].mean(dtype="float64"))
        self.assertLess(abs(annual - average) / annual, 0.0005)
        print(f"Sun map mean {average:.6f} kWh/m², energy-yield simulation {annual:.6f} kWh/m²")
        report = compose(project, {**backend.report_data(), "sun_map": snapshot})
        svg = report.makers["sun-map-1.svg"]()
        target = export("R01.pdf")
        pages = [page.extract_text() for page in PdfReader(target).pages]
        figure_page = next(i for i, page in enumerate(pages) if "annual irradiation loss from nearby obstacles (%)" in page)
        backend.setActive(True)
        backend.requestPreview()
        self.assertTrue(_setup.wait_until(app, lambda: not backend.busy, seconds=120), backend.status)
        self.assertEqual(backend.pageCount, len(pages))
        capture = os.environ.get("MERIDIANA_SUN_MAP_REPORT_CAPTURE")
        if capture:
            from PySide6.QtCore import QSize, Qt
            from PySide6.QtGui import QImage, QPainter
            from PySide6.QtPdf import QPdfDocument

            out = Path(capture)
            out.mkdir(parents=True, exist_ok=True)
            (out / "mappa_R01.svg").write_bytes(svg)
            (out / "relazione_R01.pdf").write_bytes(target.read_bytes())
            doc = QPdfDocument()
            self.assertEqual(doc.load(str(target)), QPdfDocument.Error.None_)
            size = doc.pagePointSize(figure_page) * 2
            rendered = doc.render(figure_page, QSize(round(size.width()), round(size.height())))
            paper = QImage(rendered.size(), QImage.Format.Format_RGB32)
            paper.fill(Qt.GlobalColor.white)
            painter = QPainter(paper)
            painter.drawImage(0, 0, rendered)
            painter.end()
            self.assertTrue(paper.save(str(out / "pagina_R01.png")))
            doc.close()
        sun.set_on(False)
        self.assertIsNotNone(sun.report_snapshot())
        session.edit("Change the parapet", lambda p: setattr(p.buildings[0], "parapet", 1.2))
        self.assertIsNone(sun.report_snapshot())
