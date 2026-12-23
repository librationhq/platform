"""Issue #2475 · Ruling 165 durable throttle logging & shared member_web
advisory lock canonicalization for `appeal.submit_appeal()`.

Zero-DB unit tests driving the public entry points (`appeal.submit_appeal`,
`appeal.open_appeal`, `damper.submit_report`, `damper.drain_overflow`,
`damper.read_throttle_log`) through a deterministic in-memory store with an
injected clock (never wall clock).

Kill table (every failure mode refused by this module):
  K1  Un-anchored calm or LEP appeal past `member_web` cap queues into
      `spine.intake_overflow` without atomically staging a card-free
      `degrade.entered` (`scope='intake.damper'`, `cause='channel_cap'`)
      event, fails to appear in `damper.read_throttle_log()` before/after
      `fold_staging()` (0127 `card_scope`), loses its log after
      `drain_overflow()` (Ruling 160 `_FINISH_SQL` scrub) or maintenance
      purge (Ruling 172), or leaks PII / appeal words / contact / where /
      when into the throttle log.
  K2  Anchored emergency appeal past `member_web` cap fails to log
      `priority_lane='tripwire_lexicon'`, `cause='channel_cap'`,
      `deferred=False`, `not_before=None`, or leaks the signed receipt token,
      report_id, words, or extraneous `by`/`where`/`when` into the throttle
      log or overflow row.
  K3  Non-throttled appeals (under-cap un-anchored, calm anchored past cap,
      under-cap anchored emergency) emit spurious throttle logs, or a mid-
      transaction failure staging `degrade.entered` leaves an unlogged
      `spine.intake_overflow` row behind.
  K4  `appeal.submit_appeal()` called with uppercase, braced `{...}`, or
      `urn:uuid:` `tenant_id` acquires a different `pg_advisory_xact_lock`
      key than `damper.submit_report()` (`f"{lowercase_uuid}:member_web"`),
      splitting SEC-5 mutual exclusion, or `open_appeal()` splits its
      `f"{lowercase_uuid}:appeal"` lock key.
  K5  `appeal.submit_appeal()` fails to enforce `assert_session_tenant()` on
      unset or mismatched `app.tenant_id` (both un-anchored and anchored).
  K6  Cross-tenant leakage: throttled appeal on `T1` appears in
      `damper.read_throttle_log(T2)`.
  K7  Pre-queue input validation gap: past cap, un-anchored `by=None`/`""`/
      `"   "`, NUL (`\\x00`), lone surrogate, or non-str `where`/`when`
      silently enqueues a poisoned row into `spine.intake_overflow` (which
      dead-letters on drain) or logs a throttle instead of raising
      `ValueError` with zero writes.

Fictional campus identities only (`example.edu`).
"""
from __future__ import annotations

import contextlib
import copy
import json
import os
import pathlib
import sys
import unittest
import uuid
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine import appeal  # noqa: E402
from packages.spine.api import receipt_door  # noqa: E402
from packages.spine.intake import damper, intake  # noqa: E402
from packages.spine.pii import non_fictional_pii  # noqa: E402

T1 = "00000000-0000-4000-8000-00000000ab01"
T2 = "00000000-0000-4000-8000-00000000cd02"
TEST_SECRET = "test-session-secret-appeal-2475-overflow"
PRIORITY_RANK = {name: idx for idx, name in enumerate(intake.PRIORITY_ORDER)}


