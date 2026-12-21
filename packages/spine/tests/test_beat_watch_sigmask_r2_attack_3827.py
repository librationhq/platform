"""Adversarial R2 witness tests for PR #3827 (`6153ba537e36d92631e583b5f2c3a355057dee37`).

Proves three blocking defects in `packages/spine/operations/beat_watch.py` (`_defer_sigint`):

  F1 (Outer `finally:` C safety net loop `JUMP_BACKWARD` at L534-536 & L549-551 leaks
     BOTH `SigBlk={SIGINT, SIGTERM}` (`0x4002`) AND `SIGINT=_capture`):
     Both outer `finally:` safety nets iterate `for _s in reversed(to_capture):`, which
     compiles to a `JUMP_BACKWARD` eval-breaker checkpoint even when `len(to_capture) == 1`.
     When `_cleanup()` aborts at entry (the exact R1 F3a scenario the safety net was added
     to cure):
       - Arm 1a (multithreaded `Journal.append()`, `SIGINT` + `SIGTERM` callable): after
         iter 1 restores `SIGTERM` via `_c_signal.signal`, a single process-directed
         `os.kill(pid, SIGTERM)` hits `L551 JUMP_BACKWARD` and raises `SystemExit(143)` out
         of the loop — permanently leaving `SIGINT` bound to `_capture` (swallowing all
         subsequent `SIGINT`s) AND permanently leaking `SigBlk={SIGINT, SIGTERM}` (`0x4002`).
       - Arm 1b (default `beat_watch` production config: `SIGINT=default_int_handler`,
         `SIGTERM=SIG_DFL`, multithreaded `Journal.append()`): even with only 1 signal in
         `to_capture`, restoring `SIGINT` still executes `L551 JUMP_BACKWARD` before L553
         `c_pthread_sigmask(SIG_UNBLOCK, c_to_unblock)`, so a single `os.kill(pid, SIGINT)`
         permanently leaks `SigBlk={SIGINT, SIGTERM}` (`0x4002`).
       - Arm 1c (single-threaded, zero background threads; plus setup-abort mirror L533-540):
         an unblocked `SIGUSR1` at `L551`/`L536 JUMP_BACKWARD` leaks both `SIGINT=_capture`
         and `SigBlk={SIGINT, SIGTERM}`.

  F2 (Deferred `SIGTERM`/`SIGINT` drained out of the kernel is permanently swallowed after
     `SIG_UNBLOCK` — direct single-threaded regression from `main@a8855d75` — and `_capture`
     Python `RESUME 0` at L433 vaporizes drained signals):
       - Arm 2a (single-threaded, zero `SIGUSR1`, zero background threads, zero mocks):
         `SIGTERM` arrives during `Journal.append()` and is drained out of the kernel into
         local `deferred` at L454. After `_cleanup()` unblocks `{SIGINT, SIGTERM}` at L491,
         a single fresh `SIGINT` arriving during the post-unblock outer `finally:` loop
         (`L550 JUMP_BACKWARD`) or `_flush_deferred()` (`L511 RESUME 0`) raises
         `KeyboardInterrupt` and permanently swallows the deferred `SIGTERM`.
       - Arm 2b (both `SIGTERM` and `SIGINT` arrive DURING `Journal.append()`, zero fresh
         signal after exit): `SIGTERM` is captured into `deferred` via background-thread
         `os.kill` while `SIGINT` stays pending in the kernel; when `SIGUSR1` aborts
         `_cleanup()` at entry, L553 `c_pthread_sigmask(SIG_UNBLOCK, ...)` unblocks
         `SIGINT` in C without raising, and `SIGINT` immediately raises `KeyboardInterrupt`
         at L555 `_flush_deferred()` `RESUME 0` — permanently swallowing `SIGTERM`.
       - Arm 2c (single-threaded `_capture` `RESUME 0` vaporization, L433-434): because
         `_capture` is a pure-Python function with a `RESUME 0` checkpoint before
         `deferred.append(...)`, an unblocked `SIGUSR1` arriving at `_capture` entry during
         L454's drain aborts `_capture` after the kernel dequeued `SIGTERM`, permanently
         vaporizing `SIGTERM` (`stopped=False`, `sigpending() == set()`).

  F3 (Split `before_mask` TOCTOU at L437 vs L525, unconditional `L495` re-unblock clobber,
     and `L454` drain-unblock skipping `L456` re-block — direct single-threaded regressions
     from `main@a8855d75`):
       - Arm 3a (single-threaded, zero `SIGUSR1`, zero background threads): `before_mask` is
         queried at L437 and L525 discards `SIG_BLOCK`'s return value; if the caller's
         `SIGINT` handler runs between L437 and L525 and blocks `SIGTERM`, `_defer_sigint()`
         exits using stale `before_mask` and silently unblocks `SIGTERM`.
       - Arm 3b (single-threaded, zero `SIGUSR1`, zero background threads): at L491, stdlib
         `signal.pthread_sigmask(SIG_UNBLOCK, to_unblock)` unblocks `{SIGINT, SIGTERM}` in C
         and then runs `_int_to_enum`; when a pending `SIGINT` fires there and the caller's
         `on_int` intentionally blocks `SIGTERM` and raises `KeyboardInterrupt`, L493/L495
         blindly calls `c_pthread_sigmask(SIG_UNBLOCK, c_to_unblock)` a second time —
         clobbering `on_int`'s `SIG_BLOCK({SIGTERM})`.
       - Arm 3c (single-threaded, zero background threads): when `SIGUSR1` raises in L454's
         post-syscall `_int_to_enum` after C `_signal.pthread_sigmask(SIG_UNBLOCK, drain_set)`
         succeeds, L456 `SIG_BLOCK(drain_set)` is skipped, so L476 restores `SIGTERM` while
         unblocked and `SIGINT` is still stuck on `_capture`.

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
class BeatWatchSigmaskR2Attack3827Tests(unittest.TestCase):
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
                policy_id="fictional-3827-r2-v1",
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

    def test_F1a_outer_finally_safety_net_mt_os_kill_never_leaks_sigblk_or_capture(self):
        """Multithreaded Journal.append(), zero mocks: when SIGUSR1 aborts _cleanup()
        into the outer finally safety net and SIGTERM is restored first, a single
        process-directed os.kill(pid, SIGTERM) must NOT raise out of a loop backedge
        and permanently leak both SIGINT=_capture and SigBlk={SIGINT, SIGTERM}."""
        with tempfile.TemporaryDirectory(prefix="bw-3827-r2-f1a-") as td:
            cfg_path = self._make_config(
                td,
                observer_id="fictional-attack-3827-r2-f1a",
                tenant_id="00000000-0000-4000-8000-0000a1a0f211",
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
                "def on_usr1(_s, _f):\n"
                "    raise RuntimeError('watchdog SIGUSR1 at exit unwind')\n"
                "signal.signal(signal.SIGINT, signal.default_int_handler)\n"
                "signal.signal(signal.SIGTERM, on_term)\n"
                "signal.signal(signal.SIGUSR1, on_usr1)\n"
                "before_mask = signal.pthread_sigmask(signal.SIG_BLOCK, set())\n"
                "in_exit = False\n"
                "fired_usr1 = False\n"
                "fired_term = False\n"
                "bw_file = bw.__file__\n"
                "TOOL_ID = sys.monitoring.DEBUGGER_ID\n"
                "sys.monitoring.use_tool_id(TOOL_ID, 'attack_3827_r2_f1a')\n"
                "def wait_sig(target_sig):\n"
                "    want = int(target_sig)\n"
                "    seen = bytearray()\n"
                "    while want not in seen:\n"
                "        r, _, _ = select.select([r_fd], [], [], 5.0)\n"
                "        assert r, f'wakeup fd timed out waiting for {target_sig!r}'\n"
                "        seen.extend(os.read(r_fd, 64))\n"
                "def on_call(code_obj, offset, callable_obj, arg0):\n"
                "    global fired_usr1\n"
                "    if in_exit and not fired_usr1 and code_obj.co_filename == bw_file and code_obj.co_name == '_defer_sigint':\n"
                "        fired_usr1 = True\n"
                "        signal.pthread_kill(threading.get_ident(), signal.SIGUSR1)\n"
                "def on_jump(code_obj, from_offset, to_offset):\n"
                "    global fired_term\n"
                "    if fired_usr1 and not fired_term and to_offset < from_offset and code_obj.co_filename == bw_file and code_obj.co_name == '_defer_sigint':\n"
                "        if signal.getsignal(signal.SIGTERM) is on_term and signal.getsignal(signal.SIGINT) is not signal.default_int_handler:\n"
                "            fired_term = True\n"
                "            os.kill(os.getpid(), signal.SIGTERM)\n"
                "            wait_sig(signal.SIGTERM)\n"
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
                "sys.monitoring.register_callback(TOOL_ID, sys.monitoring.events.JUMP, on_jump)\n"
                "sys.monitoring.set_events(TOOL_ID, sys.monitoring.events.CALL | sys.monitoring.events.JUMP)\n"
                "caught = None\n"
                "try:\n"
                "    try:\n"
                "        j.append([('run_start', {'run_id': 'run-3827-r2-f1a', 'config': cfg.snapshot()})])\n"
                "    except (SystemExit, RuntimeError) as exc:\n"
                "        caught = type(exc).__name__\n"
                "finally:\n"
                "    sys.monitoring.set_events(TOOL_ID, 0)\n"
                "    sys.monitoring.register_callback(TOOL_ID, sys.monitoring.events.CALL, None)\n"
                "    sys.monitoring.register_callback(TOOL_ID, sys.monitoring.events.JUMP, None)\n"
                "    sys.monitoring.free_tool_id(TOOL_ID)\n"
                "    signal.set_wakeup_fd(-1)\n"
                "    os.close(r_fd)\n"
                "    os.close(w_fd)\n"
                "    stop.set()\n"
                "    t.join(timeout=5)\n"
                "    real_conn.close()\n"
                "assert fired_usr1 is True, 'SIGUSR1 trigger never fired'\n"
                "assert caught in ('SystemExit', 'RuntimeError'), f'unexpected caught: {caught!r}'\n"
                "after_mask = signal.pthread_sigmask(signal.SIG_BLOCK, set())\n"
                "after_int = signal.getsignal(signal.SIGINT)\n"
                "after_term = signal.getsignal(signal.SIGTERM)\n"
                "assert after_mask == before_mask and after_int is signal.default_int_handler, (\n"
                "    f'leaked SigBlk={after_mask!r} and SIGINT={after_int!r}'\n"
                ")\n"
                "assert after_term is on_term, f'SIGTERM permanently leaked as {after_term!r}'\n"
                "ki_after = False\n"
                "try:\n"
                "    signal.pthread_kill(threading.get_ident(), signal.SIGINT)\n"
                "except KeyboardInterrupt:\n"
                "    ki_after = True\n"
                "assert ki_after is True, 'subsequent SIGINT silently swallowed by leaked _capture'\n"
                f"assert not (pathlib.Path({td!r}) / 'journal.sqlite-journal').exists()\n"
                "print('R2_3827_F1A_OK')\n"
            )
            res = self._run_child(code)
            self.assertEqual(res.returncode, 0, f"stdout={res.stdout!r} stderr={res.stderr!r}")
            self.assertIn("R2_3827_F1A_OK", res.stdout)

    def test_F1b_outer_finally_safety_net_default_sigdfl_never_leaks_sigblk(self):
        """Default beat_watch production config (SIGINT=default_int_handler, SIGTERM=SIG_DFL),
        multithreaded Journal.append(), zero mocks: even with len(to_capture) == 1, an
        os.kill(pid, SIGINT) after SIGINT is restored in the outer finally safety net must NOT
        raise out of a loop backedge and permanently leak SigBlk={SIGINT, SIGTERM}."""
        with tempfile.TemporaryDirectory(prefix="bw-3827-r2-f1b-") as td:
            cfg_path = self._make_config(
                td,
                observer_id="fictional-attack-3827-r2-f1b",
                tenant_id="00000000-0000-4000-8000-0000a1a0f212",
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
                "def on_usr1(_s, _f):\n"
                "    raise RuntimeError('watchdog SIGUSR1 at exit unwind')\n"
                "signal.signal(signal.SIGINT, signal.default_int_handler)\n"
                "signal.signal(signal.SIGTERM, signal.SIG_DFL)\n"
                "signal.signal(signal.SIGUSR1, on_usr1)\n"
                "before_mask = signal.pthread_sigmask(signal.SIG_BLOCK, set())\n"
                "in_exit = False\n"
                "fired_usr1 = False\n"
                "fired_int = False\n"
                "bw_file = bw.__file__\n"
                "TOOL_ID = sys.monitoring.DEBUGGER_ID\n"
                "sys.monitoring.use_tool_id(TOOL_ID, 'attack_3827_r2_f1b')\n"
                "def wait_sig(target_sig):\n"
                "    want = int(target_sig)\n"
                "    seen = bytearray()\n"
                "    while want not in seen:\n"
                "        r, _, _ = select.select([r_fd], [], [], 5.0)\n"
                "        assert r, f'wakeup fd timed out waiting for {target_sig!r}'\n"
                "        seen.extend(os.read(r_fd, 64))\n"
                "def on_call(code_obj, offset, callable_obj, arg0):\n"
                "    global fired_usr1\n"
                "    if in_exit and not fired_usr1 and code_obj.co_filename == bw_file and code_obj.co_name == '_defer_sigint':\n"
                "        fired_usr1 = True\n"
                "        signal.pthread_kill(threading.get_ident(), signal.SIGUSR1)\n"
                "def on_jump(code_obj, from_offset, to_offset):\n"
                "    global fired_int\n"
                "    if fired_usr1 and not fired_int and to_offset < from_offset and code_obj.co_filename == bw_file and code_obj.co_name == '_defer_sigint':\n"
                "        if (signal.getsignal(signal.SIGINT) is signal.default_int_handler\n"
                "                and signal.SIGTERM in signal.pthread_sigmask(signal.SIG_BLOCK, set())):\n"
                "            fired_int = True\n"
                "            os.kill(os.getpid(), signal.SIGINT)\n"
                "            wait_sig(signal.SIGINT)\n"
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
                "sys.monitoring.register_callback(TOOL_ID, sys.monitoring.events.JUMP, on_jump)\n"
                "sys.monitoring.set_events(TOOL_ID, sys.monitoring.events.CALL | sys.monitoring.events.JUMP)\n"
                "caught = None\n"
                "try:\n"
                "    try:\n"
                "        j.append([('run_start', {'run_id': 'run-3827-r2-f1b', 'config': cfg.snapshot()})])\n"
                "    except (KeyboardInterrupt, RuntimeError) as exc:\n"
                "        caught = type(exc).__name__\n"
                "finally:\n"
                "    sys.monitoring.set_events(TOOL_ID, 0)\n"
                "    sys.monitoring.register_callback(TOOL_ID, sys.monitoring.events.CALL, None)\n"
                "    sys.monitoring.register_callback(TOOL_ID, sys.monitoring.events.JUMP, None)\n"
                "    sys.monitoring.free_tool_id(TOOL_ID)\n"
                "    signal.set_wakeup_fd(-1)\n"
                "    os.close(r_fd)\n"
                "    os.close(w_fd)\n"
                "    stop.set()\n"
                "    t.join(timeout=5)\n"
                "    real_conn.close()\n"
                "assert fired_usr1 is True\n"
                "assert caught in ('KeyboardInterrupt', 'RuntimeError'), f'unexpected caught: {caught!r}'\n"
                "after_mask = signal.pthread_sigmask(signal.SIG_BLOCK, set())\n"
                "assert after_mask == before_mask, f'SigBlk permanently leaked in default SIG_DFL config: {after_mask!r}'\n"
                "assert signal.getsignal(signal.SIGINT) is signal.default_int_handler\n"
                "assert signal.getsignal(signal.SIGTERM) == signal.SIG_DFL\n"
                f"assert not (pathlib.Path({td!r}) / 'journal.sqlite-journal').exists()\n"
                "print('R2_3827_F1B_OK')\n"
            )
            res = self._run_child(code)
            self.assertEqual(res.returncode, 0, f"stdout={res.stdout!r} stderr={res.stderr!r}")
            self.assertIn("R2_3827_F1B_OK", res.stdout)

    def test_F1c_single_threaded_outer_finally_safety_net_exit_and_setup_abort_never_leak(self):
        """Single-threaded, zero background threads, zero mocks: a watchdog SIGUSR1 arriving
        between SIGTERM and SIGINT restoration in either outer finally safety net (exit L548-555
        or setup-abort L533-540) must NOT leak SIGINT=_capture or SigBlk={SIGINT, SIGTERM}."""
        code = (
            "import signal, sys, threading\n"
            "from packages.spine.operations import beat_watch as bw\n"
            "def on_term(_s, _f):\n"
            "    raise SystemExit(143)\n"
            "def on_usr1(_s, _f):\n"
            "    raise RuntimeError('watchdog SIGUSR1')\n"
            "signal.signal(signal.SIGINT, signal.default_int_handler)\n"
            "signal.signal(signal.SIGTERM, on_term)\n"
            "signal.signal(signal.SIGUSR1, on_usr1)\n"
            "before_mask = signal.pthread_sigmask(signal.SIG_BLOCK, set())\n"
            "bw_file = bw.__file__\n"
            "TOOL_ID = sys.monitoring.DEBUGGER_ID\n"
            "sys.monitoring.use_tool_id(TOOL_ID, 'attack_3827_r2_f1c')\n"
            "\n"
            "# Leg 1: exit-path outer finally safety net\n"
            "in_exit = False\n"
            "fired1 = False\n"
            "fired2 = False\n"
            "def on_call_1(code_obj, offset, callable_obj, arg0):\n"
            "    global fired1\n"
            "    if in_exit and not fired1 and code_obj.co_filename == bw_file and code_obj.co_name == '_defer_sigint':\n"
            "        fired1 = True\n"
            "        signal.pthread_kill(threading.get_ident(), signal.SIGUSR1)\n"
            "def on_jump_1(code_obj, from_offset, to_offset):\n"
            "    global fired2\n"
            "    if fired1 and not fired2 and to_offset < from_offset and code_obj.co_filename == bw_file and code_obj.co_name == '_defer_sigint':\n"
            "        if signal.getsignal(signal.SIGTERM) is on_term and signal.getsignal(signal.SIGINT) is not signal.default_int_handler:\n"
            "            fired2 = True\n"
            "            signal.pthread_kill(threading.get_ident(), signal.SIGUSR1)\n"
            "sys.monitoring.register_callback(TOOL_ID, sys.monitoring.events.CALL, on_call_1)\n"
            "sys.monitoring.register_callback(TOOL_ID, sys.monitoring.events.JUMP, on_jump_1)\n"
            "sys.monitoring.set_events(TOOL_ID, sys.monitoring.events.CALL | sys.monitoring.events.JUMP)\n"
            "try:\n"
            "    try:\n"
            "        with bw._defer_sigint():\n"
            "            in_exit = True\n"
            "    except RuntimeError:\n"
            "        pass\n"
            "finally:\n"
            "    sys.monitoring.set_events(TOOL_ID, 0)\n"
            "    sys.monitoring.register_callback(TOOL_ID, sys.monitoring.events.CALL, None)\n"
            "    sys.monitoring.register_callback(TOOL_ID, sys.monitoring.events.JUMP, None)\n"
            "assert fired1 is True\n"
            "after_mask_1 = signal.pthread_sigmask(signal.SIG_BLOCK, set())\n"
            "after_int_1 = signal.getsignal(signal.SIGINT)\n"
            "assert after_mask_1 == before_mask and after_int_1 is signal.default_int_handler, (\n"
            "    f'Leg 1 leaked SigBlk={after_mask_1!r} and SIGINT={after_int_1!r}'\n"
            ")\n"
            "assert signal.getsignal(signal.SIGTERM) is on_term\n"
            "\n"
            "# Leg 2: setup-abort outer finally safety net\n"
            "stage = 0\n"
            "def on_call_2(code_obj, offset, callable_obj, arg0):\n"
            "    global stage\n"
            "    if code_obj.co_filename != bw_file or code_obj.co_name != '_defer_sigint':\n"
            "        return\n"
            "    if stage == 0 and signal.getsignal(signal.SIGINT) is not signal.default_int_handler and signal.getsignal(signal.SIGTERM) is not on_term:\n"
            "        stage = 1\n"
            "        signal.pthread_kill(threading.get_ident(), signal.SIGUSR1)\n"
            "    elif stage == 1:\n"
            "        stage = 2\n"
            "        signal.pthread_kill(threading.get_ident(), signal.SIGUSR1)\n"
            "def on_jump_2(code_obj, from_offset, to_offset):\n"
            "    global stage\n"
            "    if stage == 2 and to_offset < from_offset and code_obj.co_filename == bw_file and code_obj.co_name == '_defer_sigint':\n"
            "        if signal.getsignal(signal.SIGTERM) is on_term and signal.getsignal(signal.SIGINT) is not signal.default_int_handler:\n"
            "            stage = 3\n"
            "            signal.pthread_kill(threading.get_ident(), signal.SIGUSR1)\n"
            "sys.monitoring.register_callback(TOOL_ID, sys.monitoring.events.CALL, on_call_2)\n"
            "sys.monitoring.register_callback(TOOL_ID, sys.monitoring.events.JUMP, on_jump_2)\n"
            "sys.monitoring.set_events(TOOL_ID, sys.monitoring.events.CALL | sys.monitoring.events.JUMP)\n"
            "try:\n"
            "    try:\n"
            "        with bw._defer_sigint():\n"
            "            raise AssertionError('body must not run after setup abort')\n"
            "    except RuntimeError:\n"
            "        pass\n"
            "finally:\n"
            "    sys.monitoring.set_events(TOOL_ID, 0)\n"
            "    sys.monitoring.register_callback(TOOL_ID, sys.monitoring.events.CALL, None)\n"
            "    sys.monitoring.register_callback(TOOL_ID, sys.monitoring.events.JUMP, None)\n"
            "    sys.monitoring.free_tool_id(TOOL_ID)\n"
            "assert stage >= 2, f'Leg 2 did not reach stage 2: {stage}'\n"
            "after_mask_2 = signal.pthread_sigmask(signal.SIG_BLOCK, set())\n"
            "after_int_2 = signal.getsignal(signal.SIGINT)\n"
            "assert after_mask_2 == before_mask and after_int_2 is signal.default_int_handler, (\n"
            "    f'Leg 2 leaked SigBlk={after_mask_2!r} and SIGINT={after_int_2!r}'\n"
            ")\n"
            "assert signal.getsignal(signal.SIGTERM) is on_term\n"
            "print('R2_3827_F1C_OK')\n"
        )
        res = self._run_child(code)
        self.assertEqual(res.returncode, 0, f"stdout={res.stdout!r} stderr={res.stderr!r}")
        self.assertIn("R2_3827_F1C_OK", res.stdout)

    def test_F2a_single_threaded_post_unblock_fresh_sigint_never_swallows_deferred_sigterm(self):
        """Single-threaded, zero SIGUSR1, zero background threads, zero mocks (regression from
        main@a8855d75): SIGTERM deferred during Journal.append() must still run on_term even if
        a fresh SIGINT arrives during post-unblock unwind before on_term executes."""
        with tempfile.TemporaryDirectory(prefix="bw-3827-r2-f2a-") as td:
            cfg_path = self._make_config(
                td,
                observer_id="fictional-attack-3827-r2-f2a",
                tenant_id="00000000-0000-4000-8000-0000a1a0f213",
            )
            code = (
                "import pathlib, signal, sys, threading\n"
                "from packages.spine.operations import beat_watch as bw\n"
                f"cfg = bw.load_config({str(cfg_path)!r})\n"
                "stopped = False\n"
                "def on_term(_s, _f):\n"
                "    global stopped\n"
                "    stopped = True\n"
                "signal.signal(signal.SIGINT, signal.default_int_handler)\n"
                "signal.signal(signal.SIGTERM, on_term)\n"
                "before_mask = signal.pthread_sigmask(signal.SIG_BLOCK, set())\n"
                "in_exit = False\n"
                "fired_int = False\n"
                "bw_file = bw.__file__\n"
                "TOOL_ID = sys.monitoring.DEBUGGER_ID\n"
                "sys.monitoring.use_tool_id(TOOL_ID, 'attack_3827_r2_f2a')\n"
                "def on_call(code_obj, offset, callable_obj, arg0):\n"
                "    global fired_int\n"
                "    if in_exit and not fired_int and not stopped and code_obj.co_filename == bw_file and code_obj.co_name == '_defer_sigint':\n"
                "        if (callable_obj is not on_term\n"
                "                and signal.getsignal(signal.SIGINT) is signal.default_int_handler\n"
                "                and signal.getsignal(signal.SIGTERM) is on_term\n"
                "                and signal.pthread_sigmask(signal.SIG_BLOCK, set()) == before_mask):\n"
                "            if hasattr(callable_obj, '__code__'):\n"
                "                fired_int = True\n"
                "                signal.pthread_kill(threading.get_ident(), signal.SIGINT)\n"
                "def on_jump(code_obj, from_offset, to_offset):\n"
                "    global fired_int\n"
                "    if in_exit and not fired_int and not stopped and to_offset < from_offset and code_obj.co_filename == bw_file and code_obj.co_name == '_defer_sigint':\n"
                "        if (signal.getsignal(signal.SIGINT) is signal.default_int_handler\n"
                "                and signal.getsignal(signal.SIGTERM) is on_term\n"
                "                and signal.pthread_sigmask(signal.SIG_BLOCK, set()) == before_mask):\n"
                "            fired_int = True\n"
                "            signal.pthread_kill(threading.get_ident(), signal.SIGINT)\n"
                "j = bw.Journal(cfg)\n"
                "real_conn = j.conn\n"
                "class DeferTermConn:\n"
                "    def __getattr__(self, name):\n"
                "        return getattr(real_conn, name)\n"
                "    def execute(self, sql, *args):\n"
                "        global in_exit\n"
                "        res = real_conn.execute(sql, *args)\n"
                "        if sql.startswith('INSERT'):\n"
                "            signal.pthread_kill(threading.get_ident(), signal.SIGTERM)\n"
                "        elif sql == 'COMMIT':\n"
                "            in_exit = True\n"
                "        return res\n"
                "j.conn = DeferTermConn()\n"
                "sys.monitoring.register_callback(TOOL_ID, sys.monitoring.events.CALL, on_call)\n"
                "sys.monitoring.register_callback(TOOL_ID, sys.monitoring.events.JUMP, on_jump)\n"
                "sys.monitoring.set_events(TOOL_ID, sys.monitoring.events.CALL | sys.monitoring.events.JUMP)\n"
                "ki_caught = False\n"
                "try:\n"
                "    try:\n"
                "        j.append([('run_start', {'run_id': 'run-3827-r2-f2a', 'config': cfg.snapshot()})])\n"
                "    except KeyboardInterrupt:\n"
                "        ki_caught = True\n"
                "finally:\n"
                "    sys.monitoring.set_events(TOOL_ID, 0)\n"
                "    sys.monitoring.register_callback(TOOL_ID, sys.monitoring.events.CALL, None)\n"
                "    sys.monitoring.register_callback(TOOL_ID, sys.monitoring.events.JUMP, None)\n"
                "    sys.monitoring.free_tool_id(TOOL_ID)\n"
                "    real_conn.close()\n"
                "for _ in range(100):\n"
                "    pass\n"
                "assert stopped is True, 'deferred SIGTERM permanently swallowed on normal Journal.append() exit'\n"
                "if fired_int:\n"
                "    assert ki_caught is True\n"
                "assert signal.pthread_sigmask(signal.SIG_BLOCK, set()) == before_mask\n"
                f"assert not (pathlib.Path({td!r}) / 'journal.sqlite-journal').exists()\n"
                "print('R2_3827_F2A_OK')\n"
            )
            res = self._run_child(code)
            self.assertEqual(res.returncode, 0, f"stdout={res.stdout!r} stderr={res.stderr!r}")
            self.assertIn("R2_3827_F2A_OK", res.stdout)

    def test_F2b_both_signals_during_append_plus_watchdog_abort_never_swallows_sigterm(self):
        """Zero fresh signals after exit, zero mocks: when SIGTERM is captured via background
        thread and SIGINT stays pending in the kernel DURING Journal.append(), and SIGUSR1
        aborts _cleanup() into the outer finally C unblock, the pending SIGINT must NOT preempt
        _flush_deferred() RESUME 0 and permanently swallow SIGTERM."""
        with tempfile.TemporaryDirectory(prefix="bw-3827-r2-f2b-") as td:
            cfg_path = self._make_config(
                td,
                observer_id="fictional-attack-3827-r2-f2b",
                tenant_id="00000000-0000-4000-8000-0000a1a0f214",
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
                "def wait_sig(target_sig):\n"
                "    want = int(target_sig)\n"
                "    seen = bytearray()\n"
                "    while want not in seen:\n"
                "        r, _, _ = select.select([r_fd], [], [], 5.0)\n"
                "        assert r\n"
                "        seen.extend(os.read(r_fd, 64))\n"
                "stopped = False\n"
                "def on_term(_s, _f):\n"
                "    global stopped\n"
                "    stopped = True\n"
                "def on_usr1(_s, _f):\n"
                "    raise RuntimeError('watchdog SIGUSR1 at exit unwind')\n"
                "signal.signal(signal.SIGINT, signal.default_int_handler)\n"
                "signal.signal(signal.SIGTERM, on_term)\n"
                "signal.signal(signal.SIGUSR1, on_usr1)\n"
                "before_mask = signal.pthread_sigmask(signal.SIG_BLOCK, set())\n"
                "in_exit = False\n"
                "fired_usr1 = False\n"
                "bw_file = bw.__file__\n"
                "TOOL_ID = sys.monitoring.DEBUGGER_ID\n"
                "sys.monitoring.use_tool_id(TOOL_ID, 'attack_3827_r2_f2b')\n"
                "def on_call(code_obj, offset, callable_obj, arg0):\n"
                "    global fired_usr1\n"
                "    if in_exit and not fired_usr1 and code_obj.co_filename == bw_file and code_obj.co_name == '_defer_sigint':\n"
                "        fired_usr1 = True\n"
                "        signal.pthread_kill(threading.get_ident(), signal.SIGUSR1)\n"
                "j = bw.Journal(cfg)\n"
                "real_conn = j.conn\n"
                "class DualArriveConn:\n"
                "    def __getattr__(self, name):\n"
                "        return getattr(real_conn, name)\n"
                "    def execute(self, sql, *args):\n"
                "        global in_exit\n"
                "        res = real_conn.execute(sql, *args)\n"
                "        if sql.startswith('INSERT'):\n"
                "            os.kill(os.getpid(), signal.SIGTERM)\n"
                "            wait_sig(signal.SIGTERM)\n"
                "            for _ in range(5):\n"
                "                pass\n"
                "            signal.pthread_kill(threading.get_ident(), signal.SIGINT)\n"
                "        elif sql == 'COMMIT':\n"
                "            in_exit = True\n"
                "        return res\n"
                "j.conn = DualArriveConn()\n"
                "sys.monitoring.register_callback(TOOL_ID, sys.monitoring.events.CALL, on_call)\n"
                "sys.monitoring.set_events(TOOL_ID, sys.monitoring.events.CALL)\n"
                "caught = None\n"
                "try:\n"
                "    try:\n"
                "        j.append([('run_start', {'run_id': 'run-3827-r2-f2b', 'config': cfg.snapshot()})])\n"
                "    except (KeyboardInterrupt, RuntimeError) as exc:\n"
                "        caught = type(exc).__name__\n"
                "finally:\n"
                "    sys.monitoring.set_events(TOOL_ID, 0)\n"
                "    sys.monitoring.register_callback(TOOL_ID, sys.monitoring.events.CALL, None)\n"
                "    sys.monitoring.free_tool_id(TOOL_ID)\n"
                "    signal.set_wakeup_fd(-1)\n"
                "    os.close(r_fd)\n"
                "    os.close(w_fd)\n"
                "    stop.set()\n"
                "    t.join(timeout=5)\n"
                "    real_conn.close()\n"
                "for _ in range(100):\n"
                "    pass\n"
                "assert fired_usr1 is True\n"
                "assert caught == 'KeyboardInterrupt', f'expected KeyboardInterrupt, got {caught!r}'\n"
                "assert stopped is True, 'deferred SIGTERM permanently swallowed after C SIG_UNBLOCK'\n"
                "assert signal.pthread_sigmask(signal.SIG_BLOCK, set()) == before_mask\n"
                f"assert not (pathlib.Path({td!r}) / 'journal.sqlite-journal').exists()\n"
                "print('R2_3827_F2B_OK')\n"
            )
            res = self._run_child(code)
            self.assertEqual(res.returncode, 0, f"stdout={res.stdout!r} stderr={res.stderr!r}")
            self.assertIn("R2_3827_F2B_OK", res.stdout)

    def test_F2c_capture_entry_watchdog_never_vaporizes_drained_sigterm(self):
        """Single-threaded, zero background threads, zero mocks: an unblocked SIGUSR1 arriving
        at _capture entry during drain must NOT abort _capture before recording SIGTERM and
        permanently vaporize the already-dequeued signal."""
        code = (
            "import signal, sys, threading\n"
            "from packages.spine.operations import beat_watch as bw\n"
            "stopped = False\n"
            "def on_term(_s, _f):\n"
            "    global stopped\n"
            "    stopped = True\n"
            "def on_usr1(_s, _f):\n"
            "    raise RuntimeError('watchdog SIGUSR1 at _capture')\n"
            "signal.signal(signal.SIGINT, signal.default_int_handler)\n"
            "signal.signal(signal.SIGTERM, on_term)\n"
            "signal.signal(signal.SIGUSR1, on_usr1)\n"
            "before_mask = signal.pthread_sigmask(signal.SIG_BLOCK, set())\n"
            "in_exit = False\n"
            "bw_file = bw.__file__\n"
            "TOOL_ID = sys.monitoring.DEBUGGER_ID\n"
            "sys.monitoring.use_tool_id(TOOL_ID, 'attack_3827_r2_f2c')\n"
            "fired = False\n"
            "def on_py_start(code_obj, offset):\n"
            "    global fired\n"
            "    if in_exit and not fired and code_obj.co_filename == bw_file and code_obj.co_name == '_capture':\n"
            "        fired = True\n"
            "        signal.pthread_kill(threading.get_ident(), signal.SIGUSR1)\n"
            "sys.monitoring.register_callback(TOOL_ID, sys.monitoring.events.PY_START, on_py_start)\n"
            "sys.monitoring.set_events(TOOL_ID, sys.monitoring.events.PY_START)\n"
            "try:\n"
            "    try:\n"
            "        with bw._defer_sigint():\n"
            "            signal.pthread_kill(threading.get_ident(), signal.SIGTERM)\n"
            "            in_exit = True\n"
            "    except RuntimeError:\n"
            "        pass\n"
            "finally:\n"
            "    sys.monitoring.set_events(TOOL_ID, 0)\n"
            "    sys.monitoring.register_callback(TOOL_ID, sys.monitoring.events.PY_START, None)\n"
            "    sys.monitoring.free_tool_id(TOOL_ID)\n"
            "for _ in range(100):\n"
            "    pass\n"
            "assert stopped is True, f'drained SIGTERM permanently vaporized (pending={signal.sigpending()!r})'\n"
            "assert signal.pthread_sigmask(signal.SIG_BLOCK, set()) == before_mask\n"
            "print('R2_3827_F2C_OK')\n"
        )
        res = self._run_child(code)
        self.assertEqual(res.returncode, 0, f"stdout={res.stdout!r} stderr={res.stderr!r}")
        self.assertIn("R2_3827_F2C_OK", res.stdout)

    def test_F3a_setup_sigblock_toctou_never_clobbers_caller_handler_sigblock(self):
        """Single-threaded, zero SIGUSR1, zero background threads, zero mocks (regression from
        main@a8855d75): if the caller's SIGINT handler runs right before SIG_BLOCK and blocks
        SIGTERM, _defer_sigint() must preserve that SIG_BLOCK({SIGTERM}) on exit rather than
        unblocking it from a stale pre-queried before_mask."""
        code = (
            "import _signal, signal, sys, threading\n"
            "from packages.spine.operations import beat_watch as bw\n"
            "bw_file = bw.__file__\n"
            "TOOL_ID = sys.monitoring.DEBUGGER_ID\n"
            "sys.monitoring.use_tool_id(TOOL_ID, 'attack_3827_r2_f3a')\n"
            "\n"
            "# Leg 1: fire SIGINT on any setup SIG_BLOCK call after a pre-query (hits L437 vs L525 TOCTOU)\n"
            "# or on the single atomic SIG_BLOCK call if no pre-query exists.\n"
            "ran_on_int = False\n"
            "def on_int(_s, _f):\n"
            "    global ran_on_int\n"
            "    ran_on_int = True\n"
            "    signal.pthread_sigmask(signal.SIG_BLOCK, {signal.SIGTERM})\n"
            "signal.signal(signal.SIGINT, on_int)\n"
            "signal.signal(signal.SIGTERM, signal.SIG_DFL)\n"
            "sigmask_calls = 0\n"
            "fired = False\n"
            "def on_call_1(code_obj, offset, callable_obj, arg0):\n"
            "    global sigmask_calls, fired\n"
            "    if code_obj.co_filename == bw_file and code_obj.co_name == '_defer_sigint':\n"
            "        if callable_obj in (signal.pthread_sigmask, getattr(_signal, 'pthread_sigmask', None)):\n"
            "            sigmask_calls += 1\n"
            "            # Wait for a second call if a pre-query exists; also handled in Leg 2 for call 1.\n"
            "            if sigmask_calls == 2 and not fired:\n"
            "                fired = True\n"
            "                signal.pthread_kill(threading.get_ident(), signal.SIGINT)\n"
            "sys.monitoring.register_callback(TOOL_ID, sys.monitoring.events.CALL, on_call_1)\n"
            "sys.monitoring.set_events(TOOL_ID, sys.monitoring.events.CALL)\n"
            "try:\n"
            "    with bw._defer_sigint():\n"
            "        pass\n"
            "finally:\n"
            "    sys.monitoring.set_events(TOOL_ID, 0)\n"
            "    sys.monitoring.register_callback(TOOL_ID, sys.monitoring.events.CALL, None)\n"
            "after_mask_1 = signal.pthread_sigmask(signal.SIG_BLOCK, set())\n"
            "if ran_on_int:\n"
            "    assert signal.SIGTERM in after_mask_1, f'Leg 1: stale before_mask clobbered SIG_BLOCK(SIGTERM): {after_mask_1!r}'\n"
            "signal.pthread_sigmask(signal.SIG_UNBLOCK, {signal.SIGINT, signal.SIGTERM})\n"
            "\n"
            "# Leg 2: fire SIGINT on the first setup SIG_BLOCK call (non-vacuous even with atomic SIG_BLOCK).\n"
            "ran_on_int_2 = False\n"
            "def on_int_2(_s, _f):\n"
            "    global ran_on_int_2\n"
            "    ran_on_int_2 = True\n"
            "    signal.pthread_sigmask(signal.SIG_BLOCK, {signal.SIGTERM})\n"
            "signal.signal(signal.SIGINT, on_int_2)\n"
            "fired_2 = False\n"
            "def on_call_2(code_obj, offset, callable_obj, arg0):\n"
            "    global fired_2\n"
            "    if not fired_2 and code_obj.co_filename == bw_file and code_obj.co_name == '_defer_sigint':\n"
            "        if callable_obj in (signal.pthread_sigmask, getattr(_signal, 'pthread_sigmask', None)):\n"
            "            fired_2 = True\n"
            "            signal.pthread_kill(threading.get_ident(), signal.SIGINT)\n"
            "sys.monitoring.register_callback(TOOL_ID, sys.monitoring.events.CALL, on_call_2)\n"
            "sys.monitoring.set_events(TOOL_ID, sys.monitoring.events.CALL)\n"
            "try:\n"
            "    with bw._defer_sigint():\n"
            "        pass\n"
            "finally:\n"
            "    sys.monitoring.set_events(TOOL_ID, 0)\n"
            "    sys.monitoring.register_callback(TOOL_ID, sys.monitoring.events.CALL, None)\n"
            "    sys.monitoring.free_tool_id(TOOL_ID)\n"
            "after_mask_2 = signal.pthread_sigmask(signal.SIG_BLOCK, set())\n"
            "assert fired_2 is True and ran_on_int_2 is True\n"
            "assert signal.SIGTERM in after_mask_2, f'Leg 2: SIG_BLOCK(SIGTERM) clobbered: {after_mask_2!r}'\n"
            "signal.pthread_sigmask(signal.SIG_UNBLOCK, {signal.SIGINT, signal.SIGTERM})\n"
            "print('R2_3827_F3A_OK')\n"
        )
        res = self._run_child(code)
        self.assertEqual(res.returncode, 0, f"stdout={res.stdout!r} stderr={res.stderr!r}")
        self.assertIn("R2_3827_F3A_OK", res.stdout)

    def test_F3b_final_unblock_handler_sigblock_never_clobbered_by_fallback_unblock(self):
        """Single-threaded, zero SIGUSR1, zero background threads, zero mocks (regression from
        main@a8855d75): when a pending SIGINT fires during final SIG_UNBLOCK and the caller's
        on_int intentionally blocks SIGTERM and raises KeyboardInterrupt, _defer_sigint() must
        NOT run a second SIG_UNBLOCK that clobbers on_int's SIG_BLOCK({SIGTERM})."""
        code = (
            "import _signal, signal, sys, threading\n"
            "from packages.spine.operations import beat_watch as bw\n"
            "ran_on_int = False\n"
            "def on_int(_s, _f):\n"
            "    global ran_on_int\n"
            "    ran_on_int = True\n"
            "    signal.pthread_sigmask(signal.SIG_BLOCK, {signal.SIGTERM})\n"
            "    raise KeyboardInterrupt('caller on_int blocked SIGTERM')\n"
            "signal.signal(signal.SIGINT, on_int)\n"
            "signal.signal(signal.SIGTERM, signal.SIG_DFL)\n"
            "in_exit = False\n"
            "sent_int = False\n"
            "bw_file = bw.__file__\n"
            "TOOL_ID = sys.monitoring.DEBUGGER_ID\n"
            "sys.monitoring.use_tool_id(TOOL_ID, 'attack_3827_r2_f3b')\n"
            "def on_call(code_obj, offset, callable_obj, arg0):\n"
            "    global sent_int\n"
            "    if (in_exit and not sent_int and code_obj.co_filename == bw_file\n"
            "            and callable_obj in (signal.pthread_sigmask, getattr(_signal, 'pthread_sigmask', None))\n"
            "            and signal.getsignal(signal.SIGINT) is on_int):\n"
            "        cur = signal.pthread_sigmask(signal.SIG_BLOCK, set())\n"
            "        if signal.SIGINT in cur and signal.SIGTERM in cur:\n"
            "            sent_int = True\n"
            "            signal.pthread_kill(threading.get_ident(), signal.SIGINT)\n"
            "sys.monitoring.register_callback(TOOL_ID, sys.monitoring.events.CALL, on_call)\n"
            "sys.monitoring.set_events(TOOL_ID, sys.monitoring.events.CALL)\n"
            "caught = None\n"
            "try:\n"
            "    try:\n"
            "        with bw._defer_sigint():\n"
            "            in_exit = True\n"
            "    except KeyboardInterrupt:\n"
            "        caught = 'KeyboardInterrupt'\n"
            "finally:\n"
            "    sys.monitoring.set_events(TOOL_ID, 0)\n"
            "    sys.monitoring.register_callback(TOOL_ID, sys.monitoring.events.CALL, None)\n"
            "    sys.monitoring.free_tool_id(TOOL_ID)\n"
            "after_mask = signal.pthread_sigmask(signal.SIG_BLOCK, set())\n"
            "assert sent_int is True\n"
            "assert ran_on_int is True\n"
            "assert caught == 'KeyboardInterrupt'\n"
            "assert signal.SIGTERM in after_mask, f'fallback SIG_UNBLOCK clobbered caller on_int SIG_BLOCK(SIGTERM): {after_mask!r}'\n"
            "signal.pthread_sigmask(signal.SIG_UNBLOCK, {signal.SIGTERM})\n"
            "print('R2_3827_F3B_OK')\n"
        )
        res = self._run_child(code)
        self.assertEqual(res.returncode, 0, f"stdout={res.stdout!r} stderr={res.stderr!r}")
        self.assertIn("R2_3827_F3B_OK", res.stdout)

    def test_F3c_drain_unblock_interrupted_must_still_reblock_before_restoring_handlers(self):
        """Single-threaded, zero background threads, zero mocks: if SIGUSR1 interrupts the
        drain SIG_UNBLOCK call after C _signal.pthread_sigmask unblocks drain_set, _cleanup()
        must still re-block drain_set before restoring SIGTERM so a single-threaded SIGTERM
        cannot invoke on_term while SIGINT is still bound to _capture."""
        code = (
            "import signal, sys, threading\n"
            "from packages.spine.operations import beat_watch as bw\n"
            "seen_sigint_in_on_term = None\n"
            "def on_term(_s, _f):\n"
            "    global seen_sigint_in_on_term\n"
            "    seen_sigint_in_on_term = signal.getsignal(signal.SIGINT)\n"
            "def on_usr1(_s, _f):\n"
            "    raise RuntimeError('watchdog SIGUSR1 after drain unblock')\n"
            "signal.signal(signal.SIGINT, signal.default_int_handler)\n"
            "signal.signal(signal.SIGTERM, on_term)\n"
            "signal.signal(signal.SIGUSR1, on_usr1)\n"
            "before_mask = signal.pthread_sigmask(signal.SIG_BLOCK, set())\n"
            "in_exit = False\n"
            "fired_usr1 = False\n"
            "fired_term = False\n"
            "bw_file = bw.__file__\n"
            "TOOL_ID = sys.monitoring.DEBUGGER_ID\n"
            "sys.monitoring.use_tool_id(TOOL_ID, 'attack_3827_r2_f3c')\n"
            "def on_py_start(code_obj, offset):\n"
            "    global fired_usr1\n"
            "    # Fire at the post-syscall <genexpr> RESUME 0 inside stdlib signal.pthread_sigmask\n"
            "    if in_exit and not fired_usr1 and code_obj.co_name == '<genexpr>':\n"
            "        cur = signal.pthread_sigmask(signal.SIG_BLOCK, set())\n"
            "        if signal.SIGTERM not in cur and signal.getsignal(signal.SIGTERM) is not on_term:\n"
            "            fired_usr1 = True\n"
            "            signal.pthread_kill(threading.get_ident(), signal.SIGUSR1)\n"
            "def on_call(code_obj, offset, callable_obj, arg0):\n"
            "    global fired_term\n"
            "    if fired_usr1 and not fired_term and code_obj.co_filename == bw_file and callable_obj is signal.signal:\n"
            "        if signal.getsignal(signal.SIGTERM) is on_term and signal.getsignal(signal.SIGINT) is not signal.default_int_handler:\n"
            "            fired_term = True\n"
            "            signal.pthread_kill(threading.get_ident(), signal.SIGTERM)\n"
            "sys.monitoring.register_callback(TOOL_ID, sys.monitoring.events.PY_START, on_py_start)\n"
            "sys.monitoring.register_callback(TOOL_ID, sys.monitoring.events.CALL, on_call)\n"
            "sys.monitoring.set_events(TOOL_ID, sys.monitoring.events.PY_START | sys.monitoring.events.CALL)\n"
            "try:\n"
            "    try:\n"
            "        with bw._defer_sigint():\n"
            "            in_exit = True\n"
            "    except RuntimeError:\n"
            "        pass\n"
            "finally:\n"
            "    sys.monitoring.set_events(TOOL_ID, 0)\n"
            "    sys.monitoring.register_callback(TOOL_ID, sys.monitoring.events.PY_START, None)\n"
            "    sys.monitoring.register_callback(TOOL_ID, sys.monitoring.events.CALL, None)\n"
            "    sys.monitoring.free_tool_id(TOOL_ID)\n"
            "assert seen_sigint_in_on_term in (None, signal.default_int_handler), (\n"
            "    f'on_term ran while SIGINT was still bound to _capture: {seen_sigint_in_on_term!r}'\n"
            ")\n"
            "assert signal.pthread_sigmask(signal.SIG_BLOCK, set()) == before_mask\n"
            "print('R2_3827_F3C_OK')\n"
        )
        res = self._run_child(code)
        self.assertEqual(res.returncode, 0, f"stdout={res.stdout!r} stderr={res.stderr!r}")
        self.assertIn("R2_3827_F3C_OK", res.stdout)


if __name__ == "__main__":
    unittest.main()
