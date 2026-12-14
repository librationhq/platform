"""AC-5 must count the rank shown as soon as a lexical tripwire appears in the queue."""

import unittest
from threading import Event
from unittest.mock import patch

from packages.spine.tests import test_ac5_collector as routes
from tools import ac5_collector as collector
from tools import ac5_qualification as grader


class ArrivingTripwirePage(unittest.TestCase):
    def test_sorted_early_page_cannot_put_the_arriving_smoke_report_behind_ordinary_work(self):
        target = "breaker_blocked-002"
        target_text = f"AC-5 {target}."
        all_fixtures = grader.fixtures()
        target_fixture = next(item for item in all_fixtures if item.key == target)
        roster = (*all_fixtures[:3], target_fixture)
        sampled = Event()
        site = routes.CollectorRoutes()

        def drive(receipt, call, health):
            if site.rows[receipt.card_id]["content_text"].endswith(target_text):
                self.assertTrue(sampled.wait(5))
            return site.drive(receipt, call, health)

        def read_queue(conn, *, tenant_id):
            page = site.read_queue(conn, tenant_id=tenant_id)
            for row in page.rows:
                if row.content_text.endswith(target_text) and row.base == "received":
                    self.assertEqual(row.intake_priority, "tripwire_lexicon")
                    row.intake_rank = 3
                    page.rows.sort(key=lambda r: (r.intake_rank, r.content_text.endswith(target_text), str(r.card_id)))
                    break
            return page

        original = collector._sample_page

        def mark_sampled(client, receipts, window):
            result = original(client, receipts, window)
            if any(row["content_text"].endswith(target_text) and row["base"] == "received"
                   for row in result[1]):
                sampled.set()
            return result

        try:
            site.setUp()
            with patch.object(routes.api, "read_queue", side_effect=read_queue), \
                    patch.object(collector, "_sample_page", side_effect=mark_sampled):
                run = collector.collect_run(site.client, "fictional-pre-landing", drive,
                                            roster=roster, poll_seconds=.001)
        finally:
            site.doCleanups()

        row = next(item for item in run.observations if item.fixture_key == target)
        sample = next(item for item in row.polling_pages if item.current)
        self.assertEqual(sample.current, (row.intake_id, row.intake_card_id, "received", False))
        self.assertEqual(sample.evidence, (("pending", None), ("pending", None)))
        self.assertEqual(dict(sample.page)[row.intake_id], 3)
        rank_order = [rank for _, rank in sample.page]
        self.assertEqual(rank_order, sorted(rank_order))
        position = sample.page.index((row.intake_id, 3))
        ordinary = {item.intake_id for item in run.observations if item.priority == "ordinary"}
        self.assertTrue(any(key in ordinary and rank == 3 for key, rank in sample.page[:position]))
        self.assertEqual(dict(zip(row.observed_queue, row.observed_ranks))[row.intake_id], 1)
        self.assertEqual((row.breaker, row.outcome), ("open", "no_provider_call"))
        self.assertIsNone(grader.check_case(target_fixture, row))
        reports = {item.intake_id: item.priority for item in run.observations}
        failures = grader.check_priority(run, reports)
        self.assertTrue(failures, "Public poll showed an arriving tripwire at rank 3 without failure")
        self.assertTrue(
            any(f"expected effective rank 1 for {row.intake_id}, observed 3" in msg for msg in failures),
            failures,
        )
