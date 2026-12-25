"""Zero-DB & live OpenSSL regression and parity tests for #2725, #2726, and
#2806 in `packages/spine/store/anchor.py`.

Kill table (pure stdlib + live OpenSSL, zero-DB — runs on Python 3.12 & 3.14):
- #2725 (`_validate_ca_pem` / `_validate_ca_file`):
  - Interior blank lines inside `-----BEGIN CERTIFICATE-----...-----END
    CERTIFICATE-----` (LF or CRLF, at start, middle, or end of block) fail
    closed with `ValueError` in `anchor.py`, matching OpenSSL `PEM_read_bio`,
    `proof/verify.py::_token_refusal`, `verifier/verify_libration_export.py`,
    and `proof/tsa.py::verify` (eliminating write-vs-verify split-brain).
  - Non-ASCII / whitespace / control bytes INSIDE PEM certificate bodies fail
    closed with `ValueError`.
  - Valid UTF-8 in RFC-7468 §2 explanatory text OUTSIDE PEM blocks (real CA
    bundles such as certifi / Mozilla NSS / `openssl x509 -text` Issuer &
    Subject comments, including multi-cert bundles and tabs) is ACCEPTED
    identically across `anchor.py`, `proof/verify.py`,
    `verifier/verify_libration_export.py`, and `proof/tsa.py::verify`.
  - Invalid UTF-8, NUL, C0 controls (except HT/LF/CR), DEL, C1 controls
    (`U+0080`..`U+009F`), bare CR, and BOM-glued PEM boundaries outside PEM
    blocks still fail closed with `ValueError`.
- #2726 (`_der_sequence_refusal`, `_decode_token`, `token_refusal`):
  - ITU-T X.690 §10.2 universal-class tag rules enforced inside
    `_der_sequence_refusal()`: universal tag 0 (`0x00`/`0x20` EOC) forbidden,
    primitive `SEQUENCE`/`SET` (`0x10`/`0x11`) forbidden, and constructed
    universal encodings other than `0x30`/`0x31` (e.g. BER-only `0x23`, `0x24`,
    `0x2C`, `0x33`, `0x36`, `0x37`, `0x38`, `0x3F 0x1F`) forbidden, while
    context-specific/application/private primitive & constructed tags and real
    OpenSSL / DigiCert / Sectigo tokens pass cleanly.
  - Live OpenSSL `TimeStampResp` mutated in unsigned `PKIStatusInfo` with a
    BER-only constructed `UTF8String` (`0x2C` wrapping two `0x0C` chunks) is
    rejected by `_der_sequence_refusal`, `verify_reply`, `token_refusal`,
    `verify_token`, `_decode_token`, `checkpoint_tenant`, and `checkpoint_card`.
  - `_decode_token()` enforces a pre-decode base64 length cap
    (`_MAX_B64_TOKEN_CHARS`) so multi-MiB payloads never reach
    `base64.b64decode`, plus `_MAX_DER_TOKEN_BYTES` (131,072) and full
    `_der_sequence_refusal()`.
  - `token_refusal()` / `verify_token()` enforce `_MAX_DER_TOKEN_BYTES` and
    `_der_sequence_refusal()` before writing temp files or invoking OpenSSL
    `ts -verify`.
- #2806 (`_der_sequence_refusal` ASN.1 high-tag DoS & 420k-bit tag acceptance):
  - Rejects 420k-bit tags, >31-bit tags (`0x80000000`), >5 continuation
    octets, non-minimal leading-zero (`0x80`), and high-tag `< 31`, while
    accepting minimal valid context-specific high tags `31..0x7FFFFFFF`.
  - Rejects a 1 MiB adversarial high-tag payload (both raw DER and PEM CA) in
    bounded O(1) prefix reads and `< 0.5s` process CPU time, before invoking
    OpenSSL (zero `O(N^2)` CPU DoS and immune to CI scheduler contention).
"""
from __future__ import annotations

import base64
import hashlib
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from unittest import mock

ROOT = pathlib.Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from packages.spine.proof import tsa as proof_tsa  # noqa: E402
from packages.spine.proof import verify as proof_verify  # noqa: E402
from packages.spine.store import anchor  # noqa: E402
from packages.spine.store.anchor import (  # noqa: E402
    _MAX_CA_PEM_BYTES,
    _MAX_DER_TOKEN_BYTES,
    _decode_token,
    _der_sequence_refusal,
    _has_verified_head_checkpoint,
    _signed_rows_still_match,
    _validate_ca_file,
    _validate_ca_pem,
    checkpoint_card,
    checkpoint_digest,
    checkpoint_tenant,
    local_tsa_signer,
    make_query,
    tenant_root,
    token_refusal,
    verify_reply,
    verify_token,
)
from packages.spine.store.fold import _canonical  # noqa: E402
from packages.spine.store.merkle import leaf_hash, merkle_root  # noqa: E402
from packages.spine.tests.local_tsa import _generate_local_tsa  # noqa: E402
from verifier import verify_libration_export as cli_verifier  # noqa: E402

T_HARD = "00000000-0000-4000-8000-000000272500"
CARD_H = "00000000-0000-4000-8000-0000002725aa"
EVT_1 = "00000000-0000-4000-8000-0000002725e1"
EVT_2 = "00000000-0000-4000-8000-0000002725e2"


