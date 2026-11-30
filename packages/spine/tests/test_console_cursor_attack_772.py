"""The attack on pull request #772 (issue #770): the power of the console cursor witness.

#772 replaces `test_the_cursor_REACHES_what_truncated_only_named` in `test_console.py`. The old test
walked tenant T1, filled by the module's earlier tests, in pages of two and asserted that the pages
joined up to the whole queue. The new test pages a fresh fictional tenant whose five cards are all
seeded in one transaction. Those cards therefore share one `card_created_at`, and every card of every
other tenant was created earlier. Each finding here runs the new test, unchanged, against a cursor
with one named fault (patched in for that one run only), and asks that the test fail. The old test
failed on both faults, in module order. The new test passes on both, and no other test in
`test_console.py` pages the queue. Issue #770, which the change says it fixes, asks the cursor case to
check "expected IDs, tenant isolation, stable order and the final truncation flag" while it drives
the read "from the beginning through the final cursor".

The control shows that the same harness, with no fault patched in, runs the cursor test once and
passes. So a finding cannot pass because the database is missing, or because the test failed for some
other cause. Every tenant, card and word here is fictional.
"""
import pathlib
import sys
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.console import queue  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import test_console as console_tests  # noqa: E402

CURSOR_TEST = "test_the_cursor_REACHES_what_truncated_only_named"

# The keyset as main writes it, and the same keyset without its middle term. The scalar subquery takes
# the timestamp parameter and drops it, so read_queue's own parameter order is unchanged.
KEYSET = ("(intake_rank, card_created_at, card_id)\n"
          "     > (%s::int, %s::timestamptz, %s::uuid)")
KEYSET_WITHOUT_CREATED_AT = ("(intake_rank, card_id)\n"
                             "     > (%s::int, (SELECT k.u FROM (SELECT %s::timestamptz AS t, "
                             "%s::uuid AS u) AS k))")


def _run_the_cursor_witness(*patches):
    """Run the cursor test of test_console.py alone, with its class fixture, under the patches given."""
    result = unittest.TestResult()
    suite = unittest.TestSuite([console_tests.ConsoleReadPathTest(CURSOR_TEST)])
    with _all(patches):
        suite.run(result)
    return result


class _all:
    def __init__(self, patches):
        self.patches = patches

    def __enter__(self):
        for p in self.patches:
            p.start()

    def __exit__(self, *exc):
        for p in reversed(self.patches):
            p.stop()


def _a_cursor_page_that_reads_every_tenant(real):
    """read_queue with one fault: a page read with a cursor also carries the cards that follow the cursor
    in every other tenant's queue. Each tenant's queue is read through the real read_queue, under the
    reader role and that tenant's context; the fault is only in the merge."""
    def leaky(conn, *, tenant_id, limit=200, after=None):
        page = real(conn, tenant_id=tenant_id, limit=limit, after=after)
        if after is None:
            return page
        with psycopg.connect(db_util.DSN, autocommit=True) as owner:
            tenants = [str(t) for (t,) in owner.execute("SELECT tenant_id FROM spine.tenants")]
        rows, total = [], 0
        for t in tenants:
            each = real(conn, tenant_id=t, limit=limit, after=after)
            rows += each.rows
            total += each.total
        rows.sort(key=lambda r: (r.intake_rank, r.card_created_at, r.card_id))
        return page.model_copy(update={"rows": rows[:limit], "total": total})
    return leaky


class TheCursorWitnessCanFail(unittest.TestCase):

    def _caught(self, result, fault):
        self.assertEqual(result.testsRun, 1)
        self.assertEqual(result.errors, [], f"the cursor test errored under {fault}")
        self.assertEqual(len(result.failures), 1,
                         f"the cursor test passes on a cursor that {fault}")

    def test_control_the_cursor_witness_passes_on_the_real_read_queue(self):
        """The harness itself: no fault patched in, one test run, and it passes."""
        self.assertEqual(queue._SQL.count(KEYSET), 1, "main's keyset text has moved; re-derive the faults")
        result = _run_the_cursor_witness()
        self.assertEqual(result.testsRun, 1)
        self.assertEqual(result.errors + result.failures, [])

    @unittest.expectedFailure
    def test_the_cursor_witness_fails_on_a_keyset_that_drops_card_created_at(self):
        """OPEN (attack on #772): a regression this change lets through. If
        the keyset in `read_queue` (packages/spine/console/queue.py, the
        WHERE of `_SQL`) dropped `card_created_at`, the law's secondary sort
        key, a page would follow the cursor by (intake_rank, card_id) while
        the queue is ordered by (intake_rank, card_created_at, card_id).
        Among cards of one tier, a later card whose id sorts lower would
        never be shown on any page. An earlier card whose id sorts higher
        would be shown twice. The old test failed on this fault in module
        order. The new test passes on it (packages/spine/tests/test_console.py,
        the cursor test's fixture: all five cards share one creation time).
        Nothing else in the module pages the queue. A person would be harmed
        only through a caller that pages the queue, and no production road
        passes `after` today; that is why this finding is OPEN.
        EXPECTED_FAILURE: the cursor test in test_console.py fails on a keyset that drops card_created_at (its fixture holds same-tier cards whose creation order and id order disagree across a page boundary), before any caller passes `after` to read_queue
        EXPECTED_FAILURE_PATH: packages/spine/tests/test_console.py
        EXPECTED_FAILURE_PATH: packages/spine/console/queue.py
        EXPECTED_FAILURE_PATH: packages/spine/api/app.py
        """
        self.assertEqual(queue._SQL.count(KEYSET), 1)
        faulty = queue._SQL.replace(KEYSET, KEYSET_WITHOUT_CREATED_AT)
        result = _run_the_cursor_witness(mock.patch.object(queue, "_SQL", faulty))
        self._caught(result, "drops card_created_at from the keyset")

    def test_the_cursor_witness_fails_on_a_cursor_page_that_carries_another_tenants_cards(self):
        """BLOCKING (attack on #772): what the change claims is not delivered.
        The change says it fixes #770, and #770 asks the cursor case to
        check tenant isolation through the final cursor. If a page read with
        a cursor (`read_queue(..., after=...)`,
        packages/spine/console/queue.py) also carried the cards that follow
        the cursor in other tenants' queues, an operator paging one campus's
        queue would be shown another campus's cards and its members' words.
        The new test passes on that fault, because every other tenant's card
        is older than its fixture's cards and sorts ahead of every cursor
        the test holds (packages/spine/tests/test_console.py, the cursor
        test's fixture). So its tenant check on pages two and three cannot
        fail. The old test failed on this fault in module order: the foreign
        card that `setUpClass` seeds last sorts after T1's cards. The tenant
        belt's other witnesses read only first pages.
        """
        leaky = _a_cursor_page_that_reads_every_tenant(queue.read_queue)
        result = _run_the_cursor_witness(mock.patch.object(console_tests, "read_queue", leaky))
        self._caught(result, "carries other tenants' cards on a cursor page")


if __name__ == "__main__":
    unittest.main()
