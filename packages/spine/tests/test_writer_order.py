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
from packages.spine.tests import test_lifecycle as lifecycle_fixture
from packages.spine.tests._approver_seed import seed_approver

NOW, T1 = lifecycle_fixture.NOW, lifecycle_fixture.T1
from packages.spine.triage.ratify import dispose_not_campus


#: Seconds, and only against a hang, the outer above the inner: what one side
#: may take to be seen, what the other may be held for, what one statement may run.
SEEN_BOUND, HELD_BOUND, SQL_BOUND = 60, 120, 180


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
        db_util.start_db()
        lifecycle_fixture.initialize_lifecycle(cls)
        seed_approver(cls.conn, T1, "ops-lead")
        cls.addClassCleanup(cls.conn.close)
        cls.addClassCleanup(cls.client.close)

    _drafted = lifecycle_fixture.Lifecycle._drafted
    _approved = lifecycle_fixture.Lifecycle._approved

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
        c.execute(f"SET statement_timeout = '{SQL_BOUND}s'")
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
                if not release.wait(HELD_BOUND):
                    raise AssertionError("SQL progress barrier timed out")

        setattr(conn, when, hook)
        return reached, release

    def _wait_or_done(self, waiter, blocker, out):
        deadline = time.monotonic() + SEEN_BOUND
        pace = threading.Event()
        while True:
            late = time.monotonic() >= deadline     # read before the last look
            if out.get("done"):
                return "finished"
            row = self.conn.execute("SELECT pg_blocking_pids(%s)",
                                    (waiter.info.backend_pid,)).fetchone()
            if blocker.info.backend_pid in row[0]:
                return "blocked_by_first"
            if late:
                break
            pace.wait(.01)
        self.fail("neither completed nor observed waiting for the first writer")

    def _join(self, *threads):
        for t in threads:
            t.join(HELD_BOUND)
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
        self.assertTrue(reached.wait(SEEN_BOUND), "engine never reached its guarded write")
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
                self.assertTrue(go.wait(HELD_BOUND))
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
        self.assertTrue(ready.wait(SEEN_BOUND))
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


    def test_initial_seating_wins_before_terminal_or_completion(self):
        from packages.spine.route.apply import ActionRefused
        for completion in (False, True):
            with self.subTest(completion=completion):
                card = self._empty_card(completed_candidate=completion)
                seat, ending = self._conn(), self._conn()
                reached, release = self._pause(
                    seat, "INSERT INTO spine.audiences", when="after_sql")
                a, oa = self._start(lambda: self._draft(seat, card))
                self.assertTrue(reached.wait(SEEN_BOUND))
                b, ob = self._start(lambda: self._end_card(ending, card, completion))
                progress = self._wait_or_done(ending, seat, ob)
                release.set()
                self._join(a, b)
                got = self._record("seat_first_" + str(completion), progress,
                                   {"seat": oa, "ending": ob}, card)
                self.assertEqual(progress, "blocked_by_first")
                self.assertNotIn("error", oa)
                if completion:
                    self.assertNotIn("error", ob)
                    self.assertFalse(ob["value"])
                    self.assertEqual(got["state"], ("active", "guiding"))
                else:
                    self.assertIsInstance(ob.get("error"), ActionRefused)
                    self.assertEqual(got["state"][0], "triaged")
                self.assertIn((0, "unserved"), got["audiences"])
                self.assertEqual(len(got["notices"]), 1)
                self.assertEqual(got["seals"].get("notice.drafted"), 1)

    def test_notice_writers_acquire_first_and_parent_evaluation_waits(self):
        for act in ("approve", "end", "reassess"):
            with self.subTest(act=act):
                notice, card, _ = self._drafted("res", routed=True)
                if act == "reassess":
                    record_approval(self.conn, tenant_id=T1, notice_id=notice,
                                    approver_ref="ops-lead", reason="the hall is dark")
                writer, evaluator = self._conn(), self._conn()
                reached, release = self._pause(
                    writer, "SELECT base, protect FROM spine.cards", when="after_sql")

                def write():
                    if act == "approve":
                        return record_approval(writer, tenant_id=T1, notice_id=notice,
                                               approver_ref="ops-lead", reason="the hall is dark")
                    if act == "end":
                        return reject_notice(writer, tenant_id=T1, notice_id=notice,
                                             actor_ref="ops-lead", reason="wrong draft")
                    return reassess_notice(writer, tenant_id=T1, card_id=card,
                                           notice_id=notice, entities=["space-d6-res"],
                                           now=NOW, criteria_version="criteria/reverse-order")

                def evaluate():
                    with evaluator.transaction(), evaluator.cursor() as cur:
                        return complete_protect(cur, tenant_id=T1, card_id=card)

                a, oa = self._start(write)
                self.assertTrue(reached.wait(SEEN_BOUND))
                b, ob = self._start(evaluate)
                progress = self._wait_or_done(evaluator, writer, ob)
                release.set()
                self._join(a, b)
                got = self._record("writer_first_" + act, progress,
                                   {"writer": oa, "evaluation": ob}, card)
                self.assertEqual(progress, "blocked_by_first")
                self.assertNotIn("error", oa)
                self.assertNotIn("error", ob)
                self.assertFalse(ob["value"])
                self.assertEqual(got["state"], ("active", "guiding"))
                self.assertEqual(got["audiences"], [(0, "unserved")])
                self.assertEqual(got["notices"][0][0], {
                    "approve": "approved", "end": "rejected",
                    "reassess": "pending_approval"}[act])
                self.assertEqual(got["approvals"], 0 if act == "end" else 1)
                self.assertEqual(got["seals"].get("impact.reassessed", 0),
                                 int(act == "reassess"))

    def test_changed_parent_after_locator_refuses_without_a_new_seal(self):
        for act in ("approve", "end", "reassess"):
            with self.subTest(act=act):
                notice, old_card, _ = self._drafted("res", routed=True)
                _, new_card, _ = self._drafted("res", routed=True)
                if act == "reassess":
                    record_approval(self.conn, tenant_id=T1, notice_id=notice,
                                    approver_ref="ops-lead", reason="the hall is dark")
                writer = self._conn()
                reached, release = self._pause(
                    writer, "SELECT card_id, audience_idx, harm_correction FROM spine.notices",
                    when="after_sql")
                old_before, new_before = self._readback(old_card), self._readback(new_card)

                def write():
                    if act == "approve":
                        return record_approval(writer, tenant_id=T1, notice_id=notice,
                                               approver_ref="ops-lead", reason="the hall is dark")
                    if act == "reassess":
                        return reassess_notice(writer, tenant_id=T1, card_id=old_card,
                                               notice_id=notice, entities=["space-d6-res"],
                                               now=NOW, criteria_version="criteria/moved-parent")
                    return reject_notice(writer, tenant_id=T1, notice_id=notice,
                                         actor_ref="ops-lead", reason="wrong draft")

                a, oa = self._start(write)
                self.assertTrue(reached.wait(SEEN_BOUND))
                # Reassessment has now committed its independent assessment.
                old_before, new_before = self._readback(old_card), self._readback(new_card)
                # Ordinary existing privilege/constraints, no disabled trigger:
                # a draft can be reparented while an unlocked locator is stale.
                self.conn.execute("UPDATE spine.notices SET card_id=%s WHERE "
                                  "tenant_id=%s AND notice_id=%s", (new_card, T1, notice))
                release.set()
                self._join(a)
                self._record("changed_parent_" + act, "locator_read_then_moved",
                             {"writer": oa}, old_card)
                self._record("changed_parent_destination_" + act, "same_act",
                             {"writer": oa}, new_card)
                self.assertIsInstance(oa.get("error"), ValueError)
                self.assertIn("changed identity", str(oa["error"]))
                for card, before in ((old_card, old_before), (new_card, new_before)):
                    after = self._readback(card)
                    self.assertEqual(after["approvals"], before["approvals"])
                    self.assertEqual(after["seals"], before["seals"])
                    self.assertEqual(after["audiences"], before["audiences"])
                self.assertEqual(self.conn.execute("SELECT state FROM spine.notices "
                                                  "WHERE notice_id=%s", (notice,)).fetchone()[0],
                                 "approved" if act == "reassess" else "draft")

    def test_seat_and_protect_move_roll_back_as_one_act(self):
        card = self._empty_card()
        self.conn.execute("UPDATE spine.cards SET base='active', resolve='owner_assigned', "
                          "protect='impact_assessing' WHERE card_id=%s", (card,))
        writer = self._conn()
        # Raise after the actual protect UPDATE to exercise rollback of both
        # writes, not a replacement lock or fabricated SQL result.
        def abandon(query, params):
            if query.startswith("UPDATE spine.cards SET protect ="):
                writer.after_sql = None
                raise RuntimeError("caller abandoned the seating act")
        writer.after_sql = abandon
        with self.assertRaisesRegex(RuntimeError, "caller abandoned"):
            self._draft(writer, card)
        got = self._record("seat_rollback", "real_slot_and_move_then_exception", {}, card)
        self.assertEqual(got["audiences"], [])
        self.assertEqual(got["state"], ("active", "impact_assessing"))
        self.assertEqual(got["notices"], [])
        self.assertEqual(got["snapshots"], 1)
        self.assertEqual(got["seals"], {"impact.assessed": 1})

    def test_app_role_seat_refuses_completed_parent_but_keeps_frozen_slot(self):
        card = self._empty_card(completed_candidate=True)
        self.assertTrue(self._end_card(self.conn, card, True))
        writer = self._conn("spine_app")
        with self.assertRaisesRegex(ValueError, "no new duty"):
            self._draft(writer, card)
        self.conn.execute("INSERT INTO spine.audiences (tenant_id,card_id,audience_idx,status) "
                          "VALUES (%s,%s,0,'served')", (T1, card))
        result = self._draft(writer, card)
        got = self._record("app_role_frozen_slot_rerun", "existing_slot", {"rerun": {"value": result}}, card)
        self.assertEqual(got["state"], ("active", "protect_complete"))
        self.assertEqual(got["audiences"], [(0, "served"), (1, "served")])
        self.assertEqual(got["notices"][0][0], "draft")


    def test_reassessment_cannot_replace_a_newer_baseline_approval(self):
        notice, card, _ = self._drafted("res", routed=True)
        original = record_approval(self.conn, tenant_id=T1, notice_id=notice,
                                   approver_ref="ops-lead", reason="the hall is dark")
        writer = self._conn()
        reached, release = self._pause(
            writer, "SELECT card_id, audience_idx, harm_correction FROM spine.notices")
        a, oa = self._start(lambda: reassess_notice(
            writer, tenant_id=T1, card_id=card, notice_id=notice,
            entities=["space-d6-res"], now=NOW, criteria_version="criteria/first-relook"))
        self.assertTrue(reached.wait(SEEN_BOUND))
        reassess_notice(self.conn, tenant_id=T1, card_id=card, notice_id=notice,
                        entities=["space-d6-res"], now=NOW,
                        criteria_version="criteria/newer-relook")
        newer = record_approval(self.conn, tenant_id=T1, notice_id=notice,
                                approver_ref="ops-lead", reason="the new audience was reviewed")
        self.assertNotEqual(original, newer)
        before = self._readback(card)
        release.set()
        self._join(a)
        got = self._record("newer_baseline", "assessment_then_new_ceremony",
                           {"older_reassessment": oa}, card)
        self.assertIsInstance(oa.get("error"), ValueError)
        self.assertEqual(got, before)
        self.assertEqual(got["notices"], [("approved", newer)])
        self.assertEqual(got["approvals"], 2)
        self.assertEqual(got["snapshots"], 3)
        self.assertEqual(got["seals"].get("impact.reassessed"), 1)

if __name__ == "__main__":
    unittest.main()
