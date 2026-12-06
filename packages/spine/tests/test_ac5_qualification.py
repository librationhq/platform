"""Functional protocol witnesses for tools/ac5_qualification.py with fictional receipts and an injected clock."""
import json
import subprocess
import sys
import unittest
from collections import Counter
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory

from tools.ac5_collector import write_transcript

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
    first_at = 30_000_000_000
    for index, fixture in enumerate(ac5.fixtures()):
        group = ac5.GROUPS[fixture.group]
        breaker, admitted = circuit.get(fixture.group, ("closed", True))
        outcome = "probe_did_not_retrip" if fixture.group == "failed_probe" and not retripped else group.outcome
        accepted_id = f"{run_id}-{fixture.key}"
        arrival = first_at + index * 1_000_000
        rows.append(ac5.Observation(
            fixture_key=fixture.key, intake_id=accepted_id, operator_id=accepted_id,
            arrival_ns=arrival, visible_ns=arrival + 4_500_000_000,
            intake_raw=fixture.text, operator_raw=fixture.text, breaker=breaker,
            disposition="admitted" if admitted else "blocked", outcome=outcome,
            http_status=503 if fixture.group == "http_failure" else None,
            pipeline_causes=({"first_failure": "first_progress", "breaker_blocked": "breaker_open",
                              "failed_probe": "first_progress", "model_refusal": "refusal",
                              "http_failure": "transport_error"}[fixture.group],),
            provider_activity=ac5.ProviderActivity(int(admitted), 0, int(fixture.group == "model_refusal"),
                                                   int(fixture.group == "http_failure")),
            native_refusals=int(fixture.group == "model_refusal"),
            circuit=ac5.CircuitEvidence((breaker,), ((fixture.group == "model_refusal",) if admitted else ()),
                                        breaker == "closed", fixture.group == "failed_probe"),
        ))
    return ac5.Run(run_id, tuple(rows))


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

    def test_old_or_contradictory_transcript_lacks_evidence_of_a_silent_probe(self):
        for activity in (None, ac5.ProviderActivity(1, 1, 0, 0), ac5.ProviderActivity(1, 0, 1, 0),
                         ac5.ProviderActivity(1, 0, 0, 1), ac5.ProviderActivity(2, 0, 0, 0)):
            with self.subTest(activity=activity):
                self.replace_last_report(provider_activity=activity)
                stats, failures = ac5.check_campaign(self.runs)
                self.assertEqual(stats[-1]["timed"], 19)
                self.assertTrue(failures)

    def test_silent_calls_without_a_pipeline_timeout_cannot_qualify(self):
        for causes in (None, (), ("refusal",)):
            with self.subTest(causes=causes):
                self.replace_last_report(pipeline_causes=causes)
                stats, failures = ac5.check_campaign(self.runs)
                self.assertEqual(stats[-1]["timed"], 19)
                self.assertTrue(failures)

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

    def test_lost_raw_repeated_assigned_body_and_receipt_are_rejected(self):
        first, last = self.runs[-1].observations[0], self.runs[-1].observations[-1]
        for changes, reason in [
            ({"operator_raw": None}, "operator evidence"),
            ({"intake_raw": first.intake_raw, "operator_raw": first.intake_raw}, "assigned fixture"),
            ({"intake_id": first.intake_id, "operator_id": first.intake_id}, "reused intake report"),
        ]:
            with self.subTest(changes=changes):
                self.replace_last_report(**{**vars(last), **changes})
                self.assertTrue(any(reason in msg for msg in ac5.check_campaign(self.runs)[1]))

    def test_passing_transcript_explicitly_leaves_order_and_host_unevaluated(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "measurements.json"
            write_transcript(path, self.runs)
            result = subprocess.run([sys.executable, ac5.__file__, "--observations", str(path)],
                                    check=True, text=True, capture_output=True)
        report = json.loads(result.stdout)
        self.assertEqual(sum(group["timed"] for group in report["statistics"]), 780)
        self.assertEqual(report["queue_order"], "unevaluated")
        self.assertEqual(report["approved_host_performance"], "unevaluated")

    def test_an_unmeasured_invocation_does_not_pass(self):
        result = subprocess.run(
            [sys.executable, str(Path(ac5.__file__).resolve())],
            check=False, text=True, capture_output=True,
        )
        self.assertEqual(result.returncode, 2)
        self.assertIn("AC-5 UNMEASURED", result.stderr)

    def test_failed_probe_rejects_trailing_closed_admission_while_allowing_trailing_open(self):
        last = self.runs[-1].observations[-1]
        self.replace_last_report(circuit=replace(last.circuit, admissions=("half_open", "open")))
        stats, failures = ac5.check_campaign(self.runs)
        self.assertEqual(failures, [])
        self.assertEqual(stats[-1]["timed"], 20)

        for bad in (("half_open", "closed"), ("half_open", "open", "closed"), ("half_open", "half_open")):
            with self.subTest(admissions=bad):
                self.replace_last_report(circuit=replace(last.circuit, admissions=bad))
                stats, failures = ac5.check_campaign(self.runs)
                self.assertEqual(stats[-1]["timed"], 19)
                self.assertTrue(failures)

    def test_silent_timeout_groups_reject_hard_timeout_backstop(self):
        for target_index in (0, -1):  # first_failure-001 and failed_probe-020
            obs = list(self.runs[-1].observations)
            original = obs[target_index]
            for bad_causes in (("hard_timeout",), ("first_progress", "hard_timeout")):
                with self.subTest(fixture=original.fixture_key, causes=bad_causes):
                    activity = (ac5.ProviderActivity(2, 0, 0, 0)
                                if len(bad_causes) == 2 and original.fixture_key.startswith("first_failure")
                                else original.provider_activity)
                    records = (False, False) if activity.calls == 2 else original.circuit.records
                    admissions = ("closed", "closed") if activity.calls == 2 else original.circuit.admissions
                    obs[target_index] = replace(
                        original,
                        pipeline_causes=bad_causes,
                        provider_activity=activity,
                        circuit=replace(original.circuit, admissions=admissions, records=records),
                    )
                    runs = [*self.runs[:-1], replace(self.runs[-1], observations=tuple(obs))]
                    stats, failures = ac5.check_campaign(runs)
                    self.assertTrue(any("hard backstop" in f or "watchdog" in f for f in failures), failures)
                    group_stat = next(s for s in stats if s["run"] == self.runs[-1].run_id
                                      and s["group"] == original.fixture_key.split("-")[0])
                    self.assertEqual(group_stat["timed"], group_stat["expected"] - 1)

    def test_reused_intake_id_does_not_credit_timing_and_empty_ids_do_not_emit_spurious_reuse(self):
        first, last = self.runs[-1].observations[0], self.runs[-1].observations[-1]
        self.replace_last_report(intake_id=first.intake_id, operator_id=first.intake_id)
        stats, failures = ac5.check_campaign(self.runs)
        self.assertTrue(any("reused intake report" in f for f in failures))
        self.assertEqual(stats[-1]["timed"], 19)

        obs = list(self.runs[-1].observations)
        for idx in (-2, -1):
            obs[idx] = ac5.Observation(
                obs[idx].fixture_key, "", None, obs[idx].arrival_ns, None,
                obs[idx].intake_raw, None, "unknown", "unobserved", "intake_not_admitted",
            )
        runs = [*self.runs[:-1], replace(self.runs[-1], observations=tuple(obs))]
        stats, failures = ac5.check_campaign(runs)
        self.assertEqual(stats[-1]["timed"], 18)
        self.assertFalse(any("reused intake report" in f for f in failures), failures)

    def test_mutation_guards_timing_operator_id_run_count_and_fixture_keys(self):
        last = self.runs[-1].observations[-1]
        fixture = ac5.fixtures()[-1]
        # Timing bounds: arrival_ns >= 0 and visible_ns >= arrival_ns
        self.assertIsNotNone(ac5.check_case(fixture, replace(last, arrival_ns=-1, visible_ns=10)))
        self.assertIsNotNone(ac5.check_case(fixture, replace(last, visible_ns=last.arrival_ns - 1)))
        # Operator ID must match intake ID
        self.assertIsNotNone(ac5.check_case(fixture, replace(last, operator_id="different-id")))

        # Run count must equal RUN_COUNT (3)
        for bad_runs in (self.runs[:2], [*self.runs, rehearsal("fictional-run-4")]):
            with self.subTest(run_count=len(bad_runs)):
                _, failures = ac5.check_campaign(bad_runs)
                self.assertTrue(any("Expected 3 distinct named executions" in f for f in failures))

        # Unknown fixture_key and duplicate fixture_key within a run
        for extra in (replace(last, fixture_key="unknown_group-001"), last):
            with self.subTest(extra_key=extra.fixture_key):
                bad_run = replace(self.runs[-1], observations=(*self.runs[-1].observations, extra))
                _, failures = ac5.check_campaign([*self.runs[:-1], bad_run])
                self.assertTrue(any("unexpected or repeated fixture" in f for f in failures))

    def test_transcript_deserializes_tuples_and_rejects_malformed_objects(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "valid.json"
            write_transcript(path, self.runs)
            restored = ac5.transcript(path)
            sample = restored[0].observations[0]
            self.assertIsInstance(sample.pipeline_causes, tuple)
            self.assertIsInstance(sample.circuit.admissions, tuple)
            self.assertIsInstance(sample.circuit.records, tuple)

            for payload in (
                ["not-an-object"],
                {"runs": ["not-a-run"]},
                {"runs": [{"run_id": "r1", "observations": ["not-a-dict"]}]},
                {"runs": [{"run_id": "r1", "observations": [{"provider_activity": "bad"}]}]},
                {"runs": [{"run_id": "r1", "observations": [{"circuit": ["bad"]}]}]},
            ):
                bad_path = Path(directory) / "bad.json"
                bad_path.write_text(json.dumps(payload), encoding="utf-8")
                with self.subTest(payload=payload):
                    with self.assertRaises(ValueError):
                        ac5.transcript(bad_path)
                    reply = subprocess.run(
                        [sys.executable, ac5.__file__, "--observations", str(bad_path)],
                        text=True, capture_output=True,
                    )
                    self.assertEqual(reply.returncode, 2)
                    self.assertIn("Invalid AC-5 transcript", reply.stderr)

    def test_timestamp_shifted_replay_across_runs_fails_closed(self):
        # Cures R2 [P1]: copying 1 execution into runs 2 & 3 with +1ns/+2ns shifts cannot pass.
        one = self.runs[0]
        shifted_runs = [
            one,
            ac5.Run(
                "fictional-run-shifted-2",
                tuple(replace(r, arrival_ns=r.arrival_ns + 1, visible_ns=r.visible_ns + 1)
                      for r in one.observations),
            ),
            ac5.Run(
                "fictional-run-shifted-3",
                tuple(replace(r, arrival_ns=r.arrival_ns + 2, visible_ns=r.visible_ns + 2)
                      for r in one.observations),
            ),
        ]
        stats, failures = ac5.check_campaign(shifted_runs)
        self.assertEqual(sum(g["timed"] for g in stats), 260)
        self.assertEqual(sum("replayed intake report across runs" in f for f in failures), 520)
        with TemporaryDirectory() as directory:
            path = Path(directory) / "shifted.json"
            write_transcript(path, shifted_runs)
            reply = subprocess.run(
                [sys.executable, ac5.__file__, "--observations", str(path)],
                text=True, capture_output=True,
            )
        self.assertEqual(reply.returncode, 1)

    def test_whitespace_padded_ids_and_mixed_case_uuid_duplicates_fail_closed(self):
        # Cures R2 [P2] #1: reject leading/trailing whitespace and casefold UUID duplicates.
        first = self.runs[0].observations[0]
        last = self.runs[-1].observations[-1]
        fixture = ac5.fixtures()[-1]

        # 1. Leading/trailing whitespace in intake_id
        for bad_id in (f" {last.intake_id}", f"{last.intake_id} "):
            with self.subTest(intake_id=bad_id):
                self.assertIsNotNone(ac5.check_case(fixture, replace(last, intake_id=bad_id, operator_id=bad_id)))

        # 2. Leading/trailing whitespace or case-variant duplicate in run_id
        for bad_run_id in (" fictional-run-3", "fictional-run-3 ", self.runs[0].run_id.upper()):
            with self.subTest(run_id=bad_run_id):
                bad_runs = [*self.runs[:-1], replace(self.runs[-1], run_id=bad_run_id)]
                _, failures = ac5.check_campaign(bad_runs)
                self.assertTrue(any("Expected 3 distinct named executions" in f for f in failures), failures)

        # 3. Mixed-case UUID duplicate within a run AND across runs
        uid_lower = "00000000-0000-4000-8000-00000000abcd"
        uid_upper = uid_lower.upper()
        obs_run0 = list(self.runs[0].observations)
        obs_run0[0] = replace(obs_run0[0], intake_id=uid_lower, operator_id=uid_lower)
        # Within-run case-variant duplicate
        obs_run0_dup = [*obs_run0[:-1], replace(obs_run0[-1], intake_id=uid_upper, operator_id=uid_upper)]
        _, within_failures = ac5.check_campaign([replace(self.runs[0], observations=tuple(obs_run0_dup)), *self.runs[1:]])
        self.assertTrue(any("reused intake report" in f for f in within_failures), within_failures)
        # Across-run case-variant duplicate (with different timestamp)
        obs_run2 = [*self.runs[2].observations[:-1], replace(
            self.runs[2].observations[-1],
            intake_id=uid_upper, operator_id=uid_upper,
            arrival_ns=first.arrival_ns + 999_999_999,
            visible_ns=first.arrival_ns + 1_999_999_999,
        )]
        _, across_failures = ac5.check_campaign([
            replace(self.runs[0], observations=tuple(obs_run0)),
            self.runs[1],
            replace(self.runs[2], observations=tuple(obs_run2)),
        ])
        self.assertTrue(any("replayed intake report across runs" in f for f in across_failures), across_failures)

    def test_zero_duration_zero_arrival_and_backwards_arrival_timestamps_fail_closed(self):
        # Cures R2 [P2] #2: 0 < arrival_ns < visible_ns and non-decreasing within-run arrival_ns.
        last = self.runs[-1].observations[-1]
        fixture = ac5.fixtures()[-1]
        self.assertIsNotNone(ac5.check_case(fixture, replace(last, arrival_ns=0, visible_ns=10)))
        self.assertIsNotNone(ac5.check_case(fixture, replace(last, visible_ns=last.arrival_ns)))

        # Backwards within-run arrival_ns (still positive and < visible_ns)
        self.replace_last_report(arrival_ns=last.arrival_ns - 5_000_000, visible_ns=last.arrival_ns - 4_000_000)
        stats, failures = ac5.check_campaign(self.runs)
        self.assertEqual(stats[-1]["timed"], 19)
        self.assertTrue(any("precedes earlier observation" in f for f in failures), failures)

    def test_healthy_to_blackhole_refuses_probe_reopened_true(self):
        # Cures R2 [P3]: healthy_to_blackhole with probe_reopened=True is inconsistent.
        first = self.runs[0].observations[0]
        outcome, problem = ac5.provider_condition(
            first.provider_activity,
            first.pipeline_causes,
            ac5.CircuitEvidence(("closed", "half_open"), (False,), True, True),
            first.native_refusals,
            first.http_status,
        )
        self.assertEqual(outcome, "inconsistent")
        self.assertIn("probe_reopened", problem)

    def test_check_campaign_materializes_one_shot_iterators_and_rejects_invalid_sequences(self):
        expected_stats, expected_failures = ac5.check_campaign(self.runs)
        self.assertEqual(expected_failures, [])

        # One-shot iterator and generator of 3 valid runs match list/tuple identically.
        for label, maker in (
            ("tuple", lambda: tuple(self.runs)),
            ("iter", lambda: iter(self.runs)),
            ("generator", lambda: (r for r in self.runs)),
        ):
            with self.subTest(valid_runs=label):
                stats, failures = ac5.check_campaign(maker())
                self.assertEqual(stats, expected_stats)
                self.assertEqual(failures, expected_failures)

        # Empty iterator matches empty tuple identically.
        self.assertEqual(ac5.check_campaign(iter(())), ac5.check_campaign(()))
        self.assertEqual(ac5.check_campaign((r for r in ())), ([], ["Expected 3 distinct named executions"]))

        # Invalid campaign passed as a one-shot generator reports every failure (no short-circuit exhaustion).
        bad_id_run = replace(self.runs[0], run_id="  padded ")
        replayed_run = replace(self.runs[1], run_id="fictional-run-replayed", observations=self.runs[0].observations)
        bad_list = [bad_id_run, replayed_run, self.runs[2]]
        expected_bad = ac5.check_campaign(bad_list)
        got_bad = ac5.check_campaign(r for r in bad_list)
        self.assertEqual(got_bad, expected_bad)
        self.assertTrue(any("distinct named executions" in f for f in got_bad[1]))
        self.assertTrue(any("replayed intake report across runs" in f for f in got_bad[1]))

        # Non-iterables, strings, bytes, mappings, and unordered sets fail closed cleanly.
        for label, bad_runs in (
            ("none", None),
            ("int", 3),
            ("str", "abc"),
            ("bytes", b"abc"),
            ("bytearray", bytearray(b"abc")),
            ("memoryview", memoryview(b"abc")),
            ("dict", {"a": self.runs[0], "b": self.runs[1], "c": self.runs[2]}),
            ("set", {"a", "b", "c"}),
            ("frozenset", frozenset({"a", "b", "c"})),
        ):
            with self.subTest(bad_runs=label):
                stats, failures = ac5.check_campaign(bad_runs)
                self.assertEqual(stats, [])
                self.assertTrue(any("Expected 3 distinct named executions" in f for f in failures), failures)
