"""A later pending read can close an incomplete source bracket without dating an assigned event."""

import unittest
from contextlib import contextmanager
from dataclasses import replace
from threading import Event
from unittest.mock import patch

from packages.spine.tests import test_ac5_collector as routes
from packages.spine.tests.test_ac5_priority_during_polling import grade
from tools import ac5_collector as collector
from tools import ac5_qualification as grader


class PendingOnNextPoll(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.controls = list(routes.shared_baseline_runs())
        cls.omitted_full_run = cls._collect_public_campaign(omit_after=True, displayed=3)

    @classmethod
    def _collect_public_campaign(cls, *, omit_after, displayed=3, roster=None):
        site = routes.CollectorRoutes()
        site.completed_window = 10
        target = "AC-5 http_failure-001."
        allow_pass = Event()
        pages = []
        original = collector._sample_page

        def drive(receipt, call, health):
            if site.rows[receipt.card_id]["content_text"].endswith(target):
                if not allow_pass.wait(5):
                    raise AssertionError("timed out waiting for two pending polls")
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
                return collector.collect_run(site.client, "fictional-two-polls", drive,
                                             roster=roster, evidence_window=source, poll_seconds=.001)
        finally:
            site.doCleanups()

    def _assert_two_poll_shape(self, run, *, omit_after, displayed=3):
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
        return row

    def _replace_target_first_poll(self, transform):
        updated = []
        for item in self.omitted_full_run.observations:
            if item.fixture_key == "http_failure-001":
                first, *rest = item.polling_pages
                item = replace(item, polling_pages=(transform(item, first), *rest))
            updated.append(item)
        return replace(self.omitted_full_run, observations=tuple(updated))

    def test_still_pending_next_poll_excludes_an_earlier_permanent_refusal(self):
        # Full 260-case omit_after=True run through the CLI grader
        self._assert_two_poll_shape(self.omitted_full_run, omit_after=True)
        self.assertEqual(grade([*self.controls, self.omitted_full_run]), (0, "observed pages passed", []))

        # Real collector run for omit_after=False + full 260-case CLI grade
        all_fixtures = grader.fixtures()
        target_fixture = next(f for f in all_fixtures if f.key == "http_failure-001")
        small_complete = self._collect_public_campaign(omit_after=False, roster=(*all_fixtures[:3], target_fixture))
        self._assert_two_poll_shape(small_complete, omit_after=False)
        self.assertEqual(
            grader.check_priority(small_complete, {r.intake_id: r.priority for r in small_complete.observations}),
            [],
        )
        pending = ("pending", None)
        full_complete = self._replace_target_first_poll(
            lambda _row, first: replace(first, evidence=(pending, pending))
        )
        self.assertEqual(grade([*self.controls, full_complete]), (0, "observed pages passed", []))

    def test_still_pending_next_poll_rules_out_a_displayed_refusal_rank(self):
        all_fixtures = grader.fixtures()
        target_fixture = next(f for f in all_fixtures if f.key == "http_failure-001")
        small_bad = self._collect_public_campaign(
            omit_after=True, displayed=1, roster=(*all_fixtures[:3], target_fixture),
        )
        self._assert_two_poll_shape(small_bad, omit_after=True, displayed=1)
        small_problems = grader.check_priority(
            small_bad, {r.intake_id: r.priority for r in small_bad.observations},
        )
        self.assertTrue(any("expected effective rank 3" in issue for issue in small_problems), small_problems)

        def show_refusal_rank(row, first):
            page = tuple(sorted(
                ((rid, 1 if rid == row.intake_id else rk) for rid, rk in first.page),
                key=lambda pair: (pair[1], pair[0]),
            ))
            return replace(first, page=page)

        full_bad = self._replace_target_first_poll(show_refusal_rank)
        status, order, problems = grade([*self.controls, full_bad])
        self.assertEqual((status, order), (1, "failed"), problems)
        self.assertTrue(any("expected effective rank 3" in issue for issue in problems), problems)
