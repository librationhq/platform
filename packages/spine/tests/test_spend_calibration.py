"""Completed fictional report cost evidence, without a provider or a listener."""
from contextlib import nullcontext
from datetime import date, datetime, timezone
from decimal import Decimal
import unittest

from evals.tranche import spend_calibration as calibration


START = datetime(2026, 11, 14, 9, 0, 30, tzinfo=timezone.utc)
POSTED = datetime(2026, 11, 14, 9, 1, 1, tzinfo=timezone.utc)
COMPLETE = datetime(2026, 11, 14, 9, 1, 2, tzinfo=timezone.utc)
PRICE_DATE = date(2026, 8, 20)


class _Reads:
    def __init__(self, rows):
        self.rows = rows

    def cursor(self):
        return nullcontext(self)

    def execute(self, sql, args):
        self.sql, self.args = sql, args

    def fetchall(self):
        return self.rows


def _run(step="u1", *, estimated=False, source="fictional price list", posted=POSTED):
    return (step, "fictional-provider", "fictional-route", "fictional-served",
            1000, 200, estimated, posted, Decimal("3"), Decimal("15"),
            PRICE_DATE, source)


def _observed(*rows, expected=("u1",)):
    return calibration.capture_report(
        _Reads(rows), tenant_id="fictional-tenant", card_id="fictional-card",
        started_at=START, completed_at=COMPLETE, expected_steps=expected)


class SpendCalibrationTest(unittest.TestCase):
    def test_fictional_report_reads_attributed_usage_and_versioned_price(self):
        connection = _Reads([_run()])
        actual = calibration.capture_report(
            connection, tenant_id="fictional-tenant", card_id="fictional-card",
            started_at=START, completed_at=COMPLETE, expected_steps=("u1",))
        self.assertEqual(actual["status"], "observed")
        self.assertEqual(actual["calls"][0]["priced_usd"], "0.006")
        self.assertEqual(actual["calls"][0]["price_source"], "fictional price list")
        self.assertEqual(actual["calls"][0]["price_ratified_at"], PRICE_DATE.isoformat())
        self.assertEqual(actual["calls"][0]["served_model"], "fictional-served")
        self.assertNotIn("fictional-card", str(actual))
        self.assertNotIn("fictional-tenant", str(actual))
        self.assertIn("t.synthetic", connection.sql)
        self.assertIn("FROM spine.reports r", connection.sql)
        self.assertNotIn("content_text", connection.sql)

    def test_partial_estimated_or_unpriced_reports_keep_calibration_pending(self):
        for value in (
            _observed(),
            _observed(_run(), expected=("u1", "u2")),
            _observed(_run(estimated=True)),
            _observed(_run(source=None)),
            _observed(_run(), _run()),
        ):
            self.assertEqual(value["status"], "pending")
            self.assertNotIn("calls", value)

    def test_monthly_measurement_buckets_attributed_costs_and_preserves_missing_scope(self):
        observed = _observed(_run())
        second = _observed(_run(), expected=("u1",))
        actual = calibration.monthly_measurement(
            {"results": [
                {"id": "fictional-first", "report_spend_evidence": observed},
                {"id": "fictional-second", "report_spend_evidence": second},
                {"id": "historical-cumulative-only", "spend_total_usd": 10.0},
            ]}, month="2026-11")
        self.assertEqual(actual["observed_reports"], 2)
        self.assertEqual(actual["unattributed_reports"], 1)
        self.assertEqual(actual["observed_report_max_usd"], "0.006")
        self.assertEqual(actual["observed_seal_minute_max_usd"], "0.012")
        self.assertEqual(actual["paid_review"], "unqualified")
        self.assertEqual(actual["rate_limits"], "pending")
        self.assertNotIn("fictional-first", str(actual))
        new_month = calibration.monthly_measurement(
            {"results": [{"id": "fictional-first", "report_spend_evidence": observed}]},
            month="2026-12")
        self.assertEqual(new_month["observed_reports"], 0)
        self.assertIsNone(new_month["observed_report_max_usd"])

    def test_unknown_paid_review_source_is_not_counted_as_model_usage(self):
        claimed_review = {**_observed(_run()), "class": "paid_review"}
        actual = calibration.monthly_measurement(
            {"results": [{"id": "fictional-review", "report_spend_evidence": claimed_review}]},
            month="2026-11")
        self.assertEqual(actual["observed_reports"], 0)
        self.assertEqual(actual["unattributed_reports"], 1)
        self.assertEqual(actual["paid_review"], "unqualified")
        self.assertIsNone(actual["observed_seal_minute_max_usd"])

    def test_a_ledger_amount_cannot_disagree_with_the_attributed_call_tokens(self):
        observed = _observed(_run())
        observed["calls"][0]["priced_usd"] = "0.001"
        with self.assertRaisesRegex(ValueError, "does not match"):
            calibration.monthly_measurement(
                {"results": [{"id": "fictional-first", "report_spend_evidence": observed}]},
                month="2026-11")

    def test_duplicate_case_attribution_refuses_measurement(self):
        row = {"id": "fictional-first", "report_spend_evidence": _observed(_run())}
        with self.assertRaisesRegex(ValueError, "duplicate"):
            calibration.monthly_measurement({"results": [row, row]}, month="2026-11")
