"""File exports and the editable support draft, using the existing core services."""
from pathlib import Path
import platform

from PySide6.QtCore import QObject, Property, QThreadPool, QUrl, Signal, Slot
from PySide6.QtGui import QDesktopServices, QGuiApplication

from meridiana import __version__
from meridiana.app.exchange import dxf_export, pv_export, pv_import
from meridiana.app import feedback
from meridiana.core.rules import rules
from meridiana.i18n import N_, _

from .files import local_path
from .work import finish

EXPORT_SLOT = 'export'           # R731: the exports' row in the status bar's one bar (work.SLOT_COMMANDS)
IFC_TITLE, DXF_TITLE = N_('Export of the IFC model'), N_('Export of the DXF plan')


class FileActions(QObject):
    changed = Signal()
    exportIfcRequested = Signal()
    exportDxfRequested = Signal()
    exportPvVariantRequested = Signal()
    importPvRequested = Signal()
    importPvPreviewReady = Signal()

    def __init__(self, owner):
        super().__init__(owner)
        self.owner = owner
        self.job = None
        self._closed = False
        self.values = dict(title='', description='', diagnostics='', environment=True, context=False, include_diagnostics=False)
        self._status = ''
        self._pv_review = None
        self._pv_anchor = None

    @Property('QVariantMap', constant=True)
    def labels(self):
        return {key: _(value) for key, value in dict(
            intro='Review this draft before sharing it. The browser opens a GitHub draft; you decide whether to submit it. Reports there are public.',
            title='Title', description='Description', environment='Include application and system versions',
            context='Include the current phase and object counts', diagnostics='Include a selected diagnostic excerpt',
            preview='Preview of the shared text', copy='Copy draft', save='Save draft…', open='Open GitHub draft',
            note='Project files, paths, logs and the conversation are not attached. You can add selected files yourself on GitHub.',
            cancel='Cancel', exporting='Export the model as IFC4',
            pvTitle='Export the PV variant (JSON)',
            pvFilter='PV variant (*.json)', pvChoose='Choose the file…',
            pvScope='Open PV core 0.1.0. Exports the active variant, placed modules and representable DC connections. '
                    'The JSON lists omissions and limits, including other variants, structural details, '
                    'unrepresentable geometry or connections, unverified polarity, results and attachments.',
            pvImportTitle='Import PV connections (JSON)',
            pvImportReview='Review PV connections',
            pvImportSave='Save the project copy…',
            pvImportMer='Meridiana project (*.mer)',
            ifcAll='IFC4, the whole model (*.ifc)', ifcPlant='IFC4, the plant alone (*.ifc)',
            ifcOriginal="IFC, the plant added to the architect's model it came from (*.ifc)").items()} | dxf_export.words()

    @Property(str, notify=changed)
    def status(self):
        return self._status

    @Property(bool, notify=changed)
    def busy(self):
        return self.job is not None

    def draft(self):
        v, p = self.values, self.owner.session.project
        context = 'Phase: ' + str(self.owner.root.property('phase')) + '\nSubfields: ' + str(len(p.subfields))
        return feedback.Draft(v['title'], v['description'], __version__, platform.system(), platform.python_version(),
                              context if v['context'] else '', v['diagnostics'] if v['include_diagnostics'] else '',
                              include_environment=v['environment'])

    @Property(str, notify=changed)
    def preview(self):
        return self.draft().body()

    @Property(bool, notify=changed)
    def canShare(self):
        return bool(self.values['title'].strip() and self.values['description'].strip())

    @Slot(str, 'QVariant')
    def setDraft(self, key, value):
        if key in self.values:
            self.values[key] = str(value)[:180] if key == 'title' else value
            self.changed.emit()

    @Slot()
    def copyDraft(self):
        QGuiApplication.clipboard().setText(self.preview)

    @Slot(str)
    def saveDraft(self, url):
        path = QUrl(url).toLocalFile() if url.startswith('file:') else url
        try:
            with Path(path).open('x', encoding='utf-8') as stream:
                stream.write(self.values['title'] + '\n\n' + self.preview)
        except OSError as error:
            self._status = _('The draft could not be saved: {error}').format(error=error)
            self.changed.emit()

    @Slot()
    def openDraft(self):
        try:
            url = self.draft().issue_url()
        except ValueError:
            self._status = _('This draft is too long for a browser link. Copy or save it, then paste it into a new issue.')
        else:
            if not QDesktopServices.openUrl(QUrl(url)):
                self._status = _('The browser could not be opened. Copy or save the draft to keep it.')
        self.changed.emit()

    def copyNotes(self):
        session = self.owner.session
        QGuiApplication.clipboard().setText(rules.notes_text(rules.facts(session.project, session.results, session.energy)))

    @Slot(str)
    @Slot(str, str)
    def exportIfc(self, url, what='all'):
        if self.job is not None:
            return
        from .export_jobs import ExportIfcJob
        path = QUrl(url).toLocalFile() if url.startswith('file:') else url
        if not path.lower().endswith('.ifc'):
            path += '.ifc'
        session = self.owner.session
        part = what if what in ('plant', 'original') else 'all'
        self._status = _('IFC4: {file}').format(file=Path(path).name)
        if not self._submit('ifc', Path(path), {'part': part}):
            self.job = ExportIfcJob(session.photo(), session.known_layouts(), Path(path), session.state_key(), part)
            self._in_thread(IFC_TITLE)

    @Slot(result='QVariantList')
    def dxfFrames(self):
        return dxf_export.frame_choices(self.owner.session.project)

    @Property('QVariantList', constant=True)
    def dxfParts(self):
        return dxf_export.part_list()

    @Slot(str, str, 'QVariantList')
    def exportDxf(self, url, frame, parts):
        """The plan as a DXF (R513), in a job of the pool as the IFC: the same bar of words and Cancel."""
        if self.job is not None:
            return
        if not dxf_export.available():
            self._status = _('The DXF export needs ezdxf (MIT), which is not installed: «pip install ezdxf» in '
                             "Meridiana's Python.")
            self.changed.emit()
            return
        from .export_jobs import ExportDxfJob
        path = QUrl(url).toLocalFile() if url.startswith('file:') else url
        if not path.lower().endswith('.dxf'):
            path += '.dxf'
        session = self.owner.session
        frame = frame if frame in dxf_export.FRAMES else 'local'
        parts = tuple(p for p in parts if p in dxf_export.PARTS) or dxf_export.PARTS
        self._status = _('DXF: {file}').format(file=Path(path).name)
        if not self._submit('dxf', Path(path), {'frame': frame, 'parts': list(parts)}):
            self.job = ExportDxfJob(session.photo(), session.known_layouts(), Path(path), session.state_key(), frame, parts)
            self._in_thread(DXF_TITLE)

    def _submit(self, what, path, options):
        """R731: the export as a job of the window's center, in the layout's process (app/export_job.py): its row in
        the one bar with its progress and Cancel. False without the window's jobs (a page on its own): a thread then."""
        work = getattr(getattr(getattr(self.owner, 'host', None), 'bridge', None), 'work', None)
        if work is None:
            return False
        from meridiana.app import export_job
        job = self.job = _Export(path, what)
        job.handle = work.center.submit(
            export_job.KIND, export_job.request_of(self.owner.session, what, path, options),
            on_partial=None, on_done=lambda result, _stale: self._export_done(result) if self.job is job else None,
            on_failed=lambda _kind, text: self._export_done(RuntimeError(text)) if self.job is job else None)
        job.handle.title = (pv_import.TITLE if what.startswith('pv_import_')
                            else {'dxf': DXF_TITLE, 'pv_variant': pv_export.TITLE}.get(what, IFC_TITLE))
        if not getattr(self, '_follows_rows', False):
            self._follows_rows = True
            work.center.subscribe(self._rows)
        self.changed.emit()
        return True

    @Slot(str)
    def exportPvVariant(self, url):
        if self.job is not None or not url:
            return
        try:
            path = local_path(url)
            if not path.is_absolute():
                raise ValueError(_('Choose an absolute file path.'))
        except ValueError as error:
            self._notice(str(error))
            return
        if not path.suffix:
            path = path.with_suffix('.json')
        self._status = _('JSON: {file}').format(file=path.name)
        if not self._submit('pv_variant', path, {'registry': str(self.owner.paths.data / 'pv-export-identities')}):
            self._notice(_('PV variant export is available in the project window.'))

    def requestPvImport(self):
        if self.busy:
            return
        session = self.owner.session
        if session.path is None or session.path.suffix.lower() != '.mer' or session.dirty():
            self._notice(_('Save changes in the active .mer project before importing PV connections.'))
            return
        self.discardPvImport()
        self.importPvRequested.emit()

    @Slot(str)
    def previewPvImport(self, url):
        if self.busy or not url:
            return
        session = self.owner.session
        if session.path is None or session.dirty():
            self._notice(_('Save changes in the active .mer project before importing PV connections.'))
            return
        self._pv_anchor = (session.path, session.photo())
        self._submit('pv_import_preview', local_path(url), {
            'native': str(session.path), 'registry': str(self.owner.paths.data / 'pv-export-identities')})

    @Property(bool, notify=changed)
    def pvImportCanSave(self):
        plan = self._pv_review
        return bool(plan and plan.get("updates") and not plan["conflicts"])

    @Property(str, notify=changed)
    def pvImportPreview(self):
        plan = self._pv_review
        if not plan:
            return ""
        lines = [_('Existing strings: {strings} · Modules: {modules} · Omitted native strings: {omitted}').format(**plan),
                 _('Scope: MPPT destinations and the series order of existing strings.')]
        lines.extend(_('String {string}: inverter {oldInverter}, MPPT {oldMppt} → inverter {inverter}, MPPT {mppt}').format(
            **row) + (_(' · Series order changed') if row['order'] else '') for row in plan['changes'])
        if plan['extensions']:
            lines.append(_('Extensions to preserve: {names}').format(names=', '.join(plan['extensions'])))
        if plan['historical']:
            lines.append(_('Historical results: {names}').format(names=', '.join(plan['historical'])))
        return '\n\n'.join(lines + plan['conflicts'])

    def _pv_current(self):
        session = self.owner.session
        return (self._pv_anchor is not None and session.path == self._pv_anchor[0]
                and session.photo() is self._pv_anchor[1] and not session.dirty())

    @Slot(str)
    def savePvImport(self, url):
        if self.busy or not url or not self.pvImportCanSave:
            return
        if not self._pv_current():
            self.discardPvImport()
            self._notice(_('The active project changed after the preview. Review the proposal again.'))
            return
        path = local_path(url)
        if not path.suffix:
            path = path.with_suffix('.mer')
        self._submit('pv_import_save', path, {'review': self._pv_review})
        self.discardPvImport()

    @Slot()
    def discardPvImport(self):
        self._pv_review = self._pv_anchor = None
        self.changed.emit()

    def _rows(self):
        """The center's rows changed: an export cancelled from the bar ends here as the panel's Cancel does."""
        job = self.job
        if isinstance(job, _Export) and job.handle is not None and job.handle.state == 'cancelled':
            self._export_done(None)

    def _in_thread(self, title):
        self.job.signals.step.connect(self._export_step)
        self.job.signals.done.connect(self._export_done)
        self._row = self._adopt(title)
        self.changed.emit()
        QThreadPool.globalInstance().start(self.job)

    def _adopt(self, title):
        """R731: the export, which runs in a thread of its own, shown in the status bar's one bar with its Cancel (the
        window's jobs' center, when the window has one)."""
        work = getattr(getattr(getattr(self.owner, 'host', None), 'bridge', None), 'work', None)
        return work.center.adopt(title, cancel=self.cancelExport, slot=EXPORT_SLOT) if work is not None else None

    def _end_row(self, state='cancelled'):
        """The export's row goes, saying how it ended (work.finish): "done" only for a file written."""
        row, self._row = getattr(self, '_row', None), None
        if row is not None:
            finish(row, state)

    @Slot(float, str)
    def _export_step(self, fraction, what):
        row = getattr(self, '_row', None)
        if row is not None:
            row.progress(max(0.0, min(1.0, fraction)), 1.0, what)
        if not self._closed:
            kind = 'DXF' if self.job is not None and self.job.path.suffix.lower() == '.dxf' else 'IFC4'
            self._status = _('{kind}: {what}').format(kind=kind, what=what)
            self.changed.emit()

    @Slot(object)
    def _export_done(self, result):
        job, self.job = self.job, None
        self._end_row('failed' if isinstance(result, Exception) else 'cancelled' if result is None else 'done')
        if self._closed:
            return
        if getattr(job, 'what', '').startswith('pv_import_'):
            self._pv_import_done(job, result)
            return
        pv = getattr(job, 'what', '') == 'pv_variant'
        if isinstance(result, Exception):
            self._status = _('The model could not be written: {error}').format(error=result)
        elif pv and result is None:
            self._status = _('PV variant export stopped.')
        elif result is None:
            self._status = (_('DXF export stopped: nothing written.') if job.path.suffix.lower() == '.dxf' else
                            _('IFC export stopped: nothing written.'))
        else:
            kind = 'JSON' if pv else ('DXF' if job.path.suffix.lower() == '.dxf' else 'IFC4')
            self._status = _('{kind}: {file}').format(kind=kind, file=job.path)
        self._notice(self._status)

    def _pv_import_done(self, job, result):
        if isinstance(result, Exception):
            self._notice(_('PV connection import failed: {error}').format(error=result))
        elif result is None:
            self._notice(_('PV connection import stopped.'))
        elif job.what == 'pv_import_save':
            self._notice(_('Project copy saved: {file}').format(file=job.path.name))
        elif self._pv_current():
            self._pv_review = result
            self.changed.emit()
            self.importPvPreviewReady.emit()
        else:
            self._notice(_('The active project changed after the preview. Review the proposal again.'))

    def _notice(self, status):
        self._status = status
        self.changed.emit()
        # R731: the outcome in the status bar, as every job's (the export's row was in the one bar while it ran)
        shell = getattr(getattr(self.owner, 'host', None), 'shell', None)
        if shell is not None and self._status:
            shell.show_notice(self._status)

    @Slot()
    def cancelExport(self):
        job = self.job
        if job is not None:
            job.interrupt()
            if isinstance(job, _Export) and self.job is job:  # the center might already have told _rows
                self._export_done(None)
        self._end_row()

    def close(self):
        self._closed = True
        self.cancelExport()


class _Export:
    """An export running as a job of the center: what `_export_done` and Cancel read of it."""

    def __init__(self, path, what):
        self.path, self.what, self.handle = path, what, None

    def interrupt(self):
        if self.handle is not None and self.handle.active:
            self.handle.cancel()
