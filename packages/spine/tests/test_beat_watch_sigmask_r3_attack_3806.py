"""Adversarial R3 witness tests for PR #3806 (`e03140e9b67a63820b2c1cf36c82a4cd6e6961d7`).

Proves a blocking defect (and regression from `main@96ad9445`) in
`packages/spine/operations/beat_watch.py` (`_defer_sigint` / `_cleanup` / `_restore_handlers`):

  Because `_cleanup()` calls `signal.pthread_sigmask(signal.SIG_UNBLOCK, to_unblock)`
  BEFORE `_restore_handlers(list(reversed(installed)))`, both `SIGINT` and `SIGTERM`
  are already unblocked while `_restore_handlers` restores handlers one by one.
  Once the first handler (`SIGTERM`, or `SIGINT` if order is reversed) is restored
  to a raising callable (e.g. `SystemExit(143)` / `default_int_handler`), it is
  immediately armed and unblocked while the remaining signal is still bound to
  `_capture`. Before `_signal.signal` replaces the second handler, CPython hits
  unguarded `RESUME 0` signal-delivery checkpoints (`_restore_handlers` at L437,
  `signal.signal`, and `signal._enum_to_int`). A fresh raising signal arriving
  right as `signal.signal` is entered for the second handler aborts restoration
  and permanently leaves the second signal stuck on `_capture`, silently
  swallowing every future `SIGINT` (or `SIGTERM`) in the process into a dead
  local `deferred` list.

  - Arm 1 (normal `Journal.append()` exit, regression from `main@96ad9445`):
    zero mocks of `signal.signal` / `pthread_sigmask`; observes real stdlib
    `signal.signal` entry for the second handler and delivers the already-restored
    raising signal via `pthread_kill`.
  - Arm 2 (deferred `SIGINT` + fresh raising `SIGTERM` during `Journal.append()`
    restore, regression from `main@96ad9445`): even after `_flush_deferred()` runs
    the deferred `SIGINT`, `SIGINT` stays permanently stuck on `_capture` and
    silently swallows every subsequent `SIGINT`.
  - Arm 3 (setup-abort unwind after both handlers are installed): an unblocked
    `SIGUSR1` aborts setup after both `_capture` handlers are installed, and a
    fresh raising `SIGTERM` during `_cleanup()`'s handler restoration permanently
    leaves `SIGINT` bound to `_capture`.

Zero-DB, deterministic by construction (no timing loops), fictional data only.
"""
from __future__ import annotations

import json
import pathlib
import signal
import subprocess
import sys
import tempfile
import unittest

from packages.spine.operations import beat_watch as bw

REPO_ROOT = str(pathlib.Path(bw.__file__).resolve().parents[3])


