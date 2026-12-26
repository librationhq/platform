"""Batch 53R offline zero-DB fail-first witnesses for #3209, #3213, #3214.

Covers all 3 defects:
  1. [P1] #3209 — `retention._backfill_missing_clocks()`, `retention.sweep_retention()`,
                  and `worker._retention_clock()`:
                  - Live-connection `psycopg.OperationalError` subclasses
                    (`DeadlockDetected`, `LockNotAvailable`, `QueryCanceled`,
                    `SerializationFailure`) are isolated per backfill row and per slice
                    instead of aborting the sweep via bare `except WORLD: raise`.
                  - `spine.retention_pauses` uses `FOR UPDATE NOWAIT` (never blocks,
                    never silently skips a locked pause to shred a held slice).
                  - `RetentionSweepPartial` preserves all committed counts/details with
                    zero PII, and `worker._retention_clock()` translates it to
                    `worker._Partial` so `beat()["retention"]` keeps committed progress
                    AND `beat()["errors"]["retention"]` records the failure.
                  - Closed connections (`conn.closed`) and fatal non-DB world errors
                    (`OSError`, `MemoryError`, `InterfaceError`) still propagate.
  2. [P1] #3213 — `worker._arm_approved()`:
                  - Uses canonical UUID matching (`btrim(..., E' \t\r\n')` + regex +
                    `::uuid`) on `spine.outbox.payload_ref->>'notice_id'` rather than
                    raw case-sensitive text equality.
                  - Enforces `AND n.correction_event_id IS NULL` AND immutable
                    `NOT COALESCE(s.harm_correction, FALSE)` via tenant+card-scoped
                    `spine.approvals -> spine.impact_snapshots` (excluding `ride_back`
                    approvals).
  3. [P1] #3214 — `restore_reach.open_restore_reach_tasks()`, `worker._sweep()`,
                  and `worker._expire()`:
                  - Per-person `try/except` in `open_restore_reach_tasks()` isolates
                    live-connection transient/row errors so subsequent unreached and
                    high-need members are never starved, raising `RestoreReachPartial`
                    with zero PII while still propagating closed-conn / fatal world errors.
                  - `worker._sweep()` translates `RestoreReachPartial` and generic
                    live-connection errors into `worker._Partial` preserving committed
                    `living_audience` and already-opened tasks.
                  - `worker._expire()` wraps `expire_due_notices()` in `worker._Partial`
                    preserving committed `ride_back` housekeeping results on live
                    connection errors.

Fictional data only (`@example.edu`).
"""
from __future__ import annotations

from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
import json
import logging
import re
from types import SimpleNamespace
import unittest
from unittest.mock import MagicMock, patch

import psycopg

from packages.spine import retention, worker
from packages.spine.notify import restore_reach

T1 = "00000000-0000-4000-8000-000000005310"
CARD_1 = "00000000-0000-4000-8000-0000000053c1"
CARD_2 = "00000000-0000-4000-8000-0000000053c2"
REP_1 = "00000000-0000-4000-8000-0000000053a1"
REP_2 = "00000000-0000-4000-8000-0000000053a2"
DEK_1 = "00000000-0000-4000-8000-0000000053d1"
DEK_2 = "00000000-0000-4000-8000-0000000053d2"
CLK_1 = "00000000-0000-4000-8000-0000000053e1"
CLK_2 = "00000000-0000-4000-8000-0000000053e2"
NOTICE_1 = "00000000-0000-4000-8000-0000000053f1"
NOTICE_2 = "00000000-0000-4000-8000-0000000053f2"
NOTICE_3 = "00000000-0000-4000-8000-0000000053f3"
TASK_1 = "00000000-0000-4000-8000-000000005391"
TASK_3 = "00000000-0000-4000-8000-000000005393"

T0 = datetime(2026, 12, 16, 10, 0, 0, tzinfo=timezone.utc)

LIVE_TRANSIENT_ERRORS = (
    psycopg.errors.DeadlockDetected,
    psycopg.errors.LockNotAvailable,
    psycopg.errors.QueryCanceled,
    psycopg.errors.SerializationFailure,
)


class _ScriptedCursor:
    def __init__(self, handlers, connection=None):
        self.handlers = handlers
        self.connection = connection
        self.executed: list[tuple[str, object]] = []
        self._result: list[tuple] = []
        self.rowcount = 0

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def execute(self, sql, params=None):
        norm = " ".join(str(sql).split())
        self.executed.append((norm, params))
        for predicate, action in self.handlers:
            if predicate(norm, params):
                res = action(norm, params) if callable(action) else action
                self._result = list(res) if res is not None else []
                self.rowcount = len(self._result)
                return
        self._result = []
        self.rowcount = 0

    def fetchone(self):
        return self._result[0] if self._result else None

    def fetchall(self):
        return list(self._result)


