"""Every job of the one bar says how it ended (Daniel 12/12/2026: «Sì, a tutti i lavori»): the kit's bar ticks a row
that ended well (Shell/WorkBar.qml), and an adopted row ends «done» unless its owner says otherwise (app/work/job.py,
Handle.end). So the owners of adopted rows end them through backend/work.finish with done, failed or cancelled: a
tick after a failure, a cancel or an answer no longer wanted would tell the user a job did its work when it did not."""
import ast
import unittest
from pathlib import Path
from threading import Event
from types import SimpleNamespace

from PySide6.QtCore import QObject, Signal

import _setup
from _fixtures import capannone
from meridiana.app.session import ProjectSession
from meridiana.app.work.center import Center as Jobs

BACKEND = _setup.ROOT / "src" / "meridiana" / "gui" / "backend"


class Center(Jobs):
    """The window's jobs' center, keeping the rows adopted and how their owners ended them."""

    def __init__(self):
        super().__init__()
        self.handles = []

    def adopt(self, title, cancel=None, slot=""):
        self.handles.append(super().adopt(title, cancel=cancel, slot=slot))
        return self.handles[-1]

    def ends(self, title=None):
        """How each row ended: "running", or its state when its owner said it, else "untold"."""
        return ["running" if handle.active else handle.state if getattr(handle, "outcome_told", False) else "untold"
                for handle in self.handles if title in (None, handle.title)]


class Owners(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = _setup.qt_or_skip()

    def setUp(self):
        self.center = Center()
        self.addCleanup(self.center.close)

    def test_every_owner_of_an_adopted_row_says_how_it_ended(self):
        """A module that adopts rows on the window's center ends none without saying how (a bare `.end()`)."""
        owners = []
        for path in sorted(BACKEND.glob("*.py")):
            tree = ast.parse(path.read_text(encoding="utf-8"))
            calls = [node for node in ast.walk(tree) if isinstance(node, ast.Call)
                     and isinstance(node.func, ast.Attribute)]
            if not any(call.func.attr == "adopt" and "center" in ast.unparse(call.func.value) for call in calls):
                continue
            owners.append(path.name)
            bare = [f"{path.name}:{call.lineno} {ast.unparse(call)}" for call in calls if call.func.attr == "end"
                    and not call.args and not call.keywords and ast.unparse(call.func.value) not in ("p", "painter")]
            self.assertEqual(bare, [], "an adopted row ended without saying how: use work.finish(row, state)")
        self.assertGreaterEqual(len(owners), 8, owners)   # the year, the catalog, the dialogs, files, plant, report...

    def test_the_catalog_ticks_only_the_answer_it_takes(self):
        from meridiana.gui.backend.catalog import CatalogBackend
        backend = CatalogBackend(records={"modules": []}, center=self.center)
        self.addCleanup(backend.dispose)
        taken = []
        backend._submit(lambda: 7, taken.append, "Search")
        self.assertTrue(_setup.wait_for(lambda: taken == [7]))
        backend._submit(lambda: 1 / 0, taken.append, "Search")
        self.assertTrue(_setup.wait_for(lambda: self.center.ends("Search")[1:] == ["failed"]))
        # A worker must not pump Qt events while the window cancels its request.
        release = Event()
        self.addCleanup(release.set)
        backend._submit(release.wait, taken.append, "Search")
        backend._submit(lambda: 8, taken.append, "Search")       # the one before is no longer wanted
        release.set()
        self.assertTrue(_setup.wait_for(lambda: taken[-1:] == [8]))
        self.assertEqual(self.center.ends("Search"), ["done", "failed", "cancelled", "done"])

    def test_the_dialogs_tick_only_the_latest_answer(self):
        from meridiana.gui.backend.dialogs import DialogsBackend
        backend = DialogsBackend(ProjectSession(capannone()), center=self.center)
        self.addCleanup(backend.close)
        got = []
        backend._start(lambda: "place", got.append, "Looking for the place")
        self.assertTrue(_setup.wait_for(lambda: got == ["place"]))
        backend._start(lambda: 1 / 0, got.append, "Looking for the place")
        self.assertTrue(_setup.wait_for(lambda: self.center.ends()[1:] == ["failed"]))
        release = Event()
        self.addCleanup(release.set)
        backend._start(release.wait, got.append, "Looking for the place")
        backend.cancel()                                        # Cancel in the bar
        release.set()
        self.assertEqual(self.center.ends(), ["done", "failed", "cancelled"])

    def test_the_settings_services_say_done_failed_and_cancelled(self):
        from meridiana.gui.backend.settings_services import SettingsServices

        class Backend(QObject):
            changed = Signal()

        backend = Backend()
        backend.center = self.center
        backend.cfg = SimpleNamespace(assistant_kokoro_dir="voice", assistant_local_url="")
        services = SettingsServices(backend)
        for result, error in ((True, ""), (None, ""), (None, "no disk")):
            services._row("download", "Downloading")
            services._download_finished(result, error)
        services._row("test", "Trying")
        services.close()                                        # the window goes: what runs is cancelled
        self.assertEqual(self.center.ends(), ["done", "cancelled", "failed", "cancelled"])

    def test_the_report_ticks_the_pages_drawn_not_a_reset(self):
        from meridiana.gui.backend.report import ReportBackend
        backend = ReportBackend(ProjectSession(capannone()), center=self.center)
        self.addCleanup(backend.close)
        for end in (lambda: backend._page_drawn("1"), backend._reset_drawings):
            backend._draw_row, backend._draw_pending = self.center.adopt("Drawing report pages"), {"1"}
            end()
        self.assertEqual(self.center.ends(), ["done", "cancelled"])

    def test_an_export_ticks_only_a_file_written(self):
        from meridiana.gui.backend.files_actions import FileActions
        owner = QObject()       # the File part: its host's shell and jobs' center
        owner.host = SimpleNamespace(shell=SimpleNamespace(show_notice=lambda *_args: None),
                                     bridge=SimpleNamespace(work=SimpleNamespace(center=self.center)))
        self.addCleanup(owner.deleteLater)
        actions = FileActions(owner)
        for result in (Path("model.ifc"), None, OSError("disk full")):
            actions.job = SimpleNamespace(what="all", path=Path("model.ifc"))
            actions._row = actions._adopt("IFC4")
            actions._export_done(result)
        self.assertEqual(self.center.ends(), ["done", "cancelled", "failed"])

    def test_a_string_search_cancelled_is_not_ticked(self):
        from meridiana.gui.backend import plant
        backend = plant.PlantBackend(ProjectSession(capannone()), center=self.center)
        self.addCleanup(backend.close)
        search = plant._Search("sizing_free", None, {}, {})
        search.handle = self.center.adopt("Strings")
        backend._search = search
        backend.cancelSearch()
        self.assertEqual(self.center.ends(), ["cancelled"])


if __name__ == "__main__":
    unittest.main()
