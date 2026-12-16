"""Batch 53O — Offline Unit Witnesses for `[P1] #3196`, `[P1] #3197`, `[P1] #3198`.

Kill table — failure modes refused by this witness:
  1. [P1] #3196 (`packages/spine/store/fold.py::fold_staging`):
     - Fails to read prior head event's `recorded_at` under `chain_state FOR UPDATE`
       when `head_seq > 0`, or leaves `recorded_at` to txn-start `DEFAULT now()`.
     - Allows `recorded_at` to move backwards across folds (post-lock wait or clock
       step-back) or fall below `staged.created_at`.
     - Advances `prev_recorded_at` when a row is refused/quarantined inside its
       savepoint.
     - Regresses `#482`'s `AND created_at <= now()` gate or `SELECT head_seq,
       head_hash FROM spine.chain_state` lock query prefix.
  2. [P1] #3197 (`packages/spine/store/envelope.py::ensure_envelope`, `shred_envelope`):
     - `ensure_envelope()` omits explicit `created_at = clock_timestamp()` after
       `_lock_slice()`, allowing stale outer-transaction `now()` to backdate birth.
     - `shred_envelope()` stamps `shredded_at = now()`, allowing `shredded_at <
       created_at` after `_lock_slice()`/`FOR UPDATE` waits or clock step-backs,
       and overwriting historical `shredded_at` on re-shred or partial catch-up.
  3. [P1] #3198 (`packages/spine/store/envelope.py::shred_envelope`):
     - Omits `_legal_hold_lock_key(tenant_id)` (or drifts from `retention.py`'s
       exact key or canonical lock order `legal_hold_lock SHARED -> _lock_slice
       EXCL -> dek_registry FOR UPDATE -> retention_clocks FOR SHARE`).
     - Introduces a circular import with `packages.spine.retention` or leaks a
       public function outside Ruling 48's `{"ensure_envelope",
       "content_commitment", "shred_envelope"}`.
     - Allows direct `shred_envelope()` to spoliate content covered by an active
       `spine.legal_holds` row across any of the 4 scopes (`tenant`, `card`,
       `report`, `person`) or any malformed active hold (fail-closed), or covered
       by a paused `spine.retention_clocks` row / open `spine.retention_pauses`
       row for any report in the slice.

Fictional data only (`@example.edu`).
"""
from __future__ import annotations

import ast
from datetime import datetime, timedelta, timezone
import inspect
import json
import pathlib
import sys
import unittest
import uuid

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine import retention  # noqa: E402
from packages.spine.store import envelope, fold  # noqa: E402

T1 = "00000000-0000-4000-8000-000000000001"
T2 = "00000000-0000-4000-8000-000000000002"
BASE_TS = datetime(2026, 12, 15, 18, 0, 0, tzinfo=timezone.utc)
PERSON_A = "member-b53o-a@example.edu"
PERSON_B = "member-b53o-b@example.edu"


def _norm(sql: str) -> str:
    return " ".join(sql.split())


# ── Offline fake DB for fold_staging (#3196) ────────────────────────────────


class _FoldSavepoint:
    def __init__(self, conn: _FakeFoldConn):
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
        if exc_type is not None and self._snap is not None:
            (
                self._conn.chain_state,
                self._conn.events,
                self._conn.staging,
                self._conn.quarantine,
            ) = self._snap
        return False


class _FakeFoldConn:
    """In-memory PostgreSQL double modeling txn `now()` vs `clock_timestamp()`."""

    def __init__(
        self,
        *,
        txn_now: datetime,
        clock_times: list[datetime],
        head_seq: int = 0,
        head_hash: bytes | None = None,
    ):
        self.txn_now = txn_now
        self.clock_times = list(clock_times)
        self.chain_state: dict[str, tuple[int, bytes | None]] = {}
        if head_seq > 0:
            self.chain_state[T1] = (head_seq, head_hash or (b"\xaa" * 32))
        self.events: list[dict] = []
        self.staging: list[dict] = []
        self.quarantine: list[dict] = []
        self.executed: list[tuple[str, tuple]] = []

    def next_clock(self) -> datetime:
        if len(self.clock_times) > 1:
            return self.clock_times.pop(0)
        return self.clock_times[0]

    def transaction(self):
        return _FoldSavepoint(self)

    def cursor(self):
        return _FakeFoldCursor(self)


