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
    the binding, not the bytes' existence;
  · the composed path reads the imprint from the SIGNED token only: the
    recorded Sectigo reply re-wrapped so its UNSIGNED status plants a
    fabricated digest's hexdump REFUSES that digest (P-2, door 4483 B1's
    sibling), and a planted `Time stamp:` changes nothing `verify` says;
  · the composed path compares that imprint by EXACT bytes and requires
    sha256: a LOCAL authority's signed stamps over longer values holding
    a digest, or over the digest under another algorithm, REFUSE it (P-2b,
    door 4494 A1).
No test here performs egress; the captures are the fixtures. If the
captures are missing this module FAILS loudly — the chartered act is
part of the record, and a record that vanished should never look green.
"""
import hashlib
import shlex
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from packages.spine.proof import tsa  # noqa: E402
from packages.spine.store.anchor import local_tsa_signer  # noqa: E402
from packages.spine.tests.test_proof_export import (  # noqa: E402
    _generate_local_tsa)

_ROOT = Path(__file__).resolve().parents[3]
_REC = _ROOT / "evals" / "records" / "tsa"


def _recorded_digest() -> str:
    line = (_REC / "DIGEST.txt").read_text().strip()
    return line.rsplit("=", 1)[1].strip()


def _der(tag: int, body: bytes) -> bytes:
    """One DER element, definite length (short or long form)."""
    n = len(body)
    if n < 0x80:
        return bytes([tag, n]) + body
    size = n.to_bytes((n.bit_length() + 7) // 8, "big")
    return bytes([tag, 0x80 | len(size)]) + size + body


def _body(der: bytes, at: int) -> tuple[int, int]:
    """Where the body of the DER element at `at` starts, and where it ends."""
    n, start = der[at + 1], at + 2
    if n & 0x80:
        start += n & 0x7F
        n = int.from_bytes(der[at + 2:start], "big")
    return start, start + n


def _restatused(reply: bytes, status_text: str) -> bytes:
    """Door 4483 B1's forgery shape: `reply`'s SIGNED TimeStampToken kept
    byte for byte, its UNSIGNED PKIStatusInfo replaced by `granted` plus a
    statusString carrying `status_text`. Built here, not imported: this
    module stays offline and needs no database."""
    start, end = _body(reply, 0)  # TimeStampResp ::= SEQUENCE {status, token}
    token = reply[_body(reply, start)[1]:end]
    status = _der(0x30, b"\x02\x01\x00"  # PKIStatus 0 = granted
                  + _der(0x30, _der(0x0C, status_text.encode())))
    return _der(0x30, status + token)


def _imprint_rows(digest: bytes) -> str:
    """`digest` as `openssl ts -text` renders a sha256 imprint."""
    return "\n".join(f"    {o:04x} - {digest[o:o + 8].hex(' ')}-"
                     f"{digest[o + 8:o + 16].hex(' ')}   ................"
                     for o in (0, 16))


def _composed_only(td: str):
    """A patch forcing `verify` onto its COMPOSED path in any environment:
    an openssl whose `ts -verify` refuses exactly as Sectigo's tokens do on
    Homebrew. Whether the real one trips the wrinkle varies by version
    (CI's may not) — and a witness of the fallback that never reaches it
    measures nothing."""
    shim = Path(td) / "openssl-ess"
    shim.write_text('#!/bin/sh\nif [ "$1" = ts ] && [ "$2" = -verify ]; then\n'
                    '  echo "ess cert id not found" >&2; exit 1\nfi\n'
                    f'exec {shlex.quote(tsa.OPENSSL)} "$@"\n')
    shim.chmod(0o755)
    return mock.patch.object(tsa, "OPENSSL", str(shim))


def _authority(td: str) -> str:
    """A LOCAL authority in `td`, by the repo's own recipe (imported — it
    needs no database), its `digests` widened as door 4494 widened it: a
    public authority signs sha384/sha512 (and sha3-256) queries too. Its
    keys live and die with `td`. Returns its CA's path."""
    _generate_local_tsa(td)
    cnf = Path(td) / "tsa.cnf"
    cnf.write_text(cnf.read_text().replace(
        "digests=sha256\n", "digests=sha256,sha384,sha512,sha3-256\n"))
    return str(Path(td) / "ca.crt")


def _stamped(td: str, alg: str, imprint_hex: str) -> bytes:
    """A reply from `_authority(td)`, signing `imprint_hex` as an `alg`."""
    query = subprocess.run(
        ["openssl", "ts", "-query", "-digest", imprint_hex, f"-{alg}",
         "-cert"], check=True, capture_output=True, timeout=30).stdout
    return local_tsa_signer(td)(query)


