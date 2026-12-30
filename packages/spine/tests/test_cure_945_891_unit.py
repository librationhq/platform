"""Fail-first zero-DB unit witnesses for standing marks #945 and #891.

Zero database, zero sleeps, fictional data only (`@example.edu`, `555-01xx`).

Failure modes covered:
  - #945 (`worker.py`, `notify/send.py`, `notify/budget.py`):
      F1  A stream of newly approved notices spends the beat's `SendBudget`
          before `release_deferred` runs, starving older tails across beats.
      F2a `_drive_queued` orders solely by `(recipient_ref, channel)`, bumping
          `high_need` residents into the over-budget tail (Ruling 202).
      F2b `release_deferred` uses `min(d.deferred_until) NULLS FIRST` (random
          UUID order for over-budget tails) and ignores `harm_correction` /
          active `declared_dependencies`.
      F2c `_pending_items` ignores `harm_correction` among pending outbox items.
      F3  Rows passed over by `budget.spent()` never meet `NOT_ATTEMPTED_BOUND`,
          staying `queued` forever instead of failing for a human; a stopping
          worker (`budget.stopped()`, F9) must still move no further row, and
          expired notices (#483 H4) / non-fictional cutovers (#2299) must still
          refuse before failing an aged over-budget row.
  - #891 (`notify/send.py`):
      F4  New writer (`_ACCEPT_STATE['sms'] = 'dispatched'`) on 0130's schema:
          `delivery_moves_are_lawful()` refuses `outcome_ambiguous → dispatched`,
          stranding the row in `refused_other` forever instead of falling through
          to the lawful B-14 window / single-resend / `outcome_unknown` road
          (without ever falsely promoting to `gateway_accepted`, Ruling 161).
      F5  Old `_ACCEPT_STATE['sms'] = 'gateway_accepted'` on 0144's schema:
          `delivery_moves_are_lawful()` refuses `outcome_ambiguous → gateway_accepted`,
          likewise falling through cleanly to the B-14 window / resend road.
      F6  Non-edge refusals (`receipt_ref` immutability "fills once", foreign
          triggers, named constraints, mismatched delivery_id) MUST remain
          `refused_other` with an ERROR log and never fall through to resend.
"""
from __future__ import annotations

import pathlib
import sys
import unittest
from contextlib import nullcontext
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from psycopg.errors import CheckViolation, OperationalError, RaiseException  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.notify import send as send_mod  # noqa: E402
from packages.spine.notify.budget import SEND_BUDGET_SECONDS, SendBudget  # noqa: E402
from packages.spine.notify.dispatch import EpochStale, NotFictional  # noqa: E402
from packages.spine.tests import test_send_clock, test_tenancy_guard  # noqa: E402

T1 = "00000000-0000-4000-8000-000000945001"
CARD_1 = "00000000-0000-4000-8000-000000945c01"
NOTICE_OLD = "00000000-0000-4000-8000-000000945a01"
NOTICE_NEW = "00000000-0000-4000-8000-000000945a02"
NOTICE_HC_OLD = "00000000-0000-4000-8000-000000945a03"
NOTICE_HC_NEW = "00000000-0000-4000-8000-000000945a04"
NOTICE_CRIT = "00000000-0000-4000-8000-000000945a05"
OUTBOX_NEW = "00000000-0000-4000-8000-000000945b01"
OUTBOX_HC = "00000000-0000-4000-8000-000000945b02"
OUTBOX_CRIT = "00000000-0000-4000-8000-000000945b03"
OUTBOX_ORD = "00000000-0000-4000-8000-000000945b04"
DELIV_1 = "00000000-0000-4000-8000-000000945d01"
DELIV_2 = "00000000-0000-4000-8000-000000945d02"
DELIV_3 = "00000000-0000-4000-8000-000000945d03"
DELIV_4 = "00000000-0000-4000-8000-000000945d04"
DELIV_5 = "00000000-0000-4000-8000-000000945d05"
DEP_HIGH = "00000000-0000-4000-8000-000000945e01"
MEM_ORD = "00000000-0000-4000-8000-000000945e02"
NOW = datetime(2026, 12, 20, 16, 0, 0, tzinfo=timezone.utc)


class _ManualClock:
    def __init__(self, start: float = 1000.0) -> None:
        self.t = start

    def __call__(self) -> float:
        return self.t


class _SlowWire:
    wire = "fake"

    def __init__(self, clock: _ManualClock, seconds: float = 10.0) -> None:
        self.clock = clock
        self.seconds = seconds
        self.sent: list[str] = []

    def send(self, *, endpoint: str, body: str, client_ref: str) -> str:
        self.sent.append(endpoint)
        self.clock.t += self.seconds
        return f"SM-945-{len(self.sent):04d}"


class _DiagRaiseException(RaiseException):
    """Test double for psycopg3 `RaiseException` carrying `.diag`."""

    def __init__(self, message_primary: str, constraint_name: str | None = None):
        super().__init__(message_primary)
        self._diag = SimpleNamespace(
            message_primary=message_primary,
            constraint_name=constraint_name,
        )

    @property
    def diag(self):
        return self._diag


class _DiagCheckViolation(CheckViolation):
    """Test double for psycopg3 `CheckViolation` carrying `.diag`."""

    def __init__(self, message_primary: str, constraint_name: str | None = None):
        super().__init__(message_primary)
        self._diag = SimpleNamespace(
            message_primary=message_primary,
            constraint_name=constraint_name,
        )

    @property
    def diag(self):
        return self._diag


def _edge_refusal(delivery_id: str, target: str) -> _DiagRaiseException:
    return _DiagRaiseException(
        f"delivery {delivery_id} may not move outcome_ambiguous \u2192 {target}: "
        "the honest-state machine has no such edge \u2014 a record that walked it "
        "would be dressing one fact as another",
        constraint_name=None,
    )


class _SqlConn:
    """Minimal zero-DB connection double with configurable query responses."""

    def __init__(self, handler=None):
        self.handler = handler
        self.executed: list[tuple[str, object]] = []
        self.closed = False
        self.broken = False
        self.tx_depth = 0
        self.tx_begins = 0
        self.tx_commits = 0
        self.tx_rollbacks = 0

    def cursor(self):
        conn = self

        class _Cur:
            def __init__(self):
                self._rows: list[tuple] = []
                self.rowcount = 0

            def __enter__(self):
                return self

            def __exit__(self, *exc):
                return False

            def execute(self, sql: str, params=None):
                norm = " ".join(sql.split())
                conn.executed.append((norm, params))
                if norm == "SELECT spine.current_tenant()":
                    self._rows = [(T1,)]
                    return
                if conn.handler is not None:
                    res = conn.handler(norm, params)
                    if isinstance(res, list):
                        self._rows = res
                    elif res is None:
                        self._rows = []
                    else:
                        self._rows = [res]
                else:
                    self._rows = []

            def fetchone(self):
                return self._rows[0] if self._rows else None

            def fetchall(self):
                return list(self._rows)

        return _Cur()

    def transaction(self):
        conn = self

        class _Tx:
            def __enter__(self):
                if conn.tx_depth == 0:
                    conn.tx_begins += 1
                conn.tx_depth += 1
                return self

            def __exit__(self, exc_type, _exc, _tb):
                conn.tx_depth -= 1
                if conn.tx_depth == 0:
                    if exc_type is None:
                        conn.tx_commits += 1
                    else:
                        conn.tx_rollbacks += 1
                return False

        return _Tx()


