"""Fictional bridge tests, independent of the installed account and Docker."""
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
RUNNER = HERE.parent
GUEST = RUNNER / "guest-workload"
ROAD = RUNNER.parent
TEST_READER = os.environ.get("LIBRATION_TEST_READER")


def reader():
    spec = importlib.util.spec_from_file_location("runner_shadow", TEST_READER)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


class Fixture(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.checkout = self.root / "fixture"
        self.checkout.mkdir()
        self.git("init", "-q", "--template=")
        tests = self.checkout / "packages/spine/tests"
        tests.mkdir(parents=True)
        for number in range(16):
            test = 'import unittest\nclass Fixture(unittest.TestCase):\n    def test_ordinary(self):\n'
            test += f'        self.assertFalse({number} == 4)\n'
            (tests / f"test_example_{number:02}.py").write_text(test)
        self.git("add", "packages")
        self.git("commit", "-qm", "Fictional local bridge fixture")
        self.sha = self.git("rev-parse", "HEAD").decode().strip()
        self.stage = self.root / "stage"
        self.stage.mkdir(mode=0o700)
        self.comparator = reader()

    def git(self, *args):
        return subprocess.check_output(["/usr/bin/git", "-C", str(self.checkout), "-c", "user.name=Fictional",
                                        "-c", "user.email=runner@example.edu", "-c", "commit.gpgsign=false",
                                        "-c", "core.hooksPath=/dev/null", *args], stderr=subprocess.DEVNULL)

    def archive(self):
        destination = self.stage / "input.raw"
        args = [sys.executable, "-I", str(RUNNER / "job_input.py"), "--checkout", str(self.checkout), "--sha", self.sha,
                "--job", "suite", "--group", "3", "--output", str(destination)]
        digest = subprocess.check_output(args).decode().strip()
        self.assertEqual(hashlib.sha256(destination.read_bytes()).hexdigest(), digest)
        return destination, digest

    def guest_payload(self, phases):
        script = """
import json, sys
sys.path.insert(0, sys.argv[1])
from supervisor import receipt
items = [(name, state, value.encode()) for name, state, value in json.load(sys.stdin)]
header, payload = receipt(sys.argv[2], items)
sys.stdout.buffer.write(header + payload)
"""
        result = subprocess.check_output([sys.executable, "-I", "-c", script, str(GUEST), self.sha],
                                         input=json.dumps(phases).encode())
        offset = len(b"LIBRATION-VM-1\n")
        return result[offset], result[offset + 5:]

    def suite_payload(self):
        # Use the pinned road's actual suite process and fixture tests only.
        suite = subprocess.run([sys.executable, str(ROAD / "suite.py"), "run", "--tree", str(self.checkout),
                                "--job", "3/8", "--workers", "2"], capture_output=True, text=True)
        self.assertEqual(suite.returncode, 1, suite.stdout + suite.stderr)
        output = "::warning::fictional candidate text\n/fictional/private/file.txt\n" + suite.stdout
        return self.guest_payload([("suite", suite.returncode, output)])

    def test_real_packer_guest_framing_and_reader_for_ordinary_red(self):
        from evidence import archive_sha, project, unpack
        image, digest = self.archive()
        checkout = archive_sha(image, digest, self.sha, "suite", 3)
        code, payload = self.suite_payload()
        observed, phases = unpack(payload, checkout, "suite", code)
        self.assertEqual(observed, self.sha)
        name, status, log = phases[0]
        lines = project(name, status, log, 3, self.comparator)
        self.assertEqual(status, 1)
        self.assertNotIn("::warning::", "\n".join(lines))
        self.assertNotIn("/fictional/private", "\n".join(lines))
        self.assertTrue(any(line.startswith("[1] FAIL: test_ordinary") for line in lines))
        self.assertTrue(any(line.startswith("ROAD-SUITE job=3/8 processes=2") for line in lines))
        self.assertTrue(any(line.startswith("ROAD-SECONDS\t") for line in lines))

    def test_truncated_and_mismatched_receipts_are_refused(self):
        from evidence import Refusal, unpack
        code, payload = self.guest_payload([("oracle", 1, "fictional failed oracle"), ("vitest", 2, "")])
        for bad, sha, rc in ((payload[:-1], self.sha, code), (payload + b"x", self.sha, code),
                             (payload, "b" * 40, code), (payload, self.sha, 0), (payload, self.sha, 70)):
            with self.subTest(size=len(bad), rc=rc), self.assertRaises(Refusal):
                unpack(bad, sha, "fixed", rc)

    def test_fixed_evidence_uses_only_the_two_independent_phases(self):
        from evidence import project, unpack
        oracle = "db-apply: GREEN — fictional internal detail\nok   db-apply: $ python3 db/apply_harness.py: exit 0, 0.4s\n"
        vitest = "\x1b[32m Test Files  1 passed (1)\x1b[0m\n Tests  2 passed (2)\n::warning::ignore\n"
        code, raw = self.guest_payload([("oracle", 0, oracle), ("vitest", 0, vitest)])
        _, phases = unpack(raw, self.sha, "fixed", code)
        self.assertEqual([status for _, status, _ in phases], [0, 0])
        projected = {}
        for name, status, log in phases:
            result = project(name, status, log, None, self.comparator)
            self.assertEqual(len(result), 2)
            self.assertNotIn("fictional internal detail", "\n".join(result))
            self.assertNotIn("::warning::", "\n".join(result))
            projected[name] = result

        class Observation:
            conclusion = "success"

            def step(self, name):
                phase = "oracle" if name == self_comparator.ORACLE else "vitest"
                return {"conclusion": "success", "number": 2 if phase == "oracle" else 3, "phase": phase}

            def log(self, step):
                return projected[step["phase"]]

        self_comparator = self.comparator
        result = self.comparator.fixed_result(Observation(), 1)
        self.assertEqual(result["Vitest"]["Tests"], {"passed": 2})

    def test_fixed_red_keeps_the_failed_phase_and_preserves_skip(self):
        from evidence import Refusal, project, unpack
        oracle = "FAIL db-apply: $ python3 db/apply_harness.py: exit 1, 0.4s\nfictional detail\n"
        code, payload = self.guest_payload([("oracle", 1, oracle), ("vitest", 2, "")])
        _, phases = unpack(payload, self.sha, "fixed", code)
        self.assertEqual(project(*phases[0], None, self.comparator), [oracle.splitlines()[0]])
        with self.assertRaises(Refusal):
            project(*phases[1], None, self.comparator)
        vitest = "Test Files  1 failed (1)\nTests  1 failed | 2 passed (3)\n"
        lines = project("vitest", 1, vitest.encode(), None, self.comparator)
        self.assertEqual(len(lines), 2)
        with self.assertRaises(Refusal):
            project("vitest", 0, vitest.encode(), None, self.comparator)

    def test_vitest_preserves_expected_failures_and_ordinary_failures(self):
        from evidence import Refusal, project
        green = "Test Files  1 passed (1)\nTests  1 passed | 1 expected fail | 1 skipped | 1 todo (4)\n"
        red = "Test Files  1 failed (1)\nTests  1 failed | 1 passed | 1 expected fail | 1 skipped | 1 todo (5)\n"
        for status, receipt in ((0, green), (1, red)):
            with self.subTest(status=status):
                projected = project("vitest", status, receipt.encode(), None, self.comparator)
                self.assertEqual(projected, [" " + row for row in receipt.splitlines()])
                with self.assertRaises(Refusal):
                    project("vitest", 1 - status, receipt.encode(), None, self.comparator)

    def test_vitest_expected_failure_category_requires_its_own_exact_tests_count(self):
        from evidence import Refusal, project
        for files, tests in (
            ("1 passed | 1 expected fail (2)", "1 passed | 1 expected fail (2)"),
            ("1 passed (1)", "1 passed | 1 expected fail | 1 expected fail (3)"),
            ("1 passed (1)", "1 passed | 1 expected fail (3)"),
            ("1 passed (1)", "1 passed | 1 expected failure (2)"),
            ("1 passed (1)", "2 expected fail (2)"),
        ):
            with self.subTest(files=files, tests=tests), self.assertRaises(Refusal):
                receipt = f"Test Files  {files}\nTests  {tests}\n"
                project("vitest", 0, receipt.encode(), None, self.comparator)

    def test_shape_screen_and_overflow_are_refused(self):
        from evidence import MAX_PAYLOAD, Refusal, project, unpack
        code, payload = self.suite_payload()
        with self.assertRaises(Refusal):
            unpack(payload.ljust(MAX_PAYLOAD + 1, b" "), self.sha, "suite", code)
        _, phases = unpack(payload, self.sha, "suite", code)
        name, status, log = phases[0]
        synthetic_shape = b"test_" + b"gh" + b"s_" + b"Z" * 36
        with self.assertRaises(Refusal):
            project(name, status, log.replace(b"test_example_04", synthetic_shape), 3, self.comparator)


    def test_single_use_real_framed_step_and_mismatched_attempt(self):
        code, payload = self.suite_payload()
        script = r"""
import contextlib, importlib.util, io, os, sys
from pathlib import Path
from types import SimpleNamespace
sys.path.insert(0, sys.argv[1])
import bridge
spec = importlib.util.spec_from_file_location("runner_shadow", sys.argv[3])
reader = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = reader
spec.loader.exec_module(reader)
bridge.SLOT = Path(sys.argv[2])
payload = sys.stdin.buffer.read()

@contextlib.contextmanager
def fixture_directory(path, _root):
    fd = os.open(path, bridge.DIR)
    try:
        yield fd
    finally:
        os.close(fd)

bridge.directory = fixture_directory

def already_produced(args, _config, _work, comparator, _cancel):
    sha, phases = bridge.unpack(payload, args.sha, args.job, 1)
    return sha, [[name, status, bridge.project(name, status, data, args.group, comparator)]
                 for name, status, data in phases]

bridge.run_job = already_produced
args = SimpleNamespace(run_id="42", attempt="1", job="suite", group=3, sha=sys.argv[4],
                       config_sha256="a" * 64, command="prepare", phase="suite")
with fixture_directory(bridge.SLOT, None) as slot, contextlib.redirect_stdout(io.StringIO()) as output:
    assert bridge.job_step(args, {}, reader, slot) == 0
    assert output.getvalue() == args.sha + "\n"
    args.command = "emit"
    args.attempt = "2"
    try:
        bridge.job_step(args, {}, reader, slot)
    except bridge.Refusal:
        pass
    else:
        raise AssertionError("mismatched attempt was accepted")
    args.attempt = "1"
    assert bridge.job_step(args, {}, reader, slot) == 1
    assert "ROAD-SUITE job=3/8" in output.getvalue() and "::warning::" not in output.getvalue()
    try:
        bridge.job_step(args, {}, reader, slot)
    except bridge.Refusal:
        pass
    else:
        raise AssertionError("phase was reused")
    args.command = "cleanup"
    assert bridge.job_step(args, {}, reader, slot) == 0
    args.command = "prepare"
    try:
        bridge.job_step(args, {}, reader, slot)
    except bridge.Refusal:
        pass
    else:
        raise AssertionError("the same attempt was started again")
"""
        self.assertEqual(code, 1)
        result = subprocess.run([sys.executable, "-I", "-c", script, str(HERE), str(self.stage), TEST_READER, self.sha],
                                input=payload, capture_output=True)
        self.assertEqual(result.returncode, 0, result.stderr.decode())

    def test_installed_entry_refuses_a_workstation_source_invocation(self):
        command = [sys.executable, "-I", str(HERE / "bridge.py"), "cleanup", "--run-id", "42", "--attempt", "1",
                   "--sha", self.sha, "--config-sha256", "a" * 64, "--job", "suite", "--group", "3"]
        result = subprocess.run(command, capture_output=True, text=True)
        self.assertEqual(result.returncode, 70)
        self.assertEqual(result.stdout, "")
        self.assertIn("fixed installed Mac entry", result.stderr)

    def test_invalid_arguments_cannot_exit_green_without_an_attempt(self):
        result = subprocess.run([sys.executable, "-I", str(HERE / "bridge.py"), "prepare", "--help"],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 70)
        self.assertEqual(result.stdout, "")
        self.assertIn("invalid host job arguments", result.stderr)

    def test_cancellation_finishes_reaping_and_scratch_cleanup(self):
        if not sys.flags.isolated:
            command = [sys.executable, "-I", __file__, "Fixture." + self._testMethodName]
            result = subprocess.run(command, capture_output=True, text=True, timeout=15)
            self.assertEqual(result.returncode, 0, result.stderr)
            return

        from contextlib import contextmanager, redirect_stderr, redirect_stdout
        from io import StringIO
        import signal
        from types import SimpleNamespace
        from unittest.mock import MagicMock, patch
        sys.path.insert(0, str(HERE))
        import bridge

        @contextmanager
        def directory(path, _root):
            fd = os.open(path, bridge.DIR)
            try:
                yield fd
            finally:
                os.close(fd)

        # Invoke the registered Python callbacks directly. Reaping uses a stub
        # child and records each wait; no signals are sent to any process.
        def request(number):
            signal.getsignal(number)(number, None)

        def run_job(args, _config, work, _reader, *control):
            (work / "fictional.txt").touch()
            if cause == "during cleanup":
                return args.sha, []
            bridge.child_output(["fictional-tool"], work, 30, *control)

        def select(_seconds):
            if cause == "cancelled":
                request(signal.SIGINT)
            return []  # ordinary tool timeout

        def wait(timeout):
            events.append("wait")
            request(signal.SIGTERM)
            if events.count("wait") == 1:
                raise subprocess.TimeoutExpired("fictional-tool", timeout)
            return 0

        real_clear, real_idle = bridge.clear_work, bridge.require_idle
        def clear(work):
            if work.exists():
                events.append("cleanup")
                request(signal.SIGHUP)
            real_clear(work)

        def idle(slot):
            events.append("idle")
            real_idle(slot)

        args = SimpleNamespace(attempt="1", job="suite", group=3, sha=self.sha,
                               config_sha256="b" * 64, command="prepare")
        signals = (signal.SIGINT, signal.SIGTERM, signal.SIGHUP)
        previous = [signal.getsignal(number) for number in signals]
        child, watch = MagicMock(), MagicMock()
        child.pid = 424200
        child.__enter__.return_value = child
        child.poll.return_value = None
        child.wait.side_effect = wait
        watch.__enter__.return_value.select.side_effect = select
        def killpg(_pid, signum):
            if signum == 0:
                raise ProcessLookupError
            events.append(signum)

        for number, cause in enumerate(("cancelled", "timed out", "during cleanup"), 1):
            with self.subTest(cause=cause):
                args.run_id = str(number)
                events, output, error = [], StringIO(), StringIO()
                with patch.multiple(bridge, SLOT=self.stage, options=lambda: args, installed=lambda _: {},
                                    directory=directory, no_acl=lambda _: True, run_job=run_job,
                                    clear_work=clear, require_idle=idle), \
                     patch.object(subprocess, "Popen", return_value=child), \
                     patch.object(bridge.selectors, "DefaultSelector", return_value=watch), \
                     patch.object(os, "killpg", side_effect=killpg), \
                     redirect_stdout(output), redirect_stderr(error):
                    self.assertEqual(bridge.main(), 70)
                self.assertEqual(output.getvalue(), "")
                self.assertIn("timed out" if cause == "timed out" else "interrupted", error.getvalue())
                stops = [] if cause == "during cleanup" else [signal.SIGTERM, "wait", signal.SIGKILL, "wait"]
                self.assertEqual(events, ["idle", *stops, "idle", "cleanup"])
                self.assertFalse((self.stage / "bridge/work").exists())
                self.assertEqual([signal.getsignal(number) for number in signals], previous)

    def test_stop_permission_waits_for_exiting_child_and_propagates_genuine_eperm(self):
        script = r"""
from pathlib import Path
from unittest.mock import MagicMock, patch
import os, signal, subprocess, sys
sys.path.insert(0, sys.argv[1])
import bridge

for exiting in (True, False):
    for cancelled in (False, True):
        child, watch = MagicMock(), MagicMock()
        child.pid = 424244
        child.poll.return_value = None
        child.returncode = None
        denied = PermissionError("fictional stop request denied")
        if exiting:
            def finish_exit(timeout=None):
                child.returncode = 0
                return 0
            child.wait.side_effect = finish_exit
        else:
            child.wait.side_effect = subprocess.TimeoutExpired("fictional-tool", 5)

        def killpg_side_effect(_pgid, _signum):
            if child.returncode is not None:
                raise ProcessLookupError
            raise denied
        control = bridge.Cancellation()

        def select(_timeout):
            if cancelled:
                control.request(signal.SIGINT, None)
            return []  # ordinary deadline reached

        watch.__enter__.return_value.select.side_effect = select
        with patch.object(subprocess, "Popen", return_value=child), \
             patch.object(bridge.selectors, "DefaultSelector", return_value=watch), \
             patch.object(os, "killpg", side_effect=killpg_side_effect) as stop_pg, \
             patch.object(os, "kill", side_effect=denied) as stop_pid:
            try:
                bridge.child_output(["fictional-tool"], Path(sys.argv[2]), 30, control)
            except PermissionError as error:
                assert not exiting and error is denied
            except bridge.Refusal as error:
                assert exiting
                assert str(error) == ("host job was interrupted" if cancelled else "installed host tool timed out")
            else:
                raise AssertionError("failed tool wait returned an ordinary result")
        if exiting:
            stop_pg.assert_any_call(child.pid, signal.SIGTERM)
            stop_pg.assert_any_call(child.pid, 0)
            stop_pid.assert_called_once_with(child.pid, signal.SIGTERM)
            assert child.wait.call_count == 1
        else:
            assert stop_pg.call_count == 2
            assert stop_pid.call_count == 2
            assert child.wait.call_count == 2
"""
        result = subprocess.run([sys.executable, "-I", "-c", script, str(HERE), str(self.stage)],
                                capture_output=True, text=True, timeout=15)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_stale_sigterm_permission_error_is_cleared_when_sigkill_succeeds(self):
        script = r"""
from pathlib import Path
from unittest.mock import MagicMock, patch
import os, signal, subprocess, sys
sys.path.insert(0, sys.argv[1])
import bridge

child, watch = MagicMock(), MagicMock()
child.pid = 424245
child.poll.return_value = None
child.wait.side_effect = subprocess.TimeoutExpired("fictional-tool", 5)
denied = PermissionError("fictional transient SIGTERM EPERM")
watch.__enter__.return_value.select.return_value = []

def killpg(_pid, signum):
    if signum == signal.SIGTERM:
        raise denied
    return None

def kill(_pid, signum):
    if signum == signal.SIGTERM:
        raise denied
    return None

with patch.object(subprocess, "Popen", return_value=child), \
     patch.object(bridge.selectors, "DefaultSelector", return_value=watch), \
     patch.object(os, "killpg", side_effect=killpg), \
     patch.object(os, "kill", side_effect=kill):
    try:
        bridge.child_output(["fictional-tool"], Path(sys.argv[2]), 30, bridge.Cancellation())
    except bridge.Refusal as error:
        assert str(error) == "installed host tool did not stop", str(error)
    else:
        raise AssertionError("expected Refusal when SIGKILL succeeded but child did not stop")
"""
        result = subprocess.run([sys.executable, "-I", "-c", script, str(HERE), str(self.stage)],
                                capture_output=True, text=True, timeout=15)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_reaped_stop_child_does_not_signal_reaped_pid_and_drains_grandchild_eperm(self):
        script = r"""
from unittest.mock import MagicMock, patch
import os, signal, sys
sys.path.insert(0, sys.argv[1])
import bridge

child = MagicMock()
child.pid = 424246
seen = []

def killpg(pid, signum):
    seen.append((pid, signum))
    if len(seen) <= 2:
        raise PermissionError("fictional grandchild P_LEXIT EPERM")
    raise ProcessLookupError

with patch.object(os, "killpg", side_effect=killpg), \
     patch.object(os, "kill") as kill_pid:
    bridge.stop_child(child, reaped=True)

kill_pid.assert_not_called()
child.wait.assert_not_called()
assert seen == [(424246, signal.SIGTERM), (424246, 0), (424246, 0)], seen
"""
        result = subprocess.run([sys.executable, "-I", "-c", script, str(HERE)],
                                capture_output=True, text=True, timeout=15)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_late_killpg_retry_after_slow_wait_gets_fresh_drain_deadline(self):
        script = r"""
from unittest.mock import MagicMock, patch
import os, signal, sys
sys.path.insert(0, sys.argv[1])
import bridge

clock = [100.0]

def monotonic():
    return clock[0]

def sleep(seconds):
    clock[0] += seconds

child = MagicMock()
child.pid = 424247
child.returncode = None

def slow_wait(timeout=None):
    assert timeout is not None and 0 < timeout <= 5.0, timeout
    # Consume 4.95s of the 5s wait budget before the leader is reaped.
    clock[0] += 4.95
    child.returncode = 0
    return 0

child.wait.side_effect = slow_wait
seen = []

def killpg(pid, signum):
    seen.append((pid, signum, round(clock[0], 3)))
    if len(seen) == 1:
        # Initial SIGTERM hits P_LEXIT EPERM -> falls back to os.kill(child.pid, SIGTERM).
        assert signum == signal.SIGTERM
        raise PermissionError("fictional leader P_LEXIT EPERM")
    if len(seen) == 2:
        # First drain probe after slow wait sees live descendant out of P_LEXIT -> triggers late SIGTERM.
        assert signum == 0
        return None
    if len(seen) == 3:
        # Late SIGTERM retry refreshes drain_deadline by a fresh 5.0s.
        assert signum == signal.SIGTERM
        return None
    if clock[0] < 107.0:
        # Descendant takes 2.05s past the late SIGTERM (well past the original 105.0s deadline).
        assert signum == 0
        return None
    raise ProcessLookupError

with patch.object(bridge.time, "monotonic", side_effect=monotonic), \
     patch.object(bridge.time, "sleep", side_effect=sleep), \
     patch.object(os, "killpg", side_effect=killpg), \
     patch.object(os, "kill", return_value=None) as kill_pid:
    bridge.stop_child(child)

kill_pid.assert_called_once_with(424247, signal.SIGTERM)
assert seen[:3] == [(424247, signal.SIGTERM, 100.0), (424247, 0, 104.95), (424247, signal.SIGTERM, 104.95)], seen[:3]
assert clock[0] >= 107.0, clock[0]
assert all(sig != signal.SIGKILL for _, sig, _ in seen), "should drain cleanly under refreshed SIGTERM deadline"
"""
        result = subprocess.run([sys.executable, "-I", "-c", script, str(HERE)],
                                capture_output=True, text=True, timeout=15)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_real_surviving_grandchildren_are_drained_and_vm_lock_released(self):
        script = r"""
from contextlib import contextmanager, redirect_stderr, redirect_stdout
import fcntl, io, os, signal, subprocess, sys, time
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, sys.argv[1])
import bridge

stage = Path(sys.argv[2])

@contextmanager
def fixture_directory(path, _root):
    fd = os.open(path, bridge.DIR)
    try:
        yield fd
    finally:
        os.close(fd)

# Attack A: child spawns grandchild holding .vm.lock + stdout, then leader exits immediately.
# Attack J: leader dies on SIGTERM while grandchild ignores SIGTERM (must escalate to SIGKILL).
# Attack K: leader dies in 1ms on SIGTERM while grandchild takes 200ms graceful teardown on SIGTERM.
for idx, mode in enumerate(("A_exited_leader", "J_sigterm_ignored", "K_graceful_200ms"), 1):
    slot_dir = stage / f"gc-{mode}"
    slot_dir.mkdir(mode=0o700)
    lock_path = slot_dir / ".vm.lock"
    if mode == "A_exited_leader":
        grandchild = (
            "import fcntl, os, time\n"
            f"fd = os.open({str(lock_path)!r}, os.O_CREAT | os.O_RDWR, 0o600)\n"
            "fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)\n"
            "os.write(1, b'R')\n"
            "time.sleep(30)\n"
        )
        leader = (
            "import subprocess, sys\n"
            f"subprocess.Popen([sys.executable, '-I', '-c', {grandchild!r}])\n"
        )
    elif mode == "J_sigterm_ignored":
        grandchild = (
            "import fcntl, os, signal, time\n"
            "signal.signal(signal.SIGTERM, signal.SIG_IGN)\n"
            f"fd = os.open({str(lock_path)!r}, os.O_CREAT | os.O_RDWR, 0o600)\n"
            "fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)\n"
            "os.write(1, b'R')\n"
            "time.sleep(30)\n"
        )
        leader = (
            "import subprocess, sys, time\n"
            f"subprocess.Popen([sys.executable, '-I', '-c', {grandchild!r}])\n"
            "time.sleep(30)\n"
        )
    else:
        grandchild = (
            "import fcntl, os, signal, time\n"
            f"fd = os.open({str(lock_path)!r}, os.O_CREAT | os.O_RDWR, 0o600)\n"
            "fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)\n"
            "def slow_exit(_s, _f):\n"
            "    time.sleep(0.2)\n"
            "    os._exit(0)\n"
            "signal.signal(signal.SIGTERM, slow_exit)\n"
            "os.write(1, b'R')\n"
            "time.sleep(30)\n"
        )
        leader = (
            "import subprocess, sys, time\n"
            f"subprocess.Popen([sys.executable, '-I', '-c', {grandchild!r}])\n"
            "time.sleep(30)\n"
        )

    def run_job(_args, _config, work, _reader, cancel):
        (work / "fictional.txt").write_text("fictional")
        real_select_cls = bridge.selectors.DefaultSelector
        class TriggerSelector(real_select_cls):
            def __init__(self):
                super().__init__()
                self._ready = False
            def select(self, timeout=None):
                if not self._ready:
                    events = super().select(timeout)
                    self._ready = True
                    return events
                return []
        with patch.object(bridge.selectors, "DefaultSelector", TriggerSelector):
            bridge.child_output([sys.executable, "-I", "-c", leader], work, 30, cancel)
        return _args.sha, []

    args = SimpleNamespace(run_id=str(idx), attempt="1", job="suite", group=3,
                           sha="a" * 40, config_sha256="b" * 64, command="prepare")
    out, err = io.StringIO(), io.StringIO()
    with patch.multiple(bridge, SLOT=slot_dir, options=lambda: args, installed=lambda _: {},
                        directory=fixture_directory, no_acl=lambda _: True, run_job=run_job), \
         patch.dict(sys.modules, {"runner_shadow": object()}), \
         redirect_stdout(out), redirect_stderr(err):
        rc = bridge.main()
    assert rc == 70, (mode, rc, err.getvalue())
    assert out.getvalue() == "", (mode, out.getvalue())
    assert "installed host tool timed out" in err.getvalue(), (mode, err.getvalue())
    assert not (slot_dir / "bridge/work").exists(), (mode, "bridge/work not cleaned")
    lfd = os.open(lock_path, os.O_RDWR)
    try:
        fcntl.flock(lfd, fcntl.LOCK_EX | fcntl.LOCK_NB)
    finally:
        os.close(lfd)
"""
        result = subprocess.run([sys.executable, "-I", "-c", script, str(HERE), str(self.stage)],
                                capture_output=True, text=True, timeout=30)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_real_child_timeout_after_stdout_eof_still_refuses_and_reaps(self):
        script = r"""
from pathlib import Path
import sys
sys.path.insert(0, sys.argv[1])
import bridge
code = "import os, time; os.close(1); time.sleep(5)"
try:
    bridge.child_output([sys.executable, "-I", "-c", code], Path(sys.argv[2]), 0.05)
except bridge.Refusal as error:
    assert "timed out" in str(error)
else:
    raise AssertionError("post-EOF timeout returned an ordinary exit code")
"""
        result = subprocess.run([sys.executable, "-I", "-c", script, str(HERE), str(self.stage)],
                                capture_output=True, text=True, timeout=15)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_real_child_timeout_does_not_leave_an_ordinary_exit(self):
        script = r"""
from pathlib import Path
import sys
sys.path.insert(0, sys.argv[1])
import bridge
try:
    bridge.child_output([sys.executable, '-I', '-c', 'import time; time.sleep(5)'], Path(sys.argv[2]), 0.05)
except bridge.Refusal as error:
    assert "timed out" in str(error)
else:
    raise AssertionError("timeout returned an ordinary exit code")
"""
        result = subprocess.run([sys.executable, "-I", "-c", script, str(HERE), str(self.stage)], capture_output=True)
        self.assertEqual(result.returncode, 0, result.stderr.decode())

    def test_save_state_cancel_removes_temp_file_and_rolls_back_post_replace_signals(self):
        script = r"""
from contextlib import contextmanager, redirect_stderr, redirect_stdout
import errno, io, json, os, signal, sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

sys.path.insert(0, sys.argv[1])
import bridge

stage = Path(sys.argv[2])
sha = "a" * 40
cfg = "b" * 64
phases = [
    ["oracle", 0, ["db-apply: GREEN — command completed", "ok   db-apply: $ python3 db/apply_harness.py: exit 0, 0.4s"]],
    ["vitest", 0, [" Test Files  1 passed (1)", " Tests  2 passed (2)"]],
]

@contextmanager
def fixture_directory(path, _root=None):
    fd = os.open(path, bridge.DIR)
    try:
        yield fd
    finally:
        os.close(fd)

# 1. Interruption during prepare's save_state fsync leaves no .state.tmp and phases=None.
slot1 = stage / "tmp-clean"
slot1.mkdir(mode=0o700)
real_fsync = os.fsync
fsync_n = [0]
def fsync_cancel(fd):
    fsync_n[0] += 1
    res = real_fsync(fd)
    if fsync_n[0] == 2:
        os.kill(os.getpid(), signal.SIGTERM)
    return res
args1 = SimpleNamespace(run_id="501", attempt="1", job="fixed", group=None, sha=sha, config_sha256=cfg, command="prepare")
out1, err1 = io.StringIO(), io.StringIO()
with patch.multiple(bridge, SLOT=slot1, options=lambda: args1, installed=lambda _: {},
                    directory=fixture_directory, no_acl=lambda _: True,
                    run_job=lambda *_a: (sha, phases)), \
     patch.dict(sys.modules, {"runner_shadow": object()}), \
     patch.object(os, "fsync", side_effect=fsync_cancel), \
     redirect_stdout(out1), redirect_stderr(err1):
    assert bridge.main() == 70
assert out1.getvalue() == ""
assert "host job was interrupted" in err1.getvalue()
assert not (slot1 / "bridge/.state.tmp").exists(), ".state.tmp leaked after cancelled save_state"
assert json.loads((slot1 / "bridge/state.json").read_text())["phases"] is None

# 2. Interruption right after prepare's save_state (inside stdout.write) still wipes phases=None.
slot2 = stage / "post-replace-prepare"
slot2.mkdir(mode=0o700)
args2 = SimpleNamespace(run_id="502", attempt="1", job="fixed", group=None, sha=sha, config_sha256=cfg, command="prepare")
class CancelOnWrite(io.StringIO):
    def write(self, s):
        os.kill(os.getpid(), signal.SIGTERM)
        return super().write(s)
out2, err2 = CancelOnWrite(), io.StringIO()
with patch.multiple(bridge, SLOT=slot2, options=lambda: args2, installed=lambda _: {},
                    directory=fixture_directory, no_acl=lambda _: True,
                    run_job=lambda *_a: (sha, phases)), \
     patch.dict(sys.modules, {"runner_shadow": object()}), \
     redirect_stdout(out2), redirect_stderr(err2):
    assert bridge.main() == 70
assert "host job was interrupted" in err2.getvalue()
assert json.loads((slot2 / "bridge/state.json").read_text())["phases"] is None

# 3. Interruption mid-stdout during emit oracle halts further printing and wipes remaining vitest phase.
slot3 = stage / "mid-emit"
slot3.mkdir(mode=0o700)
args3p = SimpleNamespace(run_id="503", attempt="1", job="fixed", group=None, sha=sha, config_sha256=cfg, command="prepare")
with patch.multiple(bridge, SLOT=slot3, options=lambda: args3p, installed=lambda _: {},
                    directory=fixture_directory, no_acl=lambda _: True,
                    run_job=lambda *_a: (sha, phases)), \
     patch.dict(sys.modules, {"runner_shadow": object()}), \
     redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
    assert bridge.main() == 0
args3o = SimpleNamespace(run_id="503", attempt="1", job="fixed", group=None, sha=sha, config_sha256=cfg, command="emit", phase="oracle")
out3, err3 = CancelOnWrite(), io.StringIO()
with patch.multiple(bridge, SLOT=slot3, options=lambda: args3o, installed=lambda _: {},
                    directory=fixture_directory, no_acl=lambda _: True), \
     patch.dict(sys.modules, {"runner_shadow": object()}), \
     redirect_stdout(out3), redirect_stderr(err3):
    assert bridge.main() == 70
assert "host job was interrupted" in err3.getvalue()
assert "ok   db-apply" not in out3.getvalue(), "emit continued printing lines after interruption"
assert json.loads((slot3 / "bridge/state.json").read_text())["phases"] is None

# 4. Repeated EPERM on late killpg(signum) retries never extends drain_deadline unboundedly.
clock = [500.0]
child = MagicMock()
child.pid = 424299
child.returncode = 0
def flaky_killpg(_pgid, signum):
    if signum == 0:
        return None
    raise PermissionError(errno.EPERM, "persistent late signal EPERM")
with patch.object(bridge.time, "monotonic", side_effect=lambda: clock[0]), \
     patch.object(bridge.time, "sleep", side_effect=lambda dt: clock.__setitem__(0, clock[0] + dt)), \
     patch.object(os, "killpg", side_effect=flaky_killpg):
    try:
        bridge.stop_child(child, reaped=True)
    except bridge.Refusal as err:
        assert "did not stop" in str(err)
    else:
        raise AssertionError("expected Refusal when late killpg retries keep hitting EPERM")
assert 9.9 <= clock[0] - 500.0 <= 10.5, f"unexpected elapsed drain duration: {clock[0] - 500.0}"
"""
        result = subprocess.run([sys.executable, "-I", "-c", script, str(HERE), str(self.stage)],
                                capture_output=True, text=True, timeout=15)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


if __name__ == "__main__":
    if not TEST_READER:
        sys.exit("set LIBRATION_TEST_READER to the checked #880 reader before running fixtures")
    unittest.main()