class _FakeFoldCursor:
    def __init__(self, conn: _FakeFoldConn):
        self._conn = conn
        self._rows: list[tuple] = []
        self.rowcount = 0

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def execute(self, sql: str, params=()):
        params = tuple(params)
        norm = _norm(sql)
        low = norm.lower()
        self._conn.executed.append((norm, params))
        self.rowcount = 0

        if "spine.current_tenant()" in low or "current_setting('app.tenant_id'" in low:
            self._rows = [(T1,)]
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
                (e["recorded_at"], e.get("row_hash"))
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
            has_created_at = "payload, created_at from spine.event_staging" in low
            due_gated = "created_at <= now()" in low
            rows = [
                s
                for s in self._conn.staging
                if s["tenant_id"] == tid
                and not s["folded"]
                and (not due_gated or s["created_at"] <= self._conn.txn_now)
            ]
            rows.sort(key=lambda s: (s["created_at"], s["staging_seq"]))
            if has_created_at:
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
            else:
                self._rows = [
                    (s["staging_id"], s["card_id"], s["literal"], s["payload"])
                    for s in rows
                ]
            return

        if low.startswith("insert into spine.events"):
            if "recorded_at" in low:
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
                clk = self._conn.next_clock()
                candidates = [clk]
                if prev_rec is not None:
                    candidates.append(prev_rec)
                if staged_created_at is not None:
                    candidates.append(staged_created_at)
                recorded_at = max(candidates)
            else:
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
                ) = params
                # Pre-fix DEFAULT now() stamps frozen transaction start time.
                recorded_at = self._conn.txn_now
            self._conn.events.append(
                {
                    "event_id": event_id or str(uuid.uuid4()),
                    "tenant_id": tid,
                    "seq": seq,
                    "card_id": card_id,
                    "literal": literal,
                    "actor_type": actor_type,
                    "actor_ref": actor_ref,
                    "payload": json.loads(payload_json),
                    "canonical_bytes": canonical,
                    "prev_hash": prev_hash,
                    "row_hash": row_hash,
                    "recorded_at": recorded_at,
                }
            )
            self._rows = [(recorded_at,)] if "returning recorded_at" in low else []
            return

        if low.startswith("update spine.event_staging set folded = true"):
            tid, sid = params
            for s in self._conn.staging:
                if s["tenant_id"] == tid and s["staging_id"] == sid:
                    s["folded"] = True
            self._rows = []
            return

        if low.startswith("insert into spine.staging_quarantine"):
            tid, row_json, reason = params
            self._conn.quarantine.append(
                {"tenant_id": tid, "staging_row": json.loads(row_json), "reason": reason}
            )
            self._rows = []
            return

        if low.startswith("update spine.chain_state set head_seq = %s"):
            head_seq, head_hash, tid = params
            self._conn.chain_state[tid] = (head_seq, head_hash)
            self._rows = []
            return

        raise AssertionError(f"unexpected SQL in fake fold cursor: {norm}")

    def fetchone(self):
        return self._rows[0] if self._rows else None

    def fetchall(self):
        return list(self._rows)


# ── Offline fake DB for envelope (#3197 + #3198) ────────────────────────────


class _EnvSavepoint:
    def __init__(self, conn: _FakeEnvConn):
        self._conn = conn
        self._snap = None

    def __enter__(self):
        self._snap = (
            [dict(d) for d in self._conn.deks],
            [dict(r) for r in self._conn.reports],
            [dict(p) for p in self._conn.ai_prose],
        )
        return self

    def __exit__(self, exc_type, exc, tb):
        if exc_type is not None and self._snap is not None:
            self._conn.deks, self._conn.reports, self._conn.ai_prose = self._snap
        return False


class _FakeEnvConn:
    """In-memory PostgreSQL double modeling `now()` vs `clock_timestamp()`,
    advisory locks, legal holds, retention clocks, and pauses."""

    def __init__(
        self,
        *,
        session_tenant: str = T1,
        txn_now: datetime = BASE_TS,
        clock_now: datetime | None = None,
    ):
        self.session_tenant = session_tenant
        self.txn_now = txn_now
        self.clock_now = clock_now or txn_now
        self.deks: list[dict] = []
        self.reports: list[dict] = []
        self.ai_prose: list[dict] = []
        self.legal_holds: list[dict] = []
        self.retention_clocks: list[dict] = []
        self.retention_pauses: list[dict] = []
        self.executed: list[tuple[str, tuple]] = []

    def transaction(self):
        return _EnvSavepoint(self)

    def cursor(self):
        return _FakeEnvCursor(self)


