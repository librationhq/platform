"""Observe a real Close blocked by the per-card appeal fence."""

from concurrent.futures import ThreadPoolExecutor

from packages.spine.tests import test_follow_up_close_time as close


class CloseWaitingOnCardFence(close._OpenRead):
    def test_card_fence_wait_also_precedes_close_and_its_records(self):
        self.roster(close.DESK, close.DESK)
        card, notice, (member,) = self.two_people(("x",))
        self.end_and_sweep(self.gate)
        task = self.owed(notice, close.DESK)[member]["task_id"]
        holder, reader = self.client(close.DESK), self.client(close.READER)
        blocker = self.gate.info.backend_pid
        mark = self._mark()
        with ThreadPoolExecutor(max_workers=1) as pool:
            with self.gate.transaction():
                # The only blocking lock here is the one held by appeal._fence_cards.
                self.gate.execute("""
                    SELECT pg_advisory_xact_lock(hashtextextended(
                        'appeal.card_fence:' || (%s::uuid)::text || ':' ||
                        (%s::uuid)::text, 0))
                """, (close.T, card))
                job = pool.submit(close._post, holder, task, close.PHONE)
                # Check the direct blocker regardless of which SQL takes the lock.
                waiting = self._wait(job, blocker, "")
                opened = self._facts(reader, card, notice, [task])[task]
                self.assertEqual(opened["evidence"], "open")
                self.assertIsNone(opened["resolved_at"])
                sample = self._now()
                self.assertLess(waiting[2], sample)
                self.assertEqual(self._wait(job, blocker, ""), waiting)
            response = job.result(timeout=25)
        self.assertEqual(response.status_code, 200)
        after = self._facts(reader, card, notice, [task])[task]
        self.assertEqual(after["evidence"], "human_claim")
        self.assertEqual(close.campus._at(after["resolved_at"]),
                         close.campus._at(response.json()["resolved_at"]))
        [(done,)] = self._q("""
            SELECT resolved_at FROM spine.restore_reach_tasks
            WHERE tenant_id = %s AND task_id = %s
        """, (close.T, task))
        self.assertEqual(done, close.campus._at(after["resolved_at"]))
        rows = self._q("""
            SELECT COALESCE(payload->>'scope', literal), created_at
            FROM spine.event_staging WHERE tenant_id = %s AND staging_seq > %s
            ORDER BY created_at, staging_seq
        """, (close.T, mark))
        with self.subTest(check="stored Close"):
            self.assertGreaterEqual(done, sample)
        with self.subTest(check="order used by fold"):
            read = "console.late_disposition"
            self.assertEqual([name for name, _ in rows], [
                read, "restore_reach.resolved", "console.resolve_escalation", read])
            self.assertGreaterEqual(rows[1][1], max(sample, done))
