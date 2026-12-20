"""R478: the process of the computation kept alive for the session of the project.

The year's process stays from one year to the next (its caches with it), a cancel stops the year and keeps the
process, a process that dies is started again and said, and nothing outlives the window: neither the process nor
the workers of its pool, when the window is closed or killed."""
import os
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path

from _fixtures import capannone
from meridiana.gui.application import create_app
from meridiana.gui.backend.shell_compute import Calculator, LiveWorker, ShellBridge
from meridiana.gui.sample import recorded_weather
from nucleo.test_pool_orphans import alive, wait_gone

SRC = Path(__file__).resolve().parents[3] / "src"

# a window that starts the process of the computation and its pool, says their numbers, and waits to be killed
WINDOW = r'''
import os, subprocess, sys, time
sys.path.insert(0, sys.argv[1])
env = dict(os.environ, MERIDIANA_WORKERS="2", PYTHONPATH=sys.argv[1])
serve = subprocess.Popen([sys.executable, "-m", "meridiana.gui.backend.shell_compute", "--serve",
                          "--parent", str(os.getpid())],
                         stdin=subprocess.PIPE, stdout=subprocess.PIPE, env=env)
assert serve.stdout.readline().startswith(b"ready")
serve.stdin.write(b"warm\n"); serve.stdin.flush()
line = serve.stdout.readline().split()
print(serve.pid, *[int(p) for p in line[1:]], flush=True)
time.sleep(600)  # wait: the child process stays alive until the test ends it
'''


