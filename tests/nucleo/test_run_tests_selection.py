"""The table of tools/run_tests.py that chooses the suites from the changed files (--changed): a few rows, and that every
suite it names exists."""
import importlib.util
import re
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import _setup

SPEC = importlib.util.spec_from_file_location("run_tests_tool", _setup.ROOT / "tools" / "run_tests.py")
tool = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(tool)


class QuickWatchdog(unittest.TestCase):
    def test_a_stalled_group_fails_and_the_next_group_runs(self):
        from tools import quick_rif_tests, run_tests

        with tempfile.TemporaryDirectory() as folder:
            following = Path(folder) / "next-group"
            overran = Path(folder) / "finished-late"
            entries = [
                ("stalled", [sys.executable, "-c",
                             "import sys, time; from pathlib import Path; time.sleep(10); Path(sys.argv[1]).touch()",  # wait: keep the child stalled beyond the watchdog deadline
                             str(overran)]),
                ("next", [sys.executable, "-c", "from pathlib import Path; import sys; Path(sys.argv[1]).touch()",
                          str(following)]),
            ]
            with patch.object(sys, "argv", ["quick_rif_tests"]), patch.object(run_tests, "LIMIT", 0.1), \
                    patch.object(quick_rif_tests, "groups", return_value=entries):
                self.assertEqual(quick_rif_tests.main(), 1)
            self.assertTrue(following.is_file())
            self.assertFalse(overran.exists(), "the stalled process ran to completion")


