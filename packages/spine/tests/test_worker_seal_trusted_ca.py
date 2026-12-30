"""Zero-DB regression tests for threading `trusted_ca_pem` through
`worker.beat()` / `worker._terminal()` -> `worker._seal()` ->
`anchor.checkpoint_tenant()`.

Kill table (all zero-DB, real OpenSSL RFC-3161 test CAs, injected clocks):
  - Mode A (`beat` + `_terminal` trailing `_seal`): unpinned external TSA
    signer + explicit `trusted_ca_pem` anchors and seals cleanly without
    raising `ValueError` in either `organ("chain")` or `_terminal`'s trailing
    `_seal`.
  - Mode B (`sign.pin=CA_A` + explicit `trusted_ca_pem=CA_B`): `organ("chain")`
    and `organ("terminal")` share the explicit `CA_B` trust anchor without
    split-trust suppression (`RED [coverage]`), and still detect history tamper
    against checkpoints signed by `CA_B`.
  - Fail-Closed: omitting BOTH `trusted_ca_pem` and `sign.pin`, or passing
    explicit empty `trusted_ca_pem=b""` even when `sign.pin` is set, still
    fails closed with `ValueError`.
  - Backwards Compatibility: omitting `trusted_ca_pem` with a pinned signer
    (`sign.pin` set, e.g. `local_tsa_signer`) continues working verbatim.
"""
from __future__ import annotations

import base64
from datetime import datetime, timezone
import hashlib
import os
import pathlib
import shutil
import sys
import tempfile
import unittest
from unittest.mock import DEFAULT, patch

ROOT = pathlib.Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from packages.spine import page_delivery, worker  # noqa: E402
from packages.spine.proof.export import export_card, read_export, write_export  # noqa: E402
from packages.spine.proof.verify import verify_export  # noqa: E402
from packages.spine.store.anchor import (  # noqa: E402
    checkpoint_digest,
    local_tsa_signer,
    make_query,
    tenant_root,
    verify_token,
)
from packages.spine.store.fold import _canonical  # noqa: E402
from packages.spine.store.merkle import leaf_hash, merkle_root  # noqa: E402
from packages.spine.tests.local_tsa import _generate_local_tsa  # noqa: E402

T_2344 = "00000000-0000-4000-8000-000000234401"
CARD_A = "00000000-0000-4000-8000-0000002344a1"
EVT_1 = "00000000-0000-4000-8000-0000002344e1"
EVT_2 = "00000000-0000-4000-8000-0000002344e2"
DOMAIN_TIME = datetime(2026, 12, 13, 20, 0, tzinfo=timezone.utc)


def _sign_b64(signer, root_hash: bytes, seq_from: int, seq_to: int) -> str:
    digest = checkpoint_digest(root_hash, seq_from, seq_to)
    return base64.b64encode(signer(make_query(digest))).decode("ascii")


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


def _initial_chain(tenant_id: str) -> list[dict]:
    e1 = _build_event(
        tenant_id, 1, EVT_1, CARD_A, "notice.approved",
        "human", "registrar@example.edu", {"notice_id": "n-2344-1"}, None,
    )
    e2 = _build_event(
        tenant_id, 2, EVT_2, None, "page.sent",
        "system_job", "worker.page", {"subject": "quarantine"}, e1["row_hash"],
    )
    return [e1, e2]


class _StubCursor:
    """In-memory cursor supporting the real SQL queries issued by
    `worker._unanchored_cards`, `anchor.checkpoint_card`,
    `anchor.checkpoint_tenant`, `proof.export.export_card`,
    `worker._checkpoint_over`, and `worker._terminal`."""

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
                key=lambda c: (
                    c["tsa1_ref"] is None,
                    -c["issued_order"],
                    c["checkpoint_id"],
                )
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
    def __enter__(self):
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
        self._cp_seq += 1
        cid = checkpoint_id or f"00000000-0000-4000-8000-00000023{self._cp_seq:04x}"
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
            eid = f"00000000-0000-4000-8000-00000023e{self._evt_seq:03x}"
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


class WorkerSealTrustedCaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ca_a_dir = tempfile.mkdtemp(prefix="libration-2344-ca-a-")
        cls.ca_b_dir = tempfile.mkdtemp(prefix="libration-2344-ca-b-")
        _generate_local_tsa(cls.ca_a_dir, name="Worker Seal Alpha")
        _generate_local_tsa(cls.ca_b_dir, name="Worker Seal Beta")
        cls.ca_a_path = os.path.join(cls.ca_a_dir, "ca.crt")
        cls.ca_b_path = os.path.join(cls.ca_b_dir, "ca.crt")
        with open(cls.ca_a_path, "rb") as f:
            cls.ca_a_pem = f.read()
        with open(cls.ca_b_path, "rb") as f:
            cls.ca_b_pem = f.read()
        cls.sign_a_pinned = staticmethod(local_tsa_signer(cls.ca_a_dir))
        cls.sign_b_pinned = staticmethod(local_tsa_signer(cls.ca_b_dir))

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.ca_a_dir, ignore_errors=True)
        shutil.rmtree(cls.ca_b_dir, ignore_errors=True)

    def _external_sign_a(self):
        """An unpinned external TSA signer (no `.pin` attribute) signing under CA_A."""
        base = self.sign_a_pinned

        def sign(query_der: bytes) -> bytes:
            return base(query_der)

        self.assertFalse(hasattr(sign, "pin"))
        return sign

    def _sign_b_with_pin_a(self):
        """A signer producing real tokens under CA_B while carrying `.pin = CA_A`."""
        base = self.sign_b_pinned

        def sign(query_der: bytes) -> bytes:
            return base(query_der)

        sign.pin = self.ca_a_pem
        return sign

    def _patch_worker_boundaries(self, conn: _StubConn):
        """Stub unrelated sibling organs while running REAL `worker.beat`,
        `worker._seal`, `worker._terminal`, `worker._checkpoint_over`,
        `anchor.checkpoint_card`, `anchor.checkpoint_tenant`,
        `proof.export.export_card`, and `proof.verify.verify_export`."""
        self.enterContext(patch.multiple(
            worker,
            _handoff=DEFAULT,
            _expire=DEFAULT,
            _sweep=DEFAULT,
            _draft_work_orders=DEFAULT,
            sweep_stale=DEFAULT,
            _appeal_clock=DEFAULT,
            _record_request_clock=DEFAULT,
            _retention_clock=DEFAULT,
            _expire_serious_event_modes=DEFAULT,
            _waiting_too_long=DEFAULT,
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
        worker._expire_serious_event_modes.return_value = []
        worker._corrected.return_value = {}
        worker._verdict_errors.return_value = []
        worker._current_machine_selection.return_value = None
        self.enterContext(patch.object(page_delivery, "beat", return_value={}))
        self.enterContext(
            patch.object(worker.ride_back, "terminal_close_candidates", return_value={})
        )

    def _tenant_checkpoints(self, conn: _StubConn) -> list[dict]:
        out = []
        for cp in conn.checkpoints:
            hashes = [
                e["row_hash"]
                for e in sorted(conn.events, key=lambda x: x["seq"])
                if e["seq"] <= cp["seq_to"]
            ]
            if (
                cp["seq_from"] == conn.events[0]["seq"]
                and hashes
                and cp["root_hash"] == tenant_root(hashes)
            ):
                out.append(cp)
        return out

    def _verify_export_green(self, conn: _StubConn, trusted_ca_pem: bytes):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "export.json")
            write_export(path, export_card(conn, tenant_id=T_2344, card_id=CARD_A))
            bundle = read_export(path)
        verdict = verify_export(bundle, trusted_ca_pem=trusted_ca_pem)
        self.assertTrue(verdict.ok, verdict.detail)
        return verdict

    def test_mode_a_beat_with_unpinned_external_signer_and_trusted_ca_pem_anchors_and_seals_cleanly(self):
        conn = _StubConn(T_2344, _initial_chain(T_2344))
        self._patch_worker_boundaries(conn)
        external_sign = self._external_sign_a()

        out = worker.beat(
            conn,
            tenant_id=T_2344,
            sign=external_sign,
            trusted_ca_pem=self.ca_a_pem,
            now=DOMAIN_TIME,
        )

        self.assertEqual(out["errors"], {}, out)
        self.assertEqual(out["chain"]["anchoring"], "on")
        self.assertEqual(out["chain"]["anchored"], 1)
        self.assertEqual(out["chain"]["tenant_anchored"], 1)
        self.assertEqual(out["terminal"], {"resolved": 1, "returned": 0, "held": []})
        self.assertEqual(conn.cards[CARD_A]["base"], "resolved")
        self.assertEqual(len(conn.events), 3)

        # Both organ("chain") (seq 1..2) and _terminal's trailing _seal (seq 1..3)
        # wrote real tenant checkpoints verified against CA_A.
        tenant_cps = self._tenant_checkpoints(conn)
        self.assertEqual([(c["seq_from"], c["seq_to"]) for c in tenant_cps], [(1, 2), (1, 3)])
        for cp in tenant_cps:
            self.assertTrue(verify_token(
                base64.b64decode(cp["tsa1_ref"]),
                checkpoint_digest(cp["root_hash"], cp["seq_from"], cp["seq_to"]),
                self.ca_a_path,
            ))

        verdict = self._verify_export_green(conn, self.ca_a_pem)
        self.assertIn("anchored: tenant chain seq 1..3 at ", verdict.detail)

        # Idle follow-up beat signs nothing further.
        before = len(conn.checkpoints)
        out2 = worker.beat(
            conn,
            tenant_id=T_2344,
            sign=external_sign,
            trusted_ca_pem=self.ca_a_pem,
            now=DOMAIN_TIME,
        )
        self.assertEqual(out2["errors"], {}, out2)
        self.assertNotIn("tenant_anchored", out2["chain"])
        self.assertEqual(len(conn.checkpoints), before)

    def test_mode_a_terminal_trailing_seal_with_unpinned_external_signer_and_trusted_ca_pem(self):
        events = _initial_chain(T_2344)
        conn = _StubConn(T_2344, events)
        self._patch_worker_boundaries(conn)
        external_sign = self._external_sign_a()

        # Pre-anchor CARD_A and tenant head seq 1..2 under CA_A so _terminal's
        # pre-seal verify_export passes and exercises the trailing _seal directly.
        c_leaf = leaf_hash(events[0]["row_hash"])
        conn.card_merkle.append({
            "tenant_id": T_2344, "card_id": CARD_A,
            "event_id": EVT_1, "leaf_hash": c_leaf,
        })
        c_root = merkle_root([c_leaf])
        conn.add_checkpoint(T_2344, 1, 1, c_root, _sign_b64(external_sign, c_root, 1, 1))
        t_root = tenant_root([e["row_hash"] for e in events])
        conn.add_checkpoint(T_2344, 1, 2, t_root, _sign_b64(external_sign, t_root, 1, 2))

        out = worker._terminal(
            conn,
            tenant_id=T_2344,
            sign=external_sign,
            trusted_ca_pem=self.ca_a_pem,
        )

        self.assertEqual(out, {"resolved": 1, "returned": 0, "held": []})
        self.assertEqual(conn.cards[CARD_A]["base"], "resolved")
        self.assertEqual(len(conn.events), 3)
        tenant_cps = self._tenant_checkpoints(conn)
        self.assertEqual([(c["seq_from"], c["seq_to"]) for c in tenant_cps], [(1, 2), (1, 3)])
        self.assertTrue(verify_token(
            base64.b64decode(tenant_cps[-1]["tsa1_ref"]),
            checkpoint_digest(tenant_cps[-1]["root_hash"], 1, 3),
            self.ca_a_path,
        ))

    def test_mode_b_beat_split_pin_uses_explicit_trusted_ca_pem_consistently_without_red_coverage(self):
        events = _initial_chain(T_2344)
        conn = _StubConn(T_2344, events)
        self._patch_worker_boundaries(conn)
        sign_b_pin_a = self._sign_b_with_pin_a()

        # Card is anchored under CA_B, while an old tenant checkpoint at head
        # seq 1..2 was signed under CA_A (the stale pin still on sign.pin).
        c_leaf = leaf_hash(events[0]["row_hash"])
        conn.card_merkle.append({
            "tenant_id": T_2344, "card_id": CARD_A,
            "event_id": EVT_1, "leaf_hash": c_leaf,
        })
        c_root = merkle_root([c_leaf])
        conn.add_checkpoint(T_2344, 1, 1, c_root, _sign_b64(self.sign_b_pinned, c_root, 1, 1))
        head_root = tenant_root([e["row_hash"] for e in events])
        stale_ca_a_cp = conn.add_checkpoint(
            T_2344, 1, 2, head_root, _sign_b64(self.sign_a_pinned, head_root, 1, 2)
        )

        with self.assertLogs("packages.spine.store.anchor", level="WARNING") as logs:
            out = worker.beat(
                conn,
                tenant_id=T_2344,
                sign=sign_b_pin_a,
                trusted_ca_pem=self.ca_b_pem,
                now=DOMAIN_TIME,
            )
        self.assertTrue(any(stale_ca_a_cp in msg for msg in logs.output), logs.output)

        self.assertEqual(out["errors"], {}, out)
        # organ("chain") must verify against explicit CA_B, NOT sign.pin=CA_A,
        # so the stale CA_A head row does NOT suppress signing under CA_B.
        self.assertEqual(out["chain"].get("tenant_anchored"), 1, out)
        # organ("terminal") must verify GREEN against CA_B (no RED [coverage] hold).
        self.assertEqual(out["terminal"]["resolved"], 1, out["terminal"])
        self.assertEqual(out["terminal"]["held"], [], out["terminal"])
        self.assertEqual(conn.cards[CARD_A]["base"], "resolved")

        # Fresh tenant checkpoints over seq 1..2 and seq 1..3 verify under CA_B.
        ca_b_verified = [
            cp for cp in self._tenant_checkpoints(conn)
            if cp["checkpoint_id"] != stale_ca_a_cp
            and verify_token(
                base64.b64decode(cp["tsa1_ref"]),
                checkpoint_digest(cp["root_hash"], cp["seq_from"], cp["seq_to"]),
                self.ca_b_path,
            )
        ]
        self.assertEqual([(c["seq_from"], c["seq_to"]) for c in ca_b_verified], [(1, 2), (1, 3)])
        self._verify_export_green(conn, self.ca_b_pem)

        # Follow-up idle beat verifies the CA_B head under CA_B and does not re-sign.
        before = len(conn.checkpoints)
        out2 = worker.beat(
            conn,
            tenant_id=T_2344,
            sign=sign_b_pin_a,
            trusted_ca_pem=self.ca_b_pem,
            now=DOMAIN_TIME,
        )
        self.assertEqual(out2["errors"], {}, out2)
        self.assertNotIn("tenant_anchored", out2["chain"])
        self.assertEqual(len(conn.checkpoints), before)

    def test_mode_b_split_pin_catches_tampered_history_signed_under_explicit_trusted_ca_pem(self):
        events = _initial_chain(T_2344)
        conn = _StubConn(T_2344, events)
        self._patch_worker_boundaries(conn)
        sign_b_pin_a = self._sign_b_with_pin_a()

        # Genuine tenant checkpoint signed under explicit CA_B before tamper.
        orig_root = tenant_root([e["row_hash"] for e in events])
        genuine_ca_b_cp = conn.add_checkpoint(
            T_2344, 1, 2, orig_root, _sign_b64(self.sign_b_pinned, orig_root, 1, 2)
        )

        # Rewrite event seq 2 at rest.
        rewritten_e2 = _build_event(
            T_2344, 2, EVT_2, None, "page.sent",
            "system_job", "worker.page", {"subject": "rewritten"}, events[0]["row_hash"],
        )
        conn.events = [events[0], rewritten_e2]

        # Pre-anchor CARD_A so only checkpoint_tenant runs during organ("chain").
        c_leaf = leaf_hash(events[0]["row_hash"])
        conn.card_merkle.append({
            "tenant_id": T_2344, "card_id": CARD_A,
            "event_id": EVT_1, "leaf_hash": c_leaf,
        })
        c_root = merkle_root([c_leaf])
        conn.add_checkpoint(T_2344, 1, 1, c_root, _sign_b64(self.sign_b_pinned, c_root, 1, 1))
        before = len(conn.checkpoints)

        out = worker.beat(
            conn,
            tenant_id=T_2344,
            sign=sign_b_pin_a,
            trusted_ca_pem=self.ca_b_pem,
            now=DOMAIN_TIME,
        )

        # Must catch the CA_B-signed conflict rather than ignoring it via sign.pin=CA_A.
        self.assertIn("chain", out["errors"], out)
        self.assertIn(f"checkpoint {genuine_ca_b_cp} over seq 1..2", out["errors"]["chain"])
        self.assertEqual(len(conn.checkpoints), before)
        self.assertEqual(out["terminal"]["resolved"], 0)
        self.assertEqual(len(out["terminal"]["held"]), 1)
        self.assertEqual(conn.cards[CARD_A]["base"], "resolved_pending_proof")

    def test_fail_closed_when_both_trusted_ca_pem_and_sign_pin_are_omitted(self):
        conn = _StubConn(T_2344, _initial_chain(T_2344))
        self._patch_worker_boundaries(conn)
        external_sign = self._external_sign_a()

        out = worker.beat(
            conn,
            tenant_id=T_2344,
            sign=external_sign,
            now=DOMAIN_TIME,
        )

        self.assertIn("chain", out["errors"], out)
        self.assertIn(
            "requires trusted_ca_pem or sign.pin",
            out["errors"]["chain"],
        )
        self.assertIn("unconfigured", out["terminal"])
        self.assertEqual(conn.card_merkle, [])
        self.assertEqual(conn.checkpoints, [])
        self.assertEqual(self._tenant_checkpoints(conn), [])

        with self.assertRaises(worker._Partial) as ctx:
            worker._seal(conn, tenant_id=T_2344, sign=external_sign)
        self.assertIn(
            "requires trusted_ca_pem or sign.pin",
            str(ctx.exception),
        )
        self.assertEqual(conn.card_merkle, [])
        self.assertEqual(conn.checkpoints, [])
        self.assertEqual(self._tenant_checkpoints(conn), [])

    def test_fail_closed_when_trusted_ca_pem_is_empty_bytes_even_with_sign_pin(self):
        conn = _StubConn(T_2344, _initial_chain(T_2344))
        self._patch_worker_boundaries(conn)

        # #3476: beat() rejects empty trusted_ca_pem at entry before any organ or DB write.
        with self.assertRaises(ValueError) as ctx:
            worker.beat(
                conn,
                tenant_id=T_2344,
                sign=self.sign_a_pinned,
                trusted_ca_pem=b"",
                now=DOMAIN_TIME,
            )
        self.assertIn("trusted_ca_pem", str(ctx.exception))
        self.assertEqual(conn.card_merkle, [])
        self.assertEqual(conn.checkpoints, [])
        self.assertEqual(self._tenant_checkpoints(conn), [])

    def test_backwards_compatible_sign_pin_fallback_when_trusted_ca_pem_omitted(self):
        conn = _StubConn(T_2344, _initial_chain(T_2344), card_ready=False)
        self._patch_worker_boundaries(conn)

        report = worker._seal(conn, tenant_id=T_2344, sign=self.sign_a_pinned)
        self.assertEqual(report["anchored"], 1)
        self.assertEqual(report["tenant_anchored"], 1)
        self.assertEqual(len(self._tenant_checkpoints(conn)), 1)

        # Idle follow-up call still sees the verified head via sign.pin.
        report2 = worker._seal(conn, tenant_id=T_2344, sign=self.sign_a_pinned)
        self.assertNotIn("tenant_anchored", report2)
        self.assertEqual(len(self._tenant_checkpoints(conn)), 1)


if __name__ == "__main__":
    unittest.main()
