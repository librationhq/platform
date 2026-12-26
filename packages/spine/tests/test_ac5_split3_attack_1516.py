"""Attack on #1516, round one: AC-5's ordering clause and a low-confidence-language card that lands on its deadline.

Ruling 264 (`PRODUCT_RULINGS.md`, "Item 49, AC-5's ordering clause") names this page: a card for low-confidence
language that lands on its deadline queues behind an earlier ordinary card, because 0114 did not widen the
degraded signal, while the ratified floor says zero inversion. The founder chose "Widen 0114's signal for LEP
landings": the person who may not read the notice's language gets the priority the floor promised, and the
campaign re-measures.

In an AC-5 outage with a silent provider the card lands at the card deadline (`card_landing_seconds`, 4.5 s,
`understand.card_landed`) before the first-progress budget (6 s) concludes the outage. The fictional route below
lands those cards at the ordinary rank, which ruling 264 forbids, and leaves every other report to the change's own
fictional pass. The grader owes such a card rank 3 (its rank before the floor), so the public CLI grades the
campaign's queue order as passed while each of those cards stands behind earlier ordinary reports.
"""
from __future__ import annotations

from threading import Event, Lock
import unittest
from unittest.mock import patch

from packages.spine.tests import test_ac5_collector as routes
from packages.spine.tests.test_ac5_campaign_observations import grade
from tools import ac5_collector as collector

# The provider stays silent past the card deadline in these two groups.
_SILENT = {"first_failure", "failed_probe"}


def _collect_with_deadline_landings(case, run_id):
    site = routes.CollectorRoutes()
    sampled = {}
    guard = Lock()
    original = collector._operator_landing
    landed = []

    def event_for(report_id):
        with guard:
            return sampled.setdefault(report_id, Event())

    def observe(*args):
        result = original(*args)
        report_id = result[1].get("report_id")
        if report_id is not None:
            event_for(str(report_id)).set()
        return result

    def drive(receipt, call, health):
        card = site.rows[receipt.card_id]
        if card["intake_priority"] == "lep_low_confidence" and call.group in _SILENT:
            # 0114's two-phase landing: operator-visible at the card deadline, the outage not yet concluded.
            card.update(base="triage_review", intake_rank=3, floored=False)
            case.assertTrue(event_for(receipt.report_id).wait(5), "the deadline landing was never read")
            landed.append(receipt.report_id)
        return site.drive(receipt, call, health)

    try:
        site.setUp()
        with patch.object(collector, "_operator_landing", side_effect=observe):
            run = collector.collect_run(site.client, run_id, drive, poll_seconds=0.001)
    finally:
        site.doCleanups()
    return run, landed


class LepLandedOnItsDeadline(unittest.TestCase):
    def test_the_campaign_does_not_pass_lep_cards_landed_behind_earlier_ordinary_cards(self):
        runs, behind = [], []
        for run_id in ("fictional-264-first", "fictional-264-second", "fictional-264-third"):
            run, landed = _collect_with_deadline_landings(self, run_id)
            runs.append(run)
            ordinary = {row.intake_id for row in run.observations if row.priority == "ordinary"}
            for row in run.observations:
                if row.intake_id not in landed:
                    continue
                order = list(row.observed_queue)
                shown = dict(zip(order, row.observed_ranks))
                ahead = [rid for rid in order[:order.index(row.intake_id)] if rid in ordinary]
                if shown[row.intake_id] == 3 and ahead:
                    behind.append(row.intake_id)
        # On its first actionable page each such card stands behind earlier ordinary reports.
        self.assertEqual(len(behind), 3 * 18, behind[:3])
        status, timed, failures = grade(runs)
        self.assertEqual(timed, 780, failures[:3])
        self.assertNotEqual(status, 0, "AC-5's queue order was graded passed with every low-confidence-language "
                                       "card that landed on its deadline behind earlier ordinary reports")
        self.assertTrue(any(receipt in failure for receipt in behind for failure in failures), failures[:3])


if __name__ == "__main__":
    unittest.main()