class _ScriptedConn:
    def __init__(
        self,
        handlers,
        *,
        autocommit: bool = True,
        isolation_level=None,
        transaction_status=psycopg.pq.TransactionStatus.IDLE,
    ):
        self.handlers = handlers
        self.closed = False
        self.broken = False
        self.autocommit = autocommit
        self.isolation_level = isolation_level
        self.info = SimpleNamespace(transaction_status=transaction_status)
        self.executed: list[tuple[str, object]] = []
        self.tx_depth = 0
        self.tx_committed = 0
        self.tx_rolled_back = 0

    def cursor(self):
        cur = _ScriptedCursor(self.handlers, connection=self)
        orig_exec = cur.execute

        def tracked(sql, params=None):
            orig_exec(sql, params)
            self.executed.append(cur.executed[-1])

        cur.execute = tracked
        return cur

    @contextmanager
    def transaction(self):
        self.tx_depth += 1
        try:
            yield
        except BaseException:
            self.tx_depth -= 1
            self.tx_rolled_back += 1
            raise
        self.tx_depth -= 1
        self.tx_committed += 1


def _retention_base_handlers(tenant: str = T1):
    return [
        (lambda sql, _p: "SHOW transaction_isolation" in sql, [("read committed",)]),
        (lambda sql, _p: "spine.current_tenant()" in sql, [(tenant,)]),
        (lambda sql, _p: "pg_try_advisory_xact_lock" in sql, [(True,)]),
        (lambda sql, _p: "FROM spine.cards WHERE tenant_id" in sql and "FOR SHARE SKIP LOCKED" in sql, [("received", "none")]),
        (lambda sql, _p: "FROM spine.legal_holds" in sql, []),
        (lambda sql, _p: "FROM spine.appeals" in sql, []),
        (lambda sql, _p: "FROM spine.intake_overflow" in sql, [(False,)]),
        (lambda sql, _p: "FROM spine.notices" in sql, []),
        (lambda sql, _p: "SELECT ( EXISTS (" in sql, [(False,)]),
    ]


