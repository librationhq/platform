"""Zero-DB regression and contract tests for #2595 and #2600 in
`packages/spine/store/anchor.py` (and `packages/spine/worker.py::_seal`).

Kill table (zero-DB, real OpenSSL local test CAs, injected clocks):
- #2595 (`checkpoint_card`):
  - Missing CA pin (no `trusted_ca_pem` and no `sign.pin`), empty
    `trusted_ca_pem=b""` (even when `sign.pin` is valid), and empty `sign.pin`
    fail closed with `ValueError` BEFORE calling `sign()` or opening a DB
    transaction (0 `card_merkle`, 0 `checkpoints`).
  - Corrupt / wrong-type `trusted_ca_pem` or `sign.pin` (`str`, `int`,
    whitespace, private key PEM, truncated cert, bare CR, `TRUSTED
    CERTIFICATE`, non-PEM, mixed valid + corrupt) fails closed with
    `ValueError` BEFORE calling `sign()` (0 writes).
  - Rogue-CA signed RFC-3161 token rejected with `ValueError` (0 writes).
  - OpenSSL `PKIStatus = rejection (2)` DER `TimeStampResp` (both real OpenSSL
    rejection and >64-byte padded rejection DER) rejected with `ValueError`
    (0 writes).
  - Wrong-digest token signed by the pinned CA rejected with `ValueError`
    (0 writes).
  - Wrong-nonce replay (valid pinned-CA token over the exact same card
    `checkpoint_digest` answering an earlier `make_query`) rejected with
    `ValueError` (0 writes).
  - Non-sha256 algorithm (`sha3-256`) token signed by the pinned CA over the
    exact card `checkpoint_digest` rejected with `ValueError` (0 writes).
  - Non-bytes / empty / non-DER / short DER / corrupted-signature / trailing
    bytes / concatenated TSR / >128 KiB / outer & inner BER indefinite-length /
    non-minimal DER length / reserved 0xFF / deep DER nesting outputs rejected
    with `ValueError` (0 writes).
  - Positive controls: honest signer via explicit `trusted_ca_pem`, via
    `sign.pin` fallback, and split-pin override (`trusted_ca_pem` wins over
    `sign.pin`) verifies OUTSIDE `conn.transaction()`, commits `card_merkle`
    leaves and verified `checkpoints` row atomically.
  - Non-stranding worker recovery: a failed card anchor inside `worker.beat`
    writes zero `card_merkle` leaves, leaving the card in
    `worker._unanchored_cards`; the next beat with a healthy signer anchors
    both card and tenant and transitions the card to `resolved` over a GREEN
    verified export.
  - `worker._seal` threads explicit `trusted_ca_pem` into `checkpoint_card`
    (unpinned signer + explicit `trusted_ca_pem`, split-pin override, and
    rogue-CA rejection).
- #2600 (`tenant_root`):
  - Empty `list`, `tuple`, `iter([])`, empty generator `(h for h in ())`, and
    empty `filter` raise `ValueError` (never `RecursionError`).
  - Bare `bytes`, `bytearray`, `memoryview`, `str`, and non-iterables (`None`,
    `int`) raise `ValueError`.
  - Non-32-byte elements (`b""`, `b"short"`, 31-byte, 33-byte) and non-exact-
    `bytes` elements (`bytearray(32)`, `memoryview`, `str`, `None`, `int`,
    `bytes` subclass) — including inside lists and generators — raise
    `ValueError`.
  - Positive controls: 1..5 valid 32-byte `bytes` hashes via `list`, `tuple`,
    and one-shot generator return identical 32-byte RFC-6962 roots matching
    `packages/spine/proof/verify.py::_tenant_root`.
"""
from __future__ import annotations

import base64
from datetime import datetime, timezone
import hashlib
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import DEFAULT, patch

ROOT = pathlib.Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from packages.spine.proof.export import export_card, read_export, write_export  # noqa: E402
from packages.spine.proof.verify import _tenant_root as verify_tenant_root  # noqa: E402
from packages.spine.proof.verify import verify_export  # noqa: E402
from packages.spine.store.anchor import (  # noqa: E402
    TENANT_LEAF,
    TENANT_NODE,
    checkpoint_card,
    checkpoint_digest,
    local_tsa_signer,
    make_query,
    tenant_root,
    token_refusal,
    verify_token,
)
from packages.spine.store.fold import _canonical  # noqa: E402
from packages.spine.store.merkle import leaf_hash, merkle_root  # noqa: E402
from packages.spine.tests.local_tsa import WIDE, _generate_local_tsa  # noqa: E402

T_2595 = "00000000-0000-4000-8000-000000259501"
CARD_A = "00000000-0000-4000-8000-0000002595a1"
EVT_1 = "00000000-0000-4000-8000-0000002595e1"
EVT_2 = "00000000-0000-4000-8000-0000002595e2"
EVT_3 = "00000000-0000-4000-8000-0000002595e3"
DOMAIN_TIME = datetime(2026, 12, 14, 15, 0, tzinfo=timezone.utc)


