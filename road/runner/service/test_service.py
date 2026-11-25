"""Exercise offline service admission using only temporary fictional paths."""

import hashlib
import io
import json
import os
from pathlib import Path
import plistlib
import subprocess
import sys
import tarfile
import tempfile
import unittest

from prepare import archive_inventory


HERE = Path(__file__).resolve().parent
INSTALL = "/Library/Application Support/LibrationRunner"
PIN = "25a065af409ffa317ab4d5a3b614dd15fc9c40f2172bc1b35a1b1258e919a388"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


class ServiceTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory(dir=Path.cwd())
        self.addCleanup(scratch.cleanup)
        self.folder = Path(scratch.name)
        self.install = self.folder / "installed"
        self.app = self.install / "app"
        self.app.mkdir(parents=True)
        for name in ("_diag", "_work", "_tmp"):
            (self.app / name).mkdir(mode=0o700)
        self.lock = self.install / "listener.lock"
        self.lock.touch(mode=0o600)
        self.guard = self.write(self.install / "runner-service.pl", b"fictional installed guard")
        self.launcher = self.write(self.install / "libration-job-vm", b"fictional launcher", 0o755)
        self.config = self.write(self.app / "config.sh", b"fictional configuration script", 0o755)
        self.listener = self.write(self.app / "bin/Runner.Listener", b"fictional listener", 0o755)
        self.worker = self.write(self.app / "bin/Runner.Worker", b"fictional worker", 0o755)
        self.node = self.write(self.app / "externals/node24/bin/node", b"fictional node", 0o755)
        self.javascript = self.write(self.app / "bin/RunnerService.js", b"fictional javascript")
        (self.app / "bin/relative.link").symlink_to("Runner.Listener")
        app = {
            key: ["directory"] for key in ("bin", "externals", "externals/node24", "externals/node24/bin")
        }
        app.update({str(file.relative_to(self.app)): ["file", digest(file)]
                    for file in (self.config, self.listener, self.worker, self.node, self.javascript)})
        app["bin/relative.link"] = ["symlink", "Runner.Listener"]
        self.manifest = self.write(self.install / "expected.json", json.dumps({
            "archive_sha256": PIN, "guard_sha256": digest(self.guard),
            "launcher_sha256": digest(self.launcher), "app": app,
        }).encode())

    @staticmethod
    def write(path, contents, mode=0o644):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(contents)
        path.chmod(mode)
        return path

    def check(self, command="verify-fixture"):
        return subprocess.run(
            ["/usr/bin/env", "-i", "/usr/bin/perl", HERE / "runner-service.pl", command, self.install],
            capture_output=True, text=True,
        )

    @staticmethod
    def upstream_settings():
        return {
            "agentId": 123, "agentName": "platform-mac-01", "poolId": 45, "poolName": "platform-isolated",
            "disableUpdate": True, "serverUrl": "https://fictional.example.edu/",
            "gitHubUrl": "https://github.com/librationhq", "workFolder": "_work", "isHostedServer": True,
            "useRunnerAdminFlow": True,
        }

    def check_registered(self, settings_bytes):
        self.write(self.app / ".runner", settings_bytes, 0o600)
        # Empty placeholders exercise only metadata. The guard never opens these records.
        for name in (".credentials", ".credentials_rsaparams"):
            self.write(self.app / name, b"", 0o600)
        result = self.check("verify-fixture-registered")
        self.assertEqual((self.app / ".runner").read_bytes(), settings_bytes)
        self.assertFalse(self.lock.read_bytes())
        return result

    def test_registered_guard_reads_pinned_runner_format(self):
        settings = json.dumps(self.upstream_settings(), indent=2).encode()
        for preamble in (b"\xef\xbb\xbf", b""):
            with self.subTest(preamble=bool(preamble)):
                result = self.check_registered(preamble + settings)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stdout, "runner-service: fixture layout verified\n")

    def test_registered_guard_refuses_wrong_routes_and_options(self):
        for key, value in (("gitHubUrl", "https://github.com/librationhq/platform"), ("poolName", "Default"),
                           ("agentName", "fictional-runner"), ("workFolder", "/fictional-work"),
                           ("disableUpdate", 1), ("ephemeral", "false"), ("ephemeral", True),
                           ("monitorSocketAddress", "0"), ("monitorSocketAddress", None), ("isHostedServer", False)):
            with self.subTest(key=key, value=value):
                settings = {**self.upstream_settings(), key: value}
                result = self.check_registered(json.dumps(settings).encode())
                self.assertEqual(result.returncode, 78, result.stdout)
                self.assertIn("registered settings differ from the approved slot", result.stderr)

    def test_registered_guard_refuses_ambiguous_routing_keys(self):
        settings = json.dumps(self.upstream_settings()).encode()
        for additional in (b'"poolName":"Default",', b'"PoolName":"Default",',
                           b'"pool\\u004eame":"Default",'):
            with self.subTest(key=additional):
                result = self.check_registered(b"{" + additional + settings[1:])
                self.assertEqual(result.returncode, 78, result.stdout)
                self.assertIn("ambiguous registered field", result.stderr)

    def test_registered_guard_requires_upstream_field_names_and_one_preamble(self):
        settings = json.dumps(self.upstream_settings()).encode()
        cases = (
            (settings.replace(b'"poolName"', b'"PoolName"'), "unexpected registered field"),
            (b'{"label":"platform-guest",' + settings[1:], "unexpected registered field"),
            (b"\xef\xbb\xbf\xef\xbb\xbf" + settings, "invalid installed JSON"),
        )
        for contents, message in cases:
            with self.subTest(message=message):
                result = self.check_registered(contents)
                self.assertEqual(result.returncode, 78, result.stdout)
                self.assertIn(message, result.stderr)

    def test_launcher_plists_are_native_inactive_outputs_for_two_distinct_domains(self):
        output = self.folder / "plists"
        subprocess.run([sys.executable, HERE / "prepare.py", "plists", output], check=True, capture_output=True)
        agent = plistlib.loads((output / "launch-agent.plist").read_bytes())
        daemon = plistlib.loads((output / "launch-daemon.plist").read_bytes())
        for path in output.iterdir():
            subprocess.run(["/usr/bin/plutil", "-lint", path], check=True, capture_output=True)
        self.assertEqual(agent["ProgramArguments"], ["/usr/bin/env", "-i", "/usr/bin/perl",
                                                    INSTALL + "/runner-service.pl", "listen"])
        self.assertEqual(daemon.pop("UserName"), "libration-ci")
        self.assertEqual(agent, daemon)
        self.assertNotIn("EnvironmentVariables", agent)
        self.assertNotIn("StandardOutPath", agent)

    def test_unpinned_archive_is_refused_before_any_output(self):
        output = self.folder / "unverified"
        archive = self.write(self.folder / "fictional.tar.gz", b"fictional archive")
        result = subprocess.run([sys.executable, HERE / "prepare.py", "inventory", archive,
                                 digest(self.launcher), digest(self.guard), output], capture_output=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(b"official runner archive SHA-256 differs", result.stderr)
        self.assertFalse(output.exists())

    def test_installed_witness_needs_no_registration_files(self):
        result = self.check()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "runner-service: fixture layout verified\n")
        self.assertFalse((self.app / ".runner").exists())

    def test_changed_listener_and_replaced_launcher_are_refused(self):
        before = self.listener.read_bytes()
        self.listener.write_bytes(b"fictional drift")
        self.assertIn("installed vendor inventory differs", self.check().stderr)
        self.listener.write_bytes(before)
        self.launcher.write_bytes(b"fictional launcher drift")
        self.assertIn("installed launcher digest differs", self.check().stderr)

    def test_unsafe_ancestor_is_refused(self):
        (self.app / "externals").chmod(0o775)
        result = self.check()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("unsafe installed directory", result.stderr)

    def test_extra_environment_file_and_writable_manifest_are_refused(self):
        override = self.write(self.app / ".env", b"FIXTURE_ONLY=1\n")
        self.assertIn("installed vendor inventory differs", self.check().stderr)
        override.unlink()
        self.manifest.chmod(0o666)
        self.assertIn("unsafe trusted file", self.check().stderr)

    def test_private_state_paths_cannot_be_links_or_share_the_lock(self):
        (self.app / "_tmp").rmdir()
        (self.app / "_tmp").symlink_to("_work")
        self.assertIn("unsafe writable state", self.check().stderr)
        (self.app / "_tmp").unlink()
        (self.app / "_tmp").mkdir(mode=0o700)
        os.link(self.lock, self.folder / "second-name")
        self.assertIn("unsafe writable state", self.check().stderr)

    def test_extra_acl_is_refused(self):
        subprocess.run(["/bin/chmod", "+a", "everyone allow append", self.javascript], check=True)
        self.assertIn("unexpected installed ACL", self.check().stderr)

    def test_fixture_path_cannot_be_used_for_listen(self):
        result = subprocess.run(
            ["/usr/bin/env", "-i", "/usr/bin/perl", HERE / "runner-service.pl", "listen", self.install],
            capture_output=True, text=True,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("expected a fixed service command", result.stderr)

    def test_inventory_from_synthetic_archive_does_not_extract_files(self):
        files = ["config.sh", "bin/Runner.Listener", "bin/Runner.Worker", "bin/RunnerService.js",
                 "externals/node24/bin/node"]
        data = b"fictional archive content"
        stream = io.BytesIO()
        with tarfile.open(fileobj=stream, mode="w:gz") as archive:
            for name in files:
                item = tarfile.TarInfo(f"./{name}")
                item.size = len(data)
                archive.addfile(item, io.BytesIO(data))
            link = tarfile.TarInfo("bin/reference")
            link.type = tarfile.SYMTYPE
            link.linkname = "Runner.Listener"
            archive.addfile(link)
        stream.seek(0)
        before = set(self.folder.iterdir())
        inventory = archive_inventory(stream)
        self.assertEqual(inventory["bin/reference"], ["symlink", "Runner.Listener"])
        self.assertEqual(inventory["bin"], ["directory"])
        self.assertEqual(inventory["bin/Runner.Listener"], ["file", hashlib.sha256(data).hexdigest()])
        self.assertEqual(set(self.folder.iterdir()), before)


if __name__ == "__main__":
    unittest.main()
