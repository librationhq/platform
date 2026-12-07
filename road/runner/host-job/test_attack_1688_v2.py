"""Adversarial witness for PR #1688 (Darwin exiting-child killpg PermissionError)."""
from contextlib import contextmanager, redirect_stderr, redirect_stdout
import errno
import fcntl
from io import StringIO
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import MagicMock, patch

HERE = Path(__file__).resolve().parent


def _run_isolated(case):
    command = [sys.executable, "-I", __file__, f"{case.__class__.__name__}.{case._testMethodName}"]
    result = subprocess.run(command, capture_output=True, text=True, timeout=15)
    case.assertEqual(result.returncode, 0, result.stdout + result.stderr)


def _import_bridge():
    if str(HERE) not in sys.path:
        sys.path.insert(0, str(HERE))
    import bridge
    return bridge


@contextmanager
def _fixture_directory(bridge, path, _root):
    fd = os.open(path, bridge.DIR)
    try:
        yield fd
    finally:
        os.close(fd)


class Attack1688DarwinStop(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.stage = Path(tmp.name).resolve() / "slot"
        self.stage.mkdir(mode=0o700)
        self.sha = "a" * 40

    def test_stop_permission_waits_for_exiting_child_before_cleanup(self):
        """Hold Darwin exit1() teardown open by construction while os.killpg raises EPERM.

        On Darwin XNU, killpg() already returns EPERM while an exiting child is
        still tearing down its VM and open descriptors (before SZOMB makes
        waitpid(WNOHANG) return non-None). stop_child() must wait boundedly for
        the exiting child to finish and be reaped so require_idle() and
        clear_work() complete and the original interruption or timeout Refusal
        is preserved.
        """
        if not sys.flags.isolated:
            _run_isolated(self)
            return

        bridge = _import_bridge()
        signals = (signal.SIGINT, signal.SIGTERM, signal.SIGHUP)
        previous = [signal.getsignal(number) for number in signals]

        for number, cause in enumerate(("interrupted", "timed out"), 1):
            with self.subTest(cause=cause):
                slot_dir = self.stage / f"case-{number}"
                slot_dir.mkdir(mode=0o700)
                lock_path = slot_dir / ".vm.lock"
                lock_state = {"fd": None}

                def acquire_vm_lock():
                    fd = os.open(lock_path, os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600)
                    fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                    lock_state["fd"] = fd

                def release_vm_lock():
                    if lock_state["fd"] is not None:
                        os.close(lock_state["fd"])
                        lock_state["fd"] = None

                self.addCleanup(release_vm_lock)

                class ExitingChild:
                    def __init__(self):
                        self.pid = 424242
                        self.returncode = None
                        self.stdout = MagicMock()
                        self.wait_timeouts = []

                    def poll(self):
                        return self.returncode

                    def wait(self, timeout=None):
                        self.wait_timeouts.append(timeout)
                        if timeout is None or not (0 < timeout <= 5):
                            raise AssertionError(f"expected bounded wait timeout in (0, 5], got {timeout!r}")
                        # Kernel exit1() completes: .vm.lock closes and child becomes reapable.
                        release_vm_lock()
                        self.returncode = 0
                        return 0

                child = ExitingChild()
                watch = MagicMock()

                def select(_seconds):
                    if cause == "interrupted":
                        signal.getsignal(signal.SIGINT)(signal.SIGINT, None)
                    return []

                watch.__enter__.return_value.select.side_effect = select

                def run_job(args, _config, work, _reader, cancel):
                    (work / "fictional-input.raw").write_bytes(b"fictional")
                    # JobVM acquires .vm.lock after prepare's initial require_idle() check.
                    acquire_vm_lock()
                    bridge.child_output(["fictional-vm"], work, 30, cancel)
                    return args.sha, []

                args = SimpleNamespace(
                    run_id=str(number), attempt="1", job="suite", group=3,
                    sha=self.sha, config_sha256="b" * 64, command="prepare",
                )
                output, error = StringIO(), StringIO()
                denied = PermissionError(errno.EPERM, "Operation not permitted")

                def darwin_exiting_killpg(_pgid, _signum):
                    if child.returncode is not None:
                        raise ProcessLookupError(errno.ESRCH, "No such process")
                    raise denied

                with patch.multiple(
                        bridge,
                        SLOT=slot_dir,
                        options=lambda: args,
                        installed=lambda _: {},
                        directory=lambda path, root=None: _fixture_directory(bridge, path, root),
                        no_acl=lambda _: True,
                        run_job=run_job,
                     ), \
                     patch.dict(sys.modules, {"runner_shadow": object()}), \
                     patch.object(subprocess, "Popen", return_value=child), \
                     patch.object(bridge.selectors, "DefaultSelector", return_value=watch), \
                     patch.object(os, "killpg", side_effect=darwin_exiting_killpg), \
                     patch.object(os, "kill", return_value=None), \
                     redirect_stdout(output), redirect_stderr(error):
                    status = bridge.main()

                self.assertEqual(status, 70)
                self.assertEqual(output.getvalue(), "")
                expected_msg = "host job was interrupted" if cause == "interrupted" else "installed host tool timed out"
                self.assertIn(expected_msg, error.getvalue())
                self.assertEqual(child.returncode, 0, "exiting child was not reaped")
                self.assertTrue(child.wait_timeouts, "stop_child did not wait for exiting child")
                self.assertIsNone(lock_state["fd"], "exiting child still held .vm.lock during cleanup")
                self.assertFalse((slot_dir / "bridge/work").exists(), "bridge scratch directory was left behind")
                self.assertEqual([signal.getsignal(s) for s in signals], previous)

    def test_genuine_stop_permission_still_propagates_and_cleans_idle_work(self):
        """A genuine PermissionError on a still-running child must still propagate."""
        if not sys.flags.isolated:
            _run_isolated(self)
            return

        bridge = _import_bridge()
        denied = PermissionError(errno.EPERM, "fictional genuine stop refusal")

        child = MagicMock()
        child.pid = 424243
        child.poll.return_value = None
        child.wait.side_effect = subprocess.TimeoutExpired("fictional-tool", 5)
        watch = MagicMock()
        watch.__enter__.return_value.select.return_value = []

        with patch.object(subprocess, "Popen", return_value=child), \
             patch.object(bridge.selectors, "DefaultSelector", return_value=watch), \
             patch.object(os, "killpg", side_effect=denied), \
             patch.object(os, "kill", side_effect=denied):
            with self.assertRaises(PermissionError) as caught:
                bridge.child_output(["fictional-tool"], self.stage, 30, bridge.Cancellation())
        self.assertIs(caught.exception, denied)
        self.assertTrue(child.stdout.__exit__.called)


if __name__ == "__main__":
    unittest.main()
