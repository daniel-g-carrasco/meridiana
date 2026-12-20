# SPDX-License-Identifier: GPL-3.0-or-later
"""The local SQLite registry of clients, jobs, project series, folders, index and tasks (R150, R151)."""

from __future__ import annotations

import json
import os
import re
import sqlite3
import tempfile
import uuid
import threading
import time
from contextlib import closing, contextmanager
from datetime import date, datetime, timezone
from pathlib import Path

from . import atomic

SCHEMA_VERSION = 4
EXCHANGE_VERSION = 1
MANIFEST_NAME = ".commessa.json"
STATUSES = ("waiting", "in_progress", "delivered", "archived")
PHASES = ("preliminary", "definitive", "executive", "construction")

_SCHEMA = """
CREATE TABLE clients (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    kind TEXT NOT NULL DEFAULT 'other',
    contacts TEXT NOT NULL DEFAULT '{}',
    notes TEXT NOT NULL DEFAULT '',
    archived INTEGER NOT NULL DEFAULT 0,
    created TEXT NOT NULL,
    updated TEXT NOT NULL
);
CREATE TABLE jobs (
    id TEXT PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    client_id TEXT NOT NULL REFERENCES clients(id),
    status TEXT NOT NULL,
    phase TEXT NOT NULL,
    reserved INTEGER NOT NULL DEFAULT 0,
    due TEXT NOT NULL DEFAULT '',
    created TEXT NOT NULL,
    updated TEXT NOT NULL
);
CREATE TABLE projects (
    id TEXT PRIMARY KEY,
    job_id TEXT NOT NULL REFERENCES jobs(id) ON UPDATE CASCADE,
    path TEXT NOT NULL UNIQUE,
    title TEXT NOT NULL,
    modified TEXT NOT NULL,
    revision TEXT NOT NULL DEFAULT ''
);
CREATE TABLE folders (
    id TEXT PRIMARY KEY,
    job_id TEXT NOT NULL REFERENCES jobs(id) ON UPDATE CASCADE,
    path TEXT NOT NULL UNIQUE,
    manifest_consent INTEGER NOT NULL DEFAULT 0,
    created TEXT NOT NULL,
    updated TEXT NOT NULL
);
CREATE INDEX jobs_client ON jobs(client_id);
CREATE INDEX projects_job ON projects(job_id);
CREATE INDEX folders_job ON folders(job_id);
"""

_INDEX_SCHEMA = """
CREATE TABLE project_index (
    path TEXT PRIMARY KEY,
    payload TEXT NOT NULL
);
"""

_TASK_SCHEMA = """
CREATE TABLE tasks (
    id TEXT PRIMARY KEY,
    text TEXT NOT NULL,
    due TEXT NOT NULL DEFAULT '',
    done INTEGER NOT NULL DEFAULT 0,
    job_id TEXT REFERENCES jobs(id),
    project_id TEXT REFERENCES projects(id),
    created TEXT NOT NULL,
    updated TEXT NOT NULL
);
CREATE INDEX tasks_job ON tasks(job_id);
"""


class RegistryError(ValueError):
    """A registry write or schema cannot be accepted."""


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="microseconds")


def _path(path) -> str:
    return str(Path(path).expanduser().absolute())


def shared_path() -> Path:
    if os.environ.get("FLATPAK_ID"):
        base = Path.home() / ".local/share"
    elif os.name == "nt" and not os.environ.get("XDG_DATA_HOME"):
        base = Path(os.environ.get("LOCALAPPDATA") or Path.home() / "AppData/Local")
    else:
        base = Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local/share")
    return base / "DanielGrasso" / "commesse.sqlite3"


def _retry(connection, sql):
    for attempt in range(6):
        try:
            return connection.execute(sql)
        except sqlite3.OperationalError as error:
            if getattr(error, "sqlite_errorcode", None) not in (sqlite3.SQLITE_BUSY, sqlite3.SQLITE_LOCKED):
                raise
            if attempt == 5:
                raise RegistryError("Registry busy. Try again.") from error
            time.sleep(0.01 * (attempt + 1))


_QUEUE = """
CREATE TABLE imports (source TEXT PRIMARY KEY, backup TEXT NOT NULL);
CREATE TABLE pending (path TEXT PRIMARY KEY, folder_id TEXT, job_id TEXT, token TEXT);
"""


