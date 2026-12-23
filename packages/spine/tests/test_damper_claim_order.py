"""Ruling 212 + Ruling 378 — Front-Door Flood Claim Order witnesses.

Ruling 212 (2026-10-01, FD-1):
  "Every other claim goes to the longest-waiting overdue report: the ordinary
  report is claimed in window 3 and the emergency-worded one in window 5, as
  today. Built now as an alternation held in each process's memory, with a
  witness run on several processes; the stored turn follows as a migration and
  is required before the Phase 1 claim."

Ruling 378 (2026-11-12):
  "Distress never yields — The overdue turn is skipped whenever a distress
  text is waiting. Ordinary reports keep their guaranteed share against
  ordinary floods (the case you ruled on); a distress-worded flood can still
  delay them."

Two classes live here:
  1. `DamperClaimOrderOfflineTest`: no-database unit/contract witnesses driving
     `damper.drain_overflow` over a transactional in-memory queue with an
     explicit clock (never wall clock), plus SQL/tenancy-guard contracts.
  2. `DamperClaimOrderLivePgTest`: live PostgreSQL witnesses including a
     multi-process `multiprocessing` witness (`spawn` context, independent
     processes with separate in-process `_OVERDUE_TURN` maps) fulfilling
     Ruling 212's multi-process witness requirement.

Fictional data only (`example.edu`, `555-01xx`).
"""
import contextlib
import copy
import multiprocessing
import os
import pathlib
import sys
import unittest
import uuid
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.intake import damper  # noqa: E402
from packages.spine.intake.intake import PRIORITY_ORDER  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import test_tenancy_guard  # noqa: E402

T1 = db_util.TENANT
T2 = "00000000-0000-4000-8000-000000000002"
BASE_CLOCK = datetime(2026, 11, 15, 12, 0, 0, tzinfo=timezone.utc)


def _make_payload(text: str, *, source_channel: str = "member_web",
                  reporter_ref: str = "member-a@example.edu") -> dict:
    return {
        "source_channel": source_channel,
        "reporter_ref": reporter_ref,
        "verification_tier": "unverified",
        "content_text": text,
        "provenance": {"source": source_channel, "chain": "direct"},
    }


class _FakeOverflowRow:
    __slots__ = ("overflow_id", "tenant_id", "source_channel", "payload",
                 "priority", "enqueued_at", "not_before", "drained_at")

    def __init__(self, *, overflow_id, tenant_id, source_channel, payload,
                 priority, enqueued_at, not_before=None, drained_at=None):
        self.overflow_id = overflow_id
        self.tenant_id = tenant_id
        self.source_channel = source_channel
        self.payload = payload
        self.priority = priority
        self.enqueued_at = enqueued_at
        self.not_before = not_before
        self.drained_at = drained_at


class _FakeCursor:
    def __init__(self, conn):
        self._conn = conn
        self._result = None

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def execute(self, sql, params=None):
        self._conn.executed.append((sql, params))
        distress_sql = getattr(damper, "_CLAIM_DISTRESS_SQL", None)
        lane_sql = getattr(damper, "_CLAIM_OVERDUE_LANE_SQL", None)
        by_id_sql = getattr(damper, "_CLAIM_BY_ID_SQL", None)
        if sql == damper._CLAIM_SQL:
            tenant_id, source_channel = params
            now = self._conn.now
            candidates = [
                r for r in self._conn.rows
                if r.tenant_id == tenant_id
                and r.source_channel == source_channel
                and r.drained_at is None
                and (r.not_before is None or r.not_before <= now)
            ]
            candidates.sort(
                key=lambda r: (PRIORITY_ORDER.index(r.priority),
                               r.enqueued_at, str(r.overflow_id))
            )
            if not candidates:
                self._result = None
            else:
                r = candidates[0]
                self._result = (r.overflow_id, copy.deepcopy(r.payload),
                                r.priority, r.enqueued_at)
        elif distress_sql is not None and sql == distress_sql:
            tenant_id, source_channel = params
            now = self._conn.now
            candidates = [
                r for r in self._conn.rows
                if r.tenant_id == tenant_id
                and r.source_channel == source_channel
                and r.drained_at is None
                and (r.not_before is None or r.not_before <= now)
                and r.priority == "tripwire_lexicon"
            ]
            candidates.sort(key=lambda r: (r.enqueued_at, str(r.overflow_id)))
            if not candidates:
                self._result = None
            else:
                r = candidates[0]
                self._result = (r.overflow_id, copy.deepcopy(r.payload),
                                r.priority, r.enqueued_at)
        elif lane_sql is not None and sql == lane_sql:
            tenant_id, source_channel, lane_rank, overdue_secs = params
            now = self._conn.now
            cutoff = now - timedelta(seconds=overdue_secs)
            candidates = [
                r for r in self._conn.rows
                if r.tenant_id == tenant_id
                and r.source_channel == source_channel
                and r.drained_at is None
                and (r.not_before is None or r.not_before <= now)
                and (PRIORITY_ORDER.index(r.priority) + 1) == lane_rank
                and r.enqueued_at <= cutoff
            ]
            candidates.sort(key=lambda r: (r.enqueued_at, str(r.overflow_id)))
            if not candidates:
                self._result = None
            else:
                r = candidates[0]
                self._result = (r.overflow_id, r.enqueued_at)
        elif by_id_sql is not None and sql == by_id_sql:
            tenant_id, source_channel, overflow_id = params
            now = self._conn.now
            matched = None
            for r in self._conn.rows:
                if (r.tenant_id == tenant_id
                        and r.source_channel == source_channel
                        and r.drained_at is None
                        and (r.not_before is None or r.not_before <= now)
                        and r.overflow_id == overflow_id):
                    matched = (r.overflow_id, copy.deepcopy(r.payload),
                               r.priority, r.enqueued_at)
                    break
            self._result = matched
        elif sql == damper._FINISH_SQL:
            tenant_id, overflow_id = params
            matched = None
            for r in self._conn.rows:
                if (r.tenant_id == tenant_id and r.overflow_id == overflow_id
                        and r.drained_at is None):
                    r.drained_at = self._conn.now
                    r.payload = ({"source_channel": r.source_channel}
                                 if r.source_channel is not None else {})
                    matched = (r.overflow_id,)
                    break
            self._result = matched
        elif sql == "SELECT spine.current_tenant()":
            self._result = (self._conn.session_tenant,)
        elif "INSERT INTO spine.staging_quarantine" in sql:
            self._conn.quarantined.append(params)
            self._result = None
        else:
            raise AssertionError(f"unexpected SQL in fake cursor: {sql!r}")

    def fetchone(self):
        return self._result


