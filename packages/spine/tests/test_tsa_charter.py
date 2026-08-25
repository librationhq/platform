"""THE TSA CHARTER'S STANDING WITNESS — offline, every oracle, no egress.

The chartered act (D-128 ruling 10; the Eighth's ruling 5 authorized the
egress) ran 2026-08-26: a SHA-256 digest of the ledger went to the two
ruled authorities and their signed tokens came back into the record at
`evals/records/tsa/`. This module proves, on every oracle run and
WITHOUT any network:
  · the verifier still bites (garbage and empty tokens REFUSE — the
    RED-first legs that ran before the first wire call);
  · both captured tokens still verify against their recorded digest —
    DigiCert on the native path, Sectigo on the composed path (the
    ESS-id wrinkle is documented in `tsa.py`);
  · a WRONG digest refuses on BOTH captured tokens — the witness bites
    the binding, not the bytes' existence.
No test here performs egress; the captures are the fixtures. If the
captures are missing this module FAILS loudly — the chartered act is
part of the record, and a record that vanished should never look green.
"""
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from packages.spine.proof import tsa  # noqa: E402

_ROOT = Path(__file__).resolve().parents[3]
_REC = _ROOT / "evals" / "records" / "tsa"


def _recorded_digest() -> str:
    line = (_REC / "DIGEST.txt").read_text().strip()
    return line.rsplit("=", 1)[1].strip()


class TheTsaCharterHolds(unittest.TestCase):
    def test_the_verifier_refuses_garbage_and_emptiness(self):
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            g = Path(td) / "g.tsr"
            g.write_bytes(b"\x30\x03\x02\x01\x00junk")
            with self.assertRaises(subprocess.CalledProcessError):
                tsa.verify(g, "ab" * 32)
            e = Path(td) / "e.tsr"
            e.write_bytes(b"")
            with self.assertRaises(subprocess.CalledProcessError):
                tsa.verify(e, "ab" * 32)

    def test_both_captured_tokens_verify_against_the_recorded_digest(self):
        digest = _recorded_digest()
        for name, _ in tsa.AUTHORITIES:
            with self.subTest(authority=name):
                out = tsa.verify(_REC / f"{name}.tsr", digest)
                self.assertIn("path: ", out)
        # subTest records failures without raising (the D-121 lesson) —
        # re-assert explicitly so a broken token cannot hide. DigiCert's
        # native path is environment-stable and stays pinned. Sectigo's
        # PATH is environment-DEPENDENT (whether openssl trips the ESS
        # wrinkle varies by version — measured on Homebrew 3.6.2, not on
        # CI's), so the pin is on the SUBSTANCE: it verified, on a path
        # the transcript names.
        self.assertIn("ts-verify", tsa.verify(_REC / "digicert.tsr", digest))
        self.assertIn("path: ", tsa.verify(_REC / "sectigo.tsr", digest))

    def test_a_wrong_digest_refuses_on_both_tokens(self):
        wrong = "ab" * 32
        for name, _ in tsa.AUTHORITIES:
            with self.assertRaises(subprocess.CalledProcessError,
                                   msg=f"{name} verified a WRONG digest"):
                tsa.verify(_REC / f"{name}.tsr", wrong)


if __name__ == "__main__":
    unittest.main()