class Issue3209RetentionLiveConnAndPartialTest(unittest.TestCase):
    """[P1] #3209: live-conn transient error isolation, NOWAIT pauses, RetentionSweepPartial."""

    def test_backfill_isolates_live_conn_transient_operational_errors_and_runs_phase2(self):
        due_t = T0 + timedelta(days=10)
        for exc_cls in LIVE_TRANSIENT_ERRORS:
            with self.subTest(exc_cls=exc_cls.__name__):
                inserted_subjects: list[str] = []

                def on_insert(_sql, params):
                    if params[1] == f"report:{REP_1}":
                        raise exc_cls("secret-member-1@example.edu transient lock error")
                    inserted_subjects.append(params[1])
                    return [(CLK_2,)]

                conn = _ScriptedConn(
                    [
                        (lambda sql, _p: "FROM spine.retention_policies" in sql, [("pol-7d", 7 * 86400)]),
                        (
                            lambda sql, _p: "FROM spine.reports r WHERE r.tenant_id" in sql,
                            [
                                (REP_1, T0, None),
                                (REP_2, T0 + timedelta(seconds=1), None),
                            ],
                        ),
                        (lambda sql, _p: "INSERT INTO spine.retention_clocks" in sql, on_insert),
                        (
                            lambda sql, _p: "SELECT DISTINCT r.card_id" in sql,
                            [(CARD_2, "healthy-member@example.edu")],
                        ),
                        (
                            lambda sql, _p: "SELECT dek_id FROM spine.dek_registry" in sql,
                            [(DEK_2,)],
                        ),
                        (
                            lambda sql, _p: "FROM spine.dek_registry" in sql and "FOR UPDATE SKIP LOCKED" in sql,
                            [(DEK_2, "report_content", None)],
                        ),
                        (
                            lambda sql, _p: "FROM spine.reports r JOIN spine.cards" in sql,
                            [(REP_2, "healthy content", "received", "none")],
                        ),
                        (lambda sql, _p: "SELECT clock_id FROM spine.retention_clocks" in sql, [(CLK_2,)]),
                        (
                            lambda sql, _p: "FROM spine.retention_clocks" in sql and "FOR UPDATE SKIP LOCKED" in sql,
                            [(CLK_2, f"report:{REP_2}", "report_content", "pol-7d", T0, "running")],
                        ),
                        (lambda sql, _p: "FROM spine.retention_pauses" in sql, []),
                    ]
                    + _retention_base_handlers()
                )

                with patch("packages.spine.retention.shred_envelope") as mock_shred:
                    with self.assertRaises(retention.RetentionSweepPartial) as cm:
                        retention.sweep_retention(conn, tenant_id=T1, now=due_t)

                self.assertEqual(inserted_subjects, [f"report:{REP_2}"])
                mock_shred.assert_called_once_with(conn, tenant_id=T1, dek_id=DEK_2)
                rep = cm.exception.report
                self.assertEqual(rep.get("attached"), 1)
                self.assertEqual(rep.get("shredded"), 1)
                self.assertEqual(rep.get("failed_backfills"), 1)
                self.assertEqual(
                    rep.get("backfill_errors"),
                    [{"report_id": REP_1, "error_type": exc_cls.__name__}],
                )
                self.assertNotIn("secret-member-1@example.edu", str(cm.exception))
                self.assertNotIn("secret-member-1@example.edu", json.dumps(rep))

    def test_sweep_isolates_live_conn_transient_operational_errors_per_slice(self):
        due_t = T0 + timedelta(days=10)
        for exc_cls in LIVE_TRANSIENT_ERRORS:
            with self.subTest(exc_cls=exc_cls.__name__):
                shredded_deks: list[str] = []

                def flaky_shred(_conn, *, tenant_id: str, dek_id: str) -> None:
                    if dek_id == DEK_1:
                        raise exc_cls("slice-one-person@example.edu transient contention")
                    shredded_deks.append(dek_id)

                conn = _ScriptedConn(
                    [
                        (lambda sql, _p: "FROM spine.retention_policies" in sql, []),
                        (
                            lambda sql, _p: "SELECT DISTINCT r.card_id" in sql,
                            [
                                (CARD_1, "slice-one-person@example.edu"),
                                (CARD_2, "slice-two-person@example.edu"),
                            ],
                        ),
                        (
                            lambda sql, p: "SELECT dek_id FROM spine.dek_registry" in sql,
                            lambda _s, p: [(DEK_1,)] if p[3] == CARD_1 else [(DEK_2,)],
                        ),
                        (
                            lambda sql, p: "FROM spine.dek_registry" in sql and "FOR UPDATE SKIP LOCKED" in sql,
                            lambda _s, p: [(DEK_1, "report_content", None)]
                            if p[3] == CARD_1
                            else [(DEK_2, "report_content", None)],
                        ),
                        (
                            lambda sql, p: "FROM spine.reports r JOIN spine.cards" in sql,
                            lambda _s, p: [(REP_1, "first", "received", "none")]
                            if p[1] == CARD_1
                            else [(REP_2, "second", "received", "none")],
                        ),
                        (
                            lambda sql, p: "SELECT clock_id FROM spine.retention_clocks" in sql,
                            lambda _s, p: [(CLK_1,)] if f"report:{REP_1}" in p[2] else [(CLK_2,)],
                        ),
                        (
                            lambda sql, p: "FROM spine.retention_clocks" in sql and "FOR UPDATE SKIP LOCKED" in sql,
                            lambda _s, p: [(CLK_1, f"report:{REP_1}", "report_content", "pol-7d", T0, "running")]
                            if f"report:{REP_1}" in p[2]
                            else [(CLK_2, f"report:{REP_2}", "report_content", "pol-7d", T0, "running")],
                        ),
                        (lambda sql, _p: "FROM spine.retention_pauses" in sql, []),
                    ]
                    + _retention_base_handlers()
                )

                with patch("packages.spine.retention.shred_envelope", side_effect=flaky_shred):
                    with self.assertRaises(retention.RetentionSweepPartial) as cm:
                        retention.sweep_retention(conn, tenant_id=T1, now=due_t)

                self.assertEqual(shredded_deks, [DEK_2])
                self.assertEqual(conn.tx_rolled_back, 1)
                rep = cm.exception.report
                self.assertEqual(rep.get("shredded"), 1)
                self.assertEqual(rep.get("failed_slices"), 1)
                self.assertEqual(
                    rep.get("slice_errors"),
                    [{"card_id": CARD_1, "error_type": exc_cls.__name__}],
                )
                self.assertNotIn("slice-one-person@example.edu", str(cm.exception))
                self.assertNotIn("slice-one-person@example.edu", json.dumps(rep))

    def test_retention_pauses_query_uses_for_update_nowait_and_aborts_contended_slice_without_shredding(self):
        due_t = T0 + timedelta(days=10)
        shredded_deks: list[str] = []

        def on_pauses(_sql, params):
            if params[1] == CLK_1:
                raise psycopg.errors.LockNotAvailable("could not obtain lock on row in relation retention_pauses")
            return []

        conn = _ScriptedConn(
            [
                (lambda sql, _p: "FROM spine.retention_policies" in sql, []),
                (
                    lambda sql, _p: "SELECT DISTINCT r.card_id" in sql,
                    [
                        (CARD_1, "held-member@example.edu"),
                        (CARD_2, "due-member@example.edu"),
                    ],
                ),
                (
                    lambda sql, p: "SELECT dek_id FROM spine.dek_registry" in sql,
                    lambda _s, p: [(DEK_1,)] if p[3] == CARD_1 else [(DEK_2,)],
                ),
                (
                    lambda sql, p: "FROM spine.dek_registry" in sql and "FOR UPDATE SKIP LOCKED" in sql,
                    lambda _s, p: [(DEK_1, "report_content", None)]
                    if p[3] == CARD_1
                    else [(DEK_2, "report_content", None)],
                ),
                (
                    lambda sql, p: "FROM spine.reports r JOIN spine.cards" in sql,
                    lambda _s, p: [(REP_1, "held", "received", "none")]
                    if p[1] == CARD_1
                    else [(REP_2, "due", "received", "none")],
                ),
                (
                    lambda sql, p: "SELECT clock_id FROM spine.retention_clocks" in sql,
                    lambda _s, p: [(CLK_1,)] if f"report:{REP_1}" in p[2] else [(CLK_2,)],
                ),
                (
                    lambda sql, p: "FROM spine.retention_clocks" in sql and "FOR UPDATE SKIP LOCKED" in sql,
                    lambda _s, p: [(CLK_1, f"report:{REP_1}", "report_content", "pol-7d", T0, "running")]
                    if f"report:{REP_1}" in p[2]
                    else [(CLK_2, f"report:{REP_2}", "report_content", "pol-7d", T0, "running")],
                ),
                (lambda sql, _p: "FROM spine.retention_pauses" in sql, on_pauses),
            ]
            + _retention_base_handlers()
        )

        with patch(
            "packages.spine.retention.shred_envelope",
            side_effect=lambda _c, *, tenant_id, dek_id: shredded_deks.append(dek_id),
        ):
            with self.assertRaises(retention.RetentionSweepPartial) as cm:
                retention.sweep_retention(conn, tenant_id=T1, now=due_t)

        pause_sqls = [s for s, _ in conn.executed if "FROM spine.retention_pauses" in s]
        self.assertTrue(pause_sqls)
        for sql in pause_sqls:
            self.assertIn("FOR UPDATE NOWAIT", sql)
            self.assertNotIn("SKIP LOCKED", sql)
        self.assertEqual(shredded_deks, [DEK_2])
        self.assertEqual(cm.exception.report.get("failed_slices"), 1)
        self.assertEqual(
            cm.exception.report.get("slice_errors"),
            [{"card_id": CARD_1, "error_type": "LockNotAvailable"}],
        )

    def test_closed_conn_and_fatal_world_errors_still_propagate(self):
        due_t = T0 + timedelta(days=10)
        # (a) OperationalError with conn.closed = True propagates directly
        conn_closed = _ScriptedConn(
            [
                (lambda sql, _p: "FROM spine.retention_policies" in sql, [("pol-7d", 7 * 86400)]),
                (lambda sql, _p: "FROM spine.reports r WHERE r.tenant_id" in sql, [(REP_1, T0, None)]),
                (
                    lambda sql, _p: "INSERT INTO spine.retention_clocks" in sql,
                    lambda _s, _p: (
                        setattr(conn_closed, "closed", True)
                        or (_ for _ in ()).throw(psycopg.OperationalError("server closed the connection"))
                    ),
                ),
            ]
            + _retention_base_handlers()
        )
        with self.assertRaises(psycopg.OperationalError):
            retention.sweep_retention(conn_closed, tenant_id=T1, now=due_t)

        # (b) InterfaceError / OSError / MemoryError propagate even with conn.closed == False
        for fatal_cls in (psycopg.InterfaceError, OSError, MemoryError):
            with self.subTest(fatal_cls=fatal_cls.__name__):
                conn_fatal = _ScriptedConn(
                    [
                        (lambda sql, _p: "FROM spine.retention_policies" in sql, []),
                        (
                            lambda sql, _p: "SELECT DISTINCT r.card_id" in sql,
                            [(CARD_1, "member-a@example.edu")],
                        ),
                        (lambda sql, _p: "SELECT dek_id FROM spine.dek_registry" in sql, [(DEK_1,)]),
                        (
                            lambda sql, _p: "FROM spine.dek_registry" in sql and "FOR UPDATE SKIP LOCKED" in sql,
                            [(DEK_1, "report_content", None)],
                        ),
                        (
                            lambda sql, _p: "FROM spine.reports r JOIN spine.cards" in sql,
                            [(REP_1, "content", "received", "none")],
                        ),
                        (lambda sql, _p: "SELECT clock_id FROM spine.retention_clocks" in sql, [(CLK_1,)]),
                        (
                            lambda sql, _p: "FROM spine.retention_clocks" in sql and "FOR UPDATE SKIP LOCKED" in sql,
                            [(CLK_1, f"report:{REP_1}", "report_content", "pol-7d", T0, "running")],
                        ),
                        (lambda sql, _p: "FROM spine.retention_pauses" in sql, []),
                    ]
                    + _retention_base_handlers()
                )
                with patch(
                    "packages.spine.retention.shred_envelope",
                    side_effect=fatal_cls("simulated fatal world failure"),
                ):
                    with self.assertRaises(fatal_cls):
                        retention.sweep_retention(conn_fatal, tenant_id=T1, now=due_t)

    def test_phase2_candidate_discovery_live_error_preserves_committed_phase1_backfills(self):
        due_t = T0 + timedelta(days=10)
        conn = _ScriptedConn(
            [
                (lambda sql, _p: "FROM spine.retention_policies" in sql, [("pol-7d", 7 * 86400)]),
                (lambda sql, _p: "FROM spine.reports r WHERE r.tenant_id" in sql, [(REP_1, T0, None)]),
                (lambda sql, _p: "INSERT INTO spine.retention_clocks" in sql, [(CLK_1,)]),
                (
                    lambda sql, _p: "SELECT DISTINCT r.card_id" in sql,
                    lambda _s, _p: (_ for _ in ()).throw(
                        psycopg.errors.QueryCanceled("canceling statement due to statement timeout")
                    ),
                ),
            ]
            + _retention_base_handlers()
        )
        with self.assertRaises(retention.RetentionSweepPartial) as cm:
            retention.sweep_retention(conn, tenant_id=T1, now=due_t)
        self.assertEqual(cm.exception.report.get("attached"), 1)
        self.assertIn("QueryCanceled", str(cm.exception))

    def test_worker_retention_clock_translates_partial_into_beat_report_and_error(self):
        partial_report = {
            "attached": 1,
            "shredded": 1,
            "failed_slices": 1,
            "slice_errors": [{"card_id": CARD_1, "error_type": "DeadlockDetected"}],
        }
        partial_exc = retention.RetentionSweepPartial(
            partial_report, "1 retention slice(s) failed (DeadlockDetected)"
        )
        conn = _ScriptedConn([])

        with patch("packages.spine.retention.sweep_retention", side_effect=partial_exc):
            with self.assertRaises(worker._Partial) as cm:
                worker._retention_clock(conn, tenant_id=T1, now=T0)
        self.assertEqual(cm.exception.report, partial_report)
        self.assertIn("DeadlockDetected", str(cm.exception))

        # Verify full beat() preserves BOTH out["retention"] AND out["errors"]["retention"]
        with (
            patch.object(worker, "_handoff", return_value={}),
            patch("packages.spine.page_delivery.beat", return_value={}),
            patch.object(worker, "_expire_serious_event_modes", return_value=[]),
            patch.object(worker, "_expire", return_value={"expired": 0}),
            patch.object(worker, "_sweep", return_value={"opened": 0, "standing": 0, "refused": 0}),
            patch("packages.spine.retention.sweep_retention", side_effect=partial_exc),
            patch.object(worker, "_seal", return_value={"folded": 0, "anchored": 0, "anchoring": "unconfigured"}),
            patch.object(worker, "_draft_work_orders", return_value={"drafted": 0}),
            patch.object(worker, "sweep_stale", return_value={}),
            patch.object(worker, "_appeal_clock", return_value={}),
            patch.object(worker, "_record_request_clock", return_value={}),
            patch.object(worker, "_mark_beat"),
        ):
            beat_out = worker.beat(conn, tenant_id=T1, now=T0)

        self.assertEqual(beat_out["retention"], partial_report)
        self.assertIn("retention", beat_out["errors"])
        self.assertIn("DeadlockDetected", beat_out["errors"]["retention"])