@unittest.skipUnless(
    hasattr(signal, "pthread_sigmask") and hasattr(signal, "pthread_kill"),
    "requires POSIX pthread_sigmask and pthread_kill",
)
class BeatWatchSigmaskR3Attack3806Tests(unittest.TestCase):
    def _run_child(self, code: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [
                sys.executable,
                "-B",
                "-W",
                "error::DeprecationWarning",
                "-W",
                "error::ResourceWarning",
                "-c",
                code,
            ],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
            timeout=30,
        )

    def _make_config(self, td: str, observer_id: str, tenant_id: str) -> pathlib.Path:
        cfg_raw = dict(
            observer_id=observer_id,
            tenant_id=tenant_id,
            configured_generation="fictional-gen-1",
            enabled=True,
            expected_since="2026-01-01T00:00:00+00:00",
            mode="observation_only",
            state_dir=td,
            policy=dict(
                policy_id="fictional-r3-v1",
                poll_seconds=0.15,
                stale_seconds=2.5,
                corroboration_seconds=0.4,
                startup_grace_seconds=3.0,
                clock_tolerance_seconds=0.3,
                connect_timeout_seconds=1,
                statement_timeout_seconds=1,
                io_timeout_seconds=0.4,
                retry_seconds=0.2,
                max_attempts=4,
                alert_unavailable=True,
            ),
        )
        cfg_path = pathlib.Path(td) / "config.json"
        cfg_path.write_text(json.dumps(cfg_raw), encoding="utf-8")
        cfg = bw.load_config(cfg_path)
        bw.initialize(cfg)
        return cfg_path

    def test_R3_F1a_fresh_sigterm_before_sigint_restore_in_journal_append_never_leaks_capture(self):
        """Regression from main@96ad9445: with zero mocks of signal.signal or
        pthread_sigmask, a raising SIGTERM (or SIGINT if restore order is swapped)
        arriving right as stdlib signal.signal is entered for the remaining handler
        must NOT leave that handler permanently stuck on _capture."""
        with tempfile.TemporaryDirectory(prefix="bw-r3-attack-f1a-") as td:
            cfg_path = self._make_config(
                td,
                observer_id="fictional-attack-r3-f1a",
                tenant_id="00000000-0000-4000-8000-0000a1a0f096",
            )
            code = (
                "import pathlib, signal, sys, threading\n"
                "from packages.spine.operations import beat_watch as bw\n"
                f"cfg = bw.load_config({str(cfg_path)!r})\n"
                "def on_term(_s, _f):\n"
                "    raise SystemExit(143)\n"
                "signal.signal(signal.SIGINT, signal.default_int_handler)\n"
                "signal.signal(signal.SIGTERM, on_term)\n"
                "before_mask = signal.pthread_sigmask(signal.SIG_BLOCK, set())\n"
                "in_exit = False\n"
                "fired = None\n"
                "def tracer(frame, event, arg):\n"
                "    global fired\n"
                "    if in_exit and fired is None and event == 'call' and frame.f_code.co_name == 'signal':\n"
                "        sig_arg = frame.f_locals.get('signalnum')\n"
                "        if sig_arg == signal.SIGINT and signal.getsignal(signal.SIGTERM) is on_term:\n"
                "            fired = 'SIGTERM'\n"
                "            signal.pthread_kill(threading.get_ident(), signal.SIGTERM)\n"
                "        elif sig_arg == signal.SIGTERM and signal.getsignal(signal.SIGINT) is signal.default_int_handler:\n"
                "            fired = 'SIGINT'\n"
                "            signal.pthread_kill(threading.get_ident(), signal.SIGINT)\n"
                "    return tracer\n"
                "j = bw.Journal(cfg)\n"
                "real_conn = j.conn\n"
                "class MarkExitConn:\n"
                "    def __getattr__(self, name):\n"
                "        return getattr(real_conn, name)\n"
                "    def execute(self, sql, *args):\n"
                "        global in_exit\n"
                "        res = real_conn.execute(sql, *args)\n"
                "        if sql == 'COMMIT':\n"
                "            in_exit = True\n"
                "        return res\n"
                "j.conn = MarkExitConn()\n"
                "caught = None\n"
                "sys.settrace(tracer)\n"
                "try:\n"
                "    try:\n"
                "        j.append([('run_start', {'run_id': 'run-r3-f1a', 'config': cfg.snapshot()})])\n"
                "    except (SystemExit, KeyboardInterrupt) as exc:\n"
                "        caught = type(exc).__name__\n"
                "finally:\n"
                "    sys.settrace(None)\n"
                "    real_conn.close()\n"
                "assert fired in ('SIGTERM', 'SIGINT'), f'second-restore trigger never fired: {fired!r}'\n"
                "assert caught in ('SystemExit', 'KeyboardInterrupt'), f'fresh signal not raised: {caught!r}'\n"
                "assert signal.pthread_sigmask(signal.SIG_BLOCK, set()) == before_mask\n"
                "after_int = signal.getsignal(signal.SIGINT)\n"
                "after_term = signal.getsignal(signal.SIGTERM)\n"
                "assert after_int is signal.default_int_handler, f'SIGINT permanently leaked as {after_int!r}'\n"
                "assert after_term is on_term, f'SIGTERM permanently leaked as {after_term!r}'\n"
                "ki_after = False\n"
                "try:\n"
                "    signal.pthread_kill(threading.get_ident(), signal.SIGINT)\n"
                "except KeyboardInterrupt:\n"
                "    ki_after = True\n"
                "assert ki_after is True, 'subsequent SIGINT silently swallowed by leaked _capture'\n"
                f"assert not (pathlib.Path({td!r}) / 'journal.sqlite-journal').exists()\n"
                "ro = bw.Journal(cfg, readonly=True)\n"
                "try:\n"
                "    assert [r['run_id'] for r in ro.export()['runs']] == ['run-r3-f1a']\n"
                "finally:\n"
                "    ro.close()\n"
                "print('R3_F1A_OK')\n"
            )
            res = self._run_child(code)
            self.assertEqual(res.returncode, 0, f"stdout={res.stdout!r} stderr={res.stderr!r}")
            self.assertIn("R3_F1A_OK", res.stdout)

    def test_R3_F1b_deferred_sigint_plus_fresh_sigterm_during_restore_preserves_future_sigint(self):
        """Regression from main@96ad9445: when SIGINT is deferred during
        Journal.append() and a fresh raising SIGTERM arrives right as stdlib
        signal.signal is entered to restore SIGINT, both the deferred SIGINT AND
        all subsequent SIGINT deliveries must run the caller's real handler."""
        with tempfile.TemporaryDirectory(prefix="bw-r3-attack-f1b-") as td:
            cfg_path = self._make_config(
                td,
                observer_id="fictional-attack-r3-f1b",
                tenant_id="00000000-0000-4000-8000-0000a1a0f097",
            )
            code = (
                "import pathlib, signal, sys, threading\n"
                "from packages.spine.operations import beat_watch as bw\n"
                f"cfg = bw.load_config({str(cfg_path)!r})\n"
                "int_hits = []\n"
                "def on_int(_s, _f):\n"
                "    int_hits.append('SIGINT')\n"
                "def on_term(_s, _f):\n"
                "    raise SystemExit(143)\n"
                "signal.signal(signal.SIGINT, on_int)\n"
                "signal.signal(signal.SIGTERM, on_term)\n"
                "before_mask = signal.pthread_sigmask(signal.SIG_BLOCK, set())\n"
                "in_exit = False\n"
                "fired = False\n"
                "def tracer(frame, event, arg):\n"
                "    global fired\n"
                "    if in_exit and not fired and event == 'call' and frame.f_code.co_name == 'signal':\n"
                "        sig_arg = frame.f_locals.get('signalnum')\n"
                "        if sig_arg == signal.SIGINT and signal.getsignal(signal.SIGTERM) is on_term:\n"
                "            fired = True\n"
                "            signal.pthread_kill(threading.get_ident(), signal.SIGTERM)\n"
                "    return tracer\n"
                "j = bw.Journal(cfg)\n"
                "real_conn = j.conn\n"
                "class DeferIntConn:\n"
                "    def __getattr__(self, name):\n"
                "        return getattr(real_conn, name)\n"
                "    def execute(self, sql, *args):\n"
                "        global in_exit\n"
                "        res = real_conn.execute(sql, *args)\n"
                "        if sql.startswith('INSERT'):\n"
                "            signal.pthread_kill(threading.get_ident(), signal.SIGINT)\n"
                "        elif sql == 'COMMIT':\n"
                "            in_exit = True\n"
                "        return res\n"
                "j.conn = DeferIntConn()\n"
                "se_caught = False\n"
                "sys.settrace(tracer)\n"
                "try:\n"
                "    try:\n"
                "        j.append([('run_start', {'run_id': 'run-r3-f1b', 'config': cfg.snapshot()})])\n"
                "    except SystemExit as exc:\n"
                "        se_caught = exc.code == 143\n"
                "finally:\n"
                "    sys.settrace(None)\n"
                "    real_conn.close()\n"
                "after_int = signal.getsignal(signal.SIGINT)\n"
                "after_term = signal.getsignal(signal.SIGTERM)\n"
                "after_mask = signal.pthread_sigmask(signal.SIG_BLOCK, set())\n"
                "assert after_mask == before_mask\n"
                "assert after_term is on_term\n"
                "assert after_int is on_int, f'SIGINT permanently leaked as {after_int!r}'\n"
                "if fired:\n"
                "    assert se_caught is True\n"
                "assert len(int_hits) >= 1, f'deferred SIGINT dropped: {int_hits!r}'\n"
                "before_next = len(int_hits)\n"
                "signal.pthread_kill(threading.get_ident(), signal.SIGINT)\n"
                "for _ in range(10):\n"
                "    pass\n"
                "assert len(int_hits) == before_next + 1, f'subsequent SIGINT swallowed: {int_hits!r}'\n"
                f"assert not (pathlib.Path({td!r}) / 'journal.sqlite-journal').exists()\n"
                "print('R3_F1B_OK')\n"
            )
            res = self._run_child(code)
            self.assertEqual(res.returncode, 0, f"stdout={res.stdout!r} stderr={res.stderr!r}")
            self.assertIn("R3_F1B_OK", res.stdout)

    def test_R3_F1c_setup_abort_restore_with_fresh_sigterm_never_leaks_capture(self):
        """When setup installs _capture on both SIGINT and SIGTERM and then aborts
        via an unblocked SIGUSR1, a fresh raising SIGTERM arriving right as stdlib
        signal.signal is entered to restore SIGINT during setup-abort cleanup must
        not leave SIGINT permanently stuck on _capture."""
        code = (
            "import signal, sys, threading\n"
            "from packages.spine.operations import beat_watch as bw\n"
            "def on_term(_s, _f):\n"
            "    raise SystemExit(143)\n"
            "def on_usr1(_s, _f):\n"
            "    raise RuntimeError('watchdog SIGUSR1 after 2nd install')\n"
            "signal.signal(signal.SIGINT, signal.default_int_handler)\n"
            "signal.signal(signal.SIGTERM, on_term)\n"
            "signal.signal(signal.SIGUSR1, on_usr1)\n"
            "before_mask = signal.pthread_sigmask(signal.SIG_BLOCK, set())\n"
            "real_signal = signal.signal\n"
            "aborted_setup = False\n"
            "fired_term = False\n"
            "def tracer(frame, event, arg):\n"
            "    global fired_term\n"
            "    if aborted_setup and not fired_term and event == 'call' and frame.f_code.co_name == 'signal':\n"
            "        sig_arg = frame.f_locals.get('signalnum')\n"
            "        if sig_arg == signal.SIGINT and signal.getsignal(signal.SIGTERM) is on_term:\n"
            "            fired_term = True\n"
            "            signal.pthread_kill(threading.get_ident(), signal.SIGTERM)\n"
            "        elif sig_arg == signal.SIGTERM and signal.getsignal(signal.SIGINT) is signal.default_int_handler:\n"
            "            fired_term = True\n"
            "            signal.pthread_kill(threading.get_ident(), signal.SIGINT)\n"
            "    return tracer\n"
            "def abort_after_second_install(sig, handler):\n"
            "    global aborted_setup\n"
            "    prev = real_signal(sig, handler)\n"
            "    if sig == signal.SIGTERM and not aborted_setup:\n"
            "        aborted_setup = True\n"
            "        # Restore real stdlib signal.signal before _cleanup() runs.\n"
            "        signal.signal = real_signal\n"
            "        sys.settrace(tracer)\n"
            "        signal.pthread_kill(threading.get_ident(), signal.SIGUSR1)\n"
            "    return prev\n"
            "signal.signal = abort_after_second_install\n"
            "caught = None\n"
            "try:\n"
            "    with bw._defer_sigint():\n"
            "        raise AssertionError('body must not run after setup abort')\n"
            "except (SystemExit, KeyboardInterrupt, RuntimeError) as exc:\n"
            "    caught = type(exc).__name__\n"
            "finally:\n"
            "    sys.settrace(None)\n"
            "    signal.signal = real_signal\n"
            "assert aborted_setup is True\n"
            "assert fired_term is True, 'setup-abort restore trigger did not fire'\n"
            "assert caught in ('SystemExit', 'KeyboardInterrupt'), f'unexpected exc: {caught!r}'\n"
            "assert signal.pthread_sigmask(signal.SIG_BLOCK, set()) == before_mask\n"
            "after_int = signal.getsignal(signal.SIGINT)\n"
            "after_term = signal.getsignal(signal.SIGTERM)\n"
            "assert after_int is signal.default_int_handler, f'SIGINT leaked on setup abort as {after_int!r}'\n"
            "assert after_term is on_term, f'SIGTERM leaked on setup abort as {after_term!r}'\n"
            "ki_after = False\n"
            "try:\n"
            "    signal.pthread_kill(threading.get_ident(), signal.SIGINT)\n"
            "except KeyboardInterrupt:\n"
            "    ki_after = True\n"
            "assert ki_after is True, 'subsequent SIGINT swallowed after setup abort'\n"
            "print('R3_F1C_OK')\n"
        )
        res = self._run_child(code)
        self.assertEqual(res.returncode, 0, f"stdout={res.stdout!r} stderr={res.stderr!r}")
        self.assertIn("R3_F1C_OK", res.stdout)


if __name__ == "__main__":
    unittest.main()
