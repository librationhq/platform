"""Attack on #882 at ef2bf5cf: the job input must carry the tree GitHub's suite checkout carries.

Failure named first: the packer exits 0 and prints a digest, yet withholds a tracked, non-walled file that the
protected sparse checkout (checks.yml's suite job: the founder's walls and `.env*`) checks out. Today's tree holds
one such file, packages/spine/tests/golden/proof_export_v1_ca.pem, a public certificate the proof-export test
reads; inside the guest that test errors while GitHub's runner passes it, and nothing in the input says a file was
withheld. Fictional repositories and bytes only. Run: python3.14 road/runner/test_job_input_attack.py -v
"""
import subprocess
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path

PACKER = Path(__file__).resolve().with_name("job_input.py")
# The suite job's sparse list (.github/workflows/checks.yml, job `suite`), as the protected producer applies it.
PROTECTED = ["/*", "!/sheets/", "!/exchange/founder-lane/", "!/exchange/sealed-lane/", "!*DOSSIER*",
             "!/crucible/ANSWERS*", "!.env*"]
CERTIFICATE = (b"-----BEGIN CERTIFICATE-----\nRmljdGlvbmFsIHB1YmxpYyBjZXJ0aWZpY2F0ZQ==\n"
               b"-----END CERTIFICATE-----\n")


@unittest.skipUnless(sys.platform == "darwin", "the trusted input packer provisions the Mac host")
class JobInputCarriesTheCheckedOutTree(unittest.TestCase):
    def setUp(self):
        parent = tempfile.TemporaryDirectory()
        self.addCleanup(parent.cleanup)
        self.root = Path(parent.name).resolve()
        self.origin = self.root / "origin"
        self.origin.mkdir()
        self.stage = self.root / "stage"
        self.stage.mkdir(mode=0o700)

    def git(self, where, *args):
        return subprocess.check_output(["/usr/bin/git", "-C", str(where), "-c", "user.name=Fictional",
                                        "-c", "user.email=runner@example.edu", "-c", "commit.gpgsign=false",
                                        "-c", "core.hooksPath=/dev/null", "-c", "protocol.file.allow=always",
                                        "-c", "advice.detachedHead=false", *args], text=True).strip()

    def commit(self, files):
        self.git(self.origin, "init", "-q")
        for name, data in files.items():
            path = self.origin / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        self.git(self.origin, "add", "--all")
        self.git(self.origin, "commit", "-qm", "Fictional commit under check")
        self.git(self.origin, "branch", "release/1.0+trial")
        return self.git(self.origin, "rev-parse", "HEAD")

    def protected_checkout(self, sha):
        """A shallow, sparse checkout of the release branch with the suite job's own exclusions."""
        checkout = self.root / "checkout"
        self.git(self.root, "clone", "-q", "--no-checkout", "--depth", "1", "--branch", "release/1.0+trial",
                 self.origin.as_uri(), str(checkout))
        self.git(checkout, "sparse-checkout", "set", "--no-cone", *PROTECTED)
        self.git(checkout, "checkout", "-q", "release/1.0+trial")
        self.assertEqual(self.git(checkout, "rev-parse", "HEAD"), sha)
        return checkout

    def pack(self, checkout, sha):
        output = self.stage / "input.raw"
        result = subprocess.run([sys.executable, "-I", str(PACKER), "--checkout", str(checkout), "--sha", sha,
                                 "--job", "suite", "--group", "8", "--output", str(output)],
                                text=True, capture_output=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        with tarfile.open(output, "r:") as archive:
            return {member.name: archive.extractfile(member).read() for member in archive.getmembers()}

    def test_a_tracked_public_certificate_the_suite_checkout_carries_reaches_the_input(self):
        sha = self.commit({
            "src/example.txt": b"fictional@example.edu\n",
            "packages/spine/tests/golden/fictional_ca.pem": CERTIFICATE,
            "sheets/ledger.txt": b"fictional walled sheet\n",
            "crucible/ANSWERS-1.md": b"fictional walled answers\n",
            ".env.example": b"FICTIONAL=1\n",
        })
        checkout = self.protected_checkout(sha)
        # GitHub's suite job has these bytes in its tree: the protected list does not exclude them.
        self.assertEqual((checkout / "packages/spine/tests/golden/fictional_ca.pem").read_bytes(), CERTIFICATE)
        self.assertFalse((checkout / "sheets").exists())
        members = self.pack(checkout, sha)
        # The protected exclusions still hold in the input ...
        self.assertNotIn("tree/sheets/ledger.txt", members)
        self.assertNotIn("tree/crucible/ANSWERS-1.md", members)
        self.assertNotIn("tree/.env.example", members)
        # ... and every other tracked file the suite checkout carries is in it, byte for byte.
        self.assertEqual(members.get("tree/src/example.txt"), b"fictional@example.edu\n")
        self.assertEqual(members.get("tree/packages/spine/tests/golden/fictional_ca.pem"), CERTIFICATE,
                         "the packer exited 0 but withheld a tracked file the suite checkout carries")

    @unittest.expectedFailure
    def test_a_tracked_name_longer_than_a_ustar_name_field_is_packed(self):
        """EXPECTED_FAILURE: A tracked file name longer than USTAR's 100-byte name field (none today: the longest tracked path is 77 bytes); the packer then refuses the whole input as unsafe.
        EXPECTED_FAILURE_PATH: road/runner/job_input.py
        """
        name = "docs/" + "fictional-long-name-" * 6 + ".md"
        sha = self.commit({"src/example.txt": b"fictional@example.edu\n", name: b"fictional\n"})
        members = self.pack(self.protected_checkout(sha), sha)
        self.assertEqual(members.get("tree/" + name), b"fictional\n")


if __name__ == "__main__":
    unittest.main()
