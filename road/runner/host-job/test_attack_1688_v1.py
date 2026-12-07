"""Adversarial witness tests for PR #1688 (Verdict 1 of 3)."""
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
import unittest
from contextlib import contextmanager, redirect_stderr, redirect_stdout
from types import SimpleNamespace
from unittest.mock import patch

HERE = Path(__file__).resolve().parent


def _isolated_run(test_name):
    command = [sys.executable, "-I", __file__, f"Attack1688.{test_name}"]
    return subprocess.run(command, capture_output=True, text=True, timeout=30)


class Attack1688(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.stage = Path(tmp.name).resolve() / "slot"
        self.stage.mkdir(mode=0o700)

    def _run_exiting_child_eperm_case(self, cause):
        """Hold Darwin's P_LEXIT exiting state open by construction.

        On Darwin (XNU), while an owned child is inside kernel exit1() tearing
        down its address space and open descriptors (such as JobVM's 4 GiB VM
        and .vm.lock), os.killpg(child.pid, signum) raises EPERM (PermissionError)
        while waitpid(WNOHANG) (child.poll()) still returns None and .vm.lock is
        still held.

        Here a real child holds a real flock on .vm.lock and blocks on a FIFO
        gate until either directly signaled (os.kill) or waited on (child.wait),
        while os.killpg raises EPERM. stop_child() must finish waiting for and
        reaping the exiting child rather than re-raising PermissionError before
        teardown completes, leaving the child unreaped, .vm.lock held,
        require_idle() failing, and bridge/work uncleaned.
        """
        sys.path.insert(0, str(HERE))
        import bridge

        @contextmanager
        def fixture_directory(path, _root):
            fd = os.open(path, bridge.DIR)
            try:
                yield fd
            finally:
                os.close(fd)

        gate = self.stage / f"gate-{cause.replace(' ', '-')}.fifo"
        os.mkfifo(gate, 0o600)
        lock_path = self.stage / ".vm.lock"
        child_script = (
            "import fcntl, os\n"
            f"lfd = os.open({str(lock_path)!r}, os.O_CREAT | os.O_RDWR, 0o600)\n"
            "fcntl.flock(lfd, fcntl.LOCK_EX | fcntl.LOCK_NB)\n"
            "os.write(1, b'R')\n"
            f"gfd = os.open({str(gate)!r}, os.O_RDONLY)\n"
            "os.read(gfd, 1)\n"
            "os._exit(0)\n"
        )
        gate_holder = [None]
        spawned = []
        real_popen = subprocess.Popen
        real_killpg = os.killpg

        def release_gate():
            fd = gate_holder[0]
            if fd is not None:
                gate_holder[0] = None
                try:
                    os.write(fd, b"G")
                except OSError:
                    pass
                os.close(fd)

        def tracked_popen(*popen_args, **popen_kwargs):
            proc = real_popen(*popen_args, **popen_kwargs)
            spawned.append(proc)
            real_wait = proc.wait

            def wait_and_finish(timeout=None):
                release_gate()
                return real_wait(timeout=timeout)

            proc.wait = wait_and_finish
            return proc

        def darwin_exiting_killpg(pgid, signum):
            if spawned and pgid == spawned[0].pid:
                if spawned[0].returncode is not None:
                    raise ProcessLookupError(errno.ESRCH, "No such process")
                raise PermissionError(errno.EPERM, "Operation not permitted")
            return real_killpg(pgid, signum)

        def fake_run_job(_args, _config, work, _reader, cancel=None):
            (work / "fictional.txt").write_text("fictional", encoding="utf-8")
            real_select_cls = bridge.selectors.DefaultSelector

            class TriggerSelector(real_select_cls):
                def __init__(self):
                    super().__init__()
                    self._ready_seen = False

                def select(self, timeout=None):
                    if not self._ready_seen:
                        events = super().select(timeout)
                        self._ready_seen = True
                        return events
                    if cause == "cancelled":
                        os.kill(os.getpid(), signal.SIGINT)
                        return super().select(timeout)
                    return []

            with patch.object(bridge.selectors, "DefaultSelector", TriggerSelector):
                bridge.child_output([sys.executable, "-I", "-c", child_script], work, 30, cancel)
            return _args.sha, []

        args = SimpleNamespace(
            run_id="77" if cause == "cancelled" else "78",
            attempt="1",
            job="suite",
            group=3,
            sha="a" * 40,
            config_sha256="b" * 64,
            command="prepare",
        )
        signals = (signal.SIGINT, signal.SIGTERM, signal.SIGHUP)
        previous = [signal.getsignal(number) for number in signals]
        output, error = io.StringIO(), io.StringIO()

        gate_holder[0] = os.open(gate, os.O_RDWR | os.O_NONBLOCK)
        try:
            with patch.multiple(
                bridge,
                SLOT=self.stage,
                options=lambda: args,
                installed=lambda _: {},
                directory=fixture_directory,
                no_acl=lambda _: True,
                run_job=fake_run_job,
            ), patch.object(subprocess, "Popen", side_effect=tracked_popen), \
                 patch.object(os, "killpg", side_effect=darwin_exiting_killpg), \
                 redirect_stdout(output), redirect_stderr(error):
                rc = bridge.main()
            self.assertEqual(rc, 70)
            self.assertEqual(output.getvalue(), "")
            self.assertEqual(len(spawned), 1)
            self.assertIsNotNone(
                spawned[0].returncode,
                f"exiting child left unreaped after Darwin killpg EPERM (stderr={error.getvalue()!r})",
            )
            self.assertFalse(
                (self.stage / "bridge/work").exists(),
                f"bridge/work left uncleaned after Darwin killpg EPERM (stderr={error.getvalue()!r})",
            )
            expected = "host job was interrupted" if cause == "cancelled" else "installed host tool timed out"
            self.assertIn(expected, error.getvalue())
            self.assertEqual([signal.getsignal(number) for number in signals], previous)
            lfd = os.open(lock_path, os.O_RDWR)
            try:
                fcntl.flock(lfd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            finally:
                os.close(lfd)
        finally:
            release_gate()
            for proc in spawned:
                if proc.returncode is None:
                    try:
                        os.kill(proc.pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
                    subprocess.Popen.wait(proc, timeout=5)
            gc.collect()

    def test_darwin_exiting_child_killpg_eperm_on_cancellation_still_reaps_and_cleans_work(self):
        if not sys.flags.isolated:
            result = _isolated_run(self._testMethodName)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            return
        self._run_exiting_child_eperm_case("cancelled")

    def test_darwin_exiting_child_killpg_eperm_on_timeout_still_reaps_and_cleans_work(self):
        if not sys.flags.isolated:
            result = _isolated_run(self._testMethodName)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            return
        self._run_exiting_child_eperm_case("timed out")

    def test_genuine_permission_error_on_running_child_is_never_swallowed(self):
        if not sys.flags.isolated:
            result = _isolated_run(self._testMethodName)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            return
        sys.path.insert(0, str(HERE))
        import bridge

        real_popen = subprocess.Popen
        real_killpg = os.killpg
        real_kill = os.kill
        spawned = []
        denied = PermissionError(errno.EPERM, "fictional genuine EPERM")

        def tracked_popen(*popen_args, **popen_kwargs):
            proc = real_popen(*popen_args, **popen_kwargs)
            spawned.append(proc)
            real_wait = proc.wait

            def fast_timeout(timeout=None):
                if timeout is not None:
                    raise subprocess.TimeoutExpired(proc.args, timeout)
                return real_wait()

            proc.wait = fast_timeout
            return proc

        def deny_pg(pgid, signum):
            if spawned and pgid == spawned[0].pid:
                raise denied
            return real_killpg(pgid, signum)

        def deny_pid(pid, signum):
            if spawned and pid == spawned[0].pid:
                raise denied
            return real_kill(pid, signum)

        try:
            with patch.object(subprocess, "Popen", side_effect=tracked_popen), \
                 patch.object(os, "killpg", side_effect=deny_pg), \
                 patch.object(os, "kill", side_effect=deny_pid):
                with self.assertRaises(PermissionError) as caught:
                    bridge.child_output([sys.executable, "-I", "-c", "import time; time.sleep(30)"], self.stage, 0.05)
                self.assertIs(caught.exception, denied)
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