def _der_len(n: int) -> bytes:
    if n < 0x80:
        return bytes([n])
    raw = n.to_bytes((n.bit_length() + 7) // 8, "big")
    return bytes([0x80 | len(raw)]) + raw


def _der_tlv(tag: int, body: bytes) -> bytes:
    return bytes([tag]) + _der_len(len(body)) + body


def _make_long_rejection_tsr(reason: str) -> bytes:
    status_int = _der_tlv(0x02, b"\x02")  # PKIStatus ::= rejection (2)
    status_text = _der_tlv(0x30, _der_tlv(0x0C, reason.encode("utf-8")))
    pki_status_info = _der_tlv(0x30, status_int + status_text)
    return _der_tlv(0x30, pki_status_info)


def _build_event(
    tenant_id: str,
    seq: int,
    event_id: str,
    card_id: str | None,
    literal: str,
    actor_type: str,
    actor_ref: str,
    payload: dict,
    prev_hash: bytes | None,
) -> dict:
    envelope = {
        "tenant_id": tenant_id,
        "seq": seq,
        "card_id": card_id,
        "literal": literal,
        "actor": {"type": actor_type, "ref": actor_ref},
        "payload": payload,
    }
    canon = _canonical(envelope)
    row_hash = hashlib.sha256((prev_hash or b"") + canon).digest()
    return {
        "event_id": event_id,
        "tenant_id": tenant_id,
        "seq": seq,
        "card_id": card_id,
        "literal": literal,
        "actor_type": actor_type,
        "actor_ref": actor_ref,
        "payload": payload,
        "canonical_bytes": canon,
        "prev_hash": prev_hash,
        "row_hash": row_hash,
    }


def _make_card_chain(tenant_id: str) -> list[dict]:
    e1 = _build_event(
        tenant_id, 1, EVT_1, CARD_A, "notice.approved",
        "human", "registrar@example.edu", {"notice_id": "n-2595-1"}, None,
    )
    e2 = _build_event(
        tenant_id, 2, EVT_2, CARD_A, "notice.resolved",
        "human", "ops@example.edu", {"notice_id": "n-2595-1"}, e1["row_hash"],
    )
    e3 = _build_event(
        tenant_id, 3, EVT_3, None, "page.sent",
        "system_job", "worker.page", {"subject": "fictional-status"}, e2["row_hash"],
    )
    return [e1, e2, e3]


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
        if q.startswith("SELECT DISTINCT e.card_id FROM spine.events e LEFT JOIN spine.card_merkle"):
            tid = params[0]
            anchored = {
                m["event_id"] for m in self._conn.card_merkle
                if m["tenant_id"] == tid
            }
            seen: list[str] = []
            for e in sorted(self._conn.events, key=lambda x: x["seq"]):
                if (
                    e["tenant_id"] == tid
                    and e["card_id"] is not None
                    and e["event_id"] not in anchored
                    and e["card_id"] not in seen
                ):
                    seen.append(e["card_id"])
            self._rows = [(cid,) for cid in seen]
            return
        if q.startswith("SELECT event_id, seq, row_hash FROM spine.events"):
            tid, cid = params
            self._rows = [
                (e["event_id"], e["seq"], e["row_hash"])
                for e in sorted(self._conn.events, key=lambda x: x["seq"])
                if e["tenant_id"] == tid and e["card_id"] == cid
            ]
            return
        if q.startswith("SELECT row_hash FROM spine.events WHERE tenant_id = %s AND card_id = %s"):
            tid, cid = params
            self._rows = [
                (e["row_hash"],)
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
        if q.startswith("SELECT 1 FROM spine.events WHERE tenant_id"):
            self._rows = [(1,) for e in self._conn.events
                          if (e["tenant_id"], e["card_id"]) == params][:1]
            return
        if q.startswith("SELECT 1 FROM spine.checkpoints WHERE tenant_id"):
            self._rows = [(1,) for cp in self._conn.checkpoints
                          if cp["tenant_id"] == params[0]][:1]
            return
        if q.startswith("SELECT seq FROM ("):
            self._rows = [(1,)]  # one stretch, all of them
            return
        if "FROM spine.events e CROSS JOIN LATERAL" in q:  # nothing cut away
            self._rows = [
                (e["card_id"], e["literal"], e["actor_type"], e["actor_ref"],
                 e["payload"], 1)
                for e in self._conn.events if e["tenant_id"] == params["tenant"]]
            return
        if q.startswith("SELECT count(*) FROM spine.events"):
            self._rows = [(sum(
                e["tenant_id"] == params[0] for e in self._conn.events),)]
            return
        if q.startswith("SELECT event_id, tenant_id, seq, card_id, literal, actor_type, actor_ref"):
            tid = params[0]
            self._rows = [
                (
                    e["event_id"], e["tenant_id"], e["seq"], e["card_id"],
                    e["literal"], e["actor_type"], e["actor_ref"], e["payload"],
                    e["canonical_bytes"], e["prev_hash"], e["row_hash"],
                )
                for e in sorted(self._conn.events, key=lambda x: x["seq"])
                if e["tenant_id"] == tid
            ]
            return
        if q.startswith("INSERT INTO spine.card_merkle"):
            tid, cid, eid, leaf = params
            exists = any(
                m["tenant_id"] == tid and m["event_id"] == eid
                for m in self._conn.card_merkle
            )
            if not exists:
                self._conn.card_merkle.append({
                    "tenant_id": tid,
                    "card_id": cid,
                    "event_id": eid,
                    "leaf_hash": bytes(leaf),
                })
            self._rows = []
            return
        if q.startswith("SELECT card_id, event_id, leaf_hash FROM spine.card_merkle"):
            tid = params[0]
            matched = [m for m in self._conn.card_merkle if m["tenant_id"] == tid]
            matched.sort(key=lambda m: (m["card_id"], m["event_id"]))
            self._rows = [(m["card_id"], m["event_id"], m["leaf_hash"]) for m in matched]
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
        if "FROM spine.checkpoints" in q and "AND root_hash = %s ORDER BY issued_at DESC" in q:
            tid, rh = params
            matched = [
                cp for cp in self._conn.checkpoints
                if cp["tenant_id"] == tid and bytes(cp["root_hash"]) == bytes(rh)
            ]
            matched.sort(key=lambda c: (-c["issued_order"], c["checkpoint_id"]))
            self._rows = [
                (c["checkpoint_id"], c["seq_from"], c["seq_to"], c["tsa1_ref"])
                for c in matched
            ]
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
        if "FROM spine.checkpoints" in q and "ORDER BY issued_at, checkpoint_id" in q:
            tid = params[0]
            matched = [cp for cp in self._conn.checkpoints if cp["tenant_id"] == tid]
            matched.sort(key=lambda c: (c["issued_order"], c["checkpoint_id"]))
            self._rows = [
                (c["checkpoint_id"], c["root_hash"], c["tsa1_ref"], c["seq_from"], c["seq_to"])
                for c in matched
            ]
            return
        if q.startswith("INSERT INTO spine.checkpoints"):
            tid, sf, st, rh, tsa1 = params
            cid = self._conn.add_checkpoint(tid, sf, st, bytes(rh), tsa1)
            self._rows = [(cid,)]
            return
        if q.startswith("SELECT value FROM spine.send_policy WHERE policy_key = 'blast_radius_cap'"):
            self._rows = [({"cap": 150},)]
            return
        if "FROM spine.impact_snapshots" in q:
            self._rows = [(0, False)]
            return
        if q.startswith("SELECT card_id::text, base FROM spine.cards"):
            tid = params[0]
            self._rows = [
                (cid, card["base"])
                for cid, card in self._conn.cards.items()
                if card["tenant_id"] == tid
                and card["base"] in ("active", "resolved_pending_proof")
                and card["resolve"] == "verified_resolved"
                and card["protect"] == "protect_complete"
            ]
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
    def __init__(self, tenant_id: str, events: list[dict], *, card_ready: bool = True):
        self.closed = False
        self.session_tenant = tenant_id
        self.events = list(events)
        self.staging: list[dict] = []
        self.card_merkle: list[dict] = []
        self.checkpoints: list[dict] = []
        self.cards: dict[str, dict] = {}
        if card_ready:
            self.cards[CARD_A] = {
                "tenant_id": tenant_id,
                "base": "resolved_pending_proof",
                "resolve": "verified_resolved",
                "protect": "protect_complete",
            }
        self._cp_seq = 0
        self._evt_seq = len(self.events)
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
        self._cp_seq += 1
        cid = checkpoint_id or f"00000000-0000-4000-8000-00000025{self._cp_seq:04x}"
        self.checkpoints.append({
            "checkpoint_id": cid,
            "tenant_id": tenant_id,
            "seq_from": seq_from,
            "seq_to": seq_to,
            "root_hash": root_hash,
            "tsa1_ref": tsa1_ref,
            "issued_order": self._cp_seq,
        })
        return cid

    def fold_staged(self, tenant_id: str) -> dict:
        sealed = 0
        remaining: list[dict] = []
        for item in self.staging:
            if item["tenant_id"] != tenant_id:
                remaining.append(item)
                continue
            self._evt_seq += 1
            prev = self.events[-1]["row_hash"] if self.events else None
            eid = f"00000000-0000-4000-8000-00000025e{self._evt_seq:03x}"
            self.events.append(_build_event(
                tenant_id, self._evt_seq, eid, item["card_id"],
                item["literal"], item["actor_type"], item["actor_ref"],
                item["payload"], prev,
            ))
            sealed += 1
        self.staging = remaining
        return {"sealed": sealed, "quarantined": 0}

    def commit_terminal_action(
        self, tenant_id: str, card_id: str, action: str, payload_fn, **_expect
    ) -> None:
        assert action == "seal_proof", f"unexpected terminal action: {action}"
        payload = payload_fn(self.cards[card_id])
        self.cards[card_id]["base"] = "resolved"
        self.staging.append({
            "tenant_id": tenant_id,
            "card_id": card_id,
            "literal": "card.proof_finalized",
            "actor_type": "system_job",
            "actor_ref": "worker.terminal",
            "payload": payload,
        })


class Anchor2595CheckpointCardTests(unittest.TestCase):
    """#2595: `checkpoint_card()` must validate pinned CA PEM and verify the
    freshly signed RFC-3161 reply against query, digest, sha256 imprint
    algorithm, and pinned CA BEFORE writing to `card_merkle`/`checkpoints`."""

    @classmethod
    def setUpClass(cls):
        cls.pinned_dir = tempfile.mkdtemp(prefix="libration-2595-pinned-")
        cls.rogue_dir = tempfile.mkdtemp(prefix="libration-2595-rogue-")
        cls.wide_dir = tempfile.mkdtemp(prefix="libration-2595-wide-")
        _generate_local_tsa(cls.pinned_dir, name="Pinned Card TSA")
        _generate_local_tsa(cls.rogue_dir, name="Rogue Card TSA")
        _generate_local_tsa(cls.wide_dir, digests=WIDE, name="Wide Card TSA")

        cls.ca_path = os.path.join(cls.pinned_dir, "ca.crt")
        cls.rogue_ca_path = os.path.join(cls.rogue_dir, "ca.crt")
        cls.wide_ca_path = os.path.join(cls.wide_dir, "ca.crt")
        cls.ca_pem = pathlib.Path(cls.ca_path).read_bytes()
        cls.rogue_ca_pem = pathlib.Path(cls.rogue_ca_path).read_bytes()
        cls.wide_ca_pem = pathlib.Path(cls.wide_ca_path).read_bytes()
        cls.key_pem = pathlib.Path(cls.pinned_dir, "ca.key").read_bytes()

        cls.pinned_sign = staticmethod(local_tsa_signer(cls.pinned_dir))
        cls.rogue_sign = staticmethod(local_tsa_signer(cls.rogue_dir))
        cls.wide_sign = staticmethod(local_tsa_signer(cls.wide_dir))

        # Produce a real OpenSSL PKIStatus = rejection (2) DER TimeStampResp
        # by submitting a sha1 query to the sha256-only local TSA.
        with tempfile.TemporaryDirectory() as d:
            sha1_q = os.path.join(d, "sha1.tsq")
            rej_r = os.path.join(d, "rej.tsr")
            subprocess.run(
                [
                    "openssl", "ts", "-query",
                    "-digest", hashlib.sha1(b"fictional-reject").hexdigest(),
                    "-sha1", "-cert", "-out", sha1_q,
                ],
                check=True, capture_output=True, timeout=30,
            )
            subprocess.run(
                [
                    "openssl", "ts", "-reply",
                    "-config", os.path.join(cls.pinned_dir, "tsa.cnf"),
                    "-section", "tsa",
                    "-queryfile", sha1_q, "-out", rej_r,
                ],
                check=True, capture_output=True, timeout=30, cwd=cls.pinned_dir,
            )
            cls.openssl_rejection_der = pathlib.Path(rej_r).read_bytes()
        cls.long_rejection_der = _make_long_rejection_tsr(
            "Fictional card TSA rejection message padded past sixty-four DER bytes"
        )
        assert len(cls.long_rejection_der) >= 64 and cls.long_rejection_der[0] == 0x30

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.pinned_dir, ignore_errors=True)
        shutil.rmtree(cls.rogue_dir, ignore_errors=True)
        shutil.rmtree(cls.wide_dir, ignore_errors=True)

    def _fresh_conn(self):
        events = _make_card_chain(T_2595)
        conn = _StubConn(T_2595, events)
        card_events = [e for e in events if e["card_id"] == CARD_A]
        c_root = merkle_root([leaf_hash(e["row_hash"]) for e in card_events])
        c_digest = checkpoint_digest(
            c_root, card_events[0]["seq"], card_events[-1]["seq"]
        )
        return conn, c_root, c_digest

    def test_missing_ca_pin_and_empty_trusted_ca_pem_refused_with_zero_writes(self):
        called = []

        def unpinned_sign(query_der: bytes) -> bytes:
            called.append(query_der)
            return self.pinned_sign(query_der)

        self.assertFalse(hasattr(unpinned_sign, "pin"))

        conn, _root, _digest = self._fresh_conn()
        with self.assertRaises(ValueError):
            checkpoint_card(conn, tenant_id=T_2595, card_id=CARD_A, sign=unpinned_sign)
        self.assertEqual(called, [])
        self.assertEqual(conn.tx_entered, 0)
        self.assertEqual(conn.card_merkle, [])
        self.assertEqual(conn.checkpoints, [])

        # Explicit empty trusted_ca_pem=b"" must fail closed even when sign.pin is valid.
        conn2, _root2, _digest2 = self._fresh_conn()
        with self.assertRaises(ValueError):
            checkpoint_card(
                conn2, tenant_id=T_2595, card_id=CARD_A,
                sign=self.pinned_sign, trusted_ca_pem=b"",
            )
        self.assertEqual(conn2.tx_entered, 0)
        self.assertEqual(conn2.card_merkle, [])
        self.assertEqual(conn2.checkpoints, [])

        # Empty sign.pin with trusted_ca_pem=None must also fail closed.
        def empty_pin_sign(query_der: bytes) -> bytes:
            called.append(query_der)
            return self.pinned_sign(query_der)

        empty_pin_sign.pin = b""
        conn3, _root3, _digest3 = self._fresh_conn()
        with self.assertRaises(ValueError):
            checkpoint_card(conn3, tenant_id=T_2595, card_id=CARD_A, sign=empty_pin_sign)
        self.assertEqual(called, [])
        self.assertEqual(conn3.tx_entered, 0)
        self.assertEqual(conn3.card_merkle, [])
        self.assertEqual(conn3.checkpoints, [])

    def test_corrupt_and_wrong_type_trusted_ca_pem_or_sign_pin_refused_before_sign(self):
        corrupt_cert = b"-----BEGIN CERTIFICATE-----\nAAAA\n-----END CERTIFICATE-----\n"
        trusted_cert = self.ca_pem.replace(
            b"BEGIN CERTIFICATE", b"BEGIN TRUSTED CERTIFICATE"
        ).replace(
            b"END CERTIFICATE", b"END TRUSTED CERTIFICATE"
        )
        bad_cas = [
            ("str_pem", self.ca_pem.decode("ascii")),
            ("int_not_bytes", 42),
            ("whitespace_only", b"   \r\n\t "),
            ("private_key_pem", self.key_pem),
            ("truncated_ca", self.ca_pem[:120]),
            ("non_pem_text", b"not a certificate at all\n"),
            ("bare_cr_pem", self.ca_pem.replace(b"\n", b"\r")),
            ("trusted_certificate_label", trusted_cert),
            ("corrupt_cert_block", corrupt_cert),
            ("valid_plus_corrupt", self.ca_pem + b"\n" + corrupt_cert),
        ]
        for label, bad_ca in bad_cas:
            with self.subTest(via="trusted_ca_pem", case=label):
                called = []
                conn, _r, _d = self._fresh_conn()
                with self.assertRaises(ValueError):
                    checkpoint_card(
                        conn, tenant_id=T_2595, card_id=CARD_A,
                        sign=lambda q: called.append(q) or self.pinned_sign(q),
                        trusted_ca_pem=bad_ca,
                    )
                self.assertEqual(called, [], label)
                self.assertEqual(conn.tx_entered, 0, label)
                self.assertEqual(conn.card_merkle, [], label)
                self.assertEqual(conn.checkpoints, [], label)

            with self.subTest(via="sign.pin", case=label):
                called = []
                conn, _r, _d = self._fresh_conn()

                def pinned_spy(query_der: bytes) -> bytes:
                    called.append(query_der)
                    return self.pinned_sign(query_der)

                pinned_spy.pin = bad_ca
                with self.assertRaises(ValueError):
                    checkpoint_card(
                        conn, tenant_id=T_2595, card_id=CARD_A, sign=pinned_spy,
                    )
                self.assertEqual(called, [], label)
                self.assertEqual(conn.tx_entered, 0, label)
                self.assertEqual(conn.card_merkle, [], label)
                self.assertEqual(conn.checkpoints, [], label)

    def test_rogue_ca_signed_token_rejected_with_zero_writes(self):
        # Via explicit trusted_ca_pem
        conn, _r, _d = self._fresh_conn()
        with self.assertRaises(ValueError):
            checkpoint_card(
                conn, tenant_id=T_2595, card_id=CARD_A,
                sign=self.rogue_sign, trusted_ca_pem=self.ca_pem,
            )
        self.assertEqual(conn.tx_entered, 0)
        self.assertEqual(conn.card_merkle, [])
        self.assertEqual(conn.checkpoints, [])

        # Via sign.pin pointing at CA_PINNED while signer signs under CA_ROGUE
        def rogue_with_pinned_ca(query_der: bytes) -> bytes:
            return self.rogue_sign(query_der)

        rogue_with_pinned_ca.pin = self.ca_pem
        conn2, _r2, _d2 = self._fresh_conn()
        with self.assertRaises(ValueError):
            checkpoint_card(
                conn2, tenant_id=T_2595, card_id=CARD_A,
                sign=rogue_with_pinned_ca,
            )
        self.assertEqual(conn2.tx_entered, 0)
        self.assertEqual(conn2.card_merkle, [])
        self.assertEqual(conn2.checkpoints, [])

    def test_openssl_pki_status_rejection_der_rejected_with_zero_writes(self):
        for label, rej_der in (
            ("openssl_real_rejection", self.openssl_rejection_der),
            ("der_rejection_over_64_bytes", self.long_rejection_der),
        ):
            with self.subTest(case=label):
                conn, _r, _d = self._fresh_conn()
                with self.assertRaises(ValueError):
                    checkpoint_card(
                        conn, tenant_id=T_2595, card_id=CARD_A,
                        sign=lambda _q, d=rej_der: d,
                        trusted_ca_pem=self.ca_pem,
                    )
                self.assertEqual(conn.tx_entered, 0, label)
                self.assertEqual(conn.card_merkle, [], label)
                self.assertEqual(conn.checkpoints, [], label)

    def test_wrong_digest_and_wrong_nonce_replay_rejected_with_zero_writes(self):
        conn, _root, card_digest = self._fresh_conn()
        other_digest = hashlib.sha256(b"different-card-checkpoint-digest").digest()

        with self.assertRaises(ValueError):
            checkpoint_card(
                conn, tenant_id=T_2595, card_id=CARD_A,
                sign=lambda _q: self.pinned_sign(make_query(other_digest)),
                trusted_ca_pem=self.ca_pem,
            )
        self.assertEqual(conn.tx_entered, 0)
        self.assertEqual(conn.card_merkle, [])
        self.assertEqual(conn.checkpoints, [])

        # Wrong-nonce replay: valid token over the EXACT card digest, but for an
        # earlier query (different nonce). Confirm digest-only verification passes
        # so verify_reply (nonce binding) is what catches it.
        replayed = self.pinned_sign(make_query(card_digest))
        self.assertIsNone(token_refusal(replayed, card_digest, self.ca_path))

        conn2, _r2, _d2 = self._fresh_conn()
        with self.assertRaises(ValueError):
            checkpoint_card(
                conn2, tenant_id=T_2595, card_id=CARD_A,
                sign=lambda _q: replayed,
                trusted_ca_pem=self.ca_pem,
            )
        self.assertEqual(conn2.tx_entered, 0)
        self.assertEqual(conn2.card_merkle, [])
        self.assertEqual(conn2.checkpoints, [])

    def test_non_sha256_algorithm_token_rejected_with_zero_writes(self):
        conn, _root, card_digest = self._fresh_conn()
        with tempfile.TemporaryDirectory() as d:
            qpath = os.path.join(d, "sha3.tsq")
            subprocess.run(
                [
                    "openssl", "ts", "-query",
                    "-digest", card_digest.hex(), "-sha3-256",
                    "-cert", "-out", qpath,
                ],
                check=True, capture_output=True, timeout=30,
            )
            sha3_token = self.wide_sign(pathlib.Path(qpath).read_bytes())

        with self.assertRaises(ValueError):
            checkpoint_card(
                conn, tenant_id=T_2595, card_id=CARD_A,
                sign=lambda _q: sha3_token,
                trusted_ca_pem=self.wide_ca_pem,
            )
        self.assertEqual(conn.tx_entered, 0)
        self.assertEqual(conn.card_merkle, [])
        self.assertEqual(conn.checkpoints, [])

    def test_malformed_non_bytes_trailing_ber_and_oversized_outputs_rejected_with_zero_writes(self):
        _c, _root, card_digest = self._fresh_conn()
        sample_tsr = self.pinned_sign(make_query(card_digest))
        corrupted = bytearray(sample_tsr)
        corrupted[-1] ^= 0x01

        static_bad = [
            ("none", None),
            ("int", 12345),
            ("str_b64", base64.b64encode(sample_tsr).decode("ascii")),
            ("empty_bytes", b""),
            ("non_der_garbage", b"fake-token"),
            ("short_der", b"\x30" * 16),
            ("corrupted_sig", bytes(corrupted)),
            ("non_minimal_short_in_long", b"\x30\x81\x40" + b"\x00" * 64),
            ("non_minimal_leading_zero", b"\x30\x82\x00\x80" + b"\x00" * 128),
            ("reserved_0xff_len", b"\x30\xff" + b"\x00" * 64),
        ]
        for label, bad in static_bad:
            with self.subTest(case=label):
                conn, _r, _d = self._fresh_conn()
                with self.assertRaises(ValueError):
                    checkpoint_card(
                        conn, tenant_id=T_2595, card_id=CARD_A,
                        sign=lambda _q, out=bad: out,
                        trusted_ca_pem=self.ca_pem,
                    )
                self.assertEqual(conn.tx_entered, 0, label)
                self.assertEqual(conn.card_merkle, [], label)
                self.assertEqual(conn.checkpoints, [], label)

        def _rewrap_status(tsr: bytes, new_status: bytes) -> bytes:
            hdr = 2 + (tsr[1] & 0x7F)
            body = tsr[hdr:]
            assert body[:5] == b"\x30\x03\x02\x01\x00"
            return _der_tlv(0x30, new_status + body[5:])

        deep_der = b"\x04\x40" + (b"D" * 64)
        for _ in range(36):
            deep_der = _der_tlv(0x30, deep_der)

        transforms = [
            ("trailing_ascii_garbage", lambda t: t + b"TRAILING_GARBAGE"),
            ("concatenated_tsr", lambda t: t + t),
            ("oversized_256kib", lambda t: t + b"X" * (256 * 1024)),
            ("outer_ber_indefinite", lambda t: b"\x30\x80" + t[2 + (t[1] & 0x7F):] + b"\x00\x00"),
            ("inner_ber_indefinite", lambda t: _rewrap_status(t, b"\x30\x80\x02\x01\x00\x00\x00")),
            ("inner_non_minimal", lambda t: _rewrap_status(t, b"\x30\x81\x03\x02\x01\x00")),
            ("truncated_tsr", lambda t: t[:-1]),
            ("deep_der_nesting", lambda _t: deep_der),
        ]
        for label, transform in transforms:
            with self.subTest(case=label):
                conn, _r, _d = self._fresh_conn()
                with self.assertRaises(ValueError):
                    checkpoint_card(
                        conn, tenant_id=T_2595, card_id=CARD_A,
                        sign=lambda q, fn=transform: fn(self.pinned_sign(q)),
                        trusted_ca_pem=self.ca_pem,
                    )
                self.assertEqual(conn.tx_entered, 0, label)
                self.assertEqual(conn.card_merkle, [], label)
                self.assertEqual(conn.checkpoints, [], label)

    def test_honest_card_checkpoint_verifies_outside_transaction_and_commits_cleanly(self):
        # 1. Explicit trusted_ca_pem with unpinned external signer
        conn, expected_root, expected_digest = self._fresh_conn()
        tx_at_sign = []

        def observing_unpinned(query_der: bytes) -> bytes:
            tx_at_sign.append(conn.tx_entered)
            return self.pinned_sign(query_der)

        cp_id = checkpoint_card(
            conn, tenant_id=T_2595, card_id=CARD_A,
            sign=observing_unpinned, trusted_ca_pem=self.ca_pem,
        )
        self.assertEqual(tx_at_sign, [0], "transaction opened before sign/verify")
        self.assertEqual(conn.tx_entered, 1)
        self.assertEqual(len(conn.card_merkle), 2)
        self.assertEqual([m["event_id"] for m in conn.card_merkle], [EVT_1, EVT_2])
        self.assertEqual(len(conn.checkpoints), 1)
        cp = conn.checkpoints[0]
        self.assertEqual(cp["checkpoint_id"], cp_id)
        self.assertEqual(cp["root_hash"], expected_root)
        self.assertEqual((cp["seq_from"], cp["seq_to"]), (1, 2))
        token_der = base64.b64decode(cp["tsa1_ref"])
        self.assertTrue(verify_token(token_der, expected_digest, self.ca_path))
        self.assertIsNone(token_refusal(token_der, expected_digest, self.ca_path))

        # 2. Omitted trusted_ca_pem falls back to sign.pin
        conn2, _r2, _d2 = self._fresh_conn()
        cp_id2 = checkpoint_card(
            conn2, tenant_id=T_2595, card_id=CARD_A, sign=self.pinned_sign,
        )
        self.assertTrue(cp_id2)
        self.assertEqual(len(conn2.card_merkle), 2)
        self.assertEqual(len(conn2.checkpoints), 1)

        # 3. Split-pin override: explicit trusted_ca_pem wins over stale sign.pin
        def split_pin_sign(query_der: bytes) -> bytes:
            return self.pinned_sign(query_der)

        split_pin_sign.pin = self.rogue_ca_pem
        conn3, _r3, _d3 = self._fresh_conn()
        cp_id3 = checkpoint_card(
            conn3, tenant_id=T_2595, card_id=CARD_A,
            sign=split_pin_sign, trusted_ca_pem=self.ca_pem,
        )
        self.assertTrue(cp_id3)
        self.assertEqual(len(conn3.card_merkle), 2)
        self.assertEqual(len(conn3.checkpoints), 1)


class Anchor2595WorkerRecoveryTests(unittest.TestCase):
    """End-to-end zero-DB worker tests verifying #2595 prevents card stranding
    and threads explicit `trusted_ca_pem` from `worker._seal` into
    `checkpoint_card`."""

    @classmethod
    def setUpClass(cls):
        cls.pinned_dir = tempfile.mkdtemp(prefix="libration-2595-wk-pinned-")
        cls.rogue_dir = tempfile.mkdtemp(prefix="libration-2595-wk-rogue-")
        _generate_local_tsa(cls.pinned_dir, name="Worker Card Pinned")
        _generate_local_tsa(cls.rogue_dir, name="Worker Card Rogue")
        cls.ca_path = os.path.join(cls.pinned_dir, "ca.crt")
        cls.rogue_ca_path = os.path.join(cls.rogue_dir, "ca.crt")
        cls.ca_pem = pathlib.Path(cls.ca_path).read_bytes()
        cls.rogue_ca_pem = pathlib.Path(cls.rogue_ca_path).read_bytes()
        cls.pinned_sign = staticmethod(local_tsa_signer(cls.pinned_dir))
        cls.rogue_sign = staticmethod(local_tsa_signer(cls.rogue_dir))

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.pinned_dir, ignore_errors=True)
        shutil.rmtree(cls.rogue_dir, ignore_errors=True)

    def _patch_worker_boundaries(self, worker, page_delivery, conn: _StubConn):
        self.enterContext(patch.multiple(
            worker,
            _handoff=DEFAULT,
            _waiting_too_long=DEFAULT,
            _expire=DEFAULT,
            _sweep=DEFAULT,
            _draft_work_orders=DEFAULT,
            sweep_stale=DEFAULT,
            _appeal_clock=DEFAULT,
            _record_request_clock=DEFAULT,
            _page_lane=lambda *_a, **_kw: {
                "unconfigured": "calendar_window (the page fires after hours)"
            },
            _member_code=DEFAULT,
            _mark_beat=DEFAULT,
            complete_recalls=DEFAULT,
            _corrected=DEFAULT,
            _verdict_errors=DEFAULT,
            _current_machine_selection=DEFAULT,
            fold_staging=lambda c, *, tenant_id: c.fold_staged(tenant_id),
            commit_action=lambda c, tid, cid, act, fn, **kw: c.commit_terminal_action(
                tid, cid, act, fn, **kw
            ),
        ))
        worker.complete_recalls.return_value = 0
        worker._corrected.return_value = {}
        worker._verdict_errors.return_value = []
        worker._current_machine_selection.return_value = None
        if hasattr(worker, "_expire_serious_event_modes"):
            self.enterContext(
                patch.object(worker, "_expire_serious_event_modes", return_value=[])
            )
        if hasattr(worker, "_retention_clock"):
            self.enterContext(
                patch.object(worker, "_retention_clock", return_value={})
            )
        self.enterContext(patch.object(page_delivery, "beat", return_value={}))
        self.enterContext(
            patch.object(worker.ride_back, "terminal_close_candidates", return_value={})
        )

    def test_failed_card_checkpoint_does_not_strand_card_and_next_beat_recovers_to_resolved(self):
        from packages.spine import page_delivery, worker

        conn = _StubConn(T_2595, _make_card_chain(T_2595))
        self._patch_worker_boundaries(worker, page_delivery, conn)

        # Beat 1: TSA returns a rogue-CA token (and would previously write
        # bogus card_merkle leaves + unverified checkpoint, permanently
        # stranding CARD_A in resolved_pending_proof!).
        b1 = worker.beat(
            conn, tenant_id=T_2595, sign=self.rogue_sign,
            trusted_ca_pem=self.ca_pem, now=DOMAIN_TIME,
        )
        self.assertIn("chain", b1["errors"], b1)
        self.assertEqual(b1["chain"]["anchored"], 0)
        self.assertEqual(conn.card_merkle, [])
        self.assertEqual(conn.checkpoints, [])
        self.assertEqual(conn.cards[CARD_A]["base"], "resolved_pending_proof")
        # Crucial anti-stranding invariant: _unanchored_cards STILL visits CARD_A!
        self.assertEqual(worker._unanchored_cards(conn, tenant_id=T_2595), [CARD_A])

        # Beat 2: TSA recovers (honest signer) -> card anchors and resolves GREEN!
        b2 = worker.beat(
            conn, tenant_id=T_2595, sign=self.pinned_sign,
            trusted_ca_pem=self.ca_pem, now=DOMAIN_TIME,
        )
        self.assertEqual(b2["errors"], {}, b2)
        self.assertEqual(b2["chain"]["anchored"], 1)
        self.assertEqual(b2["chain"]["tenant_anchored"], 1)
        self.assertEqual(b2["terminal"], {"resolved": 1, "returned": 0, "held": []})
        self.assertEqual(conn.cards[CARD_A]["base"], "resolved")
        self.assertEqual(worker._unanchored_cards(conn, tenant_id=T_2595), [])

        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "export.json")
            write_export(path, export_card(conn, tenant_id=T_2595, card_id=CARD_A))
            bundle = read_export(path)
        verdict = verify_export(bundle, trusted_ca_pem=self.ca_pem)
        self.assertTrue(verdict.ok, verdict.detail)

    def test_worker_seal_threads_explicit_trusted_ca_pem_into_checkpoint_card(self):
        from packages.spine import page_delivery, worker

        # Split-pin signer whose .pin is ROGUE but produces valid PINNED tokens,
        # invoked with explicit trusted_ca_pem=PINNED.
        def split_sign(query_der: bytes) -> bytes:
            return self.pinned_sign(query_der)

        split_sign.pin = self.rogue_ca_pem

        conn = _StubConn(T_2595, _make_card_chain(T_2595), card_ready=False)
        self._patch_worker_boundaries(worker, page_delivery, conn)
        report = worker._seal(
            conn, tenant_id=T_2595, sign=split_sign, trusted_ca_pem=self.ca_pem,
        )
        self.assertEqual(report["anchored"], 1)
        self.assertEqual(report["tenant_anchored"], 1)
        self.assertEqual(len(conn.card_merkle), 2)
        self.assertEqual(len(conn.checkpoints), 2)


