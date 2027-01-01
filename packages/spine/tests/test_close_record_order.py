"""A waiting Close records its outcome and the access to its answer in order."""

from packages.spine.store.fold import fold_staging
from packages.spine.tests import test_follow_up_close_time as close


class _RecordOrder(close._OpenRead):
    def _check_records(self, tags):
        # The fixture sees the same SQL wait across an open GET. It matches
        # each HTTP answer to its task, both staging rows and a later GET.
        _, sample, done = self._read_while_open(tags)
        self.assertGreaterEqual(done, sample)
        self.assertEqual(fold_staging(self.gate, tenant_id=close.T)["quarantined"], 0)

        # Only the resolution has a card. Both records enter the tenant log.
        # Match each payload including the access clock, which is host time.
        rows = self._q("""
            SELECT COALESCE(s.payload->>'scope', s.literal), s.created_at, e.seq
            FROM spine.event_staging s
            JOIN spine.events e ON e.tenant_id = s.tenant_id AND e.literal = s.literal
              AND e.card_id IS NOT DISTINCT FROM s.card_id
              AND e.actor_type = s.payload->'_actor'->>'type'
              AND e.actor_ref = s.payload->'_actor'->>'ref'
              AND e.payload = s.payload - '_actor'
            WHERE s.tenant_id = %s AND s.folded
              AND (s.literal = 'restore_reach.resolved'
                   OR (s.literal = 'access.member_view' AND s.payload->>'scope' IN
                       ('console.late_disposition', 'console.resolve_escalation')))
            ORDER BY s.staging_seq
        """, (close.T,))
        read = ["console.late_disposition"]
        pair = ["restore_reach.resolved", "console.resolve_escalation"]
        self.assertEqual([row[0] for row in rows], read + pair * len(tags) + read)

        # The last POST waits on the task when alone, on the notice otherwise.
        # Compare database clocks only. A later fold time cannot cure a wrong seq.
        opened, after = rows[0][2], rows[-1][2]
        for name, created, seq in rows[-3:-1]:
            with self.subTest(record=name, check="staging"):
                self.assertGreaterEqual(created, done)
            with self.subTest(record=name, check="tenant order"):
                self.assertGreater(seq, opened)
                self.assertLess(seq, after)
        self.assertLess(rows[-3][2], rows[-2][2], "response access precedes resolution")


class TaskWaitRecordOrder(_RecordOrder):
    def test_close_and_response_access_follow_the_task_wait(self):
        self._check_records(("x",))


class NoticeWaitRecordOrder(_RecordOrder):
    def test_close_and_response_access_follow_the_notice_wait(self):
        self._check_records(("a", "b"))
