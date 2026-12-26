"""Regression and integration tests for #2306: stray/unsigned/unverified rows in
`spine.checkpoints` must never DoS `checkpoint_tenant()` or suppress fresh
signing of the current chain head, while genuinely pinned-CA-signed conflicting
checkpoints must still fail closed with `ValueError`.
"""
from __future__ import annotations

import base64
import hashlib
import os
import pathlib
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.proof.export import export_card, read_export, write_export  # noqa: E402
from packages.spine.proof.verify import FORMAT_VERSION, verify_export  # noqa: E402
from packages.spine.store.anchor import (  # noqa: E402
    checkpoint_digest,
    checkpoint_tenant,
    local_tsa_signer,
    make_query,
    tenant_root,
    verify_token,
)
from packages.spine.store.fold import _canonical  # noqa: E402
from packages.spine.store.merkle import leaf_hash, merkle_root  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.test_proof_tenant_checkpoint import (  # noqa: E402
    _campus,
    _card_free_page,
    _cli,
    _gate_card,
    _long_lived_tsa,
    _rewrite_at_rest,
)

T_ZERO = "00000000-0000-4000-8000-000000230600"
T_LIVE_DOS = "00000000-0000-4000-8000-000000230601"
T_LIVE_HEAD = "00000000-0000-4000-8000-000000230602"
T_LIVE_TAMPER = "00000000-0000-4000-8000-000000230603"
CARD_A = "00000000-0000-4000-8000-0000002306aa"
EVT_1 = "00000000-0000-4000-8000-0000002306e1"
EVT_2 = "00000000-0000-4000-8000-0000002306e2"