class TestCure945WorkerDispatchAndSend(unittest.TestCase):
    """Fail-first unit witnesses for #945."""

    def test_f1_older_due_queued_rows_release_before_new_approvals_under_budget(self) -> None:
        clock = _ManualClock()
        budget = SendBudget(SEND_BUDGET_SECONDS, clock=clock)
        order: list[str] = []

        def fake_release(_conn, *, budget, **_kw):
            order.append("release_deferred")
            # Simulate releasing 2 older tail rows (20 s of the 30 s budget)
            clock.t += 20.0
            return [{"notice_id": NOTICE_OLD, "accepted": 2}]

        def fake_run_send(_conn, *, outbox_id, budget, **_kw):
            order.append(f"run_send:{outbox_id}")
            self.assertFalse(budget.spent(), "older tail should leave remaining budget")
            clock.t += 10.0
            return {"notice_id": NOTICE_NEW, "accepted": 1, "over_budget": 2}

        def handler(sql, params):
            if "FROM spine.delivery_projections d" in sql and "bool_or" in sql:
                return [(False, True)]
            if "SELECT EXISTS" in sql and "spine.delivery_projections" in sql:
                return [(True,)]
            return []

        se_batch = SimpleNamespace(
            mode_applied=False, scheduled=(), deferred_ordinary=(), suppressed_duplicates=()
        )
        with (
            mock.patch.object(worker, "_enclosure"),
            mock.patch.object(worker, "_arm_approved", return_value=1),
            mock.patch.object(worker, "prioritize_pending_dispatches", return_value=se_batch),
            mock.patch.object(worker, "_pending_items", return_value=[OUTBOX_NEW]),
            mock.patch.object(worker, "release_deferred", side_effect=fake_release) as m_rel,
            mock.patch.object(worker, "run_send", side_effect=fake_run_send),
            mock.patch.object(worker, "_resume_stranded", return_value={}),
            mock.patch.object(worker, "mark_ambiguous", return_value=0),
            mock.patch.object(worker, "reconcile_ambiguous", return_value={}),
            mock.patch.object(worker.ride_back, "send_due", return_value={}),
        ):
            report = worker._dispatch(
                _SqlConn(handler),
                tenant_id=T1,
                adapter=SimpleNamespace(wire="fake"),
                claimant="worker-945",
                send_clock=NOW,
                budget=budget,
            )

        self.assertEqual(order, ["release_deferred", f"run_send:{OUTBOX_NEW}"])
        self.assertEqual(m_rel.call_count, 1)
        self.assertEqual(report["released"], [{"notice_id": NOTICE_OLD, "accepted": 2}])
        self.assertEqual(len(report["dispatched"]), 1)

    def test_f1_early_release_still_runs_second_pass_when_reconcile_resends(self) -> None:
        clock = _ManualClock()
        budget = SendBudget(SEND_BUDGET_SECONDS, clock=clock)
        calls: list[str] = []

        def fake_release(_conn, *, exclude_notice_ids=None, **_kw):
            calls.append("release")
            nid = NOTICE_NEW if exclude_notice_ids else NOTICE_OLD
            return [{"notice_id": nid, "accepted": 1}]

        def handler(sql, params):
            if "FROM spine.delivery_projections d" in sql and "bool_or" in sql:
                return [(False, True)]
            if "SELECT EXISTS" in sql and "spine.delivery_projections" in sql:
                return [(True,)]
            return []

        se_batch = SimpleNamespace(
            mode_applied=False, scheduled=(), deferred_ordinary=(), suppressed_duplicates=()
        )
        with (
            mock.patch.object(worker, "_enclosure"),
            mock.patch.object(worker, "_arm_approved", return_value=0),
            mock.patch.object(worker, "prioritize_pending_dispatches", return_value=se_batch),
            mock.patch.object(worker, "_pending_items", return_value=[]),
            mock.patch.object(worker, "release_deferred", side_effect=fake_release),
            mock.patch.object(worker, "_resume_stranded", return_value={}),
            mock.patch.object(worker, "mark_ambiguous", return_value=0),
            mock.patch.object(worker, "reconcile_ambiguous", return_value={"resent": 1}),
            mock.patch.object(worker.ride_back, "send_due", return_value={}),
        ):
            report = worker._dispatch(
                _SqlConn(handler),
                tenant_id=T1,
                adapter=SimpleNamespace(wire="fake"),
                claimant="worker-945",
                send_clock=NOW,
                budget=budget,
            )

        self.assertEqual(calls, ["release", "release"])
        self.assertEqual(len(report["released"]), 2)

    def test_f1_early_release_unsendable_alarm_preserved_on_later_cutover(self) -> None:
        budget = SendBudget(SEND_BUDGET_SECONDS, clock=_ManualClock())

        def handler(sql, params):
            if "FROM spine.delivery_projections d" in sql and "bool_or" in sql:
                return [(False, True)]
            if "SELECT EXISTS" in sql and "spine.delivery_projections" in sql:
                return [(True,)]
            return []

        se_batch = SimpleNamespace(
            mode_applied=False, scheduled=(), deferred_ordinary=(), suppressed_duplicates=()
        )
        with (
            mock.patch.object(worker, "_enclosure"),
            mock.patch.object(worker, "_arm_approved", return_value=0),
            mock.patch.object(worker, "prioritize_pending_dispatches", return_value=se_batch),
            mock.patch.object(worker, "_pending_items", return_value=[OUTBOX_NEW]),
            mock.patch.object(
                worker,
                "release_deferred",
                return_value=[{"notice_id": NOTICE_OLD, "words_refused": "legacy"}],
            ),
            mock.patch.object(worker, "run_send", side_effect=NotFictional("cutover")),
        ):
            with self.assertRaises(worker._Partial) as caught:
                worker._dispatch(
                    _SqlConn(handler),
                    tenant_id=T1,
                    adapter=SimpleNamespace(wire="fake", fictional_only=True),
                    claimant="worker-945",
                    send_clock=NOW,
                    budget=budget,
                )
        self.assertEqual(caught.exception.report["enclosure"], "not_fictional")
        self.assertIn(NOTICE_OLD, str(caught.exception))
        self.assertIn("legacy", str(caught.exception))

    def test_f2a_drive_queued_prioritizes_high_need_and_oldest_due_over_alphabet(self) -> None:
        clock = _ManualClock()
        budget = SendBudget(SEND_BUDGET_SECONDS, clock=clock)
        wire = _SlowWire(clock, seconds=10.0)
        # Beat 2+ budget-deferred tail stored alphabetically in DB
        # (`a0..a2`, `zy`, `zz`), with `zz` high-need and `zy` older-due than `a2`.
        deferred_stamp = (
            f"{send_mod.OVER_BUDGET_DEFERRED_PREFIX}"
            f"{(NOW - timedelta(minutes=3)).isoformat()}"
        )
        rows = [
            (DELIV_1, "a0-ord", "+14155550101", "tok-1", "sms", NOW, deferred_stamp),
            (DELIV_2, "a1-ord", "+14155550102", "tok-2", "sms", NOW, deferred_stamp),
            (DELIV_3, "a2-ord", "+14155550103", "tok-3", "sms", NOW, deferred_stamp),
            (DELIV_4, "zy-older-ord", "+14155550104", "tok-4", "sms", NOW - timedelta(minutes=2), deferred_stamp),
            (DELIV_5, "zz-high-need", "+14155550105", "tok-5", "sms", NOW, deferred_stamp),
        ]
        traces = [
            {"reason_refs": [MEM_ORD], "high_need": False},
            {"reason_refs": [DEP_HIGH], "high_need": True},
        ]

        def handler(sql, params):
            if "FROM spine.delivery_projections" in sql:
                return list(rows)
            if "FROM spine.declared_dependencies" in sql:
                return [("zz-high-need",)]
            return []

        consent = {(r[1], "sms"): (r[2], None) for r in rows}
        moved: list[tuple[str, str, str]] = []

        def fake_move(_conn, *, delivery_id, expect, to, **_kw):
            moved.append((delivery_id, expect, to))

        with (
            mock.patch.object(send_mod, "_enclosure"),
            mock.patch.object(
                send_mod,
                "_signed_head",
                return_value=("Fictional alert: stay clear.", "urgent", False, False, traces),
            ),
            mock.patch.object(send_mod, "_signed_audience", return_value=((), (), ())),
            mock.patch.object(send_mod, "_traces_by_member", return_value={}),
            mock.patch.object(send_mod, "_consent_why", return_value=consent),
            mock.patch.object(send_mod, "_turn_is_open"),
            mock.patch.object(send_mod, "_move", side_effect=fake_move),
        ):
            counts = send_mod._drive_queued(
                _SqlConn(handler),
                tenant_id=T1,
                card_id=CARD_1,
                notice_id=NOTICE_OLD,
                adapters={"sms": wire},
                send_clock=NOW,
                budget=budget,
            )

        # Budget fits 3 calls (30 s / 10 s): high-need `zz` MUST go first, then
        # oldest-due `zy`, then `a0`. `a1` and `a2` remain over_budget.
        self.assertEqual(
            wire.sent,
            ["+14155550105", "+14155550104", "+14155550101"],
            f"high-need / oldest-due were not prioritized: {wire.sent}",
        )
        self.assertEqual(counts["accepted"], 3)
        self.assertEqual(counts.get("over_budget"), 2)

    def test_f2b_f2c_release_deferred_and_pending_items_order_by_need_and_coalesced_age(self) -> None:
        conn_rel = _SqlConn()
        send_mod.release_deferred(
            conn_rel,
            tenant_id=T1,
            adapter=SimpleNamespace(wire="fake"),
            send_clock=NOW,
        )
        rel_queries = [
            (sql, params) for sql, params in conn_rel.executed
            if "FROM spine.delivery_projections d" in sql
        ]
        self.assertEqual(len(rel_queries), 1)
        rel_sql, rel_params = rel_queries[0]
        self.assertEqual(rel_params, (T1, NOW))
        self.assertIn("COALESCE(d.deferred_until, d.created_at)", rel_sql)
        self.assertIn("COALESCE(n.harm_correction, false) DESC", rel_sql)
        self.assertIn("spine.declared_dependencies", rel_sql)
        self.assertNotIn("NULLS FIRST", rel_sql)

        conn_pend = _SqlConn()
        worker._pending_items(conn_pend, tenant_id=T1)
        pend_queries = [
            (sql, params) for sql, params in conn_pend.executed
            if "FROM spine.outbox" in sql
        ]
        self.assertEqual(len(pend_queries), 1)
        pend_sql, pend_params = pend_queries[0]
        self.assertEqual(pend_params, (T1,))
        self.assertIn("harm_correction", pend_sql)

    def test_f3_budget_passed_row_past_not_attempted_bound_fails_without_wire_unless_stopped(self) -> None:
        # Subcase A: time budget already spent (NOT stopped). Aged row fails
        # without opening any wire; fresh row stays queued (over_budget).
        clock = _ManualClock(1000.0)
        budget = SendBudget(SEND_BUDGET_SECONDS, clock=clock)
        clock.t += SEND_BUDGET_SECONDS  # budget time spent
        self.assertTrue(budget.spent())
        self.assertFalse(budget.stopped())

        starved_at_bound = (
            f"{send_mod.OVER_BUDGET_DEFERRED_PREFIX}"
            f"{(NOW - send_mod.NOT_ATTEMPTED_BOUND).isoformat()}"
        )
        starved_fresh = (
            f"{send_mod.OVER_BUDGET_DEFERRED_PREFIX}"
            f"{(NOW - timedelta(minutes=3)).isoformat()}"
        )
        rows = [
            (DELIV_1, "aged-person", "+14155550111", "tok-1", "sms", NOW - send_mod.NOT_ATTEMPTED_BOUND, starved_at_bound),
            (DELIV_2, "fresh-person", "+14155550112", "tok-2", "sms", NOW - timedelta(minutes=3), starved_fresh),
        ]
        consent = {(r[1], "sms"): (r[2], None) for r in rows}
        moves: list[tuple[str, str, str, str | None]] = []

        def fake_move(_conn, *, delivery_id, expect, to, detail=None, **_kw):
            moves.append((delivery_id, expect, to, detail))

        with (
            mock.patch.object(send_mod, "_enclosure"),
            mock.patch.object(
                send_mod,
                "_signed_head",
                return_value=("Fictional alert.", "urgent", False, False, ()),
            ),
            mock.patch.object(send_mod, "_signed_audience", return_value=((), (), ())),
            mock.patch.object(send_mod, "_consent_why", return_value=consent),
            mock.patch.object(send_mod, "_turn_is_open") as m_open,
            mock.patch.object(send_mod, "opened") as m_wire,
            mock.patch.object(send_mod, "_move", side_effect=fake_move),
        ):
            counts = send_mod._drive_queued(
                _SqlConn(lambda sql, _p: list(rows) if "FROM spine.delivery_projections" in sql else []),
                tenant_id=T1,
                card_id=CARD_1,
                notice_id=NOTICE_OLD,
                adapters={"sms": SimpleNamespace(wire="fake")},
                send_clock=NOW,
                budget=budget,
            )

        m_wire.assert_not_called()
        m_open.assert_called_once()
        self.assertEqual(counts["failed"], 1)
        self.assertEqual(counts.get("over_budget"), 1)
        self.assertEqual(
            moves,
            [
                (DELIV_1, "queued", "sending", None),
                (DELIV_1, "sending", "failed", send_mod.NOT_ATTEMPTED_BUDGET_PAST_BOUND),
            ],
        )

        # Subcase B: SIGTERM stop flag set (`budget.stopped() is True`, F9).
        # Even aged rows MUST NOT move.
        stopping_budget = SendBudget(SEND_BUDGET_SECONDS, clock=_ManualClock(), stop=lambda: True)
        self.assertTrue(stopping_budget.stopped())
        self.assertTrue(stopping_budget.spent())
        moves.clear()
        with (
            mock.patch.object(send_mod, "_enclosure"),
            mock.patch.object(
                send_mod,
                "_signed_head",
                return_value=("Fictional alert.", "urgent", False, False, ()),
            ),
            mock.patch.object(send_mod, "_signed_audience", return_value=((), (), ())),
            mock.patch.object(send_mod, "_consent_why", return_value=consent),
            mock.patch.object(send_mod, "_turn_is_open") as m_open_stop,
            mock.patch.object(send_mod, "opened") as m_wire_stop,
            mock.patch.object(send_mod, "_move", side_effect=fake_move),
        ):
            counts_stop = send_mod._drive_queued(
                _SqlConn(lambda sql, _p: list(rows) if "FROM spine.delivery_projections" in sql else []),
                tenant_id=T1,
                card_id=CARD_1,
                notice_id=NOTICE_OLD,
                adapters={"sms": SimpleNamespace(wire="fake")},
                send_clock=NOW,
                budget=stopping_budget,
            )
        m_wire_stop.assert_not_called()
        m_open_stop.assert_not_called()
        self.assertEqual(moves, [])
        self.assertEqual(counts_stop["failed"], 0)
        self.assertEqual(counts_stop.get("over_budget"), 2)

        # Subcase C: Notice expired (#483 H4) -> `_turn_is_open` raises EpochStale
        # before any move on aged over-budget row.
        moves.clear()
        with (
            mock.patch.object(send_mod, "_enclosure"),
            mock.patch.object(
                send_mod,
                "_signed_head",
                return_value=("Fictional alert.", "urgent", False, False, ()),
            ),
            mock.patch.object(send_mod, "_signed_audience", return_value=((), (), ())),
            mock.patch.object(send_mod, "_consent_why", return_value=consent),
            mock.patch.object(send_mod, "_turn_is_open", side_effect=EpochStale("expired")),
            mock.patch.object(send_mod, "_move", side_effect=fake_move),
        ):
            with self.assertRaises(EpochStale):
                send_mod._drive_queued(
                    _SqlConn(lambda sql, _p: list(rows[:1]) if "FROM spine.delivery_projections" in sql else []),
                    tenant_id=T1,
                    card_id=CARD_1,
                    notice_id=NOTICE_OLD,
                    adapters={"sms": SimpleNamespace(wire="fake")},
                    send_clock=NOW,
                    budget=budget,
                )
        self.assertEqual(moves, [])

    def test_p0_1a_harm_correction_confession_not_starved_by_routine_queued_tail(self) -> None:
        """[P0-1] Strict priority tiers under budget:
        1. Older due queued harm_correction rows
        2. Pending harm_correction outbox items
        3. Remaining older due queued rows (excluding step 1 & step 2 notices)
        4. Remaining ordinary pending outbox items
        """
        clock = _ManualClock()
        budget = SendBudget(SEND_BUDGET_SECONDS, clock=clock)
        order: list[str] = []

        def fake_release(_conn, *, priority_tier=None, exclude_notice_ids=None, **_kw):
            if priority_tier == "harm_correction":
                order.append("release:hc")
                return [{"notice_id": NOTICE_HC_OLD, "accepted": 1}]
            if priority_tier == "life_safety":
                order.append("release:ls")
                return []
            order.append(f"release:{priority_tier}:excl={sorted(exclude_notice_ids or ())}")
            return [{"notice_id": NOTICE_OLD, "accepted": 1}]

        def fake_run_send(_conn, *, outbox_id, **_kw):
            order.append(f"run_send:{outbox_id}")
            nid = NOTICE_HC_NEW if outbox_id == OUTBOX_HC else NOTICE_NEW
            return {"notice_id": nid, "accepted": 1}

        def handler(sql, _params):
            if "FROM spine.delivery_projections d" in sql and "bool_or" in sql:
                return [(True, True)]
            return []

        se_batch = SimpleNamespace(
            mode_applied=False,
            scheduled=(
                SimpleNamespace(
                    outbox_id=OUTBOX_HC, notice_id=NOTICE_HC_NEW,
                    harm_correction=True, safety_adjacent=True, urgency="urgent",
                ),
                SimpleNamespace(
                    outbox_id=OUTBOX_ORD, notice_id=NOTICE_NEW,
                    harm_correction=False, safety_adjacent=False, urgency="routine",
                ),
            ),
            deferred_ordinary=(),
            suppressed_duplicates=(),
        )
        with (
            mock.patch.object(worker, "_enclosure"),
            mock.patch.object(worker, "_arm_approved", return_value=2),
            mock.patch.object(worker, "prioritize_pending_dispatches", return_value=se_batch),
            mock.patch.object(worker, "_pending_items", return_value=[OUTBOX_HC, OUTBOX_ORD]),
            mock.patch.object(worker, "release_deferred", side_effect=fake_release),
            mock.patch.object(worker, "run_send", side_effect=fake_run_send),
            mock.patch.object(worker, "_resume_stranded", return_value={}),
            mock.patch.object(worker, "mark_ambiguous", return_value=0),
            mock.patch.object(worker, "reconcile_ambiguous", return_value={}),
            mock.patch.object(worker.ride_back, "send_due", return_value={}),
        ):
            report = worker._dispatch(
                _SqlConn(handler),
                tenant_id=T1,
                adapter=SimpleNamespace(wire="fake"),
                claimant="worker-945",
                send_clock=NOW,
                budget=budget,
            )

        self.assertEqual(
            order,
            [
                "release:hc",
                f"run_send:{OUTBOX_HC}",
                "release:ls",
                f"release:ordinary:excl={sorted([NOTICE_HC_NEW, NOTICE_HC_OLD])}",
                f"run_send:{OUTBOX_ORD}",
            ],
        )
        self.assertEqual(len(report["released"]), 2)
        self.assertEqual(len(report["dispatched"]), 2)

    def test_p0_1b_serious_event_mode_critical_pending_not_starved_by_routine_queued_tail(self) -> None:
        """[P0-1] Under active Serious-Event Mode (`se_batch.mode_applied=True`),
        in-scope serious-event priority items run ahead of older routine queued tails,
        while ordinary scheduled items remain behind older queued tails."""
        clock = _ManualClock()
        budget = SendBudget(SEND_BUDGET_SECONDS, clock=clock)
        order: list[str] = []

        def fake_release(_conn, *, priority_tier=None, exclude_notice_ids=None, **_kw):
            if priority_tier in ("harm_correction", "life_safety"):
                order.append(f"release:{priority_tier}")
                return []
            order.append(f"release:{priority_tier}:excl={sorted(exclude_notice_ids or ())}")
            return [{"notice_id": NOTICE_OLD, "accepted": 1}]

        def fake_run_send(_conn, *, outbox_id, **_kw):
            order.append(f"run_send:{outbox_id}")
            nid = NOTICE_CRIT if outbox_id == OUTBOX_CRIT else NOTICE_NEW
            return {"notice_id": nid, "accepted": 1}

        def handler(sql, _params):
            if "FROM spine.delivery_projections d" in sql and "bool_or" in sql:
                return [(False, True)]
            return []

        se_batch = SimpleNamespace(
            mode_applied=True,
            serious_event_mode_id="00000000-0000-4000-8000-000000945f01",
            scheduled=(
                SimpleNamespace(
                    outbox_id=OUTBOX_CRIT, notice_id=NOTICE_CRIT,
                    harm_correction=False, safety_adjacent=True, urgency="critical",
                ),
                SimpleNamespace(
                    outbox_id=OUTBOX_ORD, notice_id=NOTICE_NEW,
                    harm_correction=False, safety_adjacent=False, urgency="routine",
                ),
            ),
            deferred_ordinary=(),
            suppressed_duplicates=(),
        )
        with (
            mock.patch.object(worker, "_enclosure"),
            mock.patch.object(worker, "_arm_approved", return_value=2),
            mock.patch.object(worker, "prioritize_pending_dispatches", return_value=se_batch),
            mock.patch.object(worker, "_pending_items", return_value=[OUTBOX_CRIT, OUTBOX_ORD]),
            mock.patch.object(worker, "release_deferred", side_effect=fake_release),
            mock.patch.object(worker, "run_send", side_effect=fake_run_send),
            mock.patch.object(worker, "_resume_stranded", return_value={}),
            mock.patch.object(worker, "mark_ambiguous", return_value=0),
            mock.patch.object(worker, "reconcile_ambiguous", return_value={}),
            mock.patch.object(worker.ride_back, "send_due", return_value={}),
        ):
            worker._dispatch(
                _SqlConn(handler),
                tenant_id=T1,
                adapter=SimpleNamespace(wire="fake"),
                claimant="worker-945",
                send_clock=NOW,
                budget=budget,
            )

        self.assertEqual(
            order,
            [
                "release:harm_correction",
                "release:life_safety",
                f"run_send:{OUTBOX_CRIT}",
                f"release:ordinary:excl={[NOTICE_CRIT]}",
                f"run_send:{OUTBOX_ORD}",
            ],
        )

    def test_p0_2_fresh_b14_ambiguity_resend_not_killed_under_spent_budget(self) -> None:
        """[P0-2] A B-14 resend re-queued at T0 + 15m has created_at = T0
        (past 10m) and detail = 'resent on ambiguity: ...'. Under a spent beat
        budget, `_drive_queued` stamps `OVER_BUDGET_DEFERRED_PREFIX + NOW` and
        leaves it `queued` (`over_budget=1`), only failing after a full
        `NOT_ATTEMPTED_BOUND` of genuine budget starvation."""
        t0 = NOW - timedelta(minutes=15)
        clock = _ManualClock(1000.0)
        budget = SendBudget(SEND_BUDGET_SECONDS, clock=clock)
        clock.t += SEND_BUDGET_SECONDS
        resend_detail = (
            "resent on ambiguity: no provider evidence within the 15-minute reconciliation window"
        )
        rows = [
            (DELIV_1, "resent-person", "+14155550131", "tok-r1", "sms", t0, resend_detail),
        ]
        consent = {("resent-person", "sms"): ("+14155550131", None)}
        conn = _SqlConn(
            lambda sql, _p: list(rows) if "FROM spine.delivery_projections" in sql else []
        )
        with (
            mock.patch.object(send_mod, "_enclosure"),
            mock.patch.object(
                send_mod,
                "_signed_head",
                return_value=("Fictional alert.", "urgent", False, False, ()),
            ),
            mock.patch.object(send_mod, "_signed_audience", return_value=((), (), ())),
            mock.patch.object(send_mod, "_consent_why", return_value=consent),
            mock.patch.object(send_mod, "_turn_is_open"),
            mock.patch.object(send_mod, "_move") as m_move,
        ):
            counts = send_mod._drive_queued(
                conn,
                tenant_id=T1,
                card_id=CARD_1,
                notice_id=NOTICE_OLD,
                adapters={"sms": SimpleNamespace(wire="fake")},
                send_clock=NOW,
                budget=budget,
            )

        m_move.assert_not_called()
        self.assertEqual(counts["failed"], 0)
        self.assertEqual(counts.get("over_budget"), 1)
        stamp_sqls = [
            params[0] for sql, params in conn.executed
            if sql.startswith("UPDATE spine.delivery_projections SET detail =")
        ]
        self.assertEqual(
            stamp_sqls,
            [f"{send_mod.OVER_BUDGET_DEFERRED_PREFIX}{NOW.isoformat()}"],
        )

        # Once a full NOT_ATTEMPTED_BOUND passes AFTER that first budget pass-over
        # (`NOW + 10m`), the genuinely starved resend fails cleanly for a human.
        rows_late = [
            (DELIV_1, "resent-person", "+14155550131", "tok-r1", "sms", t0, stamp_sqls[0]),
        ]
        moves: list[tuple[str, str, str]] = []
        with (
            mock.patch.object(send_mod, "_enclosure"),
            mock.patch.object(
                send_mod,
                "_signed_head",
                return_value=("Fictional alert.", "urgent", False, False, ()),
            ),
            mock.patch.object(send_mod, "_signed_audience", return_value=((), (), ())),
            mock.patch.object(send_mod, "_consent_why", return_value=consent),
            mock.patch.object(send_mod, "_turn_is_open"),
            mock.patch.object(
                send_mod,
                "_move",
                side_effect=lambda _c, *, delivery_id, expect, to, **_kw: moves.append(
                    (delivery_id, expect, to)
                ),
            ),
        ):
            counts_late = send_mod._drive_queued(
                _SqlConn(lambda sql, _p: list(rows_late) if "FROM spine.delivery_projections" in sql else []),
                tenant_id=T1,
                card_id=CARD_1,
                notice_id=NOTICE_OLD,
                adapters={"sms": SimpleNamespace(wire="fake")},
                send_clock=NOW + send_mod.NOT_ATTEMPTED_BOUND,
                budget=budget,
            )
        self.assertEqual(counts_late["failed"], 1)
        self.assertEqual(moves, [(DELIV_1, "queued", "sending"), (DELIV_1, "sending", "failed")])

    def test_p1_1_pass2_release_only_targets_resent_notices_no_duplicate_seals_or_entries(self) -> None:
        """[P1-1] Pass 2 after `reconcile_ambiguous` ONLY drives notices newly
        resent (skipping already epoch-refused notices), never duplicating
        `delivery.release_refused` seals or `report['released']` entries."""
        clock = _ManualClock()
        budget = SendBudget(SEND_BUDGET_SECONDS, clock=clock)
        release_calls: list[dict] = []

        def fake_release(_conn, *, only_notice_ids=None, exclude_notice_ids=None, **_kw):
            release_calls.append({
                "only": sorted(only_notice_ids) if only_notice_ids is not None else None,
                "exclude": sorted(exclude_notice_ids) if exclude_notice_ids is not None else None,
            })
            if only_notice_ids is None:
                return [
                    {"notice_id": NOTICE_OLD, "epoch_refused": "stale"},
                    {"notice_id": NOTICE_HC_OLD, "accepted": 1},
                ]
            return [{"notice_id": nid, "accepted": 1} for nid in sorted(only_notice_ids)]

        def fake_reconcile(_conn, *, resent_notice_ids=None, **_kw):
            if resent_notice_ids is not None:
                resent_notice_ids.add(NOTICE_NEW)
                resent_notice_ids.add(NOTICE_OLD)
            return {"resent": 2}

        def handler(sql, _params):
            if "FROM spine.delivery_projections d" in sql and "bool_or" in sql:
                return [(False, True)]
            return []

        se_batch = SimpleNamespace(
            mode_applied=False, scheduled=(), deferred_ordinary=(), suppressed_duplicates=()
        )
        with (
            mock.patch.object(worker, "_enclosure"),
            mock.patch.object(worker, "_arm_approved", return_value=0),
            mock.patch.object(worker, "prioritize_pending_dispatches", return_value=se_batch),
            mock.patch.object(worker, "_pending_items", return_value=[]),
            mock.patch.object(worker, "release_deferred", side_effect=fake_release),
            mock.patch.object(worker, "_resume_stranded", return_value={}),
            mock.patch.object(worker, "mark_ambiguous", return_value=0),
            mock.patch.object(worker, "reconcile_ambiguous", side_effect=fake_reconcile),
            mock.patch.object(worker, "check_sendable"),
            mock.patch.object(worker.ride_back, "send_due", return_value={}),
        ):
            report = worker._dispatch(
                _SqlConn(handler),
                tenant_id=T1,
                adapter=SimpleNamespace(wire="fake"),
                claimant="worker-945",
                send_clock=NOW,
                budget=budget,
            )

        self.assertEqual(len(release_calls), 2)
        self.assertEqual(release_calls[1]["only"], [NOTICE_NEW])
        released_ids = [e["notice_id"] for e in report["released"]]
        self.assertEqual(released_ids, [NOTICE_OLD, NOTICE_HC_OLD, NOTICE_NEW])
        self.assertEqual(len(released_ids), len(set(released_ids)))

        due_rows = [
            (NOTICE_OLD, CARD_1, NOW),
            (NOTICE_NEW, CARD_1, NOW),
        ]
        driven: list[str] = []
        with (
            mock.patch.object(send_mod, "_enclosure"),
            mock.patch.object(send_mod, "verify_hold_epoch", return_value=None),
            mock.patch.object(send_mod, "check_sendable"),
            mock.patch.object(
                send_mod,
                "_drive_queued",
                side_effect=lambda _c, *, notice_id, **_kw: (
                    driven.append(notice_id),
                    {"accepted": 1},
                )[1],
            ),
        ):
            out = send_mod.release_deferred(
                _SqlConn(lambda sql, _p: list(due_rows) if "FROM spine.delivery_projections d" in sql else []),
                tenant_id=T1,
                adapter=SimpleNamespace(wire="fake"),
                send_clock=NOW,
                only_notice_ids={NOTICE_NEW},
            )
        self.assertEqual(driven, [NOTICE_NEW])
        self.assertEqual([e["notice_id"] for e in out], [NOTICE_NEW])

    def test_p1_2_budget_past_bound_fail_is_single_atomic_transaction(self) -> None:
        """[P1-2] Failing an aged budget-passed row (`queued -> sending -> failed`)
        MUST execute BOTH moves inside ONE outer `conn.transaction()` so `sending`
        is never externally visible to concurrent `mark_ambiguous`."""
        clock = _ManualClock(1000.0)
        budget = SendBudget(SEND_BUDGET_SECONDS, clock=clock)
        clock.t += SEND_BUDGET_SECONDS
        starved_at_bound = (
            f"{send_mod.OVER_BUDGET_DEFERRED_PREFIX}"
            f"{(NOW - send_mod.NOT_ATTEMPTED_BOUND).isoformat()}"
        )
        rows = [
            (DELIV_1, "aged-person", "+14155550111", "tok-1", "sms",
             NOW - send_mod.NOT_ATTEMPTED_BOUND, starved_at_bound),
        ]
        consent = {("aged-person", "sms"): ("+14155550111", None)}
        conn = _SqlConn(
            lambda sql, _p: list(rows) if "FROM spine.delivery_projections" in sql else []
        )
        depths: list[tuple[str, str, int]] = []

        def fake_move(c, *, expect, to, **_kw):
            depths.append((expect, to, c.tx_depth))
            with c.transaction():
                pass

        with (
            mock.patch.object(send_mod, "_enclosure"),
            mock.patch.object(
                send_mod,
                "_signed_head",
                return_value=("Fictional alert.", "urgent", False, False, ()),
            ),
            mock.patch.object(send_mod, "_signed_audience", return_value=((), (), ())),
            mock.patch.object(send_mod, "_consent_why", return_value=consent),
            mock.patch.object(send_mod, "_turn_is_open"),
            mock.patch.object(send_mod, "_move", side_effect=fake_move),
        ):
            counts = send_mod._drive_queued(
                conn,
                tenant_id=T1,
                card_id=CARD_1,
                notice_id=NOTICE_OLD,
                adapters={"sms": SimpleNamespace(wire="fake")},
                send_clock=NOW,
                budget=budget,
            )

        self.assertEqual(counts["failed"], 1)
        self.assertEqual(depths, [("queued", "sending", 1), ("sending", "failed", 1)])
        self.assertEqual(conn.tx_begins, 1)
        self.assertEqual(conn.tx_commits, 1)
        self.assertEqual(conn.tx_rollbacks, 0)

        # If the 2nd `_move` raises inside the single tx, the outer tx rolls
        # back cleanly (no committed `sending` row).
        conn_err = _SqlConn(
            lambda sql, _p: list(rows) if "FROM spine.delivery_projections" in sql else []
        )

        def fail_second_move(c, *, expect, to, **_kw):
            with c.transaction():
                if to == "failed":
                    raise RuntimeError("simulated mid-tx failure")

        with (
            mock.patch.object(send_mod, "_enclosure"),
            mock.patch.object(
                send_mod,
                "_signed_head",
                return_value=("Fictional alert.", "urgent", False, False, ()),
            ),
            mock.patch.object(send_mod, "_signed_audience", return_value=((), (), ())),
            mock.patch.object(send_mod, "_consent_why", return_value=consent),
            mock.patch.object(send_mod, "_turn_is_open"),
            mock.patch.object(send_mod, "_move", side_effect=fail_second_move),
        ):
            with self.assertRaises(RuntimeError):
                send_mod._drive_queued(
                    conn_err,
                    tenant_id=T1,
                    card_id=CARD_1,
                    notice_id=NOTICE_OLD,
                    adapters={"sms": SimpleNamespace(wire="fake")},
                    send_clock=NOW,
                    budget=budget,
                )
        self.assertEqual(conn_err.tx_begins, 1)
        self.assertEqual(conn_err.tx_commits, 0)
        self.assertEqual(conn_err.tx_rollbacks, 1)

    def test_p1_3_sigterm_stops_subsequent_notices_consent_withhold_and_post_dispatch_steps(self) -> None:
        """[P1-3] SIGTERM (`budget.stopped()`) mid-fan-out must stop:
        (a) subsequent notices in `release_deferred` (before `verify_hold_epoch`),
        (b) consent-withhold writes in `_drive_queued`,
        (c) post-dispatch organs (`_resume_stranded`, `mark_ambiguous`,
            `reconcile_ambiguous`, Pass 2 `release_deferred`, `ride_back.send_due`)."""
        stop_flag = [False]
        budget_a = SendBudget(SEND_BUDGET_SECONDS, clock=_ManualClock(), stop=lambda: stop_flag[0])
        due_rows = [(NOTICE_OLD, CARD_1, NOW), (NOTICE_NEW, CARD_1, NOW)]
        verified: list[str] = []

        def fake_verify(_conn, *, notice_id, **_kw):
            verified.append(notice_id)
            return None

        def fake_drive(_conn, *, notice_id, **_kw):
            stop_flag[0] = True
            return {"accepted": 1}

        with (
            mock.patch.object(send_mod, "_enclosure"),
            mock.patch.object(send_mod, "verify_hold_epoch", side_effect=fake_verify),
            mock.patch.object(send_mod, "check_sendable"),
            mock.patch.object(send_mod, "_drive_queued", side_effect=fake_drive),
        ):
            out = send_mod.release_deferred(
                _SqlConn(lambda sql, _p: list(due_rows) if "FROM spine.delivery_projections d" in sql else []),
                tenant_id=T1,
                adapter=SimpleNamespace(wire="fake"),
                send_clock=NOW,
                budget=budget_a,
            )
        self.assertEqual(verified, [NOTICE_OLD], "Notice 2 must not enter verify_hold_epoch after SIGTERM")
        self.assertEqual([e["notice_id"] for e in out], [NOTICE_OLD])

        stop_flag_b = [True]
        budget_b = SendBudget(SEND_BUDGET_SECONDS, clock=_ManualClock(), stop=lambda: stop_flag_b[0])
        rows_b = [
            (DELIV_1, "opted-out-person", "+14155550141", "tok-w1", "sms", NOW),
        ]
        conn_b = _SqlConn(
            lambda sql, _p: list(rows_b) if "FROM spine.delivery_projections" in sql else []
        )
        with (
            mock.patch.object(send_mod, "_enclosure"),
            mock.patch.object(
                send_mod,
                "_signed_head",
                return_value=("Fictional alert.", "routine", False, False, ()),
            ),
            mock.patch.object(send_mod, "_signed_audience", return_value=((), (), ())),
            mock.patch.object(
                send_mod,
                "_consent_why",
                return_value={("opted-out-person", "sms"): ("+14155550141", "opted_out")},
            ),
        ):
            counts_b = send_mod._drive_queued(
                conn_b,
                tenant_id=T1,
                card_id=CARD_1,
                notice_id=NOTICE_OLD,
                adapters={"sms": SimpleNamespace(wire="fake")},
                send_clock=NOW,
                budget=budget_b,
            )
        self.assertEqual(counts_b["withheld"], 0)
        self.assertEqual(counts_b.get("over_budget"), 1)
        self.assertFalse(
            any("endpoint_suppressed" in sql for sql, _p in conn_b.executed),
            "SIGTERM must not write endpoint_suppressed consent-withhold rows",
        )

        stop_flag_c = [False]
        budget_c = SendBudget(SEND_BUDGET_SECONDS, clock=_ManualClock(), stop=lambda: stop_flag_c[0])
        release_after_stop: list[bool] = []
        resume_after_stop: list[bool] = []

        def track_release(_conn, **_kw):
            release_after_stop.append(stop_flag_c[0])
            return []

        def track_resume(_conn, **_kw):
            resume_after_stop.append(stop_flag_c[0])
            return {}

        def stop_during_send(_conn, **_kw):
            stop_flag_c[0] = True
            return {"notice_id": NOTICE_NEW, "accepted": 1}

        se_batch = SimpleNamespace(
            mode_applied=False, scheduled=(), deferred_ordinary=(), suppressed_duplicates=()
        )
        with (
            mock.patch.object(worker, "_enclosure"),
            mock.patch.object(worker, "_arm_approved", return_value=1),
            mock.patch.object(worker, "prioritize_pending_dispatches", return_value=se_batch),
            mock.patch.object(worker, "_pending_items", return_value=[OUTBOX_NEW]),
            mock.patch.object(worker, "run_send", side_effect=stop_during_send),
            mock.patch.object(worker, "_resume_stranded", side_effect=track_resume),
            mock.patch.object(worker, "mark_ambiguous") as m_amb,
            mock.patch.object(worker, "reconcile_ambiguous") as m_rec,
            mock.patch.object(worker, "release_deferred", side_effect=track_release),
            mock.patch.object(worker.ride_back, "send_due") as m_rb,
        ):
            worker._dispatch(
                _SqlConn(),
                tenant_id=T1,
                adapter=SimpleNamespace(wire="fake"),
                claimant="worker-945",
                send_clock=NOW,
                budget=budget_c,
            )
        self.assertEqual(resume_after_stop, [False], "_resume_stranded must not run after SIGTERM")
        m_amb.assert_not_called()
        m_rec.assert_not_called()
        self.assertEqual(release_after_stop, [False], "release_deferred must not run after SIGTERM")
        m_rb.assert_not_called()

    def test_p2_2_send_budget_stopped_latches_without_double_invoking_stop(self) -> None:
        """[P2-2] Once `stop()` fires, `SendBudget.stopped()` latches True so
        `spent()` + `stopped()` never double-invoke the `stop` callable."""
        calls = 0

        def stop_once() -> bool:
            nonlocal calls
            calls += 1
            return True

        budget = SendBudget(SEND_BUDGET_SECONDS, clock=_ManualClock(), stop=stop_once)
        self.assertTrue(budget.spent())
        self.assertTrue(budget.stopped())
        self.assertTrue(budget.spent())
        self.assertEqual(calls, 1)

    def test_e1_first_spent_budget_beat_and_freeze_lift_never_terminally_fail_rows(self) -> None:
        """[Side-Kick Finding 1 P0] First spent-budget pass-over (Gate-6 `SpentBudget()`
        with 80 rows deferred 29h ago, or post-freeze-lift rows with `'release refused: ...'`)
        MUST count `over_budget` and stamp `OVER_BUDGET_DEFERRED_PREFIX`, NEVER terminally
        failing rows until genuine multi-beat budget starvation reaches `NOT_ATTEMPTED_BOUND`."""
        class _SpentBudget:
            def spent(self):
                return True

        # Subcase A: Gate-6 PG-R2-D1 shape — 80 queued rows, deferred_until = NOW - 29h, detail = None.
        old_due = NOW - timedelta(hours=29)
        rows_80 = [
            (f"00000000-0000-4000-8000-{i:012d}", f"r2d1-{i:03d}", f"+1201555{i % 100 + 100:04d}",
             f"tok-{i}", "sms", old_due, None)
            for i in range(80)
        ]
        consent_80 = {(r[1], "sms"): (r[2], None) for r in rows_80}
        conn_80 = _SqlConn(
            lambda sql, _p: list(rows_80) if "FROM spine.delivery_projections" in sql else []
        )
        with (
            mock.patch.object(send_mod, "_enclosure"),
            mock.patch.object(
                send_mod, "_signed_head",
                return_value=("Fictional notice.", "routine", False, False, ()),
            ),
            mock.patch.object(send_mod, "_signed_audience", return_value=((), (), ())),
            mock.patch.object(send_mod, "_consent_why", return_value=consent_80),
            mock.patch.object(send_mod, "_move") as m_move,
        ):
            counts_80 = send_mod._drive_queued(
                conn_80,
                tenant_id=T1,
                card_id=CARD_1,
                notice_id=NOTICE_OLD,
                adapters={"sms": SimpleNamespace(wire="fake")},
                send_clock=NOW,
                budget=_SpentBudget(),
            )
        self.assertEqual(counts_80.get("over_budget"), 80, counts_80)
        self.assertEqual(counts_80["failed"], 0, counts_80)
        m_move.assert_not_called()
        prefix = getattr(send_mod, "OVER_BUDGET_DEFERRED_PREFIX", None)
        self.assertIsInstance(prefix, str)
        stamp_updates = [
            (sql, params) for sql, params in conn_80.executed
            if sql.startswith("UPDATE spine.delivery_projections SET detail =")
        ]
        self.assertEqual(len(stamp_updates), 1, "80 over-budget rows should stamp in one batch UPDATE")
        self.assertTrue(stamp_updates[0][1][0].startswith(prefix))

        # Subcase B: Send-freeze lift — row held 25m under freeze (`detail = 'release refused: ...'`),
        # first post-freeze beat exhausts budget -> MUST stay queued (`over_budget=1`, `failed=0`).
        rows_freeze = [
            (DELIV_1, "frozen-person", "+14155550151", "tok-f1", "sms",
             NOW - timedelta(minutes=25), "release refused: global send freeze"),
        ]
        conn_freeze = _SqlConn(
            lambda sql, _p: list(rows_freeze) if "FROM spine.delivery_projections" in sql else []
        )
        with (
            mock.patch.object(send_mod, "_enclosure"),
            mock.patch.object(
                send_mod, "_signed_head",
                return_value=("Fictional notice.", "urgent", False, False, ()),
            ),
            mock.patch.object(send_mod, "_signed_audience", return_value=((), (), ())),
            mock.patch.object(
                send_mod, "_consent_why",
                return_value={("frozen-person", "sms"): ("+14155550151", None)},
            ),
            mock.patch.object(send_mod, "_move") as m_move_f,
        ):
            counts_f = send_mod._drive_queued(
                conn_freeze,
                tenant_id=T1,
                card_id=CARD_1,
                notice_id=NOTICE_OLD,
                adapters={"sms": SimpleNamespace(wire="fake")},
                send_clock=NOW,
                budget=_SpentBudget(),
            )
        self.assertEqual(counts_f.get("over_budget"), 1, counts_f)
        self.assertEqual(counts_f["failed"], 0, counts_f)
        m_move_f.assert_not_called()

        # Subcase C: Genuine multi-beat budget starvation — row ALREADY stamped with
        # `OVER_BUDGET_DEFERRED_PREFIX + (NOW - 10m)` DOES fail atomically; one stamped
        # `(NOW - 9m)` stays `over_budget` without overwriting its earlier timestamp.
        starved_10m = f"{prefix}{(NOW - send_mod.NOT_ATTEMPTED_BOUND).isoformat()}"
        starved_9m = f"{prefix}{(NOW - timedelta(minutes=9)).isoformat()}"
        rows_multi = [
            (DELIV_1, "starved-10m", "+14155550152", "tok-m1", "sms", NOW - timedelta(hours=1), starved_10m),
            (DELIV_2, "starved-9m", "+14155550153", "tok-m2", "sms", NOW - timedelta(hours=1), starved_9m),
        ]
        moves_m: list[tuple[str, str, str]] = []
        conn_m = _SqlConn(
            lambda sql, _p: list(rows_multi) if "FROM spine.delivery_projections" in sql else []
        )
        with (
            mock.patch.object(send_mod, "_enclosure"),
            mock.patch.object(
                send_mod, "_signed_head",
                return_value=("Fictional notice.", "urgent", False, False, ()),
            ),
            mock.patch.object(send_mod, "_signed_audience", return_value=((), (), ())),
            mock.patch.object(
                send_mod, "_consent_why",
                return_value={(r[1], "sms"): (r[2], None) for r in rows_multi},
            ),
            mock.patch.object(send_mod, "_turn_is_open"),
            mock.patch.object(
                send_mod, "_move",
                side_effect=lambda _c, *, delivery_id, expect, to, **_kw: moves_m.append(
                    (delivery_id, expect, to)
                ),
            ),
        ):
            counts_m = send_mod._drive_queued(
                conn_m,
                tenant_id=T1,
                card_id=CARD_1,
                notice_id=NOTICE_OLD,
                adapters={"sms": SimpleNamespace(wire="fake")},
                send_clock=NOW,
                budget=_SpentBudget(),
            )
        self.assertEqual(counts_m["failed"], 1, counts_m)
        self.assertEqual(counts_m.get("over_budget"), 1, counts_m)
        self.assertEqual(moves_m, [(DELIV_1, "queued", "sending"), (DELIV_1, "sending", "failed")])
        self.assertFalse(
            any(sql.startswith("UPDATE spine.delivery_projections SET detail =") for sql, _p in conn_m.executed),
            "already-stamped starved-9m row must keep its original starved_since timestamp",
        )

    def test_e2a_normal_mode_critical_safety_adjacent_beats_older_routine_queued_tail(self) -> None:
        """[Side-Kick Finding 2a P0] Even when Serious-Event Mode is NOT active
        (`mode_applied=False`), a pending `critical + safety_adjacent` notice MUST
        be driven ahead of an older `routine` queued tail (never starved in Tier 3)."""
        clock = _ManualClock()
        budget = SendBudget(SEND_BUDGET_SECONDS, clock=clock)
        order: list[str] = []

        def fake_resume(_conn, *, priority_tier=None, **_kw):
            order.append(f"resume:{priority_tier}")
            return {}

        def fake_release(_conn, *, priority_tier=None, exclude_notice_ids=None, **_kw):
            order.append(f"release:{priority_tier}")
            if priority_tier in ("harm_correction", "life_safety", "priority"):
                return []
            return [{"notice_id": NOTICE_OLD, "accepted": 1}]

        def fake_run_send(_conn, *, outbox_id, **_kw):
            order.append(f"run_send:{outbox_id}")
            nid = NOTICE_CRIT if outbox_id == OUTBOX_CRIT else NOTICE_NEW
            return {"notice_id": nid, "accepted": 1}

        se_batch = SimpleNamespace(
            mode_applied=False,
            scheduled=(
                SimpleNamespace(
                    outbox_id=OUTBOX_CRIT, notice_id=NOTICE_CRIT,
                    harm_correction=False, safety_adjacent=True, urgency="critical",
                ),
                SimpleNamespace(
                    outbox_id=OUTBOX_ORD, notice_id=NOTICE_NEW,
                    harm_correction=False, safety_adjacent=False, urgency="routine",
                ),
            ),
            deferred_ordinary=(),
            suppressed_duplicates=(),
        )
        with (
            mock.patch.object(worker, "_enclosure"),
            mock.patch.object(worker, "_arm_approved", return_value=2),
            mock.patch.object(worker, "prioritize_pending_dispatches", return_value=se_batch),
            mock.patch.object(worker, "_pending_items", return_value=[OUTBOX_CRIT, OUTBOX_ORD]),
            mock.patch.object(worker, "_resume_stranded", side_effect=fake_resume),
            mock.patch.object(worker, "release_deferred", side_effect=fake_release),
            mock.patch.object(worker, "run_send", side_effect=fake_run_send),
            mock.patch.object(worker, "mark_ambiguous", return_value=0),
            mock.patch.object(worker, "reconcile_ambiguous", return_value={}),
            mock.patch.object(worker.ride_back, "send_due", return_value={}),
        ):
            worker._dispatch(
                _SqlConn(),
                tenant_id=T1,
                adapter=SimpleNamespace(wire="fake"),
                claimant="worker-945",
                send_clock=NOW,
                budget=budget,
            )

        idx_crit = order.index(f"run_send:{OUTBOX_CRIT}")
        idx_routine_release = order.index("release:ordinary") if "release:ordinary" in order else order.index("release:None")
        idx_ord = order.index(f"run_send:{OUTBOX_ORD}")
        self.assertLess(idx_crit, idx_routine_release, f"critical+safety_adjacent ran behind routine tail: {order}")
        self.assertLess(idx_routine_release, idx_ord, f"older routine tail ran behind new routine pending: {order}")

    def test_e2b_release_deferred_and_pending_items_order_by_safety_adjacent_and_urgency(self) -> None:
        """[Side-Kick Finding 2b P0] `release_deferred` and `_pending_items` MUST
        order by `harm_correction`, `safety_adjacent`, and `urgency` (`critical` ->
        `urgent` -> `elevated` -> `routine`) ahead of `high_need` and `due_since`."""
        for tier in (None, "harm_correction", "life_safety", "priority", "ordinary"):
            conn_rel = _SqlConn()
            kw = {"priority_tier": tier} if tier is not None else {}
            send_mod.release_deferred(
                conn_rel,
                tenant_id=T1,
                adapter=SimpleNamespace(wire="fake"),
                send_clock=NOW,
                **kw,
            )
            rel_queries = [
                (sql, params) for sql, params in conn_rel.executed
                if "FROM spine.delivery_projections d" in sql
            ]
            self.assertEqual(len(rel_queries), 1, tier)
            rel_sql, rel_params = rel_queries[0]
            self.assertEqual(rel_params, (T1, NOW))
            self.assertIn("COALESCE(n.safety_adjacent, false) DESC", rel_sql)
            self.assertIn("WHEN 'critical' THEN 0", rel_sql)
            self.assertIn("WHEN 'urgent' THEN 1", rel_sql)
            self.assertIn("bool_or(dd.dep_id IS NOT NULL) DESC", rel_sql)

        conn_pend = _SqlConn()
        worker._pending_items(conn_pend, tenant_id=T1)
        pend_sql = [sql for sql, _p in conn_pend.executed if "FROM spine.outbox" in sql][0]
        self.assertIn("safety_adjacent", pend_sql)
        self.assertIn("WHEN 'critical' THEN 0", pend_sql)

    def test_e2c_active_se_mode_older_critical_high_need_tail_beats_new_urgent_pending(self) -> None:
        """[Side-Kick Finding 2c P0] Under active Serious-Event Mode (`mode_applied=True`),
        an older Tier-2 (`critical + high_need`) queued tail MUST be released BEFORE
        newly arrived Tier-2 (`urgent`) pending notices spend the beat's budget."""
        clock = _ManualClock()
        budget = SendBudget(SEND_BUDGET_SECONDS, clock=clock)
        order: list[str] = []

        def fake_resume(_conn, *, priority_tier=None, **_kw):
            order.append(f"resume:{priority_tier}")
            return {}

        def fake_release(_conn, *, priority_tier=None, **_kw):
            order.append(f"release:{priority_tier}")
            if priority_tier in ("priority", "life_safety"):
                clock.t += 30.0  # older critical+high_need tail uses the beat's budget
                return [{"notice_id": NOTICE_OLD, "accepted": 3}]
            return []

        def fake_run_send(_conn, *, outbox_id, **_kw):
            order.append(f"run_send:{outbox_id}")
            return {"notice_id": NOTICE_NEW, "accepted": 1}

        se_batch = SimpleNamespace(
            mode_applied=True,
            serious_event_mode_id="00000000-0000-4000-8000-000000945f01",
            scheduled=(
                SimpleNamespace(
                    outbox_id=OUTBOX_NEW, notice_id=NOTICE_NEW,
                    harm_correction=False, safety_adjacent=False, urgency="urgent",
                ),
            ),
            deferred_ordinary=(),
            suppressed_duplicates=(),
        )
        with (
            mock.patch.object(worker, "_enclosure"),
            mock.patch.object(worker, "_arm_approved", return_value=1),
            mock.patch.object(worker, "prioritize_pending_dispatches", return_value=se_batch),
            mock.patch.object(worker, "_pending_items", return_value=[OUTBOX_NEW]),
            mock.patch.object(worker, "_resume_stranded", side_effect=fake_resume),
            mock.patch.object(worker, "release_deferred", side_effect=fake_release),
            mock.patch.object(worker, "run_send", side_effect=fake_run_send),
            mock.patch.object(worker, "mark_ambiguous", return_value=0),
            mock.patch.object(worker, "reconcile_ambiguous", return_value={}),
            mock.patch.object(worker.ride_back, "send_due", return_value={}),
        ):
            report = worker._dispatch(
                _SqlConn(),
                tenant_id=T1,
                adapter=SimpleNamespace(wire="fake"),
                claimant="worker-945",
                send_clock=NOW,
                budget=budget,
            )

        self.assertNotIn(
            f"run_send:{OUTBOX_NEW}", order,
            f"new urgent pending ran before older critical+high_need tail: {order}",
        )
        self.assertEqual(report.get("over_budget"), 1)
        self.assertEqual(report["released"], [{"notice_id": NOTICE_OLD, "accepted": 3}])

    def test_e3_crashed_dispatching_notice_resumes_and_activates_before_pass1_release(self) -> None:
        """[Side-Kick Finding 3 P1] `_resume_stranded` MUST run BEFORE Pass-1
        `release_deferred` so a crashed `dispatching` notice with 1 remaining
        `queued` row is resumed and activated on the same beat instead of
        stalling `>= 60s`."""
        clock = _ManualClock()
        budget = SendBudget(SEND_BUDGET_SECONDS, clock=clock)
        order: list[str] = []

        def fake_resume(_conn, *, handled_notice_ids=None, **_kw):
            order.append("resume_stranded")
            if handled_notice_ids is not None:
                handled_notice_ids.add(NOTICE_OLD)
            return {"resumed": 1, "refused": 0}

        def fake_release(_conn, *, exclude_notice_ids=None, **_kw):
            order.append(f"release_deferred:excl={sorted(exclude_notice_ids or ())}")
            return []

        se_batch = SimpleNamespace(
            mode_applied=False, scheduled=(), deferred_ordinary=(), suppressed_duplicates=()
        )
        with (
            mock.patch.object(worker, "_enclosure"),
            mock.patch.object(worker, "_arm_approved", return_value=0),
            mock.patch.object(worker, "prioritize_pending_dispatches", return_value=se_batch),
            mock.patch.object(worker, "_pending_items", return_value=[]),
            mock.patch.object(worker, "_resume_stranded", side_effect=fake_resume),
            mock.patch.object(worker, "release_deferred", side_effect=fake_release),
            mock.patch.object(worker, "mark_ambiguous", return_value=0),
            mock.patch.object(worker, "reconcile_ambiguous", return_value={}),
            mock.patch.object(worker.ride_back, "send_due", return_value={}),
        ):
            report = worker._dispatch(
                _SqlConn(),
                tenant_id=T1,
                adapter=SimpleNamespace(wire="fake"),
                claimant="worker-945",
                send_clock=NOW,
                budget=budget,
            )

        self.assertEqual(
            order,
            ["resume_stranded", f"release_deferred:excl={[NOTICE_OLD]}"],
            f"Pass-1 release_deferred ran before _resume_stranded: {order}",
        )
        self.assertEqual(report.get("resumed"), {"resumed": 1, "refused": 0})

    def test_p0_3vl_no_bare_nullable_urgency_in_order_by_and_p2_hardenings(self) -> None:
        """[Brutal Attacker R3 P0-1 + P2-1/2/3]
        1. Zero bare `n.urgency IN (` in any ORDER BY or WHERE clause of
           `_pending_items`, `release_deferred`, or `_resume_stranded` — every
           clause MUST use `COALESCE(n.urgency, '') IN ('critical', 'urgent')`
           and `COALESCE(n.safety_adjacent, false)` so PostgreSQL 3VL `DESC`
           (`NULLS FIRST`) can NEVER rank an unclassified/orphan notice ahead
           of `critical + safety_adjacent` evacuations.
        2. [P2-1] SIGTERM firing after an earlier row queued into
           `over_budget_stamp_ids` skips the post-loop batch `UPDATE detail`.
        3. [P2-2] `_run_resume_pass` preserves Tier-1 committed `resumed`
           counts when Tier 2 raises.
        4. [P2-3] `_partition_pending_tiers` matches `outbox_id`
           case-insensitively (`lower()`)."""
        # (1) Audit every emitted SQL statement across _pending_items,
        # release_deferred (all 5 tiers), and _resume_stranded (all 5 tiers).
        sqls: list[tuple[str, str]] = []
        c_pend = _SqlConn()
        worker._pending_items(c_pend, tenant_id=T1)
        sqls.extend(("worker._pending_items", s) for s, _p in c_pend.executed if "ORDER BY" in s)

        for tier in (None, "harm_correction", "life_safety", "priority", "ordinary"):
            c_rel = _SqlConn()
            kw = {"priority_tier": tier} if tier is not None else {}
            send_mod.release_deferred(
                c_rel, tenant_id=T1, adapter=SimpleNamespace(wire="fake"),
                send_clock=NOW, **kw,
            )
            sqls.extend((f"release_deferred({tier})", s) for s, _p in c_rel.executed if "ORDER BY" in s)

            c_res = _SqlConn()
            worker._resume_stranded(
                c_res, tenant_id=T1, adapter=SimpleNamespace(wire="fake"),
                send_clock=NOW, **kw,
            )
            sqls.extend((f"_resume_stranded({tier})", s) for s, _p in c_res.executed if "ORDER BY" in s)

        self.assertEqual(len(sqls), 11, f"expected 11 ORDER BY queries, got {len(sqls)}")
        for label, sql in sqls:
            self.assertNotIn(
                "n.urgency IN (", sql,
                f"{label} still has bare nullable `n.urgency IN (` (PG 3VL NULLS FIRST hazard): {sql}",
            )
            self.assertIn("COALESCE(n.urgency, '') IN ('critical', 'urgent')", sql, label)
            self.assertIn("COALESCE(n.safety_adjacent, false)", sql, label)

        # Simulate PG 3VL DESC (`NULLS FIRST`) evaluation of the expression to
        # witness why COALESCE prevents NULL > TRUE inversion.
        def _pg_3vl_desc_key(hc, sa, urg, *, coalesced: bool):
            def _pg_or(a, b):
                if a is True or b is True:
                    return True
                if a is False and b is False:
                    return False
                return None

            urg_in = (urg in ("critical", "urgent")) if (coalesced or urg is not None) else None
            sa_val = bool(sa) if coalesced else sa
            hc_val = bool(hc) if coalesced else hc
            ls_val = _pg_or(sa_val, urg_in)
            # In PostgreSQL `ORDER BY bool_expr DESC`, NULLS FIRST: None < True < False
            rank = lambda v: 0 if v is None else (1 if v is True else 2)  # noqa: E731
            return (rank(hc_val), rank(ls_val), rank(sa_val))

        unclassified = (False, False, None)
        evacuation = (False, True, "critical")
        # Without COALESCE, PG 3VL sorts unclassified AHEAD of evacuation!
        self.assertLess(
            _pg_3vl_desc_key(*unclassified, coalesced=False),
            _pg_3vl_desc_key(*evacuation, coalesced=False),
        )
        # With COALESCE, evacuation strictly beats unclassified!
        self.assertLess(
            _pg_3vl_desc_key(*evacuation, coalesced=True),
            _pg_3vl_desc_key(*unclassified, coalesced=True),
        )

        # (2) [P2-1] SIGTERM firing mid-loop suppresses post-loop batch UPDATE.
        clock = _ManualClock(1000.0)
        stop_calls = [0]

        def flip_on_third() -> bool:
            stop_calls[0] += 1
            return stop_calls[0] >= 4

        budget_p2 = SendBudget(SEND_BUDGET_SECONDS, clock=clock, stop=flip_on_third)
        clock.t += SEND_BUDGET_SECONDS  # time spent on row 1, stop fires on row 2
        rows_p2 = [
            (DELIV_1, "r1", "+14155550161", "tok-1", "sms", NOW, None),
            (DELIV_2, "r2", "+14155550162", "tok-2", "sms", NOW, None),
        ]
        conn_p2 = _SqlConn(
            lambda sql, _p: list(rows_p2) if "FROM spine.delivery_projections" in sql else []
        )
        with (
            mock.patch.object(send_mod, "_enclosure"),
            mock.patch.object(
                send_mod, "_signed_head",
                return_value=("Fictional alert.", "routine", False, False, ()),
            ),
            mock.patch.object(send_mod, "_signed_audience", return_value=((), (), ())),
            mock.patch.object(
                send_mod, "_consent_why",
                return_value={(r[1], "sms"): (r[2], None) for r in rows_p2},
            ),
        ):
            send_mod._drive_queued(
                conn_p2, tenant_id=T1, card_id=CARD_1, notice_id=NOTICE_OLD,
                adapters={"sms": SimpleNamespace(wire="fake")},
                send_clock=NOW, budget=budget_p2,
            )
        self.assertTrue(budget_p2.stopped())
        self.assertFalse(
            any(sql.startswith("UPDATE spine.delivery_projections SET detail =") for sql, _p in conn_p2.executed),
            "post-loop batch UPDATE must not run once SIGTERM fired",
        )

        # (3) [P2-2] `_run_resume_pass` preserves Tier-1 committed counts if Tier 2 raises.
        def fake_resume_err(_conn, *, priority_tier=None, defer_lower_tiers=None, **_kw):
            if defer_lower_tiers is not None:
                defer_lower_tiers["life_safety"].append(NOTICE_OLD)
                return {"resumed": 2, "refused": 0}
            if priority_tier == "life_safety":
                raise RuntimeError("tier2 transient")
            return {}

        se_hc = SimpleNamespace(
            mode_applied=False,
            scheduled=(
                SimpleNamespace(
                    outbox_id=OUTBOX_HC.upper(), notice_id=NOTICE_HC_NEW,
                    harm_correction=True, safety_adjacent=True, urgency="urgent",
                ),
            ),
            deferred_ordinary=(),
            suppressed_duplicates=(),
        )
        # (4) [P2-3] Uppercase outbox_id in se_batch.scheduled matches lowercase pending_ids.
        t1, t2, t3 = worker._partition_pending_tiers(se_hc, [OUTBOX_HC.lower()])
        self.assertEqual((t1, t2, t3), ([OUTBOX_HC.lower()], [], []))

        with (
            mock.patch.object(worker, "_enclosure"),
            mock.patch.object(worker, "_arm_approved", return_value=1),
            mock.patch.object(worker, "prioritize_pending_dispatches", return_value=se_hc),
            mock.patch.object(worker, "_pending_items", return_value=[OUTBOX_HC.lower()]),
            mock.patch.object(worker, "_resume_stranded", side_effect=fake_resume_err),
            mock.patch.object(worker, "release_deferred", return_value=[]),
            mock.patch.object(worker, "run_send", return_value={"notice_id": NOTICE_HC_NEW, "accepted": 1}),
            mock.patch.object(worker, "mark_ambiguous", return_value=0),
            mock.patch.object(worker, "reconcile_ambiguous", return_value={}),
            mock.patch.object(worker.ride_back, "send_due", return_value={}),
        ):
            rep = worker._dispatch(
                _SqlConn(), tenant_id=T1, adapter=SimpleNamespace(wire="fake"),
                claimant="worker-945", send_clock=NOW,
                budget=SendBudget(SEND_BUDGET_SECONDS, clock=_ManualClock()),
            )
        self.assertEqual(rep["resumed"].get("resumed"), 2, rep["resumed"])
        self.assertIn("RuntimeError: tier2 transient", rep["resumed"].get("error", ""))

    def test_r2_e1a_routine_stranded_never_starves_tier1_or_tier2_queued_when_no_priority_pending(self) -> None:
        """[Side-Kick R2 Finding 1 P0 — E1A] Even when `tier1_pending` and
        `tier2_pending` are empty, a Tier-3 `routine` stranded `dispatching`
        notice MUST NOT resume ahead of Tier-1 (`harm_correction`) or Tier-2
        (`critical+safety_adjacent`) queued rows."""
        order: list[str] = []

        def fake_resume_send(_conn, *, notice_id, **_kw):
            order.append(f"resume_send:{notice_id}")
            return {"notice_id": notice_id, "accepted": 1}

        def fake_release(_conn, *, priority_tier=None, **_kw):
            order.append(f"release:{priority_tier}")
            return []

        def handler(sql, _p):
            if "FROM spine.notices n" in sql and "dispatching" in sql:
                return [(NOTICE_OLD, "ordinary")]
            return []

        se_batch = SimpleNamespace(
            mode_applied=False, scheduled=(), deferred_ordinary=(), suppressed_duplicates=()
        )
        with (
            mock.patch.object(worker, "_enclosure"),
            mock.patch.object(worker, "_arm_approved", return_value=0),
            mock.patch.object(worker, "prioritize_pending_dispatches", return_value=se_batch),
            mock.patch.object(worker, "_pending_items", return_value=[]),
            mock.patch.object(worker, "verify_hold_epoch"),
            mock.patch.object(worker, "check_sendable"),
            mock.patch.object(worker, "resume_send", side_effect=fake_resume_send),
            mock.patch.object(worker, "release_deferred", side_effect=fake_release),
            mock.patch.object(worker, "mark_ambiguous", return_value=0),
            mock.patch.object(worker, "reconcile_ambiguous", return_value={}),
            mock.patch.object(worker.ride_back, "send_due", return_value={}),
        ):
            worker._dispatch(
                _SqlConn(handler),
                tenant_id=T1,
                adapter=SimpleNamespace(wire="fake"),
                claimant="worker-945",
                send_clock=NOW,
                budget=SendBudget(SEND_BUDGET_SECONDS, clock=_ManualClock()),
            )

        self.assertEqual(
            order,
            [
                "release:harm_correction",
                "release:life_safety",
                f"resume_send:{NOTICE_OLD}",
                "release:ordinary",
            ],
            f"Tier-3 routine stranded notice inverted ahead of Tier-1/Tier-2 queued: {order}",
        )

    def test_r2_e1b_urgent_stranded_never_starves_tier1_harm_correction_queued(self) -> None:
        """[Side-Kick R2 Finding 1 P0 — E1B] Even when `tier1_pending` is empty,
        a Tier-2 `urgent` stranded `dispatching` notice MUST NOT resume ahead of
        a Tier-1 `harm_correction` queued tail."""
        for label, pending_items, scheduled in (
            ("no_priority_pending", [], ()),
            (
                "with_tier2_pending",
                [OUTBOX_NEW],
                (
                    SimpleNamespace(
                        outbox_id=OUTBOX_NEW, notice_id=NOTICE_NEW,
                        harm_correction=False, safety_adjacent=False, urgency="urgent",
                    ),
                ),
            ),
        ):
            with self.subTest(case=label):
                order: list[str] = []

                def fake_resume_send(_conn, *, notice_id, **_kw):
                    order.append(f"resume_send:{notice_id}")
                    return {"notice_id": notice_id, "accepted": 1}

                def fake_release(_conn, *, priority_tier=None, **_kw):
                    order.append(f"release:{priority_tier}")
                    return []

                def fake_run_send(_conn, *, outbox_id, **_kw):
                    order.append(f"run_send:{outbox_id}")
                    return {"notice_id": NOTICE_NEW, "accepted": 1}

                def handler(sql, _p):
                    if "FROM spine.notices n" in sql and "dispatching" in sql:
                        return [(NOTICE_OLD, "life_safety")]
                    return []

                se_batch = SimpleNamespace(
                    mode_applied=False, scheduled=scheduled,
                    deferred_ordinary=(), suppressed_duplicates=(),
                )
                with (
                    mock.patch.object(worker, "_enclosure"),
                    mock.patch.object(worker, "_arm_approved", return_value=len(pending_items)),
                    mock.patch.object(worker, "prioritize_pending_dispatches", return_value=se_batch),
                    mock.patch.object(worker, "_pending_items", return_value=list(pending_items)),
                    mock.patch.object(worker, "verify_hold_epoch"),
                    mock.patch.object(worker, "check_sendable"),
                    mock.patch.object(worker, "resume_send", side_effect=fake_resume_send),
                    mock.patch.object(worker, "release_deferred", side_effect=fake_release),
                    mock.patch.object(worker, "run_send", side_effect=fake_run_send),
                    mock.patch.object(worker, "mark_ambiguous", return_value=0),
                    mock.patch.object(worker, "reconcile_ambiguous", return_value={}),
                    mock.patch.object(worker.ride_back, "send_due", return_value={}),
                ):
                    worker._dispatch(
                        _SqlConn(handler),
                        tenant_id=T1,
                        adapter=SimpleNamespace(wire="fake"),
                        claimant="worker-945",
                        send_clock=NOW,
                        budget=SendBudget(SEND_BUDGET_SECONDS, clock=_ManualClock()),
                    )

                self.assertIn("release:harm_correction", order, order)
                self.assertIn(f"resume_send:{NOTICE_OLD}", order, order)
                self.assertLess(
                    order.index("release:harm_correction"),
                    order.index(f"resume_send:{NOTICE_OLD}"),
                    f"Tier-2 urgent stranded ran ahead of Tier-1 harm_correction queued: {order}",
                )

    def test_r2_e2_tx2_pending_tier1_tier2_absent_from_tx1_se_batch_preserves_priority(self) -> None:
        """[Side-Kick R2 Finding 2 P1 — E2] Tier-1 (`harm_correction`) and Tier-2
        (`critical+safety_adjacent`) pending notices returned by Tx-2 `_pending_items`
        (absent from Tx-1 `se_batch.scheduled` due to commit skew or UUID whitespace)
        MUST NOT be demoted to Tier 3 behind older `routine` queued tails."""
        # Verify `_pending_items` itself selects all 4 priority metadata columns.
        conn_p = _SqlConn(
            lambda sql, _p: [(OUTBOX_HC, True, True, "urgent")] if "FROM spine.outbox" in sql else []
        )
        got_rows = worker._pending_items(conn_p, tenant_id=T1)
        self.assertEqual(got_rows, [(OUTBOX_HC, True, True, "urgent")])
        pend_sql = [sql for sql, _p in conn_p.executed if "FROM spine.outbox" in sql][0]
        self.assertIn("COALESCE(n.harm_correction, false)", pend_sql)
        self.assertIn("COALESCE(n.safety_adjacent, false)", pend_sql)
        self.assertIn("n.urgency", pend_sql)

        # End-to-end `_dispatch` with EMPTY Tx-1 `se_batch.scheduled` and Tx-2
        # `_pending_items` carrying Tier-1 HC, Tier-2 critical, Tier-3 routine.
        order: list[str] = []

        def fake_release(_conn, *, priority_tier=None, **_kw):
            order.append(f"release:{priority_tier}")
            return []

        def fake_run_send(_conn, *, outbox_id, **_kw):
            order.append(f"run_send:{outbox_id}")
            nid = (
                NOTICE_HC_NEW if outbox_id == OUTBOX_HC
                else (NOTICE_CRIT if outbox_id == OUTBOX_CRIT else NOTICE_NEW)
            )
            return {"notice_id": nid, "accepted": 1}

        se_empty = SimpleNamespace(
            mode_applied=False, scheduled=(), deferred_ordinary=(), suppressed_duplicates=()
        )
        tx2_pending = [
            (OUTBOX_HC, True, True, "urgent"),
            (OUTBOX_CRIT, False, True, "critical"),
            (OUTBOX_ORD, False, False, "routine"),
        ]
        with (
            mock.patch.object(worker, "_enclosure"),
            mock.patch.object(worker, "_arm_approved", return_value=3),
            mock.patch.object(worker, "prioritize_pending_dispatches", return_value=se_empty),
            mock.patch.object(worker, "_pending_items", return_value=tx2_pending),
            mock.patch.object(worker, "_resume_stranded", return_value={}),
            mock.patch.object(worker, "release_deferred", side_effect=fake_release),
            mock.patch.object(worker, "run_send", side_effect=fake_run_send),
            mock.patch.object(worker, "mark_ambiguous", return_value=0),
            mock.patch.object(worker, "reconcile_ambiguous", return_value={}),
            mock.patch.object(worker.ride_back, "send_due", return_value={}),
        ):
            worker._dispatch(
                _SqlConn(),
                tenant_id=T1,
                adapter=SimpleNamespace(wire="fake"),
                claimant="worker-945",
                send_clock=NOW,
                budget=SendBudget(SEND_BUDGET_SECONDS, clock=_ManualClock()),
            )

        self.assertEqual(
            order,
            [
                "release:harm_correction",
                f"run_send:{OUTBOX_HC}",
                "release:life_safety",
                f"run_send:{OUTBOX_CRIT}",
                "release:ordinary",
                f"run_send:{OUTBOX_ORD}",
            ],
            f"Tx-2 pending priority notices were demoted below routine tail: {order}",
        )

    def test_r2_e3_tier1_resume_error_preserves_tier2_resumed_and_refused_counts(self) -> None:
        """[Side-Kick R2 P2 — E3] If Tier-1 `_resume_stranded` raises, committed
        `resumed`/`refused` counts from Tier 2 / Tier 3 MUST still be preserved
        in `report['resumed']` alongside `error`."""
        def fake_resume(_conn, *, defer_lower_tiers=None, preloaded_notice_ids=None, **_kw):
            if defer_lower_tiers is not None:
                defer_lower_tiers["life_safety"].append(NOTICE_OLD)
                raise RuntimeError("tier1 boom")
            if preloaded_notice_ids:
                return {"resumed": 3, "refused": 1}
            return {}

        se_hc = SimpleNamespace(
            mode_applied=False,
            scheduled=(
                SimpleNamespace(
                    outbox_id=OUTBOX_HC, notice_id=NOTICE_HC_NEW,
                    harm_correction=True, safety_adjacent=True, urgency="urgent",
                ),
            ),
            deferred_ordinary=(),
            suppressed_duplicates=(),
        )
        with (
            mock.patch.object(worker, "_enclosure"),
            mock.patch.object(worker, "_arm_approved", return_value=1),
            mock.patch.object(worker, "prioritize_pending_dispatches", return_value=se_hc),
            mock.patch.object(worker, "_pending_items", return_value=[OUTBOX_HC]),
            mock.patch.object(worker, "_resume_stranded", side_effect=fake_resume),
            mock.patch.object(worker, "release_deferred", return_value=[]),
            mock.patch.object(worker, "run_send", return_value={"notice_id": NOTICE_HC_NEW, "accepted": 1}),
            mock.patch.object(worker, "mark_ambiguous", return_value=0),
            mock.patch.object(worker, "reconcile_ambiguous", return_value={}),
            mock.patch.object(worker.ride_back, "send_due", return_value={}),
        ):
            rep = worker._dispatch(
                _SqlConn(),
                tenant_id=T1,
                adapter=SimpleNamespace(wire="fake"),
                claimant="worker-945",
                send_clock=NOW,
                budget=SendBudget(SEND_BUDGET_SECONDS, clock=_ManualClock()),
            )
        self.assertEqual(rep["resumed"].get("error"), "RuntimeError: tier1 boom")
        self.assertEqual(rep["resumed"].get("resumed"), 3, rep["resumed"])
        self.assertEqual(rep["resumed"].get("refused"), 1, rep["resumed"])

    def test_mq_rc1_fresh_single_notice_preserves_recipient_ref_order_on_mid_flight_expiry(self) -> None:
        """[MQ Root Cause 1] On a fresh single-beat notice (no prior beat's
        `OVER_BUDGET_DEFERRED_PREFIX` stamp), `_drive_queued` MUST preserve
        the classic deterministic `ORDER BY recipient_ref, channel` order
        pinned by `test_journey_b_expiry_reach_holder.py:566` and
        `test_dispatch_expiry_attack_r6.py:368`:
          - `a-reached..e-flying` go BEFORE `f-highneed` (so mid-flight expiry
            during `e-flying` leaves `f-highneed` queued -> 1 held row withdrawn);
          - `wf-m-zed` goes BEFORE `wf-q-opal` and `wf-r-hugh` (`high_need=True`);
          - Zero `declared_dependencies` lookup runs on a fresh notice.
        On Beat 2+ (once rows carry `OVER_BUDGET_DEFERRED_PREFIX`), `high_need`
        jumps to the front."""
        traces = [
            {"reason_refs": [MEM_ORD], "high_need": False},
            {"reason_refs": [DEP_HIGH], "high_need": True},
        ]

        # Subcase A: `test_journey_b_expiry_reach_holder` shape (e-flying expires
        # mid-flight before f-highneed email is driven).
        jb_rows = [
            (DELIV_1, "hall-a-reached", "+14155550101", "tok-a", "sms", NOW, None),
            (DELIV_2, "hall-e-flying", "+14155550105", "tok-e", "sms", NOW, None),
            (DELIV_3, "hall-f-highneed", "f-highneed@example.edu", "tok-f", "email", NOW, None),
        ]
        jb_sent: list[str] = []
        expired = [False]

        class _ExpiringSms:
            wire = "fake"

            def send(self, *, endpoint, body, client_ref):
                jb_sent.append(endpoint)
                if endpoint == "+14155550105":
                    expired[0] = True
                return f"SM-{len(jb_sent)}"

        class _Mail:
            wire = "fake"

            def send(self, *, endpoint, body, client_ref, subject):
                jb_sent.append(endpoint)
                return f"EM-{len(jb_sent)}"

        def _turn_open(*_a, **_kw):
            if expired[0]:
                raise EpochStale("notice expired mid-flight")

        jb_conn = _SqlConn(
            lambda sql, _p: list(jb_rows)
            if "FROM spine.delivery_projections" in sql
            else ([("hall-f-highneed",)] if "FROM spine.declared_dependencies" in sql else [])
        )
        jb_consent = {
            ("hall-a-reached", "sms"): ("+14155550101", None),
            ("hall-e-flying", "sms"): ("+14155550105", None),
            ("hall-f-highneed", "email"): ("f-highneed@example.edu", None),
        }
        with (
            mock.patch.object(send_mod, "_enclosure"),
            mock.patch.object(
                send_mod, "_signed_head",
                return_value=("Fictional alert.", "urgent", False, False, traces),
            ),
            mock.patch.object(send_mod, "_signed_audience", return_value=((), (), ())),
            mock.patch.object(send_mod, "_traces_by_member", return_value={}),
            mock.patch.object(send_mod, "_consent_why", return_value=jb_consent),
            mock.patch.object(send_mod, "_turn_is_open", side_effect=_turn_open),
            mock.patch.object(send_mod, "_move", return_value=False),
        ):
            with self.assertRaises(EpochStale):
                send_mod._drive_queued(
                    jb_conn,
                    tenant_id=T1,
                    card_id=CARD_1,
                    notice_id=NOTICE_OLD,
                    adapters={"sms": _ExpiringSms(), "email": _Mail()},
                    send_clock=NOW,
                    budget=SendBudget(SEND_BUDGET_SECONDS, clock=_ManualClock()),
                )
        self.assertEqual(
            jb_sent,
            ["+14155550101", "+14155550105"],
            f"f-highneed jumped ahead of e-flying on fresh notice: {jb_sent}",
        )
        self.assertFalse(
            any("declared_dependencies" in sql for sql, _p in jb_conn.executed),
            "fresh single-beat notice should not query declared_dependencies",
        )

        # Subcase B: `test_dispatch_expiry_attack_r6` shape (`wf-m-zed` hook
        # observes `wf-q-opal` and `wf-r-hugh` [high_need=True] still unsent).
        r6_rows = [
            (DELIV_1, "wf-m-zed-aaa", "+12015550101", "tok-z", "sms", NOW, None),
            (DELIV_2, "wf-q-opal-aaa", "+12015550102", "tok-o", "sms", NOW, None),
            (DELIV_3, "wf-r-hugh-aaa", "+12015550103", "tok-h", "sms", NOW, None),
        ]
        r6_sent: list[str] = []
        observed_before_zed: list[str] = []

        class _HeldAtZed:
            wire = "fake"

            def send(self, *, endpoint, body, client_ref):
                if endpoint == "+12015550101":
                    observed_before_zed.extend(r6_sent)
                r6_sent.append(endpoint)
                return f"SM-r6-{len(r6_sent)}"

        r6_conn = _SqlConn(
            lambda sql, _p: list(r6_rows)
            if "FROM spine.delivery_projections" in sql
            else ([("wf-r-hugh-aaa",)] if "FROM spine.declared_dependencies" in sql else [])
        )
        r6_consent = {(r[1], "sms"): (r[2], None) for r in r6_rows}
        with (
            mock.patch.object(send_mod, "_enclosure"),
            mock.patch.object(
                send_mod, "_signed_head",
                return_value=("Fictional alert.", "elevated", False, False, traces),
            ),
            mock.patch.object(send_mod, "_signed_audience", return_value=((), (), ())),
            mock.patch.object(send_mod, "_traces_by_member", return_value={}),
            mock.patch.object(send_mod, "_consent_why", return_value=r6_consent),
            mock.patch.object(send_mod, "_turn_is_open"),
            mock.patch.object(send_mod, "_move", return_value=False),
        ):
            send_mod._drive_queued(
                r6_conn,
                tenant_id=T1,
                card_id=CARD_1,
                notice_id=NOTICE_OLD,
                adapters={"sms": _HeldAtZed()},
                send_clock=NOW,
                budget=SendBudget(SEND_BUDGET_SECONDS, clock=_ManualClock()),
            )
        self.assertEqual(
            observed_before_zed,
            [],
            f"hugh (high_need) was sent before zed on fresh notice: {observed_before_zed}",
        )
        self.assertEqual(r6_sent, ["+12015550101", "+12015550102", "+12015550103"])

    def test_mq_rc2a_beat1_newly_minted_refused_seal_notices_alarm_and_record_words_refused(self) -> None:
        """[MQ Root Cause 2 — Beat-1 refused-seal alarm] Reproduces
        `test_refused_seal_attack_r1.py:230`, `test_notice_page_content_attack_r1.py:532`,
        and `test_dispatch_expiry_refused.py:121`:
        When Pass-1 `release_deferred` runs before `_drive_pending_batch` (setting
        `released_early = True`) and `run_send` mints newly approved refused-seal
        notice(s) then raises `ValueError`, Pass-2 `release_deferred` MUST still
        inspect those notice(s) on Beat 1 so `words_refused` is recorded and
        `_dispatch` raises `_Partial` naming every `notice '...' (<kind>)`."""
        cases = (
            (
                "tier3_multi_refusals",
                [OUTBOX_ORD, OUTBOX_NEW],
                (
                    SimpleNamespace(
                        outbox_id=OUTBOX_ORD, notice_id=NOTICE_OLD,
                        harm_correction=False, safety_adjacent=False, urgency="elevated",
                    ),
                    SimpleNamespace(
                        outbox_id=OUTBOX_NEW, notice_id=NOTICE_NEW,
                        harm_correction=False, safety_adjacent=False, urgency="elevated",
                    ),
                ),
                {NOTICE_OLD: "seal", NOTICE_NEW: "legacy"},
            ),
            (
                "tier2_urgent_refusal",
                [OUTBOX_CRIT],
                (
                    SimpleNamespace(
                        outbox_id=OUTBOX_CRIT, notice_id=NOTICE_CRIT,
                        harm_correction=False, safety_adjacent=False, urgency="urgent",
                    ),
                ),
                {NOTICE_CRIT: "legacy"},
            ),
            (
                "tier1_harm_correction_refusal",
                [OUTBOX_HC],
                (
                    SimpleNamespace(
                        outbox_id=OUTBOX_HC, notice_id=NOTICE_HC_NEW,
                        harm_correction=True, safety_adjacent=True, urgency="urgent",
                    ),
                ),
                {NOTICE_HC_NEW: "belt"},
            ),
        )
        for label, pending_oids, scheduled, expected_kinds in cases:
            with self.subTest(case=label):
                release_calls: list[dict] = []

                def fake_release(_conn, *, priority_tier=None, only_notice_ids=None,
                                 exclude_notice_ids=None, **_kw):
                    release_calls.append({
                        "tier": priority_tier,
                        "only": sorted(only_notice_ids) if only_notice_ids is not None else None,
                        "exclude": sorted(exclude_notice_ids) if exclude_notice_ids is not None else None,
                    })
                    if only_notice_ids is not None:
                        return [
                            {"notice_id": nid, "words_refused": expected_kinds[nid]}
                            for nid in sorted(only_notice_ids)
                            if nid in expected_kinds
                        ]
                    return []

                se_batch = SimpleNamespace(
                    mode_applied=False,
                    scheduled=scheduled,
                    deferred_ordinary=(),
                    suppressed_duplicates=(),
                )
                with (
                    mock.patch.object(worker, "_enclosure"),
                    mock.patch.object(worker, "_arm_approved", return_value=len(pending_oids)),
                    mock.patch.object(worker, "prioritize_pending_dispatches", return_value=se_batch),
                    mock.patch.object(worker, "_pending_items", return_value=list(pending_oids)),
                    mock.patch.object(worker, "_resume_stranded", return_value={}),
                    mock.patch.object(worker, "release_deferred", side_effect=fake_release),
                    mock.patch.object(
                        worker, "run_send",
                        side_effect=ValueError("notice seal refused at wire"),
                    ),
                    mock.patch.object(worker, "mark_ambiguous", return_value=0),
                    mock.patch.object(worker, "reconcile_ambiguous", return_value={}),
                    mock.patch.object(worker.ride_back, "send_due", return_value={}),
                ):
                    with self.assertRaises(worker._Partial) as raised:
                        worker._dispatch(
                            _SqlConn(),
                            tenant_id=T1,
                            adapter=SimpleNamespace(wire="fake"),
                            claimant="worker-945",
                            send_clock=NOW,
                            budget=SendBudget(SEND_BUDGET_SECONDS, clock=_ManualClock()),
                        )

                alarm = str(raised.exception)
                for nid, kind in expected_kinds.items():
                    self.assertIn(f"notice {nid!r} ({kind})", alarm)
                self.assertIn("released", raised.exception.report)
                released_by_nid = {
                    e["notice_id"]: e for e in raised.exception.report["released"]
                }
                for nid, kind in expected_kinds.items():
                    self.assertEqual(released_by_nid.get(nid, {}).get("words_refused"), kind)
                self.assertEqual(
                    release_calls[-1]["only"],
                    sorted(expected_kinds),
                    f"Pass-2 release_deferred should target exact refused notices: {release_calls}",
                )

    def test_mq_rc2b_beat1_refused_seal_record_write_operational_error_propagates(self) -> None:
        """[MQ Root Cause 2 — DB error on refusal write] Reproduces
        `test_refused_seal_holds_nobody_back.py:499` (`point="the refusal's write"`):
        On Beat 1 when `run_send` mints a refused-seal notice and raises `ValueError`,
        Pass-2 `release_deferred` calls `record_unsendable`; an `OperationalError`
        injected on `UPDATE ... SET detail ... IS DISTINCT FROM` MUST propagate out
        of `_dispatch` (never swallowed into `{}`)."""
        minted = [False]

        def fake_run_send(_conn, **_kw):
            minted[0] = True
            raise ValueError(f"notice {NOTICE_NEW!r}: legacy seal")

        def db_handler(sql, _params):
            if "FROM spine.delivery_projections d" in sql:
                return [(NOTICE_NEW, CARD_1, NOW)] if minted[0] else []
            if "SET detail" in sql and "IS DISTINCT FROM" in sql:
                raise OperationalError("the server closed the connection")
            return []

        se_batch = SimpleNamespace(
            mode_applied=False,
            scheduled=(
                SimpleNamespace(
                    outbox_id=OUTBOX_NEW, notice_id=NOTICE_NEW,
                    harm_correction=False, safety_adjacent=False, urgency="elevated",
                ),
            ),
            deferred_ordinary=(),
            suppressed_duplicates=(),
        )
        with (
            mock.patch.object(worker, "_enclosure"),
            mock.patch.object(worker, "_arm_approved", return_value=1),
            mock.patch.object(worker, "prioritize_pending_dispatches", return_value=se_batch),
            mock.patch.object(worker, "_pending_items", return_value=[OUTBOX_NEW]),
            mock.patch.object(worker, "_resume_stranded", return_value={}),
            mock.patch.object(worker, "run_send", side_effect=fake_run_send),
            mock.patch.object(worker, "mark_ambiguous", return_value=0),
            mock.patch.object(worker, "reconcile_ambiguous", return_value={}),
            mock.patch.object(worker.ride_back, "send_due", return_value={}),
            mock.patch.object(send_mod, "_enclosure"),
            mock.patch.object(send_mod, "verify_hold_epoch", return_value=None),
            mock.patch.object(
                send_mod, "check_sendable",
                side_effect=send_mod.LegacySeal(f"notice {NOTICE_NEW!r}: legacy"),
            ),
        ):
            with self.assertRaises(OperationalError) as caught:
                worker._dispatch(
                    _SqlConn(db_handler),
                    tenant_id=T1,
                    adapter=SimpleNamespace(wire="fake"),
                    claimant="worker-945",
                    send_clock=NOW,
                    budget=SendBudget(SEND_BUDGET_SECONDS, clock=_ManualClock()),
                )
        self.assertIn("the server closed the connection", str(caught.exception))

    def test_mq_rc2c_beat1_refused_seal_spent_budget_tx2_skew_sigterm_and_clean_count(self) -> None:
        """[MQ Root Cause 2 edge cases]:
        1. Tight/spent budget: refused-seal notice A fails in `_drive_pending_batch`,
           then notice B spends the rest of `budget` (`budget.spent() == True`,
           `budget.stopped() == False`). Pass-2 `release_deferred` STILL runs for
           notice A with `budget_available=False`, records `words_refused`, and
           raises `_Partial` without opening any wire.
        2. Tx-2 skew: refused `outbox_id` absent from Tx-1 `se_batch.scheduled`
           falls back to `exclude_notice_ids = pass1_notice_ids | skip_refused`
           (excluding already-succeeded `tier3` notices too).
        3. SIGTERM (F9): when `budget.stopped()` fires, Pass 2 does NOT run.
        4. Mid-drive `EpochStale` in `_drive_pending_batch`: triggers targeted Pass-2
           `release_deferred` so an epoch-refused notice with bad words still alarms.
        5. Clean beat (zero refused `run_send`, zero `resent`): Pass 2 does NOT run
           (`release_deferred.call_count == 1`)."""
        # (1) Spent budget after refused-seal notice A + slow valid notice B
        clock = _ManualClock(1000.0)
        budget = SendBudget(SEND_BUDGET_SECONDS, clock=clock)
        minted_a = [False]
        verify_kwargs: list[dict] = []

        def fake_run_send_spent(_conn, *, outbox_id, **_kw):
            if outbox_id == OUTBOX_ORD:
                minted_a[0] = True
                raise ValueError(f"notice {NOTICE_OLD!r}: legacy")
            clock.t += SEND_BUDGET_SECONDS  # notice B spends the beat's budget
            return {"notice_id": NOTICE_NEW, "accepted": 3}

        def fake_verify(_conn, **kw):
            verify_kwargs.append(kw)
            return None

        def db_spent(sql, _p):
            if "FROM spine.delivery_projections d" in sql:
                return [(NOTICE_OLD, CARD_1, NOW)] if minted_a[0] else []
            return []

        se_two = SimpleNamespace(
            mode_applied=False,
            scheduled=(
                SimpleNamespace(
                    outbox_id=OUTBOX_ORD, notice_id=NOTICE_OLD,
                    harm_correction=False, safety_adjacent=False, urgency="elevated",
                ),
                SimpleNamespace(
                    outbox_id=OUTBOX_NEW, notice_id=NOTICE_NEW,
                    harm_correction=False, safety_adjacent=False, urgency="elevated",
                ),
            ),
            deferred_ordinary=(),
            suppressed_duplicates=(),
        )
        with (
            mock.patch.object(worker, "_enclosure"),
            mock.patch.object(worker, "_arm_approved", return_value=2),
            mock.patch.object(worker, "prioritize_pending_dispatches", return_value=se_two),
            mock.patch.object(worker, "_pending_items", return_value=[OUTBOX_ORD, OUTBOX_NEW]),
            mock.patch.object(worker, "_resume_stranded", return_value={}),
            mock.patch.object(worker, "run_send", side_effect=fake_run_send_spent),
            mock.patch.object(worker, "mark_ambiguous", return_value=0),
            mock.patch.object(worker, "reconcile_ambiguous", return_value={}),
            mock.patch.object(worker.ride_back, "send_due", return_value={}),
            mock.patch.object(send_mod, "_enclosure"),
            mock.patch.object(send_mod, "verify_hold_epoch", side_effect=fake_verify),
            mock.patch.object(
                send_mod, "check_sendable",
                side_effect=send_mod.LegacySeal(f"notice {NOTICE_OLD!r}: legacy"),
            ),
            mock.patch.object(send_mod, "record_unsendable", return_value=True) as m_rec,
            mock.patch.object(send_mod, "_drive_queued") as m_drive,
        ):
            with self.assertRaises(worker._Partial) as caught:
                worker._dispatch(
                    _SqlConn(db_spent),
                    tenant_id=T1,
                    adapter=SimpleNamespace(wire="fake"),
                    claimant="worker-945",
                    send_clock=NOW,
                    budget=budget,
                )
        self.assertTrue(budget.spent())
        self.assertFalse(budget.stopped())
        self.assertIn(f"notice {NOTICE_OLD!r} (legacy)", str(caught.exception))
        m_rec.assert_called_once()
        m_drive.assert_not_called()
        self.assertEqual(len(verify_kwargs), 1)
        self.assertIs(verify_kwargs[0]["budget_available"], False)
        self.assertIs(verify_kwargs[0]["stamp_thaw"], False)

        # (2) Tx-2 skew fallback: refused outbox_id absent from Tx-1 se_batch.scheduled
        pass2_calls: list[dict] = []

        def fake_rel_skew(_conn, *, only_notice_ids=None, exclude_notice_ids=None, **_kw):
            pass2_calls.append({
                "only": sorted(only_notice_ids) if only_notice_ids is not None else None,
                "exclude": sorted(exclude_notice_ids) if exclude_notice_ids is not None else None,
            })
            if len(pass2_calls) == 1:
                return [{"notice_id": NOTICE_HC_OLD, "epoch_refused": "frozen"}]
            return [{"notice_id": NOTICE_NEW, "words_refused": "malformed"}]

        def fake_send_skew(_conn, *, outbox_id, **_kw):
            if outbox_id == OUTBOX_ORD:
                return {"notice_id": NOTICE_OLD, "accepted": 1}
            raise ValueError(f"notice {NOTICE_NEW!r}: malformed")

        se_empty = SimpleNamespace(
            mode_applied=False, scheduled=(), deferred_ordinary=(), suppressed_duplicates=()
        )
        with (
            mock.patch.object(worker, "_enclosure"),
            mock.patch.object(worker, "_arm_approved", return_value=2),
            mock.patch.object(worker, "prioritize_pending_dispatches", return_value=se_empty),
            mock.patch.object(worker, "_pending_items", return_value=[OUTBOX_ORD, OUTBOX_NEW]),
            mock.patch.object(worker, "_resume_stranded", return_value={}),
            mock.patch.object(worker, "release_deferred", side_effect=fake_rel_skew),
            mock.patch.object(worker, "run_send", side_effect=fake_send_skew),
            mock.patch.object(worker, "mark_ambiguous", return_value=0),
            mock.patch.object(worker, "reconcile_ambiguous", return_value={}),
            mock.patch.object(worker, "check_sendable"),
            mock.patch.object(worker.ride_back, "send_due", return_value={}),
        ):
            with self.assertRaises(worker._Partial) as caught_skew:
                worker._dispatch(
                    _SqlConn(),
                    tenant_id=T1,
                    adapter=SimpleNamespace(wire="fake"),
                    claimant="worker-945",
                    send_clock=NOW,
                    budget=SendBudget(SEND_BUDGET_SECONDS, clock=_ManualClock()),
                )
        self.assertIn(f"notice {NOTICE_NEW!r} (malformed)", str(caught_skew.exception))
        self.assertEqual(len(pass2_calls), 2)
        self.assertIsNone(pass2_calls[1]["only"])
        self.assertEqual(pass2_calls[1]["exclude"], sorted([NOTICE_HC_OLD, NOTICE_OLD]))

        # (3) SIGTERM (F9) stops Pass 2 even when run_send failed
        stop_flag = [False]
        rel_count_stop = [0]

        def fake_rel_stop(_conn, **_kw):
            rel_count_stop[0] += 1
            return []

        def fake_send_stop(_conn, **_kw):
            stop_flag[0] = True
            raise ValueError("refused right as SIGTERM landed")

        with (
            mock.patch.object(worker, "_enclosure"),
            mock.patch.object(worker, "_arm_approved", return_value=1),
            mock.patch.object(worker, "prioritize_pending_dispatches", return_value=se_two),
            mock.patch.object(worker, "_pending_items", return_value=[OUTBOX_ORD]),
            mock.patch.object(worker, "_resume_stranded", return_value={}),
            mock.patch.object(worker, "release_deferred", side_effect=fake_rel_stop),
            mock.patch.object(worker, "run_send", side_effect=fake_send_stop),
            mock.patch.object(worker, "mark_ambiguous") as m_amb,
            mock.patch.object(worker, "reconcile_ambiguous") as m_rec_stop,
            mock.patch.object(worker.ride_back, "send_due") as m_rb_stop,
        ):
            worker._dispatch(
                _SqlConn(),
                tenant_id=T1,
                adapter=SimpleNamespace(wire="fake"),
                claimant="worker-945",
                send_clock=NOW,
                budget=SendBudget(SEND_BUDGET_SECONDS, clock=_ManualClock(), stop=lambda: stop_flag[0]),
            )
        self.assertEqual(rel_count_stop[0], 1, "Pass 2 must not run after SIGTERM")
        m_amb.assert_not_called()
        m_rec_stop.assert_not_called()
        m_rb_stop.assert_not_called()

        # (4) Mid-drive EpochStale triggers targeted Pass-2 release_deferred
        epoch_calls: list[dict] = []

        def fake_rel_epoch(_conn, *, only_notice_ids=None, **_kw):
            epoch_calls.append({"only": sorted(only_notice_ids) if only_notice_ids else None})
            if only_notice_ids:
                return [{"notice_id": NOTICE_OLD, "epoch_refused": "frozen"}]
            return []

        with (
            mock.patch.object(worker, "_enclosure"),
            mock.patch.object(worker, "_arm_approved", return_value=1),
            mock.patch.object(worker, "prioritize_pending_dispatches", return_value=se_two),
            mock.patch.object(worker, "_pending_items", return_value=[OUTBOX_ORD]),
            mock.patch.object(worker, "_resume_stranded", return_value={}),
            mock.patch.object(worker, "release_deferred", side_effect=fake_rel_epoch),
            mock.patch.object(worker, "run_send", side_effect=EpochStale("freeze mid-drive")),
            mock.patch.object(worker, "mark_ambiguous", return_value=0),
            mock.patch.object(worker, "reconcile_ambiguous", return_value={}),
            mock.patch.object(
                worker, "check_sendable",
                side_effect=send_mod.LegacySeal(f"notice {NOTICE_OLD!r}: legacy"),
            ),
            mock.patch.object(worker.ride_back, "send_due", return_value={}),
        ):
            with self.assertRaises(worker._Partial) as caught_ep:
                worker._dispatch(
                    _SqlConn(),
                    tenant_id=T1,
                    adapter=SimpleNamespace(wire="fake"),
                    claimant="worker-945",
                    send_clock=NOW,
                    budget=SendBudget(SEND_BUDGET_SECONDS, clock=_ManualClock()),
                )
        self.assertEqual(epoch_calls, [{"only": None}, {"only": [NOTICE_OLD]}])
        self.assertIn(f"notice {NOTICE_OLD!r} (legacy)", str(caught_ep.exception))

        # (5) Clean beat: zero refused run_send, zero resent -> release_deferred called ONCE
        with (
            mock.patch.object(worker, "_enclosure"),
            mock.patch.object(worker, "_arm_approved", return_value=1),
            mock.patch.object(worker, "prioritize_pending_dispatches", return_value=se_two),
            mock.patch.object(worker, "_pending_items", return_value=[OUTBOX_NEW]),
            mock.patch.object(worker, "_resume_stranded", return_value={}),
            mock.patch.object(worker, "release_deferred", return_value=[]) as m_rel_clean,
            mock.patch.object(worker, "run_send", return_value={"notice_id": NOTICE_NEW, "accepted": 1}),
            mock.patch.object(worker, "mark_ambiguous", return_value=0),
            mock.patch.object(worker, "reconcile_ambiguous", return_value={}),
            mock.patch.object(worker.ride_back, "send_due", return_value={}),
        ):
            rep_clean = worker._dispatch(
                _SqlConn(),
                tenant_id=T1,
                adapter=SimpleNamespace(wire="fake"),
                claimant="worker-945",
                send_clock=NOW,
                budget=SendBudget(SEND_BUDGET_SECONDS, clock=_ManualClock()),
            )
        self.assertEqual(m_rel_clean.call_count, 1)
        self.assertEqual(len(rep_clean["dispatched"]), 1)