class _FakeConn:
    """In-memory transactional stand-in for psycopg connection with an explicit
    clock (`self.now`). Rolls back `rows` and `quarantined` on exception."""

    def __init__(self, now: datetime = BASE_CLOCK, *,
                 session_tenant: str = T1):
        self.now = now
        self.session_tenant = session_tenant
        self.rows: list[_FakeOverflowRow] = []
        self.quarantined: list[tuple] = []
        self.executed: list[tuple] = []

    def add_row(self, *, tenant_id: str = T1,
                source_channel: str = "member_web",
                priority: str = "normal",
                text: str,
                age_seconds: int = 0,
                not_before_offset_seconds: int | None = None,
                overflow_id: uuid.UUID | None = None) -> uuid.UUID:
        oid = overflow_id or uuid.uuid4()
        not_before = (None if not_before_offset_seconds is None
                      else self.now + timedelta(
                          seconds=not_before_offset_seconds))
        self.rows.append(_FakeOverflowRow(
            overflow_id=oid,
            tenant_id=tenant_id,
            source_channel=source_channel,
            payload=_make_payload(text, source_channel=source_channel),
            priority=priority,
            enqueued_at=self.now - timedelta(seconds=age_seconds),
            not_before=not_before,
        ))
        return oid

    def cursor(self):
        return _FakeCursor(self)

    @contextlib.contextmanager
    def transaction(self):
        rows_snap = copy.deepcopy(self.rows)
        quar_snap = copy.deepcopy(self.quarantined)
        try:
            yield
        except BaseException:
            self.rows = rows_snap
            self.quarantined = quar_snap
            raise


