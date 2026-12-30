"""Close cannot predate a dispatch read while handoff holds the tenant row."""

from concurrent.futures import ThreadPoolExecutor

from packages.spine.tests import test_follow_up_close_time as close


class CloseWaitingOnTenant(close._Wait):
    def test_close_follows_open_dispatch_during_tenant_wait(self):
        self.roster(close.DESK, close.DESK)
        _, notice, (member,) = self.two_people(("x",))
        self.end_and_sweep(self.gate)
        task = self.owed(notice, close.DESK)[member]["task_id"]
        holder = self.client(close.DESK)
        self.assertIn(task, self.lane(close.READER))
        blocker = self.gate.info.backend_pid
        mark = self._mark()
        with ThreadPoolExecutor(max_workers=1) as pool:
            with self.gate.transaction():
                # The same row and lock mode as triage.handoff.ratify_artifact.
                locked = self.gate.execute(
                    "SELECT tenant_id FROM spine.tenants WHERE tenant_id=%s FOR UPDATE",
                    (close.T,)).fetchone()
                self.assertEqual(str(locked[0]), close.T)
                job = pool.submit(close._post, holder, task, close.PHONE)
                # The gate holds only the tenant lock. Permit an earlier lock
                # statement in the fix while requiring the same direct blocker.
                waiting = self._wait(job, blocker, "")
                self.assertIn(task, self.lane(close.READER))
                sample = self._now()
                self.assertLess(waiting[2], sample)
                self.assertEqual(self._wait(job, blocker, ""), waiting)
            response = job.result(timeout=25)
        self.assertEqual(response.status_code, 200)
        self.assertNotIn(task, self.lane(close.READER))
        [(done,)] = self._q("""
            SELECT resolved_at FROM spine.restore_reach_tasks
            WHERE tenant_id = %s AND task_id = %s
        """, (close.T, task))
        self.assertEqual(close.campus._at(response.json()["resolved_at"]), done)
        rows = self._q("""
            SELECT COALESCE(payload->>'scope', literal), created_at
            FROM spine.event_staging WHERE tenant_id = %s AND staging_seq > %s
            ORDER BY staging_seq
        """, (close.T, mark))
        self.assertEqual([name for name, _ in rows],
                         ["restore_reach.resolved", "console.resolve_escalation"])
        with self.subTest(record="stored Close"):
            self.assertGreaterEqual(done, sample)
        for label, stamp in rows:
            with self.subTest(record=label):
                self.assertGreaterEqual(stamp, sample)
        self.assertLessEqual(done, rows[0][1])
        self.assertLessEqual(rows[0][1], rows[1][1])
