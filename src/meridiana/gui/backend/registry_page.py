# SPDX-License-Identifier: GPL-3.0-or-later
"""Qt adapter for the optional shared registry."""
import sqlite3
import threading
from pathlib import Path

from PySide6.QtCore import Property, QObject, QUrl, Signal, Slot

from meridiana.data.registry import MANIFEST_NAME, folder_manifest, read_exchange
from meridiana.i18n import _


class RegistryPage(QObject):
    changed = Signal()
    registryChanged = Signal()
    found = Signal(str, object, bool, str)

    def inspect(self, path):
        self._inspection += 1
        request = self._inspection
        prefix = self.registry.legacy_prefix

        def read():
            folder = Path(path).parent
            try:
                data = folder_manifest(folder, prefix)
                legacy = bool(data and not (folder / MANIFEST_NAME).is_file())
                error = ""
            except (OSError, ValueError) as failure:
                data, legacy, error = None, False, str(failure)
            try:
                if request == self._inspection:
                    self.found.emit(str(path), data, legacy, error)
            except RuntimeError:
                return  # The host closed while the filesystem was busy.

        threading.Thread(target=read, daemon=True).start()

    def __init__(self, parent):
        super().__init__(parent)
        self.registry = None
        self.query = self._status = ""
        self._state = {"clients": [], "allClients": [], "jobs": [], "projects": [], "folders": [], "selectedJob": ""}
        self._pending_import = None
        self._inspection = 0

    state = Property("QVariantMap", lambda self: self._state, notify=changed)
    status = Property(str, lambda self: self._status, notify=changed)
    # Manifest retries are asynchronous. Check for warnings only while the registry is visible.
    warningInterval = Property(int, lambda self: 800, constant=True)

    @Property("QVariantMap", constant=True)
    def labels(self):
        return {
            "title": _("Clients and jobs"),
            "client": _("New client"),
            "job": _("New job"),
            "saveJob": _("Save job"),
            "saveClient": _("Save client"),
            "jobName": _("Job name"),
            "jobCode": _("Job code"),
            "reserved": _("Reserved job"),
            "clientLabel": _("Client"),
            "clientName": _("Client name"),
            "search": _("Search"),
            "apply": _("Apply import"),
            "cancel": _("Cancel"),
            "folder": _("Link folder…"),
            "deleteRecord": _("Delete"),
            "reload": _("Reload"),
            "confirm": _("Delete this record?"),
            "project": _("Link project…"),
            "unlink": _("Unlink"),
            "move": _("Move link…"),
            "reservedExport": _("The registry contains reserved jobs. The JSON file is not encrypted and includes their names, contacts, project paths and folder paths. Write it only where these data may be stored."),
            "confirmExport": _("Export reserved jobs"),
            "manifest": _("Write manifest"),
            "close": _("Close"),
            "chooseClient": _("Choose client"),
            "chooseJob": _("Choose job"),
            "useFolder": _("Use folder job"),
            "series": _("Project series"),
            "import": _("Import registry…"),
            "export": _("Export registry…"),
        }

    @Slot(str)
    def refreshRegistry(self, text):
        if self.registry is None:
            return
        self.query = text
        self._state["clients"] = self.registry.list_clients(text)
        self._state["allClients"] = self.registry.list_clients() if text else self._state["clients"]
        self._state["jobs"] = self.registry.list_jobs(text)
        jid = self._state.get("selectedJob", "")
        self.selectJob(jid if jid and self.registry.job(jid) else "")

    @Slot()
    def reload(self):
        self._status = ""
        self.registry.flush()
        self.refreshRegistry(self.query)

    @Slot(result=str)
    def warnings(self):
        if not self.registry:
            return ""
        messages = [self.registry.warning] if self.registry.warning else []
        if self.registry.migration_error:
            messages.append(_("Import incomplete. The original is intact. Resolve the conflict and restart.")
                            + " " + self.registry.migration_error)
        for path, error in self.registry.manifest_errors.copy().values():
            messages.append(_("Manifest pending") + ": " + path + " (" + _(error) + ")")
        return "\n".join(messages)

    def _registry_action(self, function):
        if self.registry is None:
            self._status = _("No registry is open.")
            self.changed.emit()
            return False
        try:
            function()
        except (ValueError, OSError, sqlite3.Error) as error:
            message = str(error)
            if message == "UNIQUE constraint failed: jobs.code":
                self._status = _("Job code already in use.")
            elif message == "FOREIGN KEY constraint failed":
                self._status = _("Check the client and links.")
            else:
                self._status = _(message)
            self.changed.emit()
            return False
        self._status = ""
        self.refreshRegistry(self.query)
        self.registryChanged.emit()
        return True

    @Slot(str, str, str, result=bool)
    def saveClient(self, cid, stamp, name):
        return self._registry_action(lambda: self.registry.update_client(cid, expected=stamp, name=name.strip())
                                     if cid else self.registry.create_client(name))

    @Slot(str, str, str, str, str, bool, result=bool)
    def saveJob(self, jid, stamp, code, name, client, reserved):
        return self._registry_action(lambda: self.registry.update_job(
            jid, expected=stamp, code=code, name=name.strip(), client_id=client, reserved=reserved)
            if jid else self.registry.create_job(code, name, client, status="in_progress", reserved=reserved))

    @Slot(str, str, str, result=bool)
    def remove(self, kind, key, stamp):
        return self._registry_action(lambda: {
            "client": lambda: self.registry.delete_client(key, stamp),
            "job": lambda: self.registry.delete_job(key, stamp),
            "project": lambda: self.registry.unlink_project(key),
            "folder": lambda: self.registry.unlink_folder(key),
        }[kind]())

    @Slot(str, str, result=bool)
    def moveLink(self, fid, url):
        return self._registry_action(lambda: self.registry.relocate(fid, Path(QUrl(url).toLocalFile())))

    @Slot(str, result=bool)
    def linkProject(self, url):
        path = Path(QUrl(url).toLocalFile())
        return self._registry_action(lambda: self.registry.link_project(self._state["selectedJob"], path, path.stem))

    @Slot(str)
    def selectJob(self, jid):
        if self.registry is None:
            return
        self._state["selectedJob"] = jid
        self._state["jobDetail"] = self.registry.job(jid) or {}
        self._state["folders"] = self.registry.list_folders(jid) if jid else []
        self._state["projects"] = self.registry.list_projects(jid) if jid else []
        self.changed.emit()

    @Slot(str, result=bool)
    def linkFolder(self, path):
        path = QUrl(path).toLocalFile() if path.startswith("file:") else path
        return self._registry_action(lambda: self.registry.link_folder(self._state["selectedJob"], Path(path)))

    @Slot(str, bool, result=bool)
    def manifestConsent(self, fid, allowed):
        return self._registry_action(lambda: self.registry.set_manifest_consent(fid, allowed))

    @Slot(str)
    def importRegistry(self, path):

        path = QUrl(path).toLocalFile() if path.startswith("file:") else path
        self._pending_import = None
        self._state["canApplyImport"] = False

        def read():
            data = read_exchange(Path(path), legacy_prefix=self.registry.legacy_prefix)
            preview = self.registry.preview_import(data)
            self._pending_import = data
            self._state["canApplyImport"] = not preview["conflicts"]
            self._state["summary"] = [
                _(
                    "Import preview: {new} new, {updated} updated, {unchanged} unchanged."
                ).format(**preview),
                *preview["conflicts"],
            ]

        self._registry_action(read)

    @Slot(result=bool)
    def applyImport(self):
        if self._pending_import is None or not self._state["canApplyImport"]:
            return False
        if not self._registry_action(
            lambda: self.registry.import_data(self._pending_import)
        ):
            return False
        self._pending_import = None
        self._state["canApplyImport"] = False
        self._state["summary"] = []
        self.changed.emit()
        return True

    @Slot(result=bool)
    def hasReservedJobs(self):
        return bool(
            self.registry
            and any(
                j["reserved"] for j in self.registry.list_jobs(include_archived=True)
            )
        )

    @Slot(str, bool, result=bool)
    def exportRegistry(self, path, consent=False):
        if self.hasReservedJobs() and not consent:
            self._status = self.labels["reservedExport"]
            self.changed.emit()
            return False
        path = QUrl(path).toLocalFile() if path.startswith("file:") else path
        return self._registry_action(lambda: self.registry.export(Path(path)))