class DamperClaimOrderOfflineTest(unittest.TestCase):
    """Offline no-DB unit and contract witnesses for Ruling 212 + Ruling 378."""

    def setUp(self):
        if hasattr(damper, "_reset_claim_turns"):
            damper._reset_claim_turns()

    def tearDown(self):
        if hasattr(damper, "_reset_claim_turns"):
            damper._reset_claim_turns()

    def _drain_with_spy(self, conn, *, tenant_id=T1,
                        source_channel="member_web", limit=20,
                        fail_on=None):
        landed = []

        def fake_intake(_conn, **kw):
            text = kw["content_text"]
            if fail_on is not None and text in fail_on:
                raise fail_on[text]
            rid = str(uuid.uuid4())
            landed.append((text, kw["intake_priority"], kw["arrived_at"]))
            return {"report_id": rid, "card_id": str(uuid.uuid4())}

        with mock.patch.object(damper, "intake_report", side_effect=fake_intake):
            drained = damper.drain_overflow(
                conn, tenant_id=tenant_id, source_channel=source_channel,
                limit=limit)
        return drained, landed

    def test_guaranteed_share_alternates_under_lep_flood_ruling_212(self):
        """Ruling 212 (FD-1): under a sustained fresh LEP flood, every other
        claim goes to the longest-waiting overdue report."""
        conn = _FakeConn(now=BASE_CLOCK)
        # 4 overdue ordinary reports (oldest first: N1=600s .. N4=420s)
        conn.add_row(priority="normal", text="N1", age_seconds=600)
        conn.add_row(priority="normal", text="N2", age_seconds=540)
        conn.add_row(priority="normal", text="N3", age_seconds=480)
        conn.add_row(priority="normal", text="N4", age_seconds=420)
        # 6 fresh LEP reports (not overdue)
        for i in range(1, 7):
            conn.add_row(priority="lep_low_confidence", text=f"L{i}",
                         age_seconds=20 - i)

        drained, landed = self._drain_with_spy(conn, limit=6)
        self.assertEqual(len(drained), 6)
        self.assertEqual(
            [text for text, _prio, _at in landed],
            ["L1", "N1", "L2", "N2", "L3", "N3"],
            "Ruling 212: claim 1 is priority (L1), claim 2 is oldest overdue "
            "(N1), alternating guaranteed share under an LEP flood")
        # Ruling 160 mark & scrub preserved on every drained row
        drained_ids = {uuid.UUID(d["overflow_id"]) for d in drained}
        for row in conn.rows:
            if row.overflow_id in drained_ids:
                self.assertIsNotNone(row.drained_at)
                self.assertEqual(row.payload, {"source_channel": "member_web"})
            else:
                self.assertIsNone(row.drained_at)

    def test_distress_never_yields_and_overdue_turn_resumes_ruling_378(self):
        """Ruling 378: waiting distress (`tripwire_lexicon`) NEVER yields on an
        overdue turn, and the skipped overdue turn is honored immediately once
        distress clears."""
        conn = _FakeConn(now=BASE_CLOCK)
        conn.add_row(priority="normal", text="N_old", age_seconds=900)
        conn.add_row(priority="lep_low_confidence", text="L1", age_seconds=15)
        conn.add_row(priority="lep_low_confidence", text="L2", age_seconds=10)
        conn.add_row(priority="tripwire_lexicon", text="D1", age_seconds=5)
        conn.add_row(priority="tripwire_lexicon", text="D2", age_seconds=4)

        _drained, landed = self._drain_with_spy(conn, limit=5)
        self.assertEqual(
            [text for text, _prio, _at in landed],
            ["D1", "D2", "N_old", "L1", "L2"],
            "Ruling 378: D2 must preempt the overdue turn, and N_old must "
            "claim immediately on turn 3 once distress clears")

        # Also check an overdue distress row younger than an overdue normal row
        # when entering directly on an overdue turn.
        conn2 = _FakeConn(now=BASE_CLOCK)
        conn2.add_row(priority="lep_low_confidence", text="Seed", age_seconds=10)
        self._drain_with_spy(conn2, limit=1)  # advances turn to overdue=True
        conn2.add_row(priority="normal", text="N_very_old", age_seconds=1800)
        conn2.add_row(priority="tripwire_lexicon", text="D_overdue",
                      age_seconds=120)
        conn2.add_row(priority="lep_low_confidence", text="L_fresh",
                      age_seconds=5)

        _drained2, landed2 = self._drain_with_spy(conn2, limit=3)
        self.assertEqual(
            [text for text, _prio, _at in landed2],
            ["D_overdue", "N_very_old", "L_fresh"],
            "Ruling 378: even when both are overdue, distress claims first "
            "and preserves the overdue turn for N_very_old next")

    def test_fresh_non_overdue_rows_keep_strict_priority_order(self):
        """When nothing is overdue (age < OVERDUE_SECONDS), fallback to
        `_CLAIM_SQL` preserves strict priority order, and once the clock
        crosses OVERDUE_SECONDS the preserved overdue turn takes effect."""
        conn = _FakeConn(now=BASE_CLOCK)
        conn.add_row(priority="normal", text="N1", age_seconds=59)
        conn.add_row(priority="normal", text="N2", age_seconds=20)
        conn.add_row(priority="lep_low_confidence", text="L1", age_seconds=10)
        conn.add_row(priority="lep_low_confidence", text="L2", age_seconds=5)
        conn.add_row(priority="tripwire_lexicon", text="D1", age_seconds=1)

        _drained, landed = self._drain_with_spy(conn, limit=5)
        self.assertEqual(
            [text for text, _prio, _at in landed],
            ["D1", "L1", "L2", "N1", "N2"],
            "fresh rows (even at 59s < 60s) must keep strict priority order")

        # Clock-advance check: after fallback on fresh rows, turn stays True;
        # the moment a waiting normal row reaches exact age 60s, the next
        # claim honors the overdue turn ahead of fresh LEP rows.
        conn2 = _FakeConn(now=BASE_CLOCK)
        conn2.add_row(priority="lep_low_confidence", text="L1", age_seconds=10)
        conn2.add_row(priority="lep_low_confidence", text="L2", age_seconds=9)
        conn2.add_row(priority="normal", text="N_waiting", age_seconds=55)
        _d1, l1 = self._drain_with_spy(conn2, limit=2)
        self.assertEqual([t for t, _, _ in l1], ["L1", "L2"])

        conn2.now = BASE_CLOCK + timedelta(seconds=5)  # N_waiting is now 60s
        conn2.add_row(priority="lep_low_confidence", text="L3", age_seconds=1)
        _d2, l2 = self._drain_with_spy(conn2, limit=2)
        self.assertEqual(
            [t for t, _, _ in l2], ["N_waiting", "L3"],
            "once N_waiting crosses OVERDUE_SECONDS (60s), the preserved "
            "overdue turn claims it ahead of fresh LEP")

    def test_overdue_turn_skips_deferred_rows_until_not_before(self):
        """Burst-deferred rows (`not_before > now`) are never prematurely
        claimed by overdue-turn probes even if their `enqueued_at` is old."""
        conn = _FakeConn(now=BASE_CLOCK)
        conn.add_row(priority="lep_low_confidence", text="L1", age_seconds=10)
        conn.add_row(priority="lep_low_confidence", text="L2", age_seconds=5)
        conn.add_row(priority="normal", text="N_deferred", age_seconds=600,
                     not_before_offset_seconds=300)
        conn.add_row(priority="normal", text="N_ready", age_seconds=180)

        _drained, landed = self._drain_with_spy(conn, limit=4)
        self.assertEqual(
            [t for t, _, _ in landed], ["L1", "N_ready", "L2"],
            "overdue turn must claim N_ready ahead of L2 while leaving "
            "N_deferred queued until not_before <= now")
        still_active = [r for r in conn.rows if r.drained_at is None]
        self.assertEqual(len(still_active), 1)
        self.assertEqual(still_active[0].payload["content_text"], "N_deferred")

    def test_turn_state_is_isolated_per_tenant_and_channel(self):
        """`_OVERDUE_TURN` is keyed by `(tenant_id, source_channel)`: draining
        one channel or tenant must never flip another's turn."""
        conn = _FakeConn(now=BASE_CLOCK)
        # Advance (T1, member_web) by 1 priority claim -> next turn is overdue
        conn.add_row(tenant_id=T1, source_channel="member_web",
                     priority="lep_low_confidence", text="W_L1", age_seconds=10)
        conn.add_row(tenant_id=T1, source_channel="member_web",
                     priority="lep_low_confidence", text="W_L2", age_seconds=5)
        conn.add_row(tenant_id=T1, source_channel="member_web",
                     priority="normal", text="W_N_old", age_seconds=300)

        # (T1, member_sms) and (T2, member_web) have fresh LEP + overdue normal
        conn.add_row(tenant_id=T1, source_channel="member_sms",
                     priority="lep_low_confidence", text="S_L1", age_seconds=5)
        conn.add_row(tenant_id=T1, source_channel="member_sms",
                     priority="normal", text="S_N_old", age_seconds=300)
        conn.add_row(tenant_id=T2, source_channel="member_web",
                     priority="lep_low_confidence", text="T2_L1", age_seconds=5)
        conn.add_row(tenant_id=T2, source_channel="member_web",
                     priority="normal", text="T2_N_old", age_seconds=300)

        _, l_web1 = self._drain_with_spy(conn, tenant_id=T1,
                                         source_channel="member_web", limit=1)
        self.assertEqual([t for t, _, _ in l_web1], ["W_L1"])

        # Different channel on same tenant still starts on priority turn
        _, l_sms = self._drain_with_spy(conn, tenant_id=T1,
                                        source_channel="member_sms", limit=2)
        self.assertEqual([t for t, _, _ in l_sms], ["S_L1", "S_N_old"])

        # Different tenant on same channel still starts on priority turn
        conn.session_tenant = T2
        _, l_t2 = self._drain_with_spy(conn, tenant_id=T2,
                                       source_channel="member_web", limit=2)
        self.assertEqual([t for t, _, _ in l_t2], ["T2_L1", "T2_N_old"])

        # Original (T1, member_web) STILL holds its overdue turn
        conn.session_tenant = T1
        _, l_web2 = self._drain_with_spy(conn, tenant_id=T1,
                                         source_channel="member_web", limit=2)
        self.assertEqual([t for t, _, _ in l_web2], ["W_N_old", "W_L2"])

    def test_empty_drain_and_rollback_errors_preserve_turn(self):
        """Empty queue drains, WORLD errors, MISSING_RIGHT errors, and poison
        dead-letters must never drop or invert a pending overdue turn."""
        conn = _FakeConn(now=BASE_CLOCK)
        conn.add_row(priority="lep_low_confidence", text="Seed", age_seconds=5)
        self._drain_with_spy(conn, limit=1)  # turn is now overdue=True

        # 1. Empty queue drain must not flip the turn
        d_empty, _ = self._drain_with_spy(conn, limit=5)
        self.assertEqual(d_empty, [])

        # 2. WORLD error rolls back row and preserves overdue=True
        conn.add_row(priority="normal", text="N_old", age_seconds=600)
        conn.add_row(priority="lep_low_confidence", text="L1", age_seconds=5)
        with self.assertRaises(psycopg.OperationalError):
            self._drain_with_spy(
                conn, limit=2,
                fail_on={"N_old": psycopg.OperationalError("lock timeout")})
        self.assertEqual(conn.quarantined, [])
        self.assertEqual(sum(1 for r in conn.rows if r.drained_at is None), 2)

        # 3. MISSING_RIGHT error rolls back row and preserves overdue=True
        with self.assertRaises(psycopg.errors.InsufficientPrivilege):
            self._drain_with_spy(
                conn, limit=2,
                fail_on={"N_old": psycopg.errors.InsufficientPrivilege("42501")})
        self.assertEqual(conn.quarantined, [])
        self.assertEqual(sum(1 for r in conn.rows if r.drained_at is None), 2)

        # 4. Recovery: overdue turn is still honored -> N_old before L1
        _, landed = self._drain_with_spy(conn, limit=2)
        self.assertEqual([t for t, _, _ in landed], ["N_old", "L1"])

        # 5. Poison row on an overdue turn is quarantined without consuming
        #    the overdue turn from the next healthy overdue row.
        conn2 = _FakeConn(now=BASE_CLOCK)
        damper._reset_claim_turns()
        conn2.add_row(priority="lep_low_confidence", text="Seed", age_seconds=5)
        self._drain_with_spy(conn2, limit=1)  # overdue=True
        conn2.add_row(priority="normal", text="N_poison", age_seconds=900)
        conn2.add_row(priority="normal", text="N_healthy", age_seconds=600)
        conn2.add_row(priority="lep_low_confidence", text="L_fresh",
                      age_seconds=5)
        _, landed2 = self._drain_with_spy(
            conn2, limit=3, fail_on={"N_poison": ValueError("bad payload")})
        self.assertEqual(len(conn2.quarantined), 1)
        self.assertEqual(
            [t for t, _, _ in landed2], ["N_healthy", "L_fresh"],
            "a quarantined poison row must not consume the overdue turn")

    def test_overdue_claim_sql_and_constants_contract(self):
        """Static SQL, eviction, & tenancy-guard contracts for Ruling 212 + 378.

        Note: `OVERDUE_SECONDS` is captured at import time from
        `ADMISSION["window_seconds"]`.
        """
        self.assertEqual(damper.OVERDUE_SECONDS,
                         damper.ADMISSION["window_seconds"])
        self.assertEqual(damper.OVERDUE_SECONDS, 60)

        # Idle False entries must be evicted from `_OVERDUE_TURN` so retired
        # tenant/channel keys do not accumulate in process memory.
        damper._set_overdue_turn(T1, "member_web", True)
        self.assertIn((T1, "member_web"), damper._OVERDUE_TURN)
        damper._set_overdue_turn(T1, "member_web", False)
        self.assertNotIn((T1, "member_web"), damper._OVERDUE_TURN)

        law_expr = (
            "array_position("
            "ARRAY['tripwire_lexicon','lep_low_confidence','normal']::text[], "
            "priority)"
        )
        for name, sql, extra in (
            ("_CLAIM_DISTRESS_SQL", damper._CLAIM_DISTRESS_SQL,
             (f"{law_expr} = 1", f"ORDER BY {law_expr}, enqueued_at")),
            ("_CLAIM_OVERDUE_LANE_SQL", damper._CLAIM_OVERDUE_LANE_SQL,
             (f"{law_expr} = %s", "make_interval(secs => %s)",
              f"ORDER BY {law_expr}, enqueued_at")),
            ("_CLAIM_BY_ID_SQL", damper._CLAIM_BY_ID_SQL,
             ("overflow_id = %s",)),
        ):
            for required in (
                "tenant_id = %s",
                "source_channel = %s",
                damper.ACTIVE,
                "not_before IS NULL OR not_before <= now()",
                "LIMIT 1 FOR UPDATE SKIP LOCKED",
                *extra,
            ):
                self.assertIn(required, sql,
                              f"{name} missing required clause: {required}")
            self.assertNotIn("CASE WHEN", sql,
                             f"{name} must not use unindexed CASE ordering")

        # _CLAIM_SQL remains untouched so test_claim_order_matches_the_law holds
        self.assertIn(
            "ARRAY['tripwire_lexicon','lep_low_confidence','normal']::text[]",
            damper._CLAIM_SQL)

        # Tenancy guard static check: zero unscoped statements in damper.py
        damper_path = pathlib.Path(damper.__file__).resolve()
        src = damper_path.read_text(encoding="utf-8")
        self.assertEqual(
            test_tenancy_guard._unscoped_statements(
                src, "packages/spine/intake/damper.py"),
            [],
            "damper.py must have zero unscoped tenant-table statements")