class _BytesSubclass(bytes):
    pass


class Anchor2600TenantRootTests(unittest.TestCase):
    """#2600: `tenant_root()` must materialize iterables before checking
    emptiness (no RecursionError), reject bare bytes/bytearray/memoryview/str
    and non-iterables, and require every element to be exact `bytes` of length
    32."""

    def test_tenant_root_rejects_empty_list_tuple_and_empty_iterators_with_value_error(self):
        empty_inputs = [
            ("empty_list", lambda: []),
            ("empty_tuple", lambda: ()),
            ("empty_iter", lambda: iter([])),
            ("empty_generator", lambda: (h for h in ())),
            ("empty_filter", lambda: filter(None, [])),
        ]
        for label, factory in empty_inputs:
            with self.subTest(case=label):
                with self.assertRaises(ValueError):
                    tenant_root(factory())

    def test_tenant_root_rejects_bare_bytes_bytearray_memoryview_str_and_non_iterables(self):
        h32 = hashlib.sha256(b"fictional-bare-input").digest()
        bad_containers = [
            ("empty_bytes", b""),
            ("bytes_32", h32),
            ("bytearray_32", bytearray(h32)),
            ("memoryview_32", memoryview(h32)),
            ("empty_str", ""),
            ("str_32", "a" * 32),
            ("bytes_subclass", _BytesSubclass(h32)),
            ("none", None),
            ("int", 42),
        ]
        for label, bad in bad_containers:
            with self.subTest(case=label):
                with self.assertRaises(ValueError):
                    tenant_root(bad)

    def test_tenant_root_rejects_non_32_byte_and_non_exact_bytes_elements(self):
        valid = hashlib.sha256(b"fictional-valid-event").digest()
        bad_elements = [
            ("empty_bytes", [b""]),
            ("short_bytes", [b"short"]),
            ("len_31", [b"x" * 31]),
            ("len_33", [b"x" * 33]),
            ("bytearray_32", [bytearray(valid)]),
            ("memoryview_32", [memoryview(valid)]),
            ("str_32", ["a" * 32]),
            ("none_elem", [None]),
            ("int_elem", [7]),
            ("bytes_subclass_32", [_BytesSubclass(valid)]),
            ("second_elem_short", [valid, b"short"]),
            ("second_elem_bytearray", [valid, bytearray(valid)]),
        ]
        for label, elems in bad_elements:
            with self.subTest(via="list", case=label):
                with self.assertRaises(ValueError):
                    tenant_root(elems)
            with self.subTest(via="generator", case=label):
                with self.assertRaises(ValueError):
                    tenant_root(h for h in elems)

    def test_tenant_root_accepts_valid_list_tuple_and_generator_and_matches_rfc6962(self):
        hs = [hashlib.sha256(f"fictional-event-{i}".encode()).digest() for i in range(1, 6)]

        # 1 leaf: sha256(0x02 || h0)
        leaf0 = hashlib.sha256(TENANT_LEAF + hs[0]).digest()
        self.assertEqual(tenant_root([hs[0]]), leaf0)
        self.assertEqual(tenant_root((hs[0],)), leaf0)
        self.assertEqual(tenant_root(h for h in hs[:1]), leaf0)

        # 3 leaves: RFC-6962 split (2, 1)
        leaf1 = hashlib.sha256(TENANT_LEAF + hs[1]).digest()
        leaf2 = hashlib.sha256(TENANT_LEAF + hs[2]).digest()
        left_pair = hashlib.sha256(TENANT_NODE + leaf0 + leaf1).digest()
        expected_3 = hashlib.sha256(TENANT_NODE + left_pair + leaf2).digest()
        self.assertEqual(tenant_root(hs[:3]), expected_3)
        self.assertEqual(tenant_root(tuple(hs[:3])), expected_3)
        self.assertEqual(tenant_root(h for h in hs[:3]), expected_3)

        # Parity with packages/spine/proof/verify.py::_tenant_root across 1..5
        for n in range(1, len(hs) + 1):
            got_list = tenant_root(hs[:n])
            got_gen = tenant_root(h for h in hs[:n])
            self.assertEqual(type(got_list), bytes)
            self.assertEqual(len(got_list), 32)
            self.assertEqual(got_list, got_gen)
            self.assertEqual(got_list, verify_tenant_root(hs[:n]))


if __name__ == "__main__":
    unittest.main()
