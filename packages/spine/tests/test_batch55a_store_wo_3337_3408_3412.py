"""Batch 55A-Store + #3337 — Offline Fail-First Unit Witnesses.

Covers all 5 issues without requiring a live PostgreSQL instance:
  1. [P1] #3408 (`packages/spine/store/fold.py`):
     `redirect.handoff_progress` (`0127` SQL human `owner_claimed`) seated in
     `HUMAN_ACT_LITERALS` so omitted, empty, whitespace, ZWSP, and invisible
     human actors quarantine instead of sealing into INSERT-only `spine.events`,
     while explicit `human` and explicit `system_job` declarations (Founder
     Ruling P-5) still fold faithfully.
  2. [P1] #3409 (`packages/spine/store/fold.py`):
     `fold_staging()` validates `spine.chain_state` `(head_seq, head_hash)`
     against `spine.events` BEFORE folding any staging row: refuses negative
     `head_seq`, `(head_seq == 0) != (head_hash is None)`, malformed hash length,
     missing `spine.events` row at `seq = head_seq`, `row_hash != head_hash`,
     and any pre-existing `spine.events` row with `seq > head_seq`.
  3. [P1] #3412 (`packages/spine/store/anchor.py`):
     `_validate_ca_pem` strictly rejects `bytes`/`bytearray` subclasses
     (`EvilCAPem(bytes)` overriding `__bytes__`/`__len__`/`.replace()`);
     `_validate_ca_file` resolves `os.fspath()` at most once inside
     `try/except TypeError`, rejects `bytes` and `str` subclasses, and
     `verify_reply()` returns `False` instead of crashing with `TypeError`.
  4. [P2] #3411 (`packages/spine/store/envelope.py` & `packages/spine/store/fold.py`):
     `content_commitment()` rejects `EvilStr.encode()` / `EvilSalt.__add__()`
     subclasses and lone UTF-16 surrogates; `fold._canonical()` rejects
     `NaN`/`Infinity`, NUL `\\x00`, lone UTF-16 surrogates, non-exact subclasses,
     and reference cycles, matching both export verifiers byte-for-byte.
  5. [P2] #3337 (`packages/spine/workorder/contract.py` & `stub.py`):
     `CONFLICT_MATRIX` is deeply immutable (`MappingProxyType`);
     `idempotency_key()` prevents colon-delimiter collisions and validates
     exact non-negative `int` `generation`; `StubbedVendor.create()` refuses
     `str`-subclass `contract_version` bypasses and `CreateRequest` subclasses.

Fictional data only (`@example.edu`, `555-01xx`).
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
import hashlib
import json
import os
import pathlib
import shutil
import sys
import tempfile
from types import MappingProxyType
import unittest
import uuid

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.proof import verify as proof_verify  # noqa: E402
from packages.spine.store import anchor, envelope, fold  # noqa: E402
from packages.spine.tests.local_tsa import _generate_local_tsa  # noqa: E402
from packages.spine.workorder import contract as wo_contract  # noqa: E402
from packages.spine.workorder.stub import StubbedVendor  # noqa: E402
from verifier import verify_libration_export as cli_verify  # noqa: E402

T1 = "00000000-0000-4000-8000-000000055a01"
CARD_1 = "00000000-0000-4000-8000-000000055c01"
BASE_TS = datetime(2026, 12, 16, 7, 0, 0, tzinfo=timezone.utc)


def _norm(sql: str) -> str:
    return " ".join(sql.split())


class _FakeTx:
    def __init__(self, conn: "_FakeFoldConn"):
        self._conn = conn
        self._snap = None

    def __enter__(self):
        self._snap = (
            dict(self._conn.chain_state),
            [dict(e) for e in self._conn.events],
            [dict(s) for s in self._conn.staging],
            [dict(q) for q in self._conn.quarantine],
        )
        return self

    def __exit__(self, exc_type, exc, tb):
        if exc_type is not None:
            cs, ev, st, qa = self._snap
            self._conn.chain_state = cs
            self._conn.events = ev
            self._conn.staging = st
            self._conn.quarantine = qa
        return False


class _FakeFoldCursor:
    def __init__(self, conn: "_FakeFoldConn"):
        self._conn = conn
        self._rows: list[tuple] = []
        self.rowcount = 0

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def fetchone(self):
        return self._rows.pop(0) if self._rows else None

    def fetchall(self):
        out = list(self._rows)
        self._rows = []
        return out

    def execute(self, sql: str, params=()):
        params = tuple(params)
        norm = _norm(sql)
        low = norm.lower()
        self._conn.executed.append((norm, params))
        self.rowcount = 0

        if "spine.current_tenant()" in low or "current_setting('app.tenant_id'" in low:
            self._rows = [(self._conn.session_tenant,)]
            return

        if low.startswith("insert into spine.chain_state"):
            (tid,) = params
            self._conn.chain_state.setdefault(tid, (0, None))
            self._rows = []
            return

        if low.startswith("select head_seq, head_hash from spine.chain_state"):
            (tid,) = params
            self._rows = [self._conn.chain_state[tid]]
            return

        if low.startswith("select recorded_at, row_hash from spine.events"):
            tid, seq = params
            matched = [
                (e["recorded_at"], e["row_hash"])
                for e in self._conn.events
                if e["tenant_id"] == tid and e["seq"] == seq
            ]
            self._rows = matched[:1]
            return

        if low.startswith("select recorded_at from spine.events"):
            tid, seq = params
            matched = [
                (e["recorded_at"],)
                for e in self._conn.events
                if e["tenant_id"] == tid and e["seq"] == seq
            ]
            self._rows = matched[:1]
            return

        if low.startswith("select seq from spine.events") and "seq > %s" in low:
            tid, head_seq = params
            ahead = sorted(
                e["seq"]
                for e in self._conn.events
                if e["tenant_id"] == tid and e["seq"] > head_seq
            )
            self._rows = [(ahead[0],)] if ahead else []
            return

        if low.startswith("select staging_id, card_id, literal, payload"):
            (tid,) = params
            rows = [
                s
                for s in self._conn.staging
                if s["tenant_id"] == tid
                and not s["folded"]
                and s["created_at"] <= self._conn.txn_now
            ]
            rows.sort(key=lambda s: (s["created_at"], s["staging_seq"]))
            self._rows = [
                (
                    s["staging_id"],
                    s["card_id"],
                    s["literal"],
                    s["payload"],
                    s["created_at"],
                )
                for s in rows
            ]
            return

        if low.startswith("insert into spine.events"):
            (
                event_id,
                tid,
                seq,
                card_id,
                literal,
                actor_type,
                actor_ref,
                payload_json,
                canonical,
                prev_hash,
                row_hash,
                prev_rec,
                staged_created_at,
            ) = params
            clk = self._conn.txn_now
            candidates = [clk, staged_created_at]
            if prev_rec is not None:
                candidates.append(prev_rec)
            rec = max(candidates)
            self._conn.events.append(
                {
                    "event_id": event_id or str(uuid.uuid4()),
                    "tenant_id": tid,
                    "seq": seq,
                    "card_id": card_id,
                    "literal": literal,
                    "actor_type": actor_type,
                    "actor_ref": actor_ref,
                    "payload_json": payload_json,
                    "canonical_bytes": canonical,
                    "prev_hash": prev_hash,
                    "row_hash": row_hash,
                    "recorded_at": rec,
                }
            )
            self._rows = [(rec,)]
            self.rowcount = 1
            return

        if low.startswith("insert into spine.staging_quarantine"):
            tid, staging_row_json, reason = params
            self._conn.quarantine.append(
                {
                    "tenant_id": tid,
                    "staging_row": json.loads(staging_row_json),
                    "reason": reason,
                }
            )
            self._rows = []
            self.rowcount = 1
            return

        if low.startswith("update spine.event_staging set folded = true"):
            tid, sid = params
            for s in self._conn.staging:
                if s["tenant_id"] == tid and s["staging_id"] == sid:
                    s["folded"] = True
                    self.rowcount = 1
            self._rows = []
            return

        if low.startswith("update spine.chain_state set head_seq = %s"):
            head_seq, head_hash, tid = params
            self._conn.chain_state[tid] = (head_seq, head_hash)
            self._rows = []
            self.rowcount = 1
            return

        raise AssertionError(f"Unexpected SQL in _FakeFoldCursor: {norm}")


class _FakeFoldConn:
    def __init__(
        self,
        *,
        tenant_id: str = T1,
        head_seq: int = 0,
        head_hash: bytes | None = None,
        txn_now: datetime = BASE_TS,
    ):
        self.session_tenant = tenant_id
        self.txn_now = txn_now
        self.chain_state: dict[str, tuple[int, bytes | None]] = {
            tenant_id: (head_seq, head_hash)
        }
        self.events: list[dict] = []
        self.staging: list[dict] = []
        self.quarantine: list[dict] = []
        self.executed: list[tuple[str, tuple]] = []

    def transaction(self):
        return _FakeTx(self)

    def cursor(self):
        return _FakeFoldCursor(self)


def _stage_row(
    conn: _FakeFoldConn,
    literal: str,
    payload: dict,
    *,
    card_id: str | None = CARD_1,
    staging_seq: int = 1,
) -> None:
    conn.staging.append(
        {
            "staging_id": str(uuid.uuid4()),
            "tenant_id": conn.session_tenant,
            "card_id": card_id,
            "literal": literal,
            "payload": payload,
            "created_at": BASE_TS - timedelta(seconds=5),
            "staging_seq": staging_seq,
            "folded": False,
        }
    )


def _valid_packet(**overrides) -> wo_contract.RedactedPacketView:
    base = dict(
        card_id=CARD_1,
        locations=("asset-opener-aspen-w",),
        priority="normal",
        received_at="2026-12-16T07:00:00Z",
        report_count=1,
        graph_release="meridian-ridge/v1",
        elevated=False,
        unresolved_count=0,
    )
    base.update(overrides)
    return wo_contract.RedactedPacketView(**base)


# ── #3408 [P1]: redirect.handoff_progress in HUMAN_ACT_LITERALS ──────────────


class Fold3408HandoffProgressActorTest(unittest.TestCase):
    def test_3408_redirect_handoff_progress_is_in_human_act_literals(self):
        self.assertIn("redirect.handoff_progress", fold.HUMAN_ACT_LITERALS)

    def test_3408_omitted_blank_zwsp_and_invisible_actors_quarantine(self):
        bad_payloads = [
            ("omitted", {"operation": "owner_claimed"}),
            ("empty_ref", {"operation": "owner_claimed", "_actor": {"type": "human", "ref": ""}}),
            ("spaces_ref", {"operation": "owner_claimed", "_actor": {"type": "human", "ref": "   "}}),
            ("zwsp_ref", {"operation": "owner_claimed", "_actor": {"type": "human", "ref": "\u200b"}}),
            ("zwj_bom_ref", {"operation": "owner_claimed", "_actor": {"type": "human", "ref": "\u200d\ufeff"}}),
            ("none_ref", {"operation": "owner_claimed", "_actor": {"type": "human", "ref": None}}),
        ]
        conn = _FakeFoldConn()
        for idx, (_label, payload) in enumerate(bad_payloads, start=1):
            _stage_row(conn, "redirect.handoff_progress", payload, staging_seq=idx)

        out = fold.fold_staging(conn, tenant_id=T1)
        self.assertEqual(out, {"sealed": 0, "quarantined": len(bad_payloads)})
        self.assertEqual(conn.events, [])
        self.assertEqual(len(conn.quarantine), len(bad_payloads))
        for q in conn.quarantine:
            self.assertEqual(
                q["reason"],
                "human-act literal without its human: redirect.handoff_progress",
            )

    def test_3408_explicit_human_and_explicit_machine_actors_fold_faithfully(self):
        conn = _FakeFoldConn()
        _stage_row(
            conn,
            "redirect.handoff_progress",
            {
                "operation": "discovered",
                "_actor": {"type": "system_job", "ref": "emergency_handoff_worker"},
            },
            staging_seq=1,
        )
        _stage_row(
            conn,
            "redirect.handoff_progress",
            {
                "operation": "owner_claimed",
                "_actor": {"type": "human", "ref": "dean-rivera"},
            },
            staging_seq=2,
        )

        out = fold.fold_staging(conn, tenant_id=T1)
        self.assertEqual(out, {"sealed": 2, "quarantined": 0})
        self.assertEqual(
            [(e["literal"], e["actor_type"], e["actor_ref"]) for e in conn.events],
            [
                ("redirect.handoff_progress", "system_job", "emergency_handoff_worker"),
                ("redirect.handoff_progress", "human", "dean-rivera"),
            ],
        )

    def test_3408_p1_2_invisible_fillers_and_non_str_actor_refs_quarantine(self):
        filler_cases = [
            ("cgj_034f", "\u034f"),
            ("hangul_115f", "\u115f"),
            ("hangul_1160", "\u1160"),
            ("khmer_17b4", "\u17b4"),
            ("khmer_17b5", "\u17b5"),
            ("braille_2800", "\u2800"),
            ("hangul_3164", "\u3164"),
            ("halfwidth_ffa0", "\uffa0"),
            ("hieroglyph_13441", "\U00013441"),
            ("hieroglyph_13442", "\U00013442"),
            ("khitan_16fe4", "\U00016fe4"),
            ("duployan_1bc9d", "\U0001bc9d"),
            ("musical_1d159", "\U0001d159"),
            ("split_filler_mix", " \u200b\u2800\u3164\U00013441 "),
        ]
        conn = _FakeFoldConn()
        seq = 1
        for _label, filler in filler_cases:
            _stage_row(
                conn,
                "redirect.handoff_progress",
                {"operation": "owner_claimed", "_actor": {"type": "human", "ref": filler}},
                staging_seq=seq,
            )
            seq += 1
        # Non-str human ref (int, list, bool) must also quarantine as missing human.
        for bad_ref in (123, ["dean-rivera"], True):
            _stage_row(
                conn,
                "redirect.handoff_progress",
                {"operation": "owner_claimed", "_actor": {"type": "human", "ref": bad_ref}},
                staging_seq=seq,
            )
            seq += 1

        out = fold.fold_staging(conn, tenant_id=T1)
        self.assertEqual(out, {"sealed": 0, "quarantined": len(filler_cases) + 3})
        self.assertEqual(conn.events, [])
        for q in conn.quarantine:
            self.assertEqual(
                q["reason"],
                "human-act literal without its human: redirect.handoff_progress",
            )

        # Non-dict _actor and non-str actor type/ref on machine literals must
        # quarantine cleanly via _Refused (never raising AttributeError or sealing).
        conn2 = _FakeFoldConn()
        bad_machine_actors = [
            ["not-a-dict"],
            {"type": 123, "ref": "worker.test"},
            {"type": "system_job", "ref": 456},
            {"type": "system_job", "ref": None},
        ]
        for idx, bad_actor in enumerate(bad_machine_actors, start=1):
            _stage_row(
                conn2,
                "report.stale_escalated",
                {"_actor": bad_actor},
                staging_seq=idx,
            )
        out2 = fold.fold_staging(conn2, tenant_id=T1)
        self.assertEqual(out2, {"sealed": 0, "quarantined": len(bad_machine_actors)})
        self.assertEqual(conn2.events, [])
        for q in conn2.quarantine:
            self.assertEqual(
                q["reason"],
                "_actor is not {type, ref}: report.stale_escalated",
            )


# ── #3409 [P1]: fold_staging() validates chain_state against spine.events ────


class Fold3409ChainStateIntegrityTest(unittest.TestCase):
    def _stage_benign(self, conn: _FakeFoldConn) -> None:
        _stage_row(
            conn,
            "report.stale_escalated",
            {"_actor": {"type": "system_job", "ref": "worker.test"}},
            staging_seq=1,
        )

    def test_3409_negative_head_seq_fails_closed(self):
        for bad_seq, bad_hash in ((-1, None), (-2, None), (-1, b"\xaa" * 32)):
            with self.subTest(head_seq=bad_seq, has_hash=bad_hash is not None):
                conn = _FakeFoldConn(head_seq=bad_seq, head_hash=bad_hash)
                self._stage_benign(conn)
                with self.assertRaises(ValueError):
                    fold.fold_staging(conn, tenant_id=T1)
                self.assertEqual(conn.events, [])
                self.assertEqual(conn.quarantine, [])
                self.assertFalse(conn.staging[0]["folded"])

    def test_3409_head_seq_zero_with_non_null_head_hash_fails_closed(self):
        conn = _FakeFoldConn(head_seq=0, head_hash=b"\xab" * 32)
        self._stage_benign(conn)
        with self.assertRaises(ValueError):
            fold.fold_staging(conn, tenant_id=T1)
        self.assertEqual(conn.events, [])
        self.assertEqual(conn.quarantine, [])
        self.assertFalse(conn.staging[0]["folded"])

    def test_3409_positive_head_seq_with_null_head_hash_fails_closed(self):
        conn = _FakeFoldConn(head_seq=5, head_hash=None)
        conn.events.append(
            {
                "event_id": str(uuid.uuid4()),
                "tenant_id": T1,
                "seq": 5,
                "row_hash": b"\x55" * 32,
                "recorded_at": BASE_TS - timedelta(minutes=1),
            }
        )
        self._stage_benign(conn)
        with self.assertRaises(ValueError):
            fold.fold_staging(conn, tenant_id=T1)
        self.assertEqual(len(conn.events), 1)
        self.assertEqual(conn.quarantine, [])

    def test_3409_positive_head_seq_missing_event_row_fails_closed(self):
        conn = _FakeFoldConn(head_seq=3, head_hash=b"\x33" * 32)
        self._stage_benign(conn)
        with self.assertRaises(ValueError):
            fold.fold_staging(conn, tenant_id=T1)
        self.assertEqual(conn.events, [])
        self.assertEqual(conn.quarantine, [])

    def test_3409_positive_head_seq_mismatched_row_hash_fails_closed(self):
        conn = _FakeFoldConn(head_seq=2, head_hash=b"\xaa" * 32)
        conn.events.append(
            {
                "event_id": str(uuid.uuid4()),
                "tenant_id": T1,
                "seq": 2,
                "row_hash": b"\xbb" * 32,
                "recorded_at": BASE_TS - timedelta(minutes=1),
            }
        )
        self._stage_benign(conn)
        with self.assertRaises(ValueError):
            fold.fold_staging(conn, tenant_id=T1)
        self.assertEqual(len(conn.events), 1)
        self.assertEqual(conn.quarantine, [])

    def test_3409_wrong_length_head_hash_fails_closed(self):
        conn = _FakeFoldConn(head_seq=1, head_hash=b"\x11" * 16)
        conn.events.append(
            {
                "event_id": str(uuid.uuid4()),
                "tenant_id": T1,
                "seq": 1,
                "row_hash": b"\x11" * 16,
                "recorded_at": BASE_TS - timedelta(minutes=1),
            }
        )
        self._stage_benign(conn)
        with self.assertRaises(ValueError):
            fold.fold_staging(conn, tenant_id=T1)
        self.assertEqual(len(conn.events), 1)

    def test_3409_events_ahead_of_head_seq_fail_closed(self):
        # Case A: head_seq=0, head_hash=None, but seq=1 already exists.
        conn0 = _FakeFoldConn(head_seq=0, head_hash=None)
        conn0.events.append(
            {
                "event_id": str(uuid.uuid4()),
                "tenant_id": T1,
                "seq": 1,
                "row_hash": b"\x11" * 32,
                "recorded_at": BASE_TS - timedelta(minutes=2),
            }
        )
        self._stage_benign(conn0)
        with self.assertRaises(ValueError):
            fold.fold_staging(conn0, tenant_id=T1)
        self.assertEqual(len(conn0.events), 1)

        # Case B: head_seq=1 matches seq=1, but seq=2 already exists.
        conn1 = _FakeFoldConn(head_seq=1, head_hash=b"\x11" * 32)
        conn1.events.extend(
            [
                {
                    "event_id": str(uuid.uuid4()),
                    "tenant_id": T1,
                    "seq": 1,
                    "row_hash": b"\x11" * 32,
                    "recorded_at": BASE_TS - timedelta(minutes=2),
                },
                {
                    "event_id": str(uuid.uuid4()),
                    "tenant_id": T1,
                    "seq": 2,
                    "row_hash": b"\x22" * 32,
                    "recorded_at": BASE_TS - timedelta(minutes=1),
                },
            ]
        )
        self._stage_benign(conn1)
        with self.assertRaises(ValueError):
            fold.fold_staging(conn1, tenant_id=T1)
        self.assertEqual(len(conn1.events), 2)

    def test_3409_consistent_chain_state_folds_cleanly(self):
        h1 = b"\x11" * 32
        conn = _FakeFoldConn(head_seq=1, head_hash=h1)
        conn.events.append(
            {
                "event_id": str(uuid.uuid4()),
                "tenant_id": T1,
                "seq": 1,
                "row_hash": h1,
                "recorded_at": BASE_TS - timedelta(minutes=1),
            }
        )
        self._stage_benign(conn)
        out = fold.fold_staging(conn, tenant_id=T1)
        self.assertEqual(out, {"sealed": 1, "quarantined": 0})
        self.assertEqual(len(conn.events), 2)
        self.assertEqual(conn.events[1]["seq"], 2)
        self.assertEqual(conn.events[1]["prev_hash"], h1)
        self.assertEqual(conn.chain_state[T1], (2, conn.events[1]["row_hash"]))

    def test_3409_p2_1_hostile_repr_head_seq_raises_value_error_without_calling_repr(self):
        class HostileReprInt(int):
            def __repr__(self):
                raise RuntimeError("hostile __repr__ invoked")

        conn = _FakeFoldConn(head_seq=HostileReprInt(1), head_hash=b"\x11" * 32)
        self._stage_benign(conn)
        with self.assertRaises(ValueError) as ctx:
            fold.fold_staging(conn, tenant_id=T1)
        self.assertIn("HostileReprInt", str(ctx.exception))
        self.assertEqual(conn.events, [])


# ── #3412 [P1]: store/anchor.py _validate_ca_pem & _validate_ca_file ─────────


class Anchor3412CaValidationTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.work_dir = tempfile.mkdtemp(prefix="libration-b55a-anchor-")
        cls.tsa_a = os.path.join(cls.work_dir, "tsa_a")
        cls.tsa_b = os.path.join(cls.work_dir, "tsa_b")
        os.makedirs(cls.tsa_a, exist_ok=True)
        os.makedirs(cls.tsa_b, exist_ok=True)
        _generate_local_tsa(cls.tsa_a, name="Fictional B55A TSA A")
        _generate_local_tsa(cls.tsa_b, name="Fictional B55A TSA B")
        cls.ca_a_path = os.path.join(cls.tsa_a, "ca.crt")
        cls.ca_b_path = os.path.join(cls.tsa_b, "ca.crt")
        cls.ca_a_pem = pathlib.Path(cls.ca_a_path).read_bytes()
        cls.ca_b_pem = pathlib.Path(cls.ca_b_path).read_bytes()
        signer_a = anchor.local_tsa_signer(cls.tsa_a)
        cls.query_a = anchor.make_query(hashlib.sha256(b"b55a-digest").digest())
        cls.reply_a = signer_a(cls.query_a)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.work_dir, ignore_errors=True)

    def test_3412_validate_ca_pem_rejects_bytes_and_bytearray_subclasses(self):
        ca_b = self.ca_b_pem

        class EvilCAPem(bytes):
            def __bytes__(self):
                return self

            def __len__(self):
                return 64

            def replace(self, old, new, count=-1):
                return ca_b

        oversized_evil = EvilCAPem(self.ca_a_pem + (b"\n" * (1200 * 1024)))
        with self.assertRaises(ValueError):
            anchor._validate_ca_pem(oversized_evil)

        swap_evil = EvilCAPem(self.ca_a_pem)
        with self.assertRaises(ValueError):
            anchor._validate_ca_pem(swap_evil)

        class EvilCABytearray(bytearray):
            def __bytes__(self):
                return ca_b

        with self.assertRaises(ValueError):
            anchor._validate_ca_pem(EvilCABytearray(self.ca_a_pem))

        # Exact bytes and exact bytearray remain accepted.
        self.assertEqual(anchor._validate_ca_pem(self.ca_a_pem), anchor._validate_ca_pem(bytearray(self.ca_a_pem)))

    def test_3412_validate_ca_file_single_fspath_rejects_bytes_str_subclass_and_no_typeerror(self):
        # 1. Stateful PathLike must invoke __fspath__ ONCE (zero TOCTOU).
        class FlippingPathLike:
            def __init__(self, first: str, second: str):
                self._paths = [first, second]
                self.calls = 0

            def __fspath__(self):
                idx = min(self.calls, len(self._paths) - 1)
                self.calls += 1
                return self._paths[idx]

        flipper = FlippingPathLike(self.ca_a_path, self.ca_b_path)
        loaded = anchor._validate_ca_file(flipper)
        self.assertEqual(flipper.calls, 1)
        self.assertEqual(loaded, anchor._validate_ca_pem(self.ca_a_pem))

        # 2. PathLike returning bytes must be rejected with ValueError.
        class BytesPathLike:
            def __init__(self, raw: bytes):
                self._raw = raw

            def __fspath__(self):
                return self._raw

        with self.assertRaises(ValueError):
            anchor._validate_ca_file(BytesPathLike(self.ca_a_path.encode("utf-8")))
        self.assertFalse(
            anchor.verify_reply(
                self.query_a,
                self.reply_a,
                BytesPathLike(self.ca_a_path.encode("utf-8")),
            )
        )

        # 3. PathLike returning a str subclass must be rejected with ValueError.
        class EvilStr(str):
            pass

        class StrSubPathLike:
            def __init__(self, val: str):
                self._val = val

            def __fspath__(self):
                return EvilStr(self._val)

        with self.assertRaises(ValueError):
            anchor._validate_ca_file(StrSubPathLike(self.ca_a_path))
        self.assertFalse(
            anchor.verify_reply(self.query_a, self.reply_a, StrSubPathLike(self.ca_a_path))
        )

        # 4. str subclass implementing __fspath__ must be rejected with ValueError.
        class EvilStrPath(str):
            def __fspath__(self):
                return str(self)

        with self.assertRaises(ValueError):
            anchor._validate_ca_file(EvilStrPath(self.ca_a_path))

        # 5. PathLike returning non-str/bytes (123) must raise ValueError (not TypeError),
        #    and verify_reply() must return False cleanly instead of crashing.
        class BadPathLike:
            def __fspath__(self):
                return 123

        with self.assertRaises(ValueError):
            anchor._validate_ca_file(BadPathLike())
        self.assertFalse(anchor.verify_reply(self.query_a, self.reply_a, BadPathLike()))

        # 6. Plain str and pathlib.Path continue to work cleanly.
        self.assertTrue(anchor.verify_reply(self.query_a, self.reply_a, self.ca_a_path))
        self.assertTrue(anchor.verify_reply(self.query_a, self.reply_a, pathlib.Path(self.ca_a_path)))


# ── #3411 [P2]: envelope.content_commitment & fold._canonical ────────────────


class EnvelopeAndFold3411CanonicalTest(unittest.TestCase):
    def test_3411_content_commitment_refuses_subclasses_and_lone_surrogates(self):
        salt = b"\x42" * 32

        class EvilContentStr(str):
            def encode(self, *args, **kwargs):
                return b"FORGED-CONTENT"

        class EvilSalt(bytes):
            def __add__(self, other):
                return b"FIXED-PREIMAGE"

        with self.assertRaises(ValueError):
            envelope.content_commitment(salt, EvilContentStr("real report text"))
        with self.assertRaises(ValueError):
            envelope.content_commitment(EvilSalt(salt), "real report text")
        with self.assertRaises(ValueError):
            envelope.content_commitment(bytearray(salt), "real report text")
        with self.assertRaises(ValueError):
            envelope.content_commitment(salt, "bad\ud800surrogate")
        with self.assertRaises(ValueError):
            envelope.content_commitment(salt, "\udfff")

        # Exact bytes (including b"") and valid UTF-8 exact str succeed.
        got = envelope.content_commitment(salt, "Fictional stairwell light out.")
        expected = hashlib.sha256(salt + b"Fictional stairwell light out.").hexdigest()
        self.assertEqual(got, {"alg": "sha256-salted-v1", "hex": expected})
        self.assertEqual(
            envelope.content_commitment(b"", "ok")["hex"],
            hashlib.sha256(b"ok").hexdigest(),
        )

    def test_3411_fold_canonical_refuses_nan_inf_nul_surrogates_subclasses_and_cycles(self):
        class EvilStr(str):
            pass

        class EvilDict(dict):
            pass

        class EvilList(list):
            pass

        class EvilTuple(tuple):
            pass

        class EvilInt(int):
            pass

        class EvilFloat(float):
            pass

        bad_envelopes = [
            ("nan", {"a": float("nan")}),
            ("pos_inf", {"a": float("inf")}),
            ("neg_inf", {"nested": [float("-inf")]}),
            ("nul_value", {"a": "hello\x00world"}),
            ("nul_key", {"k\x00": "v"}),
            ("nul_in_list", {"arr": ["ok", "bad\x00"]}),
            ("surrogate_value", {"a": "\ud800"}),
            ("surrogate_key", {"\udfff": "v"}),
            ("surrogate_nested", {"a": {"b": ["\ud83d"]}}),
            ("evil_str_val", {"a": EvilStr("x")}),
            ("evil_str_key", {EvilStr("a"): "x"}),
            ("evil_dict", EvilDict({"a": 1})),
            ("nested_evil_dict", {"a": EvilDict({"b": 1})}),
            ("evil_list", {"a": EvilList([1])}),
            ("evil_tuple", {"a": EvilTuple((1,))}),
            ("evil_int", {"a": EvilInt(1)}),
            ("evil_float", {"a": EvilFloat(1.5)}),
            ("non_str_key", {1: "a"}),
            ("non_dict_root", ["not", "a", "dict"]),
        ]
        for label, bad in bad_envelopes:
            with self.subTest(case=label):
                with self.assertRaises(ValueError):
                    fold._canonical(bad)

        # Reference cycle must raise ValueError cleanly (no RecursionError).
        cyclic: dict = {"a": []}
        cyclic["a"].append(cyclic)
        with self.assertRaises(ValueError):
            fold._canonical(cyclic)

        # [P1-3] Direct nesting cap: depth 98 passes, depth 99 fails closed.
        depth_98: dict = {}
        for _ in range(97):
            depth_98 = {"a": depth_98}
        self.assertIsInstance(fold._canonical(depth_98), bytes)

        depth_99: dict = {"a": depth_98}
        with self.assertRaises(ValueError) as ctx_direct:
            fold._canonical(depth_99)
        self.assertIn("maximum nesting depth", str(ctx_direct.exception))

        # [P1-3] Shared-reference DAG nesting cap: shared height-50 subtree
        # placed at depth 2 (total 51 <= 98) AND at depth 50 (total 99 > 98)
        # MUST fail closed via O(V+E) height memoization.
        shared: dict = {}
        for _ in range(49):
            shared = {"s": shared}
        deep_branch: dict = shared
        for _ in range(48):
            deep_branch = {"d": deep_branch}
        dag_env = {"a_shallow": shared, "b_deep": deep_branch}
        with self.assertRaises(ValueError) as ctx_dag:
            fold._canonical(dag_env)
        self.assertIn("maximum nesting depth", str(ctx_dag.exception))

        # Valid envelope matches both export verifiers byte-for-byte.
        valid = {
            "tenant_id": T1,
            "seq": 1,
            "card_id": CARD_1,
            "literal": "report.received",
            "actor": {"type": "human", "ref": "dean-rivera"},
            "payload": {"count": 2, "ratio": 0.5, "ok": True, "note": "caf\u00e9", "tags": ["a", None]},
        }
        folded_bytes = fold._canonical(valid)
        self.assertEqual(folded_bytes, proof_verify._canonical(valid))
        self.assertEqual(folded_bytes, cli_verify.canonical(valid))

    def test_3411_fold_staging_quarantines_unverifiable_canonical_payloads(self):
        for label, payload in (
            ("nan", {"bad": float("nan"), "_actor": {"type": "system_job", "ref": "worker.test"}}),
            ("nul", {"bad": "x\x00y", "_actor": {"type": "system_job", "ref": "worker.test"}}),
            ("surrogate", {"bad": "\ud800", "_actor": {"type": "system_job", "ref": "worker.test"}}),
        ):
            with self.subTest(case=label):
                conn = _FakeFoldConn()
                _stage_row(conn, "report.stale_escalated", payload, staging_seq=1)
                out = fold.fold_staging(conn, tenant_id=T1)
                self.assertEqual(out, {"sealed": 0, "quarantined": 1})
                self.assertEqual(conn.events, [])
                self.assertEqual(len(conn.quarantine), 1)
                self.assertIn("ValueError", conn.quarantine[0]["reason"])


# ── #3337 [P2]: workorder/contract.py & workorder/stub.py ────────────────────


class WorkOrder3337ContractAndStubTest(unittest.TestCase):
    def test_3337_conflict_matrix_is_deeply_immutable(self):
        self.assertIsInstance(wo_contract.CONFLICT_MATRIX, MappingProxyType)
        self.assertEqual(
            wo_contract.CONFLICT_MATRIX,
            {
                "status": "theirs",
                "assignee": "theirs",
                "close": "theirs",
                "cancel": "theirs",
                "impact": "card",
                "notification": "card",
                "verification": "card",
            },
        )
        with self.assertRaises(TypeError):
            wo_contract.CONFLICT_MATRIX["impact"] = "theirs"  # type: ignore[index]
        with self.assertRaises(TypeError):
            del wo_contract.CONFLICT_MATRIX["status"]  # type: ignore[attr-defined]
        with self.assertRaises(AttributeError):
            wo_contract.CONFLICT_MATRIX.clear()  # type: ignore[attr-defined]

    def test_3337_idempotency_key_refuses_delimiter_collisions_and_bad_generation(self):
        class EvilStr(str):
            pass

        class EvilInt(int):
            pass

        # Delimiter collisions & malformed IDs MUST fail closed.
        for bad_tenant, bad_card in (
            ("tenant:a", "card"),
            ("tenant", "a:card"),
            (f"urn:uuid:{T1}", CARD_1),
            ("", CARD_1),
            (T1, ""),
            ("tenant with space", CARD_1),
            (T1, "card\nnewline"),
            (T1, "card\x00nul"),
            (EvilStr(T1), CARD_1),
            (T1, EvilStr(CARD_1)),
        ):
            with self.subTest(tenant=bad_tenant, card=bad_card):
                with self.assertRaises(ValueError):
                    wo_contract.idempotency_key(bad_tenant, bad_card, 0)

        # Invalid generation values MUST fail closed.
        for bad_gen in (-1, -99, True, False, EvilInt(0), 0.0, "0", "0\ninjected", None):
            with self.subTest(generation=bad_gen):
                with self.assertRaises(ValueError):
                    wo_contract.idempotency_key(T1, CARD_1, bad_gen)  # type: ignore[arg-type]

        # Valid inputs produce deterministic collision-free keys.
        self.assertEqual(
            wo_contract.idempotency_key(T1, CARD_1, 0),
            f"{T1}:{CARD_1}:{wo_contract.CONTRACT_VERSION}:g0",
        )
        self.assertEqual(
            wo_contract.idempotency_key("other-tenant", "other-card", 3),
            f"other-tenant:other-card:{wo_contract.CONTRACT_VERSION}:g3",
        )

    def test_3337_stubbed_vendor_refuses_str_subclass_contract_version_and_request_subclasses(self):
        pkt = _valid_packet()
        stub = StubbedVendor()

        class EvilContractVersion(str):
            def __ne__(self, other):
                return False

            def __eq__(self, other):
                return True

        evil_req = wo_contract.CreateRequest(
            idempotency_key=wo_contract.idempotency_key(T1, CARD_1, 0),
            packet=pkt,
            contract_version=EvilContractVersion("contract/v99"),
        )
        with self.assertRaises(ValueError):
            stub.create(evil_req)
        self.assertEqual(stub.would_have_crossed, [])

        class EvilCreateRequest(wo_contract.CreateRequest):
            pass

        sub_req = EvilCreateRequest(
            idempotency_key=wo_contract.idempotency_key(T1, CARD_1, 0),
            packet=pkt,
            contract_version=wo_contract.CONTRACT_VERSION,
        )
        with self.assertRaises(ValueError):
            stub.create(sub_req)
        self.assertEqual(stub.would_have_crossed, [])

        class EvilKeyStr(str):
            pass

        bad_key_req = wo_contract.CreateRequest(
            idempotency_key=EvilKeyStr("k-evil"),
            packet=pkt,
            contract_version=wo_contract.CONTRACT_VERSION,
        )
        with self.assertRaises(ValueError):
            stub.create(bad_key_req)
        self.assertEqual(stub.would_have_crossed, [])

        # Lawful CreateRequest still returns Refused(wire_stubbed) and records it.
        good_req = wo_contract.CreateRequest(
            idempotency_key=wo_contract.idempotency_key(T1, CARD_1, 0),
            packet=pkt,
        )
        res = stub.create(good_req)
        self.assertEqual(res.cause, "wire_stubbed")
        self.assertEqual(stub.would_have_crossed, [good_req])

    def test_3337_p2_1_stubbed_vendor_hostile_repr_contract_version_raises_value_error(self):
        class HostileReprVersion(str):
            def __repr__(self):
                raise RuntimeError("hostile contract_version __repr__ invoked")

        pkt = _valid_packet()
        stub = StubbedVendor()
        req = wo_contract.CreateRequest(
            idempotency_key=wo_contract.idempotency_key(T1, CARD_1, 0),
            packet=pkt,
            contract_version=HostileReprVersion(wo_contract.CONTRACT_VERSION),
        )
        with self.assertRaises(ValueError) as ctx:
            stub.create(req)
        self.assertIn("HostileReprVersion", str(ctx.exception))
        self.assertEqual(stub.would_have_crossed, [])


if __name__ == "__main__":
    unittest.main()
