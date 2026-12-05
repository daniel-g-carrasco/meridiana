"""The year in hand written for the report's job (a part of report.py, which asks for it in `_year_spec`)."""
from __future__ import annotations

import os
import pickle

from PySide6.QtCore import QObject, QRunnable, Signal


class RequestSignals(QObject):
    written = Signal(int, str)


class YearWrite(QRunnable):
    """The year in hand written into its own file off the window's thread, for the reports' job, when the store of
    the years has not got it (a year never computed here, or a full disk); the older files of the folder taken away."""

    def __init__(self, serial, path, year, signals):
        super().__init__()
        self.serial, self.path, self.year, self.signals = serial, path, year, signals

    def run(self):
        error = ""
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            for old in self.path.parent.glob("year-*.pickle"):
                try:
                    old.unlink()        # a report reading it keeps its handle on Linux; on Windows it is left
                except OSError:
                    continue
            part = self.path.with_name(f"{self.path.name}.part")
            with part.open("wb") as stream:
                pickle.dump(self.year, stream, protocol=pickle.HIGHEST_PROTOCOL)
            os.replace(part, self.path)
        except Exception as problem:  # said by the page, as a report that could not be made
            error = str(problem) or type(problem).__name__
        self.year = None
        self.signals.written.emit(self.serial, error)
