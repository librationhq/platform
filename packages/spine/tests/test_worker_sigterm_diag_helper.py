"""Zero-DB unit tests for `diagnose_hung_worker` in `worker_sigterm_diag.py`."""
from __future__ import annotations

import os
import pathlib
import select
import signal
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.tests.worker_sigterm_diag import diagnose_hung_worker  # noqa: E402


class _FakeCursor:
    def __init__(self, rows):
        self._rows = rows

    def __enter__(self):
        return self

    def __exit__(self, *_exc):
        return False

    def execute(self, sql):
        assert "pg_stat_activity" in sql

    def fetchall(self):
        return self._rows


class _FakeConn:
    def __init__(self, rows=None, error=None):
        self._rows = rows if rows is not None else []
        self._error = error

    def cursor(self):
        if self._error is not None:
            raise self._error
        return _FakeCursor(self._rows)


class WorkerSigtermDiagHelperTests(unittest.TestCase):
    def test_collects_proc_pg_activity_sigkills_and_caps_stdio(self):
        with tempfile.TemporaryDirectory(prefix="diag-proc-") as td:
            ready, tell = os.pipe()
            self.addCleanup(os.close, ready)
            code = (
                "import os, signal, sys\n"
                "signal.signal(signal.SIGTERM, signal.SIG_IGN)\n"
                "sys.stdout.write('O' * 3000 + '\\n')\n"
                "sys.stdout.flush()\n"
                "sys.stderr.write('E' * 2500 + '\\n')\n"
                "sys.stderr.flush()\n"
                f"os.write({tell}, b'x')\n"
                "sys.stdin.read()\n"       # until it is killed, or its parent dies
            )
            proc = subprocess.Popen(
                [sys.executable, "-c", code],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                pass_fds=(tell,),
                text=True,
            )
            os.close(tell)
            try:
                self.assertTrue(select.select([ready], [], [], 60)[0], "the child never reported")
                self.assertEqual(os.read(ready, 1), b"x", "the child ended before it had written its output")
                proc_root = pathlib.Path(td)
                pdir = proc_root / str(proc.pid)
                pdir.mkdir()
                (pdir / "status").write_text(
                    "Name:\tpython3\n"
                    "State:\tS (sleeping)\n"
                    "Threads:\t2\n"
                    "SigBlk:\t0000000000004000\n"
                    "SigIgn:\t0000000000004000\n"
                    "VmRSS:\t99999 kB\n"
                    "nonvoluntary_ctxt_switches:\t7\n",
                    encoding="utf-8",
                )
                (pdir / "wchan").write_text("pipe_write\n", encoding="utf-8")
                conn = _FakeConn(
                    rows=[
                        (
                            42,
                            "active",
                            "Lock",
                            "relation",
                            "00:00:31",
                            "UPDATE spine.tenants\nSET last_beat_at = now()",
                        )
                    ]
                )
                report = diagnose_hung_worker(
                    proc, conn, timeout_seconds=30, proc_root=proc_root, reap_seconds=60)
                self.assertEqual(proc.poll(), -signal.SIGKILL)
                self.assertIn("timeout_seconds=30", report)
                self.assertIn("State:\tS (sleeping)", report)
                self.assertIn("Threads:\t2", report)
                self.assertIn("SigBlk:\t0000000000004000", report)
                self.assertIn("nonvoluntary_ctxt_switches:\t7", report)
                self.assertNotIn("VmRSS", report)
                self.assertIn("proc_wchan: pipe_write", report)
                self.assertIn("pid=42 state=active wait=Lock/relation age=00:00:31 query=UPDATE spine.tenants SET last_beat_at = now()", report)
                self.assertIn("stdout_tail (last 2000 chars, len=2000):", report)
                self.assertIn("stderr_tail (last 2000 chars, len=2000):", report)
            finally:
                if proc.poll() is None:
                    proc.kill()
                proc.communicate(timeout=60)

    def test_missing_proc_and_failing_conn_gracefully_fallback(self):
        proc = subprocess.Popen(
            [sys.executable, "-c", "import time; time.sleep(30)"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        try:
            with tempfile.TemporaryDirectory(prefix="diag-empty-") as td:
                report = diagnose_hung_worker(
                    proc,
                    _FakeConn(error=RuntimeError("db down")),
                    timeout_seconds=30,
                    proc_root=pathlib.Path(td),
                )
            self.assertEqual(proc.poll(), -signal.SIGKILL)
            self.assertIn("proc_status:\n  unavailable", report)
            self.assertIn("proc_wchan: unavailable", report)
            self.assertIn("pg_stat_activity:\n  unavailable (RuntimeError)", report)
        finally:
            if proc.poll() is None:
                proc.kill()
            proc.communicate(timeout=5)

    def test_already_exited_child_and_process_lookup_error_handled(self):
        class _RacyExitedProc:
            pid = 999999

            def poll(self):
                return None

            def send_signal(self, _sig):
                raise ProcessLookupError("gone")

            def communicate(self, timeout=5):
                assert timeout == 5
                return (b"hello\rworld", b"err\x00line")

        report = diagnose_hung_worker(
            _RacyExitedProc(),
            None,
            timeout_seconds=30,
            proc_root=pathlib.Path("/nonexistent-proc-root"),
        )
        self.assertIn("pg_stat_activity:\n  unavailable (no connection)", report)
        self.assertIn("hello\\rworld", report)
        self.assertIn("err\\x00line", report)


if __name__ == "__main__":
    unittest.main()
