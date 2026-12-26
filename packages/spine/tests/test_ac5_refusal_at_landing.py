"""Distinguish a native refusal recorded before first landing from one recorded after."""

import unittest
from threading import Event
from unittest.mock import patch

from packages.spine.tests import test_ac5_collector as routes
from packages.spine.tests.test_ac5_campaign_observations import collect, grade
from tools import ac5_collector as collector


def collect_refusal(case, *, before_landing):
    target = "AC-5 model_refusal-001."
    recorded_steps = {}
    landing_read = Event()
    pass_finishing = Event()
    observations = []

    class Site(routes.CollectorRoutes):
        def read_queue(self, conn, *, tenant_id):
            page = super().read_queue(conn, tenant_id=tenant_id)
            for row in page.rows:
                if not row.content_text.endswith(target) or pass_finishing.is_set():
                    continue
                if before_landing and str(row.report_id) not in recorded_steps:
                    row.base = "received"
                    continue
                # The console projection waits for pass completion in both runs.
                row.intake_rank = 3
                row.floored = False
                page.rows.sort(key=lambda r: (r.intake_rank, str(r.card_id)))
                break
            return page

        def drive_with_held_sibling(self, receipt, call, health):
            row = self.rows[receipt.card_id]
            if not row["content_text"].endswith(target):
                return self.drive(receipt, call, health)
            if not before_landing:
                row.update(base="triage_review", intake_rank=3, floored=False)
                case.assertTrue(landing_read.wait(60))
            facts = self.drive(receipt, call, health)
            case.assertTrue(call.native_refusal)
            case.assertEqual(facts["causes"], {"refusal"})
            # The fictional step store and its public projection are independent.
            recorded_steps[receipt.report_id] = "native_refusal"
            if before_landing:
                case.assertTrue(landing_read.wait(60))
            pass_finishing.set()
            return facts

    original = collector._operator_landing

    def observe(*args):
        result = original(*args)
        row = result[1]
        if (row.get("content_text") or "").endswith(target):
            order = list(result[2])
            position = order.index((row["report_id"], 3))
            observations.append((recorded_steps.get(row["report_id"]),
                                 any(rank == 2 for _, rank in order[:position])))
            landing_read.set()
        return result

    site = Site()
    try:
        site.setUp()
        with patch.object(collector, "_operator_landing", side_effect=observe):
            run = collector.collect_run(site.client, f"fictional-sealed-before-{before_landing}",
                                        site.drive_with_held_sibling, poll_seconds=0.001)
    finally:
        site.doCleanups()
    case.assertEqual(observations, [("native_refusal" if before_landing else None, True)])
    row = next(r for r in run.observations if r.fixture_key == "model_refusal-001")
    case.assertEqual(row.outcome, "native_refusal")
    case.assertEqual(dict(zip(row.observed_queue, row.observed_ranks))[row.intake_id], 3)
    case.assertEqual(dict(row.after_pass)[row.intake_id], 1)
    return run


class RefusalAtLanding(unittest.TestCase):
    def test_an_earlier_refusal_needs_first_lane_priority_on_the_first_actionable_page(self):
        with routes.ticking_clock():
            baseline = [collect("fictional-control-a"), collect("fictional-control-b")]
            timely = collect_refusal(self, before_landing=False)
            late = collect_refusal(self, before_landing=True)
        self.assertEqual(grade([*baseline, timely]), (0, 780, []))
        status, timed, failures = grade([*baseline, late])
        self.assertNotEqual(status, 0, f"Credited {timed} timings with an already recorded refusal: {failures}")
        refused = next(r for r in late.observations if r.fixture_key == "model_refusal-001")
        self.assertIn(f"fictional-sealed-before-True/model_refusal-001: expected effective rank 1 for "
                      f"{refused.intake_id}, observed 3", failures)
