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
        pending.extend(reversed(node.childItems()))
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


    def test_weather_permission_actions_and_safe_details_in_the_window(self):
        from unittest.mock import patch
        import requests
        from PySide6.QtCore import QCoreApplication
        from quick.gestures import click, item, wait_for_layout

        project = capannone()
        project.reserved = True
        get = self.enterContext(patch('requests.get', side_effect=requests.exceptions.ProxyError(
            'Proxy refused private data (secret) for https://example.invalid/?lat=12.3456')))
        host = self.window(project)
        shell, session, win = host.shell, host.bridge.session, host.window
        settings = host.parts.controllers['settings']

        def press(name):
            wait_for_layout(win)
            button = item(win, name)
            self.assertTrue(button.isVisible())
            click(QCoreApplication.instance(), win, button.mapToScene(button.boundingRect().center()))
            pump(150)

        settings.setValue('network_pvgis', False)
        shell.trigger('fetch_pvgis')
        self.assertEqual(shell.noticeAction, 'weather_settings')
        self.assertFalse(item(win, 'shellCommandDialog').property('visible'))
        press('statusNoticeAction')
        wait_for(lambda: win.property('fileOpen'))
        self.assertEqual(host.parts.controllers['files'].section, 'preferences:privacy')
        shell.fileOpenRequested.emit(False)
        pump(350)
        settings.setValue('network_pvgis', True)
        shell.trigger('fetch_pvgis')
        self.assertEqual(shell.noticeAction, 'weather_site')
        press('statusNoticeAction')
        self.assertTrue(session.project.reserved)
        self.assertFalse(session.project.network_consent)
        get.assert_not_called()
        session.edit('Weather', lambda p: setattr(p, 'network_consent', p.consent_for('pvgis', True)))
        shell.trigger('fetch_pvgis')
        wait_for(lambda: shell.noticeAction == 'fetch_pvgis', 8)
        self.assertEqual(get.call_count, 2)
        self.assertIn('proxy', shell.notice.lower())
        notice = shell.notice
        press('statusNoticeDetails')
        self.assertTrue(item(win, 'shellCommandDialog').property('visible'))
        self.assertIn('PVGIS 5.3', host.tasks.message)
        self.assertIn('PVGIS 6', host.tasks.message)
        for word in ('secret', 'private', 'example.invalid', '12.3456'):
            self.assertNotIn(word, notice)
            self.assertNotIn(word, host.tasks.message)

    def test_returning_pvgis_offers_a_choice_without_replacing_the_epw(self):
        import os
        from unittest.mock import patch
        from PySide6.QtCore import QCoreApplication
        from calcoli.test_epw import write_epw
        from quick.gestures import click, item, wait_for_layout
        from _fixtures import FakePvgis
        from meridiana.app import weather_auto, weather_job
        from meridiana.core.energy import epw, meteo

        project = capannone()
        project.reserved = True
        project.network_consent = project.consent_for("epw", True)
        service = self.enterContext(FakePvgis(fail=True))
        host = self.window(project)
        session, shell, win = host.bridge.session, host.shell, host.window
        path = host.bridge.cache / 'station.epw'
        write_epw(path)
        raw = epw.read(path, project.site.lat, project.site.lon)
        raw['meta'].update(provider='OneBuilding', period=[2011, 2025])
        self.enterContext(patch.object(weather_job, '_station', return_value=raw))
        self.enterContext(patch.dict(os.environ, {weather_auto.OFF: ''}))

        def press(name):
            wait_for_layout(win)
            button = item(win, name)
            self.assertTrue(button.isVisible())
            click(QCoreApplication.instance(), win, button.mapToScene(button.boundingRect().center()))
            pump(150)

        session.edit('PVGIS', lambda p: setattr(p, 'network_consent', p.consent_for('pvgis', True)))
        wait_for(lambda: 'OneBuilding' in shell.notice, 12)
        self.assertTrue(meteo.station_backup(session.project.climate['tmy']))
        service.fail = False
        shell.show_notice("Different error", 0, "error")
        host.work.weather.check_return()
        wait_for(lambda: host.work.weather.candidate is not None, 15)
        self.assertEqual(shell.notice, "Different error")
        shell.dismissNotice()
        wait_for(lambda: shell.noticeAction == 'use_pvgis', 5)
        shell.show_notice("Another task", 0, "busy")
        shell.dismissNotice()
        wait_for(lambda: shell.noticeAction == 'use_pvgis', 5)
        self.assertTrue(meteo.station_backup(session.project.climate['tmy']))
        host.bridge._checks_failed('Calculation error')
        wait_for_layout(win)
        self.assertEqual(item(win, 'statusHint').property('text'), 'Calculation error')
        self.assertFalse(item(win, 'statusKeepEpw').isVisible())
        self.assertFalse(item(win, 'statusNoticeAction').isVisible())
        host.bridge._checks_failed('')
        press('statusKeepEpw')
        self.assertFalse(shell.noticeAction)
        self.assertTrue(meteo.station_backup(session.project.climate['tmy']))
        shell.trigger('fetch_pvgis')
        wait_for(lambda: shell.noticeAction == 'use_pvgis', 5)
        press('statusNoticeAction')
        self.assertEqual(session.project.climate['tmy']['meta']['version'], '5.3')
        session.undo.undo()
        self.assertTrue(meteo.station_backup(session.project.climate['tmy']))

    def test_import_a_local_epw_offline_and_undo_without_granting_network_access(self):
        from unittest.mock import patch
        from calcoli.test_epw import write_epw
        from PySide6.QtCore import QUrl
        from meridiana.app import pipeline

        project = capannone()
        project.reserved = True
        project.network_consent = {}
        get = self.enterContext(patch('requests.get', side_effect=AssertionError('unexpected network request')))
        host = self.window(project)
        host.shell.trigger('phase_production')
        session = host.bridge.session
        path = host.bridge.cache / 'private-example.epw'
        write_epw(path)
        host.tasks.importEpw(QUrl.fromLocalFile(str(path)).toString())
        wait_for(lambda: 'tmy' in session.project.climate, 10)
        state = shown(host.window, 'meteoState')
        self.assertIsNotNone(state)
        self.assertIn('EPW', state.property('text'))
        year = pipeline.weather_of(session.project, host.bridge.cache, network=False)
        self.assertIn('123456', year.source.label)
        self.assertIn('km', year.source.label)
        self.assertNotIn('private', year.source.label)
        self.assertIn('December', year.source.label)
        self.assertEqual(len(year.data), 8760)
        session.undo.undo()
        self.assertNotIn('tmy', session.project.climate)
        session.undo.redo()
        self.assertTrue(pipeline.weather_at_hand(session.project, host.bridge.cache))
        self.assertEqual(session.project.network_consent, {})
        get.assert_not_called()

    def test_economics_replaces_a_json_failure_with_a_safe_weather_action(self):
        from unittest.mock import patch
        from PySide6.QtCore import QCoreApplication
        from quick.gestures import click, item, wait_for_layout
        import requests

        project = capannone()
        project.reserved = True
        project.network_consent = project.consent_for('pvgis', True)
        error = requests.exceptions.JSONDecodeError('Expecting value', '<html>private</html>', 0)
        get = self.enterContext(patch('requests.get', side_effect=error))
        host = self.window(project)
        win = host.window
        host.shell.trigger('phase_economics')
        results = host.parts.controllers['results']
        results.update_results(dict(missing_sim='weather', error_sim='Weather missing'))
        wait_for(lambda: shown(win, 'emptyStateAction') is not None
                 and shown(win, 'emptyStateAction').property('text') == 'Fetch the weather', 5)
        wait_for_layout(win)
        button = shown(win, 'emptyStateAction')
        at = button.mapToScene(button.boundingRect().center())
        self.assertTrue(win.contentItem().boundingRect().contains(at))
        click(QCoreApplication.instance(), win, at)
        wait_for(lambda: host.shell.noticeAction == 'fetch_pvgis', 8)
        self.assertEqual(get.call_count, 2)
        wait_for(lambda: shown(win, 'emptyStateAction').property('text') == 'Try again', 3)
        self.assertIn('incompatible', host.shell.notice)
        self.assertEqual(shown(win, 'chartEmpty').property('description'), host.shell.notice)
        for word in ('MeteoError', 'Expecting value', 'private', 'PVGIS 5.3', 'RESPONSE'):
            self.assertNotIn(word, host.shell.notice)
        self.assertIn('PVGIS 5.3', host.work.weather.error)
        # The notice and its actions have the whole free row once the job has gone.
        wait_for(lambda: not item(win, 'statusBar').property('jobShown'), 5)
        for width in (1600, 796, 1600):
            win.resize(width, 800)
            wait_for_layout(win)
            hint = item(win, 'statusHint')
            self.assertGreater(hint.width(), 0)
            if width == 1600:
                self.assertFalse(hint.property('truncated'))
            edge = hint.mapToScene(hint.boundingRect().topRight()).x()
            for name in ('statusNoticeDetails', 'statusNoticeAction', 'statusNoticeClose'):
                action = item(win, name)
                self.assertTrue(action.isVisible(), name)
                self.assertGreaterEqual(action.mapToScene(action.boundingRect().topLeft()).x(), edge, name)
                edge = action.mapToScene(action.boundingRect().topRight()).x()
                self.assertLessEqual(edge, win.width(), name)
        self.assertFalse(host.warnings, host.warnings)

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
