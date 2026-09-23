"""One additional PostgreSQL regression; baseline expected to expose the gap.

The runner selects only the named method, not inherited ordinary methods.
No production/source cure accompanies this test.
"""
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
import queue
import time

from packages.spine.tests.test_member_report_binding import MemberReportBinding


class MemberReportLockWait(MemberReportBinding):
    def setUp(self):
        self.request_pids = queue.Queue()
        super().setUp()

    @contextmanager
    def connection(self):
        with super().connection() as conn:
            self.request_pids.put(conn.execute("SELECT pg_backend_pid()").fetchone()[0])
            yield conn

    def test_revoked_session_cannot_accept_after_request_lock_wait(self):
        identity = self.login()
        scope = self.scope(identity)
        key = f"r3-intake:{self.tenant}:member_web:{self.body['request_id']}"
        with self.admin() as blocker, self.admin() as observer:
            blocker.execute("BEGIN")
            blocker_pid = blocker.execute("SELECT pg_backend_pid()").fetchone()[0]
            blocker.execute("SELECT pg_advisory_xact_lock(hashtextextended(%s,0))", (key,))
            with ThreadPoolExecutor(max_workers=1) as pool:
                pending = pool.submit(self.submit, scope)
                try:
                    request_pid = self.request_pids.get(timeout=3)
                    deadline = time.monotonic() + 3
                    waiting = False
                    while time.monotonic() < deadline:
                        row = observer.execute(
                            "SELECT wait_event_type='Lock' AND wait_event='advisory' "
                            "AND %s=ANY(pg_blocking_pids(pid)) FROM pg_stat_activity WHERE pid=%s",
                            (blocker_pid, request_pid)).fetchone()
                        waiting = bool(row and row[0])
                        if waiting or pending.done():
                            break
                        time.sleep(0.02)
                    self.assertTrue(waiting, "The actual report backend never waited on the held request lock.")
                    self.assertFalse(pending.done())
                    self.assertEqual(self.receipt_count(), 0)
                    revoked = observer.execute(
                        "UPDATE spine.member_sessions SET revoked_at=clock_timestamp() "
                        "WHERE tenant_id=%s AND session_id=%s RETURNING revoked_at",
                        (self.tenant, identity['session_id'])).fetchone()
                    self.assertIsNotNone(revoked[0])
                    # Autocommit makes revocation durable before releasing the lock.
                finally:
                    blocker.execute("ROLLBACK")
                response = pending.result(timeout=8)
        self.assertEqual((response.status_code, self.receipt_count()), (401, 0), response.text)
