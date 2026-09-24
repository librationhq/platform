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
    door 4494 A1);
  · path one reads the VERIFIED token's algorithm too, and stamps the
    authority's own key signed — imprints no TSA software mints — refuse
    on all four readers of a token: `tsa.verify`, the stranger's CLI, the
    in-tree `verify_export` and `store/anchor.verify_token` (P-2c, door
    4501 A1 and A2);
  · `tsa.verify` trusts the PIN (`SPINE_TSA_CA`, else the local
    authority's `ca.crt`), never the system bundle; an override is logged
    (P-2c, door 4501 A3). The two captures chain to the PUBLIC
    authorities' roots, so the legs reading them override the pin with the
    system bundle, by name, as the chartered act does with `--ca`;
  · the chartered act itself resolves that anchor BEFORE any egress: with
    no pin, or a pin that is no readable file, it sends nothing and writes
    nothing (P-2d, door 4506 A1).
No test here performs egress; the captures are the fixtures. If the
captures are missing this module FAILS loudly — the chartered act is
part of the record, and a record that vanished should never look green.
"""
import hashlib
import importlib.util
import os
import runpy
import shlex
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from packages.spine.proof import tsa  # noqa: E402
from packages.spine.proof import verify as in_tree  # noqa: E402
from packages.spine.store import anchor  # noqa: E402
from packages.spine.store.anchor import local_tsa_signer  # noqa: E402
from packages.spine.tests.local_tsa import (  # noqa: E402
    WIDE, _generate_local_tsa)

_ROOT = Path(__file__).resolve().parents[3]
_REC = _ROOT / "evals" / "records" / "tsa"
#: The captures chain to the two ruled PUBLIC authorities' roots, which no
#: pin of the platform's holds: the legs reading them name the system bundle
#: as an explicit OVERRIDE (P-2c) — the one place it is ever consulted.
_PUBLIC = next((p for p in ("/opt/homebrew/etc/openssl@3/cert.pem",
                            "/etc/ssl/certs/ca-certificates.crt",
                            "/etc/pki/tls/certs/ca-bundle.crt")
                if Path(p).exists()), "/etc/ssl/certs/ca-certificates.crt")
_spec = importlib.util.spec_from_file_location(
    "verify_libration_export", _ROOT / "verifier" / "verify_libration_export.py")
cli = importlib.util.module_from_spec(_spec)  # the stranger's tool, as code
_spec.loader.exec_module(cli)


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


def _ess_shim(td: str, only_for: str | None = None) -> str:
    """An openssl whose `ts -verify` refuses exactly as Sectigo's tokens do
    on Homebrew — for every CA, or only when it is handed `-CAfile only_for`
    (so a CA loop can be forced onto the composed path for ONE bundle).
    Whether the real one trips the wrinkle varies by version (CI's may
    not) — and a witness of the fallback that never reaches it measures
    nothing."""
    cond = '[ "$1" = ts ] && [ "$2" = -verify ]'
    if only_for:
        cond += (f' && case "$*" in *"-CAfile {only_for}"*) true;; '
                 '*) false;; esac')
    shim = Path(td) / ("openssl-ess" if only_for is None else "openssl-ess-1")
    shim.write_text(f'#!/bin/sh\nif {cond}; then\n'
                    '  echo "ess cert id not found" >&2; exit 1\nfi\n'
                    f'exec {shlex.quote(tsa.OPENSSL)} "$@"\n')
    shim.chmod(0o755)
    return str(shim)


def _composed_only(td: str):
    """A patch forcing `tsa.verify` onto its COMPOSED path (`_ess_shim`)."""
    return mock.patch.object(tsa, "OPENSSL", _ess_shim(td))


def _authority(td: str) -> str:
    """A LOCAL authority in `td`, by the repo's own recipe (DB-free), its
    `digests` widened as door 4494 widened it: a public authority signs
    sha384/sha512 (and sha3-256, sha512-256) queries too. Its keys live and
    die with `td`. Returns its CA's path."""
    _generate_local_tsa(td, digests=WIDE)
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


def _tstinfo(imprint: bytes, tsa_uri: str | None = None) -> bytes:
    """A DER TSTInfo no TSA software mints: a sha256-LABELLED imprint of
    any length, and a TSA name (a URI) of the forger's choosing — door
    4501's recipe (policy 1.2.3.4.1, serial 7, a fixed genTime)."""
    sha256 = bytes.fromhex("0609608648016503040201")  # 2.16.840.1.101.3.4.2.1
    body = (b"\x02\x01\x01" + bytes.fromhex("06042a030401")
            + _der(0x30, _der(0x30, sha256 + b"\x05\x00")
                   + _der(0x04, imprint))
            + b"\x02\x01\x07" + _der(0x18, b"20260924111720Z"))
    if tsa_uri is not None:
        body += _der(0xA0, _der(0x86, tsa_uri.encode()))
    return _der(0x30, body)


def _crafted(td: str, tst: bytes) -> bytes:
    """`tst` SIGNED by the local authority's OWN key as an id-smime-ct-TSTInfo
    CMS — the pinned signer's power, which a TSA's refusal to mint does not
    bound (door 4501 A2) — wrapped as a granted reply. `-cades` adds the ESS
    signingCertificateV2 attribute, so path one reaches its imprint compare
    rather than stopping at a missing attribute (measured: without it path
    one refuses even the sha256-over-D control there)."""
    (Path(td) / "tst.der").write_bytes(tst)
    subprocess.run(
        ["openssl", "cms", "-sign", "-binary", "-nodetach", "-in", "tst.der",
         "-signer", "tsa.crt", "-inkey", "tsa.key", "-certfile", "ca.crt",
         "-outform", "DER", "-out", "crafted.der", "-econtent_type",
         "1.2.840.113549.1.9.16.1.4", "-md", "sha256", "-nosmimecap",
         "-cades"], check=True, capture_output=True, timeout=30, cwd=td)
    return _der(0x30, _der(0x30, b"\x02\x01\x00")
                + (Path(td) / "crafted.der").read_bytes())


def _refused(no: subprocess.CalledProcessError) -> str:
    """A `tsa.verify` refusal's class: ours by its name; openssl's own by
    the reason it gives."""
    if isinstance(no.cmd, str):
        return f"{no.cmd}: {no.stderr}"
    why = next((w for w in ("message imprint mismatch",
                            "certificate verify error")
                if w in (no.stderr or "")), "refused")
    return f"openssl {no.cmd[1]} {no.cmd[2]}: {why}"


class TheTsaCharterHolds(unittest.TestCase):
    def setUp(self):
        # every leg reads the captures unless it says otherwise: the public
        # roots, as an override (a leg testing the pin patches it away)
        public = mock.patch.object(tsa, "CA_BUNDLE", _PUBLIC)
        public.start()
        self.addCleanup(public.stop)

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

    def test_PATH_ONE_reads_the_algorithm_and_SIGNER_CRAFTED_imprints_refuse_EVERYWHERE(
            self):
        """P-2c (door 4501 A1, A2). Path one — `ts -verify -digest` — compares
        the imprint's BYTES, never its algorithm: a sha3-256 or sha512-256
        stamp over D verified on all four readers of a token. And P-2b's
        equality and first-block rules had no witness that bit: a stamp the
        authority's OWN key signs (`cms -sign`; no TSA software mints these)
        with a sha256-labelled imprint of 64 or 33 bytes holding D, or an
        EMPTY one with D's rows planted in its TSA name, verified under
        containment (c1, c2, c4) or an every-row read (c11). Each token
        below is read by every reader: `tsa.verify` (path one; the composed
        path, forced), the CLI's `verify_token` (the same two, and a CA
        LOOP whose first bundle is forced composed, and a path-one loop
        `--ca CA --ca COPY` whose transcript after a refusal of the token's
        OWN imprint shows exactly ONE CA consulted (P-2d, door 4506 A2: a
        `continue` there read every later CA, the verdict unchanged, the
        `--explain` transcript not)), the in-tree verifier and
        `store/anchor`. The two sha256-over-D controls verify
        everywhere, or this measures nothing. RED-first (096edf1d): sha3-256
        and sha512-256 VERIFIED on path one on every reader, and the CLI's
        loop ACCEPTED them on its second bundle after the composed refusal."""
        d = hashlib.sha256(b"a fictional checkpoint digest (P-2c)").digest()
        pad = hashlib.sha256(b"a fictional pad").digest()
        with tempfile.TemporaryDirectory() as td:
            ca = _authority(td)
            copy = str(Path(td) / "ca-copy.crt")  # the same CA, forced composed
            Path(copy).write_bytes(Path(ca).read_bytes())
            tokens = {
                "sha256 over D, genuine": _stamped(td, "sha256", d.hex()),
                "sha3-256 over D": _stamped(td, "sha3-256", d.hex()),
                "sha512-256 over D": _stamped(td, "sha512-256", d.hex()),
                "crafted, sha256 over D (control)": _crafted(td, _tstinfo(d)),
                "c1 crafted, sha256-labelled 64 bytes D‖pad":
                    _crafted(td, _tstinfo(d + pad)),
                "c2 crafted, sha256-labelled 33 bytes D‖00":
                    _crafted(td, _tstinfo(d + b"\0")),
                "c4 crafted, sha256-labelled 64 bytes pad‖D":
                    _crafted(td, _tstinfo(pad + d)),
                "c11 crafted, EMPTY imprint, D's rows in the TSA name":
                    _crafted(td, _tstinfo(b"", "x\nMessage data:\n"
                                          + _imprint_rows(d) + "\n")),
            }
            forced, forced_one = _ess_shim(td), _ess_shim(td, only_for=copy)
            tsr = Path(td) / "read.tsr"

            def by_tsa(openssl):
                with mock.patch.object(tsa, "OPENSSL", openssl):
                    try:
                        return "VERIFIED " + tsa.verify(tsr, d.hex()).split(
                            "\n")[0]
                    except subprocess.CalledProcessError as no:
                        return _refused(no)

            def by_cli(openssl, cas):
                said = []
                ok = cli.verify_token(openssl, tsr.read_bytes(), d, cas,
                                      said.append)
                return (("ACCEPT" if ok else "REFUSE") + " | " + " / ".join(
                    s.strip() for s in said)).replace(copy, "<COPY>").replace(
                        ca, "<CA>")

            said = {}
            with mock.patch.dict(os.environ, {"SPINE_TSA_CA": ca}), \
                    mock.patch.object(tsa, "CA_BUNDLE", None):
                for name, reply in tokens.items():
                    tsr.write_bytes(reply)
                    said[name] = (
                        by_tsa(tsa.OPENSSL), by_tsa(forced),
                        by_cli(tsa.OPENSSL, [ca]), by_cli(forced, [ca]),
                        by_cli(forced_one, [copy, ca]),
                        by_cli(tsa.OPENSSL, [ca, copy]),
                        in_tree._token_refusal(reply, d, Path(ca).read_bytes())
                        or "VERIFIED",
                        anchor.token_refusal(reply, d, ca) or "VERIFIED")
        ok = ("VERIFIED path: ts-verify",
              "VERIFIED path: cms-verify + imprint-bytes (the ESS-id wrinkle, "
              "documented above)",
              "ACCEPT | token: ts-verify OK (CA <CA>)",
              "ACCEPT | token: cms-verify + imprint-bytes OK (the ESS wrinkle "
              "path; CA <CA>)",
              "ACCEPT | token: cms-verify + imprint-bytes OK (the ESS wrinkle "
              "path; CA <COPY>)",
              "ACCEPT | token: ts-verify OK (CA <CA>)",
              "VERIFIED", "VERIFIED")
        algorithm = ("ts-verify: imprint algorithm not sha256",
                     "imprint-check: imprint algorithm not sha256",
                     "REFUSE | token: ts-verify OK but imprint algorithm not "
                     "sha256",
                     "REFUSE | token: cms chain OK but imprint algorithm not "
                     "sha256",
                     "REFUSE | token: cms chain OK but imprint algorithm not "
                     "sha256",
                     # ONE line: the token's own imprint refused, COPY unread
                     "REFUSE | token: ts-verify OK but imprint algorithm not "
                     "sha256",
                     "imprint algorithm not sha256",
                     "imprint algorithm not sha256")
        crafted = ("openssl ts -verify: message imprint mismatch",
                   "imprint-check: imprint does not equal the digest",
                   "REFUSE | token: ts-verify failed vs <CA> (not the known "
                   "ESS wrinkle)",
                   "REFUSE | token: cms chain OK but imprint does not equal "
                   "the digest",
                   "REFUSE | token: cms chain OK but imprint does not equal "
                   "the digest",
                   # openssl's own imprint mismatch is not classed as the
                   # token's content, so path one moves on (named, P-2d)
                   "REFUSE | token: ts-verify failed vs <CA> (not the known "
                   "ESS wrinkle) / token: ts-verify failed vs <COPY> (not the "
                   "known ESS wrinkle)",
                   "ts-verify failed", "ts-verify failed")
        self.maxDiff = None  # a RED shows the whole table, every reader
        self.assertEqual(said, {
            "sha256 over D, genuine": ok,
            "sha3-256 over D": algorithm,
            "sha512-256 over D": algorithm,
            "crafted, sha256 over D (control)": ok,
            "c1 crafted, sha256-labelled 64 bytes D‖pad": crafted,
            "c2 crafted, sha256-labelled 33 bytes D‖00": crafted,
            "c4 crafted, sha256-labelled 64 bytes pad‖D": crafted,
            "c11 crafted, EMPTY imprint, D's rows in the TSA name": crafted})

    def test_the_trust_anchor_is_the_PIN_never_the_system_bundle(self):
        """P-2c (door 4501 A3): `tsa.verify` trusted the system root bundle
        (192 roots here), so any publicly trusted timeStamping key was a
        "pinned" signer. Now: `SPINE_TSA_CA`, else the local authority's
        `ca.crt` — the terminal's pin. Driven with the system bundle as
        openssl finds it (`SSL_CERT_FILE`, `SSL_CERT_DIR`) made UNREADABLE,
        and then made to trust ONLY a second authority: the pinned
        authority's token verifies on both paths, the second's is refused
        on both — and so in the stranger's CLI, `--ca` the pin: `cms
        -verify` adds openssl's default certificate directory beside
        `-CAfile` unless told not to (the second authority is NAMED apart,
        or the pin's same-named CA masks that lookup). With no pin at all
        nothing is consulted (no openssl runs), and an explicit override is
        LOGGED. RED-first (096edf1d): the pinned token was refused — the
        system bundle was the anchor — and the second authority's token
        VERIFIED on the composed path of both tools where the directory
        trusted it."""
        d = hashlib.sha256(b"a fictional checkpoint digest (P-2c pin)").hexdigest()
        with tempfile.TemporaryDirectory() as pinned, \
                tempfile.TemporaryDirectory() as other, \
                tempfile.TemporaryDirectory() as system:
            _generate_local_tsa(pinned)
            _generate_local_tsa(other, name="Other TSA")
            pinned_ca = str(Path(pinned) / "ca.crt")
            ours, theirs = Path(system) / "ours.tsr", Path(system) / "theirs.tsr"
            ours.write_bytes(_stamped(pinned, "sha256", d))
            theirs.write_bytes(_stamped(other, "sha256", d))
            other_ca = str(Path(other) / "ca.crt")
            locked_file, locked_dir, trusting = (
                Path(system) / "cert.pem", Path(system) / "certs",
                Path(system) / "trusts-other")
            locked_file.write_text("")
            locked_dir.mkdir()
            trusting.mkdir()
            h = subprocess.run(["openssl", "x509", "-hash", "-noout", "-in",
                                other_ca], check=True, capture_output=True,
                               text=True, timeout=30).stdout.split()[0]
            (trusting / f"{h}.0").write_bytes(Path(other_ca).read_bytes())
            locked_file.chmod(0)
            locked_dir.chmod(0)
            systems = {
                "unreadable": {"SSL_CERT_FILE": str(locked_file),
                               "SSL_CERT_DIR": str(locked_dir)},
                "trusting only the other authority": {
                    "SSL_CERT_FILE": other_ca, "SSL_CERT_DIR": str(trusting)}}
            pins = {"SPINE_LOCAL_TSA_DIR": {"SPINE_LOCAL_TSA_DIR": pinned},
                    "SPINE_TSA_CA over another dir": {
                        "SPINE_TSA_CA": pinned_ca,
                        "SPINE_LOCAL_TSA_DIR": other}}
            paths = {"path one": tsa.OPENSSL, "composed": _ess_shim(system)}
            said = {}
            try:
                for system_is, env in systems.items():
                    with mock.patch.dict(os.environ, env):
                        for path, shim in paths.items():
                            for token in (ours, theirs):
                                said[(system_is, "the CLI, --ca the pin",
                                      path, token.stem)] = (
                                    "ACCEPT" if cli.verify_token(
                                        shim, token.read_bytes(),
                                        bytes.fromhex(d), [pinned_ca],
                                        lambda *_: None) else "REFUSE")
                    for pin_is, pin in pins.items():
                        with mock.patch.dict(os.environ, {**env, **pin}), \
                                mock.patch.object(tsa, "CA_BUNDLE", None):
                            if "SPINE_TSA_CA" not in pin:
                                os.environ.pop("SPINE_TSA_CA", None)
                            for path, shim in paths.items():
                                for token in (ours, theirs):
                                    with mock.patch.object(tsa, "OPENSSL",
                                                           shim):
                                        try:
                                            out = "VERIFIED " + tsa.verify(
                                                token, d).split("\n")[0]
                                        except subprocess.CalledProcessError \
                                                as no:
                                            out = _refused(no)
                                    said[(system_is, pin_is, path,
                                          token.stem)] = out
            finally:
                locked_file.chmod(0o600)
                locked_dir.chmod(0o700)
            composed = ("VERIFIED path: cms-verify + imprint-bytes (the "
                        "ESS-id wrinkle, documented above)")
            self.maxDiff = None
            self.assertEqual(said, {
                (system_is, pin_is, path, token): {
                    ("path one", "ours"): "VERIFIED path: ts-verify",
                    ("path one", "theirs"):
                        "openssl ts -verify: certificate verify error",
                    ("composed", "ours"): composed,
                    ("composed", "theirs"):
                        "openssl cms -verify: certificate verify error",
                }[(path, token)] if pin_is in pins else (
                    "ACCEPT" if token == "ours" else "REFUSE")
                for system_is in systems
                for pin_is in (*pins, "the CLI, --ca the pin")
                for path in paths for token in ("ours", "theirs")})

            # no pin, no override: refused before any openssl runs
            with mock.patch.dict(os.environ), \
                    mock.patch.object(tsa, "CA_BUNDLE", None), \
                    mock.patch.object(tsa, "OPENSSL", "/nonexistent/openssl"):
                os.environ.pop("SPINE_TSA_CA", None)
                os.environ.pop("SPINE_LOCAL_TSA_DIR", None)
                with self.assertRaises(subprocess.CalledProcessError) as no:
                    tsa.verify(ours, d)
            self.assertEqual(_refused(no.exception), "anchor: no pinned CA: "
                             "set SPINE_TSA_CA or SPINE_LOCAL_TSA_DIR, or "
                             "override with --ca")

            # an explicit override is possible, and says so every time
            with mock.patch.dict(os.environ, {"SPINE_LOCAL_TSA_DIR": pinned}), \
                    mock.patch.object(tsa, "CA_BUNDLE", other_ca), \
                    self.assertLogs(tsa.log, "WARNING") as logged:
                self.assertIn("path: ts-verify", tsa.verify(theirs, d))
                with self.assertRaises(subprocess.CalledProcessError):
                    tsa.verify(ours, d)
            self.assertEqual(len(logged.records), 2)
            self.assertIn(f"CA OVERRIDE — verifying against {other_ca}",
                          logged.output[0])

    def test_the_chartered_ACT_resolves_its_anchor_BEFORE_any_egress(self):
        """P-2d (door 4506 A1): run with no `--ca` and no pin, the act made
        its query, POSTed it to DigiCert, wrote `digicert.tsr`, and only
        then refused (`anchor: no pinned CA`). Run here as `python3 tsa.py`
        runs it, in-process, with `urlopen` replaced by a recorder that sends
        nothing: with no pin, or a pin or `--ca` that is no readable file,
        the act exits with the anchor refusal before any request and before
        `outdir` exists; a readable pin reaches the recorder, or this
        measures nothing. RED-first (f143af81): every leg hit DigiCert and
        created `outdir`."""
        hits = []

        def recorder(req, *_, **__):
            hits.append(req.full_url)
            raise OSError("the witness sends nothing")

        with tempfile.TemporaryDirectory() as td:
            target, pin = Path(td) / "record.md", Path(td) / "pin.crt"
            target.write_text("a fictional record\n")
            pin.write_text("readable; the recorder stops the act first\n")
            (Path(td) / "no-ca").mkdir()
            legs = {"no pin, no --ca": ({}, []),
                    "SPINE_LOCAL_TSA_DIR without ca.crt": (
                        {"SPINE_LOCAL_TSA_DIR": str(Path(td) / "no-ca")}, []),
                    "--ca a directory": ({}, ["--ca", td]),
                    "a readable pin (control)": (
                        {"SPINE_TSA_CA": str(pin)}, [])}
            said = {}
            for leg, (env, extra) in legs.items():
                hits.clear()
                outdir = Path(td) / f"out-{len(said)}"
                argv = ["tsa.py", str(target), str(outdir), *extra]
                with mock.patch.dict(os.environ, env), \
                        mock.patch("urllib.request.urlopen", recorder), \
                        mock.patch.object(sys, "argv", argv):
                    for k in {"SPINE_TSA_CA", "SPINE_LOCAL_TSA_DIR"} - {*env}:
                        os.environ.pop(k, None)
                    try:
                        runpy.run_path(tsa.__file__, run_name="__main__")
                        out = "ran to the end"
                    except SystemExit as e:
                        out = f"exit: {e.code}"
                    except OSError as e:
                        out = str(e)
                said[leg] = (out.replace(td, "<td>"), [*hits], outdir.exists())
        self.maxDiff = None
        self.assertEqual(said, {
            "no pin, no --ca": (
                "exit: anchor: no pinned CA: set SPINE_TSA_CA or "
                "SPINE_LOCAL_TSA_DIR, or override with --ca", [], False),
            "SPINE_LOCAL_TSA_DIR without ca.crt": (
                "exit: anchor: CA <td>/no-ca/ca.crt is not a readable file",
                [], False),
            "--ca a directory": (
                "exit: anchor: CA <td> is not a readable file", [], False),
            "a readable pin (control)": (
                "the witness sends nothing", [tsa.AUTHORITIES[0][1]], True)})


if __name__ == "__main__":
    unittest.main()
