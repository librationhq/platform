"""Ordinary writer transactions on real PostgreSQL, before the store fence.

Two writers use real connections and real producers. Cursor hooks only pause
before/after an actual SQL statement; they never substitute a lock or result.
The observer proves blocking with pg_blocking_pids, never an elapsed sleep.
Direct ordinary SQL remains outside this Python prerequisite's guarantee.
"""
import json
import threading
import time
import unittest
import uuid
from datetime import timedelta

import psycopg

from packages.spine.notify.compose import record_approval
from packages.spine.notify.draft import assess_and_draft
from packages.spine.notify.lifecycle import (
    complete_protect, reject_notice, withdraw_from_approved_notice)
from packages.spine.notify.reassess import reassess_notice
from packages.spine.tests import db_util
from packages.spine.tests.test_lifecycle import Lifecycle, NOW, T1
from packages.spine.triage.ratify import dispose_not_campus


class ObservedCursor(psycopg.Cursor):
    def execute(self, query, params=None, **kwargs):
        if self.connection.before_sql:
            self.connection.before_sql(str(query), params)
        answer = super().execute(query, params, **kwargs)
        if self.connection.after_sql:
            self.connection.after_sql(str(query), params)
        return answer


class ObservedConnection(psycopg.Connection):
    before_sql = None
    after_sql = None


