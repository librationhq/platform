"""Adversarial witness tests for PR #3806 (a6aafc490bff65e200d18f35a2f046ed47574b99).

Proves two blocking defects in `packages/spine/operations/beat_watch.py` (`_defer_sigint`):
  F1 (regression from main@ba9e0d11): moving `SIG_UNBLOCK` before `_restore_handlers`
     routes all deferred signals through `_capture`, and `deferred[-1]` silently drops
     `SIGINT` (or `SIGTERM`) whenever both signals have callable handlers and arrive
     during `_defer_sigint()` / `Journal.append()`.
  F2 (setup guard leak): the new setup `try / except BaseException:` block in
     `_defer_sigint()` only calls `_restore_handlers(...)` and never unblocks
     `to_block - prev_mask` when an async signal (e.g. `SIGUSR1`/`SIGALRM`) interrupts
     setup immediately after `pthread_sigmask(SIG_BLOCK, to_block)` returns — leaking
     `{SIGINT, SIGTERM}` (`SigBlk=0x4002`) — and leaves `SIGINT` bound to `_capture` if
     a raising `SIGTERM` fires between `signal.signal(SIGINT, _capture)` and
     `installed.append(SIGINT)`.

Zero-DB, deterministic by construction (no timing loops), fictional data only.
"""
from __future__ import annotations

