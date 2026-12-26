"""Fictional per-campus UTC month spend breaker witnesses without a database listener."""
from __future__ import annotations

from contextlib import nullcontext
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal
import unittest
from unittest.mock import Mock, patch

from packages.spine.understand import contracts, pipeline, spend


TENANT = "00000000-0000-4000-8000-000000000013"
OTHER_TENANT = "00000000-0000-4000-8000-000000000014"


class _Ledger:
    def __init__(self, rows=(), *, policy=("200", "3.0", "15.0"),
                 session_tenant=TENANT, session_error: Exception | None = None,
                 spend_result=...):
        self.rows = rows
        self.policy = policy
        self.session_tenant = session_tenant
        self.session_error = session_error
        self.spend_result = spend_result
        self.windows = []
        self.last_params = None

    def cursor(self):
        return nullcontext(self)

    def execute(self, sql, params=()):
        if "SELECT spine.current_tenant()" in sql:
            if self.session_error is not None:
                raise self.session_error
            self.result = (self.session_tenant,)
            return
        if "FROM spine.send_policy" in sql:
            self.result = self.policy
            return
        if ("FROM spine.ai_runs a" not in sql or
                "a.created_at >= %s AND a.created_at < %s" not in sql or
                "a.tenant_id = %s" not in sql):
            raise AssertionError("Expected a tenant-scoped half-open month spend query")
        if "ai_monthly_usage" in sql:
            raise AssertionError("Option B per-campus reader must never query ai_monthly_usage")
        self.last_params = params
        if self.spend_result is not ...:
            self.result = self.spend_result
            return
        _, _, start, end, tenant = params
        self.windows.append((tenant, start, end))
        matching = [amount for who, at, amount in self.rows
                    if who == tenant and start <= at < end]
        if any(amount < 0 for amount in matching):
            self.result = (None,)
            return
        self.result = (sum(matching, Decimal("0")),)

    def fetchone(self):
        return self.result


