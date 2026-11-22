"""A later pending read can close an incomplete source bracket without dating an assigned event."""

import unittest
from contextlib import contextmanager
from threading import Event
from unittest.mock import patch

from packages.spine.tests import test_ac5_collector as routes
from packages.spine.tests.test_ac5_campaign_observations import collect
from packages.spine.tests.test_ac5_priority_during_polling import grade
from tools import ac5_collector as collector


class PendingOnNextPoll(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.controls = [collect("fictional-control-a"), collect("fictional-control-b")]

    def public_campaign(self, *, omit_after, displayed=3):
        site = routes.CollectorRoutes()
        target = "AC-5 http_failure-001."
        allow_pass = Event()
        pages = []
        original = collector._sample_page

        def drive(receipt, call, health):
            if site.rows[receipt.card_id]["content_text"].endswith(target):
                self.assertTrue(allow_pass.wait(5))
            return site.drive(receipt, call, health)

        @contextmanager
        def source(receipts):
            receipt = receipts[-1]
            with site.evidence_window(receipts) as actual:
                if pages or not site.rows[receipt.card_id]["content_text"].endswith(target):
                    yield actual
                    return
                reads = 0
                def read():
                    nonlocal reads
                    reads += 1
                    data = actual()
                    if omit_after and reads == 2:
                        data.pop(receipt.report_id)
                    return data
                yield read

        def queue(conn, *, tenant_id):
            page = site.read_queue(conn, tenant_id=tenant_id)
            if not pages and displayed != 3:
                for row in page.rows:
                    if row.content_text.endswith(target) and row.base == "received":
                        row.intake_rank = displayed
                        page.rows.sort(key=lambda r: (r.intake_rank, str(r.card_id)))
                        break
            return page

        def seen(*args):
            result = original(*args)
            if any(row["content_text"].endswith(target) and row["base"] == "received" for row in result[1]):
                pages.append(result[0])
                if len(pages) == 2:
                    allow_pass.set()
            return result

        try:
            site.setUp()
            with patch.object(collector, "_sample_page", side_effect=seen), \
                    patch.object(routes.api, "read_queue", side_effect=queue):
                run = collector.collect_run(site.client, "fictional-two-polls", drive,
                                            evidence_window=source, poll_seconds=.001)
        finally:
            site.doCleanups()
        row = next(r for r in run.observations if r.fixture_key == "http_failure-001")
        first, next_poll = row.polling_pages[:2]
        self.assertLess(first.at_ns, next_poll.at_ns)
        pending = ("pending", None)
        self.assertEqual(first.evidence, (pending, None if omit_after else pending))
        self.assertEqual(next_poll.evidence, (pending, pending))
        for poll, rank in ((first, displayed), (next_poll, 3)):
            self.assertEqual(poll.current, (row.intake_id, row.intake_card_id, "received", False))
            self.assertEqual(dict(poll.page)[row.intake_id], rank)
        self.assertEqual(row.assigned_evidence[0], "outage")
        return grade([*self.controls, run])

    def test_still_pending_next_poll_excludes_an_earlier_permanent_refusal(self):
        self.assertEqual(self.public_campaign(omit_after=False), (0, "observed pages passed", []))
        self.assertEqual(self.public_campaign(omit_after=True), (0, "observed pages passed", []))

    def test_still_pending_next_poll_rules_out_a_displayed_refusal_rank(self):
        status, order, problems = self.public_campaign(omit_after=True, displayed=1)
        self.assertEqual((status, order), (1, "failed"), problems)
        self.assertTrue(any("expected effective rank 3" in issue for issue in problems), problems)
