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

def already_produced(args, _config, _work, comparator):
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


if __name__ == "__main__":
    if not TEST_READER:
        sys.exit("set LIBRATION_TEST_READER to the checked #880 reader before running fixtures")
    unittest.main()
