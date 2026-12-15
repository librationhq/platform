"""Adversarial witness tests for PR #2396 (Round 2, E3.2 single-verdict attack)."""
from contextlib import contextmanager, redirect_stderr, redirect_stdout
import errno
import fcntl
import gc
import io
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent


def _run_isolated(case):
    command = [
        sys.executable, "-I", "-B",
        "-W", "error::DeprecationWarning",
        "-W", "error::ResourceWarning",
        "-W", "error::SyntaxWarning",
        __file__, f"{case.__class__.__name__}.{case._testMethodName}",
    ]
    result = subprocess.run(command, capture_output=True, text=True, timeout=30)
    case.assertEqual(result.returncode, 0, result.stdout + result.stderr)


def _import_bridge():
    if str(HERE) not in sys.path:
        sys.path.insert(0, str(HERE))
    import bridge
    return bridge


@contextmanager
def _fixture_directory(bridge, path, _root=None):
    fd = os.open(path, bridge.DIR)
    try:
        yield fd
    finally:
        os.close(fd)


def _release_fifo(holder):
    fd = holder[0]
    if fd is not None:
        holder[0] = None
        try:
            os.write(fd, b"G")
        except OSError:
            pass
        os.close(fd)


def _flock_is_held(lock_path):
    if not lock_path.exists():
        return False
    fd = os.open(lock_path, os.O_RDWR)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        return False
    except BlockingIOError:
        return True
    finally:
        os.close(fd)


def _pid_alive(pid):
    try:
        os.kill(pid, 0)
        return True
    except ProcessLookupError:
        return False


