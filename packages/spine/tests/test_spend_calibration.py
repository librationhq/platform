"""Completed fictional report cost evidence, without a provider or a listener."""
import unittest

from evals.tranche import spend_calibration as calibration


def _observed():
    return {
        "status": "observed", "class": "mind", "completed_at": "2026-11-14T09:01:02Z",
        "calls": [{"step": "u1", "provider": "fictional-provider",
                   "requested_route": "fictional-route", "served_model": "fictional-route",
                   "input_tokens": 1000, "output_tokens": 200, "usage_estimated": False,
                   "input_usd_per_mtok": "3", "output_usd_per_mtok": "15",
                   "price_source": "fictional price list", "price_ratified_at": "2026-08-20",
                   "sealed_at": "2026-11-14T09:01:01Z", "priced_usd": "0.006"}],
    }


class SpendCalibrationTest(unittest.TestCase):
    def test_monthly_measurement_buckets_attributed_costs_and_preserves_missing_scope(self):
        observed = _observed()
        second = _observed()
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
        claimed_review = {**_observed(), "class": "paid_review"}
        actual = calibration.monthly_measurement(
            {"results": [{"id": "fictional-review", "report_spend_evidence": claimed_review}]},
            month="2026-11")
        self.assertEqual(actual["observed_reports"], 0)
        self.assertEqual(actual["unattributed_reports"], 1)
        self.assertEqual(actual["paid_review"], "unqualified")
        self.assertIsNone(actual["observed_seal_minute_max_usd"])

    def test_a_ledger_amount_cannot_disagree_with_the_attributed_call_tokens(self):
        observed = _observed()
        observed["calls"][0]["priced_usd"] = "0.001"
        with self.assertRaisesRegex(ValueError, "does not match"):
            calibration.monthly_measurement(
                {"results": [{"id": "fictional-first", "report_spend_evidence": observed}]},
                month="2026-11")

    def test_duplicate_case_attribution_refuses_measurement(self):
        row = {"id": "fictional-first", "report_spend_evidence": _observed()}
        with self.assertRaisesRegex(ValueError, "duplicate"):
            calibration.monthly_measurement({"results": [row, row]}, month="2026-11")


    def test_measured_zero_is_distinct_from_an_absent_denominator(self):
        event = _observed()
        event["calls"][0].update(input_tokens=0, output_tokens=0, priced_usd="0")
        results = [{"id": "fixture", "report_spend_evidence": event}]
        measured = calibration.monthly_measurement({"results": results}, month="2026-11")
        self.assertEqual((measured["observed_reports"], measured["observed_seal_minutes"],
                          measured["observed_report_max_usd"], measured["observed_seal_minute_max_usd"]),
                         (1, 1, "0", "0"))
        missing = calibration.monthly_measurement({"results": [{"id": "legacy", "spend_total_usd": 0}]},
                                                  month="2026-11")
        self.assertEqual((missing["unattributed_reports"], missing["observed_seal_minute_max_usd"]),
                         (1, None))

    def test_seals_and_completions_fall_in_their_own_utc_months(self):
        event = _observed()
        event["completed_at"] = "2026-11-01T02:00:01+02:00"
        event["calls"][0]["sealed_at"] = "2026-11-01T01:59:59+02:00"
        packet = {"results": [{"id": "fictional", "report_spend_evidence": event}]}
        october = calibration.monthly_measurement(packet, month="2026-10")
        november = calibration.monthly_measurement(packet, month="2026-11")
        self.assertEqual((october["observed_report_max_usd"], october["observed_seal_minute_max_usd"]),
                         (None, "0.006"))
        self.assertEqual((november["observed_report_max_usd"], november["observed_seal_minute_max_usd"]),
                         ("0.006", None))

    def test_unqualified_observed_cost_claims_are_refused(self):
        for changes in ({"input_tokens": None}, {"usage_estimated": True},
                        {"price_source": ""},
                        {"price_ratified_at": "2027-01-01"}):
            event = _observed()
            event["calls"][0].update(changes)
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                calibration.monthly_measurement(
                    {"results": [{"id": "fixture", "report_spend_evidence": event}]},
                    month="2026-11")

    def test_old_requested_price_on_a_different_served_model_keeps_only_that_report_pending(self):
        previous = _observed()
        previous["calls"].append(dict(previous["calls"][0], step="u2",
                                      served_model="fictional-other"))
        artifact = {"results": [{"id": "older", "report_spend_evidence": previous},
                                {"id": "covered", "report_spend_evidence": _observed()}]}
        result = calibration.monthly_measurement(artifact, month="2026-11")
        self.assertEqual((result["observed_reports"], result["unattributed_reports"]), (1, 1))
        self.assertEqual(result["observed_seal_minute_max_usd"], "0.006")