def _der_len(n: int) -> bytes:
    if n < 0x80:
        return bytes([n])
    raw = n.to_bytes((n.bit_length() + 7) // 8, "big")
    return bytes([0x80 | len(raw)]) + raw


def _der_tlv(tag: int, body: bytes) -> bytes:
    return bytes([tag]) + _der_len(len(body)) + body


def _der_seq_of_exact_size(total_bytes: int) -> bytes:
    """Build a valid strict DER `SEQUENCE { OCTET STRING ... }` whose total
    encoded length is exactly `total_bytes` (`>= 64`)."""
    for inner_len in range(total_bytes - 16, total_bytes):
        inner = _der_tlv(0x04, b"A" * inner_len)
        outer = _der_tlv(0x30, inner)
        if len(outer) == total_bytes:
            return outer
    raise AssertionError(f"could not construct exact {total_bytes}-byte DER SEQUENCE")


def _make_chain(tenant_id: str) -> list[dict]:
    raw = [
        (1, EVT_1, CARD_H, "notice.approved", "human", "registrar@example.edu",
         {"notice_id": "n-2725-1"}),
        (2, EVT_2, None, "page.sent", "system_job", "worker.page",
         {"subject": "fictional-hardening"}),
    ]
    events, prev = [], None
    for seq, eid, cid, literal, actor_type, actor_ref, payload in raw:
        envelope = {
            "tenant_id": tenant_id,
            "seq": seq,
            "card_id": cid,
            "literal": literal,
            "actor": {"type": actor_type, "ref": actor_ref},
            "payload": payload,
        }
        canon = _canonical(envelope)
        row_hash = hashlib.sha256((prev or b"") + canon).digest()
        events.append({
            "event_id": eid,
            "tenant_id": tenant_id,
            "seq": seq,
            "card_id": cid,
            "literal": literal,
            "actor_type": actor_type,
            "actor_ref": actor_ref,
            "payload": payload,
            "canonical_bytes": canon,
            "prev_hash": prev,
            "row_hash": row_hash,
        })
        prev = row_hash
    return events


class _StubCursor:
    def __init__(self, conn: _StubConn):
        self._conn = conn
        self._rows: list[tuple] = []
        self._idx = 0

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def execute(self, sql: str, params=()):
        q = " ".join(sql.split())
        self._idx = 0
        if "spine.current_tenant()" in q or "current_setting('app.tenant_id'" in q:
            self._rows = [(self._conn.session_tenant,)]
            return
        if q.startswith("SELECT event_id, seq, row_hash FROM spine.events"):
            tid, cid = params
            self._rows = [
                (e["event_id"], e["seq"], e["row_hash"])
                for e in sorted(self._conn.events, key=lambda x: x["seq"])
                if e["tenant_id"] == tid and e["card_id"] == cid
            ]
            return
        if q.startswith("SELECT seq, row_hash, card_id FROM spine.events"):
            tid = params[0]
            self._rows = [
                (e["seq"], e["row_hash"], e["card_id"])
                for e in sorted(self._conn.events, key=lambda x: x["seq"])
                if e["tenant_id"] == tid
            ]
            return
        if q.startswith("INSERT INTO spine.card_merkle"):
            tid, cid, eids, leaves = params
            for eid, leaf in zip(eids, leaves, strict=True):
                self._conn.card_merkle.append((tid, cid, eid, bytes(leaf)))
            self._rows = []
            return
        if "FROM spine.checkpoints" in q and "AND seq_from = %s AND seq_to = %s AND root_hash = %s" in q:
            tid, sf, st, rh = params
            matched = [
                cp for cp in self._conn.checkpoints
                if cp["tenant_id"] == tid
                and cp["seq_from"] == sf
                and cp["seq_to"] == st
                and bytes(cp["root_hash"]) == bytes(rh)
            ]
            self._rows = [(c["checkpoint_id"], c["tsa1_ref"]) for c in matched]
            return
        if "FROM spine.checkpoints" in q and "ORDER BY seq_to DESC, seq_from, checkpoint_id" in q:
            tid = params[0]
            matched = [cp for cp in self._conn.checkpoints if cp["tenant_id"] == tid]
            self._rows = [
                (c["checkpoint_id"], c["seq_from"], c["seq_to"], c["root_hash"], c["tsa1_ref"])
                for c in matched
            ]
            return
        if q.startswith("INSERT INTO spine.checkpoints"):
            tid, sf, st, rh, tsa1 = params
            cid = self._conn.add_checkpoint(tid, sf, st, bytes(rh), tsa1)
            self._rows = [(cid,)]
            return
        raise AssertionError(f"unexpected SQL in stub cursor: {q}")

    def fetchone(self):
        if self._idx >= len(self._rows):
            return None
        row = self._rows[self._idx]
        self._idx += 1
        return row

    def fetchall(self):
        rest = self._rows[self._idx:]
        self._idx = len(self._rows)
        return list(rest)


class _StubTx:
    def __init__(self, conn: _StubConn):
        self._conn = conn

    def __enter__(self):
        self._conn.tx_entered += 1
        return self

    def __exit__(self, *exc):
        return False


class _StubConn:
    def __init__(self, tenant_id: str, events: list[dict]):
        self.session_tenant = tenant_id
        self.events = list(events)
        self.checkpoints: list[dict] = []
        self.card_merkle: list[tuple] = []
        self._seq = 0
        self.tx_entered = 0

    def cursor(self):
        return _StubCursor(self)

    def transaction(self):
        return _StubTx(self)

    def add_checkpoint(
        self,
        tenant_id: str,
        seq_from: int,
        seq_to: int,
        root_hash: bytes,
        tsa1_ref,
    ) -> str:
        self._seq += 1
        cid = f"00000000-0000-4000-8000-00000027{self._seq:04x}"
        self.checkpoints.append({
            "checkpoint_id": cid,
            "tenant_id": tenant_id,
            "seq_from": seq_from,
            "seq_to": seq_to,
            "root_hash": root_hash,
            "tsa1_ref": tsa1_ref,
        })
        return cid


class Anchor2725PemParityTests(unittest.TestCase):
    """#2725: interior blank-line PEM rejection & RFC-7468 UTF-8 CA-bundle
    comment acceptance with live OpenSSL and verifier parity."""

    @classmethod
    def setUpClass(cls):
        cls.tsa_dir = tempfile.mkdtemp(prefix="libration-2725-tsa-")
        cls.other_dir = tempfile.mkdtemp(prefix="libration-2725-other-")
        _generate_local_tsa(cls.tsa_dir, name="Fictional 2725 TSA")
        _generate_local_tsa(cls.other_dir, name="Fictional 2725 Other TSA")
        cls.ca_path = os.path.join(cls.tsa_dir, "ca.crt")
        cls.ca_pem = pathlib.Path(cls.ca_path).read_bytes()
        cls.other_ca_pem = pathlib.Path(cls.other_dir, "ca.crt").read_bytes()
        cls.sign = staticmethod(local_tsa_signer(cls.tsa_dir))
        cls.digest = hashlib.sha256(b"fictional-2725-digest").digest()
        cls.query = make_query(cls.digest)
        cls.tsr = cls.sign(cls.query)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tsa_dir, ignore_errors=True)
        shutil.rmtree(cls.other_dir, ignore_errors=True)

    def test_interior_blank_line_in_pem_rejected_with_openssl_and_verifier_parity(self):
        lines = self.ca_pem.splitlines(keepends=True)
        assert lines[0] == b"-----BEGIN CERTIFICATE-----\n"
        assert lines[-1] == b"-----END CERTIFICATE-----\n"
        cases = [
            ("blank_middle_lf", b"".join(lines[:3] + [b"\n"] + lines[3:]), True),
            ("blank_before_end_lf", b"".join(lines[:-1] + [b"\n"] + lines[-1:]), True),
            (
                "blank_middle_crlf",
                b"".join(lines[:3] + [b"\n"] + lines[3:]).replace(b"\n", b"\r\n"),
                True,
            ),
            # OpenSSL's legacy RFC-1421 parser treats a blank line immediately
            # after BEGIN as an empty header separator; anchor.py strictly
            # rejects all empty lines inside PEM bodies per RFC 7468 §2.
            ("blank_after_begin_lf", b"".join(lines[:1] + [b"\n"] + lines[1:]), False),
        ]
        with tempfile.TemporaryDirectory(prefix="libration-2725-blank-") as d:
            tsr_path = pathlib.Path(d, "resp.tsr")
            tsr_path.write_bytes(self.tsr)

            for label, bad_pem, expect_openssl_reject in cases:
                with self.subTest(case=label):
                    # 1. anchor.py rejects in-memory and on-disk identically.
                    with self.assertRaises(ValueError):
                        _validate_ca_pem(bad_pem)
                    ca_file = os.path.join(d, f"{label}.crt")
                    pathlib.Path(ca_file).write_bytes(bad_pem)
                    with self.assertRaises(ValueError):
                        _validate_ca_file(ca_file)
                    with self.assertRaises(ValueError):
                        token_refusal(self.tsr, self.digest, ca_file)
                    with self.assertRaises(ValueError):
                        verify_token(self.tsr, self.digest, ca_file)
                    self.assertFalse(verify_reply(self.query, self.tsr, ca_file))

                    # local_tsa_signer fails closed when ca.crt has interior blank line.
                    tsa_copy = os.path.join(d, f"tsa-{label}")
                    shutil.copytree(self.tsa_dir, tsa_copy)
                    pathlib.Path(tsa_copy, "ca.crt").write_bytes(bad_pem)
                    with self.assertRaises(ValueError):
                        local_tsa_signer(tsa_copy)

                    if expect_openssl_reject:
                        # 2. Parity with OpenSSL + proof/verify.py + standalone CLI + proof/tsa.py:
                        # every downstream verifier also rejects this on-disk PEM.
                        r_x509 = subprocess.run(
                            ["openssl", "x509", "-in", ca_file, "-noout"],
                            capture_output=True, timeout=30,
                        )
                        self.assertNotEqual(r_x509.returncode, 0, label)
                        self.assertIsNotNone(
                            proof_verify._token_refusal(self.tsr, self.digest, bad_pem),
                            label,
                        )
                        logs: list[str] = []
                        self.assertFalse(
                            cli_verifier.verify_token(
                                proof_tsa.OPENSSL, self.tsr, self.digest, [ca_file], logs.append
                            ),
                            label,
                        )
                        with mock.patch.object(proof_tsa, "CA_BUNDLE", ca_file):
                            with self.assertRaises(subprocess.CalledProcessError):
                                proof_tsa.verify(tsr_path, self.digest.hex())

    def test_non_ascii_and_whitespace_inside_pem_body_rejected(self):
        lines = self.ca_pem.splitlines(keepends=True)
        bad_bodies = [
            ("utf8_inside_body", b"".join(lines[:2] + [b"\xc3\xa9" + lines[2]] + lines[3:])),
            ("spaces_line_inside_body", b"".join(lines[:2] + [b"    \n"] + lines[2:])),
            ("tab_line_inside_body", b"".join(lines[:2] + [b"\t\n"] + lines[2:])),
            ("trailing_space_in_body", b"".join(lines[:2] + [lines[2].rstrip(b"\n") + b" \n"] + lines[3:])),
            ("control_inside_body", b"".join(lines[:2] + [b"\x07" + lines[2]] + lines[3:])),
        ]
        for label, bad_pem in bad_bodies:
            with self.subTest(case=label):
                with self.assertRaises(ValueError):
                    _validate_ca_pem(bad_pem)

    def test_utf8_rfc7468_comments_outside_pem_accepted_with_full_verifier_parity(self):
        x509_text = subprocess.run(
            ["openssl", "x509", "-in", self.ca_path, "-text"],
            check=True, capture_output=True, timeout=30,
        ).stdout
        utf8_x509_text = (
            "# OpenSSL x509 -text export — Fictional Zürich Campus (例え)\n".encode("utf-8")
            + x509_text
        )
        certifi_style = (
            "# Issuer: CN=Fictional Camerfirma España S.A.\n"
            "# Subject:\tCN=Fictional Société Générale — 日本認証\n"
            + self.other_ca_pem.decode("ascii")
            + "\n# Active Root: Fictional Campus Authority — café\n"
            + self.ca_pem.decode("ascii")
        ).encode("utf-8")
        crlf_utf8_bundle = certifi_style.replace(b"\n", b"\r\n")

        cases = [
            ("certifi_utf8_multicert", certifi_style, self.other_ca_pem + self.ca_pem),
            ("crlf_utf8_multicert", crlf_utf8_bundle, self.other_ca_pem + self.ca_pem),
            ("openssl_x509_text_utf8", utf8_x509_text, self.ca_pem),
        ]
        with tempfile.TemporaryDirectory(prefix="libration-2725-utf8-") as d:
            tsr_path = pathlib.Path(d, "resp.tsr")
            tsr_path.write_bytes(self.tsr)

            for label, utf8_pem, expected_canonical in cases:
                with self.subTest(case=label):
                    # 1. anchor.py accepts in-memory and on-disk, canonicalizing cleanly.
                    self.assertEqual(_validate_ca_pem(utf8_pem), expected_canonical, label)
                    ca_file = os.path.join(d, f"{label}.crt")
                    pathlib.Path(ca_file).write_bytes(utf8_pem)
                    self.assertEqual(_validate_ca_file(ca_file), expected_canonical, label)
                    self.assertIsNone(token_refusal(self.tsr, self.digest, ca_file), label)
                    self.assertTrue(verify_token(self.tsr, self.digest, ca_file), label)
                    self.assertTrue(verify_reply(self.query, self.tsr, ca_file), label)

                    # local_tsa_signer accepts UTF-8 commented ca.crt.
                    tsa_copy = os.path.join(d, f"tsa-{label}")
                    shutil.copytree(self.tsa_dir, tsa_copy)
                    pathlib.Path(tsa_copy, "ca.crt").write_bytes(utf8_pem)
                    signer = local_tsa_signer(tsa_copy)
                    self.assertEqual(signer.pin, expected_canonical, label)

                    # End-to-end checkpoint_card & checkpoint_tenant with UTF-8 CA bundle.
                    conn = _StubConn(T_HARD, _make_chain(T_HARD))
                    card_cp = checkpoint_card(
                        conn, tenant_id=T_HARD, card_id=CARD_H,
                        sign=self.sign, trusted_ca_pem=utf8_pem,
                    )
                    self.assertTrue(card_cp, label)
                    tenant_cp = checkpoint_tenant(
                        conn, tenant_id=T_HARD,
                        sign=self.sign, trusted_ca_pem=utf8_pem,
                    )
                    self.assertTrue(tenant_cp, label)

                    # 2. Full parity with proof/verify.py, standalone CLI, and proof/tsa.py.
                    self.assertIsNone(
                        proof_verify._token_refusal(self.tsr, self.digest, utf8_pem),
                        label,
                    )
                    logs: list[str] = []
                    self.assertTrue(
                        cli_verifier.verify_token(
                            proof_tsa.OPENSSL, self.tsr, self.digest, [ca_file], logs.append
                        ),
                        f"{label}: {logs}",
                    )
                    with mock.patch.object(proof_tsa, "CA_BUNDLE", ca_file):
                        transcript = proof_tsa.verify(tsr_path, self.digest.hex())
                        self.assertIn("ts-verify", transcript, label)

    def test_disallowed_controls_and_invalid_utf8_outside_pem_still_rejected(self):
        cases = [
            ("invalid_utf8_ff_fe", b"# bad\xff\xfe\n" + self.ca_pem),
            ("invalid_utf8_latin1", b"# caf\xe9\n" + self.ca_pem),
            ("nul_in_comment", b"# a\x00b\n" + self.ca_pem),
            ("bel_c0_control", b"# a\x07b\n" + self.ca_pem),
            ("vt_c0_control", b"# a\x0bb\n" + self.ca_pem),
            ("ff_c0_control", b"# a\x0cb\n" + self.ca_pem),
            ("esc_c0_control", b"# a\x1bb\n" + self.ca_pem),
            ("del_0x7f", b"# a\x7fb\n" + self.ca_pem),
            ("c1_pad_u0080", b"# a\xc2\x80b\n" + self.ca_pem),
            ("c1_nel_u0085", b"# a\xc2\x85b\n" + self.ca_pem),
            ("c1_csi_u009b", b"# a\xc2\x9bb\n" + self.ca_pem),
            ("c1_apc_u009f", b"# a\xc2\x9fb\n" + self.ca_pem),
            ("bare_cr_with_utf8", "# café\r".encode("utf-8") + self.ca_pem),
            ("utf8_bom_glued_to_begin", b"\xef\xbb\xbf" + self.ca_pem),
        ]
        for label, bad_pem in cases:
            with self.subTest(case=label):
                with self.assertRaises(ValueError):
                    _validate_ca_pem(bad_pem)


