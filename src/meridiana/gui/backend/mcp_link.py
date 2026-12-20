# SPDX-License-Identifier: GPL-3.0-or-later
"""«Connect an assistant»: the open window's document to an MCP client, with the operator's grants.

The host gives the document (an adapter of the common session), its catalogue and its name, adds the
command to its Help menu and calls `document_changed()` after every change and `stop()` when the
document goes. The kit does the rest: the choice of the grants (reading, navigating, changing, new
files in a chosen folder, downloads), the session code copied for the client, the local channel, the
session's calls on the window's thread, the confirmation in the window (mcp_review.WindowReview),
trust for the session and its end, the disconnection.

The window never waits: a call is a coroutine of the common Session driven on the window's thread,
step by step; it pauses at the operator's answer and at a new file or a download, which run in a
thread of their own, and resumes on a later turn of the window's events."""
import asyncio
import threading
from dataclasses import dataclass

from PySide6.QtCore import Property, QObject, QTimer, Signal, Slot
from PySide6.QtNetwork import QLocalServer
from shiboken6 import isValid

from .commands import Command
from .mcp_review import WindowReview

CONNECTIONS = 8
READ_SECONDS = 5


def drive(coroutine, done):
    """Run a session's call on the window's thread, a step at a time (the common app/mcp_link.drive), each step on a
    later turn of Qt's events."""
    from meridiana.app import mcp_link

    mcp_link.drive(coroutine, done, lambda step: QTimer.singleShot(0, step))


class WindowJobs(QObject):
    """The session's jobs (common mcp_session.Jobs) away from the window's thread: a new file, a download, a heavy
    read in a thread or in an offline child. cancel() stops the children under way: they are killed (review C8)."""
    _finished = Signal(object, object, object)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._finished.connect(lambda pending, value, error: pending.fail(error) if error else pending.resolve(value))
        self._loops = set()

    def run(self, function):
        from meridiana.app.mcp_link import Pending

        pending = Pending()

        def work():
            try:
                value, error = function(), None
            except BaseException as failed:  # noqa: BLE001 - raised where the session awaits; a cancel too
                value, error = None, failed if isinstance(failed, Exception) else RuntimeError('cancelled')
            self._finished.emit(pending, value, error)

        threading.Thread(target=work, name='mcp-job', daemon=True).start()
        return pending

    def write(self, target, writer):
        from meridiana.app import mcp_files
        return self.run(lambda: mcp_files.publish(target, writer))

    def network(self, module, arguments):
        from meridiana.app import mcp_jobs
        return self._child(lambda: mcp_jobs.network(module, arguments))

    def read(self, function, seconds):
        pending = self.run(function)
        QTimer.singleShot(int(seconds * 1000), lambda: pending.fail(TimeoutError()))
        return pending

    def offline(self, module, operation, payload, seconds):
        from meridiana.app import mcp_jobs
        return self._child(lambda: mcp_jobs.offline(module, operation, payload, timeout=seconds))

    def _child(self, start):
        """A child of the common mcp_jobs on a loop of its own, in a thread: a cancel kills it (mcp_jobs.child)."""
        def work():
            loop = asyncio.new_event_loop()
            task = loop.create_task(start())
            self._loops.add((loop, task))
            try:
                return loop.run_until_complete(task)
            finally:
                self._loops.discard((loop, task))
                loop.close()

        return self.run(work)

    def cancel(self):
        for loop, task in tuple(self._loops):
            loop.call_soon_threadsafe(task.cancel)


@dataclass(frozen=True)
class LinkChoice:
    label: str
    levels: frozenset
    folder: bool = False          # asks a folder for the new files (Level.WRITE)


def default_choices(catalogue, document, _):
    """Reading; navigating; changing (an editable document); new files; downloads (Daniel 10/12/2026, decision 7)."""
    from meridiana.app.mcp_contracts import Level

    kinds = {op.kind for op in catalogue.operations.values()}
    read = frozenset({Level.READ})
    view = read | {Level.VIEW} if 'view' in kinds else read
    choices = [LinkChoice(_('Read only'), read)]
    if view != read:
        choices.append(LinkChoice(_('Read and navigate'), view))
    if document.editable() and 'edit' in kinds:
        edit = view | {Level.EDIT}
        choices.append(LinkChoice(_('Read, navigate and change'), edit))
        if 'file' in kinds:
            choices.append(LinkChoice(_('Change and export…'), edit | {Level.WRITE}, folder=True))
        if 'network' in kinds:
            choices.append(LinkChoice(_('Change, export and download…') if 'file' in kinds else _('Change and download'),
                                      edit | {Level.NETWORK} | ({Level.WRITE} if 'file' in kinds else set()),
                                      folder='file' in kinds))
    return choices


