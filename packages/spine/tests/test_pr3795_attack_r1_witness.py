"""Adversarial attack witness for PR #3795 Round 1 (head 1597fe47c7dabdb2f247454f4dd4bbf469fed50d).

Verifies two blocking defects:
  F1 (packages/spine/tests/test_stopped_beat_alarm.py:152-166):
     When `proc.communicate(timeout=5)` raises `subprocess.TimeoutExpired`
     (e.g., a descendant process inherited stdout/stderr pipes after SIGKILL),
     `_diagnose_hung_worker` discards `exc.stdout`/`exc.stderr` already captured
     by Python, never calls `proc.wait(...)` to reap the killed child, and
     leaves `proc.stdout`/`proc.stderr` open — causing `ProcessFixture.close_children()`
     (`p.communicate(timeout=45)`) to hang for 45s and crash in `addCleanup`.
  F2 (packages/spine/tests/test_worker_sigterm_diag_helper.py:16-19):
     The new zero-DB unit test file statically imports `test_stopped_beat_alarm`
     (which imports `db_util`), causing `road/suite.py`'s `no_database()` AST
     classifier to exclude `test_worker_sigterm_diag_helper` from `--no-database`
     so `road/check-fast` (the sole test suite run on PR CI under ROAD_MODE=QUEUE)
     silently skips PR #3795's own unit tests.

Zero-shim, dual-Python (Python 3.14 full venv & Python 3.12 stdlib) compatible.
"""
from __future__ import annotations

import importlib.util
import io
import os
import pathlib
import signal
import subprocess
import sys
import tempfile
import time
import unittest


def _find_repo_root() -> pathlib.Path:
    candidates: list[pathlib.Path] = []
    here = pathlib.Path(__file__).resolve()
    if len(here.parents) >= 4:
        candidates.append(here.parents[3])
    candidates.append(pathlib.Path.cwd().resolve())
    for entry in sys.path:
        if entry:
            candidates.append(pathlib.Path(entry).resolve())
    for root in candidates:
        if (
            (root / "packages" / "spine" / "tests" / "test_stopped_beat_alarm.py").is_file()
            and (root / "packages" / "spine" / "tests" / "test_worker_sigterm_diag_helper.py").is_file()
            and (root / "road" / "suite.py").is_file()
        ):
            return root
    raise RuntimeError(
        "Unable to locate repository root containing test_stopped_beat_alarm.py and road/suite.py"
    )


REPO_ROOT = _find_repo_root()
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))


def _load_diagnose_hung_worker():
    from packages.spine.tests import test_worker_sigterm_diag_helper as helper_tests
    return helper_tests.diagnose_hung_worker


