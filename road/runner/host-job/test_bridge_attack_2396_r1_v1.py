"""Adversarial witness tests for PR #2396 (Ruling 9, Verdict 1 of 3)."""
from contextlib import contextmanager, redirect_stderr, redirect_stdout
import errno
import fcntl
import gc
import io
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


class Attack2396BridgeCancelCleanup(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.stage = Path(tmp.name).resolve() / "slot"
        self.stage.mkdir(mode=0o700)
        self.sha = "a" * 40

    def test_completed_child_drains_dying_grandchild_eperm_before_require_idle(self):
        """Finding 1 (bridge.py:255-260): completed=True must not swallow killpg EPERM.

        On Darwin XNU, a grandchild inside kernel exit1() (P_LEXIT) tears down its
        address space while still holding .vm.lock, causing os.killpg(child.pid, 0)
        to raise PermissionError (EPERM) even after the direct child has exited and
        been reaped. child_output()'s finally block catches PermissionError and passes
        without draining, so job_step()'s require_idle() fails with "the previous guest
        still holds the slot" and skips clear_work(), leaving bridge/work behind.
        """
        if not sys.flags.isolated:
            _run_isolated(self)
            return

        bridge = _import_bridge()
        slot_dir = self.stage / "completed-eperm"
        slot_dir.mkdir(mode=0o700)
        lock_path = slot_dir / ".vm.lock"
        gc_pid_path = slot_dir / "gc.pid"
        gc_gate = slot_dir / "gc-gate.fifo"
        os.mkfifo(gc_gate, 0o600)

        grandchild_script = (
            "import fcntl, os\n"
            f"lfd = os.open({str(lock_path)!r}, os.O_CREAT | os.O_RDWR, 0o600)\n"
            "fcntl.flock(lfd, fcntl.LOCK_EX | fcntl.LOCK_NB)\n"
            f"with open({str(gc_pid_path)!r}, 'w', encoding='ascii') as fh:\n"
            "    fh.write(str(os.getpid()))\n"
            "os.write(1, b'R')\n"
            "os.close(1)\n"
            f"gfd = os.open({str(gc_gate)!r}, os.O_RDONLY)\n"
            "os.read(gfd, 1)\n"
            "os._exit(0)\n"
        )
        leader_script = (
            "import os, subprocess, sys\n"
            f"subprocess.Popen([sys.executable, '-I', '-c', {grandchild_script!r}])\n"
            "os.close(1)\n"
            "os._exit(0)\n"
        )

        gate_holder = [os.open(gc_gate, os.O_RDWR | os.O_NONBLOCK)]
        spawned = []
        real_popen = subprocess.Popen
        real_killpg = os.killpg
        killpg_calls = []

        def tracked_popen(*popen_args, **popen_kwargs):
            proc = real_popen(*popen_args, **popen_kwargs)
            spawned.append(proc)
            return proc

        def darwin_dying_grandchild_killpg(pgid, signum):
            if spawned and pgid == spawned[0].pid:
                killpg_calls.append(signum)
                # Call 1 (from child_output's completed=True probe): grandchild is in
                # Darwin P_LEXIT teardown, still holding .vm.lock -> EPERM.
                if len(killpg_calls) == 1:
                    raise PermissionError(errno.EPERM, "Operation not permitted")
                # Call 2+ (from draining after EPERM): release the exiting grandchild so
                # its exit1() completes and releases .vm.lock, then report real kernel state.
                _release_fifo(gate_holder)
                if _flock_is_held(lock_path):
                    raise PermissionError(errno.EPERM, "Operation not permitted")
                return real_killpg(pgid, signum)
            return real_killpg(pgid, signum)

        def fake_run_job(args, _config, work, _reader, cancel):
            (work / "fictional.txt").write_text("fictional", encoding="utf-8")
            code, out = bridge.child_output([sys.executable, "-I", "-c", leader_script], work, 30, cancel)
            self.assertEqual((code, out), (0, b"R"))
            return args.sha, []

        args = SimpleNamespace(
            run_id="901", attempt="1", job="suite", group=3,
            sha=self.sha, config_sha256="b" * 64, command="prepare",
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
                 patch.object(subprocess, "Popen", side_effect=tracked_popen), \
                 patch.object(os, "killpg", side_effect=darwin_dying_grandchild_killpg), \
                 redirect_stdout(output), redirect_stderr(error):
                rc = bridge.main()

            self.assertEqual(
                rc, 0,
                f"completed child with dying-grandchild killpg EPERM failed instead of draining "
                f"(rc={rc}, stderr={error.getvalue()!r}, killpg_calls={killpg_calls!r})",
            )
            self.assertEqual(output.getvalue(), self.sha + "\n")
            self.assertFalse((slot_dir / "bridge/work").exists(), "bridge/work left uncleaned")
            self.assertFalse(_flock_is_held(lock_path), ".vm.lock still held after prepare")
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

    def test_cancellation_and_timeout_drain_dying_grandchild_eperm_after_leader_reaped(self):
        """Finding 2 (bridge.py:179-206): fell_back_eperm must not return while grandchild holds .vm.lock.

        When os.killpg(child.pid, SIGTERM) hits Darwin P_LEXIT EPERM (setting
        fell_back_eperm=True) and the direct child is reaped, a grandchild still inside
        exit1() teardown holding .vm.lock causes os.killpg(child.pid, 0) to raise
        PermissionError. Lines 204-206 return immediately on `if fell_back_eperm:`,
        abandoning the exiting grandchild while .vm.lock is still held so require_idle()
        fails, clear_work() is skipped, and the original refusal reason is overwritten.
        """
        if not sys.flags.isolated:
            _run_isolated(self)
            return

        bridge = _import_bridge()
        signals = (signal.SIGINT, signal.SIGTERM, signal.SIGHUP)
        previous = [signal.getsignal(number) for number in signals]

        for idx, cause in enumerate(("cancelled", "timed out"), 1):
            with self.subTest(cause=cause):
                slot_dir = self.stage / f"fallback-eperm-{idx}"
                slot_dir.mkdir(mode=0o700)
                lock_path = slot_dir / ".vm.lock"
                gc_pid_path = slot_dir / "gc.pid"
                leader_gate = slot_dir / "leader.fifo"
                gc_gate = slot_dir / "gc.fifo"
                os.mkfifo(leader_gate, 0o600)
                os.mkfifo(gc_gate, 0o600)

                grandchild_script = (
                    "import fcntl, os\n"
                    f"lfd = os.open({str(lock_path)!r}, os.O_CREAT | os.O_RDWR, 0o600)\n"
                    "fcntl.flock(lfd, fcntl.LOCK_EX | fcntl.LOCK_NB)\n"
                    f"with open({str(gc_pid_path)!r}, 'w', encoding='ascii') as fh:\n"
                    "    fh.write(str(os.getpid()))\n"
                    "os.write(1, b'R')\n"
                    f"gfd = os.open({str(gc_gate)!r}, os.O_RDONLY)\n"
                    "os.read(gfd, 1)\n"
                    "os._exit(0)\n"
                )
                leader_script = (
                    "import os, subprocess, sys\n"
                    f"subprocess.Popen([sys.executable, '-I', '-c', {grandchild_script!r}])\n"
                    f"lfd = os.open({str(leader_gate)!r}, os.O_RDONLY)\n"
                    "os.read(lfd, 1)\n"
                    "os._exit(0)\n"
                )

                leader_holder = [os.open(leader_gate, os.O_RDWR | os.O_NONBLOCK)]
                gc_holder = [os.open(gc_gate, os.O_RDWR | os.O_NONBLOCK)]
                spawned = []
                real_popen = subprocess.Popen
                real_killpg = os.killpg
                real_kill = os.kill
                post_reap_probes = [0]

                def tracked_popen(*popen_args, **popen_kwargs):
                    proc = real_popen(*popen_args, **popen_kwargs)
                    spawned.append(proc)
                    real_wait = proc.wait

                    def wait_and_reap(timeout=None):
                        _release_fifo(leader_holder)
                        return real_wait(timeout=timeout)

                    proc.wait = wait_and_reap
                    return proc

                def darwin_eperm_killpg(pgid, signum):
                    if spawned and pgid == spawned[0].pid:
                        if spawned[0].returncode is None:
                            # Leader + grandchild both in Darwin P_LEXIT -> EPERM.
                            raise PermissionError(errno.EPERM, "Operation not permitted")
                        post_reap_probes[0] += 1
                        if post_reap_probes[0] == 1:
                            # First drain poll: grandchild still inside exit1() holding .vm.lock.
                            raise PermissionError(errno.EPERM, "Operation not permitted")
                        # Second+ drain poll: grandchild completes exit1() and releases .vm.lock.
                        _release_fifo(gc_holder)
                        if _flock_is_held(lock_path):
                            raise PermissionError(errno.EPERM, "Operation not permitted")
                        return real_killpg(pgid, signum)
                    return real_killpg(pgid, signum)

                def darwin_exiting_kill(pid, signum):
                    if spawned and pid == spawned[0].pid and spawned[0].returncode is None:
                        _release_fifo(leader_holder)
                        return None
                    return real_kill(pid, signum)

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
                                real_kill(os.getpid(), signal.SIGINT)
                                return super().select(timeout)
                            return []

                    with patch.object(bridge.selectors, "DefaultSelector", TriggerSelector):
                        bridge.child_output([sys.executable, "-I", "-c", leader_script], work, 30, cancel)
                    return args.sha, []

                args = SimpleNamespace(
                    run_id=str(910 + idx), attempt="1", job="suite", group=3,
                    sha=self.sha, config_sha256="b" * 64, command="prepare",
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
                         patch.object(subprocess, "Popen", side_effect=tracked_popen), \
                         patch.object(os, "killpg", side_effect=darwin_eperm_killpg), \
                         patch.object(os, "kill", side_effect=darwin_exiting_kill), \
                         redirect_stdout(output), redirect_stderr(error):
                        rc = bridge.main()

                    self.assertEqual(rc, 70)
                    self.assertEqual(output.getvalue(), "")
                    expected = "host job was interrupted" if cause == "cancelled" else "installed host tool timed out"
                    self.assertIn(
                        expected, error.getvalue(),
                        f"dying grandchild EPERM bypassed drain and overwrote refusal (stderr={error.getvalue()!r})",
                    )
                    self.assertFalse(
                        (slot_dir / "bridge/work").exists(),
                        f"bridge/work left uncleaned after dying grandchild EPERM (stderr={error.getvalue()!r})",
                    )
                    self.assertFalse(_flock_is_held(lock_path), ".vm.lock still held after stop_child returned")
                    self.assertEqual([signal.getsignal(number) for number in signals], previous)
                finally:
                    _release_fifo(leader_holder)
                    _release_fifo(gc_holder)
                    if gc_pid_path.exists():
                        try:
                            real_kill(int(gc_pid_path.read_text(encoding="ascii")), signal.SIGKILL)
                        except (OSError, ValueError):
                            pass
                    for proc in spawned:
                        if proc.returncode is None:
                            try:
                                real_kill(proc.pid, signal.SIGKILL)
                            except ProcessLookupError:
                                pass
                            subprocess.Popen.wait(proc, timeout=5)
                    gc.collect()

    def test_cancellation_after_wait_reaps_child_never_signals_reaped_pid(self):
        """Finding 3 (bridge.py:245-253, 182-186): never os.kill() an already-reaped PID.

        In child_output(), cancel.tool_wait() remains active across child.wait() until
        after `completed = True` is reached. If a cancellation signal arrives after
        child.wait() has already reaped the process (setting child.returncode) but before
        `completed = True`, child_output() enters finally with completed=False and calls
        stop_child(child) with reaped=False. On a killpg PermissionError (reused PID or
        exiting grandchild), stop_child() calls os.kill(child.pid, SIGTERM) on the
        already-reaped PID.
        """
        if not sys.flags.isolated:
            _run_isolated(self)
            return

        bridge = _import_bridge()
        control = bridge.Cancellation()
        real_popen = subprocess.Popen
        real_kill = os.kill
        spawned = []
        signaled_reaped = []

        def tracked_popen(*popen_args, **popen_kwargs):
            proc = real_popen(*popen_args, **popen_kwargs)
            spawned.append(proc)
            real_wait = proc.wait

            def wait_then_interrupt(timeout=None):
                rc = real_wait(timeout=timeout)
                # Simulate signal arriving right after waitpid() reaped proc and set
                # proc.returncode, while cancel.tool_wait() is still active.
                if not control.requested:
                    control.request(signal.SIGINT, None)
                return rc

            proc.wait = wait_then_interrupt
            return proc

        def killpg_eperm_then_gone(pgid, signum):
            if spawned and pgid == spawned[0].pid:
                if signum == signal.SIGTERM:
                    raise PermissionError(errno.EPERM, "fictional reused-pid or P_LEXIT EPERM")
                raise ProcessLookupError
            raise ProcessLookupError

        def record_kill(pid, signum):
            if spawned and pid == spawned[0].pid:
                signaled_reaped.append((pid, signum, spawned[0].returncode))
                raise ProcessLookupError
            return real_kill(pid, signum)

        try:
            with patch.object(subprocess, "Popen", side_effect=tracked_popen), \
                 patch.object(os, "killpg", side_effect=killpg_eperm_then_gone), \
                 patch.object(os, "kill", side_effect=record_kill):
                with self.assertRaises(bridge.Refusal) as caught:
                    bridge.child_output([sys.executable, "-I", "-c", "print('ok')"], self.stage, 30, control)
            self.assertIn("interrupted", str(caught.exception))
            self.assertEqual(len(spawned), 1)
            self.assertEqual(spawned[0].returncode, 0)
            self.assertEqual(
                signaled_reaped, [],
                f"stop_child signaled already-reaped PID via os.kill(): {signaled_reaped!r}",
            )
        finally:
            for proc in spawned:
                if proc.returncode is None:
                    try:
                        real_kill(proc.pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
                    subprocess.Popen.wait(proc, timeout=5)
            gc.collect()


if __name__ == "__main__":
    unittest.main()
