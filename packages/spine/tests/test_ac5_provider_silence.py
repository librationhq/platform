"""A local delay after a fictional provider answers is not a silent provider."""

import json
import subprocess
import sys
import unittest
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Event, Thread
from types import SimpleNamespace
from unittest.mock import patch

from packages.spine.tests import test_ac5_collector as routes
from packages.spine.understand import pipeline
from tools import ac5_collector as collector
from tools import ac5_qualification as grader


@contextmanager
def fictional_site():
    site = routes.CollectorRoutes()
    try:
        site.setUp()
        yield site
    finally:
        site.doCleanups()


class ProviderSilence(unittest.TestCase):
    def test_first_failure_requires_provider_silence_even_when_the_pipeline_times_out(self):
        runs = list(routes.shared_baseline_runs())

        observed = []
        with fictional_site() as site:
            def drive(receipt, fault, health):
                if not site.rows[receipt.card_id]["content_text"].endswith("AC-5 first_failure-001."):
                    return site.drive(receipt, fault, health)
                self.assertEqual(health.admit(), (True, False))
                fault.group = "model_refusal"
                answered, release, wake = Event(), Event(), Event()
                now = [100.0]
                slot = pipeline._Slot(started=now[0], wake=wake)
                results = []

                def hold_local_handoff(step, prompt, on_progress):
                    result = fault(step, prompt, on_progress)
                    results.append(result.output.cause)
                    answered.set()
                    release.wait()
                    return result

                with patch.object(pipeline, "time", SimpleNamespace(monotonic=lambda: now[0])):
                    worker = Thread(target=pipeline._run_step, args=(hold_local_handoff, "u1", "", slot))
                    worker.start()
                    try:
                        self.assertTrue(answered.wait(60))
                        self.assertEqual(results, ["refusal"])
                        self.assertEqual(slot.progress_at, now[0])
                        self.assertTrue(fault.native_refusal)
                        now[0] += pipeline.BUDGETS["first_progress_seconds"] + 0.01
                        resolved, pending = pipeline._collect_round(
                            {"u1": slot}, health, slot.started, (), wake=wake, on_result=lambda *_: None,
                        )
                    finally:
                        release.set()
                        worker.join(60)
                    self.assertFalse(worker.is_alive())
                self.assertFalse(pending)
                cause = resolved["u1"][0].cause
                self.assertEqual(cause, "first_progress")
                observed.append((fault.calls, fault.native_refusal, results[0], cause))
                site.rows[receipt.card_id]["base"] = "triage_review"
                return {"causes": {cause}}

            with routes.ticking_clock():
                runs.append(collector.collect_run(site.client, "fictional-handoff", drive, poll_seconds=0.001))

        self.assertEqual(observed, [(1, True, "refusal", "first_progress")])
        with TemporaryDirectory() as directory:
            path = Path(directory) / "campaign.json"
            collector.write_transcript(path, runs)
            reply = subprocess.run([sys.executable, grader.__file__, "--observations", str(path), "--measurement-only"],
                                   text=True, capture_output=True)
        report = json.loads(reply.stdout)
        timed = sum(group["timed"] for group in report["statistics"])
        self.assertNotEqual(reply.returncode, 0,
                            f"Credited {timed} timings although the provider answered: {report['failures']}")
        self.assertEqual(report["failures"], [
            "fictional-handoff/first_failure-001: inconsistent provider condition: "
            "provider silence is contradicted by activity or circuit results"])