def _load_road_suite():
    suite_path = REPO_ROOT / "road" / "suite.py"
    spec = importlib.util.spec_from_file_location("_pr3795_witness_road_suite", suite_path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class PR3795AttackR1Witness(unittest.TestCase):
    def test_F1a_communicate_timeout_preserves_partial_stdio_closes_pipes_and_avoids_close_children_hang(self):
        """A SIG_IGN worker whose descendant keeps stdout/stderr open triggers
        `communicate(timeout=5)` TimeoutExpired: `_diagnose_hung_worker` must
        preserve captured `exc.stdout`/`exc.stderr`, close the pipes, reap the
        worker, and allow `ProcessFixture.close_children()`'s subsequent
        `proc.communicate(...)` to return immediately without hanging."""
        diagnose = _load_diagnose_hung_worker()
        stdout_clue = "WORKER_STDOUT_DIAG_CLUE_3795"
        stderr_clue = "WORKER_STDERR_DIAG_CLUE_3795"

        with tempfile.TemporaryDirectory(prefix="pr3795-f1a-") as td:
            td_path = pathlib.Path(td)
            ready = td_path / "ready"
            pidfile = td_path / "gc.pid"
            empty_proc = td_path / "empty_proc"
            empty_proc.mkdir()

            child_code = (
                "import pathlib, signal, subprocess, sys, time\n"
                "signal.signal(signal.SIGTERM, signal.SIG_IGN)\n"
                f"sys.stdout.write({stdout_clue!r} + '\\n')\n"
                "sys.stdout.flush()\n"
                f"sys.stderr.write({stderr_clue!r} + '\\n')\n"
                "sys.stderr.flush()\n"
                "gc = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(60)'])\n"
                f"pathlib.Path({str(pidfile)!r}).write_text(str(gc.pid), encoding='utf-8')\n"
                f"pathlib.Path({str(ready)!r}).write_text('ok', encoding='utf-8')\n"
                "time.sleep(60)\n"
            )
            proc = subprocess.Popen(
                [sys.executable, "-c", child_code],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
            )
            gc_pid: int | None = None
            report = ""
            after_poll = None
            pipes_closed = (False, False)
            close_children_timed_out = False
            try:
                deadline = time.monotonic() + 10.0
                while not ready.exists() and time.monotonic() < deadline:
                    time.sleep(0.02)
                self.assertTrue(ready.exists(), "child never signalled readiness")
                gc_pid = int(pidfile.read_text(encoding="utf-8").strip())

                report = diagnose(proc, None, timeout_seconds=30, proc_root=empty_proc)
                after_poll = proc.poll()
                pipes_closed = (
                    bool(proc.stdout and proc.stdout.closed),
                    bool(proc.stderr and proc.stderr.closed),
                )

                # Model ProcessFixture.close_children() (`test_beat_watch.py:101`)
                # calling `p.communicate(timeout=45)` during unittest addCleanup.
                try:
                    proc.communicate(timeout=1.0)
                except subprocess.TimeoutExpired:
                    close_children_timed_out = True
            finally:
                if gc_pid is not None:
                    try:
                        os.kill(gc_pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
                for stream in (proc.stdout, proc.stderr):
                    if stream is not None and not stream.closed:
                        stream.close()
                if proc.poll() is None:
                    try:
                        proc.kill()
                    except ProcessLookupError:
                        pass
                proc.wait(timeout=5)

        self.assertEqual(after_poll, -signal.SIGKILL, "killed worker must be reaped before returning")
        self.assertIn(
            stdout_clue,
            report,
            "partial stdout captured on TimeoutExpired was discarded instead of reported",
        )
        self.assertIn(
            stderr_clue,
            report,
            "partial stderr captured on TimeoutExpired was discarded instead of reported",
        )
        self.assertEqual(
            pipes_closed,
            (True, True),
            "proc.stdout/proc.stderr remained open after communicate TimeoutExpired",
        )
        self.assertFalse(
            close_children_timed_out,
            "subsequent ProcessFixture.close_children() communicate() hung on open pipes",
        )

    def test_F1b_communicate_timeout_reaps_unreaped_child_via_wait_and_closes_streams(self):
        """Deterministic race witness: when `communicate(timeout=5)` raises
        `TimeoutExpired` before calling `wait()` and `SIGKILL` teardown has not
        yet updated `poll()`, `_diagnose_hung_worker` must explicitly wait/reap
        the child, close its streams, and preserve partial TimeoutExpired stdio."""
        diagnose = _load_diagnose_hung_worker()

        class _UnreapedTimeoutProc:
            pid = 424242

            def __init__(self):
                self.stdout = io.StringIO()
                self.stderr = io.StringIO()
                self.signals: list[int] = []
                self.waited = False

            def poll(self):
                return -signal.SIGKILL if self.waited else None

            def send_signal(self, sig):
                self.signals.append(sig)

            def wait(self, timeout=None):
                self.waited = True
                return -signal.SIGKILL

            def communicate(self, timeout=5):
                raise subprocess.TimeoutExpired(
                    cmd=["packages.spine.worker"],
                    timeout=timeout,
                    output=b"partial-out-clue-3795\n",
                    stderr=b"partial-err-clue-3795\n",
                )

        proc = _UnreapedTimeoutProc()
        with tempfile.TemporaryDirectory(prefix="pr3795-f1b-") as td:
            report = diagnose(proc, None, timeout_seconds=30, proc_root=pathlib.Path(td))

        try:
            self.assertIn(signal.SIGKILL, proc.signals)
            self.assertTrue(
                proc.waited,
                "_diagnose_hung_worker never called proc.wait() after communicate TimeoutExpired",
            )
            self.assertIn(
                f"returncode_after_kill={-signal.SIGKILL}",
                report,
                "report recorded unreaped returncode_after_kill=None instead of reaping child",
            )
            self.assertTrue(
                proc.stdout.closed and proc.stderr.closed,
                "proc.stdout/proc.stderr were left unclosed after communicate TimeoutExpired",
            )
            self.assertIn("partial-out-clue-3795", report)
            self.assertIn("partial-err-clue-3795", report)
        finally:
            if not proc.stdout.closed:
                proc.stdout.close()
            if not proc.stderr.closed:
                proc.stderr.close()

    def test_F2_zero_db_diag_helper_classified_no_database_by_road_suite(self):
        """`test_worker_sigterm_diag_helper.py` declares zero-DB unit tests, so
        `road/suite.py`'s `no_database()` must include it so `road/check-fast`
        (PR CI `fast` job under ROAD_MODE=QUEUE) actually executes it."""
        road_suite = _load_road_suite()
        no_db = set(road_suite.no_database(str(REPO_ROOT)))
        self.assertTrue(
            "test_worker_sigterm_diag_helper" in no_db,
            "test_worker_sigterm_diag_helper is excluded from road/suite.py --no-database "
            "(because its AST imports test_stopped_beat_alarm -> db_util), so PR CI "
            "road/check-fast silently skips PR #3795's own zero-DB unit tests",
        )


if __name__ == "__main__":
    unittest.main()