class TestCure891MixedDeployReconcile(unittest.TestCase):
    """Fail-first unit witnesses for #891."""

    def _run_reconcile(self, *, since, attempts, move_side_effect, accept_target="dispatched",
                       resend_side_effect=None):
        conn = _SqlConn(
            lambda sql, _p: [(DELIV_1, CARD_1, NOTICE_OLD, "sms", since, attempts)]
            if "FROM spine.delivery_projections d" in sql
            else []
        )
        wire = SimpleNamespace(wire="fake", lookup=lambda *, client_ref: f"SM-list-{client_ref[:8]}")
        resend_kw = (
            {"side_effect": resend_side_effect}
            if resend_side_effect is not None
            else {"return_value": "resent"}
        )
        with (
            mock.patch.dict(send_mod._ACCEPT_STATE, {"sms": accept_target}),
            mock.patch.object(send_mod, "_move", side_effect=move_side_effect) as m_move,
            mock.patch.object(send_mod, "_resend_on_ambiguity", **resend_kw) as m_resend,
        ):
            out = send_mod.reconcile_ambiguous(conn, tenant_id=T1, adapter=wire, now=NOW)
        return out, m_move, m_resend

    def test_f4_f5_mixed_deploy_reconcile_edge_refusal_falls_through_on_0130_and_0144(self) -> None:
        for label, target in (("new_writer_on_0130", "dispatched"),
                              ("old_writer_on_0144", "gateway_accepted")):
            # 1. Inside 15-minute window -> waiting (never refused_other, never false gateway_accepted!)
            with self.subTest(case=label, phase="inside_window"):
                with self.assertLogs("packages.spine.notify.send", level="WARNING") as logged:
                    out, m_move, m_resend = self._run_reconcile(
                        since=NOW - timedelta(minutes=5),
                        attempts=1,
                        accept_target=target,
                        move_side_effect=_edge_refusal(DELIV_1, target),
                    )
                self.assertEqual(out["waiting"], 1, out)
                self.assertEqual(out["refused_other"], 0, out)
                self.assertEqual(out["reconciled"], 0, out)
                self.assertEqual(m_move.call_count, 1, "must never fall back to gateway_accepted")
                m_resend.assert_not_called()
                self.assertTrue(any(DELIV_1 in m for m in logged.output))

            # 2. Past 15-minute window, attempt 1 -> falls through to lawful single resend
            with self.subTest(case=label, phase="past_window_resend"):
                with self.assertLogs("packages.spine.notify.send", level="WARNING"):
                    out, m_move, m_resend = self._run_reconcile(
                        since=NOW - send_mod.RECONCILIATION_WINDOW,
                        attempts=1,
                        accept_target=target,
                        move_side_effect=_edge_refusal(DELIV_1, target),
                    )
                self.assertEqual(out["resent"], 1, out)
                self.assertEqual(out["refused_other"], 0, out)
                self.assertEqual(m_move.call_count, 1)
                m_resend.assert_called_once()

            # 3. Past 15-minute window, attempt 2 -> exhausted (last_inch opens outcome_unknown)
            with self.subTest(case=label, phase="past_window_exhausted"):
                with self.assertLogs("packages.spine.notify.send", level="WARNING"):
                    out, m_move, m_resend = self._run_reconcile(
                        since=NOW - send_mod.RECONCILIATION_WINDOW,
                        attempts=2,
                        accept_target=target,
                        move_side_effect=_edge_refusal(DELIV_1, target),
                    )
                self.assertEqual(out["exhausted"], 1, out)
                self.assertEqual(out["refused_other"], 0, out)
                m_resend.assert_not_called()

    def test_f6_forged_receipt_and_foreign_trigger_stay_refused_other(self) -> None:
        non_edge_errors = (
            (
                "receipt_fills_once",
                _DiagRaiseException(
                    f"delivery {DELIV_1}: the provider receipt is what a carrier "
                    "answer is matched against \u2014 it fills once and never moves",
                    constraint_name=None,
                ),
            ),
            (
                "foreign_named_constraint",
                _DiagRaiseException(
                    f"delivery {DELIV_1} may not move outcome_ambiguous \u2192 dispatched: "
                    "the honest-state machine has no such edge \u2014 a record that walked it "
                    "would be dressing one fact as another",
                    constraint_name="foreign_guard",
                ),
            ),
            (
                "mismatched_delivery_id",
                _DiagRaiseException(
                    f"delivery {DELIV_2} may not move outcome_ambiguous \u2192 dispatched: "
                    "the honest-state machine has no such edge \u2014 a record that walked it "
                    "would be dressing one fact as another",
                    constraint_name=None,
                ),
            ),
        )
        for label, exc in non_edge_errors:
            with self.subTest(case=label):
                with self.assertLogs("packages.spine.notify.send", level="ERROR") as logged:
                    out, _m_move, m_resend = self._run_reconcile(
                        since=NOW - send_mod.RECONCILIATION_WINDOW - timedelta(minutes=1),
                        attempts=1,
                        accept_target="dispatched",
                        move_side_effect=exc,
                    )
                self.assertEqual(out["refused_other"], 1, out)
                self.assertEqual(out["resent"], 0, out)
                m_resend.assert_not_called()
                self.assertTrue(any(DELIV_1 in m for m in logged.output))

    def test_f6b_resend_guard_refusal_on_fallthrough_counts_refused(self) -> None:
        resend_once_err = _DiagCheckViolation(
            f"delivery {DELIV_1}: it was already resent on ambiguity once",
            constraint_name="delivery_resend_is_once",
        )
        with self.assertLogs("packages.spine.notify.send", level="WARNING"):
            out, _m_move, m_resend = self._run_reconcile(
                since=NOW - send_mod.RECONCILIATION_WINDOW - timedelta(minutes=1),
                attempts=1,
                accept_target="dispatched",
                move_side_effect=_edge_refusal(DELIV_1, "dispatched"),
                resend_side_effect=resend_once_err,
            )
        self.assertEqual(out["refused"], 1, out)
        self.assertEqual(out["refused_other"], 0, out)
        m_resend.assert_called_once()

    def test_p2_1_mixed_deploy_reconcile_edge_refusal_only_applies_to_sms(self) -> None:
        """[P2-1] Only SMS moved between 0130 and 0144; an email edge refusal
        must remain `refused_other` + ERROR log and never fall through to resend."""
        conn = _SqlConn(
            lambda sql, _p: [(DELIV_1, CARD_1, NOTICE_OLD, "email", NOW - send_mod.RECONCILIATION_WINDOW, 1)]
            if "FROM spine.delivery_projections d" in sql
            else []
        )
        email_wire = SimpleNamespace(wire="fake", lookup=lambda *, client_ref: f"EM-list-{client_ref[:8]}")
        with (
            mock.patch.object(send_mod, "_move", side_effect=_edge_refusal(DELIV_1, "dispatched")),
            mock.patch.object(send_mod, "_resend_on_ambiguity") as m_resend,
            self.assertLogs("packages.spine.notify.send", level="ERROR") as logged,
        ):
            out = send_mod.reconcile_ambiguous(
                conn,
                tenant_id=T1,
                adapter=SimpleNamespace(wire="fake"),
                email_adapter=email_wire,
                now=NOW,
            )
        self.assertEqual(out["refused_other"], 1, out)
        self.assertEqual(out["resent"], 0, out)
        m_resend.assert_not_called()
        self.assertTrue(any(DELIV_1 in m for m in logged.output))


class TestStaticGuardsFor945And891(unittest.TestCase):
    """Verify AST guards (`test_tenancy_guard` and `test_send_clock`) stay clean."""

    def test_tenancy_guard_zero_unscoped_statements_on_worker_and_send(self) -> None:
        spine = pathlib.Path(__file__).resolve().parents[1]
        for rel in ("worker.py", "notify/send.py"):
            src = (spine / rel).read_text()
            self.assertEqual(
                test_tenancy_guard._unscoped_statements(src, rel),
                [],
                f"{rel} introduced an unscoped SQL literal",
            )

    def test_send_clock_no_own_clock_invariant_holds(self) -> None:
        _names, failures = test_send_clock.invariant()
        self.assertEqual(failures, [], failures)


if __name__ == "__main__":
    unittest.main()
