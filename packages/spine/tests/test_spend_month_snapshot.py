"""Fictional UTC month and console read witnesses without a database listener."""
from contextlib import nullcontext
from datetime import datetime, timedelta, timezone
from decimal import Decimal
import os
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

from fastapi import FastAPI
from fastapi.testclient import TestClient

from packages.spine.api import console_api
from packages.spine.api.session import WitnessedOperator, require_operator
from packages.spine.understand import contracts, pipeline, spend


TENANT = "00000000-0000-4000-8000-000000000013"


class _Ledger:
    def __init__(self, rows=(), *, policy=True, full_visibility=True):
        self.rows = rows
        self.policy = policy
        self.full_visibility = full_visibility
        self.windows = []

    def cursor(self):
        return nullcontext(self)

    def execute(self, sql, params=()):
        if "FROM spine.send_policy" in sql:
            self.result = ("200", "3.0", "15.0") if self.policy else None
            return
        if ("FROM spine.ai_runs a" not in sql or
                "a.created_at >= %s AND a.created_at < %s" not in sql):
            raise AssertionError("Expected a half-open month spend query")
        if "row_security_active" in sql:
            tenant, ceiling, _, _, start, end = params
            self.windows.append((tenant, start, end))
            local = sum(amount for who, at, amount in self.rows
                        if who == tenant and start <= at < end)
            total = sum(amount for _, at, amount in self.rows if start <= at < end)
            self.result = (local, total >= ceiling if self.full_visibility else None)
        else:
            if "a.tenant_id = %s" not in sql:
                raise AssertionError("Expected an explicitly scoped campus read")
            _, _, start, end, tenant = params
            self.windows.append((tenant, start, end))
            self.result = (sum(amount for who, at, amount in self.rows
                               if who == tenant and start <= at < end),)

    def fetchone(self):
        return self.result


class SpendMonthSnapshotTest(unittest.TestCase):
    def test_breaker_restarts_at_utc_month_boundary_when_called_with_local_time(self):
        month_end = datetime(2026, 11, 1, tzinfo=timezone.utc)
        ledger = _Ledger([
            (TENANT, month_end - timedelta(microseconds=1), Decimal("200")),
            (TENANT, month_end, Decimal("7")),
            ("fictional-other-campus", month_end, Decimal("3")),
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

    def test_spend_from_two_fictional_campuses_shares_one_ceiling(self):
        now = datetime(2026, 11, 15, tzinfo=timezone.utc)
        ledger = _Ledger([
            (TENANT, now, Decimal("120")),
            ("fictional-other-campus", now, Decimal("90")),
        ])
        self.assertTrue(spend.spend_ceiling_reached(ledger, tenant_id=TENANT, now=now))
        self.assertEqual(spend.spend_this_month_usd(ledger, tenant_id=TENANT, now=now), 120.0)

    def test_pipeline_abstains_for_the_shared_ceiling_before_the_provider(self):
        now = datetime.now(timezone.utc)
        ledger = _Ledger([
            (TENANT, now, Decimal("120")),
            ("fictional-other-campus", now, Decimal("80")),
        ])
        call = Mock(side_effect=AssertionError("no provider use at the shared ceiling"))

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

    def test_a_restricted_ledger_cannot_be_treated_as_unspent_budget(self):
        ledger = _Ledger(full_visibility=False)
        with self.assertRaises(spend.SpendScopeUnavailable):
            spend.spend_ceiling_reached(ledger, tenant_id=TENANT)
        self.assertIsNone(spend.month_spend(ledger, tenant_id=TENANT).reached)

    def test_operator_health_projects_only_campus_amount_and_shows_absent_policy(self):
        application = FastAPI()
        application.include_router(console_api.router)
        client = TestClient(application)
        with patch.object(console_api, "_conn") as connection:
            self.assertEqual(client.get("/api/console/health").status_code, 401)
            connection.assert_not_called()

        application.dependency_overrides[require_operator] = lambda: WitnessedOperator(
            operator_id="fictional-spend-operator", handle="fictional-seat",
            display_name="Fictional Operator", tenant_id=TENANT, campus="Fictional Campus",
        )
        actual_time = datetime.now(timezone.utc)
        for policy, expected in [(True, (120.0, True)), (False, (None, None))]:
            with self.subTest(policy=policy):
                ledger = _Ledger([
                    (TENANT, actual_time, Decimal("120")),
                    ("fictional-other-campus", actual_time, Decimal("90")),
                ], policy=policy)
                with (
                    patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT}, clear=True),
                    patch.object(console_api, "_conn", return_value=nullcontext(ledger)),
                    patch.object(console_api, "read_send_posture", return_value=SimpleNamespace(last_beat_at=None)),
                    patch.object(console_api, "health_provider", return_value=console_api.HEALTH_PROVIDER),
                    patch.object(console_api, "DbProviderHealth", return_value=SimpleNamespace(is_open=False)),
                ):
                    answer = client.get("/api/console/health")
                self.assertEqual(answer.status_code, 200)
                body = answer.json()
                self.assertTrue(body["db_reachable"])
                self.assertEqual((body["spend_this_month_usd"], body["spend_ceiling_reached"]), expected)
                self.assertEqual(len(ledger.windows), 1 if policy else 0)
