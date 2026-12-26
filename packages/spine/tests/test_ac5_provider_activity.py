"""A local timeout and a silent provider are independently observable facts."""

import unittest
from threading import Event, Thread
from types import SimpleNamespace
from unittest.mock import patch

from packages.spine.tests.test_ac5_collector import ticking_clock
from packages.spine.tests.test_ac5_provider_silence import fictional_site
from packages.spine.understand import pipeline
from packages.spine.understand.client import CallResult
from tools import ac5_collector as collector, ac5_qualification as grader


class ProviderActivityCases(unittest.TestCase):
    def exercise(self, site, fixture, behavior):
        def drive(receipt, fault, health):
            self.assertEqual(health.admit(), (True, fixture.group == "failed_probe"))
            observed, handoff, wake = Event(), Event(), Event()
            now = [100.0]
            slot = pipeline._Slot(started=now[0], wake=wake)
            original = fault._respond

            def provider(step, prompt, progress):
                if behavior in {"silent", "progress_only"}:
                    if behavior == "progress_only":
                        progress()
                    observed.set()
                    fault.release.wait()
                    raise TimeoutError("fictional cleanup")
                if behavior == "returned_no_progress":
                    return CallResult("", 0, 0, "fictional-ac5")
                fault.group = behavior
                return original(step, prompt, progress)

            def delayed_consumer(step, prompt, progress):
                try:
                    return fault(step, prompt, progress)
                finally:
                    observed.set()
                    handoff.wait()

            fault._respond = provider
            worker = Thread(target=pipeline._run_step, args=(delayed_consumer, "u1", "", slot))
            self.addCleanup(worker.join, 60)
            with patch.object(pipeline, "time", SimpleNamespace(monotonic=lambda: now[0])):
                worker.start()
                try:
                    self.assertTrue(observed.wait(60))
                    self.assertEqual(slot.progress_at is not None, behavior in {"progress_only", "model_refusal"})
                    now[0] += pipeline.BUDGETS["first_progress_seconds"] + 0.01
                    resolved, pending = pipeline._collect_round(
                        {"u1": slot}, health, slot.started, (), wake=wake, on_result=lambda *_: None,
                    )
                    self.assertFalse(pending)
                    cause = resolved["u1"][0].cause
                    self.assertEqual(cause, "first_progress")
                finally:
                    handoff.set()
            site.rows[receipt.card_id]["base"] = "triage_review"
            return {"causes": {cause}}

        with ticking_clock():
            [row] = collector.collect_run(site.client, "fictional-bounded-activity", drive,
                                          roster=[fixture], poll_seconds=0.001).observations
        return row

    def test_each_assigned_condition_records_its_own_provider_activity(self):
        expected = {
            "first_failure": ((1, 0, 0, 0), "first_progress"),
            "breaker_blocked": ((0, 0, 0, 0), "breaker_open"),
            "model_refusal": ((1, 1, 1, 0), "refusal"),
            "http_failure": ((1, 0, 0, 1), "transport_error"),
            "failed_probe": ((1, 0, 0, 0), "first_progress"),
        }
        roster = [next(f for f in grader.fixtures() if f.group == group) for group in expected]
        with fictional_site() as site, ticking_clock():
            run = collector.collect_run(site.client, "fictional-five-conditions", site.drive, roster=roster)
        for fixture, row in zip(roster, run.observations, strict=True):
            counts, cause = expected[fixture.group]
            with self.subTest(condition=fixture.group):
                self.assertEqual(row.provider_activity, grader.ProviderActivity(*counts))
                self.assertEqual(row.pipeline_causes, (cause,))
                self.assertIsNone(grader.check_case(fixture, row))

    def test_timeout_conditions_require_unanswered_calls_without_progress(self):
        submitted = grader.fixtures()
        for condition in ("first_failure", "failed_probe"):
            fixture = next(item for item in submitted if item.group == condition)
            for behavior, counts in [
                ("silent", (1, 0, 0, 0)), ("progress_only", (1, 1, 0, 0)),
                ("returned_no_progress", (1, 0, 1, 0)), ("model_refusal", (1, 1, 1, 0)),
                ("http_failure", (1, 0, 0, 1)),
            ]:
                with self.subTest(condition=condition, behavior=behavior), fictional_site() as site:
                    row = self.exercise(site, fixture, behavior)
                    self.assertIsNotNone(row.visible_ns)
                    self.assertEqual(row.pipeline_causes, ("first_progress",))
                    self.assertEqual(row.provider_activity, grader.ProviderActivity(*counts))
                    self.assertEqual(grader.check_case(fixture, row) is None, behavior == "silent")