class _FakeStore:
    """In-memory relational model for appeal + damper SQL with injected clock."""

    def __init__(self, *, now: datetime):
        self.now = now
        self.guc_tenant: str | None = T1
        self.synthetic_tenants: set[str] = {T1, T2}
        self.cards: list[dict] = []
        self.reports: list[dict] = []
        self.appeals: list[dict] = []
        self.appeal_clocks: list[dict] = []
        self.overflow: list[dict] = []
        self.content_keys: dict[tuple[str, str, bytes], dict] = {}
        self.event_staging: list[dict] = []
        self.events: list[dict] = []
        self.quarantine: list[dict] = []
        self.lock_keys: list[str] = []
        self.fail_on_degrade_insert: bool = False
        self._seq = 0
        self._staging_seq = 0

    def snapshot(self) -> dict:
        return copy.deepcopy({
            "cards": self.cards,
            "reports": self.reports,
            "appeals": self.appeals,
            "appeal_clocks": self.appeal_clocks,
            "overflow": self.overflow,
            "content_keys": self.content_keys,
            "event_staging": self.event_staging,
            "events": self.events,
            "quarantine": self.quarantine,
            "_seq": self._seq,
            "_staging_seq": self._staging_seq,
        })

    def restore(self, snap: dict) -> None:
        self.cards = snap["cards"]
        self.reports = snap["reports"]
        self.appeals = snap["appeals"]
        self.appeal_clocks = snap["appeal_clocks"]
        self.overflow = snap["overflow"]
        self.content_keys = snap["content_keys"]
        self.event_staging = snap["event_staging"]
        self.events = snap["events"]
        self.quarantine = snap["quarantine"]
        self._seq = snap["_seq"]
        self._staging_seq = snap["_staging_seq"]

    def advance(self, seconds: int) -> None:
        self.now = self.now + timedelta(seconds=seconds)

    def set_tenant(self, tenant_id: str | None) -> None:
        self.guc_tenant = tenant_id

    def seed_report(self, *, tenant_id: str = T1,
                    content_text: str = "Hallway light is out.") -> dict:
        cid = uuid.uuid4()
        rid = uuid.uuid4()
        self.cards.append({
            "card_id": cid, "tenant_id": tenant_id,
            "base": "received", "overlay": "none",
        })
        self.reports.append({
            "report_id": rid,
            "tenant_id": tenant_id,
            "card_id": cid,
            "source_channel": "member_web",
            "reporter_ref": "reporter-seed@example.edu",
            "verification_tier": "unverified",
            "content_text": content_text,
            "occurred_at": None,
            "provenance": {"source": "member_web", "chain": "direct",
                           "time": self.now.isoformat()},
            "intake_priority": "normal",
            "received_at": self.now - timedelta(hours=2),
        })
        return {"card_id": str(cid), "report_id": str(rid)}

    def fold_staging(self, tenant_id: str) -> int:
        """Minimal faithful fold enforcing 0127 card_scope for card-free rows."""
        want = str(tenant_id).lower()
        sealed = 0
        for row in self.event_staging:
            if str(row["tenant_id"]).lower() != want or row["folded"]:
                continue
            payload = dict(row["payload"])
            actor = payload.pop("_actor", None)
            if not isinstance(actor, dict):
                raise AssertionError(f"missing _actor on staged {row['literal']}")
            if row["card_id"] is None:
                ns = row["literal"].split(".", 1)[0]
                if "scope" not in payload or ns not in ("degrade", "restore", "anchor"):
                    raise AssertionError(
                        f"card_scope violation for card-free {row['literal']}: {payload}"
                    )
            self._seq += 1
            self.events.append({
                "event_id": str(uuid.uuid4()),
                "tenant_id": row["tenant_id"],
                "seq": self._seq,
                "card_id": row["card_id"],
                "literal": row["literal"],
                "actor_type": actor["type"],
                "actor_ref": actor["ref"],
                "payload": payload,
                "recorded_at": self.now,
            })
            row["folded"] = True
            sealed += 1
        return sealed

    def purge_finished_overflow(self) -> int:
        """Simulate Ruling 172 maintenance DELETE of drained overflow rows."""
        before = len(self.overflow)
        self.overflow = [r for r in self.overflow if r["drained_at"] is None]
        return before - len(self.overflow)


