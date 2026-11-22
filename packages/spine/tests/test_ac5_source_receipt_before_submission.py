"""An AC-5 queue read can include backlog, but cannot precede the receipt it measures."""
import unittest
from dataclasses import replace

from packages.spine.tests import test_ac5_collector as routes
from tools import ac5_chronology, ac5_collector, ac5_qualification


class ReceiptBeforeSubmission(unittest.TestCase):
    def test_an_existing_backlog_identity_cannot_be_assigned_to_a_later_submission(self):
        site = routes.CollectorRoutes()
        try:
            site.setUp()
            plan = ac5_qualification.fixtures()[:4]
            run = ac5_collector.collect_run(site.client, "fictional-chronology-receipt", site.drive,
                                            roster=plan, poll_seconds=.001)
        finally:
            site.doCleanups()
        first, second, earlier, later = run.observations
        self.assertLess(earlier.finished_ns, later.arrival_ns)
        self.assertIsNotNone(earlier.after_pass)
        planned = {fixture.key: fixture for fixture in plan}

        for phase in ("poll", "landing", "after"):
            for future in (False, True):
                with self.subTest(phase=phase, future=future):
                    identity = later.intake_id if future else "fictional-independent-backlog"
                    if phase == "poll":
                        poll = ac5_qualification.PollPage(earlier.arrival_ns, [(identity, 3)],
                                                          None, {}, None)
                        changed = replace(earlier, polling_pages=(poll, *earlier.polling_pages))
                    elif phase == "landing":
                        changed = replace(earlier, observed_queue=(*earlier.observed_queue, identity),
                                          observed_ranks=(*earlier.observed_ranks, 3))
                    else:
                        changed = replace(earlier, after_pass=(*earlier.after_pass, (identity, 3)))
                    observed = replace(run, observations=(first, second, changed, later))
                    actual = ac5_chronology.resolve(observed, planned)
                    self.assertEqual(bool(actual.failures), future, actual.failures)