class Anchor2726DerTagAndDecodeTokenTests(unittest.TestCase):
    """#2726: X.690 §10.2 universal DER tag-construction rules + `_decode_token`
    and `token_refusal` size & DER enforcement."""

    @classmethod
    def setUpClass(cls):
        cls.tsa_dir = tempfile.mkdtemp(prefix="libration-2726-tsa-")
        _generate_local_tsa(cls.tsa_dir, name="Fictional 2726 TSA")
        cls.ca_path = os.path.join(cls.tsa_dir, "ca.crt")
        cls.ca_pem = pathlib.Path(cls.ca_path).read_bytes()
        cls.sign = staticmethod(local_tsa_signer(cls.tsa_dir))

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tsa_dir, ignore_errors=True)

    @staticmethod
    def _mutate_tsr_pki_status_ber_constructed_utf8(tsr: bytes) -> bytes:
        """Replace unsigned `PKIStatusInfo` (`SEQUENCE { INTEGER 0 }`) in a
        genuine OpenSSL `TimeStampResp` with `PKIStatusInfo` carrying a
        BER-only constructed `UTF8String` (`0x2C` wrapping two `0x0C` chunks)
        inside `statusString`, leaving the signed `TimeStampToken` untouched."""
        assert tsr[0] == 0x30 and tsr[1] >= 0x81
        hdr_len = 2 + (tsr[1] & 0x7F)
        body = tsr[hdr_len:]
        assert body[:5] == b"\x30\x03\x02\x01\x00"
        ber_utf8 = _der_tlv(0x2C, _der_tlv(0x0C, b"fictional ") + _der_tlv(0x0C, b"mitm"))
        status_string = _der_tlv(0x30, ber_utf8)
        pki_status_info = _der_tlv(0x30, b"\x02\x01\x00" + status_string)
        return _der_tlv(0x30, pki_status_info + body[5:])

    def test_der_sequence_refusal_enforces_x690_10_2_universal_tag_rules(self):
        pad = _der_tlv(0x04, b"P" * 64)
        bad_elements = [
            ("universal_eoc_0x00", b"\x00\x00"),
            ("universal_eoc_constructed_0x20", b"\x20\x00"),
            ("primitive_sequence_0x10", b"\x10\x02\x05\x00"),
            ("primitive_set_0x11", b"\x11\x02\x05\x00"),
            ("constructed_integer_0x22", _der_tlv(0x22, b"\x02\x01\x00")),
            ("constructed_bit_string_0x23", _der_tlv(0x23, b"\x03\x02\x00\xaa")),
            ("constructed_octet_string_0x24", _der_tlv(0x24, _der_tlv(0x04, b"ab") + _der_tlv(0x04, b"cd"))),
            ("constructed_utf8_string_0x2c", _der_tlv(0x2C, _der_tlv(0x0C, b"ab") + _der_tlv(0x0C, b"cd"))),
            ("constructed_printable_string_0x33", _der_tlv(0x33, _der_tlv(0x13, b"OK"))),
            ("constructed_ia5_string_0x36", _der_tlv(0x36, _der_tlv(0x16, b"a@example.edu"))),
            ("constructed_utc_time_0x37", _der_tlv(0x37, _der_tlv(0x17, b"261214000000Z"))),
            ("constructed_gen_time_0x38", _der_tlv(0x38, _der_tlv(0x18, b"20261214000000Z"))),
            ("constructed_universal_high_tag_0x3f_0x1f", b"\x3f\x1f\x02\x05\x00"),
        ]
        for label, bad_elem in bad_elements:
            with self.subTest(case=label):
                payload = _der_tlv(0x30, bad_elem + pad)
                self.assertIsNotNone(_der_sequence_refusal(payload), label)

        # Positive controls: non-universal classes (context/application/private)
        # may be primitive or constructed; real OpenSSL / DigiCert / Sectigo
        # tokens and real X.509 certs must all pass.
        good_non_universal = _der_tlv(
            0x30,
            _der_tlv(0x80, b"ctx-prim")
            + _der_tlv(0xA0, _der_tlv(0x02, b"\x01"))
            + _der_tlv(0x41, b"app-prim")
            + _der_tlv(0x61, _der_tlv(0x04, b"app-cons"))
            + _der_tlv(0xC2, b"priv-prim")
            + _der_tlv(0xE2, _der_tlv(0x0C, b"priv-cons"))
            + _der_tlv(0x31, _der_tlv(0x02, b"\x02"))
            + pad,
        )
        self.assertIsNone(_der_sequence_refusal(good_non_universal))

        digest = hashlib.sha256(b"fictional-2726-good").digest()
        live_tsr = self.sign(make_query(digest))
        self.assertIsNone(_der_sequence_refusal(live_tsr))

        ca_der = base64.b64decode(b"".join(self.ca_pem.splitlines()[1:-1]), validate=True)
        self.assertIsNone(_der_sequence_refusal(ca_der, min_bytes=1, max_bytes=_MAX_CA_PEM_BYTES))

        for name in ("digicert.tsr", "sectigo.tsr"):
            fixture = ROOT / "evals" / "records" / "tsa" / name
            if fixture.exists():
                self.assertIsNone(_der_sequence_refusal(fixture.read_bytes()), name)

    def test_live_mitm_ber_constructed_utf8_in_pki_status_info_rejected_end_to_end(self):
        digest = hashlib.sha256(b"fictional-2726-mitm-ber").digest()
        query = make_query(digest)
        genuine_tsr = self.sign(query)
        ber_tsr = self._mutate_tsr_pki_status_ber_constructed_utf8(genuine_tsr)

        # Witness: raw OpenSSL `ts -verify` accepts the BER-mutated TSR, so
        # strict DER enforcement in `anchor.py` is what closes the MITM gap.
        with tempfile.TemporaryDirectory(prefix="libration-2726-ber-") as d:
            qp = os.path.join(d, "q.tsq")
            bp = os.path.join(d, "ber.tsr")
            pathlib.Path(qp).write_bytes(query)
            pathlib.Path(bp).write_bytes(ber_tsr)
            raw_ossl = subprocess.run(
                [
                    "openssl", "ts", "-verify", "-queryfile", qp,
                    "-in", bp, "-CAfile", self.ca_path,
                ],
                capture_output=True, timeout=30,
            )
            self.assertEqual(raw_ossl.returncode, 0)
            self.assertIn(b"Verification: OK", raw_ossl.stdout + raw_ossl.stderr)

        # Confirm the BER-mutated TSR is rejected across every anchor surface.
        self.assertIsNotNone(_der_sequence_refusal(ber_tsr))
        self.assertFalse(verify_reply(query, ber_tsr, self.ca_path))
        self.assertIsNotNone(token_refusal(ber_tsr, digest, self.ca_path))
        self.assertFalse(verify_token(ber_tsr, digest, self.ca_path))
        decoded, refusal = _decode_token(base64.b64encode(ber_tsr).decode("ascii"))
        self.assertIsNone(decoded)
        self.assertIsNotNone(refusal)

        # Neither checkpoint_tenant nor checkpoint_card may commit a BER-mutated TSR.
        conn_t = _StubConn(T_HARD, _make_chain(T_HARD))
        with self.assertRaises(ValueError):
            checkpoint_tenant(
                conn_t, tenant_id=T_HARD,
                sign=lambda q: self._mutate_tsr_pki_status_ber_constructed_utf8(self.sign(q)),
                trusted_ca_pem=self.ca_pem,
            )
        self.assertEqual(conn_t.checkpoints, [])
        self.assertEqual(conn_t.tx_entered, 0)

        conn_c = _StubConn(T_HARD, _make_chain(T_HARD))
        with self.assertRaises(ValueError):
            checkpoint_card(
                conn_c, tenant_id=T_HARD, card_id=CARD_H,
                sign=lambda q: self._mutate_tsr_pki_status_ber_constructed_utf8(self.sign(q)),
                trusted_ca_pem=self.ca_pem,
            )
        self.assertEqual(conn_c.checkpoints, [])
        self.assertEqual(conn_c.card_merkle, [])
        self.assertEqual(conn_c.tx_entered, 0)

    def test_decode_token_and_token_refusal_enforce_size_cap_and_der_without_openssl(self):
        oversized_200k = _der_seq_of_exact_size(200 * 1024)
        oversized_b64 = base64.b64encode(oversized_200k).decode("ascii")
        boundary_over = _der_seq_of_exact_size(_MAX_DER_TOKEN_BYTES + 1)
        boundary_over_b64 = base64.b64encode(boundary_over).decode("ascii")
        boundary_exact = _der_seq_of_exact_size(_MAX_DER_TOKEN_BYTES)
        boundary_exact_b64 = base64.b64encode(boundary_exact).decode("ascii")

        # 1. Pre-decode base64 length cap blocks multi-MiB / 200 KiB payloads BEFORE b64decode!
        with mock.patch("packages.spine.store.anchor.base64.b64decode", side_effect=AssertionError("must not decode oversized b64")):
            tok, ref = _decode_token(oversized_b64)
            self.assertIsNone(tok)
            self.assertIsNotNone(ref)

            huge_2mib_b64 = "A" * (2 * 1024 * 1024)
            tok2, ref2 = _decode_token(huge_2mib_b64)
            self.assertIsNone(tok2)
            self.assertIsNotNone(ref2)

        # 2. Exact boundary: 131,073 bytes (same b64 char count as 131,072!) rejected;
        #    131,072 bytes accepted by _decode_token.
        tok_over, ref_over = _decode_token(boundary_over_b64)
        self.assertIsNone(tok_over)
        self.assertIsNotNone(ref_over)

        tok_exact, ref_exact = _decode_token(boundary_exact_b64)
        self.assertEqual(tok_exact, boundary_exact)
        self.assertIsNone(ref_exact)

        # 3. BER-malformed and trailing-bytes tokens rejected by _decode_token.
        pad = _der_tlv(0x04, b"X" * 64)
        ber_cases = [
            ("ber_0x24", _der_tlv(0x30, _der_tlv(0x24, _der_tlv(0x04, b"ab")) + pad)),
            ("ber_0x10", _der_tlv(0x30, b"\x10\x02\x05\x00" + pad)),
            ("ber_0x11", _der_tlv(0x30, b"\x11\x02\x05\x00" + pad)),
            ("ber_0x00", _der_tlv(0x30, b"\x00\x00" + pad)),
            ("trailing", _der_tlv(0x30, pad) + b"TRAILING"),
        ]
        for label, bad_der in ber_cases:
            with self.subTest(via="_decode_token", case=label):
                tok, ref = _decode_token(base64.b64encode(bad_der).decode("ascii"))
                self.assertIsNone(tok, label)
                self.assertIsNotNone(ref, label)

        # 4. token_refusal() and verify_token() reject oversized & BER tokens
        #    BEFORE invoking `openssl ts -verify`!
        digest = hashlib.sha256(b"fictional-2726-token-refusal").digest()
        real_run = subprocess.run

        def fail_on_ts_verify(cmd, *args, **kwargs):
            if len(cmd) >= 3 and cmd[0] == "openssl" and cmd[1] == "ts" and cmd[2] == "-verify":
                raise AssertionError(f"openssl ts -verify must not run for malformed/oversized token: {cmd}")
            return real_run(cmd, *args, **kwargs)

        with mock.patch("packages.spine.store.anchor.subprocess.run", side_effect=fail_on_ts_verify):
            for label, bad_der in [
                ("oversized_200k", oversized_200k),
                ("boundary_over", boundary_over),
                *ber_cases,
            ]:
                with self.subTest(via="token_refusal", case=label):
                    self.assertIsNotNone(token_refusal(bad_der, digest, self.ca_path), label)
                    self.assertFalse(verify_token(bad_der, digest, self.ca_path), label)

        # 5. _has_verified_head_checkpoint and _signed_rows_still_match ignore
        #    oversized/BER checkpoint rows without invoking OpenSSL ts -verify.
        events = _make_chain(T_HARD)
        head_root = tenant_root([e["row_hash"] for e in events])
        chain = [(e["seq"], e["row_hash"], e["card_id"]) for e in events]
        conn = _StubConn(T_HARD, events)
        conn.add_checkpoint(T_HARD, 1, 2, head_root, oversized_b64)
        conn.add_checkpoint(T_HARD, 1, 2, b"\x00" * 32, oversized_b64)
        with mock.patch("packages.spine.store.anchor.subprocess.run", side_effect=fail_on_ts_verify):
            with conn.cursor() as cur:
                self.assertFalse(
                    _has_verified_head_checkpoint(
                        cur, T_HARD, 1, 2, head_root, self.ca_pem
                    )
                )
                # Mismatched root with oversized token is treated as malformed, not verified.
                _signed_rows_still_match(
                    cur, T_HARD, chain, trusted_ca_pem=self.ca_pem
                )