class WriterOrder(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        Lifecycle.setUpClass.__func__(cls)
        cls.addClassCleanup(cls.conn.close)
        cls.addClassCleanup(cls.client.close)

    _drafted = Lifecycle._drafted
    _approved = Lifecycle._approved

    def setUp(self):
        self.threads = []
        self.releases = []
        self.connections = []
        self.addCleanup(self._close)

    def _close(self):
        for release in self.releases:
            release.set()
        for thread in self.threads:
            thread.join(15)
        for conn in self.connections:
            if any(t.is_alive() for t in self.threads):
                conn.cancel()
        for thread in self.threads:
            thread.join(5)
        for conn in self.connections:
            conn.close()
        self.assertFalse(any(t.is_alive() for t in self.threads),
                         "an owned writer did not stop")

    def _conn(self, role="postgres"):
        c = ObservedConnection.connect(db_util.DSN, autocommit=True,
                                       cursor_factory=ObservedCursor)
        self.connections.append(c)
        c.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
        c.execute("SET statement_timeout = '12s'")
        if role == "spine_app":
            c.execute("SET ROLE spine_app")
        self.assertEqual(c.execute("SELECT current_user").fetchone()[0], role)
        return c

    def _start(self, fn):
        out = {}

        def run():
            try:
                out["value"] = fn()
            except Exception as exc:
                out["error"] = exc
            finally:
                out["done"] = True

        t = threading.Thread(target=run)
        self.threads.append(t)
        t.start()
        return t, out

    def _pause(self, conn, prefix, when="before_sql"):
        reached, release = threading.Event(), threading.Event()
        self.releases.append(release)

        def hook(query, params):
            if query.startswith(prefix):
                setattr(conn, when, None)
                reached.set()
                if not release.wait(10):
                    raise AssertionError("SQL progress barrier timed out")

        setattr(conn, when, hook)
        return reached, release

    def _wait_or_done(self, waiter, blocker, out):
        deadline = time.monotonic() + 8
        pace = threading.Event()
        while time.monotonic() < deadline:
            if out.get("done"):
                return "finished"
            row = self.conn.execute("SELECT pg_blocking_pids(%s)",
                                    (waiter.info.backend_pid,)).fetchone()
            if blocker.info.backend_pid in row[0]:
                return "blocked_by_first"
            pace.wait(.01)
        self.fail("neither completed nor observed waiting for the first writer")

    def _join(self, *threads):
        for t in threads:
            t.join(15)
            self.assertFalse(t.is_alive(), "writer did not finish in its bound")

    def _readback(self, card):
        with self.conn.cursor() as cur:
            cur.execute("SELECT base, protect FROM spine.cards WHERE "
                        "tenant_id=%s AND card_id=%s", (T1, card))
            state = cur.fetchone()
            cur.execute("SELECT audience_idx,status FROM spine.audiences "
                        "WHERE tenant_id=%s AND card_id=%s ORDER BY audience_idx",
                        (T1, card))
            audiences = cur.fetchall()
            cur.execute("SELECT state,approval_id::text FROM spine.notices "
                        "WHERE tenant_id=%s AND card_id=%s ORDER BY notice_id",
                        (T1, card))
            notices = cur.fetchall()
            cur.execute("SELECT literal,count(*) FROM spine.event_staging "
                        "WHERE tenant_id=%s AND card_id=%s GROUP BY literal "
                        "ORDER BY literal", (T1, card))
            seals = dict(cur.fetchall())
            cur.execute("SELECT count(*) FROM spine.approvals WHERE "
                        "tenant_id=%s AND card_id=%s", (T1, card))
            approvals = cur.fetchone()[0]
            cur.execute("SELECT count(*) FROM spine.impact_snapshots WHERE "
                        "tenant_id=%s AND card_id=%s", (T1, card))
            snapshots = cur.fetchone()[0]
        return dict(state=state, audiences=audiences, notices=notices,
                    seals=seals, approvals=approvals, snapshots=snapshots)

    def _record(self, label, progress, outcomes, card):
        got = self._readback(card)
        print("WRITER_WITNESS " + json.dumps(dict(
            case=label, progress=progress, outcomes={
                k: {"error": type(v["error"]).__name__,
                    "sqlstate": getattr(v["error"], "sqlstate", None),
                    "message": str(v["error"])} if "error" in v else v
                for k, v in outcomes.items()}, durable=got), default=str),
              flush=True)
        return got

    def _empty_card(self, *, completed_candidate=False):
        base, resolve, protect = (("active", "owner_assigned", "guiding")
                                  if completed_candidate else
                                  ("triaged", "none", "none"))
        card = str(self.conn.execute(
            "INSERT INTO spine.cards (tenant_id,base,resolve,protect) "
            "VALUES (%s,%s,%s,%s) RETURNING card_id",
            (T1, base, resolve, protect)).fetchone()[0])
        self.conn.execute(
            "INSERT INTO spine.memberships (tenant_id,member_ref,entity_ref,"
            "relation,valid_from,source,as_of,mirrored_at) VALUES "
            "(%s,%s,'space-d6-res','residence',%s,'sis.housing',%s,%s)",
            (T1, 'writer-' + uuid.uuid4().hex,
             NOW - timedelta(days=30), NOW - timedelta(hours=1), NOW))
        if completed_candidate:
            self.conn.execute("INSERT INTO spine.audiences "
                              "(tenant_id,card_id,audience_idx,status) "
                              "VALUES (%s,%s,1,'served')", (T1, card))
        return card

    @staticmethod
    def _draft(c, card):
        return assess_and_draft(c, tenant_id=T1, card_id=card,
                                entities=["space-d6-res"], owner_ref="ops-lead",
                                now=NOW)

    def _end_card(self, c, card, completion):
        if not completion:
            return dispose_not_campus(c, tenant_id=T1, card_id=card,
                                      actor_ref="ops-lead",
                                      reason="the reported room is off campus")
        with c.transaction(), c.cursor() as cur:
            return complete_protect(cur, tenant_id=T1, card_id=card)

    def _seat_loses(self, completion):
        card = self._empty_card(completed_candidate=completion)
        first, seat = self._conn(), self._conn()
        reached, release = self._pause(first, "UPDATE spine.cards SET base =")
        a, oa = self._start(lambda: self._end_card(first, card, completion))
        self.assertTrue(reached.wait(8), "engine never reached its guarded write")
        b, ob = self._start(lambda: self._draft(seat, card))
        progress = self._wait_or_done(seat, first, ob)
        release.set()
        self._join(a, b)
        got = self._record("seat_loses_completion" if completion else
                           "seat_loses_terminal", progress, {"first": oa,
                           "seat": ob}, card)
        self.assertNotIn("error", oa)
        self.assertIsInstance(ob.get("error"), ValueError)
        self.assertEqual(progress, "blocked_by_first")
        self.assertEqual(got["audiences"], [(1, "served")] if completion else [])
        self.assertEqual(got["notices"], [])
        self.assertEqual(got["approvals"], 0)
        self.assertEqual(got["snapshots"], 1,
                         "the independently committed assessment is retained")
        self.assertEqual(got["seals"].get("notice.drafted", 0), 0)

    def test_a_terminal_wins_before_initial_seating(self):
        self._seat_loses(False)

    def test_completed_protect_wins_before_initial_seating(self):
        self._seat_loses(True)

    def _notice_race(self, waiting_act, role="postgres"):
        draft, card, _ = self._drafted("res", routed=True)
        if waiting_act == "reassess":
            record_approval(self.conn, tenant_id=T1, notice_id=draft,
                            approver_ref="dean-rivera", reason="the hall is dark")
        first, second = self._conn(role), self._conn(role)
        ready, go = threading.Event(), threading.Event()
        self.releases.append(go)

        def approve(c):
            return record_approval(c, tenant_id=T1, notice_id=draft,
                                   approver_ref="dean-rivera",
                                   reason="the hall is dark")

        def reject(c):
            return reject_notice(c, tenant_id=T1, notice_id=draft,
                                 actor_ref="ops-lead", reason="the draft is wrong")

        def withdraw(c):
            return withdraw_from_approved_notice(
                c, tenant_id=T1, notice_id=draft, actor_ref="ops-lead",
                reason="the signed draft must not fly")

        def parent_first():
            # The existing completion engine documents retaining its card
            # lock on a refused evaluation inside the caller's transaction.
            # Evaluate, then perform the named notice act in that same short
            # transaction: no invented state, event or mocked lock.
            with first.transaction(), first.cursor() as cur:
                self.assertFalse(complete_protect(cur, tenant_id=T1,
                                                  card_id=card))
                ready.set()
                self.assertTrue(go.wait(10))
                return (approve(first) if waiting_act == "end" else
                        withdraw(first) if waiting_act == "reassess" else
                        reject(first))

        calls = {"approve": lambda: approve(second),
                 "end": lambda: reject(second),
                 "reassess": lambda: reassess_notice(
                     second, tenant_id=T1, card_id=card, notice_id=draft,
                     entities=["space-d6-res"], now=NOW,
                     criteria_version="criteria/writer-order")}
        a, oa = self._start(parent_first)
        self.assertTrue(ready.wait(8))
        b, ob = self._start(calls[waiting_act])
        progress = self._wait_or_done(second, first, ob)
        go.set()
        self._join(a, b)
        got = self._record("parent_then_" + waiting_act + "_" + role,
                           progress, {"first": oa, "second": ob}, card)
        self.assertEqual(progress, "blocked_by_first")
        self.assertNotIn("error", oa)
        self.assertIsInstance(ob.get("error"), ValueError)
        self.assertEqual(got["audiences"], [(0, "unserved")])
        self.assertEqual(got["state"][1], "guiding")
        if waiting_act == "approve":
            self.assertEqual(got["approvals"], 0)
            self.assertEqual(got["seals"].get("notice.approved", 0), 0)
            self.assertEqual(got["notices"], [("rejected", None)])
        elif waiting_act == "end":
            self.assertEqual(got["approvals"], 1)
            self.assertEqual(got["seals"].get("notice.rejected", 0), 0)
            self.assertEqual(got["notices"][0][0], "approved")
        else:
            self.assertEqual(got["approvals"], 1)
            self.assertEqual(got["notices"], [("withdrawn", None)])
            self.assertEqual(got["seals"].get("impact.reassessed", 0), 0)
            self.assertEqual(got["snapshots"], 2)

    def test_parent_then_approval_has_no_lock_cycle_or_orphan(self):
        self._notice_race("approve")

    def test_parent_then_ending_has_no_lock_cycle_or_orphan(self):
        self._notice_race("end")

    def test_parent_then_reassessment_has_no_lock_cycle_or_orphan(self):
        self._notice_race("reassess")

    def test_the_same_notice_acts_under_the_ordinary_app_role(self):
        for act in ("approve", "end", "reassess"):
            with self.subTest(act=act):
                self._notice_race(act, role="spine_app")


if __name__ == "__main__":
    unittest.main()
