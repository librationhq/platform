"""A sorted page cannot qualify a campaign receipt that was displayed before its intake."""
import unittest
from dataclasses import replace

from packages.spine.tests.test_ac5_campaign_observations import collect
from tools import ac5_qualification as grader


class GradeBeforeSubmission(unittest.TestCase):
    def test_distinguishes_existing_backlog_from_a_later_participant_on_an_earlier_page(self):
        run = collect("fictional-grade-before-intake", roster=grader.fixtures()[:4])
        first, second, earlier, later = run.observations
        self.assertLess(earlier.finished_ns, later.arrival_ns)
        self.assertIsNotNone(earlier.after_pass)
        reports = {row.intake_id: row.priority for row in run.observations}
        self.assertEqual(grader.check_priority(run, reports), [])
        for phase in ("poll", "landing", "after"):
            for future in (False, True):
                with self.subTest(phase=phase, future=future):
                    identity = later.intake_id if future else "fictional-independent-backlog"
                    comparisons = run.priority
                    if phase == "poll":
                        poll = grader.PollPage(earlier.arrival_ns, [(identity, 3)], None, {}, None)
                        changed = replace(earlier, polling_pages=(poll, *earlier.polling_pages))
                    elif phase == "landing":
                        order = (*earlier.observed_queue, identity)
                        changed = replace(earlier, observed_queue=order, observed_ranks=(*earlier.observed_ranks, 3))
                        comparisons = tuple(replace(pair, observed_queue=order) if pair.priority_id == earlier.intake_id
                                            else pair for pair in comparisons)
                    else:
                        changed = replace(earlier, after_pass=(*earlier.after_pass, (identity, 3)))
                    observed = replace(run, observations=(first, second, changed, later), priority=comparisons)
                    failures = grader.check_priority(observed, reports)
                    self.assertEqual(bool(failures), future, failures)