class Issue3213ArmApprovedCanonicalAndSnapshotTest(unittest.TestCase):
    """[P1] #3213: `_arm_approved()` canonical outbox UUID + immutable snapshot confession guard."""

    def test_arm_approved_sql_uses_canonical_outbox_uuid_and_immutable_snapshot_lineage(self):
        conn = _ScriptedConn(
            [
                (lambda sql, _p: "spine.current_tenant()" in sql, [(T1,)]),
            ]
        )
        worker._arm_approved(conn, tenant_id=T1)
        insert_sqls = [s for s, _ in conn.executed if "INSERT INTO spine.outbox" in s]
        self.assertEqual(len(insert_sqls), 1)
        sql = insert_sqls[0]

        # Must NOT rely on raw case-sensitive text equality on outbox payload_ref->>'notice_id'
        self.assertNotIn("o.payload_ref->>'notice_id' = n.notice_id::text", sql)
        self.assertIn("btrim(o.payload_ref->>'notice_id'", sql)
        self.assertIn("::uuid END) = n.notice_id", sql)

        # Must enforce mutable + correction_event_id + immutable snapshot harm_correction guard
        # (#3480: fail closed on non-joining snapshot_id and non-object JSONB artifact)
        self.assertIn("NOT n.harm_correction", sql)
        self.assertIn("n.correction_event_id IS NULL", sql)
        self.assertIn("jsonb_typeof(ap.artifact) = 'object'", sql)
        self.assertIn("NOT (ap.artifact ? 'snapshot_id') AND s.snapshot_id IS NULL", sql)
        self.assertIn("s.snapshot_id IS NOT NULL AND NOT s.harm_correction", sql)

        # Must inner-JOIN spine.approvals (never LEFT JOIN, which would invert
        # polarity on hybrid ride_back or cross-card approvals!) and LEFT JOIN
        # spine.impact_snapshots so legacy empty-artifact approvals still arm.
        self.assertNotIn("LEFT JOIN spine.approvals ap", sql)
        self.assertIn("JOIN spine.approvals ap", sql)
        self.assertIn("ap.tenant_id = n.tenant_id", sql)
        self.assertIn("ap.approval_id = n.approval_id", sql)
        self.assertIn("ap.card_id = n.card_id", sql)
        self.assertIn("? 'ride_back'", sql)
        self.assertIn("LEFT JOIN spine.impact_snapshots s", sql)
        self.assertIn("s.tenant_id = n.tenant_id", sql)
        self.assertIn("s.card_id = n.card_id", sql)
        self.assertIn("btrim(ap.artifact->>'snapshot_id'", sql)

    def test_arm_approved_uuid_regex_matches_non_canonical_spellings_and_rejects_garbage(self):
        # Verify the SQL helpers exist and embed the canonical UUID pattern
        self.assertTrue(hasattr(worker, "_ARM_OUTBOX_NOTICE_UUID"))
        self.assertTrue(hasattr(worker, "_ARM_SNAPSHOT_UUID"))
        pat_match = re.search(r"~[*]\s*'([^']+)'", worker._ARM_OUTBOX_NOTICE_UUID)
        self.assertIsNotNone(pat_match)
        rx = re.compile(pat_match.group(1), re.IGNORECASE)

        base = "00000000-0000-4000-8000-00000000abcd"
        for spelling in (
            base,
            base.upper(),
            f"{{{base}}}",
            f"{{{base.upper()}}}",
            base.replace("-", ""),
            base.replace("-", "").upper(),
            f" \t\r\n{base.upper()}\n\t ",
        ):
            trimmed = spelling.strip(" \t\r\n")
            self.assertIsNotNone(rx.match(trimmed), f"expected match for {spelling!r}")

        for garbage in (
            "",
            "not-a-uuid",
            f"urn:uuid:{base}",
            f"{{{base}",
            f"{base}}}",
        ):
            trimmed = garbage.strip(" \t\r\n")
            self.assertIsNone(rx.match(trimmed), f"expected rejection for {garbage!r}")


