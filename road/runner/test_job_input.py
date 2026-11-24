"""Exercise the guest input packer with fictional repositories and files."""
import base64
import hashlib
import json
import os
from pathlib import Path
import stat
import subprocess
import sys
import tarfile
import tempfile
import unittest

PACKER = Path(__file__).resolve().with_name("job_input.py")


@unittest.skipUnless(sys.platform == "darwin", "the trusted input packer provisions the Mac host")
class GuestInput(unittest.TestCase):
    def setUp(self):
        parent = tempfile.TemporaryDirectory()
        self.addCleanup(parent.cleanup)
        self.root = Path(parent.name).resolve()
        self.checkout = self.root / "checkout"
        self.checkout.mkdir()
        self.stage = self.root / "stage"
        self.stage.mkdir(mode=0o700)
        self.git("init", "-q")
        self.write("src/example.txt", "fictional@example.edu\n")
        demo = self.write("tools/demo", "plain fictional executable\n")
        demo.chmod(0o755)
        self.sha = self.commit()

    def git(self, *args):
        return subprocess.check_output(["/usr/bin/git", "-C", str(self.checkout), "-c", "user.name=Fictional",
                                        "-c", "user.email=runner@example.edu", "-c", "commit.gpgsign=false",
                                        "-c", "core.hooksPath=/dev/null", *args], text=True).strip()

    def write(self, name, text):
        path = self.checkout / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def commit(self):
        self.git("add", "--all")
        self.git("commit", "-qm", "Fictional guest-input fixture")
        return self.git("rev-parse", "HEAD")

    def pack(self, *options, output="input.raw", job="suite", sha=None, group=1):
        args = [sys.executable, "-I", str(PACKER), "--checkout", str(self.checkout), "--sha", sha or self.sha,
                "--job", job, "--output", str(self.stage / output)]
        if group is not None:
            args.extend(["--group", str(group)])
        return subprocess.run([*args, *options], text=True, capture_output=True)

    def require_refusal(self, reason, **options):
        result = self.pack(**options)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(reason, result.stderr)
        self.assertEqual(result.stdout, "")
        self.assertFalse((self.stage / options.get("output", "input.raw")).exists())

    def test_exact_regular_sparse_bytes_and_deterministic_manifest(self):
        self.write("ignored.txt", "fictional untracked file")
        self.write("src/.env-fixture", "fictional excluded sparse file")
        self.git("add", "src/.env-fixture")
        self.git("commit", "-qm", "Fictional sparse witness")
        self.sha = self.git("rev-parse", "HEAD")
        self.git("update-index", "--skip-worktree", "src/.env-fixture")
        (self.checkout / "src/.env-fixture").unlink()
        result = self.pack(group=8)
        self.assertEqual(result.returncode, 0, result.stderr)
        again = self.pack(group=8, output="another.raw")
        self.assertEqual(again.returncode, 0, again.stderr)
        raw = self.stage / "input.raw"
        self.assertEqual(stat.S_IMODE(raw.stat().st_mode), 0o444)
        self.assertEqual(raw.stat().st_size % 512, 0)
        self.assertEqual(result.stdout.strip(), hashlib.sha256(raw.read_bytes()).hexdigest())
        self.assertEqual(raw.read_bytes(), (self.stage / "another.raw").read_bytes())
        with tarfile.open(raw, "r:") as archive:
            self.assertEqual(archive.getnames(), ["manifest.json", "tree/src/example.txt", "tree/tools/demo"])
            manifest = json.load(archive.extractfile("manifest.json"))
            self.assertEqual(manifest, {"schema": "libration-job-input-1", "sha": self.sha, "job": "suite", "group": 8})
            self.assertEqual(archive.extractfile("tree/src/example.txt").read(), b"fictional@example.edu\n")
            self.assertEqual(archive.getmember("tree/tools/demo").mode, 0o755)

    def test_fixed_and_group_validation(self):
        self.require_refusal("group", group=9)
        self.require_refusal("group", job="fixed")
        result = self.pack(job="fixed", group=None)
        self.assertEqual(result.returncode, 0, result.stderr)
        with tarfile.open(self.stage / "input.raw", "r:") as archive:
            self.assertIsNone(json.load(archive.extractfile("manifest.json"))["group"])

    def test_valid_release_branch_produces_the_same_input_as_its_commit(self):
        self.git("switch", "--detach", self.sha)
        detached = self.pack(output="detached.raw")
        self.assertEqual(detached.returncode, 0, detached.stderr)

        release = "release/1.0+trial"
        self.git("check-ref-format", "--branch", release)
        self.git("switch", "--quiet", "-c", release, self.sha)
        self.assertEqual(self.git("rev-parse", "HEAD"), self.sha)
        named = self.pack(output="named.raw")
        self.assertEqual(named.returncode, 0, named.stderr)
        self.assertEqual((self.stage / "named.raw").read_bytes(), (self.stage / "detached.raw").read_bytes())

    def test_unicode_branch_produces_same_input_with_loose_and_packed_refs(self):
        branch = "release/équipe"
        self.git("check-ref-format", "--branch", branch)
        self.git("switch", "--quiet", "-c", branch, self.sha)
        loose_file = self.checkout / ".git/refs/heads" / branch
        self.assertTrue(loose_file.is_file())
        loose = self.pack(output="loose.raw")
        self.assertEqual(loose.returncode, 0, loose.stderr)

        self.git("pack-refs", "--all", "--prune")
        self.assertFalse(loose_file.exists())
        self.assertEqual(self.git("rev-parse", "HEAD"), self.sha)
        packed = self.pack(output="packed.raw")
        self.assertEqual(packed.returncode, 0, packed.stderr)
        self.assertEqual((self.stage / "loose.raw").read_bytes(), (self.stage / "packed.raw").read_bytes())

    def test_ref_chain_stays_within_gits_resolution_bound(self):
        tip = self.git("symbolic-ref", "HEAD")
        for depth in range(1, 5):
            alias = f"refs/heads/fixture-alias-{depth}"
            self.git("symbolic-ref", alias, tip)
            tip = alias
        self.git("symbolic-ref", "HEAD", "refs/heads/fixture-alias-3")
        self.assertEqual(self.git("rev-parse", "--verify", "HEAD"), self.sha)
        supported = self.pack(output="supported.raw")
        self.assertEqual(supported.returncode, 0, supported.stderr)
        self.git("symbolic-ref", "HEAD", tip)
        self.require_refusal("invalid checked-out SHA")

    def test_ref_validation_retains_namespace_and_no_follow_checks(self):
        self.git("tag", "fictional", self.sha)
        head = self.checkout / ".git/HEAD"
        head.write_bytes(b"ref: refs/tags/fictional\n")
        self.require_refusal("invalid checked-out ref")
        head.write_bytes(b"ref: refs/heads/../tags/fictional\n")
        self.require_refusal("invalid checked-out ref")
        head.write_bytes(b"ref: refs/heads/fictional\n")
        (self.checkout / ".git/refs/heads/fictional").symlink_to("../tags/fictional")
        self.require_refusal("cannot safely read the checkout")

    def test_excludes_casefolded_founder_walls_and_env_names(self):
        for name in ("ShEeTs/fixture.txt", "exchange/Sealed-Lane/fixture.txt", "folder/DoSSieR-fictional.txt",
                     "Crucible/aNsWeRs-fictitious.txt", "src/.ENV.local/example.txt"):
            self.write(name, "fictional forbidden path")
        self.sha = self.commit()
        result = self.pack()
        self.assertEqual(result.returncode, 0, result.stderr)
        with tarfile.open(self.stage / "input.raw", "r:") as archive:
            self.assertEqual(archive.getnames(), ["manifest.json", "tree/src/example.txt", "tree/tools/demo"])

    def test_reserved_credential_paths_refuse_the_entire_archive(self):
        for k, name in enumerate(("src/.CREDENTIALS", "src/fictional.KEY/placeholder.txt", "src/cert.PEM/wrong-kind.txt")):
            with self.subTest(name=name):
                path = self.write(name, "fictional contents that must not be exported")
                self.sha = self.commit()
                self.require_refusal("reserved credential path", output=f"refused-{k}.raw")
                self.assertEqual(list(self.stage.iterdir()), [])
                path.unlink()

    def test_public_pem_is_preserved_and_private_or_mixed_pem_refuses(self):
        beginning = b"-----BEGIN CERTIFICATE-----\n"
        ending = b"-----END CERTIFICATE-----\n"
        cert = beginning + base64.b64encode(b"Amber trust example for a training ledger.") + b"\n" + ending
        path = self.write("packages/demo/tests/fixtures/secondary.PEM", cert.decode("ascii").replace("\n", "\r\n"))
        self.sha = self.commit()
        result = self.pack(output="public.raw")
        self.assertEqual(result.returncode, 0, result.stderr)
        with tarfile.open(self.stage / "public.raw", "r:") as archive:
            self.assertEqual(archive.extractfile("tree/packages/demo/tests/fixtures/secondary.PEM").read(), cert.replace(b"\n", b"\r\n"))

        private = b"-----BEGIN " + b"PRIVATE KEY-----\n" + b"fictional private marker\n"
        for data in (b"unlabelled placeholder\n", cert + cert, private, cert + private,
                     beginning + base64.b64encode(private) + b"\n" + ending,
                     beginning + base64.b64encode(b"\x30\x06\x02\x01\x00\x04\x01\x00") + b"\n" + ending):
            with self.subTest(length=len(data)):
                path.write_bytes(data)
                self.sha = self.commit()
                self.require_refusal("credential")
                self.assertEqual(list(self.stage.iterdir()), [self.stage / "public.raw"])

    def test_plain_certificate_placeholder_requires_a_tracked_test_fixture(self):
        beginning = b"-----BEGIN CERTIFICATE-----\n"
        ending = b"-----END CERTIFICATE-----\n"
        ordinary = beginning + base64.b64encode(b"Amber trust example for a training ledger.") + b"\n" + ending
        path = self.write("certs/ordinary.pem", ordinary.decode("ascii"))
        self.sha = self.commit()
        self.require_refusal("credential material")
        path.unlink()
        self.write("packages/demo/tests/golden/opaque.pem", (beginning +
                   base64.b64encode(b"AbCdEfGhIjKlMnOpQrStUvWxYz") + b"\n" + ending).decode("ascii"))
        self.sha = self.commit()
        self.require_refusal("credential material")
        self.assertEqual(list(self.stage.iterdir()), [])

    def test_rejects_dirty_index_and_worktree(self):
        self.write("src/example.txt", "dirty bytes")
        self.require_refusal("checkout bytes")
        self.git("add", "src/example.txt")
        self.require_refusal("index differs")

    def test_refuses_skip_worktree_on_a_permitted_product_path(self):
        self.git("update-index", "--skip-worktree", "src/example.txt")
        self.require_refusal("unexpected sparse skip")

    def test_refuses_public_mode_and_extended_acl_on_the_stage(self):
        self.stage.chmod(0o755)
        self.require_refusal("mode-0700")
        self.stage.chmod(0o700)
        subprocess.run(["/bin/chmod", "+a", "everyone allow list,search", str(self.stage)],
                       check=True, capture_output=True)
        self.assertEqual(stat.S_IMODE(self.stage.stat().st_mode), 0o700)
        self.require_refusal("extended ACL")
        self.assertEqual(list(self.stage.iterdir()), [])

    def test_rejects_other_head_even_if_git_objects_exist(self):
        original = self.sha
        self.write("src/example.txt", "new fictional bytes")
        self.commit()
        self.require_refusal("checked-out SHA", sha=original)

    def test_refuses_tracked_links(self):
        (self.checkout / "file-link").symlink_to("src/example.txt")
        self.sha = self.commit()
        self.require_refusal("unsupported tracked file kind")

    def test_refuses_untracked_symlink_ancestor_and_hardlink(self):
        outside = self.root / "fictional"
        outside.mkdir()
        (outside / "example.txt").write_text("fictional@example.edu\n")
        (self.checkout / "src/example.txt").unlink()
        os.link(outside / "example.txt", self.checkout / "src/example.txt")
        self.require_refusal("unsafe checkout file")
        (self.checkout / "src/example.txt").unlink()
        (self.checkout / "src").rmdir()
        (self.checkout / "src").symlink_to(outside)
        self.require_refusal("unsafe checkout file")

    def test_does_not_read_checkout_git_configuration(self):
        # An unreadable configuration would stop git run directly against this directory.
        self.write(".git/config", "[ invalid")
        result = self.pack()
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_key_shape_is_refused_without_printing_the_match(self):
        marker = "-----BEGIN " + "PRIVATE KEY-----"
        self.write("src/example.txt", marker + "\nfictional placeholder\n")
        self.sha = self.commit()
        result = self.pack()
        self.assertEqual(result.returncode, 1)
        self.assertIn("credential shape", result.stderr)
        self.assertNotIn(marker, result.stderr)
        self.assertFalse((self.stage / "input.raw").exists())

    def test_existing_output_is_never_replaced(self):
        disk = self.stage / "input.raw"
        disk.write_bytes(b"existing fictional output")
        result = self.pack()
        self.assertEqual(result.returncode, 1)
        self.assertIn("output already exists", result.stderr)
        self.assertEqual(disk.read_bytes(), b"existing fictional output")


if __name__ == "__main__":
    unittest.main()
