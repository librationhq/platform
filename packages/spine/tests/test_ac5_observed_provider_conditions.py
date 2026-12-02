"""The CLI checks a condition against activity and causes supplied for that receipt."""

import contextlib
import io
import json
import subprocess
import sys
import unittest
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory

from packages.spine.tests import test_ac5_collector as routes
from packages.spine.tests.test_ac5_provider_silence import fictional_site
from tools import ac5_collector as collector
from tools import ac5_qualification as grader


class ObservedProviderConditions(unittest.TestCase):
    def test_non_silent_groups_reject_explicitly_contradictory_observations(self):
        baseline = routes.shared_baseline_runs()
        with fictional_site() as site:
            last = collector.collect_run(site.client, "fictional-2", site.drive, poll_seconds=0.001)
        receipts = {r.fixture_key: r for r in last.observations}
        blocked = receipts["breaker_blocked-001"]
        refusal = receipts["model_refusal-001"]
        http = receipts["http_failure-001"]
        self.assertEqual((blocked.provider_activity.calls, blocked.pipeline_causes), (0, ("breaker_open",)))
        self.assertEqual((refusal.provider_activity.returned, refusal.pipeline_causes), (1, ("refusal",)))
        self.assertEqual((http.provider_activity.raised, http.pipeline_causes), (1, ("transport_error",)))

        with TemporaryDirectory() as directory:
            path = Path(directory) / "fictional.json"

            def grade(run, *, via_subprocess=False):
                collector.write_transcript(path, [*baseline, run])
                if via_subprocess:
                    reply = subprocess.run([sys.executable, grader.__file__, "--observations", str(path)],
                                           capture_output=True, text=True)
                    rc, out = reply.returncode, reply.stdout
                else:
                    buf = io.StringIO()
                    with contextlib.redirect_stdout(buf):
                        rc = grader.main(["--observations", str(path)])
                    out = buf.getvalue()
                report = json.loads(out)
                return rc, sum(g["timed"] for g in report["statistics"]), report["failures"]

            self.assertEqual(grade(last, via_subprocess=True), (0, 780, []))
            for row, wrong_activity, wrong_causes in [
                (blocked, refusal.provider_activity, refusal.pipeline_causes),
                (refusal, blocked.provider_activity, http.pipeline_causes),
                (http, blocked.provider_activity, refusal.pipeline_causes),
            ]:
                for field, value in (("provider_activity", wrong_activity), ("pipeline_causes", wrong_causes)):
                    with self.subTest(receipt=row.fixture_key, field=field):
                        revised = replace(row, **{field: value})
                        observations = tuple(revised if item == row else item for item in last.observations)
                        status, timed, failures = grade(replace(last, observations=observations))
                        self.assertNotEqual(status, 0, f"Credited {timed} despite contradictory {field}: {failures}")
