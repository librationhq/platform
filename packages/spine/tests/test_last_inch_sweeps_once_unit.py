"""The last-inch sweep's two joint reads, with no database: which statements
are asked, and what one failing statement may cost. The real statements are
witnessed in `test_last_inch_sweeps_once_pg`. Fictional people only."""
import sys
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
    of the read before the loop, or the error it raises. `cancels`: the joint
    read of the needs is cancelled. `joint`, `alone`: the error the joint read
    of the needs, or each read of one notice, raises."""
    autocommit = True

    def __init__(self, need, tasks=(), dies=False, cancels=False, joint=None,
                 alone=None):
        self.need, self.tasks, self.dies = need, tasks, dies
        self.joint = psycopg.errors.QueryCanceled(SECRET) if cancels else joint
        self.alone, self.savepoints = alone, 0
        self.closed, self.asked, self.rows = False, [], []
        self.info = SimpleNamespace(transaction_status=TransactionStatus.IDLE)

    def cursor(self):
        return self

    def __enter__(self):
        return self

    def __exit__(self, *_exc):
        return False

    def transaction(self):
        self.savepoints += 1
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
                self.asked.append(f"need of {len(params['n'])} at once")
                if self.joint:
                    raise self.joint
                self.rows = [(n, *r) for n in params["n"]
                             for r in self._need(n)]
            else:
                self.asked.append("need of one")
                if self.alone:
                    raise self.alone
                self.rows = self._need(params["n"])
        elif "bool_or(resolved_at IS NOT NULL)" in sql:
            self.asked.append("tasks of all")
            if isinstance(self.tasks, Exception):
                raise self.tasks
            self.rows = list(self.tasks)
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
        with self.assertLogs(LOGGER) as logs:
            out = _sweep(conn, errors)
        self.assertEqual(
            [(r["notice_id"], r["high_need"], r["opened"], bool(r["refused"]))
             for r in out],
            [(BAD, None, False, True), (GOOD, True, True, False),
             (OLD, False, True, False)])
        self.assertEqual(errors, [{"notice_id": BAD,
                                   "code": "high_need_unreadable"}])
        [line] = logs.output            # as when each is read by itself
        self.assertIn(f"need unreadable on notice {BAD}", line)
        self.assertNotIn(SECRET, line)
        self.assertNotIn("member-", line)
        # found by halves; the clean two are never asked by themselves
        self.assertEqual(conn.asked[:4], [
            "need of 3 at once", "need of 1 at once", "need of 2 at once",
            "need of one"])

    def test_a_missing_flag_and_an_unsigned_person_are_still_refused(self):
        """The joint read carries both facts home: neither person may come
        back as ordinary, and the clean notice beside them is served."""
        conn = _Conn({BAD: [("member-1", False, False)], GOOD: [],
                      OLD: [("member-3", True, True)]})
        with self.assertLogs(LOGGER, "ERROR") as logs:
            out = _sweep(conn)
        self.assertEqual(
            [(r["notice_id"], r["high_need"], r["opened"], bool(r["refused"]))
             for r in out],
            [(BAD, None, False, True), (GOOD, None, False, True),
             (OLD, True, True, False)])
        self.assertEqual(len(logs.output), 2)
        self.assertEqual(conn.asked[:2], ["need of 3 at once", "tasks of all"])

    def test_a_campus_of_broken_records_stops_looking_for_them(self):
        """Every record broken: the search ends after a fixed number of failed
        statements, and each notice is still asked and refused by itself."""
        ids = [f"00000000-0000-4000-8000-{i:012x}" for i in range(200)]
        conn, errors = _Conn(dict.fromkeys(ids)), []
        with self.assertLogs(LOGGER, "ERROR") as logs:
            out = _sweep(conn, errors)
        self.assertEqual([r["notice_id"] for r in out if r["refused"]], ids)
        self.assertEqual([e["notice_id"] for e in errors], ids)
        self.assertEqual(len(logs.output), 200)
        self.assertEqual(sum(a.endswith("at once") for a in conn.asked), 24)
        self.assertEqual(conn.asked.count("need of one"), 200)

    def test_a_cancelled_joint_read_is_not_searched_for_a_broken_record(self):
        conn = _Conn({GOOD: [("member-2", True, True)],
                      OLD: [("member-3", False, True)]}, cancels=True)
        errors = []
        with self.assertLogs(LOGGER, "WARNING") as logs:
            out = _sweep(conn, errors)
        self.assertEqual([(r["member_ref"], r["high_need"], r["opened"])
                          for r in out],
                         [("member-2", True, True), ("member-3", False, True)])
        self.assertEqual(errors, [])
        [line] = logs.output
        self.assertIn("2 notice(s) at once (error_type=QueryCanceled)", line)
        self.assertNotIn(SECRET, line)
        self.assertEqual(conn.asked[:3], ["need of 2 at once", "need of one",
                                          "need of one"])

    def test_when_the_tasks_cannot_be_read_everyone_takes_the_lock(self):
        """The read before the loop only saves locks: without it nobody is
        left out, and the read under the lock decides, as it always has."""
        for error in (psycopg.errors.QueryCanceled(SECRET), MemoryError(SECRET)):
            with self.subTest(error=type(error).__name__):
                conn = _Conn({GOOD: [("member-2", True, True)],
                              OLD: [("member-3", False, True)]}, tasks=error)
                with self.assertLogs(LOGGER, "WARNING") as logs:
                    out = _sweep(conn)
                self.assertEqual([(r["member_ref"], r["opened"]) for r in out],
                                 [("member-2", True), ("member-3", True)])
                self.assertEqual(conn.asked[1:], [
                    "tasks of all", "lock " + GOOD, "open member-2",
                    "lock " + OLD, "open member-3"])
                [line] = logs.output
                self.assertIn(f"error_type={type(error).__name__}", line)
                self.assertNotIn(SECRET, line)

    def test_only_a_person_without_a_task_takes_the_lock(self):
        conn = _Conn({BAD: [("member-1", False, True)],
                      GOOD: [("member-2", True, True)],
                      OLD: [("member-3", False, True)]},
                     tasks=[(BAD, "member-1", True), (GOOD, "member-2", False)])
        out = _sweep(conn)
        self.assertEqual([(r["member_ref"], r["opened"], r["task_id"])
                          for r in out],
                         [("member-2", False, None), ("member-3", True, TASK)])
        self.assertEqual(conn.asked, ["need of 3 at once", "tasks of all",
                                      "lock " + OLD, "open member-3"])

    def test_a_lost_connection_is_not_a_broken_record(self):
        conn, errors = _Conn({GOOD: [("member-2", True, True)]}, dies=True), []
        with self.assertNoLogs(LOGGER, "WARNING"):
            with self.assertRaises(psycopg.OperationalError):
                _sweep(conn, errors)
        self.assertEqual((errors, conn.asked), ([], ["need of 1 at once"]))

    def test_a_broken_world_is_not_a_broken_record(self):
        """Neither read may turn it into a refusal of people: it leaves the
        sweep, and the worker connects again."""
        need = {GOOD: [("member-2", True, True)],
                OLD: [("member-3", False, True)]}
        for error in (psycopg.InterfaceError(SECRET), OSError(SECRET)):
            for road in ({"joint": error}, {"cancels": True, "alone": error}):
                with self.subTest(error=type(error).__name__, road=[*road]):
                    conn, errors = _Conn(need, **road), []
                    with self.assertNoLogs(LOGGER, "ERROR"):
                        with self.assertRaises(type(error)):
                            _sweep(conn, errors)
                    self.assertEqual(errors, [])
                    self.assertNotIn("tasks of all", conn.asked)
        conn = _Conn(need, joint=MemoryError())
        conn.closed = True      # as before: a closed connection always leaves
        with self.assertRaises(MemoryError):
            _sweep(conn)

    def test_a_list_too_large_for_memory_asks_each_notice_by_itself(self):
        """The names of the missed are put together before the joint read is
        asked. A MemoryError there is judged like one in the read itself."""
        conn = _Conn({GOOD: [("member-2", True, True)],
                      OLD: [("member-3", False, True)]})

        def too_large(names):
            if sys._getframe(1).f_code is rr._needs_at_once.__code__:
                raise MemoryError(SECRET)
            return sorted(names)
        with mock.patch.object(rr, "sorted", too_large, create=True), \
                self.assertLogs(LOGGER, "WARNING") as logs:
            out = _sweep(conn)
        self.assertEqual([(r["member_ref"], r["high_need"]) for r in out],
                         [("member-2", True), ("member-3", False)])
        self.assertEqual(conn.asked[:2], ["need of one"] * 2)
        self.assertNotIn(SECRET, "".join(logs.output))

    def test_only_a_notice_left_over_is_read_in_a_savepoint_of_its_own(self):
        need = {GOOD: [("member-2", True, True)],
                OLD: [("member-3", False, True)]}
        spent = []
        for conn, one in ((_Conn(need), None), (_Conn(need, cancels=True), None),
                          (_Conn(need), GOOD)):
            with self.assertNoLogs(LOGGER, "ERROR"):
                rr.derive_unreached(conn, tenant_id=TENANT, notice_id=one)
            spent.append(conn.savepoints)
        self.assertEqual(spent, [1, 1 + 2, 0])

    def test_a_call_that_names_a_notice_asks_that_notice(self):
        conn = _Conn({GOOD: [("member-2", True, True)]})
        _sweep(conn, notice_id=GOOD)
        self.assertEqual(conn.asked, ["need of one", "lock " + GOOD,
                                      "open member-2"])


if __name__ == "__main__":
    unittest.main()