class Attack2396Round2Bridge(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.stage = Path(tmp.name).resolve() / "slot"
        self.stage.mkdir(mode=0o700)
        self.sha = "a" * 40
        self.cfg_sha = "b" * 64

    def test_reaped_child_retries_killpg_after_transient_eperm_and_drains_live_grandchild(self):
        """Finding 1 (bridge.py:184-196, 214-223): stop_child drops killpg retry once reaped or after retry EPERM.

        Because eperm_fallback is only set inside `if not reaped:` (line 187) and is cleared
        unconditionally before the late `os.killpg(child.pid, signum)` call at line 216-222,
        a transient Darwin P_LEXIT EPERM on SIGTERM/SIGKILL once the leader is reaped (either
        on entry via completed=True / _is_reaped, on Pass 2 SIGKILL after Pass 1 reaped the
        leader, or on the late retry itself) leaves a real live grandchild completely unsignaled
        and still holding .vm.lock, failing require_idle() and leaking bridge/work/.
        """
        if not sys.flags.isolated:
            _run_isolated(self)
            return

        bridge = _import_bridge()
        scenarios = (
            "completed_reaped_eperm",
            "sigkill_after_leader_reaped_eperm",
            "late_sigterm_retry_eperm_then_sigkill_eperm",
        )
        for idx, scenario in enumerate(scenarios, 1):
            with self.subTest(scenario=scenario):
                slot_dir = self.stage / f"retry-{idx}"
                slot_dir.mkdir(mode=0o700)
                lock_path = slot_dir / ".vm.lock"
                gc_pid_path = slot_dir / "gc.pid"

                if scenario == "completed_reaped_eperm":
                    gc_script = (
                        "import fcntl, os, time\n"
                        f"fd = os.open({str(lock_path)!r}, os.O_CREAT | os.O_RDWR, 0o600)\n"
                        "fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)\n"
                        f"open({str(gc_pid_path)!r}, 'w', encoding='ascii').write(str(os.getpid()))\n"
                        "os.write(1, b'R')\n"
                        "os.close(1)\n"
                        "time.sleep(30)\n"
                    )
                    leader_script = (
                        "import os, subprocess, sys\n"
                        f"subprocess.Popen([sys.executable, '-I', '-c', {gc_script!r}])\n"
                        "os.close(1)\n"
                        "os._exit(0)\n"
                    )
                else:
                    gc_script = (
                        "import fcntl, os, signal, time\n"
                        + ("signal.signal(signal.SIGTERM, signal.SIG_IGN)\n"
                           if scenario == "sigkill_after_leader_reaped_eperm" else "")
                        + f"fd = os.open({str(lock_path)!r}, os.O_CREAT | os.O_RDWR, 0o600)\n"
                        "fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)\n"
                        f"open({str(gc_pid_path)!r}, 'w', encoding='ascii').write(str(os.getpid()))\n"
                        "os.write(1, b'R')\n"
                        "time.sleep(30)\n"
                    )
                    leader_script = (
                        "import subprocess, sys, time\n"
                        f"subprocess.Popen([sys.executable, '-I', '-c', {gc_script!r}])\n"
                        "time.sleep(30)\n"
                    )

                clock = [1000.0]

                def fake_monotonic():
                    return clock[0]

                def fake_sleep(dt):
                    clock[0] += dt

                real_popen = subprocess.Popen
                real_killpg = os.killpg
                spawned = []
                sig_attempts = {signal.SIGTERM: 0, signal.SIGKILL: 0}

                def tracked_popen(*popen_args, **popen_kwargs):
                    proc = real_popen(*popen_args, **popen_kwargs)
                    spawned.append(proc)
                    return proc

                def transient_eperm_killpg(pgid, signum):
                    if spawned and pgid == spawned[0].pid:
                        if scenario == "completed_reaped_eperm":
                            if signum in sig_attempts:
                                sig_attempts[signum] += 1
                                if sig_attempts[signum] == 1:
                                    raise PermissionError(errno.EPERM, "fictional transient P_LEXIT EPERM")
                        elif scenario == "sigkill_after_leader_reaped_eperm":
                            if signum == signal.SIGKILL:
                                sig_attempts[signum] += 1
                                if sig_attempts[signum] == 1:
                                    raise PermissionError(errno.EPERM, "fictional transient P_LEXIT EPERM on SIGKILL")
                        else:
                            # Initial SIGTERM hits P_LEXIT EPERM (sets eperm_fallback=True),
                            # first late SIGTERM retry also hits transient P_LEXIT EPERM (line 218),
                            # and initial SIGKILL also hits transient P_LEXIT EPERM (reaped=True).
                            if signum == signal.SIGTERM:
                                sig_attempts[signum] += 1
                                if sig_attempts[signum] <= 2:
                                    raise PermissionError(errno.EPERM, "fictional transient P_LEXIT EPERM on SIGTERM")
                            elif signum == signal.SIGKILL:
                                sig_attempts[signum] += 1
                                if sig_attempts[signum] == 1:
                                    raise PermissionError(errno.EPERM, "fictional transient P_LEXIT EPERM on SIGKILL")
                    return real_killpg(pgid, signum)

                def fake_run_job(args, _config, work, _reader, cancel):
                    (work / "fictional.txt").write_text("fictional", encoding="utf-8")
                    if scenario == "completed_reaped_eperm":
                        code, out = bridge.child_output([sys.executable, "-I", "-c", leader_script], work, 30, cancel)
                        self.assertEqual((code, out), (0, b"R"))
                        return args.sha, []
                    real_sel = bridge.selectors.DefaultSelector

                    class TriggerSelector(real_sel):
                        def __init__(self):
                            super().__init__()
                            self._seen = False

                        def select(self, timeout=None):
                            if not self._seen:
                                events = super().select(timeout)
                                self._seen = True
                                return events
                            return []

                    with patch.object(bridge.selectors, "DefaultSelector", TriggerSelector):
                        bridge.child_output([sys.executable, "-I", "-c", leader_script], work, 30, cancel)
                    return args.sha, []

                args = SimpleNamespace(
                    run_id=str(800 + idx), attempt="1", job="suite", group=3,
                    sha=self.sha, config_sha256=self.cfg_sha, command="prepare",
                )
                output, error = io.StringIO(), io.StringIO()
                try:
                    with patch.multiple(
                        bridge,
                        SLOT=slot_dir,
                        options=lambda: args,
                        installed=lambda _: {},
                        directory=lambda path, root=None: _fixture_directory(bridge, path, root),
                        no_acl=lambda _: True,
                        run_job=fake_run_job,
                    ), patch.dict(sys.modules, {"runner_shadow": object()}), \
                         patch.object(bridge.time, "monotonic", side_effect=fake_monotonic), \
                         patch.object(bridge.time, "sleep", side_effect=fake_sleep), \
                         patch.object(subprocess, "Popen", side_effect=tracked_popen), \
                         patch.object(os, "killpg", side_effect=transient_eperm_killpg), \
                         redirect_stdout(output), redirect_stderr(error):
                        rc = bridge.main()

                    gc_pid = int(gc_pid_path.read_text(encoding="ascii"))
                    self.assertFalse(
                        _pid_alive(gc_pid),
                        f"live grandchild {gc_pid} survived unsignaled (rc={rc}, stderr={error.getvalue()!r}, "
                        f"sig_attempts={sig_attempts!r})",
                    )
                    self.assertFalse(_flock_is_held(lock_path), ".vm.lock still held by surviving grandchild")
                    self.assertFalse((slot_dir / "bridge/work").exists(), "bridge/work left uncleaned")
                    if scenario == "completed_reaped_eperm":
                        self.assertEqual(rc, 0, f"expected clean completion, got rc={rc}, stderr={error.getvalue()!r}")
                        self.assertEqual(output.getvalue(), self.sha + "\n")
                    else:
                        self.assertEqual(rc, 70)
                        self.assertEqual(output.getvalue(), "")
                        self.assertIn("installed host tool timed out", error.getvalue())
                finally:
                    if gc_pid_path.exists():
                        try:
                            os.kill(int(gc_pid_path.read_text(encoding="ascii")), signal.SIGKILL)
                        except (OSError, ValueError):
                            pass
                    for proc in spawned:
                        if proc.returncode is None:
                            try:
                                os.kill(proc.pid, signal.SIGKILL)
                            except ProcessLookupError:
                                pass
                            proc.wait(timeout=5)
                    gc.collect()

    def test_eperm_fallback_does_not_abandon_dying_grandchild_or_return_silently_on_persistent_eperm(self):
        """Finding 2 (bridge.py:206, 228-229): eperm_fallback truncates drain to 3s and returns None on EPERM.

        When initial killpg(SIGTERM) hits Darwin P_LEXIT EPERM (setting eperm_fallback=True)
        and the leader is reaped, bridge.py cuts each drain window from 5.0s to 1.5s (3.0s
        total) and then executes `if reaped and eperm_fallback: return` without ever seeing
        ProcessLookupError. A grandchild still tearing down its VM and holding .vm.lock past
        3.0s (within the normal 5.0s/10.0s drain budget) is abandoned while .vm.lock is held,
        making require_idle() overwrite the refusal and skip clear_work(); and persistent
        EPERM silently returns None instead of refusing.
        """
        if not sys.flags.isolated:
            _run_isolated(self)
            return

        bridge = _import_bridge()
        signals = (signal.SIGINT, signal.SIGTERM, signal.SIGHUP)
        previous = [signal.getsignal(number) for number in signals]

        # Part A: Dying grandchild takes 3.5s in Darwin P_LEXIT teardown (within 5.0s single-phase budget).
        for idx, cause in enumerate(("cancelled", "timed out"), 1):
            with self.subTest(part="slow_plexit_drain", cause=cause):
                slot_dir = self.stage / f"slow-plexit-{idx}"
                slot_dir.mkdir(mode=0o700)
                lock_path = slot_dir / ".vm.lock"
                gc_pid_path = slot_dir / "gc.pid"
                gc_gate = slot_dir / "gc.fifo"
                os.mkfifo(gc_gate, 0o600)

                gc_script = (
                    "import fcntl, os\n"
                    f"fd = os.open({str(lock_path)!r}, os.O_CREAT | os.O_RDWR, 0o600)\n"
                    "fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)\n"
                    f"open({str(gc_pid_path)!r}, 'w', encoding='ascii').write(str(os.getpid()))\n"
                    "os.write(1, b'R')\n"
                    f"gfd = os.open({str(gc_gate)!r}, os.O_RDONLY)\n"
                    "os.read(gfd, 1)\n"
                    "os._exit(0)\n"
                )
                leader_script = (
                    "import os, subprocess, sys\n"
                    f"subprocess.Popen([sys.executable, '-I', '-c', {gc_script!r}])\n"
                    "os.close(1)\n"
                    "os._exit(0)\n"
                )

                gate_holder = [os.open(gc_gate, os.O_RDWR | os.O_NONBLOCK)]
                clock = [2000.0]
                stop_start = [None]

                def fake_monotonic():
                    return clock[0]

                def fake_sleep(dt):
                    clock[0] += dt

                real_popen = subprocess.Popen
                real_killpg = os.killpg
                spawned = []

                def tracked_popen(*popen_args, **popen_kwargs):
                    proc = real_popen(*popen_args, **popen_kwargs)
                    spawned.append(proc)
                    return proc

                def slow_plexit_killpg(pgid, signum):
                    if spawned and pgid == spawned[0].pid:
                        if stop_start[0] is None:
                            stop_start[0] = clock[0]
                        if clock[0] - stop_start[0] < 3.5:
                            raise PermissionError(errno.EPERM, "fictional 3.5s Darwin VM P_LEXIT teardown")
                        _release_fifo(gate_holder)
                        if _flock_is_held(lock_path):
                            raise PermissionError(errno.EPERM, "still finishing exit1")
                        return real_killpg(pgid, signum)
                    return real_killpg(pgid, signum)

                def fake_run_job(args, _config, work, _reader, cancel):
                    (work / "fictional.txt").write_text("fictional", encoding="utf-8")
                    real_sel = bridge.selectors.DefaultSelector

                    class TriggerSelector(real_sel):
                        def __init__(self):
                            super().__init__()
                            self._seen = False

                        def select(self, timeout=None):
                            if not self._seen:
                                events = super().select(timeout)
                                self._seen = True
                                return events
                            if cause == "cancelled":
                                os.kill(os.getpid(), signal.SIGINT)
                                return super().select(timeout)
                            return []

                    with patch.object(bridge.selectors, "DefaultSelector", TriggerSelector):
                        bridge.child_output([sys.executable, "-I", "-c", leader_script], work, 30, cancel)
                    return args.sha, []

                args = SimpleNamespace(
                    run_id=str(810 + idx), attempt="1", job="suite", group=3,
                    sha=self.sha, config_sha256=self.cfg_sha, command="prepare",
                )
                output, error = io.StringIO(), io.StringIO()
                try:
                    with patch.multiple(
                        bridge,
                        SLOT=slot_dir,
                        options=lambda: args,
                        installed=lambda _: {},
                        directory=lambda path, root=None: _fixture_directory(bridge, path, root),
                        no_acl=lambda _: True,
                        run_job=fake_run_job,
                    ), patch.dict(sys.modules, {"runner_shadow": object()}), \
                         patch.object(bridge.time, "monotonic", side_effect=fake_monotonic), \
                         patch.object(bridge.time, "sleep", side_effect=fake_sleep), \
                         patch.object(subprocess, "Popen", side_effect=tracked_popen), \
                         patch.object(os, "killpg", side_effect=slow_plexit_killpg), \
                         redirect_stdout(output), redirect_stderr(error):
                        rc = bridge.main()

                    self.assertEqual(rc, 70)
                    self.assertEqual(output.getvalue(), "")
                    expected = "host job was interrupted" if cause == "cancelled" else "installed host tool timed out"
                    self.assertIn(
                        expected, error.getvalue(),
                        f"3.5s P_LEXIT grandchild abandoned before drain finished "
                        f"(elapsed={clock[0] - stop_start[0]:.2f}s, stderr={error.getvalue()!r})",
                    )
                    self.assertFalse(_flock_is_held(lock_path), ".vm.lock still held after stop_child returned")
                    self.assertFalse((slot_dir / "bridge/work").exists(), "bridge/work left uncleaned")
                    self.assertEqual([signal.getsignal(number) for number in signals], previous)
                finally:
                    _release_fifo(gate_holder)
                    if gc_pid_path.exists():
                        try:
                            os.kill(int(gc_pid_path.read_text(encoding="ascii")), signal.SIGKILL)
                        except (OSError, ValueError):
                            pass
                    for proc in spawned:
                        if proc.returncode is None:
                            try:
                                os.kill(proc.pid, signal.SIGKILL)
                            except ProcessLookupError:
                                pass
                            proc.wait(timeout=5)
                    gc.collect()

        # Part B: Persistent EPERM after leader is reaped must never silently return None.
        with self.subTest(part="persistent_eperm_refuses"):
            clock = [3000.0]

            def fake_monotonic():
                return clock[0]

            def fake_sleep(dt):
                clock[0] += dt

            child = subprocess.Popen(
                [sys.executable, "-I", "-c", "import os; os._exit(0)"],
                stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                start_new_session=True,
            )
            try:
                def persistent_eperm(_pgid, _signum):
                    raise PermissionError(errno.EPERM, "fictional persistent non-empty pgrp EPERM")

                with patch.object(bridge.time, "monotonic", side_effect=fake_monotonic), \
                     patch.object(bridge.time, "sleep", side_effect=fake_sleep), \
                     patch.object(os, "killpg", side_effect=persistent_eperm):
                    with self.assertRaises((bridge.Refusal, PermissionError)):
                        bridge.stop_child(child)
            finally:
                if child.returncode is None:
                    child.kill()
                    child.wait(timeout=5)
                gc.collect()

    def test_interruption_during_save_state_yields_no_reusable_result(self):
        """Finding 3 (bridge.py:393-396, 413-418, 459-461): signal during save_state yields reusable result.

        Replacing immediate interruption with deferred Cancellation without checking or rolling
        back before state.json replacement / lock release allows a SIGTERM arriving during
        prepare's final save_state() os.fsync() to commit phases to state.json and print the
        checkout SHA to stdout even though bridge.main() exits 70 ('host job was interrupted').
        A subsequent emit then succeeds (rc=0) and publishes the interrupted attempt's evidence.
        Similarly, SIGTERM during emit oracle's save_state() os.fsync() prints the oracle output,
        exits 70, and leaves vitest reusable.
        """
        if not sys.flags.isolated:
            _run_isolated(self)
            return

        bridge = _import_bridge()
        oracle_lines = [
            "db-apply: GREEN — command completed",
            "ok   db-apply: $ python3 db/apply_harness.py: exit 0, 0.4s",
        ]
        vitest_lines = [
            " Test Files  1 passed (1)",
            " Tests  2 passed (2)",
        ]
        phases = [["oracle", 0, oracle_lines], ["vitest", 0, vitest_lines]]

        def fake_run_job(args, _config, _work, _reader, _cancel):
            return self.sha, phases

        real_fsync = os.fsync

        # Part A: SIGTERM during prepare's final save_state() os.fsync().
        with self.subTest(part="prepare_save_state_fsync"):
            slot_dir = self.stage / "save-state-prepare"
            slot_dir.mkdir(mode=0o700)
            fsync_count = [0]

            def fsync_with_sigterm(fd):
                fsync_count[0] += 1
                result = real_fsync(fd)
                if fsync_count[0] == 2:
                    os.kill(os.getpid(), signal.SIGTERM)
                return result

            args_prepare = SimpleNamespace(
                run_id="820", attempt="1", job="fixed", group=None,
                sha=self.sha, config_sha256=self.cfg_sha, command="prepare",
            )
            out_p, err_p = io.StringIO(), io.StringIO()
            with patch.multiple(
                bridge,
                SLOT=slot_dir,
                options=lambda: args_prepare,
                installed=lambda _: {},
                directory=lambda path, root=None: _fixture_directory(bridge, path, root),
                no_acl=lambda _: True,
                run_job=fake_run_job,
            ), patch.dict(sys.modules, {"runner_shadow": object()}), \
                 patch.object(os, "fsync", side_effect=fsync_with_sigterm), \
                 redirect_stdout(out_p), redirect_stderr(err_p):
                rc_prepare = bridge.main()

            self.assertEqual(rc_prepare, 70)
            self.assertIn("host job was interrupted", err_p.getvalue())
            self.assertEqual(out_p.getvalue(), "", "interrupted prepare printed checkout SHA to stdout")
            state = json.loads((slot_dir / "bridge/state.json").read_text(encoding="utf-8"))
            self.assertIsNone(state["phases"], "interrupted prepare persisted reusable phases in state.json")

            args_emit = SimpleNamespace(
                run_id="820", attempt="1", job="fixed", group=None,
                sha=self.sha, config_sha256=self.cfg_sha, command="emit", phase="oracle",
            )
            out_e, err_e = io.StringIO(), io.StringIO()
            with patch.multiple(
                bridge,
                SLOT=slot_dir,
                options=lambda: args_emit,
                installed=lambda _: {},
                directory=lambda path, root=None: _fixture_directory(bridge, path, root),
                no_acl=lambda _: True,
            ), patch.dict(sys.modules, {"runner_shadow": object()}), \
                 redirect_stdout(out_e), redirect_stderr(err_e):
                rc_emit = bridge.main()
            self.assertEqual(rc_emit, 70, "emit reused result from an interrupted prepare")
            self.assertEqual(out_e.getvalue(), "")

        # Part B: SIGTERM during emit oracle's save_state() os.fsync().
        with self.subTest(part="emit_save_state_fsync"):
            slot_dir = self.stage / "save-state-emit"
            slot_dir.mkdir(mode=0o700)
            args_prepare = SimpleNamespace(
                run_id="821", attempt="1", job="fixed", group=None,
                sha=self.sha, config_sha256=self.cfg_sha, command="prepare",
            )
            with patch.multiple(
                bridge,
                SLOT=slot_dir,
                options=lambda: args_prepare,
                installed=lambda _: {},
                directory=lambda path, root=None: _fixture_directory(bridge, path, root),
                no_acl=lambda _: True,
                run_job=fake_run_job,
            ), patch.dict(sys.modules, {"runner_shadow": object()}), \
                 redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
                self.assertEqual(bridge.main(), 0)

            def fsync_emit_sigterm(fd):
                result = real_fsync(fd)
                os.kill(os.getpid(), signal.SIGTERM)
                return result

            args_oracle = SimpleNamespace(
                run_id="821", attempt="1", job="fixed", group=None,
                sha=self.sha, config_sha256=self.cfg_sha, command="emit", phase="oracle",
            )
            out_o, err_o = io.StringIO(), io.StringIO()
            with patch.multiple(
                bridge,
                SLOT=slot_dir,
                options=lambda: args_oracle,
                installed=lambda _: {},
                directory=lambda path, root=None: _fixture_directory(bridge, path, root),
                no_acl=lambda _: True,
            ), patch.dict(sys.modules, {"runner_shadow": object()}), \
                 patch.object(os, "fsync", side_effect=fsync_emit_sigterm), \
                 redirect_stdout(out_o), redirect_stderr(err_o):
                rc_oracle = bridge.main()

            self.assertEqual(rc_oracle, 70)
            self.assertIn("host job was interrupted", err_o.getvalue())
            self.assertEqual(out_o.getvalue(), "", "interrupted emit printed phase evidence to stdout")

            args_vitest = SimpleNamespace(
                run_id="821", attempt="1", job="fixed", group=None,
                sha=self.sha, config_sha256=self.cfg_sha, command="emit", phase="vitest",
            )
            out_v, err_v = io.StringIO(), io.StringIO()
            with patch.multiple(
                bridge,
                SLOT=slot_dir,
                options=lambda: args_vitest,
                installed=lambda _: {},
                directory=lambda path, root=None: _fixture_directory(bridge, path, root),
                no_acl=lambda _: True,
            ), patch.dict(sys.modules, {"runner_shadow": object()}), \
                 redirect_stdout(out_v), redirect_stderr(err_v):
                rc_vitest = bridge.main()
            self.assertEqual(rc_vitest, 70, "vitest remained reusable after interrupted emit oracle")
            self.assertEqual(out_v.getvalue(), "")


if __name__ == "__main__":
    unittest.main()
