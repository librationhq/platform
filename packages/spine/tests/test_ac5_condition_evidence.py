"""Conditions graded through the same live and serialized observations."""
import unittest
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from packages.spine.tests.test_ac5_provider_silence import fictional_site
from tools import ac5_collector as collector, ac5_qualification as grader


class ConditionEvidence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.roster = {group: next(f for f in grader.fixtures() if f.group == group)
                      for group in grader.GROUPS}
        with fictional_site() as site:
            run = collector.collect_run(site.client, "fictional-conditions", site.drive,
                                        roster=cls.roster.values(), poll_seconds=0.001)
        with TemporaryDirectory() as directory:
            path = Path(directory) / "reports.json"
            collector.write_transcript(path, [run])
            [replayed] = grader.transcript(path)
        cls.rows = dict(zip(cls.roster, replayed.observations, strict=True))

    def test_missing_and_impossible_evidence_never_earns_a_timing(self):
        for group, row in self.rows.items():
            for fields in (
                {"circuit": None}, {"provider_activity": None}, {"pipeline_causes": None},
                {"native_refusals": None}, {"native_refusals": -1},
                {"provider_activity": grader.ProviderActivity(1, 0, 1, 1)},
                {"provider_activity": grader.ProviderActivity(0, 1, 0, 0)},
                {"provider_activity": grader.ProviderActivity(True, 0, 0, 0)},
                {"circuit": replace(row.circuit, admissions=())},
                {"circuit": replace(row.circuit, records=("no",))},
                {"pipeline_causes": (*row.pipeline_causes, "unrecognized_cause")},
            ):
                with self.subTest(group=group, fields=fields):
                    problem = grader.check_case(self.roster[group], replace(row, **fields))
                    self.assertIsNotNone(problem)

    def test_first_failure_needs_a_healthy_start_and_failed_probe_needs_reopening(self):
        for group, fields in (("first_failure", {"healthy_start": False}),
                              ("failed_probe", {"probe_reopened": False}),
                              ("breaker_blocked", {"admissions": ("open", "closed")})):
            with self.subTest(group=group):
                row = self.rows[group]
                changed = replace(row, circuit=replace(row.circuit, **fields))
                self.assertIsNotNone(grader.check_case(self.roster[group], changed))

    def test_admitted_siblings_auxiliary_causes_and_progress_do_not_define_a_bucket(self):
        for group in ("model_refusal", "http_failure"):
            row = self.rows[group]
            counters = grader.ProviderActivity(2, 0 if group == "model_refusal" else 7,
                                              2 if group == "model_refusal" else 1,
                                              0 if group == "model_refusal" else 1)
            for phase in ("closed", "half_open"):
                circuit = grader.CircuitEvidence((phase, "closed", "open"), (True, False),
                                                 phase == "closed", False)
                revised = replace(row, breaker=phase, circuit=circuit, provider_activity=counters,
                                  pipeline_causes=(*row.pipeline_causes, "breaker_open", "not_dispatched"))
                self.assertIsNone(grader.check_case(self.roster[group], revised))

    def test_half_open_admission_can_observe_a_real_refusal_or_http_failure(self):
        actual = collector.ObservedHealth
        for group in ("model_refusal", "http_failure"):
            with self.subTest(group=group), fictional_site() as site:
                with patch.object(collector, "ObservedHealth", side_effect=lambda _: actual("failed_probe")):
                    [row] = collector.collect_run(site.client, "fictional-half-open", site.drive,
                                                  roster=[self.roster[group]], poll_seconds=0.001).observations
                self.assertEqual(row.breaker, "half_open")
                self.assertIsNone(grader.check_case(self.roster[group], row))

    def test_an_http_response_outside_the_assigned_5xx_does_not_earn_its_timing(self):
        fixture = self.roster["http_failure"]
        def drive(receipt, call, health):
            def ordinary_http_failure(*args):
                call.http_status = 429
                raise collector.ProviderHTTPError("fictional HTTP 429")
            call._respond = ordinary_http_failure
            return site.drive(receipt, call, health)
        with fictional_site() as site:
            [row] = collector.collect_run(site.client, "fictional-429", drive, roster=[fixture],
                                          poll_seconds=0.001).observations
        self.assertEqual((row.http_status, row.pipeline_causes), (429, ("transport_error",)))
        self.assertIsNotNone(grader.check_case(fixture, row))

    def test_refusal_and_http_in_the_same_pass_remain_ambiguous(self):
        refusal = self.roster["model_refusal"]
        def drive(receipt, call, health):
            self.assertEqual(health.admit(), (True, False))
            call("u1", "", lambda: None)
            health.record(True)
            self.assertEqual(health.admit(), (True, False))
            call.group = "http_failure"
            with self.assertRaises(collector.ProviderHTTPError):
                call("u2", "", lambda: None)
            health.record(False)
            site.rows[receipt.card_id]["base"] = "triage_review"
            return {"causes": ("refusal", "transport_error")}
        with fictional_site() as site:
            [row] = collector.collect_run(site.client, "fictional-mixed", drive,
                                          roster=[refusal], poll_seconds=0.001).observations
        self.assertEqual(row.outcome, "ambiguous")
        self.assertIn("ambiguous", grader.check_case(refusal, row))
        self.assertEqual(row.provider_activity, grader.ProviderActivity(2, 1, 1, 1))
