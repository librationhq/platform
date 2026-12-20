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

from psycopg.errors import CheckViolation, RaiseException  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.notify import send as send_mod  # noqa: E402
from packages.spine.notify.budget import SEND_BUDGET_SECONDS, SendBudget  # noqa: E402
from packages.spine.notify.dispatch import EpochStale, NotFictional  # noqa: E402
from packages.spine.tests import test_send_clock, test_tenancy_guard  # noqa: E402

T1 = "00000000-0000-4000-8000-000000945001"
CARD_1 = "00000000-0000-4000-8000-000000945c01"
NOTICE_OLD = "00000000-0000-4000-8000-000000945a01"
NOTICE_NEW = "00000000-0000-4000-8000-000000945a02"
OUTBOX_NEW = "00000000-0000-4000-8000-000000945b01"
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
        return nullcontext(self)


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

        def fake_release(_conn, **_kw):
            calls.append("release")
            return [{"notice_id": NOTICE_OLD, "accepted": 1}]

        def handler(sql, params):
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
        # Stored alphabetically in DB (`a0..a2`, `zy`, `zz`), with `zz` high-need
        # and `zy` older-due than `a2`.
        rows = [
            (DELIV_1, "a0-ord", "+14155550101", "tok-1", "sms", NOW),
            (DELIV_2, "a1-ord", "+14155550102", "tok-2", "sms", NOW),
            (DELIV_3, "a2-ord", "+14155550103", "tok-3", "sms", NOW),
            (DELIV_4, "zy-older-ord", "+14155550104", "tok-4", "sms", NOW - timedelta(minutes=2)),
            (DELIV_5, "zz-high-need", "+14155550105", "tok-5", "sms", NOW),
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
        self.assertIn("n.harm_correction DESC", rel_sql)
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

        rows = [
            (DELIV_1, "aged-person", "+14155550111", "tok-1", "sms", NOW - send_mod.NOT_ATTEMPTED_BOUND),
            (DELIV_2, "fresh-person", "+14155550112", "tok-2", "sms", NOW - timedelta(minutes=3)),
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