class Issue3214RestoreReachAndExpirePartialTest(unittest.TestCase):
    """[P1] #3214: per-person isolation in `open_restore_reach_tasks` + `_Partial` in `_sweep` & `_expire`."""

    def test_open_restore_reach_tasks_isolates_per_person_live_errors_and_serves_later_high_need_member(self):
        unreached_rows = [
            {
                "notice_id": NOTICE_1,
                "member_ref": "member-first@example.edu",
                "reason": "unreached_timeout",
                "high_need": False,
                "refused": None,
            },
            {
                "notice_id": NOTICE_2,
                "member_ref": "member-contended-secret@example.edu",
                "reason": "channel_failed",
                "high_need": False,
                "refused": None,
            },
            {
                "notice_id": NOTICE_3,
                "member_ref": "member-highneed@example.edu",
                "reason": "unreached_timeout",
                "high_need": True,
                "refused": None,
            },
        ]
        for exc_cls in (*LIVE_TRANSIENT_ERRORS, ValueError):
            with self.subTest(exc_cls=exc_cls.__name__):
                staged_members: list[str] = []

                def on_lock(_sql, params):
                    if params[1] == NOTICE_2:
                        raise exc_cls("member-contended-secret@example.edu lock failure")
                    return [(params[1],)]

                def on_insert_task(_sql, params):
                    if params[1] == NOTICE_1:
                        return [(TASK_1,)]
                    return [(TASK_3,)]

                def on_stage(_sql, params):
                    payload = json.loads(params[2])
                    staged_members.append(payload["member_ref"])
                    return []

                conn = _ScriptedConn(
                    [
                        (lambda sql, _p: "spine.current_tenant()" in sql, [(T1,)]),
                        (
                            lambda sql, _p: "SELECT notice_id, card_id FROM spine.notices" in sql,
                            [(NOTICE_1, CARD_1), (NOTICE_2, CARD_2), (NOTICE_3, CARD_2)],
                        ),
                        (lambda sql, _p: "FOR NO KEY UPDATE" in sql, on_lock),
                        (lambda sql, _p: "FROM spine.restore_reach_tasks" in sql, []),
                        (lambda sql, _p: "INSERT INTO spine.restore_reach_tasks" in sql, on_insert_task),
                        (lambda sql, _p: "INSERT INTO spine.event_staging" in sql, on_stage),
                    ]
                )

                with (
                    patch.object(restore_reach.owed, "hold_unheld"),
                    patch.object(restore_reach.owed, "hold", return_value=None),
                    patch.object(restore_reach, "derive_unreached", return_value=unreached_rows),
                    self.assertLogs(restore_reach._LOG.name, level=logging.ERROR) as logs,
                ):
                    with self.assertRaises(restore_reach.RestoreReachPartial) as cm:
                        restore_reach.open_restore_reach_tasks(conn, tenant_id=T1)

                # Person 1 and high-need Person 3 BOTH opened and sealed!
                self.assertEqual(
                    staged_members,
                    ["member-first@example.edu", "member-highneed@example.edu"],
                )
                self.assertEqual(conn.tx_rolled_back, 1)
                self.assertEqual(len(cm.exception.opened), 2)
                self.assertTrue(all(r["opened"] for r in cm.exception.opened))
                self.assertEqual(
                    [r["member_ref"] for r in cm.exception.opened],
                    ["member-first@example.edu", "member-highneed@example.edu"],
                )
                self.assertEqual(cm.exception.failed, 1)
                self.assertEqual(cm.exception.failed_notices, [NOTICE_2])
                # Zero PII in exception sentence or log lines
                self.assertNotIn("member-contended-secret@example.edu", str(cm.exception))
                self.assertNotIn("member-contended-secret@example.edu", "\n".join(logs.output))

    def test_open_restore_reach_tasks_propagates_closed_conn_and_fatal_world_errors(self):
        unreached_rows = [
            {
                "notice_id": NOTICE_1,
                "member_ref": "member-a@example.edu",
                "reason": "unreached_timeout",
                "high_need": False,
                "refused": None,
            },
        ]
        # (a) conn.closed = True alongside OperationalError propagates directly
        conn_closed = _ScriptedConn(
            [
                (lambda sql, _p: "spine.current_tenant()" in sql, [(T1,)]),
                (
                    lambda sql, _p: "SELECT notice_id, card_id FROM spine.notices" in sql,
                    [(NOTICE_1, CARD_1)],
                ),
                (
                    lambda sql, _p: "FOR NO KEY UPDATE" in sql,
                    lambda _s, _p: (
                        setattr(conn_closed, "closed", True)
                        or (_ for _ in ()).throw(psycopg.OperationalError("connection closed"))
                    ),
                ),
            ]
        )
        with (
            patch.object(restore_reach.owed, "hold_unheld"),
            patch.object(restore_reach, "derive_unreached", return_value=unreached_rows),
        ):
            with self.assertRaises(psycopg.OperationalError):
                restore_reach.open_restore_reach_tasks(conn_closed, tenant_id=T1)

        # (b) Fatal non-DB world errors propagate even with conn.closed == False
        for fatal_cls in (psycopg.InterfaceError, OSError, MemoryError):
            with self.subTest(fatal_cls=fatal_cls.__name__):
                conn_fatal = _ScriptedConn(
                    [
                        (lambda sql, _p: "spine.current_tenant()" in sql, [(T1,)]),
                        (
                            lambda sql, _p: "SELECT notice_id, card_id FROM spine.notices" in sql,
                            [(NOTICE_1, CARD_1)],
                        ),
                        (
                            lambda sql, _p: "FOR NO KEY UPDATE" in sql,
                            lambda _s, _p: (_ for _ in ()).throw(fatal_cls("fatal world error")),
                        ),
                    ]
                )
                with (
                    patch.object(restore_reach.owed, "hold_unheld"),
                    patch.object(restore_reach, "derive_unreached", return_value=unreached_rows),
                ):
                    with self.assertRaises(fatal_cls):
                        restore_reach.open_restore_reach_tasks(conn_fatal, tenant_id=T1)

    def test_worker_sweep_preserves_living_audience_and_opened_tasks_on_partial_or_live_error(self):
        conn = _ScriptedConn([])
        living_committed = {"recorded": 1, "parked": 2}
        partial = restore_reach.RestoreReachPartial(
            [
                {"notice_id": NOTICE_1, "member_ref": "m1@example.edu", "opened": True, "refused": None},
                {"notice_id": NOTICE_3, "member_ref": "m3@example.edu", "opened": False, "refused": None},
            ],
            "1 restore-reach task(s) failed to open on 1 notice(s) (LockNotAvailable)",
            failed=1,
            failed_notices=[NOTICE_2],
        )

        # (a) RestoreReachPartial translated to _Partial preserving living_audience + opened + standing + failed
        with (
            patch.object(worker, "observe_standing_notices", return_value=living_committed),
            patch.object(worker, "open_restore_reach_tasks", side_effect=partial),
        ):
            with self.assertRaises(worker._Partial) as cm:
                worker._sweep(conn, tenant_id=T1, now=T0)
        self.assertEqual(cm.exception.report["opened"], 1)
        self.assertEqual(cm.exception.report["standing"], 1)
        self.assertEqual(cm.exception.report["refused"], 0)
        self.assertEqual(cm.exception.report["failed"], 1)
        self.assertEqual(cm.exception.report["living_audience"], living_committed)
        self.assertIn("LockNotAvailable", str(cm.exception))

        # (b) Generic live-conn exception in open_restore_reach_tasks preserves committed living_audience
        with (
            patch.object(worker, "observe_standing_notices", return_value=living_committed),
            patch.object(
                worker,
                "open_restore_reach_tasks",
                side_effect=psycopg.errors.QueryCanceled("statement timeout"),
            ),
        ):
            with self.assertRaises(worker._Partial) as cm_gen:
                worker._sweep(conn, tenant_id=T1, now=T0)
        self.assertEqual(cm_gen.exception.report["living_audience"], living_committed)
        self.assertIn("QueryCanceled", str(cm_gen.exception))

        # (c) Closed connection propagates out of _sweep -> beat() raises OperationalError for reconnect
        conn_dead = _ScriptedConn([])

        def die_on_open(*_a, **_kw):
            conn_dead.closed = True
            raise psycopg.OperationalError("connection closed")

        with (
            patch.object(worker, "observe_standing_notices", return_value=living_committed),
            patch.object(worker, "open_restore_reach_tasks", side_effect=die_on_open),
        ):
            with self.assertRaises(psycopg.OperationalError):
                worker._sweep(conn_dead, tenant_id=T1, now=T0)

    def test_worker_expire_preserves_committed_ride_back_on_live_error_and_re_raises_on_closed_conn(self):
        conn = _ScriptedConn([])
        asks_committed = {"lapsed": 2}

        # (a) Live-conn exception in expire_due_notices preserves committed ride_back in _Partial
        with (
            patch.object(worker.ride_back, "housekeep", return_value=asks_committed),
            patch.object(
                worker,
                "expire_due_notices",
                side_effect=psycopg.errors.QueryCanceled("statement timeout"),
            ),
        ):
            with self.assertRaises(worker._Partial) as cm:
                worker._expire(conn, tenant_id=T1)
        self.assertEqual(cm.exception.report["ride_back"], asks_committed)
        self.assertEqual(cm.exception.report["expired"], 0)
        self.assertIn("QueryCanceled", str(cm.exception))

        # Verify full beat() preserves beat()["lifecycle"]["ride_back"] AND records beat()["errors"]["lifecycle"]
        with (
            patch.object(worker, "_handoff", return_value={}),
            patch("packages.spine.page_delivery.beat", return_value={}),
            patch.object(worker, "_expire_serious_event_modes", return_value=[]),
            patch.object(worker.ride_back, "housekeep", return_value=asks_committed),
            patch.object(
                worker,
                "expire_due_notices",
                side_effect=psycopg.errors.DeadlockDetected("deadlock detected"),
            ),
            patch.object(worker, "_sweep", return_value={"opened": 0, "standing": 0, "refused": 0}),
            patch.object(worker, "_retention_clock", return_value={}),
            patch.object(worker, "_seal", return_value={"folded": 0, "anchored": 0, "anchoring": "unconfigured"}),
            patch.object(worker, "_draft_work_orders", return_value={"drafted": 0}),
            patch.object(worker, "sweep_stale", return_value={}),
            patch.object(worker, "_appeal_clock", return_value={}),
            patch.object(worker, "_record_request_clock", return_value={}),
            patch.object(worker, "_mark_beat"),
        ):
            beat_out = worker.beat(conn, tenant_id=T1, now=T0)
        self.assertEqual(beat_out["lifecycle"]["ride_back"], asks_committed)
        self.assertIn("lifecycle", beat_out["errors"])
        self.assertIn("DeadlockDetected", beat_out["errors"]["lifecycle"])

        # (b) Nothing committed in ride_back -> plain error propagates (no empty _Partial)
        with (
            patch.object(worker.ride_back, "housekeep", return_value={}),
            patch.object(
                worker,
                "expire_due_notices",
                side_effect=psycopg.errors.QueryCanceled("statement timeout"),
            ),
        ):
            with self.assertRaises(psycopg.errors.QueryCanceled):
                worker._expire(conn, tenant_id=T1)

        # (c) Closed connection -> re-raises directly so beat() reconnects
        conn_dead = _ScriptedConn([])

        def die_on_expire(*_a, **_kw):
            conn_dead.closed = True
            raise psycopg.OperationalError("connection closed")

        with (
            patch.object(worker.ride_back, "housekeep", return_value=asks_committed),
            patch.object(worker, "expire_due_notices", side_effect=die_on_expire),
        ):
            with self.assertRaises(psycopg.OperationalError):
                worker._expire(conn_dead, tenant_id=T1)

    def test_magicmock_conn_with_closed_false_not_misclassified_as_broken(self):
        """[P2-1] `MagicMock(closed=False)` exposes a truthy child MagicMock on
        `.broken`; strict `is True` identity must keep live-conn isolation intact
        across retention, restore_reach, worker._expire, and worker._sweep."""
        mock_conn = MagicMock(closed=False)
        # Confirm MagicMock.broken is truthy (the exact trap being guarded against)
        self.assertTrue(bool(mock_conn.broken))
        self.assertIsNot(mock_conn.broken, True)

        # (1) retention._is_fatal_world_error & restore_reach._is_fatal_world_error
        self.assertFalse(
            retention._is_fatal_world_error(
                mock_conn, psycopg.errors.DeadlockDetected("live deadlock")
            )
        )
        self.assertFalse(
            restore_reach._is_fatal_world_error(
                mock_conn, psycopg.errors.LockNotAvailable("live lock timeout")
            )
        )

        # (2) worker._expire: housekeep error stays isolated (not re-raised as broken conn),
        #     and expire_due_notices live error still wraps committed ride_back in _Partial!
        with (
            patch.object(worker.ride_back, "housekeep", side_effect=RuntimeError("transient hk")),
            patch.object(worker, "expire_due_notices", return_value=[]),
        ):
            res = worker._expire(mock_conn, tenant_id=T1)
        self.assertEqual(res["ride_back"], {"errors": [{"code": "housekeeping", "error": "RuntimeError"}]})

        with (
            patch.object(worker.ride_back, "housekeep", return_value={"lapsed": 1}),
            patch.object(
                worker,
                "expire_due_notices",
                side_effect=psycopg.errors.QueryCanceled("statement timeout"),
            ),
        ):
            with self.assertRaises(worker._Partial) as cm_exp:
                worker._expire(mock_conn, tenant_id=T1)
        self.assertEqual(cm_exp.exception.report["ride_back"], {"lapsed": 1})

        # (3) worker._sweep: observe_standing_notices error stays isolated, and
        #     open_restore_reach_tasks live error still wraps living_audience in _Partial!
        with (
            patch.object(worker, "observe_standing_notices", side_effect=RuntimeError("transient obs")),
            patch.object(worker, "open_restore_reach_tasks", return_value=[]),
        ):
            res_sw = worker._sweep(mock_conn, tenant_id=T1, now=T0)
        self.assertEqual(
            res_sw["living_audience"],
            {"errors": [{"notice_id": None, "error": "RuntimeError"}]},
        )

        with (
            patch.object(worker, "observe_standing_notices", return_value={"recorded": 1}),
            patch.object(
                worker,
                "open_restore_reach_tasks",
                side_effect=psycopg.errors.QueryCanceled("statement timeout"),
            ),
        ):
            with self.assertRaises(worker._Partial) as cm_sw:
                worker._sweep(mock_conn, tenant_id=T1, now=T0)
        self.assertEqual(cm_sw.exception.report["living_audience"], {"recorded": 1})


if __name__ == "__main__":
    unittest.main()
