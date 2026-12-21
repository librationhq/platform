"""Adversarial R2 witness tests for PR #3806 (`299ea87de159e4bfe109e22f132ed10eb7bd533f`).

Proves a blocking defect (and regression from `main@24ca931d`) in
`packages/spine/operations/beat_watch.py` (`_defer_sigint`):

  Because `_cleanup()` calls `pthread_sigmask(SIG_UNBLOCK, to_unblock)` BEFORE
  `_restore_handlers(list(reversed(installed)))`, every pending `SIGINT`/`SIGTERM`
  is drained out of the kernel into the local `deferred` list via `_capture`
  before handler restoration completes. Yet `_cleanup()` is called bare in both
  exit paths (`finally:` at L474 and setup `except BaseException:` at L469),
  without guarding `_replay_deferred(...)` in a `finally:` block:
    - Arm 1 (body-exit `finally:`, regression from `main@24ca931d`): when a
      deferred `SIGTERM` (or `SIGINT`) arrives during `Journal.append()` /
      `_defer_sigint()` and a fresh `SIGINT` (or `SIGTERM`) or unblocked
      `SIGUSR1` fires during `_restore_handlers`, `_cleanup()` raises out of
      `finally:` and permanently swallows the deferred signal already drained
      from the kernel.
    - Arm 2 (setup-abort `except BaseException:`): when `SIGINT` arrives while
      blocked after `signal.signal(SIGINT, _capture)` and setup aborts via an
      unblocked `SIGUSR1` or a failing second `signal.signal(...)` call,
      `_cleanup()` drains `SIGINT` into `deferred` and `raise` discards it
      without ever replaying `previous[SIGINT]`.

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
class BeatWatchSigmaskR2Attack3806Tests(unittest.TestCase):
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

    def test_R2_F1a_fresh_sigint_during_restore_must_not_swallow_deferred_sigterm_in_journal_append(self):
        """Regression from main@24ca931d: SIGTERM deferred during Journal.append()
        must still run its callable handler even if a fresh SIGINT arrives right
        after SIGINT is restored inside _cleanup()."""
        with tempfile.TemporaryDirectory(prefix="bw-r2-attack-f1a-") as td:
            cfg_raw = dict(
                observer_id="fictional-attack-r2-f1a",
                tenant_id="00000000-0000-4000-8000-0000a1a0f092",
                configured_generation="fictional-gen-1",
                enabled=True,
                expected_since="2026-01-01T00:00:00+00:00",
                mode="observation_only",
                state_dir=td,
                policy=dict(
                    policy_id="fictional-r2-v1",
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
                "import pathlib, signal, threading\n"
                "from packages.spine.operations import beat_watch as bw\n"
                f"cfg = bw.load_config({str(cfg_path)!r})\n"
                "stopped = False\n"
                "def on_term(_s, _f):\n"
                "    global stopped\n"
                "    stopped = True\n"
                "signal.signal(signal.SIGINT, signal.default_int_handler)\n"
                "signal.signal(signal.SIGTERM, on_term)\n"
                "before_mask = signal.pthread_sigmask(signal.SIG_BLOCK, set())\n"
                "real_signal = signal.signal\n"
                "calls = 0\n"
                "def hook_signal(sig, handler):\n"
                "    global calls\n"
                "    calls += 1\n"
                "    prev = real_signal(sig, handler)\n"
                "    # Calls 1..2 install _capture; calls 3..4 restore handlers.\n"
                "    # Fire a fresh SIGINT immediately after SIGINT is restored.\n"
                "    if calls >= 3 and sig == signal.SIGINT:\n"
                "        signal.pthread_kill(threading.get_ident(), signal.SIGINT)\n"
                "    return prev\n"
                "j = bw.Journal(cfg)\n"
                "real_conn = j.conn\n"
                "class DeferTermConn:\n"
                "    def __getattr__(self, name):\n"
                "        return getattr(real_conn, name)\n"
                "    def execute(self, sql, *args):\n"
                "        res = real_conn.execute(sql, *args)\n"
                "        if sql.startswith('INSERT'):\n"
                "            signal.pthread_kill(threading.get_ident(), signal.SIGTERM)\n"
                "        return res\n"
                "j.conn = DeferTermConn()\n"
                "signal.signal = hook_signal\n"
                "ki_caught = False\n"
                "try:\n"
                "    try:\n"
                "        j.append([('run_start', {'run_id': 'run-r2-f1a', 'config': cfg.snapshot()})])\n"
                "    except KeyboardInterrupt:\n"
                "        ki_caught = True\n"
                "finally:\n"
                "    signal.signal = real_signal\n"
                "    real_conn.close()\n"
                "assert ki_caught is True, 'fresh SIGINT KeyboardInterrupt not raised'\n"
                "assert stopped is True, 'deferred SIGTERM silently swallowed during _cleanup()'\n"
                "assert signal.pthread_sigmask(signal.SIG_BLOCK, set()) == before_mask\n"
                "assert signal.getsignal(signal.SIGINT) is signal.default_int_handler\n"
                "assert signal.getsignal(signal.SIGTERM) is on_term\n"
                f"assert not (pathlib.Path({td!r}) / 'journal.sqlite-journal').exists()\n"
                "ro = bw.Journal(cfg, readonly=True)\n"
                "try:\n"
                "    assert [r['run_id'] for r in ro.export()['runs']] == ['run-r2-f1a']\n"
                "finally:\n"
                "    ro.close()\n"
                "print('R2_F1A_OK')\n"
            )
            res = self._run_child(code)
            self.assertEqual(res.returncode, 0, f"stdout={res.stdout!r} stderr={res.stderr!r}")
            self.assertIn("R2_F1A_OK", res.stdout)

    def test_R2_F1b_fresh_sigterm_during_restore_must_not_swallow_deferred_sigint(self):
        """Regression from main@24ca931d: SIGINT deferred during _defer_sigint()
        must still run its callable handler when a fresh raising SIGTERM arrives
        immediately after SIGTERM is restored inside _cleanup()."""
        code = (
            "import signal, threading\n"
            "from packages.spine.operations import beat_watch as bw\n"
            "int_ran = False\n"
            "def on_int(_s, _f):\n"
            "    global int_ran\n"
            "    int_ran = True\n"
            "def on_term(_s, _f):\n"
            "    raise SystemExit(143)\n"
            "signal.signal(signal.SIGINT, on_int)\n"
            "signal.signal(signal.SIGTERM, on_term)\n"
            "before_mask = signal.pthread_sigmask(signal.SIG_BLOCK, set())\n"
            "real_signal = signal.signal\n"
            "calls = 0\n"
            "def hook_signal(sig, handler):\n"
            "    global calls\n"
            "    calls += 1\n"
            "    prev = real_signal(sig, handler)\n"
            "    if calls >= 3 and sig == signal.SIGTERM:\n"
            "        signal.pthread_kill(threading.get_ident(), signal.SIGTERM)\n"
            "    return prev\n"
            "signal.signal = hook_signal\n"
            "se_caught = False\n"
            "try:\n"
            "    try:\n"
            "        with bw._defer_sigint():\n"
            "            signal.pthread_kill(threading.get_ident(), signal.SIGINT)\n"
            "    except SystemExit as exc:\n"
            "        se_caught = exc.code == 143\n"
            "finally:\n"
            "    signal.signal = real_signal\n"
            "assert se_caught is True, 'fresh SIGTERM SystemExit not raised'\n"
            "assert int_ran is True, 'deferred SIGINT silently swallowed during _cleanup()'\n"
            "assert signal.pthread_sigmask(signal.SIG_BLOCK, set()) == before_mask\n"
            "assert signal.getsignal(signal.SIGINT) is on_int\n"
            "assert signal.getsignal(signal.SIGTERM) is on_term\n"
            "print('R2_F1B_OK')\n"
        )
        res = self._run_child(code)
        self.assertEqual(res.returncode, 0, f"stdout={res.stdout!r} stderr={res.stderr!r}")
        self.assertIn("R2_F1B_OK", res.stdout)

    def test_R2_F1c_restore_watchdog_sigusr1_must_not_swallow_deferred_sigterm(self):
        """An unblocked signal (e.g. SIGUSR1) raising during _restore_handlers
        must still flush any deferred SIGTERM already drained by SIG_UNBLOCK."""
        code = (
            "import signal, threading\n"
            "from packages.spine.operations import beat_watch as bw\n"
            "stopped = False\n"
            "def on_term(_s, _f):\n"
            "    global stopped\n"
            "    stopped = True\n"
            "def on_usr1(_s, _f):\n"
            "    raise RuntimeError('watchdog SIGUSR1 during restore')\n"
            "signal.signal(signal.SIGINT, signal.default_int_handler)\n"
            "signal.signal(signal.SIGTERM, on_term)\n"
            "signal.signal(signal.SIGUSR1, on_usr1)\n"
            "before_mask = signal.pthread_sigmask(signal.SIG_BLOCK, set())\n"
            "real_signal = signal.signal\n"
            "calls = 0\n"
            "def hook_signal(sig, handler):\n"
            "    global calls\n"
            "    calls += 1\n"
            "    prev = real_signal(sig, handler)\n"
            "    if calls == 3:\n"
            "        signal.pthread_kill(threading.get_ident(), signal.SIGUSR1)\n"
            "    return prev\n"
            "signal.signal = hook_signal\n"
            "usr1_caught = False\n"
            "try:\n"
            "    try:\n"
            "        with bw._defer_sigint():\n"
            "            signal.pthread_kill(threading.get_ident(), signal.SIGTERM)\n"
            "    except RuntimeError as exc:\n"
            "        usr1_caught = 'watchdog SIGUSR1' in str(exc)\n"
            "finally:\n"
            "    signal.signal = real_signal\n"
            "assert usr1_caught is True\n"
            "assert stopped is True, 'deferred SIGTERM swallowed when SIGUSR1 interrupted restore'\n"
            "assert signal.pthread_sigmask(signal.SIG_BLOCK, set()) == before_mask\n"
            "assert signal.getsignal(signal.SIGINT) is signal.default_int_handler\n"
            "assert signal.getsignal(signal.SIGTERM) is on_term\n"
            "print('R2_F1C_OK')\n"
        )
        res = self._run_child(code)
        self.assertEqual(res.returncode, 0, f"stdout={res.stdout!r} stderr={res.stderr!r}")
        self.assertIn("R2_F1C_OK", res.stdout)

    def test_R2_F1d_setup_abort_must_not_swallow_pending_sigint(self):
        """When SIGINT arrives while blocked after signal.signal(SIGINT, _capture)
        and setup aborts (via unblocked SIGUSR1 or a failing 2nd signal.signal call),
        _cleanup() drains SIGINT into deferred and MUST flush it rather than discarding it."""
        code = (
            "import signal, threading\n"
            "from packages.spine.operations import beat_watch as bw\n"
            "\n"
            "# Leg 1: default_int_handler + SIGUSR1 watchdog during setup\n"
            "def on_usr1(_s, _f):\n"
            "    raise RuntimeError('watchdog SIGUSR1 during setup')\n"
            "signal.signal(signal.SIGINT, signal.default_int_handler)\n"
            "signal.signal(signal.SIGTERM, lambda _s, _f: None)\n"
            "signal.signal(signal.SIGUSR1, on_usr1)\n"
            "before_mask = signal.pthread_sigmask(signal.SIG_BLOCK, set())\n"
            "real_signal = signal.signal\n"
            "fired = False\n"
            "def hook_setup_usr1(sig, handler):\n"
            "    global fired\n"
            "    prev = real_signal(sig, handler)\n"
            "    if sig == signal.SIGINT and not fired:\n"
            "        fired = True\n"
            "        signal.pthread_kill(threading.get_ident(), signal.SIGINT)\n"
            "        signal.pthread_kill(threading.get_ident(), signal.SIGUSR1)\n"
            "    return prev\n"
            "signal.signal = hook_setup_usr1\n"
            "ki_caught = False\n"
            "try:\n"
            "    try:\n"
            "        with bw._defer_sigint():\n"
            "            pass\n"
            "    except KeyboardInterrupt:\n"
            "        ki_caught = True\n"
            "    except RuntimeError:\n"
            "        pass\n"
            "finally:\n"
            "    signal.signal = real_signal\n"
            "assert ki_caught is True, 'default SIGINT KeyboardInterrupt swallowed during setup abort'\n"
            "assert signal.pthread_sigmask(signal.SIG_BLOCK, set()) == before_mask\n"
            "assert signal.getsignal(signal.SIGINT) is signal.default_int_handler\n"
            "\n"
            "# Leg 2: callable SIGINT + OSError on 2nd signal.signal install\n"
            "int_ran = False\n"
            "def on_int(_s, _f):\n"
            "    global int_ran\n"
            "    int_ran = True\n"
            "signal.signal(signal.SIGINT, on_int)\n"
            "calls = 0\n"
            "def hook_setup_oserr(sig, handler):\n"
            "    global calls\n"
            "    calls += 1\n"
            "    if calls == 2:\n"
            "        signal.pthread_kill(threading.get_ident(), signal.SIGINT)\n"
            "        raise OSError('injected signal.signal failure on SIGTERM')\n"
            "    return real_signal(sig, handler)\n"
            "signal.signal = hook_setup_oserr\n"
            "oserr_caught = False\n"
            "try:\n"
            "    try:\n"
            "        with bw._defer_sigint():\n"
            "            pass\n"
            "    except OSError:\n"
            "        oserr_caught = True\n"
            "finally:\n"
            "    signal.signal = real_signal\n"
            "assert oserr_caught is True\n"
            "assert int_ran is True, 'callable SIGINT swallowed when 2nd signal.signal raised'\n"
            "assert signal.pthread_sigmask(signal.SIG_BLOCK, set()) == before_mask\n"
            "assert signal.getsignal(signal.SIGINT) is on_int\n"
            "print('R2_F1D_OK')\n"
        )
        res = self._run_child(code)
        self.assertEqual(res.returncode, 0, f"stdout={res.stdout!r} stderr={res.stderr!r}")
        self.assertIn("R2_F1D_OK", res.stdout)


if __name__ == "__main__":
    unittest.main()
