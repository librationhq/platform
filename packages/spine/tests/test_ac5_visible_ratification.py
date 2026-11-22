"""An operator ratifies a still-visible report while the queue is read."""

import unittest
from unittest.mock import patch

from packages.spine.statespec import model
from packages.spine.tests import test_ac5_collector as routes
from packages.spine.tests.test_ac5_campaign_observations import collect
from packages.spine.tests.test_ac5_priority_during_polling import grade
from tools import ac5_collector as collector


class VisibleRatification(unittest.TestCase):
    def test_ratifying_a_visible_lep_receipt_does_not_erase_its_observed_order(self):
        site = routes.CollectorRoutes()
        target = "http_failure-003"
        returned = []
        ratify = next(action for action in model.actions() if action.name == "operator_ratify")

        def read_page(conn, *, tenant_id):
            page = site.read_queue(conn, tenant_id=tenant_id)
            row = next((row for row in page.rows if row.content_text.endswith(f"AC-5 {target}.")), None)
            if row and row.base == "triage_review" and len(returned) < 2:
                returned.append(row.intake_rank)
                if len(returned) == 2:
                    # The public GET has selected its rows. Commit the ordinary
                    # ratification before returning the same visible report.
                    state = model.CardState(base=model.Base(row.base))
                    self.assertTrue(ratify.guard(state))
                    site.rows[str(row.card_id)]["base"] = ratify.effect(state).base.value
            return page

        try:
            site.setUp()
            with patch.object(routes.api, "read_queue", side_effect=read_page):
                run = collector.collect_run(site.client, "fictional-visible-ratification", site.drive,
                                            poll_seconds=0.001)
        finally:
            site.doCleanups()

        row = next(r for r in run.observations if r.fixture_key == target)
        self.assertEqual(returned, [2, 2])
        self.assertEqual(dict(zip(row.observed_queue, row.observed_ranks))[row.intake_id], 2)
        self.assertEqual(dict(row.after_pass)[row.intake_id], 2)
        self.assertEqual({rank for _, rank in row.after_pass}, {1, 2, 3})
        self.assertEqual(row.landing_evidence, (row.final_evidence, row.final_evidence))
        self.assertEqual(row.after_evidence, row.landing_evidence)
        self.assertEqual(row.final_evidence[0], "outage")
        self.assertEqual([fact[2] for fact in row.after_dispositions], ["triage_review", "triaged"])
        self.assertNotEqual(row.after_dispositions[0][3], row.after_dispositions[1][3])
        status, order, failures = grade([collect("fictional-first"), collect("fictional-second"), run])
        self.assertEqual((status, order, failures), (0, "observed pages passed", []))
