"""Exercise the launcher's preflight on Apple silicon without starting a VM."""

import fcntl
import hashlib
import os
from pathlib import Path
import subprocess
import tempfile
import unittest


class JobVMTests(unittest.TestCase):
    def setUp(self):
        self.launcher = os.environ["JOB_VM_BINARY"]
        temporary = tempfile.TemporaryDirectory(dir=os.getcwd())
        self.addCleanup(temporary.cleanup)
        self.folder = Path(temporary.name)
        self.state = self.folder / "slot"
        self.state.mkdir(mode=0o700)
        self.assets = self.folder / "assets"
        self.assets.mkdir()
        self.kernel = self.fixture(self.assets / "kernel.img", b"fictional kernel")
        self.initrd = self.fixture(self.assets / "initrd.img", b"fictional initrd")
        self.root = self.fixture(self.assets / "root.raw", b"fictional root image".ljust(512))
        self.input = self.fixture(self.folder / "snapshot.raw", b"fictional checkout".ljust(512))

    @staticmethod
    def fixture(path, contents):
        path.write_bytes(contents)
        path.chmod(0o444)
        return path

    @staticmethod
    def digest(path):
        return hashlib.sha256(path.read_bytes()).hexdigest()

    def check(self, extra=(), root_digest=None):
        return subprocess.run(
            [self.launcher, "check", str(self.state), str(self.assets), self.digest(self.kernel),
             self.digest(self.initrd), root_digest or self.digest(self.root), str(self.input),
             self.digest(self.input), *extra],
            capture_output=True, text=True, timeout=20,
        )

    def assert_refused(self, result, message):
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn(message, result.stderr)
        self.assertEqual(result.stdout, "")

    def test_sealed_inputs_prepare_and_leave_no_job_files(self):
        result = self.check()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "job-vm: preflight passed\n")
        self.assertEqual(set(self.state.iterdir()), {self.state / ".vm.lock"})

    def test_unsealed_input_is_refused(self):
        self.input.chmod(0o644)
        self.assert_refused(self.check(), "input is not a sealed regular file")
        self.assertFalse((self.state / "job").exists())

    def test_wrong_base_digest_is_refused(self):
        self.assert_refused(self.check(root_digest="0" * 64), "root image digest mismatch")
        self.assertFalse((self.state / "job").exists())

    def test_another_job_holding_this_slot_is_refused(self):
        descriptor = os.open(self.state / ".vm.lock", os.O_CREAT | os.O_RDWR, 0o600)
        with os.fdopen(descriptor, "rb") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            self.assert_refused(self.check(), "slot already in use")

    def test_stale_job_files_are_discarded_before_preflight(self):
        abandoned = self.state / "job"
        abandoned.mkdir(mode=0o700)
        (abandoned / "root.raw").write_bytes(b"fictional leftover marker")
        result = self.check()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse(abandoned.exists())
        self.assertEqual(self.root.read_bytes(), b"fictional root image".ljust(512))

    def test_extra_network_argument_is_refused(self):
        self.assert_refused(self.check(extra=("--network",)), "usage")

    def test_slot_with_additional_permissions_is_refused(self):
        subprocess.run(["/bin/chmod", "+a", "everyone allow list,search", self.state], check=True)
        self.assert_refused(self.check(), "expected a private 0700 directory")


if __name__ == "__main__":
    unittest.main()