class Selection(unittest.TestCase):
    def setUp(self):
        self.known = tool.suites()

    def chosen(self, *files):
        return set(tool.choose(list(files), self.known)[0])

    def test_core_touches_every_suite(self):
        self.assertEqual(self.chosen("src/meridiana/core/energy/plant.py"), set(self.known))

    def test_the_plan_qml_touches_the_plan_suite_and_the_layer_test_only(self):
        self.assertEqual(self.chosen("src/meridiana/gui/qml/Meridiana/Plan/PlanView.qml"), {"quick/pianta", "nucleo"})

    def test_a_gui_part_we_do_not_know_runs_every_quick_suite(self):
        quick = {n for n in self.known if n.startswith("quick")}
        self.assertEqual(self.chosen("src/meridiana/gui/startup.py"), quick | {"nucleo"})

    def test_a_test_runs_its_own_suite_and_a_document_none(self):
        self.assertEqual(self.chosen("tests/quick/shell/test_parts.py"), {"quick/shell"})
        self.assertEqual(self.chosen("tests/calcoli/test_consumption.py"), {"calcoli"})
        self.assertEqual(self.chosen("docs/progetto.md"), set())

    def test_profile_inputs_and_tests_select_the_profile_suite(self):
        for path in (
            "src/meridiana/gui/backend/charts_schema.py",
            "src/meridiana/gui/backend/properties_schema.py",
            "src/meridiana/gui/backend/profiles/it/charts.py",
            "po/it.po",
            "docs/manuale/en/2-impianto.md",
            "data/fonts/ibm-plex-report/IBMPlexSansCondensed-Light.ttf",
            "tests/formati/file/progetto-v30.meridiana",
            "tests/profili/test_calendar_services.py",
            "tests/profili/riferimenti/it/calendar-it.json.gz",
        ):
            with self.subTest(path=path):
                self.assertIn("profili", self.chosen(path))

    def test_portable_profiles_keep_every_case_except_the_exact_banks(self):
        def test_ids(suite):
            for test in suite:
                if isinstance(test, unittest.TestSuite):
                    yield from test_ids(test)
                else:
                    yield test.id()

        folder = _setup.ROOT / "tests"
        loader = unittest.TestLoader()
        group = list(test_ids(loader.discover(str(folder / "profili"), top_level_dir=str(folder))))
        historical = set(test_ids(loader.loadTestsFromName("profili.test_it_parity")))
        self.assertEqual(len(historical), 22)
        expected = [case for case in group if case not in historical]
        self.assertTrue(expected)
        selected = list(test_ids(loader.loadTestsFromName("profili.contracts")))
        self.assertEqual(loader.errors, [])
        self.maxDiff = None
        self.assertCountEqual(selected, expected)

    def test_workflows_run_profile_tests(self):
        workflows = _setup.ROOT / ".github" / "workflows"
        ci = (workflows / "test.yml").read_text(encoding="utf-8")
        release = (workflows / "release.yml").read_text(encoding="utf-8")
        portable = re.compile(r"^\s+run: python -W default tools/run_tests\.py --names profili\.contracts$", re.M)
        self.assertRegex(ci, portable)
        self.assertRegex(release, portable)
        exact = re.compile(r"^\s+python -W default tools/run_tests\.py --names profili\.test_it_parity --report ", re.M)
        self.assertRegex(ci, exact)

    def test_ci_runs_the_mcp_extra_on_both_platforms(self):
        workflow = (_setup.ROOT / ".github" / "workflows" / "test.yml").read_text(encoding="utf-8")
        job = re.search(r"^  mcp:\n(.*?)(?=^  [\w-]+:|\Z)", workflow, re.M | re.S)
        self.assertIsNotNone(job)
        steps = job.group(1)
        self.assertIn("runs-on: ${{ matrix.os }}", steps)
        self.assertIn("os: [ubuntu-24.04, windows-2025]", steps)
        self.assertIn('run: python -m pip install ".[mcp]"', steps)
        self.assertRegex(steps, r"(?m)^\s+run: python tools/run_mcp_tests\.py ")
        self.assertIn("working-directory: ${{ runner.temp }}", steps)
        self.assertRegex(steps, r'(?m)^\s+run: python -I "[^"]+/tools/check_installed_wheel\.py" "[^"]+/wheel-mcp\.json"$')
        self.assertRegex(steps, r'(?m)^\s+run: python -I "[^"]+/tools/check_installed_wheel\.py" "[^"]+/wheel-desktop\.json" --desktop$')
        self.assertNotIn("continue-on-error", steps)

    def test_ci_propagates_the_timed_runner_status(self):
        ci = (_setup.ROOT / ".github/workflows/test.yml").read_text(encoding="utf-8")
        steps = ci.split("\n  timed:\n", 1)[1]
        self.assertRegex(steps, r"(?m)^\s+run: python -W default tools/quick_rif_tests\.py --timed-ci$")
        self.assertNotIn("continue-on-error", steps)

    def test_timed_coverage_allows_only_the_documented_skip_and_delegation(self):
        case = "quick.fixture.Case.test_timed"
        result = SimpleNamespace(ids={case}, skipped=[])
        self.assertTrue(tool.timed_coverage({case}, result))
        self.assertFalse(tool.timed_coverage({case, "quick.fixture.Case.test_lost"}, result))
        result.skipped = [(SimpleNamespace(id=lambda: case), "unexpected")]
        self.assertFalse(tool.timed_coverage({case}, result))

        edge = "quick.meridio.test_edges_r698.EdgesTest"
        skip = SimpleNamespace(id=lambda: f"setUpClass ({edge})")
        result.ids = set()
        result.skipped = [(skip, "no offscreen RHI on this machine")]
        self.assertTrue(tool.timed_coverage({edge + ".test_timed"}, result))
        self.assertFalse(tool.timed_coverage({case}, result))

        result.skipped = [(SimpleNamespace(id=lambda: tool.DELEGATE_SKIP), "run by Windows, on a screen large enough")]
        delegated = tool.R628 + ".Free.test_timed"
        self.assertFalse(tool.timed_coverage({delegated}, result))
        result.ids.add(tool.R628 + ".Windows.test_r628_free_windows_on_the_program_s_window")
        self.assertTrue(tool.timed_coverage({delegated}, result))

    def test_a_path_that_no_row_names_runs_everything(self):
        self.assertEqual(self.chosen("pyproject.toml"), set(self.known))

    def test_every_suite_the_table_names_exists(self):
        names = {s for _prefix, rows, _why in tool.SELECTION for s in (rows or ()) if s not in (tool.ALL, tool.QUICK)}
        self.assertEqual(names - set(self.known), set())



class ChildPaths(unittest.TestCase):
    """The processes a suite starts find the sources and the tests of this checkout, whatever the caller set."""

    def test_the_checkout_comes_first_absolute_and_the_rest_stays(self):
        import os
        src, tests = str(_setup.ROOT / "src"), str(_setup.ROOT / "tests")
        self.assertEqual(tool.own_paths({}).split(os.pathsep), [src, tests])
        mixed = os.pathsep.join(["/c/elsewhere/src", tests])         # a path in the form of Git's shell
        self.assertEqual(tool.own_paths({"PYTHONPATH": mixed}).split(os.pathsep), [src, tests, "/c/elsewhere/src"])


if __name__ == "__main__":
    unittest.main()