class _TrackedDerBytes(bytes):
    """`bytes` subclass that records byte-read counts and highest accessed
    offset, proving `_der_sequence_refusal` exits at the bounded high-tag
    prefix rather than scanning a 1 MiB adversarial payload."""

    def __new__(cls, data: bytes) -> "_TrackedDerBytes":
        obj = super().__new__(cls, data)
        obj.read_ops = 0
        obj.bytes_read = 0
        obj.max_offset = -1
        return obj

    def __getitem__(self, key):
        self.read_ops += 1
        if isinstance(key, slice):
            start, stop, step = key.indices(len(self))
            indices = range(start, stop, step)
            self.bytes_read += len(indices)
            if indices:
                self.max_offset = max(self.max_offset, indices[0], indices[-1])
        else:
            idx = key if key >= 0 else len(self) + key
            self.bytes_read += 1
            self.max_offset = max(self.max_offset, idx)
        return super().__getitem__(key)

    def __iter__(self):
        for idx in range(len(self)):
            yield self[idx]


class Anchor2806HighTagBoundAndPerfTests(unittest.TestCase):
    """#2806: bounded ASN.1 base-128 high-tag parsing (no 420k-bit tag
    acceptance, no `O(N^2)` CPU DoS on 1 MiB adversarial payloads)."""

    def test_high_tag_oversized_and_non_minimal_encodings_rejected(self):
        pad = _der_tlv(0x04, b"H" * 64)
        # 420k-bit tag = 60,000 continuation octets of 0xFF + final 0x7F.
        tag_420k_bits = b"\x9f" + (b"\xff" * 60_000) + b"\x7f\x00"
        bad_high_tags = [
            ("420k_bit_high_tag", _der_tlv(0x30, tag_420k_bits)),
            ("6_octet_high_tag", _der_tlv(0x30, b"\x9f\x81\x80\x80\x80\x80\x00\x00" + pad)),
            ("5_octet_overflow_0x80000000", _der_tlv(0x30, b"\x9f\x88\x80\x80\x80\x00\x00" + pad)),
            ("non_minimal_leading_0x80", _der_tlv(0x30, b"\x9f\x80\x1f\x00" + pad)),
            ("non_minimal_tag_30", _der_tlv(0x30, b"\x9f\x1e\x00" + pad)),
            ("non_minimal_tag_0", _der_tlv(0x30, b"\x9f\x00\x00" + pad)),
            ("truncated_high_tag", _der_tlv(0x30, pad + b"\x9f\x81")),
        ]
        for label, payload in bad_high_tags:
            with self.subTest(case=label):
                self.assertIsNotNone(
                    _der_sequence_refusal(payload, min_bytes=1, max_bytes=_MAX_CA_PEM_BYTES),
                    label,
                )

        # Positive controls: minimal valid context-specific high tags 31..0x7FFFFFFF.
        good_high_tags = [
            ("ctx_high_tag_31", _der_tlv(0x30, b"\x9f\x1f\x02ok" + pad)),
            ("ctx_high_tag_4_octets", _der_tlv(0x30, b"\x9f\x81\x82\x83\x04\x02ok" + pad)),
            ("ctx_high_tag_max_31bit", _der_tlv(0x30, b"\x9f\x87\xff\xff\xff\x7f\x02ok" + pad)),
            ("ctx_constructed_high_tag_31", _der_tlv(0x30, b"\xbf\x1f\x04\x04\x02ok" + pad)),
        ]
        for label, payload in good_high_tags:
            with self.subTest(case=label):
                self.assertIsNone(_der_sequence_refusal(payload), label)

    def test_1mib_adversarial_high_tag_payload_rejects_in_bounded_cpu_time(self):
        expected_refusal = "ASN.1 high-tag number exceeds 31-bit DER bound"
        # Process CPU time is immune to OS scheduler preemption under parallel
        # CI (`check-fast`), while an O(N^2) big-int loop on 1 MiB burns tens
        # of CPU seconds and fails this ceiling decisively.
        max_cpu_seconds = 0.5

        # 1. Scaling & early-exit structural witness: 1 KiB vs ~1 MiB
        #    adversarial high-tag DER payloads (both 31-bit overflow and
        #    >5-octet continuation vectors) exit at the bounded high-tag
        #    prefix without scanning the trailing continuation bytes.
        raw_1kib_der = _der_tlv(0x30, b"\x9f" + (b"\xff" * 1_000) + b"\x7f\x00")
        raw_1mib_der = _der_tlv(0x30, b"\x9f" + (b"\xff" * 1_000_000) + b"\x7f\x00")
        raw_1mib_6oct_der = _der_tlv(
            0x30, b"\x9f\x81" + (b"\x80" * 1_000_000) + b"\x00\x00"
        )
        self.assertLessEqual(len(raw_1mib_der), _MAX_CA_PEM_BYTES)
        self.assertLessEqual(len(raw_1mib_6oct_der), _MAX_CA_PEM_BYTES)

        tracked_1kib = _TrackedDerBytes(raw_1kib_der)
        self.assertEqual(
            _der_sequence_refusal(
                tracked_1kib, min_bytes=1, max_bytes=_MAX_CA_PEM_BYTES
            ),
            expected_refusal,
        )
        self.assertGreater(tracked_1kib.read_ops, 0)
        self.assertGreater(tracked_1kib.bytes_read, 0)
        self.assertGreaterEqual(tracked_1kib.max_offset, 9)
        self.assertLessEqual(tracked_1kib.bytes_read, 32)
        self.assertLess(tracked_1kib.max_offset, 32)

        for label, payload in (
            ("1mib_31bit_overflow", raw_1mib_der),
            ("1mib_6octet_bound", raw_1mib_6oct_der),
        ):
            with self.subTest(structural_witness=label):
                tracked = _TrackedDerBytes(payload)
                refusal = _der_sequence_refusal(
                    tracked, min_bytes=1, max_bytes=_MAX_CA_PEM_BYTES
                )
                self.assertEqual(refusal, expected_refusal)
                self.assertGreater(tracked.read_ops, 0)
                self.assertGreater(tracked.bytes_read, 0)
                self.assertGreaterEqual(tracked.max_offset, 10)
                self.assertLessEqual(tracked.read_ops, tracked_1kib.read_ops + 2)
                self.assertLessEqual(tracked.bytes_read, tracked_1kib.bytes_read + 2)
                self.assertLessEqual(tracked.bytes_read, 32)
                self.assertLess(tracked.max_offset, 32)

        # 2. Plain `bytes` ~1 KiB and ~1 MiB DER adversarial high-tag payloads
        #    reject with exact refusal in bounded process CPU time.
        for label, payload in (
            ("1kib_raw_der", raw_1kib_der),
            ("1mib_raw_der", raw_1mib_der),
            ("1mib_6oct_raw_der", raw_1mib_6oct_der),
        ):
            with self.subTest(cpu_bound=label):
                t0 = time.process_time()
                refusal = _der_sequence_refusal(
                    payload, min_bytes=1, max_bytes=_MAX_CA_PEM_BYTES
                )
                elapsed_cpu = time.process_time() - t0
                self.assertEqual(refusal, expected_refusal)
                self.assertLess(
                    elapsed_cpu,
                    max_cpu_seconds,
                    f"{label} took {elapsed_cpu * 1000:.2f}ms CPU "
                    f"(expected < {max_cpu_seconds * 1000:.0f}ms)",
                )

        # 3. ~1 MiB PEM CA carrying a ~740 KiB DER adversarial high-tag payload
        #    (exact #2806 vector through `_validate_ca_pem`) rejects with the
        #    bounded high-tag refusal BEFORE invoking OpenSSL and within
        #    bounded process CPU time.
        pem_inner = _der_tlv(0x30, b"\x9f" + (b"\xff" * 740_000) + b"\x7f\x00")
        b64 = base64.b64encode(pem_inner)
        b64_lines = [b64[i : i + 64] for i in range(0, len(b64), 64)]
        adversarial_pem = (
            b"-----BEGIN CERTIFICATE-----\n"
            + b"\n".join(b64_lines)
            + b"\n-----END CERTIFICATE-----\n"
        )
        self.assertLessEqual(len(adversarial_pem), _MAX_CA_PEM_BYTES)

        with mock.patch.object(
            anchor.subprocess,
            "run",
            side_effect=AssertionError("openssl must not run"),
        ):
            t1 = time.process_time()
            with self.assertRaises(ValueError) as exc_ctx:
                _validate_ca_pem(adversarial_pem)
            elapsed_pem_cpu = time.process_time() - t1

        self.assertIn(expected_refusal, str(exc_ctx.exception))
        self.assertLess(
            elapsed_pem_cpu,
            max_cpu_seconds,
            f"1 MiB adversarial high-tag PEM CA took {elapsed_pem_cpu * 1000:.2f}ms CPU "
            f"(expected < {max_cpu_seconds * 1000:.0f}ms)",
        )


if __name__ == "__main__":
    unittest.main()