class _FakeEnvCursor:
    def __init__(self, conn: _FakeEnvConn):
        self._conn = conn
        self._rows: list[tuple] = []
        self.rowcount = 0

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def _matches_person(self, ref: str | None, target: str, sentinel: str) -> bool:
        if ref is not None and ref == target:
            return True
        if sentinel == "anonymous" and (ref is None or ref == ""):
            return True
        return False

    def execute(self, sql: str, params=()):
        params = tuple(params)
        norm = _norm(sql)
        low = norm.lower()
        self._conn.executed.append((norm, params))
        self.rowcount = 0

        if "spine.current_tenant()" in low or "current_setting('app.tenant_id'" in low:
            self._rows = [(self._conn.session_tenant,)]
            return

        if "pg_advisory_xact_lock_shared(" in low or "pg_advisory_xact_lock(" in low:
            self._rows = [(None,)]
            return

        if low.startswith("select dek_id, wrapped_dek, shredded_at from spine.dek_registry"):
            tid, pref, sentinel, cls, cid = params
            matched = [
                d
                for d in self._conn.deks
                if d["tenant_id"] == tid
                and d["data_class"] == cls
                and d["card_id"] == cid
                and (
                    d["person_ref"] == pref
                    or (sentinel == "anonymous" and d["person_ref"] == "")
                )
            ]
            matched.sort(
                key=lambda d: (
                    0 if d["shredded_at"] is not None else 1,
                    1 if d["person_ref"] == "" else 0,
                )
            )
            self._rows = [
                (d["dek_id"], d["wrapped_dek"], d["shredded_at"]) for d in matched[:1]
            ]
            return

        if low.startswith("insert into spine.dek_registry"):
            tid, pref, cls, cid, salt, salt_com = params
            created_at = (
                self._conn.clock_now
                if "clock_timestamp()" in low
                else self._conn.txn_now
            )
            dek_id = str(uuid.uuid4())
            self._conn.deks.append(
                {
                    "dek_id": dek_id,
                    "tenant_id": tid,
                    "person_ref": pref,
                    "data_class": cls,
                    "card_id": cid,
                    "wrapped_dek": bytes(salt),
                    "salt_commitment": bytes(salt_com),
                    "created_at": created_at,
                    "shredded_at": None,
                }
            )
            self._rows = [(dek_id,)]
            return

        if low.startswith("select person_ref, card_id from spine.dek_registry"):
            tid, did = params
            self._rows = [
                (d["person_ref"], d["card_id"])
                for d in self._conn.deks
                if d["tenant_id"] == tid and d["dek_id"] == did
            ][:1]
            return

        if low.startswith("select dek_id, data_class from spine.dek_registry"):
            tid, pref, sentinel, cid = params
            rows = [
                (d["dek_id"], d["data_class"])
                for d in self._conn.deks
                if d["tenant_id"] == tid
                and d["card_id"] == cid
                and (
                    d["person_ref"] == pref
                    or (sentinel == "anonymous" and d["person_ref"] == "")
                )
            ]
            rows.sort(key=lambda r: r[1])
            self._rows = rows
            return

        if low.startswith("select report_id from spine.reports"):
            tid, cid, pref, sentinel = params
            rows = [
                (r["report_id"],)
                for r in self._conn.reports
                if r["tenant_id"] == tid
                and r["card_id"] == cid
                and self._matches_person(r["reporter_ref"], pref, sentinel)
            ]
            rows.sort(key=lambda r: r[0])
            self._rows = rows
            return

        if low.startswith("select hold_id, scope from spine.legal_holds"):
            (tid,) = params
            active = [
                h
                for h in self._conn.legal_holds
                if h["tenant_id"] == tid and h["lifted_at"] is None
            ]
            active.sort(key=lambda h: (h["placed_at"], h["hold_id"]))
            self._rows = [(h["hold_id"], h["scope"]) for h in active]
            return

        if "from spine.retention_clocks" in low:
            tid, subject_refs = params[0], params[1]
            slice_rids = set(params[2]) if len(params) > 2 else set()
            targets = {s.lower() for s in subject_refs}
            has_subject_col = "k.subject_ref" in low.split("from")[0]
            matched = []
            for k in self._conn.retention_clocks:
                if k["tenant_id"] != tid:
                    continue
                has_open = any(
                    p["tenant_id"] == tid
                    and p["clock_id"] == k["clock_id"]
                    and p["resumed_at"] is None
                    for p in self._conn.retention_pauses
                )
                trimmed = k["subject_ref"].strip(" \t\r\n").lower()
                if has_subject_col:
                    parsed = envelope._parse_report_subject_ref(k["subject_ref"])
                    if (
                        trimmed in targets
                        or (trimmed.startswith("report:") and parsed in slice_rids)
                        or (
                            trimmed.startswith("report:")
                            and parsed is None
                            and (k["state"] == "paused" or has_open)
                        )
                    ):
                        matched.append((k["clock_id"], k["subject_ref"], k["state"], has_open))
                elif k["subject_ref"].lower() in targets:
                    matched.append((k["clock_id"], k["state"], has_open))
            matched.sort(key=lambda r: r[0])
            self._rows = matched
            return

        if (
            low.startswith("select base, overlay from spine.cards")
            or "from spine.appeals" in low
            or "from spine.intake_overflow" in low
            or "from spine.staging_quarantine" in low
            or "correction.issued" in low
            or "from spine.notices" in low
        ):
            self._rows = []
            return

        if low.startswith("update spine.reports set content_text = ''"):
            tid, cid, pref, sentinel = params
            count = 0
            for r in self._conn.reports:
                if (
                    r["tenant_id"] == tid
                    and cid is not None
                    and r["card_id"] == cid
                    and self._matches_person(r["reporter_ref"], pref, sentinel)
                ):
                    r["content_text"] = ""
                    count += 1
            self.rowcount = count
            self._rows = []
            return

        if low.startswith("update spine.ai_prose set prose = '{}'::jsonb"):
            tid, cid, pref, sentinel = params
            count = 0
            for p in self._conn.ai_prose:
                if (
                    p["tenant_id"] == tid
                    and cid is not None
                    and p["card_id"] == cid
                    and self._matches_person(p["person_ref"], pref, sentinel)
                ):
                    p["prose"] = {}
                    count += 1
            self.rowcount = count
            self._rows = []
            return

        if low.startswith("update spine.dek_registry set wrapped_dek = %s"):
            wrapped, tid, dek_ids = params
            target = set(dek_ids)
            uses_coalesce = "coalesce(shredded_at" in low
            uses_greatest = "greatest(clock_timestamp(), created_at)" in low
            count = 0
            for d in self._conn.deks:
                if d["tenant_id"] == tid and d["dek_id"] in target:
                    d["wrapped_dek"] = bytes(wrapped)
                    if uses_coalesce and uses_greatest:
                        if d["shredded_at"] is None:
                            d["shredded_at"] = max(self._conn.clock_now, d["created_at"])
                    else:
                        # Pre-fix `shredded_at = now()` overwrites and ignores created_at.
                        d["shredded_at"] = self._conn.txn_now
                    count += 1
            self.rowcount = count
            self._rows = []
            return

        raise AssertionError(f"unexpected SQL in fake envelope cursor: {norm}")

    def fetchone(self):
        return self._rows[0] if self._rows else None

    def fetchall(self):
        return list(self._rows)


