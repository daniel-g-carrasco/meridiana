"""The designer's PDF files attached after the report's last chapter, read: their pages and why one is left out (R731
action 12: a job in a thread of the window's center, the disk's time; before, a QRunnable of the window with no row).
pypdf only, as the layers want: a file encrypted against changes with AES, which pypdf opens only with the
cryptography package, comes back with NEEDS_QT pages, and the window's side counts them with Qt's PDF module
(gui/paper/report.py `_read`)."""
from __future__ import annotations

from pathlib import Path

from meridiana.app.report import reports
from meridiana.app.work.job import Kind
from meridiana.i18n import N_, _

NEEDS_QT = -1                    # pages: only Qt's PDF module (PDFium) reads the file; its pages go in drawn
KIND = Kind(name="report_attachments", title=N_("Attachments"), run="meridiana.app.report.attachment_read:run",
            where="thread", on_change="finish", topics=(), settle=0.0)

_READ: dict = {}                 # (path, size, time) -> (pages, protected, problem): a file read once


def read(path: str) -> tuple[int, bool, str]:
    """The pages of a PDF file, whether only Qt's PDF module reads it (NEEDS_QT pages), and the problem that keeps
    it out ("" when it goes in)."""
    p = Path(path)
    try:
        st = p.stat()
    except OSError:
        return 0, False, _("not found: {path}").format(path=path)
    key = (path, st.st_size, st.st_mtime_ns)
    if key in _READ:
        return _READ[key]
    try:
        from pypdf import PdfReader
        from pypdf.errors import DependencyError, PdfReadError
    except ImportError:
        return 0, False, _("the pypdf library is missing: install the program's requirements")
    import logging
    logging.getLogger("pypdf").setLevel(logging.ERROR)     # what it forgives in a file is not the designer's news
    out: tuple[int, bool, str]
    try:
        reader = PdfReader(path)
        if reader.is_encrypted and not reader.decrypt(""):
            out = (0, False, _("protected by a password"))
        else:
            out = (len(reader.pages), False, "")
    except DependencyError:
        out = (NEEDS_QT, True, "")
    except (PdfReadError, OSError, ValueError, KeyError) as error:
        out = (0, False, _("not a PDF that can be read: {error}").format(error=error))
    if not out[2] and out[0] == 0:
        out = (0, False, _("it has no pages"))
    _READ[key] = out
    return out


def rows(project) -> list[dict]:
    """The project's attachments in their order, each read now: path, title, pages, protected, problem."""
    out = []
    for a in reports.settings(project)["attachments"]:
        pages, protected, problem = read(a["path"])
        out.append(dict(path=a["path"], title=reports.attachment_title(a), pages=pages, protected=protected,
                        problem=problem))
    return out


def request(photo) -> dict:
    return {"photo": photo}


def run(request: dict, ctx):
    from meridiana.app.session import project_from
    return rows(project_from(request["photo"]))