class AssistantLink(QObject):
    """The host makes one per window, puts `command` in its commands and Help menu, then calls bind().

    app_id: the app's ID (the channel's name); document(): the open document's adapter, or None;
    catalogue(adapter): its Catalogue; name(): the document's name shown in the reviews, never a path;
    translate: the kit's translator; choices(catalogue, adapter, _): the grants offered, else default_choices;
    clients(): {'claude-code': line, 'codex': line} to copy for a client's first setup (common
    mcp_launch.client_lines; the app never writes in the clients' files); audit(): the technical log of changes,
    files and downloads (common mcp_session.FileAudit), or None; note(adapter): a sentence of the host under the
    question of the grants, or '' (Meridiana: what a reserved project asks)."""
    changed = Signal()

    def __init__(self, *, app_id, document, catalogue, name, translate, choices=None, clients=None, audit=None,
                 note=None, confirm_pairing=False, parent=None):
        super().__init__(parent)
        self.app_id, self._document, self._catalogue, self._name = app_id, document, catalogue, name
        self.tr, self._choices = translate, choices or default_choices
        self._clients, self._audit = clients, audit
        self._confirm_pairing, self._approved = confirm_pairing, None
        self._note = note or (lambda _adapter: '')
        self._reading = {}                       # a socket: the timer of its request's read, kept here (no findChild)
        self.controller = self.session = self.door = self.server = self.adapter = None
        self.review = WindowReview(translate, self)
        self.jobs = WindowJobs(self)
        self.sockets, self.calling, self.copied, self.picker, self._waiting = set(), set(), '', None, None
        self.command = Command('assistant', self.tr('Connect an assistant'), 'Ctrl+Alt+M', callback=self.toggle,
                               icon='external-link')
        # the trust ends after a while without calls (review M6): the sign goes when it does, without a call
        self._trust_timer = QTimer(self)
        self._trust_timer.setSingleShot(True)
        self._trust_timer.timeout.connect(self._expire_trust)

    linked = Property(bool, lambda self: self.session is not None, notify=changed)
    trusted = Property(bool, lambda self: bool(self.session and self.session.trusted), notify=changed)

    def bind(self, controller):
        self.controller = controller
        controller.use_assistant(self)
        controller.closed.connect(self.stop)

    # --- the command

    @Slot()
    def toggle(self):
        if self.session is None:
            self._offer()
            return
        actions = self._copies()
        if self.session.trusted:
            actions.append({'text': self.tr('Stop trusting'), 'run': self.end_trust})
        actions.append({'text': self.tr('Disconnect'), 'run': self.stop})
        self._show(self.tr('Assistant connected'), self._hint(), actions)

    def _offer(self):
        try:
            from meridiana.app import mcp_session  # noqa: F401 - the optional MCP dependencies (jsonschema)
        except ImportError:
            self._show(self.tr('Connect an assistant'), self.tr('Install the optional MCP dependencies first.'), [])
            return
        adapter = self._document()
        if adapter is None:
            self._show(self.tr('Connect an assistant'), self.tr('Open a document first.'), [])
            return
        catalogue = self._catalogue(adapter)
        actions = [{'text': choice.label, 'run': lambda c=choice: self._chosen(adapter, catalogue, c)}
                   for choice in self._choices(catalogue, adapter, self.tr)]
        note = self._note(adapter)
        self._show(self.tr('Connect an assistant'), self.tr('What may the assistant do with {name}?').format(
            name=self._name()) + ('\n\n' + note if note else ''), actions)

    def _chosen(self, adapter, catalogue, choice):
        if adapter is not self._document():
            return
        if choice.folder:
            self._ask_folder(adapter, catalogue, choice)
        else:
            self.start(choice.levels, adapter=adapter, catalogue=catalogue)

    def _ask_folder(self, adapter, catalogue, choice):
        from PySide6.QtQml import QQmlComponent, qmlEngine

        if self.picker is None:
            component = QQmlComponent(qmlEngine(self.controller.window))
            component.loadFromModule('Casa.Dialogs', 'SystemFileDialog')
            self.picker = component.create()
            if self.picker is None:
                return
            self.picker.setParent(self)
            self.picker.setParentItem(self.controller.window.contentItem())
            self.picker.accepted.connect(self._folder_chosen)
            self.picker.rejected.connect(lambda _purpose: setattr(self, '_waiting', None))
        self._waiting = (adapter, catalogue, choice)
        self.picker.ask({'kind': 'folder', 'purpose': 'mcp-folder', 'title': self.tr('Choose a folder for new files')})

    def _folder_chosen(self, purpose, url):
        waiting, self._waiting = self._waiting, None
        if purpose == 'mcp-folder' and waiting and url.isLocalFile() and url.toLocalFile():
            adapter, catalogue, choice = waiting
            if adapter is self._document():
                self.start(choice.levels, folder=url.toLocalFile(), adapter=adapter, catalogue=catalogue)

    def _show(self, title, message, actions):
        self.controller.tell(title, message, actions)

    def _line(self):
        return '--mcp --window ' + self.door.code

    def _copy(self):
        """Copy the code; once a client took it, a new code for the same session and grants: a client that
        restarts its server is a new process (review C6). The old code stops working."""
        from PySide6.QtGui import QGuiApplication
        if self.door is not None and self.door.client is not None:
            opened = self._listen()
            if opened is None:
                return
            if self.copied:
                self._forget_clipboard()
            if opened is not None:
                old = self.server
                self.door, self.server = opened
                old.close()
                old.deleteLater()
                for local in tuple(self.sockets):
                    local.abort()
        if self.door is None:
            return
        self.copied = self._line()
        QGuiApplication.clipboard().setText(self.copied)

    def _listen(self, code=None):
        """A new code (or the one given) and its channel: (door, server), or None when it cannot be opened."""
        from meridiana.app import mcp_link

        door = mcp_link.Door(code or mcp_link.new_code())
        server = QLocalServer(self)
        server.setSocketOptions(QLocalServer.SocketOption.UserAccessOption)
        server.setMaxPendingConnections(CONNECTIONS)
        name = mcp_link.endpoint(self.app_id, door.code)
        QLocalServer.removeServer(name)
        if not server.listen(name):
            server.deleteLater()
            return None
        server.newConnection.connect(self._connect)
        return door, server

    # --- the link

    def start(self, levels, *, folder=None, adapter=None, catalogue=None, code=None):
        """Listen for one client with these grants (with this code: an automated test). True when the link is open."""
        from meridiana.app import mcp_files, mcp_session

        self.stop()
        adapter = adapter or self._document()
        if adapter is None or self.controller is None:
            return False
        catalogue = catalogue or self._catalogue(adapter)
        outputs = mcp_files.OutputFolder(folder) if folder else None
        if folder:
            mcp_files.sweep(folder)              # what a write stopped halfway left (review C8)
        session = mcp_session.Session(adapter, catalogue, mcp_session.Grants(frozenset(levels), outputs=outputs),
                                      confirm=self.review, jobs=self.jobs, name=self._name(),
                                      audit=self._audit() if self._audit else None)
        opened = self._listen(code)
        if opened is None:
            self._show(self.tr('Connect an assistant'), self.tr('The local connection could not be opened.'), [])
            return False
        door, server = opened
        self.session, self.door, self.server, self.adapter = session, door, server, adapter
        self.command.set_state(text=self.tr('Disconnect assistant'), checked=True)
        self.changed.emit()
        self._show(self.tr('Assistant connected'), self._hint(), self._copies())
        return True

    def _hint(self):
        return self.tr("Copy the code only for the assistant you want to connect. Restart its server after copying.")

    def _copies(self):
        actions = [{'text': self.tr('Copy the code'), 'run': self._copy}]
        if self._clients is not None:
            for key, text in (('claude-code', self.tr('Copy for Claude Code')), ('codex', self.tr('Copy for Codex'))):
                actions.append({'text': text, 'run': lambda k=key: self._copy_line(k)})
        return actions

    def _copy_line(self, key):
        from PySide6.QtGui import QGuiApplication
        QGuiApplication.clipboard().setText(self._clients()[key])

    @Slot()
    def stop(self):
        """Disconnect: the session is revoked, a pending confirmation is No, the channel closes."""
        if self.copied:
            self._forget_clipboard()
        session, self.session = self.session, None
        if session is not None:
            session.revoke()
        self.review.answer('no')
        self._trust_timer.stop()
        self.jobs.cancel()                       # a download under way: its child is killed (review C8)
        if self.server is not None:
            self.server.close()
            self.server.deleteLater()
        for local in tuple(self.sockets):
            local.abort()
        self.sockets.clear()
        self._reading.clear()
        self._approved = None
        self.server = self.door = self.adapter = None
        if isValid(self.command):              # the window may have gone with its commands
            self.command.set_state(text=self.tr('Connect an assistant'), checked=False, tip='')
        self.changed.emit()

    @Slot()
    def end_trust(self):
        if self.session is not None:
            self.session.end_trust()
            self._follow()

    def document_changed(self):
        """The host calls it after every change of the document, also one made by hand."""
        if self.session is not None:
            self.session.document_changed()

    def _follow(self):
        left = self.session.trust_left() if self.session is not None else None
        if left is None:
            self._trust_timer.stop()
        else:
            self._trust_timer.start(int(left * 1000) + 50)
        tip = self.tr('This session is trusted: changes and new files ask no more.') if self.trusted else ''
        if self.command.tip != tip:
            self.command.set_state(tip=tip)
        self.changed.emit()

    def _expire_trust(self):
        if self.session is not None:
            self.session.expire_trust()
            self._follow()

    # --- the channel

    def _connect(self):
        while self.server is not None and self.server.hasPendingConnections():
            local = self.server.nextPendingConnection()
            if len(self.sockets) >= CONNECTIONS:
                local.abort()
                local.deleteLater()
                continue
            self.sockets.add(local)
            local.setReadBufferSize(64 * 1024)
            local.disconnected.connect(lambda s=local: self._drop(s))
            local.readyRead.connect(lambda s=local: self._receive(s))
            timer = self._reading[local] = QTimer(local)
            timer.setSingleShot(True)
            timer.timeout.connect(lambda s=local: s.abort())     # a slot of the socket warns on Linux (PySide)
            timer.start(READ_SECONDS * 1000)
            self._receive(local)

    def _drop(self, local):
        self.sockets.discard(local)
        self._reading.pop(local, None)
        if local in self.calling:
            # the client gave up during its call: a confirmation open for it is No (review C7)
            self.calling.discard(local)
            self.review.answer('no')
        local.deleteLater()

    def _receive(self, local):
        from meridiana.app.mcp_contracts import REQUEST_LIMIT, AccessError

        if local not in self.sockets or not local.canReadLine():
            if local.bytesAvailable() > REQUEST_LIMIT:
                local.abort()
            return
        timer = self._reading.pop(local, None)
        if timer is not None:
            timer.stop()                         # read: the answer may wait for the operator
        raw = bytes(local.readLine(REQUEST_LIMIT + 1))
        session, door = self.session, self.door
        try:
            if session is None or self.adapter is not self._document():
                self.stop()
                raise AccessError('window_disconnected')
            tool, arguments = door.open(raw)
            if door.bound and self.copied:
                self._forget_clipboard()
            if tool == 'list':
                self._answer(local, door.listing(session.registry, arguments))
                return
            if self._confirm_pairing and tool != 'validate' and self._approved is not door:
                if not door.bound:
                    raise AccessError('permission_denied')
                call = self._pair(local, door, session, tool, arguments)
            else:
                call = (session.validate_emission({'context': arguments}, wire_id=None) if tool == 'validate'
                        else session(tool, arguments))
        except AccessError as error:
            self._answer(local, error=error)
            return
        self.calling.add(local)
        drive(call, lambda value, error: self._done(local, session, value, error))

    async def _pair(self, local, door, session, tool, arguments):
        """A pairing code proves possession, not the identity of the requesting process."""
        from meridiana.app.mcp_contracts import AccessError
        from meridiana.app.mcp_review import Review

        prompt = Review('consent', self._name(), self._note(self.adapter), session=False)
        answer = await self.review(prompt)
        if door is not self.door or session is not self.session:
            raise AccessError('window_disconnected')
        if answer != 'yes' or local not in self.sockets or self.adapter is not self._document():
            self.stop()
            raise AccessError('permission_denied')
        self._approved = door
        return await session(tool, arguments)

    def _done(self, local, session, value, error):
        from meridiana.app.mcp_contracts import AccessError

        self.calling.discard(local)
        if error is not None and not isinstance(error, AccessError):
            error = AccessError('internal_error')
        if session is self.session:
            self._follow()
        from meridiana.app.mcp_link import Door
        # measured as the MCP process measures what it sends on (review M7)
        self._send(local, Door.answer({} if value is None and error is None else value, error))

    def _answer(self, local, value=None, error=None):
        from meridiana.app.mcp_link import Door
        self._send(local, Door.reply(value, error))

    def _send(self, local, raw):
        if local not in self.sockets:
            return
        local.write(raw)
        local.disconnectFromServer()

    def _forget_clipboard(self):
        """The code serves one client: once it is bound, the line copied for it leaves the clipboard."""
        from PySide6.QtGui import QGuiApplication
        clipboard = QGuiApplication.clipboard()
        if clipboard.text() == self.copied:
            clipboard.clear()
        self.copied = ''