class Registry:
    @classmethod
    def open_shared(cls, legacy_prefix="", previous=None):
        """Keep the shared database usable if a legacy record conflicts with a local edit."""
        db = cls(shared_path(), background=True, legacy_prefix=legacy_prefix)
        if previous is not None:
            try:
                db.migrate_from(previous)
            except (OSError, sqlite3.Error, RegistryError) as error:
                db.migration_error = str(error)
        return db

    def __init__(self, path: Path, *, background=False, legacy_prefix="", worker=False):
        self.legacy_prefix = legacy_prefix
        self.background = background
        self._worker = None
        self._again = threading.Event()
        self._guard = threading.Lock()
        self.warning = self.migration_error = ""
        self.path = Path(path)
        self.manifest_errors: dict[str, tuple[str, str]] = {}
        self.backup_path = self.path.with_name(self.path.name + ".bak")
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.connection = sqlite3.connect(self.path, isolation_level=None, timeout=2 if worker else 0.15)
        self.connection.row_factory = sqlite3.Row
        if worker:
            return
        try:
            self.connection.execute("PRAGMA foreign_keys = ON")
            _retry(self.connection, "PRAGMA journal_mode = WAL")
            self.connection.execute("PRAGMA synchronous = FULL")
            _retry(self.connection, "BEGIN IMMEDIATE")
            self._migrate()
            self.connection.commit()
            self.backup()
            if self.background:
                self.flush()
        except BaseException:
            self.close()
            raise

    def close(self) -> None:
        if self.connection is not None:
            self.connection.close()
            self.connection = None

    def _migrate(self) -> None:
        version = self.connection.execute("PRAGMA user_version").fetchone()[0]
        if version > SCHEMA_VERSION:
            raise RegistryError(f"registry schema {version} is newer than {SCHEMA_VERSION}")
        if version == 0:
            tables = self.connection.execute("SELECT count(*) FROM sqlite_master WHERE type = 'table'").fetchone()[0]
            if tables:
                raise RegistryError("an unversioned registry is not empty; no safe migration is known")
        migrations = {0: _SCHEMA, 1: _INDEX_SCHEMA, 2: _TASK_SCHEMA, 3: _QUEUE}
        while version < SCHEMA_VERSION:
            script = migrations.get(version)
            if script is None:
                raise RegistryError(f"no migration from registry schema {version}")
            for statement in script.split(";"):
                if statement.strip():
                    self.connection.execute(statement)
            version += 1
            self.connection.execute(f"PRAGMA user_version = {version}")

    @contextmanager
    def _write(self):
        db = self.connection
        _retry(db, "BEGIN IMMEDIATE")
        try:
            before = self._manifest_states()
            yield db
            after = self._manifest_states()
            for folder in before.keys() | after.keys():
                if before.get(folder) != after.get(folder):
                    fid, jid = (after.get(folder) or before[folder])[:2]
                    db.execute("INSERT OR REPLACE INTO pending VALUES (?, ?, ?, ?)",
                               (folder, fid, jid, uuid.uuid4().hex))
            db.commit()
        except BaseException:
            db.rollback()
            raise
        self.warning = ""
        try:
            self.backup()
        except (sqlite3.Error, OSError) as error:
            self.warning = str(error)
        self.flush()

    def migrate_from(self, source: Path):
        """Keep the original, freeze a consistent copy and import all tables atomically once."""
        source = Path(source).absolute()
        if source == self.path.absolute() or not source.is_file():
            return
        key = str(source)
        if self.connection.execute("SELECT 1 FROM imports WHERE source=?", (key,)).fetchone():
            return
        saved = self.path.with_name(f"before-{uuid.uuid4().hex}.sqlite3")
        with closing(sqlite3.connect(source.as_uri() + "?mode=ro", uri=True)) as old:
            version = old.execute("PRAGMA user_version").fetchone()[0]
            if not 1 <= version <= SCHEMA_VERSION:
                raise RegistryError("Unsupported registry version")
            with closing(sqlite3.connect(saved)) as copy:
                old.backup(copy)
                if copy.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
                    raise RegistryError("Invalid registry backup")
        self.connection.execute("ATTACH DATABASE ? AS prior", (str(saved),))
        try:
            with self._write() as db:
                if db.execute("INSERT OR IGNORE INTO imports VALUES (?, ?)", (key, str(saved))).rowcount:
                    tables = ["clients", "jobs", "projects", "folders"]
                    if version >= 2:
                        tables.append("project_index")
                    if version >= 3:
                        tables.append("tasks")
                    for table in tables:
                        db.execute(f"INSERT INTO main.{table} SELECT * FROM prior.{table}")
        except sqlite3.IntegrityError as error:
            raise RegistryError(f"Registry conflict. Original preserved: {error}") from error
        finally:
            self.connection.execute("DETACH DATABASE prior")

    def _check(self, table, key, expected):
        row = self.connection.execute(f"SELECT updated FROM {table} WHERE id=?", (key,)).fetchone()
        if not row or (expected and row[0] != expected):
            raise RegistryError("Record changed. Reload before editing.")

    def delete_job(self, job_id, expected=None):
        with self._write() as db:
            self._check("jobs", job_id, expected)
            try:
                db.execute("DELETE FROM jobs WHERE id=?", (job_id,))
            except sqlite3.IntegrityError as error:
                raise RegistryError("Unlink folders, projects and tasks first.") from error

    def unlink_folder(self, fid):
        with self._write() as db:
            db.execute("DELETE FROM folders WHERE id=?", (fid,))

    def relocate(self, fid, directory):
        with self._write() as db:
            row = db.execute("SELECT * FROM folders WHERE id=?", (fid,)).fetchone()
            if not row:
                raise RegistryError("Folder not found")
            old = Path(row["path"])
            db.execute("UPDATE folders SET path=?, updated=? WHERE id=?", (_path(directory), _now(), fid))
            for project in self.list_projects(row["job_id"]):
                path = Path(project["path"])
                if path.is_relative_to(old):
                    target = _path(Path(directory) / path.relative_to(old))
                    db.execute("UPDATE projects SET path=? WHERE id=?", (target, project["id"]))

    def backup(self, destination: Path | None = None) -> Path:
        """A consistent SQLite backup, written whole or not at all."""
        target = Path(destination) if destination is not None else self.backup_path
        target.parent.mkdir(parents=True, exist_ok=True)
        fd, temporary = tempfile.mkstemp(prefix=f".{target.name}.", suffix=".tmp", dir=target.parent)
        os.close(fd)
        try:
            with closing(sqlite3.connect(temporary)) as backup:
                self.connection.backup(backup)
                backup.commit()
            with open(temporary, "r+b") as file:
                os.fsync(file.fileno())
            os.replace(temporary, target)
        except BaseException:
            Path(temporary).unlink(missing_ok=True)
            raise
        return target

    @staticmethod
    def _client_row(row) -> dict:
        out = dict(row)
        out["contacts"] = json.loads(out["contacts"])
        out["archived"] = bool(out["archived"])
        return out

    @staticmethod
    def _job_row(row) -> dict:
        return {**dict(row), "reserved": bool(row["reserved"])}

    @staticmethod
    def _folder_row(row) -> dict:
        return {**dict(row), "manifest_consent": bool(row["manifest_consent"])}

    def create_client(self, name: str, kind: str = "other", contacts: dict | None = None,
                      notes: str = "", client_id: str | None = None) -> dict:
        name = name.strip()
        if not name:
            raise RegistryError("a client needs a name")
        now, cid = _now(), client_id or uuid.uuid4().hex
        try:
            with self._write() as connection:
                connection.execute(
                    "INSERT INTO clients(id, name, kind, contacts, notes, created, updated) VALUES (?, ?, ?, ?, ?, ?, ?)",
                    (cid, name, kind, json.dumps(contacts or {}, ensure_ascii=False), notes, now, now))
        except sqlite3.IntegrityError as error:
            raise RegistryError(str(error)) from error
        return self.client(cid)

    def client(self, client_id: str) -> dict | None:
        row = self.connection.execute("SELECT * FROM clients WHERE id = ?", (client_id,)).fetchone()
        return self._client_row(row) if row is not None else None

    def list_clients(self, search: str = "", include_archived: bool = False) -> list[dict]:
        rows = self.connection.execute("SELECT * FROM clients ORDER BY name COLLATE NOCASE, id").fetchall()
        words = search.casefold().split()
        return [self._client_row(row) for row in rows
                if (include_archived or not row["archived"])
                and all(word in f"{row['name']} {row['notes']}".casefold() for word in words)]

    def update_client(self, client_id: str, **changes) -> dict:
        allowed = {"name", "kind", "notes", "archived"}
        fields = {key: value for key, value in changes.items() if key in allowed}
        if "name" in fields and not str(fields["name"]).strip():
            raise RegistryError("a client needs a name")
        if "contacts" in changes:
            fields["contacts"] = json.dumps(changes["contacts"], ensure_ascii=False)
        if not fields:
            return self.client(client_id)
        fields["updated"] = _now()
        assignments = ", ".join(f"{key} = ?" for key in fields)
        with self._write() as connection:
            self._check("clients", client_id, changes.get("expected"))
            cursor = connection.execute(f"UPDATE clients SET {assignments} WHERE id = ?", (*fields.values(), client_id))
        if cursor.rowcount == 0:
            raise RegistryError("client not found")
        return self.client(client_id)

    def archive_client(self, client_id: str) -> dict:
        return self.update_client(client_id, archived=True)

    def delete_client(self, client_id: str, expected=None) -> None:
        with self._write() as connection:
            self._check("clients", client_id, expected)
            if connection.execute("SELECT 1 FROM jobs WHERE client_id = ?", (client_id,)).fetchone():
                raise RegistryError("a client with jobs is archived, not deleted")
            connection.execute("DELETE FROM clients WHERE id = ?", (client_id,))

    def create_job(self, code: str, name: str, client_id: str, status: str = "waiting",
                   phase: str = "preliminary", reserved: bool = False, due: str = "",
                   job_id: str | None = None) -> dict:
        code, name = code.strip(), name.strip()
        if not re.fullmatch(r"\d{5}", code):
            raise RegistryError("a job code is five digits")
        if not name:
            raise RegistryError("a job needs a name")
        if status not in STATUSES or phase not in PHASES:
            raise RegistryError("unknown job status or phase")
        now, jid = _now(), job_id or uuid.uuid4().hex
        try:
            with self._write() as connection:
                connection.execute(
                    "INSERT INTO jobs(id, code, name, client_id, status, phase, reserved, due, created, updated) "
                    "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                    (jid, code, name, client_id, status, phase, int(reserved), due, now, now))
        except sqlite3.IntegrityError as error:
            raise RegistryError(str(error)) from error
        return self.job(jid)

    def job(self, job_id: str) -> dict | None:
        row = self.connection.execute("SELECT * FROM jobs WHERE id = ?", (job_id,)).fetchone()
        return self._job_row(row) if row is not None else None

    def list_jobs(self, search: str = "", client_id: str = "", include_archived: bool = False) -> list[dict]:
        rows = self.connection.execute(
            "SELECT jobs.*, clients.name AS client_name FROM jobs JOIN clients ON clients.id = jobs.client_id "
            "ORDER BY jobs.code, jobs.id").fetchall()
        words = search.casefold().split()
        return [self._job_row(row) for row in rows
                if (include_archived or row["status"] != "archived") and (not client_id or row["client_id"] == client_id)
                and all(word in f"{row['code']} {row['name']} {row['client_name']}".casefold() for word in words)]

    def update_job(self, job_id: str, **changes) -> dict:
        allowed = {"code", "name", "client_id", "status", "phase", "reserved", "due"}
        fields = {key: value for key, value in changes.items() if key in allowed}
        if "code" in fields and not re.fullmatch(r"\d{5}", str(fields["code"])):
            raise RegistryError("a job code is five digits")
        if "name" in fields and not str(fields["name"]).strip():
            raise RegistryError("a job needs a name")
        if fields.get("status") is not None and fields["status"] not in STATUSES:
            raise RegistryError("unknown job status")
        if fields.get("phase") is not None and fields["phase"] not in PHASES:
            raise RegistryError("unknown job phase")
        if not fields:
            return self.job(job_id)
        fields["updated"] = _now()
        assignments = ", ".join(f"{key} = ?" for key in fields)
        try:
            with self._write() as connection:
                self._check("jobs", job_id, changes.get("expected"))
                cursor = connection.execute(f"UPDATE jobs SET {assignments} WHERE id = ?", (*fields.values(), job_id))
                if fields.get("reserved"):
                    connection.execute("UPDATE folders SET manifest_consent = 0 WHERE job_id = ?", (job_id,))
        except sqlite3.IntegrityError as error:
            raise RegistryError(str(error)) from error
        if cursor.rowcount == 0:
            raise RegistryError("job not found")
        return self.job(job_id)

    def link_project(self, job_id: str, path: Path, title: str, project_id: str | None = None,
                     revision: str = "") -> dict:
        pid, now = project_id or uuid.uuid4().hex, _now()
        try:
            with self._write() as connection:
                connection.execute(
                    "INSERT INTO projects(id, job_id, path, title, modified, revision) VALUES (?, ?, ?, ?, ?, ?) "
                    "ON CONFLICT(id) DO UPDATE SET job_id = excluded.job_id, path = excluded.path, "
                    "title = excluded.title, modified = excluded.modified, revision = excluded.revision",
                    (pid, job_id, _path(path), title, now, revision))
        except sqlite3.IntegrityError as error:
            raise RegistryError(str(error)) from error
        return dict(self.connection.execute("SELECT * FROM projects WHERE id = ?", (pid,)).fetchone())

    def list_projects(self, job_id: str = "") -> list[dict]:
        query = "SELECT * FROM projects" + (" WHERE job_id = ?" if job_id else "")
        rows = self.connection.execute(query + " ORDER BY modified DESC, title COLLATE NOCASE, id",
                                       (job_id,) if job_id else ())
        return [dict(row) for row in rows]

    def project_at(self, path: Path) -> dict | None:
        row = self.connection.execute("SELECT * FROM projects WHERE path = ?", (_path(path),)).fetchone()
        return dict(row) if row is not None else None

    def unlink_project(self, project_id: str) -> None:
        with self._write() as connection:
            connection.execute("DELETE FROM projects WHERE id = ?", (project_id,))

    def replace_index(self, rows: list[dict]) -> None:
        """Replace the derived index atomically; the project files remain the source of its contents."""
        with self._write() as connection:
            connection.execute("DELETE FROM project_index")
            connection.executemany(
                "INSERT INTO project_index(path, payload) VALUES (?, ?)",
                [(row["path"], json.dumps(row, ensure_ascii=False, sort_keys=True)) for row in rows])

    def list_index(self) -> list[dict]:
        rows = self.connection.execute("SELECT payload FROM project_index ORDER BY path").fetchall()
        return [json.loads(row["payload"]) for row in rows]

    @staticmethod
    def _task_row(row) -> dict:
        return {**dict(row), "done": bool(row["done"]), "reserved": bool(row["reserved"])}

    @staticmethod
    def _task_query() -> str:
        return "SELECT tasks.*, jobs.code AS job_code, jobs.name AS job_name, " \
               "MAX(COALESCE(jobs.reserved, 0), COALESCE(project_jobs.reserved, 0), " \
               "COALESCE(json_extract(project_index.payload, '$.reserved'), 0)) AS reserved, " \
               "clients.name AS client_name FROM tasks LEFT JOIN jobs ON jobs.id = tasks.job_id " \
               "LEFT JOIN clients ON clients.id = jobs.client_id " \
               "LEFT JOIN projects ON projects.id = tasks.project_id " \
               "LEFT JOIN jobs AS project_jobs ON project_jobs.id = projects.job_id " \
               "LEFT JOIN project_index ON project_index.path = projects.path"

    @staticmethod
    def _valid_task(text: str, due: str) -> tuple[str, str]:
        text = text.strip()
        if not text:
            raise RegistryError("a task needs text")
        if due:
            try:
                date.fromisoformat(due)
            except ValueError:
                raise RegistryError("a task due date must be ISO YYYY-MM-DD") from None
        return text, due

    def create_task(self, text: str, due: str = "", job_id: str = "", project_id: str = "") -> dict:
        text, due = self._valid_task(text, due)
        if job_id and self.job(job_id) is None:
            raise RegistryError("job not found")
        if project_id:
            project = self.connection.execute("SELECT job_id FROM projects WHERE id = ?", (project_id,)).fetchone()
            if project is None:
                raise RegistryError("project not found")
            if job_id and project["job_id"] != job_id:
                raise RegistryError("the task job and project do not match")
        tid, now = uuid.uuid4().hex, _now()
        with self._write() as connection:
            connection.execute(
                "INSERT INTO tasks(id, text, due, done, job_id, project_id, created, updated) "
                "VALUES (?, ?, ?, 0, ?, ?, ?, ?)",
                (tid, text, due, job_id or None, project_id or None, now, now))
        return self.task(tid)

    def task(self, task_id: str) -> dict | None:
        row = self.connection.execute(self._task_query() + " WHERE tasks.id = ?", (task_id,)).fetchone()
        return self._task_row(row) if row is not None else None

    def list_tasks(self, include_done: bool = False, job_id: str = "", due_before: str = "") -> list[dict]:
        rows = self.connection.execute(self._task_query() + " ORDER BY tasks.done, tasks.due, tasks.created").fetchall()
        return [self._task_row(row) for row in rows if (include_done or not row["done"])
                and (not job_id or row["job_id"] == job_id) and (not due_before or
                (row["due"] and row["due"] <= due_before))]

    def update_task(self, task_id: str, done: bool | None = None, text: str | None = None,
                    due: str | None = None) -> dict:
        fields = {}
        if done is not None:
            fields["done"] = int(bool(done))
        if text is not None or due is not None:
            current = self.task(task_id)
            if current is None:
                raise RegistryError("task not found")
            new_text, new_due = self._valid_task(current["text"] if text is None else text,
                                                 current["due"] if due is None else due)
            fields.update({"text": new_text, "due": new_due})
        if not fields:
            current = self.task(task_id)
            if current is None:
                raise RegistryError("task not found")
            return current
        fields["updated"] = _now()
        assignments = ", ".join(f"{key} = ?" for key in fields)
        with self._write() as connection:
            cursor = connection.execute(f"UPDATE tasks SET {assignments} WHERE id = ?", (*fields.values(), task_id))
        if cursor.rowcount == 0:
            raise RegistryError("task not found")
        return self.task(task_id)

    def link_folder(self, job_id: str, path: Path) -> dict:
        fid, now, folder = uuid.uuid4().hex, _now(), _path(path)
        existing = self.connection.execute("SELECT * FROM folders WHERE path = ?", (folder,)).fetchone()
        if existing is not None:
            if existing["job_id"] != job_id:
                raise RegistryError("the folder is already linked to another job")
            return self._folder_row(existing)
        try:
            with self._write() as connection:
                connection.execute("INSERT INTO folders(id, job_id, path, created, updated) VALUES (?, ?, ?, ?, ?)",
                                   (fid, job_id, folder, now, now))
        except sqlite3.IntegrityError as error:
            raise RegistryError(str(error)) from error
        return self._folder_row(self.connection.execute("SELECT * FROM folders WHERE id = ?", (fid,)).fetchone())

    def list_folders(self, job_id: str = "") -> list[dict]:
        rows = self.connection.execute("SELECT * FROM folders ORDER BY path").fetchall()
        return [self._folder_row(row) for row in rows if not job_id or row["job_id"] == job_id]

    def set_manifest_consent(self, folder_id: str, allowed: bool) -> dict:
        with self._write() as connection:
            row = connection.execute(
                "SELECT jobs.reserved FROM folders JOIN jobs ON jobs.id = folders.job_id WHERE folders.id = ?",
                (folder_id,)).fetchone()
            if row is None:
                raise RegistryError("folder not found")
            if allowed and row["reserved"]:
                raise RegistryError("a reserved job never writes a folder manifest")
            connection.execute("UPDATE folders SET manifest_consent = ?, updated = ? WHERE id = ?",
                               (int(allowed), _now(), folder_id))
            return self._folder_row(connection.execute("SELECT * FROM folders WHERE id = ?", (folder_id,)).fetchone())

    def _manifest_states(self):
        rows = self.connection.execute(
            "SELECT f.path, f.id, j.id, j.code, j.name, j.phase, c.name FROM folders f "
            "JOIN jobs j ON j.id=f.job_id JOIN clients c ON c.id=j.client_id "
            "WHERE f.manifest_consent AND NOT j.reserved").fetchall()
        projects = {}
        for row in rows:
            if row[2] not in projects:
                projects[row[2]] = self.list_projects(row[2])
        return {r[0]: (*r[1:], projects[r[2]]) for r in rows}

    def flush(self):
        if not self.connection.execute("SELECT 1 FROM pending LIMIT 1").fetchone():
            return
        if not self.background:
            self._drain()
            return
        with self._guard:
            self._again.set()
            if self._worker is None:
                self._worker = threading.Thread(target=self._run, daemon=True)
                self._worker.start()

    def _run(self):
        while True:
            self._again.clear()
            try:
                with closing(Registry(self.path, worker=True, legacy_prefix=self.legacy_prefix)) as worker:
                    worker.manifest_errors = self.manifest_errors
                    worker._drain()
            except (OSError, sqlite3.Error, RegistryError) as error:
                self.warning = str(error)
            with self._guard:
                if not self._again.is_set():
                    self._worker = None
                    return

    def _drain(self):
        # Serialize disk publication across apps without holding the registry write lock.
        with closing(sqlite3.connect(str(self.path) + ".publisher", timeout=10)) as lock:
            lock.execute("BEGIN IMMEDIATE")
            self._publish()

    def _publish(self):
        db = self.connection
        for path, fid, jid, token in db.execute("SELECT * FROM pending").fetchall():
            try:
                active = db.execute(
                    "SELECT f.id FROM folders f JOIN jobs j ON f.job_id=j.id "
                    "WHERE f.path=? AND f.manifest_consent AND NOT j.reserved", (path,)).fetchone()
                if active:
                    self.write_manifest(active[0])
                elif Path(path).is_dir():
                    self.remove_manifest(fid, path, jid)
                elif not db.execute("SELECT 1 FROM folders WHERE id=? AND path<>?", (fid, path)).fetchone():
                    # Offline is not proof of removal. A deliberate relocation supersedes the missing old path.
                    raise OSError("Folder unavailable")
                db.execute("DELETE FROM pending WHERE token=?", (token,))
            except (OSError, RegistryError) as error:
                self.manifest_errors[fid] = (path, str(error))
            else:
                self.manifest_errors.pop(fid, None)

    def request_manifest(self, directory, job_id):
        """Queue only a previously authorized folder for conversion."""
        with self._write() as db:
            db.execute("INSERT OR REPLACE INTO pending SELECT path, id, job_id, ? FROM folders "
                       "WHERE path=? AND job_id=? AND manifest_consent", (uuid.uuid4().hex, _path(directory), job_id))

    def manifest_at(self, directory):
        return folder_manifest(directory, self.legacy_prefix)

    def write_manifest(self, folder_id: str) -> Path:
        row = self.connection.execute(
            "SELECT folders.path, folders.manifest_consent, jobs.* FROM folders "
            "JOIN jobs ON jobs.id = folders.job_id WHERE folders.id = ?", (folder_id,)).fetchone()
        if row is None:
            raise RegistryError("folder not found")
        if row["reserved"]:
            raise RegistryError("a reserved job never writes a folder manifest")
        if not row["manifest_consent"]:
            raise RegistryError("the folder has not consented to a job manifest")
        target = Path(row["path"]) / MANIFEST_NAME
        job = {key: row[key] for key in ("id", "code", "name", "phase")}
        data = {"format": "job-manifest", "version": EXCHANGE_VERSION,
                "job": job, "projects": self.list_projects(job["id"])}
        if not target.parent.is_dir():
            raise OSError("Folder unavailable")
        existing = self.manifest_at(target.parent)
        if existing and existing["job"]["id"] != job["id"]:
            raise RegistryError("Folder belongs to another job")
        client = self.client(row["client_id"])
        if client is None:
            raise RegistryError("Record changed. Reload before editing.")
        data["client"] = client["name"]
        if data != existing or not target.exists():
            atomic.write_json(target, data, keep_backup=False)
        return target

    def remove_manifest(self, folder_id: str, folder: str | Path | None = None, job_id=None) -> None:
        if folder is None:
            row = self.connection.execute("SELECT path FROM folders WHERE id = ?", (folder_id,)).fetchone()
            if row is None:
                return
            folder = row["path"]
        target = Path(folder) / MANIFEST_NAME
        names = [target]
        if self.legacy_prefix:
            names.append(target.with_name("." + self.legacy_prefix + "-commessa.json"))
        for name in names:
            for file in (name, name.with_name(name.name + ".bak")):
                try:
                    file.stat()
                except FileNotFoundError:
                    continue
                data = read_exchange(file, manifest=True, legacy_prefix=self.legacy_prefix)
                if job_id and data["job"]["id"] != job_id:
                    raise RegistryError("Folder belongs to another job")
                file.unlink()

    def export_data(self) -> dict:
        jobs = [{key: value for key, value in row.items() if key != "client_name"}
                for row in self.list_jobs(include_archived=True)]
        folders = [{**row, "manifest_consent": False} for row in self.list_folders()]
        tasks = [{key: row[key] for key in ("id", "text", "due", "done", "job_id", "project_id", "created", "updated")}
                 for row in self.list_tasks(include_done=True)]
        return {"format": "client-registry", "version": EXCHANGE_VERSION,
                "clients": self.list_clients(include_archived=True), "jobs": jobs,
                "projects": self.list_projects(), "folders": folders, "tasks": tasks}

    def export(self, path: Path) -> Path:
        target = Path(path)
        atomic.write_json(target, self.export_data())
        return target

    def preview_import(self, data: dict) -> dict:
        _validate_exchange(data)
        current = self.export_data()
        preview = {"new": 0, "updated": 0, "unchanged": 0, "conflicts": []}
        for kind in ("clients", "jobs", "projects", "folders", "tasks"):
            existing = {row["id"]: row for row in current[kind]}
            seen = set()
            for row in data.get(kind, []):
                record_id = row.get("id", "") if isinstance(row, dict) else ""
                if not isinstance(record_id, str) or not record_id:
                    raise RegistryError(f"an imported {kind} record has no stable id")
                if record_id in seen:
                    preview["conflicts"].append(f"duplicate imported id: {record_id}")
                seen.add(record_id)
                if record_id not in existing:
                    preview["new"] += 1
                elif existing[record_id] == row:
                    preview["unchanged"] += 1
                else:
                    preview["updated"] += 1
        for kind, key in (("jobs", "code"), ("projects", "path"), ("folders", "path")):
            existing = {row[key]: row["id"] for row in current[kind]}
            imported = {}
            for row in data[kind]:
                value, record_id = row.get(key), row["id"]
                if value in imported and imported[value] != record_id:
                    preview["conflicts"].append(f"duplicate imported {kind} {key}: {value}")
                imported[value] = record_id
                if value in existing and existing[value] != record_id:
                    preview["conflicts"].append(f"conflicting {kind} {key}: {value}")
        return preview

    def import_data(self, data: dict) -> dict:
        preview = self.preview_import(data)
        if preview["conflicts"]:
            raise RegistryError("the registry import has conflicts; nothing was imported")
        now = _now()
        try:
            with self._write() as connection:
                for row in data["clients"]:
                    name = str(row.get("name", "")).strip()
                    contacts = row.get("contacts", {})
                    if not name or not isinstance(contacts, dict):
                        raise RegistryError("an imported client is not valid")
                    connection.execute(
                        "INSERT INTO clients(id, name, kind, contacts, notes, archived, created, updated) "
                        "VALUES (?, ?, ?, ?, ?, ?, ?, ?) ON CONFLICT(id) DO UPDATE SET name = excluded.name, "
                        "kind = excluded.kind, contacts = excluded.contacts, notes = excluded.notes, "
                        "archived = excluded.archived, created = excluded.created, updated = excluded.updated",
                        (row["id"], name, row.get("kind", "other"), json.dumps(contacts, ensure_ascii=False),
                         row.get("notes", ""), int(bool(row.get("archived", False))),
                         row.get("created", now), row.get("updated", now)))
                for row in data["jobs"]:
                    code, name = str(row.get("code", "")).strip(), str(row.get("name", "")).strip()
                    status, phase = row.get("status"), row.get("phase")
                    if not re.fullmatch(r"\d{5}", code) or not name or status not in STATUSES or phase not in PHASES:
                        raise RegistryError("an imported job is not valid")
                    connection.execute(
                        "INSERT INTO jobs(id, code, name, client_id, status, phase, reserved, due, created, updated) "
                        "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?) ON CONFLICT(id) DO UPDATE SET code = excluded.code, "
                        "name = excluded.name, client_id = excluded.client_id, status = excluded.status, "
                        "phase = excluded.phase, reserved = excluded.reserved, due = excluded.due, "
                        "created = excluded.created, updated = excluded.updated",
                        (row["id"], code, name, row["client_id"], status, phase,
                         int(bool(row.get("reserved", False))), row.get("due", ""),
                         row.get("created", now), row.get("updated", now)))
                for row in data["projects"]:
                    connection.execute(
                        "INSERT INTO projects(id, job_id, path, title, modified, revision) VALUES (?, ?, ?, ?, ?, ?) "
                        "ON CONFLICT(id) DO UPDATE SET job_id = excluded.job_id, path = excluded.path, "
                        "title = excluded.title, modified = excluded.modified, revision = excluded.revision",
                        (row["id"], row["job_id"], _path(row["path"]), row.get("title", ""),
                         row.get("modified", now), row.get("revision", "")))
                for row in data["folders"]:
                    reserved = connection.execute("SELECT reserved FROM jobs WHERE id = ?", (row["job_id"],)).fetchone()
                    local = connection.execute("SELECT job_id, path, manifest_consent FROM folders WHERE id = ?",
                                               (row["id"],)).fetchone()
                    same_folder = bool(local and local["job_id"] == row["job_id"]
                                       and local["path"] == _path(row["path"]))
                    consent = bool(local and local["manifest_consent"] and same_folder) and not bool(reserved["reserved"])
                    connection.execute(
                        "INSERT INTO folders(id, job_id, path, manifest_consent, created, updated) "
                        "VALUES (?, ?, ?, ?, ?, ?) ON CONFLICT(id) DO UPDATE SET job_id = excluded.job_id, "
                        "path = excluded.path, manifest_consent = excluded.manifest_consent, "
                        "created = excluded.created, updated = excluded.updated",
                        (row["id"], row["job_id"], _path(row["path"]), int(consent),
                         row.get("created", now), row.get("updated", now)))
                for row in data.get("tasks", []):
                    job_id, project_id = row.get("job_id") or None, row.get("project_id") or None
                    if job_id and project_id:
                        project = connection.execute("SELECT job_id FROM projects WHERE id = ?",
                                                     (project_id,)).fetchone()
                        if project is not None and project["job_id"] != job_id:
                            raise RegistryError("the task job and project do not match")
                    connection.execute(
                        "INSERT INTO tasks(id, text, due, done, job_id, project_id, created, updated) "
                        "VALUES (?, ?, ?, ?, ?, ?, ?, ?) ON CONFLICT(id) DO UPDATE SET text = excluded.text, "
                        "due = excluded.due, done = excluded.done, job_id = excluded.job_id, "
                        "project_id = excluded.project_id, created = excluded.created, updated = excluded.updated",
                        (row["id"], row["text"].strip(), row.get("due", ""), int(row.get("done", False)),
                         job_id, project_id, row.get("created", now), row.get("updated", now)))
        except (KeyError, TypeError, sqlite3.Error) as error:
            raise RegistryError(f"the registry import is not valid: {error}") from error
        return preview


def _validate_records(data: dict) -> None:
    strings = {
        "clients": ("id", "name", "kind", "notes", "created", "updated"),
        "jobs": ("id", "code", "name", "client_id", "status", "phase", "due", "created", "updated"),
        "projects": ("id", "job_id", "path", "title", "modified", "revision"),
        "folders": ("id", "job_id", "path", "created", "updated"),
        "tasks": ("id", "text", "due", "created", "updated"),
    }
    required = {"clients": ("id", "name"), "jobs": ("id", "code", "name", "client_id", "status", "phase"),
                "projects": ("id", "job_id", "path", "title"), "folders": ("id", "job_id", "path"),
                "tasks": ("id", "text")}
    booleans = {"clients": ("archived",), "jobs": ("reserved",), "folders": ("manifest_consent",), "tasks": ("done",)}
    for kind in ("clients", "jobs", "projects", "folders", "tasks"):
        for row in data.get(kind, []):
            if not isinstance(row, dict) or any(field not in row for field in required[kind]):
                raise RegistryError(f"an imported {kind} record is not valid")
            for field in strings[kind]:
                if field in row and type(row[field]) is not str:
                    raise RegistryError(f"an imported {kind} {field} is not text")
            for field in booleans.get(kind, ()):
                if field in row and type(row[field]) is not bool:
                    raise RegistryError(f"an imported {kind} {field} is not a boolean")
            if not row["id"] or any(field in row and row[field] is None for field in strings[kind]):
                raise RegistryError(f"an imported {kind} record is not valid")
            if kind == "clients" and (not row["name"].strip() or
                                      ("contacts" in row and not isinstance(row["contacts"], dict))):
                raise RegistryError("an imported client is not valid")
            if kind == "jobs" and (not re.fullmatch(r"\d{5}", row["code"]) or not row["name"].strip()
                                   or row["status"] not in STATUSES or row["phase"] not in PHASES):
                raise RegistryError("an imported job is not valid")
            if kind == "tasks":
                Registry._valid_task(row["text"], row.get("due", ""))
                if any(row.get(key) is not None and type(row[key]) is not str for key in ("job_id", "project_id")):
                    raise RegistryError("an imported task link is not text")


def _validate_exchange(data: dict, manifest: bool = False) -> None:
    expected = "job-manifest" if manifest else "client-registry"
    if not isinstance(data, dict) or data.get("format") != expected:
        raise RegistryError("the file is not a registry exchange")
    if data.get("version") != EXCHANGE_VERSION:
        raise RegistryError("the registry exchange version is not supported")
    if manifest:
        if not isinstance(data.get("job"), dict) or not isinstance(data.get("projects"), list):
            raise RegistryError("the job manifest is not valid")
        return
    if any(not isinstance(data.get(kind), list) for kind in ("clients", "jobs", "projects", "folders")):
        raise RegistryError("the registry exchange is not valid")
    if "tasks" in data and not isinstance(data["tasks"], list):
        raise RegistryError("the registry tasks exchange is not valid")
    _validate_records(data)


def read_exchange(path: Path, manifest: bool = False, legacy_prefix="") -> dict:
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise RegistryError(f"the exchange file could not be read: {error}") from error
    if legacy_prefix and isinstance(data, dict):
        suffix = "job-manifest" if manifest else "registry"
        if data.get("format") == legacy_prefix + "-" + suffix:
            data["format"] = "job-manifest" if manifest else "client-registry"
    _validate_exchange(data, manifest=manifest)
    if manifest:
        job = data["job"]
        if (not all(isinstance(job.get(k), str) and job[k].strip() for k in ("id", "code", "name"))
                or not re.fullmatch(r"[0-9]{5}", job["code"]) or not isinstance(data.get("client", ""), str)):
            raise RegistryError("Invalid job manifest")
    return data


def folder_manifest(directory, legacy_prefix=""):
    target = Path(directory) / MANIFEST_NAME
    names = [target]
    if legacy_prefix:
        names.append(target.with_name("." + legacy_prefix + "-commessa.json"))
    for name in names:
        try:
            name.stat()
        except FileNotFoundError:
            continue
        return read_exchange(name, manifest=True, legacy_prefix=legacy_prefix if name != target else "")
    return None