def _mp_drain_worker(dsn: str, tenant_id: str, source_channel: str,
                     batch_limit: int, drain_all: bool,
                     barrier, out_queue) -> None:
    """Top-level spawn-safe worker running `damper.drain_overflow` in its own
    OS process with its own process-local `_OVERDUE_TURN` state."""
    conn = psycopg.connect(dsn, autocommit=True)
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (tenant_id,))
        barrier.wait(timeout=20)
        claimed = []
        if drain_all:
            while True:
                got = damper.drain_overflow(
                    conn, tenant_id=tenant_id,
                    source_channel=source_channel, limit=batch_limit)
                if not got:
                    break
                claimed.extend(got)
        else:
            claimed = damper.drain_overflow(
                conn, tenant_id=tenant_id,
                source_channel=source_channel, limit=batch_limit)
        out_queue.put(("ok", os.getpid(), claimed))
    except BaseException as exc:
        out_queue.put(("err", os.getpid(), repr(exc)))
        raise
    finally:
        conn.close()


class DamperClaimOrderLivePgTest(unittest.TestCase):
    """Live PostgreSQL witnesses (including multi-process `spawn` drainers)
    for Ruling 212 (FD-1) and Ruling 378."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def setUp(self):
        damper._reset_claim_turns()
        with self.conn.cursor() as cur:
            cur.execute("DELETE FROM intake_meta.content_keys")
            cur.execute("DELETE FROM spine.intake_overflow")
            cur.execute("DELETE FROM spine.staging_quarantine")
            cur.execute("DELETE FROM spine.reports")
            cur.execute("DELETE FROM spine.dek_registry")
            tenants = cur.execute(
                "SELECT DISTINCT tenant_id FROM spine.cards").fetchall()
            try:
                for (tenant,) in tenants:
                    cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                                (str(tenant),))
                    cur.execute("DELETE FROM spine.cards WHERE tenant_id=%s",
                                (tenant,))
            finally:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                            (T1,))

    def tearDown(self):
        damper._reset_claim_turns()

    def _q(self, sql, *params):
        with self.conn.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchall()

    def _submit(self, text: str, *, ref: str = "member-a@example.edu",
                source_channel: str = "member_web"):
        return damper.submit_report(
            self.conn, tenant_id=T1, source_channel=source_channel,
            reporter_ref=ref, verification_tier="unverified",
            content_text=text,
            provenance={"source": source_channel, "chain": "direct"})

    def _fill_cap(self, *, source_channel: str = "member_web"):
        cap = damper.ADMISSION["unverified_per_window"]
        for i in range(cap):
            out = self._submit(f"Window filler report number {i}.",
                               ref=f"filler-{i}@example.edu",
                               source_channel=source_channel)
            self.assertEqual(out["disposition"], "admitted")

    def test_multiprocess_guaranteed_share_under_lep_flood_ruling_212(self):
        """Ruling 212 multi-process witness: two independent spawned OS
        processes draining concurrently against a sustained LEP flood claim
        every overdue ordinary report within the guaranteed share with zero
        double-landing and full Ruling 160 word scrubbing."""
        self._fill_cap()
        # 4 overdue ordinary reports
        normal_ids = []
        for idx, mins in enumerate((10, 9, 8, 7), start=1):
            text = f"The ordinary hallway latch on floor {idx} is loose."
            self.assertEqual(damper.priority_of(text), "normal")
            out = self._submit(text, ref=f"ord-{idx}@example.edu")
            self.assertEqual(out["disposition"], "overflowed")
            oid = out["overflow_id"]
            normal_ids.append(oid)
            with self.conn.cursor() as cur:
                cur.execute(
                    "UPDATE spine.intake_overflow "
                    "SET enqueued_at = now() - make_interval(mins => %s) "
                    "WHERE tenant_id = %s AND overflow_id = %s",
                    (mins, T1, oid))

        # 12 fresh LEP reports (not overdue)
        for idx in range(1, 13):
            text = (f"El grifo del baño del piso {idx} gotea mucho desde "
                    "esta mañana.")
            self.assertEqual(damper.priority_of(text), "lep_low_confidence")
            out = self._submit(text, ref=f"lep-{idx}@example.edu")
            self.assertEqual(out["disposition"], "overflowed")

        ctx = multiprocessing.get_context("spawn")
        barrier = ctx.Barrier(2)
        out_q = ctx.Queue()
        procs = [
            ctx.Process(
                target=_mp_drain_worker,
                args=(db_util.DSN, T1, "member_web", 4, False, barrier, out_q),
            )
            for _ in range(2)
        ]
        for p in procs:
            p.start()
        results = [out_q.get(timeout=30) for _ in procs]
        for p in procs:
            p.join(timeout=30)
            self.assertEqual(p.exitcode, 0, f"worker process exited {p.exitcode}")

        pids = set()
        all_claimed = []
        for status, pid, payload in results:
            self.assertEqual(status, "ok", payload)
            pids.add(pid)
            all_claimed.extend(payload)

        self.assertEqual(len(pids), 2, "must run across two distinct OS PIDs")
        self.assertNotIn(os.getpid(), pids)
        self.assertEqual(len(all_claimed), 8,
                         "two processes draining limit=4 must claim 8 rows")
        claimed_oids = [d["overflow_id"] for d in all_claimed]
        self.assertEqual(len(set(claimed_oids)), 8,
                         "zero double-landing across concurrent processes")
        # All 4 overdue ordinary reports must land within those 8 claims
        # despite 12 fresh LEP reports waiting in the queue.
        self.assertTrue(
            set(normal_ids).issubset(set(claimed_oids)),
            "Ruling 212: every overdue ordinary report must be claimed in its "
            "guaranteed share across multi-process drainers")
        self.assertEqual(
            sum(1 for d in all_claimed if d["priority"] == "normal"), 4)
        self.assertEqual(
            sum(1 for d in all_claimed if d["priority"] == "lep_low_confidence"),
            4)
        # 8 fresh LEP reports still waiting; 8 drained rows marked & scrubbed
        self.assertEqual(
            self._q("SELECT count(*) FROM spine.intake_overflow WHERE "
                    + damper.ACTIVE)[0][0], 8)
        scrubbed = self._q(
            "SELECT payload FROM spine.intake_overflow "
            "WHERE drained_at IS NOT NULL")
        self.assertEqual(len(scrubbed), 8)
        for (payload,) in scrubbed:
            self.assertEqual(payload, {"source_channel": "member_web"})
        dupes = self._q(
            "SELECT content_text, count(*) FROM spine.reports "
            "GROUP BY content_text HAVING count(*) > 1")
        self.assertEqual(dupes, [])

    def test_distress_never_yields_under_live_pg_ruling_378(self):
        """Ruling 378 live PostgreSQL witness: waiting `tripwire_lexicon`
        distress rows never yield on an overdue turn, and the skipped overdue
        turn resumes immediately once distress clears."""
        self._fill_cap()

        overdue_1 = "The ordinary bench near the east lawn has a loose bolt."
        overdue_2 = "The ordinary handrail on the south path needs tightening."
        for text, mins, ref in (
            (overdue_1, 15, "ord-1@example.edu"),
            (overdue_2, 10, "ord-2@example.edu"),
        ):
            self.assertEqual(damper.priority_of(text), "normal")
            out = self._submit(text, ref=ref)
            self.assertEqual(out["disposition"], "overflowed")
            with self.conn.cursor() as cur:
                cur.execute(
                    "UPDATE spine.intake_overflow "
                    "SET enqueued_at = now() - make_interval(mins => %s) "
                    "WHERE tenant_id = %s AND overflow_id = %s",
                    (mins, T1, out["overflow_id"]))

        for idx in range(1, 4):
            lep = f"La puerta del edificio {idx} no cierra bien esta tarde."
            self.assertEqual(damper.priority_of(lep), "lep_low_confidence")
            self.assertEqual(
                self._submit(lep, ref=f"lep-{idx}@example.edu")["disposition"],
                "overflowed")

        for idx, distress in enumerate((
            "There is a fire in the west stairwell.",
            "There is smoke filling the fourth floor corridor.",
        ), start=1):
            self.assertEqual(damper.priority_of(distress), "tripwire_lexicon")
            self.assertEqual(
                self._submit(distress, ref=f"distress-{idx}@example.edu")[
                    "disposition"],
                "overflowed")

        drained = damper.drain_overflow(
            self.conn, tenant_id=T1, source_channel="member_web", limit=5)
        self.assertEqual(
            [d["priority"] for d in drained],
            ["tripwire_lexicon", "tripwire_lexicon", "normal",
             "lep_low_confidence", "normal"],
            "Ruling 378 + 212: both distress rows must claim first without "
            "yielding, then the oldest overdue normal row claims immediately "
            "on turn 3, then priority LEP on turn 4, then second overdue "
            "normal row on turn 5")
        # Verify oldest overdue normal landed before younger overdue normal
        texts = [
            self._q("SELECT content_text FROM spine.reports WHERE report_id=%s",
                    d["report_id"])[0][0]
            for d in drained if d["priority"] == "normal"
        ]
        self.assertEqual(texts, [overdue_1, overdue_2])

    def test_fresh_queue_preserves_priority_order_under_live_pg(self):
        """With no overdue rows, live PostgreSQL draining keeps pure W5-P2
        priority order (tripwire -> lep -> normal)."""
        self._fill_cap()
        for text, expected, ref in (
            ("The ordinary door latch in room four is sticking.", "normal",
             "n1@example.edu"),
            ("The ordinary lamp outside the library flickers.", "normal",
             "n2@example.edu"),
            ("El grifo del baño del primer piso gotea mucho.",
             "lep_low_confidence", "l1@example.edu"),
            ("La ventana del salón dos está rota desde ayer.",
             "lep_low_confidence", "l2@example.edu"),
            ("There is a fire in the north laboratory hallway.",
             "tripwire_lexicon", "d1@example.edu"),
        ):
            self.assertEqual(damper.priority_of(text), expected)
            self.assertEqual(
                self._submit(text, ref=ref)["disposition"], "overflowed")

        drained = damper.drain_overflow(
            self.conn, tenant_id=T1, source_channel="member_web", limit=5)
        self.assertEqual(
            [d["priority"] for d in drained],
            ["tripwire_lexicon", "lep_low_confidence", "lep_low_confidence",
             "normal", "normal"])

    def test_multiprocess_full_drain_leaves_zero_duplicates_and_scrubs(self):
        """Three concurrent spawned processes draining a mixed overdue + LEP +
        distress queue leave zero active rows, zero duplicates, and scrubbed
        payloads (Ruling 160)."""
        self._fill_cap()
        for idx in range(1, 5):
            text = f"The ordinary stairwell railing on level {idx} is loose."
            out = self._submit(text, ref=f"ord-full-{idx}@example.edu")
            self.assertEqual(out["disposition"], "overflowed")
            with self.conn.cursor() as cur:
                cur.execute(
                    "UPDATE spine.intake_overflow "
                    "SET enqueued_at = now() - interval '5 minutes' "
                    "WHERE tenant_id = %s AND overflow_id = %s",
                    (T1, out["overflow_id"]))
        for idx in range(1, 5):
            lep = f"El elevador del edificio norte número {idx} está detenido."
            self.assertEqual(
                self._submit(lep, ref=f"lep-full-{idx}@example.edu")[
                    "disposition"],
                "overflowed")
        for idx, distress in enumerate((
            "There is a fire near the south loading dock.",
            "There is gas smell in the basement utility room.",
        ), start=1):
            self.assertEqual(damper.priority_of(distress), "tripwire_lexicon")
            self.assertEqual(
                self._submit(distress, ref=f"dist-full-{idx}@example.edu")[
                    "disposition"],
                "overflowed")

        ctx = multiprocessing.get_context("spawn")
        barrier = ctx.Barrier(3)
        out_q = ctx.Queue()
        procs = [
            ctx.Process(
                target=_mp_drain_worker,
                args=(db_util.DSN, T1, "member_web", 2, True, barrier, out_q),
            )
            for _ in range(3)
        ]
        for p in procs:
            p.start()
        results = [out_q.get(timeout=30) for _ in procs]
        for p in procs:
            p.join(timeout=30)
            self.assertEqual(p.exitcode, 0, f"worker process exited {p.exitcode}")

        all_claimed = []
        for status, _pid, payload in results:
            self.assertEqual(status, "ok", payload)
            all_claimed.extend(payload)

        self.assertEqual(len(all_claimed), 10)
        self.assertEqual(len({d["overflow_id"] for d in all_claimed}), 10)
        self.assertEqual(
            self._q("SELECT count(*) FROM spine.intake_overflow WHERE "
                    + damper.ACTIVE)[0][0], 0)
        rows = self._q(
            "SELECT drained_at IS NOT NULL, payload FROM spine.intake_overflow")
        self.assertEqual(len(rows), 10)
        for is_done, payload in rows:
            self.assertTrue(is_done)
            self.assertEqual(payload, {"source_channel": "member_web"})
        dupes = self._q(
            "SELECT content_text, count(*) FROM spine.reports "
            "GROUP BY content_text HAVING count(*) > 1")
        self.assertEqual(dupes, [])

    def test_overdue_claim_probes_are_indexed_at_flood_scale(self):
        """Flood-scale PG18 `EXPLAIN (ANALYZE, FORMAT JSON)` witness: every
        overdue-turn probe rides 0141's `intake_overflow_waiting_claim_by_channel`
        (or PK for `_CLAIM_BY_ID_SQL`) with zero Seq Scan, zero Sort, and zero
        filter removals over done rows."""
        import json

        def _walk_nodes(node):
            yield node
            for child in node.get("Plans") or ():
                yield from _walk_nodes(child)

        def _explain(sql, params):
            with self.conn.cursor() as cur:
                cur.execute("EXPLAIN (ANALYZE, FORMAT JSON) " + sql, params)
                return cur.fetchone()[0][0]

        with self.conn.cursor() as cur:
            # 5,000 active fresh LEP + normal rows (2,500 each)
            cur.execute(
                "INSERT INTO spine.intake_overflow "
                "(tenant_id, payload, priority, enqueued_at) "
                "SELECT %s, jsonb_build_object("
                "  'source_channel', 'member_web',"
                "  'reporter_ref', 'flood-' || g || '@example.edu',"
                "  'verification_tier', 'unverified',"
                "  'content_text', 'Fresh flood report ' || g,"
                "  'provenance', jsonb_build_object("
                "    'source', 'member_web', 'chain', 'direct')), "
                "CASE WHEN g %% 2 = 0 THEN 'lep_low_confidence' ELSE 'normal' END, "
                "now() - make_interval(secs => (g %% 30)) "
                "FROM generate_series(1, 5000) g",
                (T1,))
            # 5,000 done rows (marked & scrubbed per Ruling 160)
            cur.execute(
                "INSERT INTO spine.intake_overflow "
                "(tenant_id, payload, priority, enqueued_at, drained_at) "
                "SELECT %s, jsonb_build_object('source_channel', 'member_web'), "
                "CASE WHEN g %% 2 = 0 THEN 'lep_low_confidence' ELSE 'normal' END, "
                "now() - interval '2 hours', now() - interval '1 hour' "
                "FROM generate_series(1, 5000) g",
                (T1,))
            # One overdue normal row so we also verify the hit path + PK lock
            cur.execute(
                "INSERT INTO spine.intake_overflow "
                "(tenant_id, payload, priority, enqueued_at) "
                "VALUES (%s, jsonb_build_object("
                "  'source_channel', 'member_web',"
                "  'reporter_ref', 'overdue@example.edu',"
                "  'verification_tier', 'unverified',"
                "  'content_text', 'Overdue ordinary report.',"
                "  'provenance', jsonb_build_object("
                "    'source', 'member_web', 'chain', 'direct')), "
                "'normal', now() - interval '10 minutes') "
                "RETURNING overflow_id",
                (T1,))
            overdue_id = cur.fetchone()[0]
            cur.execute("ANALYZE spine.intake_overflow")

        checks = (
            ("distress", damper._CLAIM_DISTRESS_SQL, (T1, "member_web"),
             "intake_overflow_waiting_claim_by_channel"),
            ("lane2_miss", damper._CLAIM_OVERDUE_LANE_SQL,
             (T1, "member_web", 2, damper.OVERDUE_SECONDS),
             "intake_overflow_waiting_claim_by_channel"),
            ("lane3_hit", damper._CLAIM_OVERDUE_LANE_SQL,
             (T1, "member_web", 3, damper.OVERDUE_SECONDS),
             "intake_overflow_waiting_claim_by_channel"),
            ("by_id", damper._CLAIM_BY_ID_SQL,
             (T1, "member_web", overdue_id),
             "intake_overflow_pkey"),
        )
        summaries = []
        for label, sql, params, expected_idx in checks:
            doc = _explain(sql, params)
            nodes = list(_walk_nodes(doc["Plan"]))
            node_types = [n.get("Node Type") for n in nodes]
            indexes = [n.get("Index Name") for n in nodes if n.get("Index Name")]
            removed = sum(n.get("Rows Removed by Filter", 0) for n in nodes)
            exec_ms = doc.get("Execution Time", -1.0)
            summaries.append(
                f"{label}: idx={indexes} types={node_types} "
                f"removed={removed} exec_ms={exec_ms:.3f}"
            )
            self.assertNotIn(
                "Seq Scan", node_types,
                f"{label} fell back to Seq Scan:\n{json.dumps(doc, indent=2)}")
            self.assertNotIn(
                "Sort", node_types,
                f"{label} sorted queue rows:\n{json.dumps(doc, indent=2)}")
            self.assertIn(
                expected_idx, indexes,
                f"{label} did not use {expected_idx}:\n"
                f"{json.dumps(doc, indent=2)}")
            self.assertEqual(
                removed, 0,
                f"{label} filtered rows instead of using index cond:\n"
                f"{json.dumps(doc, indent=2)}")
        # Make plan summary visible in test output when run verbosely / logged.
        print("EXPLAIN_SUMMARY:", " | ".join(summaries))


if __name__ == "__main__":
    unittest.main()
