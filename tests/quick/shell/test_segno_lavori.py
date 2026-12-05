"""R731 (Daniel 22/11/2026, form B): a job started by a command shows within ~150 ms in the status bar's one bar and
under the command that started it, and the command cannot start it twice. One case per command brought to the rule
(docs/revisioni/r42-lavori-in-corso.md, the census): add the next one here."""
import sys
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / 'src'), str(ROOT / 'tests'), str(ROOT / 'tests' / 'quick')]

from _fixtures import capannone, synthetic_plant  # noqa: E402
from meridiana import i18n  # noqa: E402
from meridiana.app import jobs  # noqa: E402
from meridiana.gui.application import QuickWindow, create_app  # noqa: E402
from quick.gestures import in_current_phase, pump, wait_for  # noqa: E402

# The 150 ms of Theme.motion.SIGN are measured on the real window (tools/bozzetti/segno/r731_collaudo.py, from its
# frames); here, offscreen and with other suites on the same PC, the sign must come while the job is still running.


def shown(win, name):
    """The item called `name` that is visible in the phase shown (the toolbar of each phase has its own commands)."""
    pending = [win.contentItem()]
    while pending:
        node = pending.pop()
        if node.objectName() == name and node.isVisible() and in_current_phase(win, node):
            return node
        pending.extend(node.childItems())
    return None


class SignOfJobs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        create_app()
        i18n.setup('en')

    def window(self, project):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        host = QuickWindow(project, Path(folder.name), real_views=True, theme={'theme': 'light'})
        self.addCleanup(host.close)
        self.host = host
        results, keys, _ = jobs.layout_of(host.bridge.session.project)
        host.bridge.accept_layout(0, results, keys)
        host.window.show()
        host.window.resize(1600, 960)
        pump(150)
        return host

    def until_sign(self, win, *names):
        """The row under the command, and the status bar's bar `busy` (the rows of work.rows; it shows Theme.motion.SIGN later):
        state, not drawing, since offscreen a frame of the window takes ~150 ms of software rendering."""
        start = time.perf_counter()
        work = self.host.parts.controllers['work']
        wait_for(lambda: bool(work.rows), 5)
        try:
            wait_for(lambda: all(shown(win, n) is not None for n in names), 5)
        except AssertionError:
            missing = [n for n in names if shown(win, n) is None]
            self.fail(f'no sign: {missing}')
        self.assertTrue(work.rows, 'the sign came while the job was still running')
        return time.perf_counter() - start

    def test_choose_the_inverters_automatically(self):
        host = self.window(synthetic_plant(80, 25))
        win = host.window
        host.shell.trigger('phase_plant')
        plant = host.parts.controllers['plant']
        wait_for(lambda: not plant.busy, 60)
        host.parts.controllers['plantActions'].openSection('inverter')
        pump(200)
        plant.sizeInverters('SolarEdge')
        self.until_sign(win, 'plant-sizing-row')
        tool = shown(win, 'tool_inverter_auto')
        self.assertTrue(tool.property('busy'))
        self.assertFalse(tool.property('enabled'), 'the command cannot start the job twice')
        self.assertFalse(shown(win, 'plant-inverter-auto').property('enabled'))
        plant.cancelSearch()
        wait_for(lambda: not tool.property('busy'), 5)

    def test_compute_from_the_empty_report(self):
        host = self.window(capannone())
        win = host.window
        host.shell.trigger('phase_report')
        pump(300)
        report = host.parts.controllers['report']
        self.assertFalse(report.ready)
        report.command('compute')
        self.until_sign(win, 'emptyStateJob')
        action = shown(win, 'emptyStateAction')
        self.assertFalse(action.property('enabled'), 'Compute cannot start the year twice')
        self.assertEqual(action.property('text'), report.labels['computing'])
        work = host.parts.controllers['work']
        work.cancel(work.slots['year']['id'])


    def test_export_the_plan_as_dxf(self):
        host = self.window(capannone())
        actions = host.parts.controllers['filePart'].actions
        work = host.parts.controllers['work']
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        actions.exportDxf(str(Path(folder.name) / 'plan.dxf'), 'local', [])
        wait_for(lambda: 'export' in work.slots, 5)
        self.assertTrue(work.busyCommands.get('export_dxf'), 'the command cannot start the export twice')
        wait_for(lambda: 'export' not in work.slots, 60)
        self.assertTrue((Path(folder.name) / 'plan.dxf').exists())

    def test_read_product_from_file_catalogue(self):
        host = self.window(capannone())
        catalog = host.parts.controllers['filePart'].catalog
        work = host.parts.controllers['work']
        wait_for(lambda: not catalog.busy, 15)
        catalog.readProduct(str(ROOT / 'tests/data/pvsyst/ET-M772BH550GL.PAN'))
        rows = work.center.rows()
        self.assertTrue(any(row['slot'] == 'file_catalog' for row in rows))
        wait_for(lambda: not catalog.busy, 15)
        self.assertTrue(catalog.editing)
        self.assertFalse(any(row['slot'] == 'file_catalog' for row in work.center.rows()))

    def test_render_report_preview_pages(self):
        from meridiana.gui.backend import report_pages

        host = self.window(capannone())
        report = host.parts.controllers['report']
        center = host.parts.controllers['work'].center
        pages = report_pages.publish([dict(note='A note', ratio=1.4), dict(note='Another note', ratio=1.4)])
        for page in pages:
            report.drawPage(f"{page['source']}/800")
        self.assertEqual(sum(row['slot'] == 'report_pages' for row in center.rows()), 1)
        wait_for(lambda: all(row['slot'] != 'report_pages' for row in center.rows()), 10)
        for page in pages:
            self.assertTrue(any(key == page['source'] and width == 800 for key, width, _ in report_pages.drawn))


    def test_a_failed_job_offers_its_retry_not_save_as(self):
        """R734: the sentence of a failed job stays until closed, with «Try again» when the job has one (the weather
        fetched by itself), never the «Save as» of a failed save."""
        host = self.window(capannone())
        win = host.window
        host.shell.show_notice('The weather could not be fetched', 0, 'error-job', 'fetch_pvgis')
        pump(100)
        self.assertIsNotNone(shown(win, 'statusNoticeAction'))
        self.assertIsNone(shown(win, 'statusSaveAs'))
        host.shell.show_notice('The weather could not be fetched', 0, 'error-job', '')
        pump(100)
        self.assertIsNone(shown(win, 'statusNoticeAction'))


if __name__ == '__main__':
    unittest.main()
