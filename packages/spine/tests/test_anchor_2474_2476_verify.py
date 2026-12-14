"""Zero-DB regression and contract tests for #2474 and #2476 in
`packages/spine/store/anchor.py`:

- #2474: `trusted_ca_pem` / `sign.pin` / `local_tsa_signer` `ca.crt` must be
  strictly validated as `bytes`/`bytearray` containing one or more valid X.509
  PEM certificates (rejecting `str`, empty/whitespace, private-key PEM,
  truncated or corrupt certs, non-PEM bytes, and bundles mixing valid certs
  with corrupt or non-cert PEM blocks with `ValueError`), and `token_refusal()`
  must never collapse missing/unreadable/invalid `-CAfile` errors into a
  normal `"ts-verify failed"` forged-token refusal (preventing fail-open
  chain-rewrite laundering and infinite re-stamping).
- #2476: `checkpoint_tenant()` must verify the freshly signed RFC-3161 token
  against the exact `query_der`, `digest`, and `trusted_ca_pem` (DER syntax,
  CA chain, signature, PKIStatus granted, digest, nonce, and sha256 imprint
  algorithm) OUTSIDE the INSERT transaction and raise `ValueError` with zero
  rows inserted on any refusal.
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
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine import worker  # noqa: E402
from packages.spine.store.anchor import (  # noqa: E402
    _has_verified_head_checkpoint,
    _pinned_ca_file,
    _signed_rows_still_match,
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
from packages.spine.tests.local_tsa import WIDE, _generate_local_tsa  # noqa: E402

T_ZERO = "00000000-0000-4000-8000-000000247400"
CARD_A = "00000000-0000-4000-8000-0000002474aa"
EVT_1 = "00000000-0000-4000-8000-0000002474e1"
EVT_2 = "00000000-0000-4000-8000-0000002474e2"


def _make_chain(tenant_id: str) -> list[dict]:
    raw = [
        (1, EVT_1, CARD_A, "notice.approved", "human", "registrar@example.edu",
         {"notice_id": "n-2474-1"}),
        (2, EVT_2, None, "page.sent", "system_job", "worker.page",
         {"subject": "quarantine"}),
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


def _rewrite_seq2(events: list[dict], tenant_id: str, subject: str) -> list[dict]:
    tampered = list(events)
    e2 = dict(tampered[1])
    e2["payload"] = {"subject": subject}
    e2["canonical_bytes"] = _canonical({
        "tenant_id": tenant_id,
        "seq": 2,
        "card_id": None,
        "literal": e2["literal"],
        "actor": {"type": e2["actor_type"], "ref": e2["actor_ref"]},
        "payload": e2["payload"],
    })
    e2["row_hash"] = hashlib.sha256(e2["prev_hash"] + e2["canonical_bytes"]).digest()
    tampered[1] = e2
    return tampered


def _sign_b64(signer, root_hash: bytes, seq_from: int, seq_to: int) -> str:
    digest = checkpoint_digest(root_hash, seq_from, seq_to)
    return base64.b64encode(signer(make_query(digest))).decode("ascii")


def _der_len(n: int) -> bytes:
    if n < 0x80:
        return bytes([n])
    raw = n.to_bytes((n.bit_length() + 7) // 8, "big")
    return bytes([0x80 | len(raw)]) + raw


def _der_tlv(tag: int, body: bytes) -> bytes:
    return bytes([tag]) + _der_len(len(body)) + body


def _make_long_rejection_tsr(reason: str) -> bytes:
    """Build a valid RFC-3161 ASN.1 DER `TimeStampResp` with `PKIStatus =
    rejection (2)` whose DER length exceeds `_MIN_DER_TOKEN_BYTES` (64),
    so it reaches OpenSSL verification rather than only the length prefilter."""
    status_int = _der_tlv(0x02, b"\x02")  # PKIStatus ::= rejection (2)
    status_text = _der_tlv(0x30, _der_tlv(0x0C, reason.encode("utf-8")))
    pki_status_info = _der_tlv(0x30, status_int + status_text)
    return _der_tlv(0x30, pki_status_info)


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
        if q.startswith("SELECT seq, row_hash, card_id FROM spine.events"):
            tid = params[0]
            self._rows = [
                (e["seq"], e["row_hash"], e["card_id"])
                for e in sorted(self._conn.events, key=lambda x: x["seq"])
                if e["tenant_id"] == tid
            ]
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
            matched.sort(
                key=lambda c: (c["tsa1_ref"] is None, -c["issued_order"], c["checkpoint_id"])
            )
            self._rows = [(c["checkpoint_id"], c["tsa1_ref"]) for c in matched]
            return
        if "FROM spine.checkpoints" in q and "ORDER BY seq_to DESC, seq_from, checkpoint_id" in q:
            tid = params[0]
            matched = [cp for cp in self._conn.checkpoints if cp["tenant_id"] == tid]
            matched.sort(key=lambda c: (-c["seq_to"], c["seq_from"], c["checkpoint_id"]))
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
        checkpoint_id: str | None = None,
    ) -> str:
        self._seq += 1
        cid = checkpoint_id or f"00000000-0000-4000-8000-00000024{self._seq:04x}"
        self.checkpoints.append({
            "checkpoint_id": cid,
            "tenant_id": tenant_id,
            "seq_from": seq_from,
            "seq_to": seq_to,
            "root_hash": root_hash,
            "tsa1_ref": tsa1_ref,
            "issued_order": self._seq,
        })
        return cid


class Anchor2474CaValidationTests(unittest.TestCase):
    """#2474: strict X.509 PEM validation on `trusted_ca_pem`, `sign.pin`,
    `local_tsa_signer` (`ca.crt`), `_pinned_ca_file`, and `token_refusal`."""

    @classmethod
    def setUpClass(cls):
        cls.pinned_dir = tempfile.mkdtemp(prefix="libration-2474-pinned-")
        cls.other_dir = tempfile.mkdtemp(prefix="libration-2474-other-")
        _generate_local_tsa(cls.pinned_dir, name="Pinned Test TSA")
        _generate_local_tsa(cls.other_dir, name="Other Test TSA")
        cls.ca_path = os.path.join(cls.pinned_dir, "ca.crt")
        cls.other_ca_path = os.path.join(cls.other_dir, "ca.crt")
        cls.ca_pem = pathlib.Path(cls.ca_path).read_bytes()
        cls.other_ca_pem = pathlib.Path(cls.other_ca_path).read_bytes()
        cls.key_pem = pathlib.Path(cls.pinned_dir, "ca.key").read_bytes()
        cls.sign = staticmethod(local_tsa_signer(cls.pinned_dir))
        cls.other_sign = staticmethod(local_tsa_signer(cls.other_dir))

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.pinned_dir, ignore_errors=True)
        shutil.rmtree(cls.other_dir, ignore_errors=True)

    def _corrupt_ca_cases(self) -> list[tuple[str, object]]:
        corrupt_cert = b"-----BEGIN CERTIFICATE-----\nAAAA\n-----END CERTIFICATE-----\n"
        return [
            ("str_pem", self.ca_pem.decode("ascii")),
            ("str_empty", ""),
            ("int_not_bytes", 42),
            ("newline_only", b"\n"),
            ("whitespace_only", b"   \r\n\t  "),
            ("private_key_pem", self.key_pem),
            ("truncated_ca_head", self.ca_pem[:120]),
            ("truncated_ca_tail", self.ca_pem[-120:]),
            ("non_pem_text", b"not a certificate at all\n"),
            ("nul_bytes", b"\x00\x01\x02\x03"),
            ("corrupt_cert_block", corrupt_cert),
            ("valid_plus_private_key", self.ca_pem + b"\n" + self.key_pem),
            ("valid_plus_truncated", self.ca_pem + b"\n" + self.other_ca_pem[:120]),
            ("valid_plus_corrupt_cert", self.ca_pem + b"\n" + corrupt_cert),
            ("valid_plus_stray_end", self.ca_pem + b"\n-----END CERTIFICATE-----\n"),
            ("malformed_begin_marker", b"-----BEGIN CERTIFICATE----\n" + self.ca_pem),
        ]

    def test_corrupt_trusted_ca_pem_and_sign_pin_prevent_chain_rewrite_laundering(self):
        """Passing corrupt or wrong-type `trusted_ca_pem` (or `sign.pin`) over
        a rewritten chain with a prior genuine CA-signed checkpoint MUST raise
        `ValueError`, never `TypeError`, never call `sign()`, and insert zero
        rows."""
        events = _make_chain(T_ZERO)
        old_root = tenant_root([e["row_hash"] for e in events])
        genuine_tok = _sign_b64(self.sign, old_root, 1, 2)
        rewritten = _rewrite_seq2(events, T_ZERO, "laundered-payload")

        for label, bad_ca in self._corrupt_ca_cases():
            with self.subTest(via="trusted_ca_pem", case=label):
                conn = _StubConn(T_ZERO, rewritten)
                conn.add_checkpoint(T_ZERO, 1, 2, old_root, genuine_tok)
                calls = []

                def spy_sign(q):
                    calls.append(q)
                    return self.sign(q)

                with self.assertRaises(ValueError):
                    checkpoint_tenant(
                        conn, tenant_id=T_ZERO, sign=spy_sign, trusted_ca_pem=bad_ca
                    )
                self.assertEqual(calls, [], f"{label}: signer was called")
                self.assertEqual(len(conn.checkpoints), 1, f"{label}: row inserted")
                self.assertEqual(conn.tx_entered, 0, f"{label}: tx entered")

            with self.subTest(via="sign.pin", case=label):
                conn = _StubConn(T_ZERO, rewritten)
                conn.add_checkpoint(T_ZERO, 1, 2, old_root, genuine_tok)
                calls = []

                def pinned_spy(q):
                    calls.append(q)
                    return self.sign(q)

                pinned_spy.pin = bad_ca
                with self.assertRaises(ValueError):
                    checkpoint_tenant(conn, tenant_id=T_ZERO, sign=pinned_spy)
                self.assertEqual(calls, [], f"{label}: signer was called")
                self.assertEqual(len(conn.checkpoints), 1, f"{label}: row inserted")
                self.assertEqual(conn.tx_entered, 0, f"{label}: tx entered")

    def test_corrupt_trusted_ca_pem_prevents_infinite_restamping_of_existing_head(self):
        """With a genuine verified head checkpoint already present, corrupt
        `trusted_ca_pem` must fail closed with `ValueError` instead of ignoring
        the head row and inserting duplicate checkpoints on every beat."""
        events = _make_chain(T_ZERO)
        head_root = tenant_root([e["row_hash"] for e in events])
        head_tok = _sign_b64(self.sign, head_root, 1, 2)

        for label, bad_ca in self._corrupt_ca_cases():
            with self.subTest(case=label):
                conn = _StubConn(T_ZERO, events)
                conn.add_checkpoint(T_ZERO, 1, 2, head_root, head_tok)
                calls = []

                def spy_sign(q):
                    calls.append(q)
                    return self.sign(q)

                with self.assertRaises(ValueError):
                    checkpoint_tenant(
                        conn, tenant_id=T_ZERO, sign=spy_sign, trusted_ca_pem=bad_ca
                    )
                self.assertEqual(calls, [], label)
                self.assertEqual(len(conn.checkpoints), 1, label)

    def test_pinned_ca_file_and_internal_helpers_reject_corrupt_ca_with_value_error(self):
        events = _make_chain(T_ZERO)
        chain = [(e["seq"], e["row_hash"], e["card_id"]) for e in events]
        head_root = tenant_root([e["row_hash"] for e in events])
        conn = _StubConn(T_ZERO, events)

        for label, bad_ca in self._corrupt_ca_cases():
            with self.subTest(case=label):
                with self.assertRaises(ValueError):
                    with _pinned_ca_file(bad_ca):
                        pass
                with self.assertRaises(ValueError):
                    with conn.cursor() as cur:
                        _signed_rows_still_match(
                            cur, T_ZERO, chain, trusted_ca_pem=bad_ca
                        )
                with self.assertRaises(ValueError):
                    with conn.cursor() as cur:
                        _has_verified_head_checkpoint(
                            cur, T_ZERO, 1, 2, head_root, bad_ca
                        )

    def test_local_tsa_signer_rejects_empty_and_invalid_ca_crt(self):
        bad_bytes_cases = [
            ("empty", b""),
            ("newline", b"\n"),
            ("private_key", self.key_pem),
            ("truncated", self.ca_pem[:120]),
            ("non_pem", b"not a pem certificate"),
            ("valid_plus_key", self.ca_pem + b"\n" + self.key_pem),
            (
                "valid_plus_corrupt",
                self.ca_pem + b"\n-----BEGIN CERTIFICATE-----\nAAAA\n-----END CERTIFICATE-----\n",
            ),
        ]
        with tempfile.TemporaryDirectory(prefix="libration-2474-local-") as root:
            for label, payload in bad_bytes_cases:
                with self.subTest(case=label):
                    d = os.path.join(root, label)
                    shutil.copytree(self.pinned_dir, d)
                    pathlib.Path(d, "ca.crt").write_bytes(payload)
                    with self.assertRaises(ValueError):
                        local_tsa_signer(d)

            # Positive control: multi-cert CA bundle in `ca.crt` succeeds and
            # canonicalizes to LF-only OpenSSL PEM with outside-block lines stripped.
            bundle_dir = os.path.join(root, "bundle_ok")
            shutil.copytree(self.pinned_dir, bundle_dir)
            bundle = b"# rotation bundle\r\n" + self.other_ca_pem + b"\n" + self.ca_pem
            pathlib.Path(bundle_dir, "ca.crt").write_bytes(bundle)
            s = local_tsa_signer(bundle_dir)
            self.assertEqual(s.pin, self.other_ca_pem + self.ca_pem)

    def test_token_refusal_and_verify_token_fail_closed_on_bad_or_unreadable_ca_path(self):
        digest = hashlib.sha256(b"fictional-2474-digest").digest()
        tok = self.sign(make_query(digest))

        # Positive & forged-token controls still follow the exact contract.
        self.assertIsNone(token_refusal(tok, digest, self.ca_path))
        self.assertTrue(verify_token(tok, digest, self.ca_path))
        self.assertEqual(
            token_refusal(tok, digest, self.other_ca_path), "ts-verify failed"
        )
        self.assertFalse(verify_token(tok, digest, self.other_ca_path))

        with tempfile.TemporaryDirectory(prefix="libration-2474-ca-") as d:
            bad_paths: list[tuple[str, object]] = [
                ("none_path", None),
                ("empty_str_path", ""),
                ("missing_file", os.path.join(d, "does-not-exist.crt")),
                ("directory_path", d),
            ]
            for label, content in (
                ("empty_file", b""),
                ("newline_file", b"\n"),
                ("private_key_file", self.key_pem),
                ("truncated_file", self.ca_pem[:120]),
                ("non_pem_file", b"not a pem certificate\n"),
                ("valid_plus_key_file", self.ca_pem + b"\n" + self.key_pem),
            ):
                p = os.path.join(d, f"{label}.crt")
                pathlib.Path(p).write_bytes(content)
                bad_paths.append((label, p))

            for label, ca_arg in bad_paths:
                with self.subTest(case=label):
                    with self.assertRaises(ValueError):
                        token_refusal(tok, digest, ca_arg)
                    with self.assertRaises(ValueError):
                        verify_token(tok, digest, ca_arg)

    def test_valid_multicert_ca_bundle_and_bytearray_work_and_still_catch_rewrites(self):
        bundle_bytes = (
            b"# Fictional campus root rotation bundle\r\n"
            + self.other_ca_pem.replace(b"\n", b"\r\n")
            + b"\r\n# Active authority\r\n"
            + self.ca_pem.rstrip(b"\n")
        )
        for label, ca_arg in (
            ("multicert_bytes", bundle_bytes),
            ("multicert_bytearray", bytearray(bundle_bytes)),
        ):
            with self.subTest(case=label):
                events = _make_chain(T_ZERO)
                conn = _StubConn(T_ZERO, events)
                new_id = checkpoint_tenant(
                    conn, tenant_id=T_ZERO, sign=self.sign, trusted_ca_pem=ca_arg
                )
                self.assertIsNotNone(new_id)
                # Follow-up call finds the verified head row and signs nothing.
                self.assertIsNone(
                    checkpoint_tenant(
                        conn, tenant_id=T_ZERO, sign=self.sign, trusted_ca_pem=ca_arg
                    )
                )
                # Rewriting event seq 2 is caught against the pinned bundle.
                conn.events = _rewrite_seq2(events, T_ZERO, "tampered-under-bundle")
                with self.assertRaisesRegex(
                    ValueError, f"the chain no longer matches checkpoint {new_id}"
                ):
                    checkpoint_tenant(
                        conn, tenant_id=T_ZERO, sign=self.sign, trusted_ca_pem=ca_arg
                    )

    def test_verify_reply_and_worker_assemble_signer_reject_mixed_pem_spine_tsa_ca(self):
        """F1 leg 1: `verify_reply()` and `worker.assemble_signer()` must reject
        mixed-PEM `SPINE_TSA_CA` (`valid_ca + private_key` or `valid_ca +
        corrupt_cert`) at boot rather than booting green and failing every
        `checkpoint_tenant()` beat."""
        digest = hashlib.sha256(b"fictional-f1-mixed-pem").digest()
        query = make_query(digest)
        reply = self.sign(query)
        corrupt_cert = b"-----BEGIN CERTIFICATE-----\nAAAA\n-----END CERTIFICATE-----\n"
        cases = [
            ("valid_plus_private_key", self.ca_pem + b"\n" + self.key_pem),
            ("valid_plus_corrupt_cert", self.ca_pem + b"\n" + corrupt_cert),
            ("valid_plus_truncated_cert", self.ca_pem + b"\n" + self.other_ca_pem[:120]),
        ]
        with tempfile.TemporaryDirectory(prefix="libration-2474-f1-mixed-") as root:
            for label, mixed_pem in cases:
                with self.subTest(case=label):
                    pin_path = os.path.join(root, f"{label}.crt")
                    pathlib.Path(pin_path).write_bytes(mixed_pem)
                    self.assertFalse(verify_reply(query, reply, pin_path), label)
                    with self.assertRaises(SystemExit) as refused:
                        worker.assemble_signer({
                            "SPINE_LOCAL_TSA_DIR": self.pinned_dir,
                            "SPINE_TSA_CA": pin_path,
                        })
                    self.assertIn(
                        "the pinned authority refused the token",
                        str(refused.exception),
                        label,
                    )

    def test_worker_assemble_signer_corrupt_local_ca_crt_raises_system_exit(self):
        """F1 leg 2: when `SPINE_TSA_CA` is unset and `tsa_dir/ca.crt` is
        empty or corrupt, `worker.assemble_signer()` must exit via `SystemExit`
        ('refuses to run on a broken authority'), never uncaught `ValueError`."""
        cases = [
            ("empty", b""),
            ("newline", b"\n"),
            ("private_key", self.key_pem),
            ("non_pem", b"not a pem certificate\n"),
        ]
        with tempfile.TemporaryDirectory(prefix="libration-2474-f1-local-") as root:
            for label, bad_bytes in cases:
                with self.subTest(case=label):
                    d = os.path.join(root, label)
                    shutil.copytree(self.pinned_dir, d)
                    pathlib.Path(d, "ca.crt").write_bytes(bad_bytes)
                    with self.assertRaises(SystemExit) as refused:
                        worker.assemble_signer({"SPINE_LOCAL_TSA_DIR": d})
                    self.assertIn(
                        "refuses to run on a broken authority",
                        str(refused.exception),
                        label,
                    )

    def test_worker_assemble_signer_valid_spine_tsa_ca_overrides_corrupt_local_ca_crt(self):
        """F1 leg 3: when a valid `SPINE_TSA_CA` is provided, `worker.assemble_signer()`
        must succeed even if `tsa_dir/ca.crt` is corrupt or empty, and the
        assembled signer must work end-to-end with `checkpoint_tenant()`."""
        cases = [
            ("empty_local_ca", b""),
            ("garbage_local_ca", b"stale non-pem garbage\n"),
            ("key_local_ca", self.key_pem),
        ]
        with tempfile.TemporaryDirectory(prefix="libration-2474-f1-override-") as root:
            valid_pin = os.path.join(root, "valid-override.crt")
            pathlib.Path(valid_pin).write_bytes(self.ca_pem)
            for label, bad_local_ca in cases:
                with self.subTest(case=label):
                    d = os.path.join(root, label)
                    shutil.copytree(self.pinned_dir, d)
                    pathlib.Path(d, "ca.crt").write_bytes(bad_local_ca)
                    sign, reason = worker.assemble_signer({
                        "SPINE_LOCAL_TSA_DIR": d,
                        "SPINE_TSA_CA": valid_pin,
                    })
                    self.assertIsNone(reason, label)
                    self.assertEqual(sign.pin, self.ca_pem, label)
                    conn = _StubConn(T_ZERO, _make_chain(T_ZERO))
                    new_id = checkpoint_tenant(conn, tenant_id=T_ZERO, sign=sign)
                    self.assertIsNotNone(new_id, label)
                    self.assertIsNone(checkpoint_tenant(conn, tenant_id=T_ZERO, sign=sign))

    def test_bare_cr_control_chars_and_leading_space_pem_differentials_fail_closed(self):
        """Side-Kick R1 P1 #1 (+ #2725): bare `\\r`, `\\x0b`, `\\x0c`, invalid
        UTF-8, C1 controls, non-ASCII inside PEM body, and leading-space PEM
        boundaries must never pass `_validate_ca_pem()` and cause OpenSSL
        `BIO_gets` to drop a cert or fail-open launder a rewrite."""
        events = _make_chain(T_ZERO)
        old_root = tenant_root([e["row_hash"] for e in events])
        genuine_tok = _sign_b64(self.sign, old_root, 1, 2)
        rewritten = _rewrite_seq2(events, T_ZERO, "bare-cr-launder")

        digest = hashlib.sha256(b"fictional-r1-bare-cr").digest()
        query = make_query(digest)
        reply = self.sign(query)

        ca_lines = self.ca_pem.splitlines(keepends=True)
        cases = [
            ("bare_cr_prefix_comment", b"comment\r" + self.ca_pem),
            (
                "bare_cr_after_end_marker",
                self.ca_pem.replace(
                    b"-----END CERTIFICATE-----\n",
                    b"-----END CERTIFICATE-----\rcomment\n",
                ),
            ),
            (
                "bare_cr_between_two_certs",
                self.other_ca_pem.rstrip(b"\n") + b"\r" + self.ca_pem,
            ),
            (
                "bare_cr_2cert_rotation_bundle",
                self.other_ca_pem + b"\n# previous root\r" + self.ca_pem,
            ),
            ("vertical_tab", b"# note\x0b\n" + self.ca_pem),
            ("form_feed", b"# note\x0c\n" + self.ca_pem),
            ("invalid_utf8_comment", b"# bad\xff\xfe\n" + self.ca_pem),
            ("c1_control_comment", b"# c1\xc2\x85\n" + self.ca_pem),
            ("non_ascii_inside_pem_body", b"".join(ca_lines[:2] + [b"\xc3\xa9" + ca_lines[2]] + ca_lines[3:])),
            ("leading_space_begin", b" " + self.ca_pem),
        ]
        with tempfile.TemporaryDirectory(prefix="libration-2474-r1-cr-") as root:
            for label, bad_pem in cases:
                with self.subTest(case=label):
                    conn = _StubConn(T_ZERO, rewritten)
                    conn.add_checkpoint(T_ZERO, 1, 2, old_root, genuine_tok)
                    with self.assertRaises(ValueError):
                        checkpoint_tenant(
                            conn, tenant_id=T_ZERO, sign=self.sign,
                            trusted_ca_pem=bad_pem,
                        )
                    self.assertEqual(len(conn.checkpoints), 1, label)
                    self.assertEqual(conn.tx_entered, 0, label)

                    ca_file = os.path.join(root, f"{label}.crt")
                    pathlib.Path(ca_file).write_bytes(bad_pem)
                    self.assertFalse(verify_reply(query, reply, ca_file), label)
                    with self.assertRaises(ValueError):
                        token_refusal(reply, digest, ca_file)

    def test_trusted_certificate_aux_and_trailing_cert_der_bytes_fail_closed(self):
        """Side-Kick R1 P1 #2: `TRUSTED CERTIFICATE` (including `X509_CERT_AUX`
        trailing bytes `ca_der + b'\\xff\\xff\\xff'`), `X509 CERTIFICATE`, and
        `CERTIFICATE` with trailing DER bytes must all fail closed."""
        events = _make_chain(T_ZERO)
        old_root = tenant_root([e["row_hash"] for e in events])
        genuine_tok = _sign_b64(self.sign, old_root, 1, 2)
        rewritten = _rewrite_seq2(events, T_ZERO, "trusted-cert-launder")

        digest = hashlib.sha256(b"fictional-r1-trusted-cert").digest()
        query = make_query(digest)
        reply = self.sign(query)

        ca_der = base64.b64decode(b"".join(self.ca_pem.splitlines()[1:-1]), validate=True)

        def _wrap(label: bytes, der: bytes) -> bytes:
            b64 = base64.b64encode(der)
            lines = [b64[i:i + 64] for i in range(0, len(b64), 64)]
            return (
                b"-----BEGIN " + label + b"-----\n"
                + b"\n".join(lines)
                + b"\n-----END " + label + b"-----\n"
            )

        cases = [
            ("trusted_cert_with_aux_garbage", _wrap(b"TRUSTED CERTIFICATE", ca_der + b"\xff\xff\xff")),
            ("trusted_cert_plain", _wrap(b"TRUSTED CERTIFICATE", ca_der)),
            ("x509_cert_legacy_label", _wrap(b"X509 CERTIFICATE", ca_der)),
            ("cert_with_trailing_der_bytes", _wrap(b"CERTIFICATE", ca_der + b"\xff\xff\xff")),
        ]
        with tempfile.TemporaryDirectory(prefix="libration-2474-r1-trusted-") as root:
            for label, bad_pem in cases:
                with self.subTest(case=label):
                    conn = _StubConn(T_ZERO, rewritten)
                    conn.add_checkpoint(T_ZERO, 1, 2, old_root, genuine_tok)
                    with self.assertRaises(ValueError):
                        checkpoint_tenant(
                            conn, tenant_id=T_ZERO, sign=self.sign,
                            trusted_ca_pem=bad_pem,
                        )
                    self.assertEqual(len(conn.checkpoints), 1, label)
                    self.assertEqual(conn.tx_entered, 0, label)

                    ca_file = os.path.join(root, f"{label}.crt")
                    pathlib.Path(ca_file).write_bytes(bad_pem)
                    self.assertFalse(verify_reply(query, reply, ca_file), label)
                    with self.assertRaises(ValueError):
                        token_refusal(reply, digest, ca_file)

    def test_validate_ca_file_rejects_fifo_nonblocking_and_oversized_files(self):
        """Side-Kick R1 P2 #3: `_validate_ca_file()` must reject FIFOs without
        blocking and reject CA files/bytes exceeding 1 MiB."""
        digest = hashlib.sha256(b"fictional-r1-fifo").digest()
        query = make_query(digest)
        reply = self.sign(query)

        with tempfile.TemporaryDirectory(prefix="libration-2474-r1-fifo-") as root:
            fifo_path = os.path.join(root, "ca.fifo")
            os.mkfifo(fifo_path)
            with self.assertRaises(ValueError):
                token_refusal(reply, digest, fifo_path)
            self.assertFalse(verify_reply(query, reply, fifo_path))

            oversized_pem = self.ca_pem + b"\n# " + (b"A" * (1024 * 1024)) + b"\n"
            big_path = os.path.join(root, "oversized.crt")
            pathlib.Path(big_path).write_bytes(oversized_pem)
            with self.assertRaises(ValueError):
                token_refusal(reply, digest, big_path)
            self.assertFalse(verify_reply(query, reply, big_path))

            conn = _StubConn(T_ZERO, _make_chain(T_ZERO))
            with self.assertRaises(ValueError):
                checkpoint_tenant(
                    conn, tenant_id=T_ZERO, sign=self.sign,
                    trusted_ca_pem=oversized_pem,
                )
            self.assertEqual(conn.tx_entered, 0)


class Anchor2476PostSignVerificationTests(unittest.TestCase):
    """#2476: `checkpoint_tenant()` must verify the freshly signed token
    against `query_der`, `digest`, and `trusted_ca_pem` BEFORE opening the
    INSERT transaction."""

    @classmethod
    def setUpClass(cls):
        cls.pinned_dir = tempfile.mkdtemp(prefix="libration-2476-pinned-")
        cls.rogue_dir = tempfile.mkdtemp(prefix="libration-2476-rogue-")
        cls.wide_dir = tempfile.mkdtemp(prefix="libration-2476-wide-")
        _generate_local_tsa(cls.pinned_dir, name="Pinned 2476 TSA")
        _generate_local_tsa(cls.rogue_dir, name="Rogue 2476 TSA")
        _generate_local_tsa(cls.wide_dir, digests=WIDE, name="Wide Alg 2476 TSA")
        cls.ca_path = os.path.join(cls.pinned_dir, "ca.crt")
        cls.ca_pem = pathlib.Path(cls.ca_path).read_bytes()
        cls.wide_ca_pem = pathlib.Path(cls.wide_dir, "ca.crt").read_bytes()
        cls.pinned_sign = staticmethod(local_tsa_signer(cls.pinned_dir))
        cls.rogue_sign = staticmethod(local_tsa_signer(cls.rogue_dir))
        cls.wide_sign = staticmethod(local_tsa_signer(cls.wide_dir))

        # Generate a real OpenSSL PKIStatus = rejection (2) DER TimeStampResp
        # by querying `pinned_dir` (sha256-only) with a sha512 query.
        with tempfile.TemporaryDirectory() as d:
            bad_q = os.path.join(d, "bad.tsq")
            rej_r = os.path.join(d, "rej.tsr")
            subprocess.run(
                [
                    "openssl", "ts", "-query",
                    "-digest", hashlib.sha512(b"reject-me").hexdigest(),
                    "-sha512", "-out", bad_q,
                ],
                check=True, capture_output=True, timeout=30,
            )
            subprocess.run(
                [
                    "openssl", "ts", "-reply",
                    "-config", os.path.join(cls.pinned_dir, "tsa.cnf"),
                    "-section", "tsa", "-queryfile", bad_q, "-out", rej_r,
                ],
                check=True, capture_output=True, timeout=30, cwd=cls.pinned_dir,
            )
            cls.openssl_rejection_der = pathlib.Path(rej_r).read_bytes()

        cls.long_rejection_der = _make_long_rejection_tsr(
            "Fictional TSA rejection status message padded past sixty-four DER bytes"
        )
        assert len(cls.long_rejection_der) >= 64 and cls.long_rejection_der[0] == 0x30

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.pinned_dir, ignore_errors=True)
        shutil.rmtree(cls.rogue_dir, ignore_errors=True)
        shutil.rmtree(cls.wide_dir, ignore_errors=True)

    def _fresh_conn(self):
        events = _make_chain(T_ZERO)
        conn = _StubConn(T_ZERO, events)
        card_events = [e for e in events if e["card_id"] == CARD_A]
        c_root = merkle_root([leaf_hash(e["row_hash"]) for e in card_events])
        c_tok = _sign_b64(self.pinned_sign, c_root, 1, 1)
        conn.add_checkpoint(T_ZERO, 1, 1, c_root, c_tok)
        head_root = tenant_root([e["row_hash"] for e in events])
        head_digest = checkpoint_digest(head_root, 1, 2)
        return conn, head_root, head_digest

    def test_wrong_ca_signer_rejected_with_zero_inserts(self):
        conn, _root, _digest = self._fresh_conn()
        before = len(conn.checkpoints)
        with self.assertRaises(ValueError):
            checkpoint_tenant(
                conn,
                tenant_id=T_ZERO,
                sign=self.rogue_sign,
                trusted_ca_pem=self.ca_pem,
            )
        self.assertEqual(len(conn.checkpoints), before)
        self.assertEqual(conn.tx_entered, 0)

    def test_openssl_pki_status_rejection_der_rejected_with_zero_inserts(self):
        for label, rej_der in (
            ("openssl_real_rejection", self.openssl_rejection_der),
            ("der_rejection_over_64_bytes", self.long_rejection_der),
        ):
            with self.subTest(case=label):
                conn, _root, _digest = self._fresh_conn()
                before = len(conn.checkpoints)
                with self.assertRaises(ValueError):
                    checkpoint_tenant(
                        conn,
                        tenant_id=T_ZERO,
                        sign=lambda _q, d=rej_der: d,
                        trusted_ca_pem=self.ca_pem,
                    )
                self.assertEqual(len(conn.checkpoints), before, label)
                self.assertEqual(conn.tx_entered, 0, label)

    def test_wrong_digest_signed_by_pinned_ca_rejected_with_zero_inserts(self):
        conn, _root, _digest = self._fresh_conn()
        before = len(conn.checkpoints)
        other_digest = hashlib.sha256(b"different-checkpoint-digest").digest()

        def wrong_digest_signer(_query_der: bytes) -> bytes:
            return self.pinned_sign(make_query(other_digest))

        with self.assertRaises(ValueError):
            checkpoint_tenant(
                conn,
                tenant_id=T_ZERO,
                sign=wrong_digest_signer,
                trusted_ca_pem=self.ca_pem,
            )
        self.assertEqual(len(conn.checkpoints), before)
        self.assertEqual(conn.tx_entered, 0)

    def test_wrong_nonce_replay_signed_by_pinned_ca_rejected_with_zero_inserts(self):
        """A genuine `CA_PINNED` token over the EXACT SAME checkpoint digest
        but answering an earlier query (different nonce) must be refused."""
        conn, _root, head_digest = self._fresh_conn()
        before = len(conn.checkpoints)
        replayed_token = self.pinned_sign(make_query(head_digest))
        # Confirm it verifies by bare digest alone, proving nonce verification
        # (`verify_reply`) is what catches it!
        self.assertIsNone(token_refusal(replayed_token, head_digest, self.ca_path))

        with self.assertRaises(ValueError):
            checkpoint_tenant(
                conn,
                tenant_id=T_ZERO,
                sign=lambda _q: replayed_token,
                trusted_ca_pem=self.ca_pem,
            )
        self.assertEqual(len(conn.checkpoints), before)
        self.assertEqual(conn.tx_entered, 0)

    def test_non_sha256_algorithm_signed_by_pinned_ca_rejected_with_zero_inserts(self):
        """A real `sha3-256` token signed by the pinned CA over the exact 32-byte
        digest must be rejected with zero rows inserted."""
        events = _make_chain(T_ZERO)
        conn = _StubConn(T_ZERO, events)
        head_root = tenant_root([e["row_hash"] for e in events])
        head_digest = checkpoint_digest(head_root, 1, 2)

        with tempfile.TemporaryDirectory() as d:
            qpath = os.path.join(d, "sha3.tsq")
            subprocess.run(
                [
                    "openssl", "ts", "-query",
                    "-digest", head_digest.hex(), "-sha3-256",
                    "-cert", "-out", qpath,
                ],
                check=True, capture_output=True, timeout=30,
            )
            sha3_token = self.wide_sign(pathlib.Path(qpath).read_bytes())

        with self.assertRaises(ValueError):
            checkpoint_tenant(
                conn,
                tenant_id=T_ZERO,
                sign=lambda _q: sha3_token,
                trusted_ca_pem=self.wide_ca_pem,
            )
        self.assertEqual(len(conn.checkpoints), 0)
        self.assertEqual(conn.tx_entered, 0)

    def test_malformed_and_corrupted_signer_outputs_rejected_with_zero_inserts(self):
        conn_tmp, _root, head_digest = self._fresh_conn()
        valid_der = self.pinned_sign(make_query(head_digest))
        corrupted = bytearray(valid_der)
        corrupted[-1] ^= 0x01

        bad_outputs = [
            ("none", None),
            ("str_b64", base64.b64encode(valid_der).decode("ascii")),
            ("empty_bytes", b""),
            ("non_der_bytes", b"not-a-der-token"),
            ("short_der", b"\x30" * 16),
            ("corrupted_sig", bytes(corrupted)),
        ]
        for label, bad in bad_outputs:
            with self.subTest(case=label):
                conn, _r, _d = self._fresh_conn()
                before = len(conn.checkpoints)
                with self.assertRaises(ValueError):
                    checkpoint_tenant(
                        conn,
                        tenant_id=T_ZERO,
                        sign=lambda _q, out=bad: out,
                        trusted_ca_pem=self.ca_pem,
                    )
                self.assertEqual(len(conn.checkpoints), before, label)
                self.assertEqual(conn.tx_entered, 0, label)

    def test_honest_signer_verifies_outside_transaction_and_commits_once(self):
        """Control: a genuine signer answering `query_der` under `CA_PINNED`
        signs and verifies BEFORE `conn.transaction()` is opened, then inserts
        exactly one verified row and is idempotent on the next beat."""
        conn, head_root, head_digest = self._fresh_conn()
        tx_at_sign = []

        def observing_sign(query_der: bytes) -> bytes:
            tx_at_sign.append(conn.tx_entered)
            return self.pinned_sign(query_der)

        new_id = checkpoint_tenant(
            conn,
            tenant_id=T_ZERO,
            sign=observing_sign,
            trusted_ca_pem=self.ca_pem,
        )
        self.assertIsNotNone(new_id)
        self.assertEqual(tx_at_sign, [0], "transaction opened before signing")
        self.assertEqual(conn.tx_entered, 1)
        created = [c for c in conn.checkpoints if c["checkpoint_id"] == new_id][0]
        self.assertTrue(
            verify_token(
                base64.b64decode(created["tsa1_ref"]),
                head_digest,
                self.ca_path,
            )
        )
        self.assertIsNone(
            checkpoint_tenant(
                conn,
                tenant_id=T_ZERO,
                sign=observing_sign,
                trusted_ca_pem=self.ca_pem,
            )
        )
        self.assertEqual(conn.tx_entered, 1)

    def test_trailing_bytes_concatenated_tsr_oversized_and_ber_encodings_rejected(self):
        """F2: outer ASN.1 DER `SEQUENCE` exact-length and size-cap check must
        reject trailing bytes, concatenated TSRs, oversized payloads,
        indefinite-length BER (`0x80`), non-minimal DER lengths, truncated DER,
        and reserved `0xFF` length octets BEFORE `verify_reply` and BEFORE
        opening `conn.transaction()`."""
        def _tamper_cases(query_der: bytes) -> list[tuple[str, bytes]]:
            valid_tsr = self.pinned_sign(query_der)
            # Extract inner bytes of valid_tsr's outer DER SEQUENCE (0x30 0x82 hi lo ...)
            assert valid_tsr[0] == 0x30 and valid_tsr[1] >= 0x81
            hdr_len = 2 + (valid_tsr[1] & 0x7F)
            inner = valid_tsr[hdr_len:]
            return [
                ("trailing_ascii_garbage", valid_tsr + b"TRAILING_GARBAGE"),
                ("trailing_1024_nul_bytes", valid_tsr + b"\x00" * 1024),
                ("concatenated_valid_tsr", valid_tsr + valid_tsr),
                ("oversized_2mib_payload", valid_tsr + b"X" * (2 * 1024 * 1024)),
                ("indefinite_length_ber", b"\x30\x80" + inner + b"\x00\x00"),
                ("non_minimal_short_in_long_form", b"\x30\x81\x40" + b"\x00" * 64),
                ("non_minimal_leading_zero_len", b"\x30\x82\x00\x80" + b"\x00" * 128),
                ("truncated_der_sequence", valid_tsr[:-1]),
                ("reserved_0xff_length_octet", b"\x30\xff" + b"\x00" * 64),
            ]

        probe_q = make_query(hashlib.sha256(b"f2-probe").digest())
        for label, bad_reply in _tamper_cases(probe_q):
            with self.subTest(via="verify_reply", case=label):
                self.assertFalse(
                    verify_reply(probe_q, bad_reply, self.ca_path), label
                )

        # Now drive through `checkpoint_tenant()` with a live signer that wraps
        # the real `query_der` reply in each malformed outer shape!
        transforms = [
            ("trailing_ascii_garbage", lambda t: t + b"TRAILING_GARBAGE"),
            ("trailing_1024_nul_bytes", lambda t: t + b"\x00" * 1024),
            ("concatenated_valid_tsr", lambda t: t + t),
            ("oversized_2mib_payload", lambda t: t + b"X" * (2 * 1024 * 1024)),
            (
                "indefinite_length_ber",
                lambda t: b"\x30\x80" + t[2 + (t[1] & 0x7F):] + b"\x00\x00",
            ),
            ("non_minimal_short_in_long_form", lambda _t: b"\x30\x81\x40" + b"\x00" * 64),
            ("non_minimal_leading_zero_len", lambda _t: b"\x30\x82\x00\x80" + b"\x00" * 128),
            ("truncated_der_sequence", lambda t: t[:-1]),
            ("reserved_0xff_length_octet", lambda _t: b"\x30\xff" + b"\x00" * 64),
        ]
        for label, transform in transforms:
            with self.subTest(via="checkpoint_tenant", case=label):
                conn, _root, _digest = self._fresh_conn()
                before = len(conn.checkpoints)

                def tampered_sign(query_der: bytes, fn=transform) -> bytes:
                    return fn(self.pinned_sign(query_der))

                with self.assertRaises(ValueError):
                    checkpoint_tenant(
                        conn,
                        tenant_id=T_ZERO,
                        sign=tampered_sign,
                        trusted_ca_pem=self.ca_pem,
                    )
                self.assertEqual(len(conn.checkpoints), before, label)
                self.assertEqual(conn.tx_entered, 0, label)

    def test_inner_ber_indefinite_length_non_minimal_and_deep_der_rejected(self):
        """Side-Kick R1 P2 #4: recursive strict DER validation must reject
        inner BER indefinite-length (`0x80`), inner non-minimal DER lengths
        (`0x81 <0x80` or leading-zero `0x82 0x00 ...`), and excessive nesting
        even inside a valid outer DER `SEQUENCE` that OpenSSL accepts."""
        def _rewrap_status(tsr: bytes, new_status: bytes) -> bytes:
            hdr = 2 + (tsr[1] & 0x7F)
            body = tsr[hdr:]
            assert body[:5] == b"\x30\x03\x02\x01\x00"
            return _der_tlv(0x30, new_status + body[5:])

        deep_der = b"\x04\x40" + (b"D" * 64)
        for _ in range(36):
            deep_der = _der_tlv(0x30, deep_der)

        transforms = [
            (
                "inner_ber_indefinite_status",
                lambda t: _rewrap_status(t, b"\x30\x80\x02\x01\x00\x00\x00"),
            ),
            (
                "inner_non_minimal_short_in_long",
                lambda t: _rewrap_status(t, b"\x30\x81\x03\x02\x01\x00"),
            ),
            (
                "inner_non_minimal_leading_zero",
                lambda t: _rewrap_status(t, b"\x30\x82\x00\x03\x02\x01\x00"),
            ),
            ("excessive_der_nesting_depth", lambda _t: deep_der),
        ]

        probe_q = make_query(hashlib.sha256(b"r1-inner-ber-probe").digest())
        probe_tsr = self.pinned_sign(probe_q)
        for label, transform in transforms:
            with self.subTest(via="verify_reply", case=label):
                self.assertFalse(
                    verify_reply(probe_q, transform(probe_tsr), self.ca_path),
                    label,
                )

        for label, transform in transforms:
            with self.subTest(via="checkpoint_tenant", case=label):
                conn, _root, _digest = self._fresh_conn()
                before = len(conn.checkpoints)

                def ber_sign(query_der: bytes, fn=transform) -> bytes:
                    return fn(self.pinned_sign(query_der))

                with self.assertRaises(ValueError):
                    checkpoint_tenant(
                        conn,
                        tenant_id=T_ZERO,
                        sign=ber_sign,
                        trusted_ca_pem=self.ca_pem,
                    )
                self.assertEqual(len(conn.checkpoints), before, label)
                self.assertEqual(conn.tx_entered, 0, label)


if __name__ == "__main__":
    unittest.main()
