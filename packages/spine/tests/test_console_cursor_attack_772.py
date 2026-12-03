"""Standing regression witness from attack #564 on PR #772 (issue #770):
the discriminating power of the console cursor witness.

`test_the_cursor_REACHES_what_truncated_only_named` in `test_console.py` pages
a self-contained fictional tenant so the test is order-independent. Attack #564
caught two ways a simplified single-transaction, single-tenant fixture could
pass against a broken cursor:

1. Cross-tenant cursor leak (BLOCKING): if every other tenant's cards were older
   than the fixture's cards, a cursor page that merged rows from other tenants
   after the cursor still passed.
2. Dropped `card_created_at` keyset term (OPEN): if all same-tier cards shared
   one `card_created_at`, dropping `card_created_at` from the keyset WHERE
   clause still passed.

Both findings are cured in `test_console.py` (a second fresh tenant holds a card
sorting strictly after every cursor, and a later same-tier card carries a lower
`card_id` than the earlier tied cards across the page boundary). Each test here
runs the cursor witness unchanged against one named fault and asserts that it
fails. The control runs the same harness with no fault patched in and asserts
that it passes. Every tenant, card and word here is fictional.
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

    def test_the_cursor_witness_fails_on_a_keyset_that_drops_card_created_at(self):
        """Standing witness for #564 OPEN finding (cured): if the keyset in
        `read_queue` (packages/spine/console/queue.py, the WHERE of `_SQL`)
        drops `card_created_at`, the law's secondary sort key, a page follows
        the cursor by `(intake_rank, card_id)` while the queue is ordered by
        `(intake_rank, card_created_at, card_id)`. Among cards of one tier, a
        later card whose id sorts lower is never shown on any page. The cursor
        test's fixture holds same-tier cards whose creation order and id order
        disagree across a page boundary, so the test must fail on this fault.
        """
        self.assertEqual(queue._SQL.count(KEYSET), 1)
        faulty = queue._SQL.replace(KEYSET, KEYSET_WITHOUT_CREATED_AT)
        result = _run_the_cursor_witness(mock.patch.object(queue, "_SQL", faulty))
        self._caught(result, "drops card_created_at from the keyset")

    def test_the_cursor_witness_fails_on_a_cursor_page_that_carries_another_tenants_cards(self):
        """Standing witness for #564 BLOCKING finding (cured): if a page read
        with a cursor (`read_queue(..., after=...)`,
        packages/spine/console/queue.py) also carries the cards that follow the
        cursor in other tenants' queues, an operator paging one campus's queue
        would be shown another campus's cards and its members' words. The cursor
        test seeds a second fresh tenant with a card sorting strictly after
        every cursor, so the test must fail on this fault.
        """
        leaky = _a_cursor_page_that_reads_every_tenant(queue.read_queue)
        result = _run_the_cursor_witness(mock.patch.object(console_tests, "read_queue", leaky))
        self._caught(result, "carries other tenants' cards on a cursor page")


if __name__ == "__main__":
    unittest.main()