class _FakeCursor:
    def __init__(self, conn: _FakeConn):
        self.connection = conn
        self.store = conn.store
        self._rows: list[tuple] = []
        self.rowcount = 0

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    @staticmethod
    def _tid_eq(a, b) -> bool:
        try:
            return str(uuid.UUID(str(a))) == str(uuid.UUID(str(b)))
        except (ValueError, TypeError, AttributeError):
            return str(a).lower() == str(b).lower()

    def _rls_ok(self, tenant_id: str) -> bool:
        return (
            self.store.guc_tenant is not None
            and self.store.guc_tenant != ""
            and self._tid_eq(self.store.guc_tenant, tenant_id)
        )

    def execute(self, sql: str, params=()):
        q = " ".join(sql.split())
        ql = q.lower()
        self._rows = []
        self.rowcount = 0

        if ql.startswith("set transaction"):
            return

        if ql == "select spine.current_tenant()":
            val = uuid.UUID(self.store.guc_tenant) if self.store.guc_tenant else None
            self._rows = [(val,)]
            return

        if ql == "select clock_timestamp()":
            self._rows = [(self.store.now,)]
            return

        if "pg_advisory_xact_lock" in ql:
            if params:
                self.store.lock_keys.append(str(params[0]))
            self._rows = [(None,)]
            return

        if "from spine.reports r join spine.tenants t" in ql:
            tenant_id, report_id = params
            for r in self.store.reports:
                if (
                    self._tid_eq(r["tenant_id"], tenant_id)
                    and self._rls_ok(r["tenant_id"])
                    and str(r["report_id"]) == str(report_id)
                    and str(uuid.UUID(str(r["tenant_id"]))) in self.store.synthetic_tenants
                ):
                    self._rows = [(r["card_id"], r["verification_tier"])]
                    return
            return

        if ql.startswith("select count(*) from spine.reports"):
            tenant_id, source_channel, secs = params
            cutoff = self.store.now - timedelta(seconds=secs)
            n = sum(
                1 for r in self.store.reports
                if self._tid_eq(r["tenant_id"], tenant_id)
                and self._rls_ok(r["tenant_id"])
                and r["source_channel"] == source_channel
                and r["verification_tier"] == "unverified"
                and r["received_at"] > cutoff
            )
            self._rows = [(n,)]
            return

        if ql.startswith("select count(*) from spine.appeals"):
            tenant_id, secs = params
            cutoff = self.store.now - timedelta(seconds=secs)
            n = sum(
                1 for a in self.store.appeals
                if self._tid_eq(a["tenant_id"], tenant_id)
                and self._rls_ok(a["tenant_id"])
                and a["created_at"] > cutoff
            )
            self._rows = [(n,)]
            return

        if "from (select 1 from spine.intake_overflow" in ql:
            tenant_id, cap = params
            n = sum(
                1 for r in self.store.overflow
                if self._tid_eq(r["tenant_id"], tenant_id)
                and self._rls_ok(r["tenant_id"])
                and r["drained_at"] is None
            )
            self._rows = [(min(n, cap),)]
            return

        if ql.startswith("insert into intake_meta.content_keys"):
            tenant_id, source_channel, key, _secs_ins, secs_upd = params
            k = (str(uuid.UUID(str(tenant_id))), source_channel, bytes(key))
            existing = self.store.content_keys.get(k)
            if existing is None or existing["expires_at"] < self.store.now:
                seen = 1
            else:
                seen = existing["seen_count"] + 1
            self.store.content_keys[k] = {
                "seen_count": seen,
                "expires_at": self.store.now + timedelta(seconds=secs_upd),
            }
            self._rows = [(seen,)]
            return

        if ql.startswith("insert into spine.cards"):
            tenant_id, overlay = params
            cid = uuid.uuid4()
            self.store.cards.append({
                "card_id": cid, "tenant_id": tenant_id,
                "base": "received", "overlay": overlay,
            })
            self._rows = [(cid,)]
            return

        if ql.startswith("select ") and "from spine.cards where tenant_id" in ql and "for no key update" in ql:
            tenant_id, card_id = params
            for c in self.store.cards:
                if (
                    self._tid_eq(c["tenant_id"], tenant_id)
                    and str(c["card_id"]) == str(card_id)
                ):
                    can_engage = (
                        c["overlay"] == "none"
                        and c["base"] not in (
                            "resolved", "closed_unverified",
                            "closed_not_campus", "merged",
                        )
                    )
                    held_now = c["overlay"] in ("engaged", "contact_attempted")
                    self._rows = [(can_engage, held_now)]
                    return
            return

        if ql.startswith("update spine.cards set overlay = 'engaged'"):
            tenant_id, card_id = params
            for c in self.store.cards:
                if (
                    self._tid_eq(c["tenant_id"], tenant_id)
                    and str(c["card_id"]) == str(card_id)
                    and c["overlay"] == "none"
                ):
                    c["overlay"] = "engaged"
                    self.rowcount = 1
            return

        if ql.startswith("insert into spine.reports"):
            (report_id, tenant_id, card_id, source_channel, reporter_ref,
             verification_tier, content_text, occurred_at, provenance_json,
             intake_priority) = params
            rid = report_id or uuid.uuid4()
            self.store.reports.append({
                "report_id": rid,
                "tenant_id": tenant_id,
                "card_id": card_id,
                "source_channel": source_channel,
                "reporter_ref": reporter_ref,
                "verification_tier": verification_tier,
                "content_text": content_text,
                "occurred_at": occurred_at,
                "provenance": json.loads(provenance_json),
                "intake_priority": intake_priority,
                "received_at": self.store.now,
            })
            self._rows = (
                [(rid, self.store.now)]
                if "returning report_id, received_at" in ql
                else [(rid,)]
            )
            return

        if "from spine.retention_policies" in ql:
            self._rows = []
            return

        if ql.startswith("insert into spine.intake_overflow"):
            if len(params) == 6:
                key, tenant_id, payload_json, priority, deferred, window_secs = params
                oid = key or uuid.uuid4()
                not_before = (
                    self.store.now + timedelta(seconds=window_secs)
                    if deferred else None
                )
            else:
                tenant_id, payload_json, priority = params
                oid = uuid.uuid4()
                not_before = None
            payload = json.loads(payload_json)
            sc = payload.get("source_channel")
            source_channel = sc if sc in damper.ALLOWED_CHANNELS else None
            row = {
                "overflow_id": oid,
                "tenant_id": tenant_id,
                "payload": payload,
                "source_channel": source_channel,
                "priority": priority,
                "enqueued_at": self.store.now,
                "not_before": not_before,
                "drained_at": None,
            }
            self.store.overflow.append(row)
            if "returning overflow_id, enqueued_at, not_before" in ql:
                self._rows = [(oid, row["enqueued_at"], row["not_before"])]
            elif "returning" in ql:
                self._rows = [(oid,)]
            return

        if ql.startswith("insert into spine.event_staging"):
            self.store._staging_seq += 1
            created_at = self.store.now
            if "values (%s, %s, 'report.received', %s)" in ql:
                tenant_id, card_id, payload_json = params
                literal = "report.received"
            elif "values (%s, null, %s, %s)" in ql:
                tenant_id, literal, payload_json = params
                card_id = None
            elif len(params) == 5:
                tenant_id, card_id, literal, payload_json, created_at = params
            else:
                tenant_id, card_id, literal, payload_json = params
            if literal == damper.THROTTLE_EVENT_LITERAL and self.store.fail_on_degrade_insert:
                raise RuntimeError("simulated staging write failure")
            self.store.event_staging.append({
                "staging_id": str(uuid.uuid4()),
                "staging_seq": self.store._staging_seq,
                "tenant_id": tenant_id,
                "card_id": str(card_id) if card_id is not None else None,
                "literal": literal,
                "payload": json.loads(payload_json),
                "created_at": created_at,
                "folded": False,
            })
            self.rowcount = 1
            return

        if ql.startswith("insert into spine.appeals"):
            if len(params) == 8:
                (appeal_id, tenant_id, card_id, opened_by, concerns_json,
                 state, routed_to, created_at) = params
            else:
                (appeal_id, tenant_id, card_id, opened_by, concerns_json,
                 state, routed_to) = params
                created_at = self.store.now
            aid = uuid.UUID(appeal_id) if appeal_id else uuid.uuid4()
            self.store.appeals.append({
                "appeal_id": aid,
                "tenant_id": tenant_id,
                "card_id": card_id,
                "opened_by": opened_by,
                "concerns": json.loads(concerns_json),
                "state": state,
                "routed_to": routed_to,
                "created_at": created_at,
            })
            self._rows = [(aid,)]
            return

        if ql.startswith("insert into spine.appeal_clocks"):
            self.store.appeal_clocks.append({"params": params})
            self.rowcount = 1
            return

        if "from spine.appeals a" in ql:
            # Identity-leg or same-words open appeal lookup (returns empty for fresh appeals)
            self._rows = []
            return

        if "from spine.intake_overflow" in ql and "for update skip locked" in ql:
            is_lane_probe = "make_interval(secs => %s)" in ql
            is_distress_probe = "priority) = 1" in ql
            is_by_id = "and overflow_id = %s" in ql
            if is_by_id:
                tenant_id, source_channel, overflow_id = params
                for r in self.store.overflow:
                    if (
                        self._tid_eq(r["tenant_id"], tenant_id)
                        and self._rls_ok(r["tenant_id"])
                        and r["source_channel"] == source_channel
                        and r["drained_at"] is None
                        and (r["not_before"] is None or r["not_before"] <= self.store.now)
                        and str(r["overflow_id"]) == str(overflow_id)
                    ):
                        self._rows = [(
                            r["overflow_id"], dict(r["payload"]), r["priority"],
                            r["enqueued_at"],
                        )]
                        break
                return
            if is_lane_probe:
                tenant_id, source_channel, lane_rank, overdue_secs = params
                cutoff = self.store.now - timedelta(seconds=overdue_secs)
            else:
                tenant_id, source_channel = params
                lane_rank = None
                cutoff = None
            eligible = [
                r for r in self.store.overflow
                if self._tid_eq(r["tenant_id"], tenant_id)
                and self._rls_ok(r["tenant_id"])
                and r["source_channel"] == source_channel
                and r["drained_at"] is None
                and (r["not_before"] is None or r["not_before"] <= self.store.now)
                and (not is_distress_probe or r["priority"] == "tripwire_lexicon")
                and (
                    not is_lane_probe
                    or (
                        (PRIORITY_RANK.get(r["priority"], 99) + 1) == lane_rank
                        and r["enqueued_at"] <= cutoff
                    )
                )
            ]
            if is_lane_probe or is_distress_probe:
                eligible.sort(key=lambda r: (r["enqueued_at"], str(r["overflow_id"])))
            else:
                eligible.sort(
                    key=lambda r: (PRIORITY_RANK.get(r["priority"], 99), r["enqueued_at"])
                )
            if eligible:
                r = eligible[0]
                if is_lane_probe:
                    self._rows = [(r["overflow_id"], r["enqueued_at"])]
                else:
                    self._rows = [(
                        r["overflow_id"], dict(r["payload"]), r["priority"],
                        r["enqueued_at"],
                    )]
            return

        if ql.startswith("update spine.intake_overflow set drained_at = now()"):
            tenant_id, overflow_id = params
            for r in self.store.overflow:
                if (
                    self._tid_eq(r["tenant_id"], tenant_id)
                    and self._rls_ok(r["tenant_id"])
                    and str(r["overflow_id"]) == str(overflow_id)
                    and r["drained_at"] is None
                ):
                    r["drained_at"] = self.store.now
                    r["payload"] = (
                        {} if r["source_channel"] is None
                        else {"source_channel": r["source_channel"]}
                    )
                    self._rows = [(r["overflow_id"],)]
                    self.rowcount = 1
                    return
            return

        if "from spine.events" in ql and "union all" in ql and "from spine.event_staging" in ql:
            t_ev, lit_ev, scope_ev, t_st, lit_st, scope_st, limit = params
            quarantined_ids = {
                q["staging_row"].get("staging_id")
                for q in self.store.quarantine
                if self._tid_eq(q["tenant_id"], t_st) and self._rls_ok(q["tenant_id"])
            }
            found = []
            for e in self.store.events:
                if (
                    self._tid_eq(e["tenant_id"], t_ev)
                    and self._rls_ok(e["tenant_id"])
                    and e["card_id"] is None
                    and e["literal"] == lit_ev
                    and e["payload"].get("scope") == scope_ev
                ):
                    found.append((
                        e["event_id"], e["seq"], None, True,
                        e["recorded_at"], e["payload"],
                    ))
            for s in self.store.event_staging:
                if (
                    self._tid_eq(s["tenant_id"], t_st)
                    and self._rls_ok(s["tenant_id"])
                    and not s["folded"]
                    and s["card_id"] is None
                    and s["literal"] == lit_st
                    and s["payload"].get("scope") == scope_st
                    and s["staging_id"] not in quarantined_ids
                ):
                    found.append((
                        s["staging_id"], None, s["staging_seq"], False,
                        s["created_at"], s["payload"],
                    ))
            found.sort(
                key=lambda row: (
                    row[4],
                    1 if row[1] is None else 0,
                    row[1] if row[1] is not None else -1,
                    0 if row[2] is None else 1,
                    row[2] if row[2] is not None else -1,
                    row[0],
                ),
                reverse=True,
            )
            self._rows = found[:limit]
            return

        if (
            ql.startswith("select 1 from spine.cards ")
            and ("for key share" in ql or "for share" in ql)
        ):
            self._rows = [(1,)]
            return

        if ql.startswith("select 1 from spine.reports ") and "for share" in ql:
            self._rows = [(1,)]
            return

        if "shield_level <> 'default'" in ql and "implicated_refs" in ql and "from spine.cards c" in ql:
            self._rows = [(False, None)]
            return

        if "show transaction_isolation" in ql:
            self._rows = [("read committed",)]
            return

        if "lock table spine.operator_roles in share mode" in ql:
            self._rows = []
            return

        if "spine.oncall_contacts" in ql or "spine.operators" in ql or "spine.assignment_states" in ql:
            self._rows = []
            return

        raise AssertionError(f"unexpected SQL in _FakeCursor: {q}")

    def fetchone(self):
        return self._rows[0] if self._rows else None

    def fetchall(self):
        return list(self._rows)