def _make_chain(tenant_id: str) -> list[dict]:
    """Build a genesis-rooted 2-event chain: one card event + one card_id=NULL
    system event, matching `store/fold.py` and `proof/verify.py` byte-for-byte."""
    raw = [
        (1, EVT_1, CARD_A, "notice.approved", "human", "registrar@example.edu",
         {"notice_id": "n-2306-1"}),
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


def _sign_b64(signer, root_hash: bytes, seq_from: int, seq_to: int) -> str:
    digest = checkpoint_digest(root_hash, seq_from, seq_to)
    return base64.b64encode(signer(make_query(digest))).decode("ascii")


class _StubCursor:
    """In-memory cursor modeling `assert_session_tenant`, `spine.events`, and
    `spine.checkpoints` for zero-DB contract verification of `checkpoint_tenant`
    and `_signed_rows_still_match`."""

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
            # Honor ORDER BY (tsa1_ref IS NULL), issued_at DESC, checkpoint_id DESC
            matched.sort(
                key=lambda c: (
                    c["tsa1_ref"] is None,
                    -c["issued_order"],
                    c["checkpoint_id"],
                )
            )
            if "SELECT 1 " in q:
                self._rows = [(1,) for _ in matched]
            else:
                self._rows = [(c["checkpoint_id"], c["tsa1_ref"]) for c in matched]
            return
        if "FROM spine.checkpoints" in q and "ORDER BY seq_to DESC, seq_from, checkpoint_id" in q:
            tid = params[0]
            matched = [cp for cp in self._conn.checkpoints if cp["tenant_id"] == tid]
            matched.sort(key=lambda c: (-c["seq_to"], c["seq_from"], c["checkpoint_id"]))
            if "tsa1_ref" in q:
                self._rows = [
                    (c["checkpoint_id"], c["seq_from"], c["seq_to"], c["root_hash"], c["tsa1_ref"])
                    for c in matched
                ]
            else:
                self._rows = [
                    (c["checkpoint_id"], c["seq_from"], c["seq_to"], c["root_hash"])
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
    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


class _StubConn:
    def __init__(self, tenant_id: str, events: list[dict]):
        self.session_tenant = tenant_id
        self.events = list(events)
        self.checkpoints: list[dict] = []
        self._seq = 0

    def cursor(self):
        return _StubCursor(self)

    def transaction(self):
        return _StubTx()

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
        cid = checkpoint_id or f"00000000-0000-4000-8000-00000023{self._seq:04x}"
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


class Anchor2306ZeroDbContractTests(unittest.TestCase):
    """Zero-DB contract tests driving real `checkpoint_tenant()` with real
    OpenSSL RFC-3161 TSA tokens and both a pinned trusted CA and a foreign
    untrusted CA."""

    @classmethod
    def setUpClass(cls):
        cls.trusted_dir = tempfile.mkdtemp(prefix="libration-2306-trusted-")
        cls.foreign_dir = tempfile.mkdtemp(prefix="libration-2306-foreign-")
        _long_lived_tsa(cls.trusted_dir, 2, name="Trusted Test TSA")
        _long_lived_tsa(cls.foreign_dir, 2, name="Foreign Untrusted TSA")
        cls.ca_path = os.path.join(cls.trusted_dir, "ca.crt")
        with open(cls.ca_path, "rb") as f:
            cls.ca_pem = f.read()
        cls.sign = staticmethod(local_tsa_signer(cls.trusted_dir))
        cls.foreign_sign = staticmethod(local_tsa_signer(cls.foreign_dir))

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.trusted_dir, ignore_errors=True)
        shutil.rmtree(cls.foreign_dir, ignore_errors=True)

    def _conn_with_card_checkpoint(self):
        events = _make_chain(T_ZERO)
        conn = _StubConn(T_ZERO, events)
        card_events = [e for e in events if e["card_id"] == CARD_A]
        c_root = merkle_root([leaf_hash(e["row_hash"]) for e in card_events])
        c_tok = _sign_b64(self.sign, c_root, card_events[0]["seq"], card_events[-1]["seq"])
        conn.add_checkpoint(T_ZERO, card_events[0]["seq"], card_events[-1]["seq"], c_root, c_tok)
        return conn, events

    def test_stray_null_token_bogus_root_does_not_halt_checkpoint_tenant_and_verifies_green(self):
        conn, events = self._conn_with_card_checkpoint()
        stray_id = conn.add_checkpoint(T_ZERO, 1, 1, b"\x00" * 32, None)

        with self.assertLogs("packages.spine.store.anchor", level="WARNING") as logs:
            new_id = checkpoint_tenant(
                conn, tenant_id=T_ZERO, sign=self.sign, trusted_ca_pem=self.ca_pem
            )
        self.assertIsNotNone(new_id)
        self.assertTrue(any(stray_id in m for m in logs.output), logs.output)

        # Verify the newly written checkpoint token against the pinned CA.
        created = [c for c in conn.checkpoints if c["checkpoint_id"] == new_id][0]
        head_root = tenant_root([e["row_hash"] for e in events])
        self.assertEqual(created["root_hash"], head_root)
        self.assertTrue(verify_token(
            base64.b64decode(created["tsa1_ref"]),
            checkpoint_digest(head_root, 1, 2),
            self.ca_path,
        ))

        # Build a v2 export carrying the card_id=NULL event + stray NULL row +
        # newly signed tenant checkpoint -> verify_export must be GREEN with
        # `malformed:` surfaced for the stray row.
        export = {
            "format_version": FORMAT_VERSION,
            "events": events,
            "card_merkle": [{
                "card_id": CARD_A,
                "event_id": EVT_1,
                "leaf_hash": leaf_hash(events[0]["row_hash"]),
            }],
            "checkpoints": [
                {
                    "checkpoint_id": c["checkpoint_id"],
                    "seq_from": c["seq_from"],
                    "seq_to": c["seq_to"],
                    "root_hash": c["root_hash"],
                    "tsa1_ref": c["tsa1_ref"],
                }
                for c in conn.checkpoints
            ],
        }
        verdict = verify_export(export, trusted_ca_pem=self.ca_pem)
        self.assertTrue(verdict.ok, verdict.detail)
        self.assertIn(f"malformed: checkpoint row #1 (checkpoint {stray_id}) [tsa1_ref] null",
                      verdict.detail)
        self.assertIn("anchored: tenant chain seq 1..2 at ", verdict.detail)

    def test_stray_malformed_and_unverified_variants_are_logged_and_ignored(self):
        zeros = b"\x00" * 32
        untrusted_tok = _sign_b64(self.foreign_sign, zeros, 1, 1)
        wrong_digest_tok = _sign_b64(self.sign, b"\xff" * 32, 1, 1)
        corrupted_raw = bytearray(base64.b64decode(_sign_b64(self.sign, zeros, 1, 1)))
        corrupted_raw[-1] ^= 0x01
        corrupted_tok = base64.b64encode(bytes(corrupted_raw)).decode("ascii")

        cases = [
            ("null_tsa1_ref", 1, 1, zeros, None),
            ("empty_tsa1_ref", 1, 1, zeros, ""),
            ("whitespace_tsa1_ref", 1, 1, zeros, "   \t\n  "),
            ("json_tsa1_ref", 1, 1, zeros, '{"not":"a-token"}'),
            ("invalid_base64", 1, 1, zeros, "not-valid-base64!!!"),
            ("base64_garbage_bytes", 1, 1, zeros, base64.b64encode(b"not-a-der-token").decode("ascii")),
            ("seq_from_gt_seq_to", 5, 1, zeros, None),
            ("seq_from_zero", 0, 0, zeros, None),
            ("seq_negative", -1, 1, zeros, None),
            ("wrong_length_root", 1, 1, b"\x00" * 4, None),
            ("untrusted_ca_token", 1, 1, zeros, untrusted_tok),
            ("wrong_digest_token", 1, 1, zeros, wrong_digest_tok),
            ("corrupted_sig_token", 1, 1, zeros, corrupted_tok),
        ]
        for label, sf, st, rh, tsa in cases:
            with self.subTest(case=label):
                conn, events = self._conn_with_card_checkpoint()
                stray_id = conn.add_checkpoint(T_ZERO, sf, st, rh, tsa)
                with self.assertLogs("packages.spine.store.anchor", level="WARNING") as logs:
                    new_id = checkpoint_tenant(
                        conn, tenant_id=T_ZERO, sign=self.sign, trusted_ca_pem=self.ca_pem
                    )
                self.assertIsNotNone(new_id, label)
                self.assertTrue(any(stray_id in m for m in logs.output), logs.output)
                # Idle follow-up call must NOT re-sign once a valid head exists.
                self.assertIsNone(
                    checkpoint_tenant(
                        conn, tenant_id=T_ZERO, sign=self.sign, trusted_ca_pem=self.ca_pem
                    ),
                    label,
                )

    def test_stray_head_rows_never_suppress_fresh_signing(self):
        events = _make_chain(T_ZERO)
        head_root = tenant_root([e["row_hash"] for e in events])
        untrusted_head_tok = _sign_b64(self.foreign_sign, head_root, 1, 2)
        wrong_range_tok = _sign_b64(self.sign, head_root, 1, 1)
        corrupted_raw = bytearray(base64.b64decode(_sign_b64(self.sign, head_root, 1, 2)))
        corrupted_raw[-1] ^= 0x01
        corrupted_head_tok = base64.b64encode(bytes(corrupted_raw)).decode("ascii")

        cases = [
            ("head_null", None),
            ("head_empty", ""),
            ("head_whitespace", "   "),
            ("head_garbage", "not-base64!!!"),
            ("head_b64_garbage", base64.b64encode(b"garbage").decode("ascii")),
            ("head_untrusted_ca", untrusted_head_tok),
            ("head_wrong_range_digest", wrong_range_tok),
            ("head_corrupted_signature", corrupted_head_tok),
        ]
        for label, bad_tsa in cases:
            with self.subTest(case=label):
                conn, _ = self._conn_with_card_checkpoint()
                stray_id = conn.add_checkpoint(T_ZERO, 1, 2, head_root, bad_tsa)
                with self.assertLogs("packages.spine.store.anchor", level="WARNING") as logs:
                    new_id = checkpoint_tenant(
                        conn, tenant_id=T_ZERO, sign=self.sign, trusted_ca_pem=self.ca_pem
                    )
                self.assertIsNotNone(new_id, f"{label} suppressed fresh signing")
                self.assertNotEqual(new_id, stray_id)
                self.assertTrue(any(stray_id in m for m in logs.output), logs.output)
                created = [c for c in conn.checkpoints if c["checkpoint_id"] == new_id][0]
                self.assertTrue(verify_token(
                    base64.b64decode(created["tsa1_ref"]),
                    checkpoint_digest(head_root, 1, 2),
                    self.ca_path,
                ))
                # Idle second call finds the newly signed valid head and signs nothing.
                self.assertIsNone(
                    checkpoint_tenant(
                        conn, tenant_id=T_ZERO, sign=self.sign, trusted_ca_pem=self.ca_pem
                    )
                )

    def test_genuine_pinned_ca_conflicting_checkpoint_still_raises_value_error(self):
        conn, events = self._conn_with_card_checkpoint()
        old_root = tenant_root([e["row_hash"] for e in events])
        genuine_id = conn.add_checkpoint(
            T_ZERO, 1, 2, old_root, _sign_b64(self.sign, old_root, 1, 2)
        )

        # Simulate history tamper at rest on event seq 2.
        tampered = list(events)
        e2 = dict(tampered[1])
        e2["payload"] = {"subject": "rewritten"}
        e2["canonical_bytes"] = _canonical({
            "tenant_id": T_ZERO, "seq": 2, "card_id": None,
            "literal": e2["literal"],
            "actor": {"type": e2["actor_type"], "ref": e2["actor_ref"]},
            "payload": e2["payload"],
        })
        e2["row_hash"] = hashlib.sha256(e2["prev_hash"] + e2["canonical_bytes"]).digest()
        tampered[1] = e2
        conn.events = tampered

        # Also plant a stray NULL row AND an unverified head row over the
        # rewritten root — neither may mask the genuine signed conflict.
        rewritten_root = tenant_root([e["row_hash"] for e in tampered])
        conn.add_checkpoint(T_ZERO, 1, 1, b"\x00" * 32, None)
        conn.add_checkpoint(T_ZERO, 1, 2, rewritten_root, None)

        before = len(conn.checkpoints)
        with self.assertRaisesRegex(
            ValueError,
            f"the chain no longer matches checkpoint {genuine_id} over seq 1..2, a row already signed",
        ):
            checkpoint_tenant(
                conn, tenant_id=T_ZERO, sign=self.sign, trusted_ca_pem=self.ca_pem
            )
        self.assertEqual(len(conn.checkpoints), before)

    def test_sign_pin_attribute_is_honored_when_trusted_ca_pem_omitted(self):
        def pinned_sign(query_der: bytes) -> bytes:
            return self.sign(query_der)

        pinned_sign.pin = self.ca_pem

        conn, events = self._conn_with_card_checkpoint()
        head_root = tenant_root([e["row_hash"] for e in events])
        # Untrusted-CA token at the head must NOT suppress signing when sign.pin is set.
        conn.add_checkpoint(
            T_ZERO, 1, 2, head_root, _sign_b64(self.foreign_sign, head_root, 1, 2)
        )
        # Untrusted-CA bogus row must NOT halt anchoring when sign.pin is set.
        conn.add_checkpoint(
            T_ZERO, 1, 1, b"\x00" * 32, _sign_b64(self.foreign_sign, b"\x00" * 32, 1, 1)
        )

        new_id = checkpoint_tenant(conn, tenant_id=T_ZERO, sign=pinned_sign)
        self.assertIsNotNone(new_id)
        self.assertIsNone(checkpoint_tenant(conn, tenant_id=T_ZERO, sign=pinned_sign))

    def test_local_tsa_signer_exposes_pin_and_rejects_corrupted_and_foreign_tokens(self):
        # local_tsa_signer must expose `.pin` matching `ca.crt` so callers without
        # explicit `trusted_ca_pem` still enforce full pinned-CA verification.
        self.assertEqual(
            getattr(self.sign, "pin", None),
            pathlib.Path(self.trusted_dir, "ca.crt").read_bytes(),
        )

        conn, events = self._conn_with_card_checkpoint()
        head_root = tenant_root([e["row_hash"] for e in events])
        corrupted_head = bytearray(base64.b64decode(_sign_b64(self.sign, head_root, 1, 2)))
        corrupted_head[-1] ^= 0x01
        corrupted_bogus = bytearray(base64.b64decode(_sign_b64(self.sign, b"\x00" * 32, 1, 1)))
        corrupted_bogus[-1] ^= 0x01

        conn.add_checkpoint(T_ZERO, 1, 1, b"\x00" * 32, None)
        conn.add_checkpoint(
            T_ZERO, 1, 1, b"\x00" * 32,
            base64.b64encode(bytes(corrupted_bogus)).decode("ascii"),
        )
        conn.add_checkpoint(
            T_ZERO, 1, 1, b"\x00" * 32,
            _sign_b64(self.foreign_sign, b"\x00" * 32, 1, 1),
        )
        conn.add_checkpoint(
            T_ZERO, 1, 2, head_root,
            base64.b64encode(bytes(corrupted_head)).decode("ascii"),
        )
        conn.add_checkpoint(
            T_ZERO, 1, 2, head_root,
            _sign_b64(self.foreign_sign, head_root, 1, 2),
        )

        # No explicit trusted_ca_pem: `self.sign.pin` must reject every corrupted
        # and foreign-CA row and still sign a fresh valid head checkpoint.
        new_id = checkpoint_tenant(conn, tenant_id=T_ZERO, sign=self.sign)
        self.assertIsNotNone(new_id)
        self.assertIsNone(checkpoint_tenant(conn, tenant_id=T_ZERO, sign=self.sign))

        # Rewrite event seq 2 at rest: `self.sign.pin` catches the genuine conflict.
        tampered = list(events)
        e2 = dict(tampered[1])
        e2["payload"] = {"subject": "tampered-pinned"}
        e2["canonical_bytes"] = _canonical({
            "tenant_id": T_ZERO, "seq": 2, "card_id": None,
            "literal": e2["literal"],
            "actor": {"type": e2["actor_type"], "ref": e2["actor_ref"]},
            "payload": e2["payload"],
        })
        e2["row_hash"] = hashlib.sha256(e2["prev_hash"] + e2["canonical_bytes"]).digest()
        tampered[1] = e2
        conn.events = tampered
        with self.assertRaisesRegex(
            ValueError,
            f"the chain no longer matches checkpoint {new_id} over seq 1..2, a row already signed",
        ):
            checkpoint_tenant(conn, tenant_id=T_ZERO, sign=self.sign)

    def test_pinless_signer_without_trusted_ca_pem_fails_closed(self):
        from packages.spine.store.anchor import _verify_checkpoint_token

        def pinless_sign(query_der: bytes) -> bytes:
            return self.sign(query_der)

        conn, events = self._conn_with_card_checkpoint()
        head_root = tenant_root([e["row_hash"] for e in events])
        before = len(conn.checkpoints)

        for bad_ca in (None, b""):
            with self.subTest(trusted_ca_pem=bad_ca):
                with self.assertRaisesRegex(
                    ValueError,
                    "checkpoint_tenant requires trusted_ca_pem or sign.pin",
                ):
                    checkpoint_tenant(
                        conn, tenant_id=T_ZERO, sign=pinless_sign,
                        trusted_ca_pem=bad_ca,
                    )
        self.assertEqual(len(conn.checkpoints), before)

        with self.assertRaisesRegex(ValueError, "requires a pinned CA"):
            _verify_checkpoint_token(b"\x30" + b"\x00" * 63, head_root, 1, 2, None)

    def test_non_der_base64_prefilter_rejects_without_spawning_openssl(self):
        from unittest.mock import patch

        conn, events = self._conn_with_card_checkpoint()
        head_root = tenant_root([e["row_hash"] for e in events])
        non_der_cases = [
            base64.b64encode(b"not-a-der-token").decode("ascii"),
            base64.b64encode(b"\x00" * 128).decode("ascii"),
            base64.b64encode(b"\x30" * 16).decode("ascii"),  # < 64 bytes
        ]
        for bad in non_der_cases:
            conn.add_checkpoint(T_ZERO, 1, 1, b"\x00" * 32, bad)
            conn.add_checkpoint(T_ZERO, 1, 2, head_root, bad)

        with patch("packages.spine.store.anchor.token_refusal") as mock_verify:
            with self.assertLogs("packages.spine.store.anchor", level="WARNING"):
                new_id = checkpoint_tenant(
                    conn, tenant_id=T_ZERO, sign=self.sign, trusted_ca_pem=self.ca_pem
                )
        self.assertIsNotNone(new_id)
        mock_verify.assert_not_called()

    def test_sibling_tampered_head_tenant_checkpoint_is_never_silenced_in_either_uuid_order(self):
        """Both `verify_export` and the standalone CLI verifier must surface an
        unverified sibling tenant checkpoint at the verified head `seq_to`,
        whether the healed valid checkpoint's UUID sorts BEFORE or AFTER the
        tampered row's UUID (Door 4481 A2 / #2306)."""
        events = _make_chain(T_ZERO)
        card_events = [e for e in events if e["card_id"] == CARD_A]
        c_root = merkle_root([leaf_hash(e["row_hash"]) for e in card_events])
        c_tok = _sign_b64(self.sign, c_root, 1, 1)
        head_root = tenant_root([e["row_hash"] for e in events])
        valid_tok = _sign_b64(self.sign, head_root, 1, 2)
        bad_raw = bytearray(base64.b64decode(valid_tok))
        bad_raw[-1] ^= 0x01
        bad_tok = base64.b64encode(bytes(bad_raw)).decode("ascii")

        def _enc_bundle(checkpoints):
            return {
                "format_version": FORMAT_VERSION,
                "events": [
                    {
                        **e,
                        "canonical_bytes": base64.b64encode(e["canonical_bytes"]).decode("ascii"),
                        "prev_hash": (
                            None if e["prev_hash"] is None
                            else base64.b64encode(e["prev_hash"]).decode("ascii")
                        ),
                        "row_hash": base64.b64encode(e["row_hash"]).decode("ascii"),
                    }
                    for e in events
                ],
                "card_merkle": [{
                    "card_id": CARD_A,
                    "event_id": EVT_1,
                    "leaf_hash": base64.b64encode(leaf_hash(events[0]["row_hash"])).decode("ascii"),
                }],
                "checkpoints": [
                    {
                        "checkpoint_id": cid,
                        "seq_from": sf,
                        "seq_to": st,
                        "root_hash": base64.b64encode(rh).decode("ascii"),
                        "tsa1_ref": tok,
                    }
                    for cid, sf, st, rh, tok in checkpoints
                ],
            }

        uuid_low = "00000000-0000-4000-8000-000000230610"
        uuid_mid = "00000000-0000-4000-8000-000000230650"
        uuid_high = "00000000-0000-4000-8000-000000230690"
        card_cp_id = "00000000-0000-4000-8000-000000230601"

        with tempfile.TemporaryDirectory() as d:
            for label, healed_id, tampered_id in (
                ("healed_before_tampered", uuid_low, uuid_high),
                ("tampered_before_healed", uuid_high, uuid_low),
            ):
                with self.subTest(order=label):
                    bundle = _enc_bundle([
                        (card_cp_id, 1, 1, c_root, c_tok),
                        (tampered_id, 1, 2, head_root, bad_tok),
                        (healed_id, 1, 2, head_root, valid_tok),
                        # Second valid sibling must NOT emit a duplicate `anchored:` line.
                        (uuid_mid, 1, 2, head_root, valid_tok),
                    ])
                    path = os.path.join(d, f"{label}.json")
                    write_export(path, bundle)
                    res = verify_export(read_export(path), trusted_ca_pem=self.ca_pem)
                    rc, cli_out = _cli(path, self.ca_path)
                    expected_unverified = (
                        f"unverified: checkpoint {tampered_id} [timestamp] over "
                        "the tenant chain through seq 2"
                    )
                    self.assertTrue(res.ok, res.detail)
                    self.assertEqual(rc, 0, cli_out)
                    for text in (res.detail, cli_out):
                        self.assertIn(expected_unverified, text, f"{label}: {text}")
                        anchored_lines = [
                            ln for ln in text.splitlines()
                            if ln.startswith("anchored: tenant chain seq 1..2 at ")
                        ]
                        self.assertEqual(len(anchored_lines), 1, f"{label}: {text}")


class Anchor2306LivePostgresTests(unittest.TestCase):
    """Live PG18 integration tests under `SET ROLE spine_app` + `FORCE RLS` +
    `checkpoints_insert_only ENABLE ALWAYS` with real OpenSSL RFC-3161 TSA
    tokens, `worker.beat`, `export_card`, `verify_export`, and the standalone
    CLI verifier."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.admin = psycopg.connect(db_util.DSN, autocommit=True)
        cls.trusted_dir = tempfile.mkdtemp(prefix="libration-2306-pg-trusted-")
        cls.foreign_dir = tempfile.mkdtemp(prefix="libration-2306-pg-foreign-")
        _long_lived_tsa(cls.trusted_dir, 2, name="Live Trusted TSA")
        _long_lived_tsa(cls.foreign_dir, 2, name="Live Foreign TSA")
        cls.ca_path = os.path.join(cls.trusted_dir, "ca.crt")
        with open(cls.ca_path, "rb") as f:
            cls.ca_pem = f.read()
        cls.sign = staticmethod(local_tsa_signer(cls.trusted_dir))
        cls.foreign_sign = staticmethod(local_tsa_signer(cls.foreign_dir))
        cls.workdir = tempfile.mkdtemp(prefix="libration-2306-pg-work-")

    @classmethod
    def tearDownClass(cls):
        cls.admin.close()
        shutil.rmtree(cls.trusted_dir, ignore_errors=True)
        shutil.rmtree(cls.foreign_dir, ignore_errors=True)
        shutil.rmtree(cls.workdir, ignore_errors=True)

    def _app_conn(self, tenant_id: str):
        conn = psycopg.connect(db_util.DSN, autocommit=True)
        with conn.cursor() as cur:
            cur.execute("SET ROLE spine_app")
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
        self.addCleanup(conn.close)
        return conn

    def test_live_pg_stray_null_row_under_spine_app_does_not_dos_beat_and_export_is_green(self):
        t = T_LIVE_DOS
        _campus(self.admin, t, "anchor-2306-dos")
        card = _gate_card(self.admin, t)
        _card_free_page(self.admin, t)

        app_conn = self._app_conn(t)
        # Under `spine_app` + FORCE RLS, insert a stray unsigned checkpoint row.
        with app_conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.checkpoints "
                "(tenant_id, seq_from, seq_to, root_hash, tsa1_ref) "
                "VALUES (%s, 1, 1, %s, NULL) RETURNING checkpoint_id::text",
                (t, b"\x00" * 32),
            )
            stray_id = cur.fetchone()[0]
            # Confirm the stray row cannot be deleted (INSERT-only + no DELETE grant).
            with self.assertRaises(psycopg.Error):
                cur.execute(
                    "DELETE FROM spine.checkpoints WHERE tenant_id = %s AND checkpoint_id = %s",
                    (t, stray_id),
                )

        # Beat must succeed, sign the tenant checkpoint, and resolve the gate card.
        out = worker.beat(app_conn, tenant_id=t, sign=self.sign, trusted_ca_pem=self.ca_pem)
        self.assertEqual(out["errors"], {}, out)
        self.assertEqual(out["chain"].get("tenant_anchored"), 1, out)
        self.assertEqual(out["terminal"]["resolved"], 1, out)
        self.assertEqual(out["terminal"]["held"], [], out)

        path = os.path.join(self.workdir, "dos-green.json")
        write_export(path, export_card(app_conn, tenant_id=t, card_id=card))
        verdict = verify_export(read_export(path), trusted_ca_pem=self.ca_pem)
        rc, cli_out = _cli(path, self.ca_path)
        self.assertTrue(verdict.ok, verdict.detail)
        self.assertEqual(rc, 0, cli_out)
        self.assertIn(f"(checkpoint {stray_id}) [tsa1_ref] null", verdict.detail)
        self.assertIn("anchored: tenant chain seq 1..", verdict.detail)

    def test_live_pg_stray_head_rows_do_not_suppress_fresh_signing_under_spine_app(self):
        t = T_LIVE_HEAD
        _campus(self.admin, t, "anchor-2306-head")
        card = _gate_card(self.admin, t)
        _card_free_page(self.admin, t)

        app_conn = self._app_conn(t)
        # Fold without anchoring first so we can plant stray rows at the exact head.
        fold_out = worker._seal(app_conn, tenant_id=t, sign=None)
        self.assertEqual(fold_out["sealed"], 2, fold_out)

        with app_conn.cursor() as cur:
            cur.execute(
                "SELECT seq, row_hash FROM spine.events WHERE tenant_id = %s ORDER BY seq",
                (t,),
            )
            chain = cur.fetchall()
            sf, st = chain[0][0], chain[-1][0]
            head_root = tenant_root([bytes(h) for _s, h in chain])
            bad_tokens = [
                None,
                "",
                "not-base64!!!",
                _sign_b64(self.foreign_sign, head_root, sf, st),
                _sign_b64(self.sign, b"\x11" * 32, sf, st),
            ]
            for bad in bad_tokens:
                cur.execute(
                    "INSERT INTO spine.checkpoints "
                    "(tenant_id, seq_from, seq_to, root_hash, tsa1_ref) "
                    "VALUES (%s, %s, %s, %s, %s)",
                    (t, sf, st, head_root, bad),
                )

        # Fresh signing must NOT be suppressed by any of the stray head rows.
        new_id = checkpoint_tenant(
            app_conn, tenant_id=t, sign=self.sign, trusted_ca_pem=self.ca_pem
        )
        self.assertIsNotNone(new_id)
        # Subsequent idle call sees the newly signed valid checkpoint and returns None.
        self.assertIsNone(
            checkpoint_tenant(
                app_conn, tenant_id=t, sign=self.sign, trusted_ca_pem=self.ca_pem
            )
        )
        # Card checkpoint + full export verification is GREEN.
        out = worker.beat(app_conn, tenant_id=t, sign=self.sign, trusted_ca_pem=self.ca_pem)
        self.assertEqual(out["errors"], {}, out)
        self.assertEqual(out["terminal"]["resolved"], 1, out)

        path = os.path.join(self.workdir, "head-green.json")
        write_export(path, export_card(app_conn, tenant_id=t, card_id=card))
        verdict = verify_export(read_export(path), trusted_ca_pem=self.ca_pem)
        self.assertTrue(verdict.ok, verdict.detail)
        self.assertIn("malformed: checkpoint row ", verdict.detail)

    def test_live_pg_genuine_signed_conflict_still_raises_and_holds_card(self):
        t = T_LIVE_TAMPER
        _campus(self.admin, t, "anchor-2306-tamper")
        card = _gate_card(self.admin, t)
        _card_free_page(self.admin, t)

        app_conn = self._app_conn(t)
        out = worker.beat(app_conn, tenant_id=t, sign=self.sign)
        self.assertEqual(out["errors"], {}, out)

        # Rewrite the page event at rest (requires superuser trigger disable).
        with self.admin.cursor() as cur:
            cur.execute("SELECT max(seq) FROM spine.events WHERE tenant_id = %s", (t,))
            head = cur.fetchone()[0]
        _rewrite_at_rest(self.admin, t, head)

        # Also insert a stray NULL row under spine_app — must not mask the genuine conflict.
        with app_conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.checkpoints "
                "(tenant_id, seq_from, seq_to, root_hash, tsa1_ref) "
                "VALUES (%s, 1, 1, %s, NULL)",
                (t, b"\x00" * 32),
            )
            cur.execute("SELECT count(*) FROM spine.checkpoints WHERE tenant_id = %s", (t,))
            before = cur.fetchone()[0]

        out = worker.beat(app_conn, tenant_id=t, sign=self.sign, trusted_ca_pem=self.ca_pem)
        with app_conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.checkpoints WHERE tenant_id = %s", (t,))
            after = cur.fetchone()[0]

        self.assertEqual(after, before, out)
        self.assertIn("chain", out["errors"], out)
        self.assertIn("the chain no longer matches checkpoint ", out["errors"]["chain"])
        self.assertEqual(out["terminal"]["resolved"], 0, out)
        self.assertEqual(out["terminal"]["held"][0]["layer"], "coverage", out)


if __name__ == "__main__":
    unittest.main()
