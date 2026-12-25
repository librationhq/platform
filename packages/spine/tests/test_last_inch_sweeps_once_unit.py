"""The last-inch sweep's two joint reads, with no database: which statements
are asked, and what one failing statement may cost. The real statements are
witnessed in `test_last_inch_sweeps_once_pg`. Fictional people only."""
import unittest
from contextlib import nullcontext
from types import SimpleNamespace
from unittest import mock

import psycopg
from psycopg.pq import TransactionStatus

from packages.spine.notify import restore_reach as rr

LOGGER = "packages.spine.notify.restore_reach"
TENANT = "00000000-0000-4000-8000-000000000a01"
BAD, GOOD, OLD = (f"00000000-0000-4000-8000-000000000b0{i}" for i in (1, 2, 3))
CARD = "00000000-0000-4000-8000-000000000c01"
TASK = "00000000-0000-4000-8000-000000000d01"
SECRET = "not-a-uuid-and-never-in-a-log"
POLICY = [("channel_timeout_sms", {"minutes": 30}),
          ("channel_timeout_email", {"minutes": 60}),
          ("restore_reach_opens_at_timeout", {"immediate": True}),
          ("high_need_pages_at_timeout", {"immediate": True})]


class _Conn:
    """Answers the sweep's statements. `need`: notice -> its signed rows, or
    None for a notice whose signed reference is malformed. `tasks`: the rows
    of the read before the loop."""
    autocommit = True

    def __init__(self, need, tasks=(), dies=False):
        self.need, self.tasks, self.dies = need, tasks, dies
        self.closed, self.asked, self.rows = False, [], []
        self.info = SimpleNamespace(transaction_status=TransactionStatus.IDLE)

    def cursor(self):
        return self

    def __enter__(self):
        return self

    def __exit__(self, *_exc):
        return False

    def transaction(self):
        return nullcontext()

    def _need(self, notice):
        if self.dies:
            self.closed = True
            raise psycopg.OperationalError("server closed the connection")
        if self.need[notice] is None:
            raise psycopg.errors.InvalidTextRepresentation(SECRET)
        return self.need[notice]

    def execute(self, sql, params=None):
        def kept(kind, rows):
            self.asked.append(kind)
            self.rows = rows
        if "current_tenant()" in sql:
            self.rows = [(TENANT,)]
        elif "spine.send_policy" in sql:
            self.rows = POLICY
        elif "GROUP BY d.notice_id, d.recipient_ref" in sql:
            self.rows = [(n, f"member-{n[-1]}", False, True, True, True, False,
                          None, None, False, False, False)
                         for n in sorted(self.need)]
        elif "n.state = 'dispatch_expired'" in sql:
            self.rows = []
        elif "jsonb_array_elements(s.inclusion_traces)" in sql:
            if isinstance(params["n"], list):
                self.asked.append("need of all")
                self.rows = [(n, *r) for n in params["n"]
                             for r in self._need(n)]
            else:
                self.asked.append("need of one")
                self.rows = self._need(params["n"])
        elif "bool_or(resolved_at IS NOT NULL)" in sql:
            kept("tasks of all", list(self.tasks))
        elif "FOR NO KEY UPDATE" in sql:
            kept("lock " + params[1], [(params[1],)])
        elif "INSERT INTO spine.restore_reach_tasks" in sql:
            kept("open " + params[2], [(TASK,)])
        elif "SELECT notice_id, card_id" in sql:
            self.rows = [(n, CARD) for n in self.need]
        else:
            self.rows = []

    def fetchone(self):
        return self.rows[0] if self.rows else None

    def fetchall(self):
        return list(self.rows)


def _sweep(conn, errors=None, **kw):
    with mock.patch.object(rr.owed, "hold_unheld"), \
            mock.patch.object(rr.owed, "hold", return_value=None):
        return rr.open_restore_reach_tasks(
            conn, tenant_id=TENANT, errors=errors, **kw)


class OneReadForEveryNotice(unittest.TestCase):
    def test_one_malformed_reference_refuses_its_own_notice_only(self):
        conn = _Conn({BAD: None, GOOD: [("member-2", True, True)],
                      OLD: [("member-3", False, True)]})
        errors = []
        with self.assertLogs(LOGGER, "WARNING") as logs:
            out = _sweep(conn, errors)
        self.assertEqual(
            [(r["notice_id"], r["high_need"], r["opened"], bool(r["refused"]))
             for r in out],
            [(BAD, None, False, True), (GOOD, True, True, False),
             (OLD, False, True, False)])
        self.assertEqual(errors, [{"notice_id": BAD,
                                   "code": "high_need_unreadable"}])
        self.assertEqual([r.levelname for r in logs.records],
                         ["WARNING", "ERROR"])
        self.assertIn(BAD, logs.output[1])
        self.assertNotIn(SECRET, "".join(logs.output))
        self.assertNotIn("member-", "".join(logs.output))
        self.assertEqual(conn.asked[:4], ["need of all"] + ["need of one"] * 3)

    def test_only_a_person_without_a_task_takes_the_lock(self):
        conn = _Conn({BAD: [("member-1", False, True)],
                      GOOD: [("member-2", True, True)],
                      OLD: [("member-3", False, True)]},
                     tasks=[(BAD, "member-1", True), (GOOD, "member-2", False)])
        out = _sweep(conn)
        self.assertEqual([(r["member_ref"], r["opened"], r["task_id"])
                          for r in out],
                         [("member-2", False, None), ("member-3", True, TASK)])
        self.assertEqual(conn.asked, ["need of all", "tasks of all",
                                      "lock " + OLD, "open member-3"])

    def test_a_lost_connection_is_not_a_broken_record(self):
        conn, errors = _Conn({GOOD: [("member-2", True, True)]}, dies=True), []
        with self.assertNoLogs(LOGGER, "WARNING"):
            with self.assertRaises(psycopg.OperationalError):
                _sweep(conn, errors)
        self.assertEqual((errors, conn.asked), ([], ["need of all"]))

    def test_a_call_that_names_a_notice_asks_that_notice(self):
        conn = _Conn({GOOD: [("member-2", True, True)]})
        _sweep(conn, notice_id=GOOD)
        self.assertEqual(conn.asked, ["need of one", "lock " + GOOD,
                                      "open member-2"])


if __name__ == "__main__":
    unittest.main()