class SpendMonthSnapshotTest(unittest.TestCase):
    def test_breaker_restarts_at_utc_month_boundary_when_called_with_local_time(self):
        month_end = datetime(2026, 11, 1, tzinfo=timezone.utc)
        ledger = _Ledger([
            (TENANT, month_end - timedelta(microseconds=1), Decimal("200")),
            (TENANT, month_end, Decimal("7")),
            (OTHER_TENANT, month_end, Decimal("3")),
        ])
        local = timezone(timedelta(hours=5, minutes=30))
        before = (month_end - timedelta(microseconds=1)).astimezone(local)
        after = month_end.astimezone(local)
        self.assertTrue(spend.spend_ceiling_reached(ledger, tenant_id=TENANT, now=before))
        self.assertFalse(spend.spend_ceiling_reached(ledger, tenant_id=TENANT, now=after))
        self.assertEqual(spend.spend_this_month_usd(ledger, tenant_id=TENANT, now=after), 7.0)
        self.assertEqual(ledger.windows, [
            (TENANT, datetime(2026, 10, 1, tzinfo=timezone.utc), month_end),
            (TENANT, month_end, datetime(2026, 12, 1, tzinfo=timezone.utc)),
            (TENANT, month_end, datetime(2026, 12, 1, tzinfo=timezone.utc)),
        ])

    def test_spend_from_two_fictional_campuses_stays_isolated_per_campus(self):
        now = datetime(2026, 11, 15, tzinfo=timezone.utc)
        # Combined total ($210) exceeds $200, but each campus stays below its own $200 ceiling.
        under_rows = [
            (TENANT, now, Decimal("120")),
            (OTHER_TENANT, now, Decimal("90")),
        ]
        ledger_a = _Ledger(under_rows, session_tenant=TENANT)
        ledger_b = _Ledger(under_rows, session_tenant=OTHER_TENANT)
        self.assertEqual(spend.month_spend(ledger_a, tenant_id=TENANT, now=now),
                         spend.MonthSpend(amount_usd=120.0, reached=False))
        self.assertFalse(spend.spend_ceiling_reached(ledger_a, tenant_id=TENANT, now=now))
        self.assertEqual(spend.month_spend(ledger_b, tenant_id=OTHER_TENANT, now=now),
                         spend.MonthSpend(amount_usd=90.0, reached=False))
        self.assertFalse(spend.spend_ceiling_reached(ledger_b, tenant_id=OTHER_TENANT, now=now))

        # Campus A reaching $200 trips Campus A while Campus B stays open.
        over_rows = [
            (TENANT, now, Decimal("200")),
            (OTHER_TENANT, now, Decimal("90")),
        ]
        ledger_a_over = _Ledger(over_rows, session_tenant=TENANT)
        ledger_b_open = _Ledger(over_rows, session_tenant=OTHER_TENANT)
        self.assertEqual(spend.month_spend(ledger_a_over, tenant_id=TENANT, now=now),
                         spend.MonthSpend(amount_usd=200.0, reached=True))
        self.assertTrue(spend.spend_ceiling_reached(ledger_a_over, tenant_id=TENANT, now=now))
        self.assertFalse(spend.spend_ceiling_reached(ledger_b_open, tenant_id=OTHER_TENANT, now=now))

    def test_pipeline_abstains_at_per_campus_ceiling_before_the_provider(self):
        now = datetime.now(timezone.utc)
        ledger = _Ledger([
            (TENANT, now, Decimal("200")),
            (OTHER_TENANT, now, Decimal("10")),
        ], session_tenant=TENANT)
        call = Mock(side_effect=AssertionError("no provider use at the campus ceiling"))

        def seal(_, tenant, card, step, output, *args, **kwargs):
            return step, output

        with (
            patch.object(pipeline, "_card_lease", return_value=nullcontext()),
            patch.object(pipeline, "enter_understanding"),
            patch.object(pipeline, "load_release", return_value={}),
            patch.object(pipeline, "campus_list", return_value=[]),
            patch.object(pipeline, "_seal", side_effect=seal),
            patch.object(pipeline, "_seal_pipeline") as terminal,
        ):
            result = pipeline.run_pipeline(
                ledger, tenant_id=TENANT, card_id="fictional-card",
                call=call, prompts={step: "Fictional prompt" for step in contracts.STEPS},
                input_refs=["report:fictional-report"],
                model_for=lambda step: ("fictional-model", "fixture"),
                taxonomy_release="fictional-release", graph_release="fictional-graph",
            )
        call.assert_not_called()
        self.assertEqual(result["route"], "triage_review")
        self.assertEqual(result["causes"], ["spend_ceiling"])
        self.assertEqual(set(result["claims"]), set(contracts.STEPS))
        self.assertEqual(terminal.call_args.args[3], "understand.pipeline_degraded")
        self.assertEqual(terminal.call_args.kwargs["route"], "triage_review")

    def test_missing_malformed_or_mismatched_session_tenant_fails_closed(self):
        now = datetime(2026, 11, 15, tzinfo=timezone.utc)
        for label, ledger in (
            ("unset", _Ledger([(TENANT, now, Decimal("250"))], session_tenant=None)),
            ("mismatched", _Ledger([(TENANT, now, Decimal("250"))], session_tenant=OTHER_TENANT)),
            ("malformed_cast", _Ledger(
                [(TENANT, now, Decimal("250"))],
                session_error=RuntimeError("invalid input syntax for type uuid"),
            )),
        ):
            with self.subTest(session=label):
                with self.assertRaises(ValueError):
                    spend.month_spend(ledger, tenant_id=TENANT, now=now)
                with self.assertRaises(ValueError):
                    spend.spend_this_month_usd(ledger, tenant_id=TENANT, now=now)
                with self.assertRaises(ValueError):
                    spend.spend_ceiling_reached(ledger, tenant_id=TENANT, now=now)

        # Reaching spend.py's assert_session_tenant directly inside run_pipeline
        # with app.tenant_id unset fails closed with ValueError and zero model calls.
        call = Mock(side_effect=AssertionError("no provider use when app.tenant_id is unset"))
        unset_ledger = _Ledger([(TENANT, now, Decimal("250"))], session_tenant=None)
        with (
            patch.object(pipeline, "_card_lease", return_value=nullcontext()),
            patch.object(pipeline, "enter_understanding"),
            patch.object(pipeline, "load_release", return_value={}),
            patch.object(pipeline, "campus_list", return_value=[]),
            patch.object(pipeline, "_land_for_a_human") as landed,
        ):
            with self.assertRaises(ValueError) as ctx:
                pipeline.run_pipeline(
                    unset_ledger, tenant_id=TENANT, card_id="fictional-card",
                    call=call, prompts={step: "Fictional prompt" for step in contracts.STEPS},
                    input_refs=["report:fictional-report"],
                    model_for=lambda step: ("fictional-model", "fixture"),
                    taxonomy_release="fictional-release", graph_release="fictional-graph",
                )
        self.assertIn("app.tenant_id", str(ctx.exception))
        landed.assert_called_once()
        call.assert_not_called()

    def test_december_to_january_utc_rollover_with_negative_offset(self):
        new_year = datetime(2027, 1, 1, tzinfo=timezone.utc)
        ledger = _Ledger([
            (TENANT, new_year - timedelta(microseconds=1), Decimal("200")),
            (TENANT, new_year, Decimal("11")),
        ])
        west = timezone(timedelta(hours=-5))
        before = (new_year - timedelta(microseconds=1)).astimezone(west)
        after = new_year.astimezone(west)
        self.assertTrue(spend.spend_ceiling_reached(ledger, tenant_id=TENANT, now=before))
        self.assertFalse(spend.spend_ceiling_reached(ledger, tenant_id=TENANT, now=after))
        self.assertEqual(spend.spend_this_month_usd(ledger, tenant_id=TENANT, now=after), 11.0)
        self.assertEqual(ledger.windows, [
            (TENANT, datetime(2026, 12, 1, tzinfo=timezone.utc), new_year),
            (TENANT, new_year, datetime(2027, 2, 1, tzinfo=timezone.utc)),
            (TENANT, new_year, datetime(2027, 2, 1, tzinfo=timezone.utc)),
        ])

    def test_naive_and_invalid_clocks_are_refused_even_without_policy(self):
        bad_clocks = [
            datetime(2026, 11, 1, 12, 0),
            date(2026, 11, 1),
            "",
            0,
            False,
            "2026-11-01T00:00:00Z",
        ]
        for policy in (("200", "3.0", "15.0"), None):
            ledger = _Ledger(policy=policy)
            for clock in bad_clocks:
                with self.subTest(policy=policy is not None, clock=clock):
                    with self.assertRaises(ValueError):
                        spend.month_spend(ledger, tenant_id=TENANT, now=clock)
                    with self.assertRaises(ValueError):
                        spend.spend_this_month_usd(ledger, tenant_id=TENANT, now=clock)
                    with self.assertRaises(ValueError):
                        spend.spend_ceiling_reached(ledger, tenant_id=TENANT, now=clock)

    def test_malformed_ledger_readings_and_policy_values_fail_closed(self):
        now = datetime(2026, 11, 15, tzinfo=timezone.utc)
        for bad_row in (
            None, (), (Decimal("10"), Decimal("20")), "bad-scalar",
            (None,), ("not-a-number",), (True,),
            (Decimal("-0.01"),), (Decimal("NaN"),),
            (Decimal("Infinity"),), (Decimal("-Infinity"),),
        ):
            ledger = _Ledger(spend_result=bad_row)
            with self.subTest(bad_row=bad_row):
                with self.assertRaises(spend.SpendScopeUnavailable):
                    spend.month_spend(ledger, tenant_id=TENANT, now=now)
                with self.assertRaises(spend.SpendScopeUnavailable):
                    spend.spend_this_month_usd(ledger, tenant_id=TENANT, now=now)
                with self.assertRaises(spend.SpendScopeUnavailable):
                    spend.spend_ceiling_reached(ledger, tenant_id=TENANT, now=now)

        # Negative corrupt row fails closed even when masked by a larger positive row.
        corrupt_ledger = _Ledger([(TENANT, now, Decimal("50")), (TENANT, now, Decimal("-1"))])
        with self.assertRaises(spend.SpendScopeUnavailable):
            spend.spend_ceiling_reached(corrupt_ledger, tenant_id=TENANT, now=now)

        for bad_policy in (
            (), ("200", "3.0"), ("200", "3.0", "15.0", "extra"), "bad-scalar",
            ("-1", "3.0", "15.0"),
            ("NaN", "3.0", "15.0"),
            ("200", "Infinity", "15.0"),
            (None, "3.0", "15.0"),
            ("200", None, "15.0"),
            ("200", "3.0", None),
            (True, "3.0", "15.0"),
            ("not-a-number", "3.0", "15.0"),
        ):
            ledger = _Ledger(policy=bad_policy)
            with self.subTest(bad_policy=bad_policy):
                with self.assertRaises(ValueError):
                    spend.spend_ceiling_reached(ledger, tenant_id=TENANT, now=now)

        # Float overflow in _ceiling() (finite Decimal > IEEE-754 max) refuses.
        with self.assertRaises(ValueError):
            spend._ceiling(_Ledger(policy=("1e400", "3.0", "15.0")))

    def test_policy_and_boundary_compare_as_exact_decimals_without_float_drift(self):
        now = datetime(2026, 11, 15, tzinfo=timezone.utc)
        ledger_at = _Ledger(
            [(TENANT, now, Decimal("0.1")), (TENANT, now, Decimal("0.2"))],
            policy=("0.3", "0.1", "0.2"),
        )
        self.assertTrue(spend.spend_ceiling_reached(ledger_at, tenant_id=TENANT, now=now))
        rate_in, rate_out, _, _, _ = ledger_at.last_params
        self.assertEqual((rate_in, rate_out), (Decimal("0.1"), Decimal("0.2")))
        self.assertIsInstance(rate_in, Decimal)
        self.assertIsInstance(rate_out, Decimal)

        # Just below $200 by 1e-16 (rounds to 200.0 as float, still < 200 as Decimal).
        ledger_just_under = _Ledger(
            [(TENANT, now, Decimal("199.9999999999999999"))],
            policy=("200", "3.0", "15.0"),
        )
        self.assertFalse(spend.spend_ceiling_reached(ledger_just_under, tenant_id=TENANT, now=now))

    def test_console_health_reads_spend_pair_atomically_via_repeatable_read_month_spend(self):
        """#1366 pre-screen P1 cure: GET /api/console/health uses ONE REPEATABLE READ READ ONLY
        transaction and ONE month_spend() call in production so concurrent writes or UTC month
        rollover can never produce a torn (spend_ceiling_reached, spend_this_month_usd) pair,
        while preserving Ruling-140 shield-seat exclusion and pre-shield 503 fail-closed."""
        import os
        from contextlib import contextmanager
        from types import SimpleNamespace
        from unittest.mock import patch
        from fastapi import HTTPException
        import psycopg
        from packages.spine.api import console_api
        from packages.spine.api.session import WitnessedOperator

        def _make_fake_conn(executed: list[str], *, is_shield: bool = False,
                            shield_error: Exception | None = None):
            class _FakeCursor:
                def __init__(self):
                    self._row = None

                def __enter__(self):
                    return self

                def __exit__(self, exc_type, exc, tb):
                    return False

                def execute(self, sql, params=None):
                    compact = " ".join(str(sql).split())
                    executed.append(compact)
                    if compact == "SELECT spine.current_tenant()":
                        self._row = (TENANT,)
                    elif "FROM spine.operator_roles" in compact:
                        if shield_error is not None:
                            raise shield_error
                        self._row = (is_shield,)
                    else:
                        raise AssertionError(f"Unexpected cursor query: {compact}")

                def fetchone(self):
                    return self._row

            class _FakeConn:
                def cursor(self):
                    return _FakeCursor()

                @contextmanager
                def transaction(self):
                    executed.append("BEGIN")
                    try:
                        yield
                    except BaseException:
                        executed.append("ROLLBACK")
                        raise
                    else:
                        executed.append("COMMIT")

                def execute(self, sql, *args, **kwargs):
                    executed.append(str(sql))

            @contextmanager
            def _fake_conn():
                yield _FakeConn()

            return _fake_conn

        class _FakeBreaker:
            def __init__(self, *args, **kwargs):
                self.provider = kwargs.get("provider", "anthropic")
                self.is_open = False

        op = WitnessedOperator(
            operator_id="aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaa13",
            handle="fictional-health-op",
            display_name="Fictional Health Op",
            tenant_id=TENANT,
            campus="meridian-ridge",
        )

        # 1. Operational seat: Ruling-140 shield check runs before the single
        #    REPEATABLE READ, READ ONLY month_spend() snapshot.
        executed: list[str] = []
        month_calls: list[str] = []

        def _fake_month_spend(conn, *, tenant_id, now=None):
            month_calls.append(tenant_id)
            return spend.MonthSpend(amount_usd=195.0, reached=False)

        with (
            patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT}),
            patch.object(console_api, "_conn", _make_fake_conn(executed)),
            patch.object(console_api, "read_send_posture",
                         lambda conn, tenant_id: SimpleNamespace(last_beat_at=None)),
            patch.object(console_api, "health_provider", lambda conn: "anthropic"),
            patch.object(console_api, "DbProviderHealth", _FakeBreaker),
            patch.object(console_api, "month_spend", _fake_month_spend),
        ):
            out = console_api.console_health(operator=op)

        self.assertTrue(out.db_reachable)
        self.assertIs(out.spend_ceiling_reached, False)
        self.assertEqual(out.spend_this_month_usd, 195.0)
        self.assertEqual(month_calls, [TENANT])
        rr_sql = "SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY"
        self.assertIn(rr_sql, executed)
        shield_idx = next(i for i, q in enumerate(executed) if "FROM spine.operator_roles" in q)
        begin_idx = executed.index("BEGIN")
        rr_idx = executed.index(rr_sql)
        commit_idx = executed.index("COMMIT")
        self.assertLess(shield_idx, begin_idx)
        self.assertEqual(begin_idx + 1, rr_idx)
        self.assertLess(rr_idx, commit_idx)

        # 2. SpendScopeUnavailable aborts the spend transaction cleanly and reports
        #    unread spend (None, never False) while keeping db_reachable=True.
        executed_corrupt: list[str] = []

        def _corrupt_month_spend(conn, *, tenant_id, now=None):
            raise spend.SpendScopeUnavailable("corrupt negative tokens")

        with (
            patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT}),
            patch.object(console_api, "_conn", _make_fake_conn(executed_corrupt)),
            patch.object(console_api, "read_send_posture",
                         lambda conn, tenant_id: SimpleNamespace(last_beat_at=None)),
            patch.object(console_api, "health_provider", lambda conn: "anthropic"),
            patch.object(console_api, "DbProviderHealth", _FakeBreaker),
            patch.object(console_api, "month_spend", _corrupt_month_spend),
        ):
            out_corrupt = console_api.console_health(operator=op)

        self.assertTrue(out_corrupt.db_reachable)
        self.assertIsNone(out_corrupt.spend_ceiling_reached)
        self.assertIsNone(out_corrupt.spend_this_month_usd)
        self.assertIn("ROLLBACK", executed_corrupt)
        self.assertNotIn("COMMIT", executed_corrupt)

        # 3. Post-shield DB outage inside the spend snapshot still answers
        #    db_reachable=False (never 503).
        executed_post_err: list[str] = []

        def _failing_month_spend(conn, *, tenant_id, now=None):
            raise psycopg.OperationalError("simulated post-shield outage")

        with (
            patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT}),
            patch.object(console_api, "_conn", _make_fake_conn(executed_post_err)),
            patch.object(console_api, "read_send_posture",
                         lambda conn, tenant_id: SimpleNamespace(last_beat_at=None)),
            patch.object(console_api, "health_provider", lambda conn: "anthropic"),
            patch.object(console_api, "DbProviderHealth", _FakeBreaker),
            patch.object(console_api, "month_spend", _failing_month_spend),
        ):
            out_post_err = console_api.console_health(operator=op)

        self.assertFalse(out_post_err.db_reachable)
        self.assertIsNone(out_post_err.spend_ceiling_reached)
        self.assertIsNone(out_post_err.spend_this_month_usd)

        # 4. Ruling-140 shield seat is refused 403 before opening any spend transaction.
        executed_shield: list[str] = []
        month_calls_shield: list[str] = []
        with (
            patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT}),
            patch.object(console_api, "_conn", _make_fake_conn(executed_shield, is_shield=True)),
            patch.object(console_api, "read_send_posture",
                         lambda conn, tenant_id: SimpleNamespace(last_beat_at=None)),
            patch.object(console_api, "health_provider", lambda conn: "anthropic"),
            patch.object(console_api, "DbProviderHealth", _FakeBreaker),
            patch.object(console_api, "month_spend",
                         lambda conn, *, tenant_id, now=None: month_calls_shield.append(tenant_id)),
        ):
            with self.assertRaises(HTTPException) as shield_exc:
                console_api.console_health(operator=op)
        self.assertEqual(shield_exc.exception.status_code, 403)
        self.assertEqual(shield_exc.exception.detail["code"], "shield_seat")
        self.assertEqual(month_calls_shield, [])
        self.assertNotIn("BEGIN", executed_shield)

        # 5. Pre-shield DB error fails closed with HTTP 503 (never 200 db_reachable=False).
        executed_pre_err: list[str] = []
        month_calls_pre_err: list[str] = []
        with (
            patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT}),
            patch.object(
                console_api, "_conn",
                _make_fake_conn(
                    executed_pre_err,
                    shield_error=psycopg.OperationalError("simulated pre-shield outage"),
                ),
            ),
            patch.object(console_api, "month_spend",
                         lambda conn, *, tenant_id, now=None: month_calls_pre_err.append(tenant_id)),
        ):
            with self.assertRaises(HTTPException) as pre_err_exc:
                console_api.console_health(operator=op)
        self.assertEqual(pre_err_exc.exception.status_code, 503)
        self.assertEqual(month_calls_pre_err, [])
        self.assertNotIn("BEGIN", executed_pre_err)


if __name__ == "__main__":
    unittest.main()