# ── Tests for [P1] #3196 ────────────────────────────────────────────────────


class Batch53OFoldRecordedAtMonotonicTests(unittest.TestCase):
    """Offline failing-first witness for `[P1] #3196` in `store/fold.py`."""

    def test_3196_monotonic_recorded_at_across_prior_head_and_clock_stepback(self):
        card_id = str(uuid.uuid4())
        prior_head_ts = BASE_TS + timedelta(seconds=30)
        staged_1_ts = BASE_TS - timedelta(seconds=5)
        staged_2_ts = BASE_TS - timedelta(seconds=2)

        # Txn started at BASE_TS (30s BEFORE prior head!), and wall clock stepped
        # back to BASE_TS + 10s for row 1, then advanced to BASE_TS + 45s for row 2.
        conn = _FakeFoldConn(
            txn_now=BASE_TS,
            clock_times=[
                BASE_TS + timedelta(seconds=10),
                BASE_TS + timedelta(seconds=45),
            ],
            head_seq=1,
            head_hash=b"\x11" * 32,
        )
        conn.events.append(
            {
                "event_id": str(uuid.uuid4()),
                "tenant_id": T1,
                "seq": 1,
                "card_id": card_id,
                "literal": "report.stale_escalated",
                "row_hash": b"\x11" * 32,
                "recorded_at": prior_head_ts,
            }
        )
        conn.staging.extend(
            [
                {
                    "staging_id": str(uuid.uuid4()),
                    "tenant_id": T1,
                    "card_id": card_id,
                    "literal": "report.stale_escalated",
                    "payload": {
                        "seq_tag": "first",
                        "_actor": {"type": "system_job", "ref": "worker.test"},
                    },
                    "created_at": staged_1_ts,
                    "staging_seq": 1,
                    "folded": False,
                },
                {
                    "staging_id": str(uuid.uuid4()),
                    "tenant_id": T1,
                    "card_id": card_id,
                    "literal": "report.stale_escalated",
                    "payload": {
                        "seq_tag": "second",
                        "_actor": {"type": "system_job", "ref": "worker.test"},
                    },
                    "created_at": staged_2_ts,
                    "staging_seq": 2,
                    "folded": False,
                },
                # Future row (> txn_now): MUST wait (#482 D1/D2 preserved!)
                {
                    "staging_id": str(uuid.uuid4()),
                    "tenant_id": T1,
                    "card_id": card_id,
                    "literal": "report.stale_escalated",
                    "payload": {
                        "seq_tag": "future",
                        "_actor": {"type": "system_job", "ref": "worker.test"},
                    },
                    "created_at": BASE_TS + timedelta(seconds=2),
                    "staging_seq": 3,
                    "folded": False,
                },
            ]
        )

        out = fold.fold_staging(conn, tenant_id=T1)
        self.assertEqual(out, {"sealed": 2, "quarantined": 0})

        # Prior head event's recorded_at must have been read after chain_state FOR UPDATE.
        sqls = [q.lower() for q, _ in conn.executed]
        head_lock_idx = next(
            i for i, q in enumerate(sqls)
            if q.startswith("select head_seq, head_hash from spine.chain_state")
        )
        prior_rec_indices = [
            i for i, q in enumerate(sqls)
            if q.startswith("select recorded_at, row_hash from spine.events")
            or q.startswith("select recorded_at from spine.events")
        ]
        self.assertEqual(len(prior_rec_indices), 1)
        self.assertGreater(prior_rec_indices[0], head_lock_idx)

        # Verify SQL explicitly stamps GREATEST(clock_timestamp(), COALESCE(..., '-infinity'::timestamptz), ...)
        insert_sqls = [q for q, _ in conn.executed if q.lower().startswith("insert into spine.events")]
        self.assertEqual(len(insert_sqls), 2)
        for q in insert_sqls:
            self.assertIn("recorded_at", q.lower())
            self.assertIn("greatest(clock_timestamp(),", q.lower())
            self.assertIn("'-infinity'::timestamptz", q.lower())

        # Verify seq-monotonic recorded_at >= prior_head_ts AND >= staged_created_at.
        e2 = next(e for e in conn.events if e["seq"] == 2)
        e3 = next(e for e in conn.events if e["seq"] == 3)
        self.assertEqual(e2["recorded_at"], prior_head_ts)
        self.assertGreaterEqual(e2["recorded_at"], staged_1_ts)
        self.assertEqual(e3["recorded_at"], BASE_TS + timedelta(seconds=45))
        self.assertGreaterEqual(e3["recorded_at"], e2["recorded_at"])

        # Future row stayed unfolded (#482 preserved).
        self.assertFalse(conn.staging[2]["folded"])

    def test_3196_intra_batch_stepback_and_quarantined_row_isolation(self):
        card_id = str(uuid.uuid4())
        t_row1_clock = BASE_TS + timedelta(seconds=20)
        t_stepped_back = BASE_TS - timedelta(seconds=10)
        t_staged_row3 = BASE_TS - timedelta(seconds=1)

        # Row 1 seals at T+20s; Row 2 is quarantined (human-act without _actor);
        # Row 3 runs when wall clock stepped back to T-10s -> must still get >= T+20s!
        conn = _FakeFoldConn(
            txn_now=BASE_TS,
            clock_times=[t_row1_clock, t_stepped_back],
            head_seq=0,
        )
        conn.staging.extend(
            [
                {
                    "staging_id": str(uuid.uuid4()),
                    "tenant_id": T1,
                    "card_id": card_id,
                    "literal": "report.stale_escalated",
                    "payload": {"_actor": {"type": "system_job", "ref": "worker.test"}},
                    "created_at": BASE_TS - timedelta(seconds=5),
                    "staging_seq": 1,
                    "folded": False,
                },
                {
                    "staging_id": str(uuid.uuid4()),
                    "tenant_id": T1,
                    "card_id": card_id,
                    "literal": "notice.approved",  # HUMAN_ACT_LITERALS, missing _actor
                    "payload": {"notice_id": str(uuid.uuid4())},
                    "created_at": BASE_TS - timedelta(seconds=3),
                    "staging_seq": 2,
                    "folded": False,
                },
                {
                    "staging_id": str(uuid.uuid4()),
                    "tenant_id": T1,
                    "card_id": card_id,
                    "literal": "report.stale_escalated",
                    "payload": {"_actor": {"type": "system_job", "ref": "worker.test"}},
                    "created_at": t_staged_row3,
                    "staging_seq": 3,
                    "folded": False,
                },
            ]
        )

        out = fold.fold_staging(conn, tenant_id=T1)
        self.assertEqual(out, {"sealed": 2, "quarantined": 1})
        # head_seq == 0 skips prior-head query
        self.assertFalse(
            any(
                q.lower().startswith("select recorded_at from spine.events")
                for q, _ in conn.executed
            )
        )
        e1 = next(e for e in conn.events if e["seq"] == 1)
        e2 = next(e for e in conn.events if e["seq"] == 2)
        self.assertEqual(e1["recorded_at"], t_row1_clock)
        self.assertEqual(e2["recorded_at"], t_row1_clock)
        self.assertGreaterEqual(e2["recorded_at"], t_staged_row3)

    def test_3196_staged_created_at_floors_recorded_at_when_clock_steps_back(self):
        card_id = str(uuid.uuid4())
        staged_ts = BASE_TS  # equal to txn_now -> due under #482 D3
        conn = _FakeFoldConn(
            txn_now=BASE_TS,
            clock_times=[BASE_TS - timedelta(seconds=60)],  # clock stepped back 60s!
            head_seq=0,
        )
        conn.staging.append(
            {
                "staging_id": str(uuid.uuid4()),
                "tenant_id": T1,
                "card_id": card_id,
                "literal": "report.stale_escalated",
                "payload": {"_actor": {"type": "system_job", "ref": "worker.test"}},
                "created_at": staged_ts,
                "staging_seq": 1,
                "folded": False,
            }
        )
        out = fold.fold_staging(conn, tenant_id=T1)
        self.assertEqual(out, {"sealed": 1, "quarantined": 0})
        self.assertEqual(conn.events[0]["recorded_at"], staged_ts)
        ins_q, ins_params = next(
            (q, p) for q, p in conn.executed
            if q.lower().startswith("insert into spine.events")
        )
        self.assertIn("greatest(clock_timestamp(),", ins_q.lower())
        self.assertEqual(ins_params[-2:], (None, staged_ts))


