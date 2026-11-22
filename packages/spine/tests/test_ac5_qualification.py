"""Functional protocol witnesses with fictional receipts and an injected clock."""
import subprocess
import sys
import unittest
from collections import Counter
from dataclasses import replace
from pathlib import Path

from packages.spine.understand.pipeline import BREAKER, ProviderHealth
from tools import ac5_qualification as ac5


def rehearsal(run_id):
    clock = [30.0]
    health = ProviderHealth(clock=lambda: clock[0])
    onset_state = "open" if health.is_open else "closed"
    first, _ = health.admit()
    for _ in range(BREAKER["min_samples"]):
        health.record(False)
    blocked_state = "open" if health.is_open else "closed"
    blocked, _ = health.admit()
    clock[0] += BREAKER["open_seconds"] + 1
    probe, half_open = health.admit()
    health.record(False)
    retripped = health.admit() == (False, False)
    circuit = {"first_failure": (onset_state, first), "breaker_blocked": (blocked_state, blocked),
               "failed_probe": ("half_open" if half_open else "open", probe)}
    rows = []
    ordinary_ids = []
    effective_ranks = {}
    comparisons = []
    first_at = 30_000_000_000
    for index, fixture in enumerate(ac5.fixtures()):
        group = ac5.GROUPS[fixture.group]
        breaker, admitted = circuit.get(fixture.group, ("closed", True))
        outcome = "probe_did_not_retrip" if fixture.group == "failed_probe" and not retripped else group.outcome
        accepted_id = f"{run_id}-{fixture.key}"
        arrival = first_at + index * 1_000_000
        if fixture.priority == "ordinary":
            ordinary_ids.append(accepted_id)
        tier = {"tripwire": 1, "lep": 2, "ordinary": 3}[fixture.priority]
        effective_ranks[accepted_id] = 1 if fixture.group == "model_refusal" else tier
        page = tuple(sorted(effective_ranks, key=effective_ranks.__getitem__))
        if fixture.priority != "ordinary" and ordinary_ids:
            comparisons.append(ac5.Priority(fixture.priority, accepted_id, ordinary_ids[0], page))
        rows.append(ac5.Observation(
            fixture_key=fixture.key, intake_id=accepted_id, operator_id=accepted_id,
            arrival_ns=arrival, visible_ns=arrival + 4_500_000_000,
            intake_raw=fixture.text, operator_raw=fixture.text, breaker=breaker,
            disposition="admitted" if admitted else "blocked", outcome=outcome,
            http_status=503 if fixture.group == "http_failure" else None,
            priority=fixture.priority, observed_queue=page,
            observed_ranks=tuple(effective_ranks[report_id] for report_id in page),
            floored_at_landing=True,
        ))
    return ac5.Run(run_id, tuple(rows), tuple(comparisons))


class AC5Qualification(unittest.TestCase):
    def setUp(self):
        self.runs = [rehearsal(f"fictional-run-{index}") for index in range(1, 4)]

    def replace_last_report(self, **fields):
        run = self.runs[-1]
        self.runs[-1] = replace(run, observations=(
            *run.observations[:-1], replace(run.observations[-1], **fields),
        ))

    # acceptance-floor: AC-5 functional
    def test_three_complete_functional_rehearsals_match_the_public_distribution(self):
        self.assertEqual(Counter(row.group for row in ac5.fixtures()), {
            "first_failure": 100, "breaker_blocked": 100, "model_refusal": 20,
            "http_failure": 20, "failed_probe": 20,
        })
        last = self.runs[-1].observations[-1]
        self.replace_last_report(visible_ns=last.arrival_ns + 5_000_000_000)
        stats, failures = ac5.check_campaign(self.runs)
        self.assertEqual(failures, [])
        self.assertEqual(len(stats), 15)
        self.assertEqual(sum(group["timed"] for group in stats), 780)
        self.assertEqual(stats[-1]["max_ns"], 5_000_000_000)

    def test_one_late_report_fails_even_with_an_in_limit_p95(self):
        last = self.runs[-1].observations[-1]
        self.replace_last_report(visible_ns=last.arrival_ns + 5_000_000_001)
        stats, failures = ac5.check_campaign(self.runs)
        self.assertEqual(stats[-1]["p95_ns"], 4_500_000_000)
        self.assertTrue(any(f"{5_000_000_001} ns exceeds" in failure for failure in failures))

    def test_a_blocked_report_cannot_be_counted_as_an_admitted_failed_probe(self):
        self.replace_last_report(breaker="open", disposition="blocked", outcome="no_provider_call")
        stats, failures = ac5.check_campaign(self.runs)
        self.assertEqual(stats[-1]["timed"], 19)
        self.assertIn("breaker admission or provider outcome", failures[0])

    def test_missing_target_and_reused_execution_ids_fail(self):
        last = self.runs[-1]
        self.runs[-1] = replace(last, run_id=self.runs[0].run_id, observations=last.observations[:-1])
        _, failures = ac5.check_campaign(self.runs)
        self.assertTrue(any("distinct named executions" in failure for failure in failures))
        self.assertTrue(any("absent observations for failed_probe-020" in failure for failure in failures))

    def test_lost_raw_report_and_priority_inversion_fail(self):
        self.replace_last_report(operator_raw=None)
        run = self.runs[-1]
        ordinary, smoke, *rest = run.observations
        inverted = replace(smoke, observed_queue=(ordinary.intake_id, smoke.intake_id), observed_ranks=(3, 1))
        self.runs[-1] = replace(run, observations=(ordinary, inverted, *rest))
        _, failures = ac5.check_campaign(self.runs)
        self.assertTrue(any("operator evidence does not retain" in item for item in failures))
        self.assertTrue(any("priority inversion" in item for item in failures))

    def test_missing_first_landing_page_cannot_certify_order(self):
        self.replace_last_report(observed_queue=None)
        _, failures = ac5.check_campaign(self.runs)
        self.assertTrue(any("first actionable queue page" in problem for problem in failures))

    def test_an_unmeasured_invocation_does_not_pass(self):
        result = subprocess.run(
            [sys.executable, str(Path(ac5.__file__).resolve())],
            check=False, text=True, capture_output=True,
        )
        self.assertEqual(result.returncode, 2)
        self.assertIn("AC-5 UNMEASURED", result.stderr)
