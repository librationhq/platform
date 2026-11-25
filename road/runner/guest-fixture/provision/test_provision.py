import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile
import unittest
from unittest import mock

import artifact_metadata
import provision


class Provision(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.vendor = self.root / "vendor"
        self.vendor.mkdir()
        (self.vendor / "modules").mkdir()
        self.files = {
            "kernel.img": b"fictional guest kernel",
            "busybox": b"fictional shell",
            "modules/000.ko": b"fictional block driver",
        }
        self.package_sha = {
            provision.KERNEL[0]: "a" * 64,
            provision.BUSYBOX[0]: provision.BUSYBOX_SHA,
        }
        for name, body in self.files.items():
            (self.vendor / name).write_bytes(body)
        self.manifest = {"packages": self.package_sha, "files": {
            name: hashlib.sha256(body).hexdigest() for name, body in self.files.items()
        }}
        (self.vendor / "vendor.json").write_text(json.dumps(self.manifest))
        self.provenance = provision.provenance_record(
            "a" * 40, self.package_sha, dict.fromkeys(provision.INRELEASE, "b" * 64),
        )

    def unpack(self, archive, digest, output):
        return subprocess.run(
            [sys.executable, "-I", provision.__file__, "unpack", str(archive), digest, str(output)],
            text=True, capture_output=True,
        )

    def make_bundle(self):
        archive = self.root / "vendor.tar.gz"
        return archive, provision.seal(self.vendor, self.provenance, archive)

    def test_deterministic_round_trip_through_normal_unpack_command(self):
        archive, digest = self.make_bundle()
        again = self.root / "again.tar.gz"
        self.assertEqual(provision.seal(self.vendor, self.provenance, again), digest)
        self.assertEqual(archive.read_bytes(), again.read_bytes())
        self.assertEqual(archive.stat().st_mode & 0o777, 0o444)
        output = self.root / "installed"
        result = self.unpack(archive, digest, output)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("status=unpacked", result.stdout)
        self.assertIn(hashlib.sha256((self.vendor / "vendor.json").read_bytes()).hexdigest(),
                      result.stdout)
        self.assertEqual((output / "vendor" / "vendor.json").read_bytes(),
                         (self.vendor / "vendor.json").read_bytes())
        for name, body in self.files.items():
            path = output / "vendor" / name
            self.assertEqual(path.read_bytes(), body)
            self.assertEqual(path.stat().st_mode & 0o777, 0o444)

    def test_wrong_transport_digest_and_existing_destination_are_refused(self):
        archive, digest = self.make_bundle()
        output = self.root / "installed"
        wrong = self.unpack(archive, "0" * 64, output)
        self.assertNotEqual(wrong.returncode, 0)
        self.assertIn("bundle SHA-256 mismatch", wrong.stderr)
        self.assertFalse(output.exists())
        output.mkdir()
        marker = output / "fictional-marker"
        marker.write_bytes(b"still here")
        existing = self.unpack(archive, digest, output)
        self.assertNotEqual(existing.returncode, 0)
        self.assertEqual(marker.read_bytes(), b"still here")

    def test_screened_output_refuses_wrong_inventory(self):
        (self.vendor / "kernel.img").write_bytes(b"changed fictional bytes")
        with self.assertRaisesRegex(ValueError, "vendor digest mismatch"):
            self.make_bundle()

    def test_bundle_refuses_unexpected_member_with_matching_transport_digest(self):
        archive = self.root / "extra.tar.gz"
        with tarfile.open(archive, "w:gz") as bundle:
            member = tarfile.TarInfo("vendor/unexpected.txt")
            body = b"fictional extra file"
            member.size = len(body)
            bundle.addfile(member, io.BytesIO(body))
        digest = hashlib.sha256(archive.read_bytes()).hexdigest()
        output = self.root / "installed"
        result = self.unpack(archive, digest, output)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("unexpected bundle member", result.stderr)
        self.assertFalse(output.exists())

    def test_authenticated_index_records_require_exact_identity_and_unique_hash(self):
        name, version, arch = provision.KERNEL

        def record(candidate_version, candidate_arch, digest):
            return (f"Package: {name}\nVersion: {candidate_version}\n"
                    f"Architecture: {candidate_arch}\nSHA256: {digest}\n")

        exact = record(version, arch, "a" * 64)
        unrelated = record("fictional-version", arch, "b" * 64)
        self.assertEqual(provision.archive_digest(exact + "\n" + unrelated, provision.KERNEL), "a" * 64)
        with self.assertRaisesRegex(ValueError, "unavailable"):
            provision.archive_digest(unrelated, provision.KERNEL)
        with self.assertRaisesRegex(ValueError, "ambiguous"):
            provision.archive_digest(exact + "\n" + record(version, arch, "b" * 64), provision.KERNEL)

    def test_fresh_apt_state_uses_signed_sources_and_downloads_exact_versions(self):
        work = self.root / "apt"
        work.mkdir()

        def fake_apt(argv, *, cwd, env, text):
            self.assertTrue(text)
            self.assertEqual(env["HOME"], str(work))
            self.assertEqual(cwd, work / "packages")
            config = Path(env["APT_CONFIG"]).read_text()
            for setting in (
                'APT::Get::AllowUnauthenticated "false";',
                'Acquire::AllowInsecureRepositories "false";',
                'Acquire::Check-Valid-Until "true";',
                'APT::Update::Error-Mode "any";',
            ):
                self.assertIn(setting, config)
            if argv == ["/usr/bin/apt-get", "update"]:
                sources = (work / "sources.list").read_text()
                self.assertEqual(sources.count(f"signed-by={provision.KEYRING}"), 2)
                for name in provision.INRELEASE:
                    (work / "lists" / name).write_text("fictional authenticated release")
                return ""
            if len(argv) == 3 and argv[:2] == ["/usr/bin/apt-cache", "show"]:
                for name, version, arch in (provision.KERNEL, provision.BUSYBOX):
                    if argv[2] == f"{name}:{arch}":
                        return (f"Package: {name}\nVersion: {version}\nArchitecture: {arch}\n"
                                f"SHA256: {self.package_sha[name]}\n")
                self.fail(f"unexpected query {argv}")
            names = [f"{name}:{arch}={version}" for name, version, arch
                     in (provision.KERNEL, provision.BUSYBOX)]
            self.assertEqual(argv, ["/usr/bin/apt-get", "download", *names])
            for name, version, arch in (provision.KERNEL, provision.BUSYBOX):
                (cwd / f"{name}_{version}_{arch}.deb").write_text("fictional package")
            return ""

        with mock.patch.object(provision.subprocess, "check_output", side_effect=fake_apt) as apt:
            kernel, busybox, package_sha, releases = provision.apt_download(work)
        self.assertEqual(apt.call_count, 4)
        self.assertTrue(kernel.is_file())
        self.assertTrue(busybox.is_file())
        self.assertEqual(package_sha, self.package_sha)
        self.assertEqual(set(releases), set(provision.INRELEASE))

    def test_build_refuses_wrong_builder_without_contacting_package_archive(self):
        if sys.platform.startswith("linux"):
            self.skipTest("test exercised from the offline Mac development workspace")
        result = subprocess.run(
            [sys.executable, "-I", provision.__file__, "build", "a" * 40, str(self.root / "build")],
            text=True, capture_output=True,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("requires native Debian 13 arm64", result.stderr)
        self.assertFalse((self.root / "build").exists())


class Artifacts(unittest.TestCase):
    def setUp(self):
        self.directory = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.sha = "1" * 40
        self.digest = "2" * 64
        self.run_id = 101
        self.repo = {"id": 201, "full_name": "librationhq/platform", "private": True}
        self.run = {
            "id": self.run_id, "run_attempt": 2, "path": artifact_metadata.WORKFLOW,
            "event": "push", "head_branch": "main", "head_sha": self.sha,
            "repository": self.repo.copy(), "head_repository": self.repo.copy(),
            "status": "completed", "conclusion": "success",
        }
        self.asset = {
            "id": 301, "expired": False, "digest": f"sha256:{'3' * 64}",
            "name": f"guest-fixture-arm64-{self.sha}-2-{self.digest}",
            "workflow_run": {
                "id": self.run_id, "head_branch": "main", "head_sha": self.sha,
                "repository_id": self.repo["id"], "head_repository_id": self.repo["id"],
            },
        }

    def inspect(self, artifacts, total=None):
        run, listed = self.directory / "run.json", self.directory / "artifacts.json"
        run.write_text(json.dumps(self.run))
        listed.write_text(json.dumps({
            "total_count": len(artifacts) if total is None else total, "artifacts": artifacts,
        }))
        return subprocess.run(
            [sys.executable, "-I", artifact_metadata.__file__, str(self.run_id), self.sha,
             str(run), str(listed)],
            capture_output=True, text=True,
        )

    def test_recovers_only_current_attempt_inner_sha(self):
        earlier = dict(self.asset, id=302, name=f"guest-fixture-arm64-{self.sha}-1-{'4' * 64}")
        result = self.inspect([earlier, self.asset])
        self.assertEqual(result.returncode, 0, result.stderr)
        receipt = json.loads(result.stdout)
        self.assertEqual(receipt["artifact_id"], 301)
        self.assertEqual(receipt["run_attempt"], 2)
        self.assertEqual(receipt["inner_sha256"], self.digest)
        self.assertNotIn("3" * 64, result.stdout)

    def test_refuses_ambiguous_incomplete_and_expired_results(self):
        second = dict(self.asset, id=302, name=f"guest-fixture-arm64-{self.sha}-2-{'4' * 64}")
        for assets, count in (([self.asset, second], None), ([self.asset], 2),
                              ([dict(self.asset, expired=True)], None), ([], None)):
            with self.subTest(assets=assets, count=count):
                result = self.inspect(assets, count)
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(result.stdout, "")

    def test_refuses_wrong_run_and_malformed_inner_sha(self):
        for field, value in (("id", self.run_id + 1), ("path", ".github/workflows/checks.yml"),
                             ("event", "pull_request"), ("head_branch", "other"),
                             ("head_sha", "0" * 40), ("run_attempt", 3),
                             ("conclusion", "failure")):
            with self.subTest(field=field):
                original = self.run[field]
                self.run[field] = value
                self.assertNotEqual(self.inspect([self.asset]).returncode, 0)
                self.run[field] = original
        self.assertNotEqual(self.inspect([dict(self.asset, name=f"guest-fixture-arm64-{self.sha}-2-short")]).returncode, 0)
        wrong_repo = dict(self.asset["workflow_run"], head_repository_id=202)
        self.assertNotEqual(self.inspect([dict(self.asset, workflow_run=wrong_repo)]).returncode, 0)


if __name__ == "__main__":
    unittest.main()