# ── Tests for [P1] #3197 ────────────────────────────────────────────────────


class Batch53OEnvelopeTimestampsTests(unittest.TestCase):
    """Offline failing-first witness for `[P1] #3197` in `store/envelope.py`."""

    def test_3197_ensure_envelope_stamps_clock_timestamp_after_lock_slice(self):
        card_id = str(uuid.uuid4())
        txn_start = BASE_TS
        post_lock_clock = BASE_TS + timedelta(seconds=12)
        conn = _FakeEnvConn(txn_now=txn_start, clock_now=post_lock_clock)

        dek_id, _salt = envelope.ensure_envelope(
            conn,
            tenant_id=T1,
            person_ref=PERSON_A,
            data_class="report_content",
            card_id=card_id,
        )
        self.assertEqual(len(conn.deks), 1)
        self.assertEqual(conn.deks[0]["dek_id"], dek_id)
        self.assertEqual(
            conn.deks[0]["created_at"],
            post_lock_clock,
            "ensure_envelope must stamp created_at = clock_timestamp(), not stale now()",
        )
        ins_sql = [
            q.lower() for q, _ in conn.executed
            if q.lower().startswith("insert into spine.dek_registry")
        ]
        self.assertEqual(len(ins_sql), 1)
        self.assertIn("created_at", ins_sql[0])
        self.assertIn("clock_timestamp()", ins_sql[0])

    def test_3197_shred_envelope_preserves_historical_shredded_at_and_never_precedes_created_at(self):
        card_id = str(uuid.uuid4())
        rep_id = str(uuid.uuid4())
        # Txn started at BASE_TS, concurrent writer minted ai_prose at BASE_TS+10s,
        # wall clock even stepped back to BASE_TS+4s, while report_content was
        # historically shredded at BASE_TS-100s.
        historical_shred = BASE_TS - timedelta(seconds=100)
        created_late = BASE_TS + timedelta(seconds=10)
        conn = _FakeEnvConn(
            txn_now=BASE_TS,
            clock_now=BASE_TS + timedelta(seconds=4),
        )
        rep_dek = str(uuid.uuid4())
        prose_dek = str(uuid.uuid4())
        conn.deks.extend(
            [
                {
                    "dek_id": rep_dek,
                    "tenant_id": T1,
                    "person_ref": PERSON_A,
                    "data_class": "report_content",
                    "card_id": card_id,
                    "wrapped_dek": b"",
                    "salt_commitment": b"\x01" * 32,
                    "created_at": BASE_TS - timedelta(seconds=200),
                    "shredded_at": historical_shred,
                },
                {
                    "dek_id": prose_dek,
                    "tenant_id": T1,
                    "person_ref": PERSON_A,
                    "data_class": "ai_prose",
                    "card_id": card_id,
                    "wrapped_dek": b"\x02" * 32,
                    "salt_commitment": b"\x03" * 32,
                    "created_at": created_late,
                    "shredded_at": None,
                },
            ]
        )
        conn.reports.append(
            {
                "report_id": rep_id,
                "tenant_id": T1,
                "card_id": card_id,
                "reporter_ref": PERSON_A,
                "content_text": "",
            }
        )
        conn.ai_prose.append(
            {
                "tenant_id": T1,
                "card_id": card_id,
                "person_ref": PERSON_A,
                "prose": {"rationale": "Fictional stairwell lighting report."},
            }
        )

        envelope.shred_envelope(conn, tenant_id=T1, dek_id=prose_dek)

        by_id = {d["dek_id"]: d for d in conn.deks}
        self.assertEqual(
            by_id[rep_dek]["shredded_at"],
            historical_shred,
            "re-shred must preserve historical shredded_at via COALESCE(shredded_at, ...)",
        )
        self.assertEqual(
            by_id[prose_dek]["shredded_at"],
            created_late,
            "newly shredded envelope must never have shredded_at < created_at",
        )
        self.assertEqual(by_id[prose_dek]["wrapped_dek"], b"")
        self.assertEqual(conn.ai_prose[0]["prose"], {})