def _shapes(d: str) -> dict[str, tuple[str, str]]:
    """Door 4494 A1's signed shapes over the digest `d` (hex), by name:
    (algorithm, the imprint the authority signs). Three LONGER imprints
    whose hex holds `d` — what anyone may ask a public authority to stamp
    — the same 32 bytes under another algorithm, and two sha256 controls."""
    pad = hashlib.sha256(b"a fictional pad").hexdigest()
    return {"sha512 over D‖pad": ("sha512", d + pad),
            "sha512 over pad‖D": ("sha512", pad + d),
            "sha512, D at a nibble offset": ("sha512", "0" + d + "0" * 63),
            "sha3-256 over D itself": ("sha3-256", d),
            "sha256 over another digest": ("sha256", pad),
            "sha256 over D, genuine": ("sha256", d)}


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

    def test_a_PLANTED_imprint_in_the_status_refuses_on_the_composed_path(
            self):
        """P-2 (door 4483 B1's sibling, measured by maker 4474): the recorded
        Sectigo reply re-wrapped so its UNSIGNED status carries a hexdump of
        a FABRICATED digest. The token is untouched, so `cms -verify`
        passes; only the imprint read decides. RED-first (2026-09-24):
        reading the reply's `-text`, which prints that status first, the
        composed path answered `imprint == digest: OK` for the fabricated
        digest — any public Sectigo token "verified" any digest."""
        real = _recorded_digest()
        fabricated = hashlib.sha256(b"a forged history").digest()
        genuine = _REC / "sectigo.tsr"
        forgery = "a PLANTED imprint verified a digest no authority signed"
        with tempfile.TemporaryDirectory() as td:
            forged = Path(td) / "forged.tsr"
            forged.write_bytes(_restatused(genuine.read_bytes(),
                                           "ok\n" + _imprint_rows(fabricated)))
            self.assertIn(_imprint_rows(fabricated),
                          tsa.reply_text(forged).split("TST info:")[0],
                          "the forgery plants nothing a reader of the "
                          "reply's text meets first — this measures nothing")
            # on whatever path this environment takes …
            with self.assertRaises(subprocess.CalledProcessError,
                                   msg=forgery):
                tsa.verify(forged, fabricated.hex())
            with _composed_only(td):
                # … and on the COMPOSED path, forced: the genuine reply
                # verifies there for its own digest (or this measures
                # nothing), and the forgery is refused BY the imprint read
                out = tsa.verify(genuine, real)
                self.assertIn("path: cms-verify", out)
                self.assertIn("imprint == digest: OK", out)
                with self.assertRaises(subprocess.CalledProcessError,
                                       msg=forgery) as no:
                    tsa.verify(forged, fabricated.hex())
                self.assertEqual(no.exception.cmd, "imprint-check")

    def test_a_PLANTED_time_in_the_status_changes_nothing_verify_says(self):
        """The genuine reply re-wrapped so its UNSIGNED status carries
        `Time stamp: Jan  1 00:00:00 2001 GMT` — a time the authority never
        signed. `verify` reports NO time today (its transcript names the
        path and the checks), so this pins that the status can never change
        what it says: the same transcript as the genuine reply, no planted
        time in it. GREEN before P-2 too — a standing pin, not RED-first."""
        real = _recorded_digest()
        genuine = _REC / "sectigo.tsr"
        with tempfile.TemporaryDirectory() as td, _composed_only(td):
            timed = Path(td) / "timed.tsr"
            timed.write_bytes(_restatused(
                genuine.read_bytes(),
                "ok\nTime stamp: Jan  1 00:00:00 2001 GMT"))
            self.assertIn("Time stamp: Jan  1 00:00:00 2001 GMT",
                          tsa.reply_text(timed).split("TST info:")[0])
            said = tsa.verify(timed, real)
            self.assertEqual(said, tsa.verify(genuine, real))
            self.assertIn("path: cms-verify", said)
            self.assertNotIn("2001", said)

    def test_a_LONGER_signed_imprint_holding_the_digest_refuses_composed(
            self):
        """Door 4494 A1 (P-2b): the composed path compared the SIGNED
        imprint by CONTAINMENT (our digest's hex anywhere in its dump) and
        never read its algorithm — so a stamp anyone can ask a public
        authority for, over a chosen 64-byte value holding the digest,
        verified it where path one refused. Each of `_shapes` is SIGNED by
        a local authority, and the composed path is forced against that
        authority's CA — so `cms -verify` passes and only the imprint read
        decides (the genuine stamp verifying is asserted, or this measures
        nothing). RED-first (2026-09-24): all three sha512 shapes and the
        sha3-256 one answered `imprint == digest: OK`."""
        d = hashlib.sha256(b"a fictional checkpoint digest").hexdigest()
        said = {}
        with tempfile.TemporaryDirectory() as td, _composed_only(td), \
                mock.patch.object(tsa, "CA_BUNDLE", _authority(td)):
            for name, (alg, imprint) in _shapes(d).items():
                tsr = Path(td) / f"{alg}-{len(said)}.tsr"
                tsr.write_bytes(_stamped(td, alg, imprint))
                try:
                    out = tsa.verify(tsr, d)
                    said[name] = ("VERIFIED" if "path: cms-verify" in out
                                  and "imprint == digest: OK" in out else out)
                except subprocess.CalledProcessError as no:
                    said[name] = f"{no.cmd}: {no.stderr}"
        refused = "imprint-check: imprint algorithm not sha256"
        self.maxDiff = None  # a RED shows the whole table, every shape
        self.assertEqual(said, {
            "sha512 over D‖pad": refused,
            "sha512 over pad‖D": refused,
            "sha512, D at a nibble offset": refused,
            "sha3-256 over D itself": refused,
            "sha256 over another digest":
                "imprint-check: imprint does not equal the digest",
            "sha256 over D, genuine": "VERIFIED"})


if __name__ == "__main__":
    unittest.main()
