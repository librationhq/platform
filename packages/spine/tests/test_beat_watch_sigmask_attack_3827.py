"""Adversarial witness tests for PR #3827 (`c34182ebdc257492a154e08723196166fba4bd8c`).

Proves three blocking defects in `packages/spine/operations/beat_watch.py` (`_defer_sigint`):

  F1 (multithreaded `os.kill` bypasses `_cleanup()`'s per-thread `SIG_BLOCK`, leaking
     `_capture` permanently):
     In `_cleanup()` (L442-453), re-blocking `drain_set` via `pthread_sigmask(SIG_BLOCK, ...)`
     only blocks signals on the main thread. Under multithreaded `os.kill` delivery (the exact
     threat model PR #3827 targets), a single process-directed `os.kill(pid, SIGTERM)` arriving
     after `SIGTERM` is restored (L451) and before `_signal.signal(SIGINT, ...)` executes (L453)
     is routed by the kernel to any unblocked background thread, tripping CPython's main-thread
     `eval_breaker`. The pure-Python `signal.signal` wrapper at L453 hits `RESUME`/`_enum_to_int`
     checkpoints and raises `on_term()` before `_signal.signal` runs, permanently leaving
     `SIGINT` stuck on `_capture` (swallowing all future `SIGINT` deliveries).

  F2 (single-threaded setup-abort `installed.append(sig)` before `signal.signal(sig, _capture)`
     at L487-488 pollutes `drain_set` and runs user handlers prematurely):
     Because L487 appends `sig` to `installed` before L488 calls `signal.signal(sig, _capture)`,
     when setup aborts before `_signal.signal` executes (e.g. an unblocked `SIGUSR1` watchdog at
     `signal.signal` entry), `_cleanup()` computes `drain_set = to_unblock & set(installed)`
     including a signal still bound to its caller handler (NOT `_capture`):
       - Arm 2a: on iter 2 (`SIGTERM`), L441 `SIG_UNBLOCK(drain_set)` invokes the caller's
         `SIGTERM` handler while `SIGINT` is still bound to `_capture`, and L453 then clobbers
         any `SIGINT` handler installed by the caller's `SIGTERM` handler.
       - Arm 2b: on iter 1 (`SIGINT`, default `SIGTERM=SIG_DFL`), L441 `SIG_UNBLOCK({SIGINT})`
         invokes the caller's `SIGINT` handler while `SIGTERM` is still blocked in `SigBlk`.

  F3 (single-threaded `SigBlk` & `_capture` leaks on exit unwind):
     - Arm 3a: `_cleanup()` is a nested Python function called at L499 (and L491) with an
       unguarded `RESUME 0` signal checkpoint before its `try/finally` begins. A single
       unblocked watchdog signal (`SIGUSR1`/`SIGALRM`) arriving as `_defer_sigint()` enters
       its exit `finally:` aborts `_cleanup()` before any cleanup runs, permanently leaking
       both `SigBlk={SIGINT, SIGTERM}` (`0x4002`) AND both `_capture` handlers.
     - Arm 3b: In the default `beat_watch.py` configuration (`SIGINT=default_int_handler`,
       `SIGTERM=SIG_DFL`), L442 (`if len(installed) > 1:`) skips re-blocking `SIGINT` after
       L441 drains it, leaving `SIGINT` unblocked and armed while `SIGTERM` remains blocked
       at L455-460; two `SIGINT` deliveries (or two multithreaded `os.kill` deliveries when
       `len(installed) == 2`) abort both pure-Python `signal.pthread_sigmask` calls at L457
       and L459 before C `_signal.pthread_sigmask` executes, permanently leaking `SigBlk`.

Zero-DB, deterministic by construction (no timing loops, zero mocks of `signal.signal` or
`pthread_sigmask`), fictional data only.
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
class BeatWatchSigmaskAttack3827Tests(unittest.TestCase):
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
                policy_id="fictional-3827-v1",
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

    def test_F1a_multithreaded_os_kill_sigterm_during_journal_append_restore_never_leaks_capture(self):
        """With a background thread and zero mocks, a single process-directed
        os.kill(pid, SIGTERM) arriving during Journal.append()'s handler
        restoration must NOT bypass per-thread SIG_BLOCK and permanently leave
        SIGINT stuck on _capture."""
        with tempfile.TemporaryDirectory(prefix="bw-3827-f1a-") as td:
            cfg_path = self._make_config(
                td,
                observer_id="fictional-attack-3827-f1a",
                tenant_id="00000000-0000-4000-8000-0000a1a0f101",
            )
            code = (
                "import os, pathlib, select, signal, sys, threading\n"
                "from packages.spine.operations import beat_watch as bw\n"
                f"cfg = bw.load_config({str(cfg_path)!r})\n"
                "r_fd, w_fd = os.pipe()\n"
                "os.set_blocking(r_fd, False)\n"
                "os.set_blocking(w_fd, False)\n"
                "signal.set_wakeup_fd(w_fd, warn_on_full_buffer=False)\n"
                "stop = threading.Event()\n"
                "ready = threading.Event()\n"
                "def bg():\n"
                "    ready.set()\n"
                "    stop.wait()\n"
                "t = threading.Thread(target=bg, daemon=True)\n"
                "t.start()\n"
                "ready.wait()\n"
                "def on_term(_s, _f):\n"
                "    raise SystemExit(143)\n"
                "signal.signal(signal.SIGINT, signal.default_int_handler)\n"
                "signal.signal(signal.SIGTERM, on_term)\n"
                "before_mask = signal.pthread_sigmask(signal.SIG_BLOCK, set())\n"
                "in_exit = False\n"
                "fired = None\n"
                "def wait_sig(target_sig):\n"
                "    want = int(target_sig)\n"
                "    seen = bytearray()\n"
                "    while want not in seen:\n"
                "        r, _, _ = select.select([r_fd], [], [], 5.0)\n"
                "        assert r, f'wakeup fd timed out waiting for {target_sig!r}'\n"
                "        seen.extend(os.read(r_fd, 64))\n"
                "def tracer(frame, event, arg):\n"
                "    global fired\n"
                "    if in_exit and fired is None and event == 'call' and frame.f_code.co_name == 'signal':\n"
                "        sig_arg = frame.f_locals.get('signalnum')\n"
                "        if sig_arg == signal.SIGINT and signal.getsignal(signal.SIGTERM) is on_term:\n"
                "            fired = 'SIGTERM'\n"
                "            os.kill(os.getpid(), signal.SIGTERM)\n"
                "            wait_sig(signal.SIGTERM)\n"
                "        elif sig_arg == signal.SIGTERM and signal.getsignal(signal.SIGINT) is signal.default_int_handler:\n"
                "            fired = 'SIGINT'\n"
                "            os.kill(os.getpid(), signal.SIGINT)\n"
                "            wait_sig(signal.SIGINT)\n"
                "    return tracer\n"
                "j = bw.Journal(cfg)\n"
                "real_conn = j.conn\n"
                "class MarkCommitConn:\n"
                "    def __getattr__(self, name):\n"
                "        return getattr(real_conn, name)\n"
                "    def execute(self, sql, *args):\n"
                "        global in_exit\n"
                "        res = real_conn.execute(sql, *args)\n"
                "        if sql == 'COMMIT':\n"
                "            in_exit = True\n"
                "        return res\n"
                "j.conn = MarkCommitConn()\n"
                "caught = None\n"
                "sys.settrace(tracer)\n"
                "try:\n"
                "    try:\n"
                "        j.append([('run_start', {'run_id': 'run-3827-f1a', 'config': cfg.snapshot()})])\n"
                "    except (SystemExit, KeyboardInterrupt) as exc:\n"
                "        caught = type(exc).__name__\n"
                "finally:\n"
                "    sys.settrace(None)\n"
                "    signal.set_wakeup_fd(-1)\n"
                "    os.close(r_fd)\n"
                "    os.close(w_fd)\n"
                "    stop.set()\n"
                "    t.join(timeout=5)\n"
                "    real_conn.close()\n"
                "assert fired in ('SIGTERM', 'SIGINT'), f'trigger never fired: {fired!r}'\n"
                "assert caught in ('SystemExit', 'KeyboardInterrupt'), f'signal not raised: {caught!r}'\n"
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
                "    assert [r['run_id'] for r in ro.export()['runs']] == ['run-3827-f1a']\n"
                "finally:\n"
                "    ro.close()\n"
                "print('F1A_OK')\n"
            )
            res = self._run_child(code)
            self.assertEqual(res.returncode, 0, f"stdout={res.stdout!r} stderr={res.stderr!r}")
            self.assertIn("F1A_OK", res.stdout)

    def test_F1b_multithreaded_deferred_sigint_plus_os_kill_sigterm_preserves_future_sigint(self):
        """When SIGINT is deferred during Journal.append() in a multithreaded
        process and os.kill(pid, SIGTERM) arrives during handler restoration,
        both the deferred SIGINT and all subsequent SIGINTs must run on_int."""
        with tempfile.TemporaryDirectory(prefix="bw-3827-f1b-") as td:
            cfg_path = self._make_config(
                td,
                observer_id="fictional-attack-3827-f1b",
                tenant_id="00000000-0000-4000-8000-0000a1a0f102",
            )
            code = (
                "import os, pathlib, select, signal, sys, threading\n"
                "from packages.spine.operations import beat_watch as bw\n"
                f"cfg = bw.load_config({str(cfg_path)!r})\n"
                "r_fd, w_fd = os.pipe()\n"
                "os.set_blocking(r_fd, False)\n"
                "os.set_blocking(w_fd, False)\n"
                "signal.set_wakeup_fd(w_fd, warn_on_full_buffer=False)\n"
                "stop = threading.Event()\n"
                "ready = threading.Event()\n"
                "def bg():\n"
                "    ready.set()\n"
                "    stop.wait()\n"
                "t = threading.Thread(target=bg, daemon=True)\n"
                "t.start()\n"
                "ready.wait()\n"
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
                "def wait_term():\n"
                "    want = int(signal.SIGTERM)\n"
                "    seen = bytearray()\n"
                "    while want not in seen:\n"
                "        r, _, _ = select.select([r_fd], [], [], 5.0)\n"
                "        assert r, 'wakeup fd timed out waiting for SIGTERM'\n"
                "        seen.extend(os.read(r_fd, 64))\n"
                "def tracer(frame, event, arg):\n"
                "    global fired\n"
                "    if in_exit and not fired and event == 'call' and frame.f_code.co_name == 'signal':\n"
                "        if frame.f_locals.get('signalnum') == signal.SIGINT and signal.getsignal(signal.SIGTERM) is on_term:\n"
                "            fired = True\n"
                "            os.kill(os.getpid(), signal.SIGTERM)\n"
                "            wait_term()\n"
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
                "        j.append([('run_start', {'run_id': 'run-3827-f1b', 'config': cfg.snapshot()})])\n"
                "    except SystemExit as exc:\n"
                "        se_caught = exc.code == 143\n"
                "finally:\n"
                "    sys.settrace(None)\n"
                "    signal.set_wakeup_fd(-1)\n"
                "    os.close(r_fd)\n"
                "    os.close(w_fd)\n"
                "    stop.set()\n"
                "    t.join(timeout=5)\n"
                "    real_conn.close()\n"
                "assert fired is True, 'SIGTERM trigger never fired'\n"
                "assert se_caught is True, 'SIGTERM SystemExit not raised'\n"
                "assert signal.pthread_sigmask(signal.SIG_BLOCK, set()) == before_mask\n"
                "after_int = signal.getsignal(signal.SIGINT)\n"
                "assert after_int is on_int, f'SIGINT permanently leaked as {after_int!r}'\n"
                "assert len(int_hits) >= 1, f'deferred SIGINT dropped: {int_hits!r}'\n"
                "before_next = len(int_hits)\n"
                "signal.pthread_kill(threading.get_ident(), signal.SIGINT)\n"
                "for _ in range(10):\n"
                "    pass\n"
                "assert len(int_hits) == before_next + 1, f'subsequent SIGINT swallowed: {int_hits!r}'\n"
                f"assert not (pathlib.Path({td!r}) / 'journal.sqlite-journal').exists()\n"
                "print('F1B_OK')\n"
            )
            res = self._run_child(code)
            self.assertEqual(res.returncode, 0, f"stdout={res.stdout!r} stderr={res.stderr!r}")
            self.assertIn("F1B_OK", res.stdout)

    def test_F2a_single_threaded_setup_abort_never_runs_uninstalled_sigterm_while_sigint_is_capture(self):
        """Single-threaded, zero mocks: when setup aborts before SIGTERM is
        bound to _capture (iter 2), _cleanup() must NOT unblock SIGTERM in
        drain_set before restoring SIGINT — otherwise the caller's SIGTERM
        handler executes with SIGINT stuck on _capture and any SIGINT handler
        installed by it is clobbered."""
        code = (
            "import signal, sys, threading\n"
            "from packages.spine.operations import beat_watch as bw\n"
            "def force_quit(_s, _f):\n"
            "    raise SystemExit(99)\n"
            "seen_sigint_in_on_term = None\n"
            "def on_term(_s, _f):\n"
            "    global seen_sigint_in_on_term\n"
            "    seen_sigint_in_on_term = signal.getsignal(signal.SIGINT)\n"
            "    signal.signal(signal.SIGINT, force_quit)\n"
            "def on_usr1(_s, _f):\n"
            "    raise RuntimeError('watchdog SIGUSR1 during setup')\n"
            "signal.signal(signal.SIGINT, signal.default_int_handler)\n"
            "signal.signal(signal.SIGTERM, on_term)\n"
            "signal.signal(signal.SIGUSR1, on_usr1)\n"
            "before_mask = signal.pthread_sigmask(signal.SIG_BLOCK, set())\n"
            "fired = False\n"
            "def tracer(frame, event, arg):\n"
            "    global fired\n"
            "    if not fired and event == 'call' and frame.f_code.co_name == 'signal':\n"
            "        if frame.f_locals.get('signalnum') == signal.SIGTERM and signal.getsignal(signal.SIGINT) is not signal.default_int_handler:\n"
            "            fired = True\n"
            "            signal.pthread_kill(threading.get_ident(), signal.SIGTERM)\n"
            "            signal.pthread_kill(threading.get_ident(), signal.SIGUSR1)\n"
            "    return tracer\n"
            "caught = None\n"
            "sys.settrace(tracer)\n"
            "try:\n"
            "    try:\n"
            "        with bw._defer_sigint():\n"
            "            raise AssertionError('body must not run after setup abort')\n"
            "    except RuntimeError as exc:\n"
            "        caught = str(exc)\n"
            "finally:\n"
            "    sys.settrace(None)\n"
            "assert fired is True\n"
            "assert caught == 'watchdog SIGUSR1 during setup', f'unexpected caught: {caught!r}'\n"
            "assert seen_sigint_in_on_term is signal.default_int_handler, (\n"
            "    f'on_term ran prematurely while SIGINT was bound to {seen_sigint_in_on_term!r}'\n"
            ")\n"
            "after_int = signal.getsignal(signal.SIGINT)\n"
            "assert after_int is force_quit, (\n"
            "    f'SIGTERM handler change to SIGINT was clobbered back to {after_int!r}'\n"
            ")\n"
            "assert signal.getsignal(signal.SIGTERM) is on_term\n"
            "assert signal.pthread_sigmask(signal.SIG_BLOCK, set()) == before_mask\n"
            "print('F2A_OK')\n"
        )
        res = self._run_child(code)
        self.assertEqual(res.returncode, 0, f"stdout={res.stdout!r} stderr={res.stderr!r}")
        self.assertIn("F2A_OK", res.stdout)

    def test_F2b_single_threaded_setup_abort_iter1_never_runs_sigint_while_sigterm_blocked(self):
        """Single-threaded, zero mocks, default SIGTERM=SIG_DFL: when setup
        aborts before SIGINT is bound to _capture (iter 1), _cleanup() must NOT
        unblock SIGINT alone and run the caller's SIGINT handler while SIGTERM
        is still blocked in SigBlk."""
        code = (
            "import signal, sys, threading\n"
            "from packages.spine.operations import beat_watch as bw\n"
            "mask_inside_on_int = None\n"
            "def on_int(_s, _f):\n"
            "    global mask_inside_on_int\n"
            "    mask_inside_on_int = signal.pthread_sigmask(signal.SIG_BLOCK, set())\n"
            "    raise KeyboardInterrupt('caller on_int')\n"
            "def on_usr1(_s, _f):\n"
            "    raise RuntimeError('watchdog SIGUSR1 during iter1')\n"
            "signal.signal(signal.SIGINT, on_int)\n"
            "signal.signal(signal.SIGTERM, signal.SIG_DFL)\n"
            "signal.signal(signal.SIGUSR1, on_usr1)\n"
            "before_mask = signal.pthread_sigmask(signal.SIG_BLOCK, set())\n"
            "fired = False\n"
            "def tracer(frame, event, arg):\n"
            "    global fired\n"
            "    if not fired and event == 'call' and frame.f_code.co_name == 'signal':\n"
            "        if frame.f_locals.get('signalnum') == signal.SIGINT:\n"
            "            fired = True\n"
            "            signal.pthread_kill(threading.get_ident(), signal.SIGINT)\n"
            "            signal.pthread_kill(threading.get_ident(), signal.SIGUSR1)\n"
            "    return tracer\n"
            "caught = None\n"
            "sys.settrace(tracer)\n"
            "try:\n"
            "    try:\n"
            "        with bw._defer_sigint():\n"
            "            raise AssertionError('body must not run after setup abort')\n"
            "    except (KeyboardInterrupt, RuntimeError) as exc:\n"
            "        caught = type(exc).__name__\n"
            "finally:\n"
            "    sys.settrace(None)\n"
            "assert fired is True\n"
            "assert caught in ('KeyboardInterrupt', 'RuntimeError')\n"
            "assert mask_inside_on_int == before_mask, (\n"
            "    f'on_int ran while SIGTERM was still blocked in SigBlk: {mask_inside_on_int!r}'\n"
            ")\n"
            "assert signal.pthread_sigmask(signal.SIG_BLOCK, set()) == before_mask\n"
            "assert signal.getsignal(signal.SIGINT) is on_int\n"
            "print('F2B_OK')\n"
        )
        res = self._run_child(code)
        self.assertEqual(res.returncode, 0, f"stdout={res.stdout!r} stderr={res.stderr!r}")
        self.assertIn("F2B_OK", res.stdout)

    def test_F3a_single_threaded_watchdog_at_exit_unwind_never_leaks_sigblk_or_capture(self):
        """Single-threaded, zero mocks: a single unblocked watchdog signal
        (SIGUSR1) arriving right as _defer_sigint() enters its exit unwind after
        Journal.append() COMMIT must NOT abort cleanup before try/finally and
        permanently leak SigBlk={SIGINT, SIGTERM} and _capture handlers."""
        with tempfile.TemporaryDirectory(prefix="bw-3827-f3a-") as td:
            cfg_path = self._make_config(
                td,
                observer_id="fictional-attack-3827-f3a",
                tenant_id="00000000-0000-4000-8000-0000a1a0f103",
            )
            code = (
                "import pathlib, signal, sys, threading\n"
                "from packages.spine.operations import beat_watch as bw\n"
                f"cfg = bw.load_config({str(cfg_path)!r})\n"
                "def on_term(_s, _f):\n"
                "    raise SystemExit(143)\n"
                "def on_usr1(_s, _f):\n"
                "    raise RuntimeError('watchdog SIGUSR1 at exit unwind')\n"
                "signal.signal(signal.SIGINT, signal.default_int_handler)\n"
                "signal.signal(signal.SIGTERM, on_term)\n"
                "signal.signal(signal.SIGUSR1, on_usr1)\n"
                "before_mask = signal.pthread_sigmask(signal.SIG_BLOCK, set())\n"
                "in_exit = False\n"
                "fired = False\n"
                "TOOL_ID = sys.monitoring.DEBUGGER_ID\n"
                "sys.monitoring.use_tool_id(TOOL_ID, 'attack_3827_f3a')\n"
                "bw_file = bw.__file__\n"
                "def on_call(code_obj, offset, callable_obj, arg0):\n"
                "    global fired\n"
                "    if in_exit and not fired and code_obj.co_filename == bw_file and code_obj.co_name == '_defer_sigint':\n"
                "        fired = True\n"
                "        signal.pthread_kill(threading.get_ident(), signal.SIGUSR1)\n"
                "j = bw.Journal(cfg)\n"
                "real_conn = j.conn\n"
                "class MarkCommitConn:\n"
                "    def __getattr__(self, name):\n"
                "        return getattr(real_conn, name)\n"
                "    def execute(self, sql, *args):\n"
                "        global in_exit\n"
                "        res = real_conn.execute(sql, *args)\n"
                "        if sql == 'COMMIT':\n"
                "            in_exit = True\n"
                "        return res\n"
                "j.conn = MarkCommitConn()\n"
                "sys.monitoring.register_callback(TOOL_ID, sys.monitoring.events.CALL, on_call)\n"
                "sys.monitoring.set_events(TOOL_ID, sys.monitoring.events.CALL)\n"
                "caught = None\n"
                "try:\n"
                "    try:\n"
                "        j.append([('run_start', {'run_id': 'run-3827-f3a', 'config': cfg.snapshot()})])\n"
                "    except RuntimeError as exc:\n"
                "        caught = str(exc)\n"
                "finally:\n"
                "    sys.monitoring.set_events(TOOL_ID, 0)\n"
                "    sys.monitoring.register_callback(TOOL_ID, sys.monitoring.events.CALL, None)\n"
                "    sys.monitoring.free_tool_id(TOOL_ID)\n"
                "    real_conn.close()\n"
                "after_mask = signal.pthread_sigmask(signal.SIG_BLOCK, set())\n"
                "after_int = signal.getsignal(signal.SIGINT)\n"
                "after_term = signal.getsignal(signal.SIGTERM)\n"
                "assert fired is True\n"
                "assert caught == 'watchdog SIGUSR1 at exit unwind', f'unexpected caught: {caught!r}'\n"
                "assert after_mask == before_mask, f'SigBlk permanently leaked: {after_mask!r}'\n"
                "assert after_int is signal.default_int_handler, f'SIGINT permanently leaked as {after_int!r}'\n"
                "assert after_term is on_term, f'SIGTERM permanently leaked as {after_term!r}'\n"
                f"assert not (pathlib.Path({td!r}) / 'journal.sqlite-journal').exists()\n"
                "print('F3A_OK')\n"
            )
            res = self._run_child(code)
            self.assertEqual(res.returncode, 0, f"stdout={res.stdout!r} stderr={res.stderr!r}")
            self.assertIn("F3A_OK", res.stdout)

    def test_F3b_default_sigdfl_sigterm_double_sigint_during_final_unblock_never_leaks_sigterm(self):
        """Zero mocks: (Leg 1, single-threaded default SIGTERM=SIG_DFL) two
        SIGINT deliveries while SIGINT is restored and SIGTERM is still blocked
        must NOT leak SIGTERM in SigBlk; (Leg 2, multithreaded callable SIGTERM)
        two os.kill(SIGTERM) deliveries at final SIG_UNBLOCK must NOT leak
        {SIGINT, SIGTERM} in SigBlk."""
        code = (
            "import os, select, signal, sys, threading\n"
            "from packages.spine.operations import beat_watch as bw\n"
            "# Leg 1: single-threaded default beat_watch config (SIGINT callable, SIGTERM SIG_DFL)\n"
            "signal.signal(signal.SIGINT, signal.default_int_handler)\n"
            "signal.signal(signal.SIGTERM, signal.SIG_DFL)\n"
            "before_mask = signal.pthread_sigmask(signal.SIG_BLOCK, set())\n"
            "in_exit = False\n"
            "sent = 0\n"
            "TOOL_ID = sys.monitoring.DEBUGGER_ID\n"
            "sys.monitoring.use_tool_id(TOOL_ID, 'attack_3827_f3b')\n"
            "bw_file = bw.__file__\n"
            "def on_call_leg1(code_obj, offset, callable_obj, arg0):\n"
            "    global sent\n"
            "    if (in_exit and sent < 2 and code_obj.co_filename == bw_file\n"
            "            and callable_obj is signal.pthread_sigmask\n"
            "            and signal.getsignal(signal.SIGINT) is signal.default_int_handler):\n"
            "        cur = signal.pthread_sigmask(signal.SIG_BLOCK, set())\n"
            "        if signal.SIGTERM in cur and signal.SIGINT not in cur:\n"
            "            sent += 1\n"
            "            signal.pthread_kill(threading.get_ident(), signal.SIGINT)\n"
            "sys.monitoring.register_callback(TOOL_ID, sys.monitoring.events.CALL, on_call_leg1)\n"
            "sys.monitoring.set_events(TOOL_ID, sys.monitoring.events.CALL)\n"
            "try:\n"
            "    try:\n"
            "        with bw._defer_sigint():\n"
            "            in_exit = True\n"
            "    except KeyboardInterrupt:\n"
            "        pass\n"
            "finally:\n"
            "    sys.monitoring.set_events(TOOL_ID, 0)\n"
            "    sys.monitoring.register_callback(TOOL_ID, sys.monitoring.events.CALL, None)\n"
            "after_mask_1 = signal.pthread_sigmask(signal.SIG_BLOCK, set())\n"
            "assert after_mask_1 == before_mask, f'Leg 1: SIGTERM permanently leaked in SigBlk: {after_mask_1!r}'\n"
            "assert signal.getsignal(signal.SIGINT) is signal.default_int_handler\n"
            "assert signal.getsignal(signal.SIGTERM) == signal.SIG_DFL\n"
            "\n"
            "# Leg 2: multithreaded callable SIGINT + SIGTERM; two os.kill(SIGTERM) at final SIG_UNBLOCK\n"
            "r_fd, w_fd = os.pipe()\n"
            "os.set_blocking(r_fd, False)\n"
            "os.set_blocking(w_fd, False)\n"
            "signal.set_wakeup_fd(w_fd, warn_on_full_buffer=False)\n"
            "stop = threading.Event()\n"
            "ready = threading.Event()\n"
            "def bg():\n"
            "    ready.set()\n"
            "    stop.wait()\n"
            "t = threading.Thread(target=bg, daemon=True)\n"
            "t.start()\n"
            "ready.wait()\n"
            "def on_term(_s, _f):\n"
            "    raise SystemExit(143)\n"
            "signal.signal(signal.SIGTERM, on_term)\n"
            "in_exit = False\n"
            "sent2 = 0\n"
            "def wait_term():\n"
            "    want = int(signal.SIGTERM)\n"
            "    seen = bytearray()\n"
            "    while want not in seen:\n"
            "        r, _, _ = select.select([r_fd], [], [], 5.0)\n"
            "        assert r, 'wakeup fd timed out waiting for SIGTERM'\n"
            "        seen.extend(os.read(r_fd, 64))\n"
            "def on_call_leg2(code_obj, offset, callable_obj, arg0):\n"
            "    global sent2\n"
            "    if (in_exit and sent2 < 2 and code_obj.co_filename == bw_file\n"
            "            and callable_obj is signal.pthread_sigmask\n"
            "            and signal.getsignal(signal.SIGINT) is signal.default_int_handler\n"
            "            and signal.getsignal(signal.SIGTERM) is on_term):\n"
            "        cur = signal.pthread_sigmask(signal.SIG_BLOCK, set())\n"
            "        if signal.SIGTERM in cur:\n"
            "            sent2 += 1\n"
            "            os.kill(os.getpid(), signal.SIGTERM)\n"
            "            wait_term()\n"
            "sys.monitoring.register_callback(TOOL_ID, sys.monitoring.events.CALL, on_call_leg2)\n"
            "sys.monitoring.set_events(TOOL_ID, sys.monitoring.events.CALL)\n"
            "try:\n"
            "    try:\n"
            "        with bw._defer_sigint():\n"
            "            in_exit = True\n"
            "    except SystemExit:\n"
            "        pass\n"
            "finally:\n"
            "    sys.monitoring.set_events(TOOL_ID, 0)\n"
            "    sys.monitoring.register_callback(TOOL_ID, sys.monitoring.events.CALL, None)\n"
            "    sys.monitoring.free_tool_id(TOOL_ID)\n"
            "    signal.set_wakeup_fd(-1)\n"
            "    os.close(r_fd)\n"
            "    os.close(w_fd)\n"
            "    stop.set()\n"
            "    t.join(timeout=5)\n"
            "after_mask_2 = signal.pthread_sigmask(signal.SIG_BLOCK, set())\n"
            "assert after_mask_2 == before_mask, f'Leg 2: SigBlk permanently leaked: {after_mask_2!r}'\n"
            "assert signal.getsignal(signal.SIGINT) is signal.default_int_handler\n"
            "assert signal.getsignal(signal.SIGTERM) is on_term\n"
            "print('F3B_OK')\n"
        )
        res = self._run_child(code)
        self.assertEqual(res.returncode, 0, f"stdout={res.stdout!r} stderr={res.stderr!r}")
        self.assertIn("F3B_OK", res.stdout)


if __name__ == "__main__":
    unittest.main()