# ── Tests for [P1] #3198 ────────────────────────────────────────────────────


class Batch53OShredHoldAndClockGuardTests(unittest.TestCase):
    """Offline failing-first witness for `[P1] #3198` in `store/envelope.py`."""

    def _seed_slice(
        self,
        conn: _FakeEnvConn,
        *,
        card_id: str,
        person_ref: str,
        reporter_refs: tuple[str | None, ...] | None = None,
    ) -> tuple[str, list[str]]:
        dek_id, _ = envelope.ensure_envelope(
            conn,
            tenant_id=T1,
            person_ref=person_ref,
            data_class="report_content",
            card_id=card_id,
        )
        rrefs = (person_ref,) if reporter_refs is None else reporter_refs
        report_ids = []
        for idx, rref in enumerate(rrefs):
            rid = str(uuid.uuid4())
            report_ids.append(rid)
            conn.reports.append(
                {
                    "report_id": rid,
                    "tenant_id": T1,
                    "card_id": card_id,
                    "reporter_ref": rref,
                    "content_text": f"Fictional hallway report #{idx}.",
                }
            )
        return dek_id, report_ids

    def test_3198_lock_key_parity_no_circular_import_and_ruling48_surface(self):
        self.assertTrue(
            hasattr(envelope, "_legal_hold_lock_key"),
            "envelope must define _legal_hold_lock_key matching retention.py",
        )
        for spelling in (T1, T1.upper(), f"  {T1.upper()}  ", uuid.UUID(T1)):
            self.assertEqual(
                envelope._legal_hold_lock_key(spelling),
                retention._legal_hold_lock_key(spelling),
                f"_legal_hold_lock_key mismatch for {spelling!r}",
            )
        # Ruling 48 public export surface must remain strictly unchanged.
        defined_public = {
            name
            for name, obj in inspect.getmembers(envelope, inspect.isfunction)
            if obj.__module__ == envelope.__name__ and not name.startswith("_")
        }
        self.assertEqual(
            defined_public,
            {"ensure_envelope", "content_commitment", "shred_envelope"},
        )
        # Zero circular import: envelope AST must never import packages.spine.retention.
        tree = ast.parse(inspect.getsource(envelope))
        imported_modules = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    imported_modules.add(alias.name)
            elif isinstance(node, ast.ImportFrom) and node.module:
                imported_modules.add(node.module)
        self.assertFalse(
            any("retention" in mod for mod in imported_modules),
            f"envelope must not import retention (circular import): {imported_modules}",
        )

    def test_3198_canonical_lock_order_legal_hold_shared_before_slice_lock(self):
        conn = _FakeEnvConn()
        card_id = str(uuid.uuid4())
        dek_id, _ = self._seed_slice(conn, card_id=card_id, person_ref=PERSON_A)
        conn.executed.clear()

        envelope.shred_envelope(conn, tenant_id=T1, dek_id=dek_id)

        ops = [(q.lower(), p) for q, p in conn.executed]
        tenant_idx = next(
            i for i, (q, _) in enumerate(ops)
            if "spine.current_tenant()" in q or "current_setting('app.tenant_id'" in q
        )
        lh_idx = next(
            (i for i, (q, _) in enumerate(ops) if "pg_advisory_xact_lock_shared(" in q),
            None,
        )
        slice_idx = next(
            i for i, (q, _) in enumerate(ops) if "pg_advisory_xact_lock(" in q
        )
        dek_for_upd_idx = next(
            i for i, (q, _) in enumerate(ops)
            if q.startswith("select dek_id, data_class from spine.dek_registry")
        )
        lh_select_idx = next(
            (i for i, (q, _) in enumerate(ops) if "from spine.legal_holds" in q),
            None,
        )
        scrub_idx = next(
            i for i, (q, _) in enumerate(ops) if q.startswith("update spine.reports")
        )
        self.assertIsNotNone(lh_idx, "shred_envelope must acquire shared legal-hold lock")
        self.assertIsNotNone(lh_select_idx, "shred_envelope must inspect spine.legal_holds")
        self.assertLess(tenant_idx, lh_idx)
        self.assertLess(lh_idx, slice_idx)
        self.assertLess(slice_idx, dek_for_upd_idx)
        self.assertLess(lh_idx, lh_select_idx)
        self.assertLess(lh_select_idx, scrub_idx)
        self.assertEqual(ops[lh_idx][1], (retention._legal_hold_lock_key(T1),))

    def test_3198_refuses_all_four_active_hold_scopes_and_malformed_fail_closed(self):
        other_card = str(uuid.uuid4())
        other_report = str(uuid.uuid4())

        # Positive hold cases (every one MUST refuse with ValueError & zero scrub)
        for label, scope_fn, person_ref, reporter_refs in (
            ("tenant", lambda c, r: {"kind": "tenant"}, PERSON_A, None),
            ("card_exact", lambda c, r: {"kind": "card", "card_id": c}, PERSON_A, None),
            ("card_upper", lambda c, r: {"kind": "card", "card_id": c.upper()}, PERSON_A, None),
            ("report_primary", lambda c, r: {"kind": "report", "report_id": r[0]}, PERSON_A, None),
            (
                "report_sibling",
                lambda c, r: {"kind": "report", "report_id": r[1].upper()},
                PERSON_A,
                (PERSON_A, PERSON_A),
            ),
            (
                "report_anon_empty",
                lambda c, r: {"kind": "report", "report_id": r[1]},
                "anonymous",
                (None, ""),
            ),
            ("person_exact", lambda c, r: {"kind": "person", "person_ref": PERSON_A}, PERSON_A, None),
            (
                "person_anon",
                lambda c, r: {"kind": "person", "person_ref": "anonymous"},
                "",
                (None, ""),
            ),
            ("malformed_non_dict", lambda c, r: ["tenant"], PERSON_A, None),
            ("malformed_extra_tenant_key", lambda c, r: {"kind": "tenant", "x": 1}, PERSON_A, None),
            ("malformed_bad_card_uuid", lambda c, r: {"kind": "card", "card_id": "bad"}, PERSON_A, None),
            ("malformed_bad_report_uuid", lambda c, r: {"kind": "report", "report_id": 123}, PERSON_A, None),
            ("malformed_invisible_person", lambda c, r: {"kind": "person", "person_ref": "\u200b"}, PERSON_A, None),
            ("malformed_unknown_kind", lambda c, r: {"kind": "building", "id": "north"}, PERSON_A, None),
        ):
            with self.subTest(case=label):
                conn = _FakeEnvConn()
                card_id = str(uuid.uuid4())
                dek_id, rids = self._seed_slice(
                    conn,
                    card_id=card_id,
                    person_ref=person_ref,
                    reporter_refs=reporter_refs,
                )
                orig_texts = [r["content_text"] for r in conn.reports]
                orig_wrapped = conn.deks[0]["wrapped_dek"]
                conn.legal_holds.append(
                    {
                        "hold_id": str(uuid.uuid4()),
                        "tenant_id": T1,
                        "scope": scope_fn(card_id, rids),
                        "placed_at": BASE_TS,
                        "lifted_at": None,
                    }
                )
                with self.assertRaises(ValueError):
                    envelope.shred_envelope(conn, tenant_id=T1, dek_id=dek_id)
                self.assertEqual([r["content_text"] for r in conn.reports], orig_texts)
                self.assertEqual(conn.deks[0]["wrapped_dek"], orig_wrapped)
                self.assertIsNone(conn.deks[0]["shredded_at"])

        # Non-matching / lifted / other-tenant holds MUST NOT block shredding.
        for label, hold_row in (
            (
                "lifted_tenant_hold",
                {
                    "hold_id": str(uuid.uuid4()),
                    "tenant_id": T1,
                    "scope": {"kind": "tenant"},
                    "placed_at": BASE_TS,
                    "lifted_at": BASE_TS + timedelta(seconds=5),
                },
            ),
            (
                "other_card_hold",
                {
                    "hold_id": str(uuid.uuid4()),
                    "tenant_id": T1,
                    "scope": {"kind": "card", "card_id": other_card},
                    "placed_at": BASE_TS,
                    "lifted_at": None,
                },
            ),
            (
                "other_report_hold",
                {
                    "hold_id": str(uuid.uuid4()),
                    "tenant_id": T1,
                    "scope": {"kind": "report", "report_id": other_report},
                    "placed_at": BASE_TS,
                    "lifted_at": None,
                },
            ),
            (
                "other_person_hold",
                {
                    "hold_id": str(uuid.uuid4()),
                    "tenant_id": T1,
                    "scope": {"kind": "person", "person_ref": PERSON_B},
                    "placed_at": BASE_TS,
                    "lifted_at": None,
                },
            ),
            (
                "other_tenant_hold",
                {
                    "hold_id": str(uuid.uuid4()),
                    "tenant_id": T2,
                    "scope": {"kind": "tenant"},
                    "placed_at": BASE_TS,
                    "lifted_at": None,
                },
            ),
        ):
            with self.subTest(non_blocking=label):
                conn = _FakeEnvConn()
                card_id = str(uuid.uuid4())
                dek_id, _ = self._seed_slice(conn, card_id=card_id, person_ref=PERSON_A)
                conn.legal_holds.append(hold_row)
                envelope.shred_envelope(conn, tenant_id=T1, dek_id=dek_id)
                self.assertEqual(conn.reports[0]["content_text"], "")
                self.assertEqual(conn.deks[0]["wrapped_dek"], b"")
                self.assertIsNotNone(conn.deks[0]["shredded_at"])

    def test_3198_refuses_paused_clock_and_open_pause_and_allows_running_or_other_person(self):
        # 1. Paused retention clock on sibling report (even uppercase UUID) -> refuses
        conn = _FakeEnvConn()
        card_id = str(uuid.uuid4())
        dek_id, rids = self._seed_slice(
            conn, card_id=card_id, person_ref=PERSON_A, reporter_refs=(PERSON_A, PERSON_A)
        )
        conn.retention_clocks.append(
            {
                "clock_id": str(uuid.uuid4()),
                "tenant_id": T1,
                "subject_ref": f"report:{rids[1].upper()}",
                "data_class": "report_content",
                "state": "paused",
            }
        )
        with self.assertRaises(ValueError):
            envelope.shred_envelope(conn, tenant_id=T1, dek_id=dek_id)
        self.assertTrue(all(r["content_text"] for r in conn.reports))
        self.assertIsNone(conn.deks[0]["shredded_at"])

        # 2. Running clock with open retention_pauses row (resumed_at IS NULL) -> refuses
        conn2 = _FakeEnvConn()
        card_id2 = str(uuid.uuid4())
        dek_id2, rids2 = self._seed_slice(conn2, card_id=card_id2, person_ref=PERSON_A)
        clk2 = str(uuid.uuid4())
        conn2.retention_clocks.append(
            {
                "clock_id": clk2,
                "tenant_id": T1,
                "subject_ref": f"report:{rids2[0]}",
                "data_class": "report_content",
                "state": "running",
            }
        )
        conn2.retention_pauses.append(
            {
                "pause_id": str(uuid.uuid4()),
                "tenant_id": T1,
                "clock_id": clk2,
                "resumed_at": None,
            }
        )
        with self.assertRaises(ValueError):
            envelope.shred_envelope(conn2, tenant_id=T1, dek_id=dek_id2)
        self.assertIsNone(conn2.deks[0]["shredded_at"])

        # 3. Running clock with resumed pause + paused clock on Person B's report -> allows Person A
        conn3 = _FakeEnvConn()
        card_id3 = str(uuid.uuid4())
        dek_a, rids_a = self._seed_slice(conn3, card_id=card_id3, person_ref=PERSON_A)
        _dek_b, rids_b = self._seed_slice(conn3, card_id=card_id3, person_ref=PERSON_B)
        clk_a = str(uuid.uuid4())
        conn3.retention_clocks.extend(
            [
                {
                    "clock_id": clk_a,
                    "tenant_id": T1,
                    "subject_ref": f"report:{rids_a[0]}",
                    "data_class": "report_content",
                    "state": "running",
                },
                {
                    "clock_id": str(uuid.uuid4()),
                    "tenant_id": T1,
                    "subject_ref": f"report:{rids_b[0]}",
                    "data_class": "report_content",
                    "state": "paused",
                },
            ]
        )
        conn3.retention_pauses.append(
            {
                "pause_id": str(uuid.uuid4()),
                "tenant_id": T1,
                "clock_id": clk_a,
                "resumed_at": BASE_TS,
            }
        )
        envelope.shred_envelope(conn3, tenant_id=T1, dek_id=dek_a)
        by_dek = {d["dek_id"]: d for d in conn3.deks}
        self.assertIsNotNone(by_dek[dek_a]["shredded_at"])
        self.assertEqual(conn3.reports[0]["content_text"], "")
        self.assertNotEqual(conn3.reports[1]["content_text"], "")


if __name__ == "__main__":
    unittest.main()