import json
import os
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
class BeatWatchSigmaskAttack3806Tests(unittest.TestCase):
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

    def test_F1_defer_sigint_replays_both_sigint_and_sigterm_when_both_arrive(self):
        """Regression from main@ba9e0d11: when both SIGINT and SIGTERM have callable
        handlers and both arrive during `_defer_sigint()` (via os.kill or pthread_kill,
        single-threaded), both handlers MUST run on exit rather than dropping SIGINT."""
        code = (
            "import os, signal, threading\n"
            "from packages.spine.operations import beat_watch as bw\n"
            "before_mask = signal.pthread_sigmask(signal.SIG_BLOCK, set())\n"
            "\n"
            "# Leg 1: two non-raising handlers, single-threaded os.kill\n"
            "seen_os = []\n"
            "on_int = lambda _s, _f: seen_os.append('SIGINT')\n"
            "on_term = lambda _s, _f: seen_os.append('SIGTERM')\n"
            "signal.signal(signal.SIGINT, on_int)\n"
            "signal.signal(signal.SIGTERM, on_term)\n"
            "with bw._defer_sigint():\n"
            "    os.kill(os.getpid(), signal.SIGINT)\n"
            "    os.kill(os.getpid(), signal.SIGTERM)\n"
            "assert set(seen_os) == {'SIGINT', 'SIGTERM'}, f'os.kill dropped signal: {seen_os!r}'\n"
            "assert signal.pthread_sigmask(signal.SIG_BLOCK, set()) == before_mask\n"
            "assert signal.getsignal(signal.SIGINT) is on_int\n"
            "assert signal.getsignal(signal.SIGTERM) is on_term\n"
            "\n"
            "# Leg 2: default_int_handler (KeyboardInterrupt) + graceful SIGTERM stop flag\n"
            "stopped = False\n"
            "def _stop(_s, _f):\n"
            "    global stopped\n"
            "    stopped = True\n"
            "signal.signal(signal.SIGINT, signal.default_int_handler)\n"
            "signal.signal(signal.SIGTERM, _stop)\n"
            "ki_raised = False\n"
            "try:\n"
            "    with bw._defer_sigint():\n"
            "        signal.pthread_kill(threading.get_ident(), signal.SIGINT)\n"
            "        signal.pthread_kill(threading.get_ident(), signal.SIGTERM)\n"
            "except KeyboardInterrupt:\n"
            "    ki_raised = True\n"
            "for _ in range(100):\n"
            "    pass\n"
            "assert stopped is True, 'SIGTERM handler was silently dropped'\n"
            "assert ki_raised is True, 'SIGINT KeyboardInterrupt was silently dropped'\n"
            "assert signal.pthread_sigmask(signal.SIG_BLOCK, set()) == before_mask\n"
            "assert signal.getsignal(signal.SIGINT) is signal.default_int_handler\n"
            "assert signal.getsignal(signal.SIGTERM) is _stop\n"
            "print('F1_OK')\n"
        )
        res = self._run_child(code)
        self.assertEqual(res.returncode, 0, f"stdout={res.stdout!r} stderr={res.stderr!r}")
        self.assertIn("F1_OK", res.stdout)

    def test_F1_journal_append_preserves_sigint_and_sigterm_and_commits_atomically(self):
        """End-to-end through Journal.append(): SIGINT (default_int_handler) and
        callable SIGTERM both arriving during INSERT must commit atomically with no
        hot journal AND deliver both KeyboardInterrupt and the SIGTERM handler."""
        with tempfile.TemporaryDirectory(prefix="bw-attack-f1-") as td:
            cfg_raw = dict(
                observer_id="fictional-attack-f1",
                tenant_id="00000000-0000-4000-8000-000000000091",
                configured_generation="fictional-gen-1",
                enabled=True,
                expected_since="2026-01-01T00:00:00+00:00",
                mode="observation_only",
                state_dir=td,
                policy=dict(
                    policy_id="fictional-f1-v1",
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

            code = (
                "import os, pathlib, signal\n"
                "from packages.spine.operations import beat_watch as bw\n"
                f"cfg = bw.load_config({str(cfg_path)!r})\n"
                "stopped = False\n"
                "def _stop(_s, _f):\n"
                "    global stopped\n"
                "    stopped = True\n"
                "signal.signal(signal.SIGINT, signal.default_int_handler)\n"
                "signal.signal(signal.SIGTERM, _stop)\n"
                "before_mask = signal.pthread_sigmask(signal.SIG_BLOCK, set())\n"
                "j = bw.Journal(cfg)\n"
                "real = j.conn\n"
                "class DualSigConn:\n"
                "    def __getattr__(self, n):\n"
                "        return getattr(real, n)\n"
                "    def execute(self, sql, *a):\n"
                "        res = real.execute(sql, *a)\n"
                "        if sql.startswith('INSERT'):\n"
                "            os.kill(os.getpid(), signal.SIGINT)\n"
                "            os.kill(os.getpid(), signal.SIGTERM)\n"
                "        return res\n"
                "j.conn = DualSigConn()\n"
                "ki_raised = False\n"
                "try:\n"
                "    try:\n"
                "        j.append([('run_start', {'run_id': 'run-f1', 'config': cfg.snapshot()})])\n"
                "    except KeyboardInterrupt:\n"
                "        ki_raised = True\n"
                "finally:\n"
                "    real.close()\n"
                "for _ in range(100):\n"
                "    pass\n"
                "assert stopped is True, 'SIGTERM handler dropped after Journal.append()'\n"
                "assert ki_raised is True, 'KeyboardInterrupt dropped after Journal.append()'\n"
                "assert signal.pthread_sigmask(signal.SIG_BLOCK, set()) == before_mask\n"
                f"assert not (pathlib.Path({td!r}) / 'journal.sqlite-journal').exists()\n"
                "ro = bw.Journal(cfg, readonly=True)\n"
                "try:\n"
                "    assert [r['run_id'] for r in ro.export()['runs']] == ['run-f1']\n"
                "finally:\n"
                "    ro.close()\n"
                "print('F1_JOURNAL_OK')\n"
            )
            res = self._run_child(code)
            self.assertEqual(res.returncode, 0, f"stdout={res.stdout!r} stderr={res.stderr!r}")
            self.assertIn("F1_JOURNAL_OK", res.stdout)

    def test_F2_setup_exception_after_sig_block_never_leaks_sigblk(self):
        """An unblocked signal (e.g. SIGUSR1/SIGALRM) interrupting `_defer_sigint()`
        setup immediately after `pthread_sigmask(SIG_BLOCK, to_block)` returns MUST
        unblock `{SIGINT, SIGTERM}` instead of leaking `SigBlk=0x4002`."""
        code = (
            "import os, signal\n"
            "from packages.spine.operations import beat_watch as bw\n"
            "def on_usr1(_s, _f):\n"
            "    raise RuntimeError('watchdog SIGUSR1 during setup')\n"
            "signal.signal(signal.SIGUSR1, on_usr1)\n"
            "before_mask = signal.pthread_sigmask(signal.SIG_BLOCK, set())\n"
            "before_int = signal.getsignal(signal.SIGINT)\n"
            "real_sigmask = signal.pthread_sigmask\n"
            "fired = False\n"
            "def sigmask_then_usr1(how, mask):\n"
            "    global fired\n"
            "    prev = real_sigmask(how, mask)\n"
            "    if how == signal.SIG_BLOCK and mask and not fired:\n"
            "        fired = True\n"
            "        os.kill(os.getpid(), signal.SIGUSR1)\n"
            "    return prev\n"
            "signal.pthread_sigmask = sigmask_then_usr1\n"
            "caught = False\n"
            "try:\n"
            "    try:\n"
            "        with bw._defer_sigint():\n"
            "            pass\n"
            "    except RuntimeError as exc:\n"
            "        caught = 'watchdog SIGUSR1' in str(exc)\n"
            "finally:\n"
            "    signal.pthread_sigmask = real_sigmask\n"
            "after_mask = signal.pthread_sigmask(signal.SIG_BLOCK, set())\n"
            "after_int = signal.getsignal(signal.SIGINT)\n"
            "assert caught is True\n"
            "assert after_mask == before_mask, f'SigBlk leaked after setup interrupt: {after_mask!r}'\n"
            "assert after_int is before_int, f'SIGINT handler leaked: {after_int!r}'\n"
            "print('F2_MASK_OK')\n"
        )
        res = self._run_child(code)
        self.assertEqual(res.returncode, 0, f"stdout={res.stdout!r} stderr={res.stderr!r}")
        self.assertIn("F2_MASK_OK", res.stdout)

    def test_F2_setup_sigterm_between_signal_and_append_never_leaks_capture_handler(self):
        """A raising SIGTERM arriving right after `signal.signal(SIGINT, _capture)`
        returns (before `installed.append(SIGINT)` runs) MUST NOT leave SIGINT
        permanently stuck on `_capture`."""
        code = (
            "import os, signal\n"
            "from packages.spine.operations import beat_watch as bw\n"
            "def on_term(_s, _f):\n"
            "    raise SystemExit(143)\n"
            "signal.signal(signal.SIGTERM, on_term)\n"
            "before_int = signal.getsignal(signal.SIGINT)\n"
            "before_mask = signal.pthread_sigmask(signal.SIG_BLOCK, set())\n"
            "real_signal = signal.signal\n"
            "fired = False\n"
            "def signal_then_sigterm(sig, handler):\n"
            "    global fired\n"
            "    prev = real_signal(sig, handler)\n"
            "    if sig == signal.SIGINT and not fired:\n"
            "        fired = True\n"
            "        os.kill(os.getpid(), signal.SIGTERM)\n"
            "    return prev\n"
            "signal.signal = signal_then_sigterm\n"
            "caught = False\n"
            "try:\n"
            "    try:\n"
            "        with bw._defer_sigint():\n"
            "            pass\n"
            "    except SystemExit as exc:\n"
            "        caught = exc.code == 143\n"
            "finally:\n"
            "    signal.signal = real_signal\n"
            "after_int = signal.getsignal(signal.SIGINT)\n"
            "after_term = signal.getsignal(signal.SIGTERM)\n"
            "after_mask = signal.pthread_sigmask(signal.SIG_BLOCK, set())\n"
            "assert caught is True\n"
            "assert after_int is before_int, f'SIGINT handler leaked as _capture: {after_int!r}'\n"
            "assert after_term is on_term, f'SIGTERM handler leaked: {after_term!r}'\n"
            "assert after_mask == before_mask, f'SigBlk leaked: {after_mask!r}'\n"
            "print('F2_HANDLER_OK')\n"
        )
        res = self._run_child(code)
        self.assertEqual(res.returncode, 0, f"stdout={res.stdout!r} stderr={res.stderr!r}")
        self.assertIn("F2_HANDLER_OK", res.stdout)


if __name__ == "__main__":
    unittest.main()
