"""Offline staging witnesses. Run with python3 road/runner/test-stage-macos.py."""

import hashlib
import io
import os
from pathlib import Path
import subprocess
import tarfile
import tempfile
import unittest


ENTRY = Path(__file__).with_name("stage-macos.sh")
ENTRY_BASE = 'main "$@"'
RUNNER_PIN = "25a065af409ffa317ab4d5a3b614dd15fc9c40f2172bc1b35a1b1258e919a388"


@unittest.skipUnless(os.uname().sysname == "Darwin", "requires macOS system tools")
class Stage(unittest.TestCase):
    def setUp(self):
        root = self.enterContext(tempfile.TemporaryDirectory())
        self.root = Path(root)
        self.home = self.root / "home"
        self.home.mkdir(mode=0o700)
        self.archive = self.root / "fixture.tar.gz"
        self.create_archive()

    def create_archive(self, link="../bin/Runner.Listener"):
        with tarfile.open(self.archive, "w:gz") as archive:
            for name in ["config.sh", "run.sh", "bin/Runner.Listener", "bin/Runner.Worker"]:
                data = b"#!/bin/sh\nprintf 'fictional executable ran\\n' >&2\nexit 97\n"
                member = tarfile.TarInfo(name)
                member.mode = 0o755
                member.size = len(data)
                archive.addfile(member, io.BytesIO(data))
            member = tarfile.TarInfo("externals/internal")
            member.type = tarfile.SYMTYPE
            member.linkname = link
            archive.addfile(member)

    def stage(self, source=True, pin=None):
        # Exercise the production staging functions with a fake home and archive.
        # The actual command has no override for identity, home, version, or digest.
        original = ENTRY.read_text()
        self.assertTrue(original.rstrip().endswith(ENTRY_BASE))
        self.assertEqual(original.count(RUNNER_PIN), 1)
        digest = pin or hashlib.sha256(self.archive.read_bytes()).hexdigest()
        fixture = original.removesuffix(ENTRY_BASE + "\n").replace(RUNNER_PIN, digest)
        fixture += 'configure_environment\nrunner_uid=$(/usr/bin/id -u)\n'
        fixture += 'stage "$@"\n'
        command = ["/bin/sh", "-s", "--", str(self.home)]
        if source:
            command.append(str(self.archive))
        return subprocess.run(command, input=fixture, text=True, capture_output=True)

    def test_stages_inert_release_and_reuses_verified_installation(self):
        first = self.stage()
        self.assertEqual(first.returncode, 0, first.stderr)
        self.assertIn("status=staged", first.stdout)
        self.assertNotIn("fictional executable ran", first.stderr)
        installed = self.home / ".libration-runner" / "2.338.2"
        mode = installed.stat().st_mode & 0o777
        self.assertEqual(mode, 0o700)
        self.assertTrue((installed / "app" / "externals" / "internal").is_symlink())
        self.archive.unlink()
        digest = hashlib.sha256((installed / "release.tar.gz").read_bytes()).hexdigest()
        second = self.stage(source=False, pin=digest)
        self.assertEqual(second.returncode, 0, second.stderr)
        self.assertIn("status=already-staged", second.stdout)

    def test_digest_mismatch_leaves_no_published_installation(self):
        result = self.stage(pin="0" * 64)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("archive SHA-256 does not match", result.stderr)
        self.assertEqual(list((self.home / ".libration-runner").iterdir()), [])

    def test_link_outside_package_is_refused(self):
        self.create_archive(link="../../release.tar.gz")
        result = self.stage()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("unsafe archive or payload", result.stderr)
        self.assertEqual(list((self.home / ".libration-runner").iterdir()), [])

    def test_changed_installed_payload_is_preserved_and_reported(self):
        first = self.stage()
        self.assertEqual(first.returncode, 0, first.stderr)
        listener = self.home / ".libration-runner/2.338.2/app/bin/Runner.Listener"
        listener.write_text("fictional changed file")
        result = self.stage()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("existing payload differs", result.stderr)
        self.assertEqual(listener.read_text(), "fictional changed file")

    def test_writable_or_linked_staging_directory_is_refused(self):
        private = self.home / ".libration-runner"
        private.mkdir(mode=0o700)
        private.chmod(0o770)
        result = self.stage()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("unsafe staging directory", result.stderr)
        private.rmdir()
        private.symlink_to(self.root, target_is_directory=True)
        result = self.stage()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("unsafe staging directory", result.stderr)

    def test_other_account_acl_on_private_staging_directory_is_refused(self):
        private = self.home / ".libration-runner"
        private.mkdir(mode=0o700)
        subprocess.run(
            ["/bin/chmod", "+a", "everyone allow add_file", str(private)],
            check=True,
            capture_output=True,
        )
        result = self.stage()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("unsafe staging directory", result.stderr)

    def test_held_lock_cannot_be_removed_by_another_invocation(self):
        private = self.home / ".libration-runner"
        private.mkdir(mode=0o700)
        lock = private / ".stage-lock"
        lock.mkdir(mode=0o700)
        result = self.stage()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("stage lock is held", result.stderr)
        self.assertTrue(lock.is_dir())

    @unittest.skipIf(os.getuid() == 0, "run as an ordinary desktop account")
    def test_real_entry_refuses_non_runner_identity(self):
        username = subprocess.check_output(["/usr/bin/id", "-un"], text=True).strip()
        if username == "libration-ci":
            self.skipTest("this is the reserved runner account")
        result = subprocess.run(
            ["/bin/sh", str(ENTRY), str(self.archive)],
            text=True,
            capture_output=True,
            env={"HOME": str(self.home), "PATH": str(self.root)},
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("requires the dedicated macOS standard account", result.stderr)
        self.assertEqual(list(self.home.iterdir()), [])


if __name__ == "__main__":
    unittest.main()
