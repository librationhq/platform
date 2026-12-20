"""Zero-DB unit tests for `_diagnose_hung_worker` in `test_stopped_beat_alarm.py`."""
from __future__ import annotations

import ast
import importlib.util
import pathlib
import signal
import subprocess
import sys
import tempfile
import unittest

TARGET_FILE = pathlib.Path(__file__).resolve().parent / "test_stopped_beat_alarm.py"


def _load_helper():
    if importlib.util.find_spec("psycopg") is not None:
        from packages.spine.tests import test_stopped_beat_alarm as mod
        return mod._diagnose_hung_worker

    # Python 3.12 stdlib-only environments lack psycopg; compile the exact helper
    # constant and function AST nodes verbatim from test_stopped_beat_alarm.py.
    source = TARGET_FILE.read_text(encoding="utf-8")
    tree = ast.parse(source, filename=str(TARGET_FILE))
    selected = []
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(
            isinstance(t, ast.Name) and t.id == "_PROC_STATUS_KEYS" for t in node.targets
        ):
            selected.append(node)
        elif isinstance(node, ast.FunctionDef) and node.name == "_diagnose_hung_worker":
            selected.append(node)
    mod_ast = ast.Module(body=selected, type_ignores=[])
    ns = {"pathlib": pathlib, "signal": signal, "subprocess": subprocess}
    exec(compile(mod_ast, str(TARGET_FILE), "exec"), ns)
    return ns["_diagnose_hung_worker"]


diagnose_hung_worker = _load_helper()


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
            ready = pathlib.Path(td) / "ready"
            code = (
                "import pathlib, signal, sys, time\n"
                "signal.signal(signal.SIGTERM, signal.SIG_IGN)\n"
                "sys.stdout.write('O' * 3000 + '\\n')\n"
                "sys.stdout.flush()\n"
                "sys.stderr.write('E' * 2500 + '\\n')\n"
                "sys.stderr.flush()\n"
                f"pathlib.Path({str(ready)!r}).write_text('ok', encoding='utf-8')\n"
                "time.sleep(30)\n"
            )
            proc = subprocess.Popen(
                [sys.executable, "-c", code],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
            )
            try:
                import time
                deadline = time.monotonic() + 5
                while not ready.exists() and time.monotonic() < deadline:
                    time.sleep(0.01)
                self.assertTrue(ready.exists(), "child did not finish writing stdio before timeout")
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
                report = diagnose_hung_worker(proc, conn, timeout_seconds=30, proc_root=proc_root)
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
                proc.communicate(timeout=5)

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