class _FakeConnInfo:
    def __init__(self):
        from psycopg.pq import TransactionStatus
        self.transaction_status = TransactionStatus.IDLE


class _FakeConn:
    def __init__(self, store: _FakeStore):
        self.store = store
        self.autocommit = True
        self.closed = False
        self.broken = False
        self.info = _FakeConnInfo()

    def cursor(self):
        return _FakeCursor(self)

    @contextlib.contextmanager
    def transaction(self):
        snap = self.store.snapshot()
        try:
            yield
        except BaseException:
            self.store.restore(snap)
            raise


def _fake_ensure_envelope(conn, *, tenant_id, person_ref, data_class, card_id):
    return str(uuid.uuid4()), b"\x00" * 32


class AppealOverflowThrottleLogUnitTest(unittest.TestCase):
    """Zero-DB unit tests for #2475 with injected clock."""

    def setUp(self):
        damper._reset_claim_turns()
        self.addCleanup(damper._reset_claim_turns)
        self.store = _FakeStore(now=datetime(2026, 12, 13, 18, 0, 0, tzinfo=timezone.utc))
        self.conn = _FakeConn(self.store)
        self.enterContext(mock.patch.dict(os.environ, {"SPINE_SESSION_SECRET": TEST_SECRET}))
        self.enterContext(mock.patch.object(intake, "ensure_envelope", _fake_ensure_envelope))
        self.enterContext(mock.patch.object(appeal, "_route", return_value=None))
        self.enterContext(mock.patch.object(appeal, "start_appeal_clock", lambda *a, **kw: None))
        self.enterContext(mock.patch.dict(damper.ADMISSION, {"unverified_per_window": 1, "window_seconds": 60}))
        self.enterContext(mock.patch.dict(damper.BURST, {"identical_tolerance": 2, "window_seconds": 60}))

    def _fill_web_cap(self, tenant_id: str = T1) -> None:
        out = damper.submit_report(
            self.conn,
            tenant_id=tenant_id,
            source_channel="member_web",
            reporter_ref="filler@example.edu",
            verification_tier="unverified",
            content_text="The north hall light fixture is flickering.",
            provenance={"source": "member_web", "chain": "direct",
                        "time": self.store.now.isoformat()},
        )
        self.assertEqual(out["disposition"], "admitted")

    def test_K1_unanchored_calm_and_lep_appeal_overflow_logs_ruling_165_and_survives_drain_and_purge(self):
        """K1. Un-anchored calm and LEP appeals past cap log card-free
        `degrade.entered` (`scope='intake.damper'`, `cause='channel_cap'`),
        seal cleanly on fold, survive Ruling-160 scrub and Ruling-172 purge,
        and leak zero PII or appeal words."""
        self._fill_web_cap(T1)
        calm_words = "The south lounge in Loop Hall was closed and there is no notice on the door."
        calm_by = "nora.calm@example.edu"
        lep_words = "Nadie nos avisó sobre el cierre del laboratorio norte ayer."
        lep_by = "mateo.lep@example.edu"
        self.assertEqual(damper.priority_of(calm_words, source_channel="member_web"), "normal")
        self.assertEqual(damper.priority_of(lep_words, source_channel="member_web"), "lep_low_confidence")

        out_calm = appeal.submit_appeal(
            self.conn,
            tenant_id=T1,
            by=calm_by,
            words=calm_words,
            where="Loop Hall south lounge",
            when="Monday evening",
            provenance={"source": "member_web", "chain": "direct",
                        "time": self.store.now.isoformat()},
        )
        self.store.advance(2)
        out_lep = appeal.submit_appeal(
            self.conn,
            tenant_id=T1,
            by=lep_by,
            words=lep_words,
            where="Laboratorio Norte",
            when="Ayer",
            provenance={"source": "member_web", "chain": "direct",
                        "time": self.store.now.isoformat()},
        )

        self.assertEqual(out_calm["disposition"], "queued")
        self.assertEqual(out_lep["disposition"], "queued")
        self.assertIn("overflow_id", out_calm)
        self.assertIn("overflow_id", out_lep)

        # Unfolded throttle logs are immediately visible via damper.read_throttle_log().
        unfolded = damper.read_throttle_log(self.conn, tenant_id=T1, limit=20)
        by_oid = {r["overflow_id"]: r for r in unfolded}
        self.assertEqual(set(by_oid), {out_calm["overflow_id"], out_lep["overflow_id"]})

        calm_log = by_oid[out_calm["overflow_id"]]
        self.assertFalse(calm_log["sealed"])
        self.assertEqual(calm_log["scope"], damper.THROTTLE_EVENT_SCOPE)
        self.assertEqual(calm_log["cause"], damper.THROTTLE_CAUSE_CAP)
        self.assertEqual(calm_log["channel"], "member_web")
        self.assertEqual(calm_log["priority_lane"], "normal")
        self.assertFalse(calm_log["deferred"])
        self.assertEqual(calm_log["deferral_seconds"], 0)
        self.assertEqual(calm_log["window"], damper.ADMISSION["window_seconds"])
        self.assertIsNone(calm_log["not_before"])
        self.assertIsNotNone(calm_log["throttled_at"])

        lep_log = by_oid[out_lep["overflow_id"]]
        self.assertEqual(lep_log["cause"], damper.THROTTLE_CAUSE_CAP)
        self.assertEqual(lep_log["channel"], "member_web")
        self.assertEqual(lep_log["priority_lane"], "lep_low_confidence")
        self.assertFalse(lep_log["deferred"])
        self.assertEqual(lep_log["deferral_seconds"], 0)
        self.assertIsNone(lep_log["not_before"])

        # Zero PII, appeal words, where, or when in any throttle log entry.
        blob = json.dumps(unfolded)
        for forbidden in (
            "Loop Hall", "lounge", calm_by, "nora", "mateo", lep_by,
            "Laboratorio", "Monday", "Ayer",
        ):
            self.assertNotIn(forbidden, blob)
        self.assertEqual(non_fictional_pii(blob), [])

        # Fold satisfies 0127 card_scope CHECK and seals into spine.events.
        sealed_count = self.store.fold_staging(T1)
        self.assertGreaterEqual(sealed_count, 2)

        # Drain scrubs intake_overflow (Ruling 160), maintenance purges (Ruling 172).
        self.store.advance(120)
        drained = damper.drain_overflow(
            self.conn, tenant_id=T1, source_channel="member_web", limit=10
        )
        self.assertEqual(len(drained), 2)
        for row in self.store.overflow:
            self.assertIsNotNone(row["drained_at"])
            self.assertEqual(row["payload"], {"source_channel": "member_web"})
        purged = self.store.purge_finished_overflow()
        self.assertEqual(purged, 2)
        self.assertEqual(self.store.overflow, [])

        # Durable Ruling 165 throttle logs survive both scrub and purge.
        survived = {r["overflow_id"]: r for r in damper.read_throttle_log(self.conn, tenant_id=T1)}
        self.assertEqual(set(survived), {out_calm["overflow_id"], out_lep["overflow_id"]})
        self.assertTrue(all(r["sealed"] for r in survived.values()))

    def test_K2_anchored_emergency_appeal_overflow_logs_tripwire_lane_and_leaks_no_receipt(self):
        """K2. Anchored emergency appeal past cap logs `tripwire_lexicon`
        `channel_cap` throttle with zero receipt/report_id/PII leakage."""
        seeded = self.store.seed_report(tenant_id=T1)
        signed_receipt = receipt_door.token(T1, seeded["report_id"])
        self._fill_web_cap(T1)

        alarm_words = "There is smoke and fire in Loop Hall west stairwell right now."
        out = appeal.submit_appeal(
            self.conn,
            tenant_id=T1,
            by="should-not-store@example.edu",
            words=alarm_words,
            where="should-not-store-where",
            when="should-not-store-when",
            receipt=signed_receipt,
            provenance={"source": "member_web", "chain": "direct",
                        "time": self.store.now.isoformat()},
        )
        self.assertEqual(out["disposition"], "queued")
        self.assertIn("overflow_id", out)

        # Overflow row carries report_id only — never receipt, never extraneous by/where/when.
        [ov] = self.store.overflow
        self.assertFalse(signed_receipt in json.dumps(ov["payload"]))
        self.assertIsNone(ov["payload"]["reporter_ref"])
        self.assertEqual(
            ov["payload"]["appeal"],
            {"where": None, "when": None, "report_id": seeded["report_id"]},
        )

        # Throttle log carries structural metadata only — never receipt, report_id, or words.
        logs = damper.read_throttle_log(self.conn, tenant_id=T1)
        self.assertEqual(len(logs), 1)
        entry = logs[0]
        self.assertEqual(entry["overflow_id"], out["overflow_id"])
        self.assertEqual(entry["cause"], damper.THROTTLE_CAUSE_CAP)
        self.assertEqual(entry["channel"], "member_web")
        self.assertEqual(entry["priority_lane"], "tripwire_lexicon")
        self.assertFalse(entry["deferred"])
        self.assertEqual(entry["deferral_seconds"], 0)
        self.assertIsNone(entry["not_before"])

        blob = json.dumps(logs)
        self.assertFalse(signed_receipt in blob)
        for forbidden in (
            seeded["report_id"], "smoke", "fire", "Loop Hall",
            "should-not-store",
        ):
            self.assertNotIn(forbidden, blob)
        self.assertEqual(non_fictional_pii(blob), [])

    def test_K3_non_throttled_appeals_log_zero_and_staging_failure_rolls_back_overflow(self):
        """K3. Direct admissions and calm anchored appeals write 0 throttle
        logs; a failure staging `degrade.entered` rolls back the overflow row."""
        seeded = self.store.seed_report(tenant_id=T1)
        signed_receipt = receipt_door.token(T1, seeded["report_id"])

        # Under-cap un-anchored appeal -> appealed, 0 throttle logs.
        out_open = appeal.submit_appeal(
            self.conn,
            tenant_id=T1,
            by="under-cap@example.edu",
            words="Nobody told me East Hall closed.",
            where="East Hall",
            when="today",
            provenance={"source": "member_web", "chain": "direct",
                        "time": self.store.now.isoformat()},
        )
        self.assertEqual(out_open["disposition"], "appealed")
        self.assertEqual(damper.read_throttle_log(self.conn, tenant_id=T1), [])

        # Calm anchored appeal even when window is full -> appealed, 0 throttle logs.
        out_calm_anchored = appeal.submit_appeal(
            self.conn,
            tenant_id=T1,
            by=None,
            words="The radiator valve was never fixed.",
            receipt=signed_receipt,
            provenance={"source": "member_web", "chain": "direct",
                        "time": self.store.now.isoformat()},
        )
        self.assertEqual(out_calm_anchored["disposition"], "appealed")
        self.assertEqual(damper.read_throttle_log(self.conn, tenant_id=T1), [])

        # Failure staging degrade.entered rolls back spine.intake_overflow atomically.
        self.store.fail_on_degrade_insert = True
        with self.assertRaisesRegex(RuntimeError, "simulated staging write failure"):
            appeal.submit_appeal(
                self.conn,
                tenant_id=T1,
                by="rollback@example.edu",
                words="Second appeal past cap should roll back cleanly.",
                where="West Hall",
                when="now",
                provenance={"source": "member_web", "chain": "direct",
                            "time": self.store.now.isoformat()},
            )
        self.assertEqual(self.store.overflow, [])
        self.assertEqual(damper.read_throttle_log(self.conn, tenant_id=T1), [])

    def test_K4_advisory_lock_key_canonicalizes_uppercase_braced_and_urn_tenant_uuids(self):
        """K4. `appeal.submit_appeal()` and `damper.submit_report()` acquire
        the exact same canonical lowercase `member_web` advisory lock key
        regardless of uppercase, braced `{...}`, or `urn:uuid:` spelling."""
        self.assertNotEqual(T1.upper(), T1, "T1 must contain hex letters a-f")
        self.store.lock_keys.clear()
        self._fill_web_cap(T1)
        report_lock = self.store.lock_keys[-1]
        self.assertEqual(report_lock, f"{T1}:member_web")

        spellings = (T1.upper(), f"{{{T1}}}", f"urn:uuid:{T1}")
        queued_oids = set()
        for idx, spelling in enumerate(spellings):
            with self.subTest(spelling=spelling):
                self.store.lock_keys.clear()
                out = appeal.submit_appeal(
                    self.conn,
                    tenant_id=spelling,
                    by=f"lock-{idx}@example.edu",
                    words=f"Advisory lock canonicalization check {idx}.",
                    where=f"Hall {idx}",
                    when="today",
                    provenance={"source": "member_web", "chain": "direct",
                                "time": self.store.now.isoformat()},
                )
                self.assertEqual(out["disposition"], "queued")
                self.assertEqual(
                    self.store.lock_keys,
                    [report_lock],
                    f"appeal.submit_appeal({spelling!r}) used lock key "
                    f"{self.store.lock_keys!r} != damper.submit_report()'s {report_lock!r}",
                )
                queued_oids.add(out["overflow_id"])

        # All 3 queued entries are visible under both lowercase and uppercase tenant reads.
        lower_oids = {r["overflow_id"] for r in damper.read_throttle_log(self.conn, tenant_id=T1)}
        upper_oids = {r["overflow_id"] for r in damper.read_throttle_log(self.conn, tenant_id=T1.upper())}
        self.assertEqual(lower_oids, queued_oids)
        self.assertEqual(upper_oids, queued_oids)

        # open_appeal() also canonicalizes its `{tenant_id}:appeal` lock key.
        self.store.lock_keys.clear()
        appeal.open_appeal(
            self.conn,
            tenant_id=f"{{{T1.upper()}}}",
            by="open-lock@example.edu",
            words="Checking open_appeal lock canonicalization.",
            where="North Hall",
            when="today",
        )
        self.assertEqual(self.store.lock_keys, [f"{T1}:appeal"])

    def test_K5_assert_session_tenant_fails_closed_on_unset_and_mismatched_guc(self):
        """K5. Unset or mismatched `app.tenant_id` fails closed on both
        un-anchored and anchored `submit_appeal()` with zero writes."""
        seeded = self.store.seed_report(tenant_id=T1)
        signed_receipt = receipt_door.token(T1, seeded["report_id"])
        self._fill_web_cap(T1)

        # Set cap=0 so un-anchored submit_appeal enters the overflow branch directly
        # without falling through to open_appeal(); assert_session_tenant must still
        # fail closed BEFORE taking the lock or writing spine.intake_overflow.
        with mock.patch.dict(damper.ADMISSION, {"unverified_per_window": 0}):
            # Unset app.tenant_id -> ValueError naming app.tenant_id.
            self.store.set_tenant("")
            with self.assertRaises(ValueError) as err_unanchored:
                appeal.submit_appeal(
                    self.conn,
                    tenant_id=T1,
                    by="unset@example.edu",
                    words="Unset GUC un-anchored appeal.",
                    provenance={"source": "member_web", "chain": "direct"},
                )
            self.assertIn("app.tenant_id", str(err_unanchored.exception))

            with self.assertRaises(ValueError) as err_anchored:
                appeal.submit_appeal(
                    self.conn,
                    tenant_id=T1,
                    by=None,
                    words="There is fire in Loop Hall right now.",
                    receipt=signed_receipt,
                    provenance={"source": "member_web", "chain": "direct"},
                )
            self.assertIn("app.tenant_id", str(err_anchored.exception))

            # Mismatched app.tenant_id (T2 while targeting T1) -> ValueError.
            self.store.set_tenant(T2)
            with self.assertRaises(ValueError):
                appeal.submit_appeal(
                    self.conn,
                    tenant_id=T1,
                    by="cross@example.edu",
                    words="Cross-tenant un-anchored appeal.",
                    provenance={"source": "member_web", "chain": "direct"},
                )
            with self.assertRaises(ValueError):
                appeal.submit_appeal(
                    self.conn,
                    tenant_id=T1,
                    by=None,
                    words="There is fire in Loop Hall right now.",
                    receipt=signed_receipt,
                    provenance={"source": "member_web", "chain": "direct"},
                )

        self.store.set_tenant(T1)
        self.assertEqual(self.store.overflow, [])
        self.assertEqual(damper.read_throttle_log(self.conn, tenant_id=T1), [])

    def test_K6_multi_tenant_isolation_keeps_throttle_logs_scoped_per_campus(self):
        """K6. Throttled appeal on T1 never appears in T2's throttle log."""
        self._fill_web_cap(T1)
        out = appeal.submit_appeal(
            self.conn,
            tenant_id=T1,
            by="campus-one@example.edu",
            words="Campus one appeal past cap.",
            where="Campus One Hall",
            when="today",
            provenance={"source": "member_web", "chain": "direct",
                        "time": self.store.now.isoformat()},
        )
        self.assertEqual(out["disposition"], "queued")
        self.assertEqual(len(damper.read_throttle_log(self.conn, tenant_id=T1)), 1)

        self.store.set_tenant(T2)
        self.assertEqual(damper.read_throttle_log(self.conn, tenant_id=T2), [])

    def test_K7_pre_queue_validation_rejects_blank_by_nul_surrogate_and_bad_types(self):
        """K7. Invalid un-anchored `by` or unstorable text is rejected BEFORE
        queuing into `spine.intake_overflow` (zero poisoned rows, zero throttle logs)."""
        self._fill_web_cap(T1)
        bad_cases = [
            ("blank_by_none", dict(by=None, words="Valid appeal body.", where="Hall A", when="today")),
            ("blank_by_spaces", dict(by="   ", words="Valid appeal body.", where="Hall A", when="today")),
            ("nul_in_words", dict(by="a@example.edu", words="Appeal\x00with NUL.", where="Hall A", when="today")),
            ("nul_in_by", dict(by="a\x00@example.edu", words="Valid appeal body.", where="Hall A", when="today")),
            ("nul_in_where", dict(by="a@example.edu", words="Valid appeal body.", where="Hall\x00A", when="today")),
            ("nul_in_when", dict(by="a@example.edu", words="Valid appeal body.", where="Hall A", when="to\x00day")),
            ("surrogate_words", dict(by="a@example.edu", words="Bad \ud800 surrogate.", where="Hall A", when="today")),
            ("non_str_where", dict(by="a@example.edu", words="Valid appeal body.", where=123, when="today")),
            ("non_str_when", dict(by="a@example.edu", words="Valid appeal body.", where="Hall A", when=["now"])),
        ]
        for name, kwargs in bad_cases:
            with self.subTest(case=name):
                with self.assertRaises(ValueError):
                    appeal.submit_appeal(
                        self.conn,
                        tenant_id=T1,
                        provenance={"source": "member_web", "chain": "direct"},
                        **kwargs,
                    )
        self.assertEqual(self.store.overflow, [])
        self.assertEqual(damper.read_throttle_log(self.conn, tenant_id=T1), [])


if __name__ == "__main__":
    unittest.main()
