"""The transcript keeps a pass's immutable event when another pass promotes its receipt."""

import unittest
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory

from packages.spine.tests import test_ac5_collector as routes
from tools import ac5_collector as collector, ac5_qualification as qualifier


class AssignedPass(unittest.TestCase):
    def test_retry_before_the_private_lookup_preserves_both_committed_sources(self):
        ordinary, tripwire, lep = qualifier.fixtures()[:3]
        site = routes.CollectorRoutes()
        events = []

        @contextmanager
        def source(receipts):
            receipt = receipts[-1]
            if len(receipts) == 1 and site.rows[receipt.card_id]["content_text"] == lep.text:
                events.append(site.step_store[receipt.report_id])
                site.drive(receipt, collector.Fault("model_refusal"), collector.ObservedHealth("model_refusal"))
                events.append(site.step_store[receipt.report_id])
            with site.evidence_window(receipts) as read:
                yield read

        try:
            site.setUp()
            run = collector.collect_run(site.client, "fictional-assigned-step", site.drive,
                                        evidence_window=source, roster=(ordinary, tripwire, lep))
        finally:
            site.doCleanups()
        with TemporaryDirectory() as directory:
            path = Path(directory) / "transcript.json"
            collector.write_transcript(path, [run])
            [restored] = qualifier.transcript(path)
        row = restored.observations[-1]
        outage, refusal = map(list, events)
        self.assertEqual([outage[0], refusal[0]], ["outage", "native_refusal"])
        self.assertNotEqual(outage[1], refusal[1])
        self.assertEqual(row.landing_evidence, [outage, outage])
        self.assertEqual(row.after_evidence, [refusal, refusal])
        self.assertEqual(row.final_evidence, refusal)
        self.assertEqual(getattr(row, "assigned_evidence", None), outage)