class LiveCompute(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = create_app()

    def setUp(self):
        self.folder = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(self.folder.cleanup)
        project = capannone()
        recorded_weather(project, Path(self.folder.name))
        self.bridge = ShellBridge(project, Path(self.folder.name))
        self.addCleanup(self.bridge.close)

    def wait(self, condition, seconds=240):
        end = time.perf_counter() + seconds
        while time.perf_counter() < end:
            self.app.processEvents()
            if condition():
                return True
            time.sleep(.01)  # wait: a breath between two looks at the condition, so the workers' threads run
        return False

    def year(self):
        self.bridge.recompute()
        self.assertIsInstance(self.bridge._job, LiveWorker)
        self.assertTrue(self.wait(lambda: not self.bridge.busy))
        self.assertEqual(self.bridge.error, '')
        self.assertIsNotNone(self.bridge.session.energy.get('sim'))
        return self.bridge._calculator.process.processId()

    def test_pressure_releases_the_idle_calculation_process_and_it_can_restart(self):
        from meridiana.core.compute import resources
        calculator = Calculator()
        self.addCleanup(calculator.close)
        self.assertTrue(self.wait(lambda: calculator.ready and calculator.bytes() > resources.MIB, 60))
        pid = calculator.process.processId()
        guard = threading.Thread(target=resources.give_back)
        guard.start()
        guard.join(timeout=3)
        self.assertFalse(guard.is_alive())
        self.assertTrue(self.wait(lambda: calculator.process is None, 5))
        self.assertTrue(self.wait(lambda: not alive(pid), 10))
        self.assertEqual(calculator.bytes(), 0)
        calculator.start()
        self.assertTrue(self.wait(lambda: calculator.ready, 60))
        self.assertNotEqual(calculator.process.processId(), pid)

    def test_the_process_stays_from_one_year_to_the_next(self):
        first = self.year()
        kwh = self.bridge.session.energy['sim'].energy_kwh
        self.assertEqual(self.year(), first)
        self.assertEqual(self.bridge.session.energy['sim'].energy_kwh, kwh)

    def test_cancel_during_counted_optical_work_keeps_the_calculator_and_discards_the_year(self):
        observations = []
        self.bridge.recompute()
        self.assertIsInstance(self.bridge._job, LiveWorker)
        self.bridge.progressChanged.connect(lambda: observations.append(dict(self.bridge.progress)))

        def intermediate():
            return any(0 < part.get('completed', 0) < part.get('total', 0) for part in observations)

        self.assertTrue(self.wait(intermediate, 60), observations[-5:])
        # the bar's fraction is the share of the whole year, not that of the count in hand: it only rises
        shares = [part['fraction'] for part in observations if part.get('phase') == 3]
        self.assertEqual(shares, sorted(shares))
        self.assertTrue(all(0.0 <= share < 1.0 for share in shares), shares)
        calculator = self.bridge._calculator
        pid = calculator.process.processId()
        self.bridge.cancelCompute()
        self.assertTrue(self.wait(lambda: calculator.current is None, 30))
        self.assertFalse(self.bridge.busy)
        self.assertFalse(self.bridge.session.energy.get('sim'))
        self.assertEqual((calculator.process.processId(), calculator.restarts), (pid, 0))

    def test_a_cancel_keeps_the_process_and_the_next_year_comes(self):
        first = self.year()
        self.bridge.recompute()
        self.assertTrue(self.wait(lambda: self.bridge._calculator.current is not None, 30))
        self.bridge.cancelCompute()
        self.assertFalse(self.bridge.busy)
        self.assertTrue(self.wait(lambda: self.bridge._calculator.current is None, 30))
        self.assertEqual(self.year(), first)
        self.assertEqual(self.bridge._calculator.restarts, 0)

    def test_a_process_that_dies_is_started_again_and_the_year_comes(self):
        first = self.year()
        self.bridge.recompute()
        self.assertTrue(self.wait(lambda: self.bridge._calculator.current is not None, 30))
        self.bridge._calculator.process.kill()
        self.assertTrue(self.wait(lambda: not self.bridge.busy))
        self.assertEqual(self.bridge.error, '')
        self.assertEqual(self.bridge._calculator.restarts, 1)
        self.assertNotEqual(self.bridge._calculator.process.processId(), first)
        self.assertEqual(wait_gone([first], 5), [])

    def test_quit_reaps_two_warm_workers_and_runs_finalizers(self):
        # A forced exit skips the POSIX semaphore finalizers even when the exit code is zero.
        program = """import atexit, runpy
atexit.register(print, 'finalized', flush=True)
runpy.run_module('meridiana.gui.backend.shell_compute', run_name='__main__')
"""
        result = subprocess.run(
            [sys.executable, "-c", program, "--serve", "--memory-records", "--parent", str(os.getpid())],
            input=b"warm\nquit\n", capture_output=True, timeout=120, check=True,
            env=dict(os.environ, MERIDIANA_WORKERS="2"))
        warm = next(line for line in result.stdout.splitlines() if line.startswith(b"warm "))
        workers = [int(pid) for pid in warm.split()[1:]]
        self.assertEqual(len(workers), 2)
        self.assertEqual(wait_gone(workers), [])
        self.assertIn(b"finalized", result.stdout)
        self.assertNotIn(b"leaked semaphore", result.stderr)

    def test_closing_ends_the_process(self):
        pid = self.year()
        self.bridge.close()
        self.assertEqual(wait_gone([pid], 5), [])

    def test_nothing_outlives_a_killed_window(self):
        window = subprocess.Popen([sys.executable, "-c", WINDOW, str(SRC)], stdout=subprocess.PIPE, text=True)
        try:
            pids = [int(p) for p in window.stdout.readline().split()]
            self.assertGreaterEqual(len(pids), 2, "the process of the computation or its pool did not start")
            self.assertTrue(all(alive(p) for p in pids))
        finally:
            window.kill()
            window.wait(30)
            window.stdout.close()
        self.assertEqual(wait_gone(pids), [], "the process of the computation or its pool outlived the window")


class Unanswered(unittest.TestCase):
    def test_a_stop_not_answered_kills_and_starts_again(self):
        app = create_app()
        calculator = Calculator()
        try:
            end = time.perf_counter() + 60
            while not calculator.ready and time.perf_counter() < end:
                app.processEvents()
                time.sleep(.01)  # wait: a breath between two looks at the condition, so the workers' threads run
            self.assertTrue(calculator.ready)
            first = calculator.process.processId()

            class Stuck:
                folder = Path(os.devnull)
                cancelled = retried = False

                def _cleanup(self):
                    pass

                def deleteLater(self):
                    pass
            calculator.current = Stuck()
            calculator.GRACE_MS = 50
            calculator.cancel(calculator.current)
            end = time.perf_counter() + 5
            while calculator.restarts == 0 and time.perf_counter() < end:
                app.processEvents()
                time.sleep(.01)  # wait: a breath between two looks at the condition, so the workers' threads run
            self.assertEqual(calculator.restarts, 1)
            self.assertNotEqual(calculator.process.processId(), first)
        finally:
            calculator.close()


if __name__ == '__main__':
    unittest.main()
