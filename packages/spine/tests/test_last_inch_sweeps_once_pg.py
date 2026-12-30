"""The last-inch sweep asks its two questions once per sweep, not once per
notice and once per person — and loses nobody by it.

A person an old notice never reached stays unreached on it for good, so every
beat used to read the need of each such notice by itself and to lock the
notice once for each such person, although nothing had changed.

THE WAYS THE ONE READ CAN FAIL, one witness each:
  * it saves nothing: `test_a_quiet_sweep_costs_the_same_...` counts statements;
  * one broken record fails the one statement and denies a campus
    (`BrokenRecordsRefuseOnlyTheirNotice`);
  * it reads only the unreached and misses a broken flag on a signed person
    who was reached (same class, and `OnlyTheMissedAreSent`);
  * it is sent everybody on the notice for the sake of the few who were missed,
    or somebody missed is not among them and passes for ordinary
    (`OnlyTheMissedAreSent`);
  * a person who becomes unreached later, or whose task a human closes while
    the sweep runs, is dropped, tasked twice or reopened (`PeopleWhoMove`);
  * a dead connection is taken for a broken record, or an error poisons a
    caller's open transaction (`NotABrokenRecord`);
  * it answers differently from the read of each notice by itself
    (`test_generated_histories_...`).

Every campus is seeded directly, with fictional people only."""
import json
import random
import unittest
import uuid
from datetime import datetime, timezone
from unittest import mock

import psycopg
from psycopg.conninfo import make_conninfo
from psycopg.pq import TransactionStatus

from packages.spine import worker
from packages.spine.notify import restore_reach
from packages.spine.notify.restore_reach import (
    derive_unreached, open_restore_reach_tasks, resolve_restore_reach_task)
from packages.spine.tests import db_util
from packages.spine.tests._approver_seed import seed_approver_cur

LOGGER = "packages.spine.notify.restore_reach"
NEED = "jsonb_array_elements(s.inclusion_traces)"
TASKED = "bool_or(resolved_at IS NOT NULL)"
LOCK = "FOR NO KEY UPDATE"


class _History:
    """One campus seeded row by row: people, and notices with a signed
    snapshot, an approval, delivery rows and follow-ups."""

    def __init__(self, conn, slug):
        self.conn, self.tenant = conn, str(uuid.uuid4())
        conn.execute("INSERT INTO spine.tenants (tenant_id, slug, "
                     "display_name, synthetic) VALUES (%s,%s,%s,true)",
                     (self.tenant, f"{slug}-{self.tenant[:8]}",
                      "Last Inch College"))
        conn.execute("SELECT set_config('app.tenant_id',%s,false)",
                     (self.tenant,))
        with conn.cursor() as cur:      # the seat that holds each follow-up
            seed_approver_cur(cur, self.tenant, "ops-lead")
        self.refs = {}

    def person(self, name, *, declared=False):
        """A member; returns the reference a snapshot's trace carries."""
        if declared:
            q = ("INSERT INTO spine.declared_dependencies (tenant_id, "
                 "member_ref, target_ref, target_kind, relation) VALUES "
                 "(%s,%s,'space-1','space','depends on it') "
                 "RETURNING dep_id::text")
        else:
            q = ("INSERT INTO spine.memberships (tenant_id, member_ref, "
                 "entity_ref, relation, valid_from, source, as_of, "
                 "mirrored_at) VALUES (%s,%s,'space-1','residence',now(),"
                 "'sis.housing',now(),now()) RETURNING membership_id::text")
        self.refs[name] = self.conn.execute(q, (self.tenant, name)).fetchone()[0]
        return self.refs[name]

    def notice(self, people, *, traces=None, snapshot=None,
               state="notice_resolved", rows=None, notice_id=None):
        """`people`: name -> high need. `rows`: (name, channel, state, minutes
        since the provider took it or None, detail); by default everyone's
        email bounced."""
        for name, high in people.items():
            if name not in self.refs:
                self.person(name, declared=high)
        if traces is None:
            traces = [{"reason_refs": [self.refs[n]], "high_need": h}
                      for n, h in people.items()]
        one = lambda q, p: str(self.conn.execute(q, p).fetchone()[0])  # noqa: E731
        with self.conn.transaction():
            card = one("INSERT INTO spine.cards (tenant_id, base) VALUES "
                       "(%s,'triaged') RETURNING card_id", (self.tenant,))
            self.conn.execute(
                "INSERT INTO spine.audiences (tenant_id, card_id, "
                "audience_idx, status) VALUES (%s,%s,0,'served')",
                (self.tenant, card))
            snap = one(
                "INSERT INTO spine.impact_snapshots (tenant_id, card_id, "
                "criteria_version, graph_release_ref, memberships_digest, "
                "threshold_versions, recipient_count, inclusion_traces) "
                "VALUES (%s,%s,'v0','meridian-ridge-graph/v0','\\x00','{}',"
                "%s,%s) RETURNING snapshot_id",
                (self.tenant, card, len(people), json.dumps(traces)))
            approval = one(
                "INSERT INTO spine.approvals (tenant_id, card_id, "
                "approver_ref, reason, rendering_hash, artifact) VALUES "
                "(%s,%s,'dean-rivera','the outage affects them','\\x00',%s) "
                "RETURNING approval_id",
                (self.tenant, card,
                 json.dumps({"snapshot_id": snapshot or snap})))
            notice = one(
                "INSERT INTO spine.notices (notice_id, tenant_id, card_id, "
                "audience_idx, state, owner_ref, approval_id, expiry) VALUES "
                "(%s,%s,%s,0,%s,'ops-lead',%s,now()) RETURNING notice_id",
                (notice_id or uuid.uuid4(), self.tenant, card, state, approval))
        for row in ([(n, "email", "failed", 90, "dlr:failed") for n in people]
                    if rows is None else rows):
            self.delivery(notice, *row)
        return notice

    def delivery(self, notice, name, channel, state, minutes, detail=None):
        self.conn.execute(
            "INSERT INTO spine.delivery_projections (tenant_id, notice_id, "
            "recipient_ref, channel, endpoint, state, detail, accepted_at) "
            "VALUES (%s,%s,%s,%s,%s,%s,%s, now() - %s * interval '1 minute')",
            (self.tenant, notice, name, channel, "+12025550142"
             if channel == "sms" else "reader@example.edu", state, detail,
             minutes))


def _each_by_itself(_conn, _cur, _tenant, notices, _owed):
    """What the joint read says when it knows nothing: ask each notice."""
    return dict.fromkeys(notices)


class _Case(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.owner = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.owner.close)

    def setUp(self):
        self.campus = _History(self.owner, "last-inch")

    def app(self, cursor=psycopg.Cursor, **kw):
        """A connection as the shipped role, for this campus."""
        conn = psycopg.connect(
            make_conninfo(db_util.DSN, options="-c role=spine_app"),
            cursor_factory=cursor, **{"autocommit": True, **kw})
        self.addCleanup(conn.close)
        with psycopg.Cursor(conn) as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                        (self.campus.tenant,))
        if not conn.autocommit:
            conn.commit()
        return conn

    def hooked(self, before=None, after=None, **kw):
        """An app connection whose statements are kept in `self.asked`;
        `before`/`after` run around each with its text."""
        self.asked = asked = []

        class Hooked(psycopg.Cursor):
            def execute(self, query, params=None, **k):
                asked.append(str(query))
                if before:
                    before(self.connection, str(query))
                done = super().execute(query, params, **k)
                if after:
                    after(self.connection, str(query))
                return done
        conn = self.app(Hooked, **kw)
        asked.clear()
        return conn

    def sweep(self, conn=None, errors=None):
        return open_restore_reach_tasks(
            conn or self.app(), tenant_id=self.campus.tenant, errors=errors)

    def tasks(self):
        return self.owner.execute(
            "SELECT notice_id::text, member_ref, reason, high_need, "
            "resolved_at IS NOT NULL FROM spine.restore_reach_tasks "
            "WHERE tenant_id = %s ORDER BY 1, 2, 5",
            (self.campus.tenant,)).fetchall()

    def seals(self):
        return self.owner.execute(
            "SELECT payload->>'notice_id', payload->>'member_ref' "
            "FROM spine.event_staging WHERE tenant_id = %s "
            "AND literal = 'restore_reach.opened' ORDER BY 1, 2",
            (self.campus.tenant,)).fetchall()

    def resolve(self, notice, member):
        with self.app() as conn:
            [(task,)] = self.owner.execute(
                "SELECT task_id::text FROM spine.restore_reach_tasks WHERE "
                "tenant_id = %s AND notice_id = %s AND member_ref = %s "
                "AND resolved_at IS NULL",
                (self.campus.tenant, notice, member)).fetchall()
            resolve_restore_reach_task(
                conn, tenant_id=self.campus.tenant, task_id=task,
                resolver_ref="r-okafor", reason="called and read it to them")


class BrokenRecordsRefuseOnlyTheirNotice(_Case):
    def _one_broken(self, shape):
        c = self.campus
        c.person("torn-a"), c.person("torn-b")
        good = [{"reason_refs": [c.refs["torn-a"]], "high_need": False}]
        both = {"torn-a": False, "torn-b": False}
        reached = [("torn-a", "email", "failed", 90, "dlr:failed"),
                   ("torn-b", "email", "gateway_accepted", 90, None)]
        flag = lambda **k: good + [{"reason_refs": [c.refs["torn-b"]], **k}]  # noqa: E731
        return {
            "a reference that is no uuid": lambda: c.notice(
                both, traces=good + [{"reason_refs": ["not-a-uuid"],
                                      "high_need": True}]),
            "a snapshot id that is no uuid": lambda: c.notice(
                both, snapshot="not-a-uuid"),
            # judged over ALL the signed: the one without a flag was reached
            "no high_need on a person who was reached": lambda: c.notice(
                both, traces=flag(), rows=reached),
            "a high_need that is no boolean": lambda: c.notice(
                both, traces=flag(high_need="yes"), rows=reached),
            "a recipient nobody signed": lambda: c.notice(
                both, traces=good),
            "a snapshot that is absent": lambda: c.notice(
                both, snapshot=str(uuid.uuid4())),
        }[shape]()

    SHAPES = {"a reference that is no uuid": "InvalidTextRepresentation",
              "a snapshot id that is no uuid": "InvalidTextRepresentation",
              "no high_need on a person who was reached": None,
              "a high_need that is no boolean": None,
              "a recipient nobody signed": None,
              "a snapshot that is absent": None}

    def test_each_broken_record_beside_clean_notices(self):
        for shape, sql_error in self.SHAPES.items():
            with self.subTest(shape=shape):
                self.campus = _History(self.owner, "broken")
                clean = [self.campus.notice({"clean-a": False, "clean-b": True})]
                bad = self._one_broken(shape)
                clean.append(self.campus.notice({"clean-a": False,
                                                 "clean-c": True}))
                errors = []
                with self.assertLogs(LOGGER, "ERROR") as logged:
                    out = self.sweep(errors=errors)
                # the clean notices' people got their tasks in the same call
                want = [(n, m, "channel_failed", m != "clean-a", False)
                        for n, ms in zip(clean, (("clean-a", "clean-b"),
                                                 ("clean-a", "clean-c")))
                        for m in ms]
                self.assertEqual(self.tasks(), sorted(want))
                self.assertEqual(self.seals(), sorted(w[:2] for w in want))
                # the broken one's people come back refused, with no mark
                refused = [r for r in out if r["notice_id"] == bad]
                self.assertTrue(refused)
                for r in refused:
                    self.assertTrue(r["refused"])
                    self.assertEqual((r["reason"], r["high_need"], r["opened"]),
                                     (None, None, False))
                self.assertEqual(len(out), len(want) + len(refused))
                # today's words
                [line] = logged.output
                self.assertIn(bad, line)
                self.assertNotIn("torn-a", line)
                if sql_error:
                    self.assertIn(f"({len(refused)} candidate person(s), ", line)
                    self.assertIn("code=high_need_unreadable, error_type="
                                  + sql_error, line)
                    self.assertEqual(errors, [{
                        "notice_id": bad, "code": "high_need_unreadable"}])
                    self.assertEqual({r["refused"] for r in refused}, {
                        f"notice {bad}'s signed need could not be classified "
                        f"({sql_error}); no task was opened"})
                else:
                    self.assertIn("restore-reach sweep REFUSED notice", line)
                    self.assertEqual(errors, [])

    def test_the_notices_asked_for_are_taken_before_anything_else(self):
        # the plan itself is read: which plan the server prefers depends on
        # its statistics, but these two steps are in every one of them
        notice = self.campus.notice({"a": False})
        for text, asked in ((restore_reach._NEED_OF_ONE, notice),
                            (restore_reach._NEED_OF_ALL, [notice])):
            with self.subTest(asked=type(asked).__name__):
                plan = "\n".join(line for (line,) in self.app(
                    psycopg.ClientCursor).execute(
                        "EXPLAIN (COSTS off) " + text,
                        {"t": self.campus.tenant, "n": asked,
                         "on": [notice], "who": ["a"]}))
                self.assertIn("CTE g\n", plan)
                self.assertIn("CTE s\n", plan)

    def test_the_answer_does_not_depend_on_the_plan(self):
        for road in (restore_reach._needs_at_once, _each_by_itself):
            with self.subTest(road=road.__name__):
                self.campus = _History(self.owner, "plan")
                self.campus.notice({"a": False, "b": True})
                bad = self._one_broken("a snapshot id that is no uuid")
                self.campus.notice({"a": False, "c": True})
                conn = self.app()
                conn.execute("SET enable_nestloop = off")
                errors = []
                with mock.patch.object(restore_reach, "_needs_at_once", road), \
                        self.assertLogs(LOGGER, "ERROR"):
                    out = self.sweep(conn, errors)
                self.assertEqual([e["notice_id"] for e in errors], [bad])
                self.assertEqual(
                    sorted((r["member_ref"], r["high_need"], r["opened"])
                           for r in out if not r["refused"]),
                    [("a", False, True), ("a", False, True),
                     ("b", True, True), ("c", True, True)])


class OnlyTheMissedAreSent(_Case):
    def signed(self, *, missed, high=(), flagless=()):
        """One notice to fifty people: `missed` bounced, the rest have it."""
        c, names = self.campus, [f"p{i:02d}" for i in range(50)]
        for name in names:
            if name not in c.refs:
                c.person(name)
        return c.notice(
            dict.fromkeys(names, False),
            traces=[{"reason_refs": [c.refs[n]],
                     **({} if n in flagless else {"high_need": n in high})}
                    for n in names],
            rows=[(n, "email", "failed", 90, "dlr:failed") if n in missed else
                  (n, "email", "gateway_accepted", 90, None) for n in names])

    def counted(self):
        """A connection that keeps how many rows each joint read sent."""
        self.sent = sent = []

        class Counted(psycopg.Cursor):
            def execute(self, query, params=None, **k):
                done = super().execute(query, params, **k)
                if NEED in str(query) and "ANY(" in str(query):
                    sent.append(self.rowcount)
                return done
        return self.app(Counted)

    def test_fifty_signed_and_one_missed_is_one_row(self):
        self.signed(missed=["p07"], high=["p07"])
        out = self.sweep(self.counted())
        self.assertEqual([(r["member_ref"], r["high_need"], r["opened"])
                          for r in out], [("p07", True, True)])
        self.assertEqual(self.sent, [1])

    def test_five_missed_on_each_of_two_notices_are_ten_rows(self):
        """Three of them were missed on both notices, two on one and reached
        on the other: a person is asked about notice by notice."""
        one = self.signed(missed=[f"p{i:02d}" for i in range(5)],
                          high=["p04"])
        two = self.signed(missed=[f"p{i:02d}" for i in range(2, 7)],
                          high=["p06"])
        out = self.sweep(self.counted())
        self.assertEqual(
            sorted((r["notice_id"], r["member_ref"], r["high_need"],
                    r["opened"]) for r in out),
            sorted([(one, f"p{i:02d}", i == 4, True) for i in range(5)]
                   + [(two, f"p{i:02d}", i == 6, True) for i in range(2, 7)]))
        self.assertEqual(self.sent, [10])

    def test_a_flag_missing_on_somebody_reached_still_refuses(self):
        bad = self.signed(missed=["p07"], flagless=["p31"])
        with self.assertLogs(LOGGER, "ERROR"):
            [row] = self.sweep(self.counted())
        self.assertEqual((row["notice_id"], row["member_ref"],
                          row["high_need"], row["opened"]),
                         (bad, "p07", None, False))
        self.assertIn("carry no `high_need` key for ['p31']", row["refused"])
        self.assertEqual((self.sent, self.tasks()), ([2], []))

    def test_who_is_missed_after_the_first_read_is_found_by_the_next_beat(self):
        """Her delivery fails between the read of who was missed and the read
        of their need. This beat does not know her yet, the next one does,
        with her need; the person already missed waits for neither."""
        n = self.signed(missed=["p07"], high=["p31"])
        moved = []

        def fail(_conn, query):
            if NEED in query and not moved:
                moved.append(self.owner.execute(
                    "UPDATE spine.delivery_projections SET state = 'failed', "
                    "detail = 'dlr:failed' WHERE tenant_id = %s AND "
                    "notice_id = %s AND recipient_ref = 'p31'",
                    (self.campus.tenant, n)).rowcount)
        first = self.sweep(self.hooked(before=fail))
        self.assertEqual(moved, [1])
        said = lambda rows: [(r["member_ref"], r["high_need"], r["opened"])  # noqa: E731
                             for r in rows]
        self.assertEqual(said(first), [("p07", False, True)])
        self.assertEqual(said(self.sweep()),
                         [("p07", False, False), ("p31", True, True)])

    def test_somebody_missed_who_does_not_come_back_is_refused(self):
        """Never "no high need" in silence: the read is made to forget one of
        the two it was asked about, and the notice is refused aloud."""
        n = self.campus.notice({"a": False, "b": True})
        real = restore_reach._needs_at_once

        def forgets(conn, cur, tenant, notices, owed):
            return real(conn, cur, tenant, notices,
                        {nid: refs - {"b"} for nid, refs in owed.items()})
        with mock.patch.object(restore_reach, "_needs_at_once", forgets), \
                self.assertLogs(LOGGER, "ERROR"):
            out = self.sweep()
        self.assertEqual([(r["notice_id"], r["member_ref"], r["high_need"],
                           r["opened"]) for r in out],
                         [(n, "a", None, False), (n, "b", None, False)])
        self.assertIn("do not resolve to ['b']", out[0]["refused"])
        self.assertEqual(self.tasks(), [])

    def _sweep_says(self):
        return [(r["member_ref"], r["reason"], r["high_need"], r["refused"])
                for r in derive_unreached(self.app(),
                                          tenant_id=self.campus.tenant)]

    def test_one_good_mark_does_not_hide_a_broken_one_of_the_same_person(self):
        """Ben was reached and is signed twice, once without the flag."""
        c = self.campus
        ann, ben = c.person("ann"), c.person("ben")
        again = c.person("ben", declared=True)
        c.notice({"ann": False, "ben": False}, traces=[
            {"reason_refs": [ann], "high_need": False},
            {"reason_refs": [ben], "high_need": False},
            {"reason_refs": [again]}], rows=[
            ("ann", "email", "failed", 90, "dlr:failed"),
            ("ben", "email", "gateway_accepted", 90, None)])
        with self.assertLogs(LOGGER, "ERROR"):
            [(who, reason, high, refused)] = self._sweep_says()
        self.assertEqual((who, reason, high), ("ann", None, None))
        self.assertIn("carry no `high_need` key for ['ben']", refused)

    def test_one_high_mark_of_two_is_high_whichever_comes_first(self):
        """The product joins a person's reasons into one mark before it is
        signed; should a snapshot carry two, the high one counts. Every text
        failed and every email is still under way: only high need makes that
        the moment already, so cy, twice ordinary, is not named yet."""
        c = self.campus
        marks = {"ann": (False, True), "ben": (True, False),
                 "cy": (False, False)}
        c.notice(dict.fromkeys(marks, False), state="notice_active", traces=[
            {"reason_refs": [c.person(name, declared=i == 1)],
             "high_need": high}
            for name, both in marks.items() for i, high in enumerate(both)],
            rows=[row for name in marks for row in (
                (name, "sms", "failed", 5, "dlr:failed"),
                (name, "email", "dispatched", 1, None))])
        self.assertEqual(self._sweep_says(), [
            ("ann", "channel_failed", True, None),
            ("ben", "channel_failed", True, None)])

    def test_two_names_that_differ_only_in_case_are_two_people(self):
        self.campus.notice({"Ann": True, "ann": False})
        self.assertEqual(sorted(self._sweep_says()), [
            ("Ann", "channel_failed", True, None),
            ("ann", "channel_failed", False, None)])

    def test_a_long_list_of_the_missed_is_looked_up(self):
        """Two thousand missed where the server may keep some nine hundred in
        a table: told the length, it would walk the list for every signed
        person. The plan is read, nothing is timed."""
        notice = self.campus.notice({"a": False})
        conn = self.app(psycopg.ClientCursor)
        conn.execute("SET work_mem = '64kB'")
        conn.execute("SET hash_mem_multiplier = 1")
        plan = "\n".join(line for (line,) in conn.execute(
            "EXPLAIN (COSTS off) " + restore_reach._NEED_OF_ALL,
            {"t": self.campus.tenant, "n": [notice], "on": [notice] * 2000,
             "who": [f"p{i:04d}" for i in range(2000)]}))
        self.assertIn("hashed SubPlan", plan)


class TheQuietSweep(_Case):
    def test_a_quiet_sweep_costs_the_same_however_many_were_never_reached(self):
        counts = []
        for more in (3, 9):
            for i in range(more):
                n = self.campus.notice({f"m-{more}-{i}-a": False,
                                        f"m-{more}-{i}-b": True})
                self.sweep()
                self.resolve(n, f"m-{more}-{i}-a")
            conn = self.hooked()
            out = self.sweep(conn)
            counts.append(len(self.asked))
            self.assertTrue(all(r["opened"] is False for r in out))
            self.assertEqual(sum(NEED in q for q in self.asked), 1)
            self.assertEqual([q for q in self.asked if LOCK in q], [],
                             "a quiet sweep locked a notice")
        self.assertEqual(len(out), 12, "the standing half is still reported")
        self.assertEqual(counts[0], counts[1],
                         "a quiet sweep's statements grow with its history")


class PeopleWhoMove(_Case):
    def test_a_person_who_becomes_unreached_between_two_beats_gets_a_task(self):
        n = self.campus.notice(
            {"early": False, "late": True}, state="notice_active",
            rows=[("early", "email", "failed", 5, "dlr:failed"),
                  ("late", "email", "gateway_accepted", 5, None)])
        self.sweep()
        self.campus.person("later")
        late = self.campus.notice({"early": False})
        out = self.sweep()
        self.assertEqual([(r["notice_id"], r["opened"]) for r in out],
                         sorted([(n, False), (late, True)]))
        self.assertEqual([t[:2] for t in self.tasks()],
                         sorted([(n, "early"), (late, "early")]))

    def test_a_task_closed_after_the_read_is_neither_reopened_nor_rewritten(self):
        n = self.campus.notice({"a": False, "b": False})
        self.sweep()
        before = self.seals()

        def close(_conn, query):
            if TASKED in query:
                self.resolve(n, "a")
        out = self.sweep(self.hooked(after=close))
        # counted standing this once; nothing written
        self.assertEqual([(r["member_ref"], r["opened"], r["task_id"])
                          for r in out], [("a", False, None), ("b", False, None)])
        self.assertEqual(self.seals(), before)
        self.assertEqual([(t[1], t[4]) for t in self.tasks()],
                         [("a", True), ("b", False)])
        self.assertEqual([r["member_ref"] for r in self.sweep()], ["b"])

    def test_the_read_before_the_loop_never_opens_a_task_by_itself(self):
        """Another sweep opens the task and a human closes it, both after
        this sweep read that there was none: the read after the lock holds."""
        n = self.campus.notice({"a": False})

        def overtake(_conn, query):
            if TASKED in query and not self.tasks():
                self.sweep()
                self.resolve(n, "a")
        self.assertEqual(self.sweep(self.hooked(after=overtake)), [])
        self.assertEqual([(t[1], t[4]) for t in self.tasks()], [("a", True)])
        self.assertEqual(self.seals(), [(n, "a")])

    def test_an_old_pair_with_a_closed_and_an_open_task_stays_closed(self):
        n = self.campus.notice({"a": False})
        self.sweep()
        self.resolve(n, "a")
        self.owner.execute(
            "INSERT INTO spine.restore_reach_tasks (tenant_id, notice_id, "
            "member_ref, reason, high_need) VALUES (%s,%s,'a',"
            "'channel_failed',false)", (self.campus.tenant, n))
        self.assertEqual(self.sweep(), [])

    def test_a_call_that_names_a_notice_reads_that_notice_alone(self):
        n = self.campus.notice({"a": False})
        self.campus.notice({"b": False})
        conn = self.hooked()
        out = open_restore_reach_tasks(conn, tenant_id=self.campus.tenant,
                                       notice_id=n)
        self.assertEqual([r["member_ref"] for r in out], ["a"])
        self.assertEqual([q for q in self.asked if TASKED in q
                          or (NEED in q and "ANY(" in q)], [])


class NotABrokenRecord(_Case):
    def test_a_lost_connection_raises_and_refuses_nobody(self):
        self.campus.notice({"a": False})

        def cut(conn, query):
            if NEED in query:
                self.owner.execute("SELECT pg_terminate_backend(%s, 5000)",
                                   (conn.info.backend_pid,))
        errors = []
        with self.assertNoLogs(LOGGER, "WARNING"):
            with self.assertRaises(psycopg.OperationalError):
                self.sweep(self.hooked(before=cut), errors)
        self.assertEqual((errors, self.tasks()), ([], []))

    def test_a_cancelled_statement_refuses_nobody(self):
        n = self.campus.notice({"a": True})
        fired = []

        def cancel(_conn, query):
            if NEED in query and "ANY(" in query and not fired:
                fired.append(query)
                raise psycopg.errors.QueryCanceled("canceling statement")
        errors = []
        with self.assertLogs(LOGGER, "WARNING") as logged:
            out = self.sweep(self.hooked(before=cancel), errors)
        self.assertEqual([(r["notice_id"], r["high_need"], r["opened"])
                          for r in out], [(n, True, True)])
        self.assertEqual(errors, [])
        self.assertEqual(len(logged.output), 1)
        self.assertIn("error_type=QueryCanceled", logged.output[0])

    def test_a_failed_read_of_the_tasks_leaves_nobody_out(self):
        """Without the read before the loop everyone takes the lock, as they
        always have: one task opens, the standing one stands, the closed one
        stays closed."""
        old = self.campus.notice({"open": False, "closed": False})
        self.sweep()
        self.resolve(old, "closed")
        new = self.campus.notice({"new": True})
        before = self.seals()

        def cancel(_conn, query):
            if TASKED in query:
                raise psycopg.errors.QueryCanceled("canceling statement")
        with self.assertLogs(LOGGER, "WARNING") as logged:
            out = self.sweep(self.hooked(before=cancel))
        self.assertEqual(len(logged.output), 1)
        self.assertEqual(
            sorted((r["notice_id"], r["member_ref"], r["opened"])
                   for r in out),
            sorted([(old, "open", False), (new, "new", True)]))
        self.assertEqual(self.seals(), sorted([*before, (new, "new")]))
        self.assertEqual([(t[1], t[4]) for t in self.tasks() if t[0] == old],
                         [("closed", True), ("open", False)])

    def test_a_callers_open_transaction_survives_the_failed_statement(self):
        """Inside a transaction the caller holds open, one malformed reference
        fails the one statement and nothing else: every other notice is
        answered. Read one by one, those after it were refused with it."""
        self.campus.notice({"a": False})
        self.campus.notice({"b": True})
        derive = lambda conn: derive_unreached(  # noqa: E731
            conn, tenant_id=self.campus.tenant)
        self.assertEqual({r["member_ref"]: r["high_need"] for r in derive(
            self.app(autocommit=False))}, {"a": False, "b": True})
        self.campus.person("bad")
        bad = self.campus.notice({"bad": False}, traces=[
            {"reason_refs": ["not-a-uuid"], "high_need": False}])
        with self.assertLogs(LOGGER, "ERROR") as logged:
            out = derive(self.app(autocommit=False))
        self.assertEqual(len(logged.output), 1)
        self.assertEqual({r["member_ref"]: r["high_need"] for r in out},
                         {"a": False, "b": True, "bad": None})
        self.assertEqual([r["notice_id"] for r in out if r["refused"]], [bad])

    def test_nor_does_the_read_of_one_notice_fail_a_callers_transaction(self):
        """Whatever sent the sweep back to it: each broken record is refused
        for its own error and the clean notice after them is answered."""
        for i, traces in enumerate((
                [{"reason_refs": ["not-a-uuid"], "high_need": False}],
                [{"reason_refs": ["not-a-uuid"], "high_need": False}], None)):
            self.campus.notice(
                {f"p{i}": True}, traces=traces,
                notice_id=f"00000000-0000-4000-8000-{self.campus.tenant[:8]}000{i}")

        def cancel(_conn, query):
            if query == restore_reach._NEED_OF_ALL:
                raise psycopg.errors.QueryCanceled("canceling statement")
        torn = "InvalidTextRepresentation"
        for road, failures, before in (("found by halves", 24, None),
                                       ("the search has ended", 1, None),
                                       ("a cancelled statement", 24, cancel)):
            with self.subTest(road=road), \
                    mock.patch.object(restore_reach, "_NEED_FAILURES", failures), \
                    self.assertLogs(LOGGER, "ERROR"):
                conn = self.hooked(before=before, autocommit=False)
                out = derive_unreached(conn, tenant_id=self.campus.tenant)
                self.assertEqual(
                    [(r["member_ref"], r["high_need"],
                      torn in (r["refused"] or "")) for r in out],
                    [("p0", None, True), ("p1", None, True), ("p2", True, False)])
                self.assertEqual(conn.info.transaction_status,
                                 TransactionStatus.INTRANS)

    def test_a_read_too_large_for_memory_costs_nobody_else_a_follow_up(self):
        """The joint read holds a whole campus: raised, its MemoryError would
        end the worker's sweep at every pass. Notice by notice only the one
        that is too large by itself is refused."""
        notices = sorted(self.campus.notice({p: True}) for p in "abc")

        def too_large(_conn, query):
            if (query == restore_reach._NEED_OF_ALL
                    or query == restore_reach._NEED_OF_ONE
                    and self.asked.count(query) == 1):
                raise MemoryError
        passes = []
        for _ in range(2):
            with self.assertLogs(LOGGER, "WARNING"):
                out = worker._sweep(
                    self.hooked(after=too_large), tenant_id=self.campus.tenant,
                    now=datetime.now(timezone.utc))
            passes.append((out["opened"], out["standing"], out["refused"]))
        self.assertEqual(passes, [(2, 0, 1), (0, 2, 1)])
        self.assertEqual([(t[0], t[3]) for t in self.tasks()],
                         [(n, True) for n in notices[1:]])


class TheSameAnswer(_Case):
    def test_generated_histories_answer_as_each_notice_read_by_itself(self):
        """Forty notices in every state, some broken. The one statement is
        asked where it can answer; where one broken reference fails it, the
        sweep must still say what it says notice by notice."""
        for seed in range(6):
            with self.subTest(seed=seed):
                rng = random.Random(seed)
                self.campus = c = _History(self.owner, "generated")
                names = [f"p{i:02d}" for i in range(20)]
                for name in names:
                    c.person(name, declared=rng.random() < .3)
                for _ in range(40):
                    self._any_notice(rng, names, broken_refs=seed % 2)
                answers = []
                for alone in (False, True):
                    errors, real = [], restore_reach._needs_at_once
                    with mock.patch.object(
                            restore_reach, "_needs_at_once",
                            _each_by_itself if alone else real), \
                            self.assertLogs(LOGGER, "ERROR") as logged:
                        out = derive_unreached(
                            self.app(), tenant_id=c.tenant, errors=errors)
                    answers.append((out, errors, logged.output))
                self.assertGreater(len(answers[0][0]), 20)
                self.assertEqual(answers[0], answers[1])

    def _any_notice(self, rng, names, *, broken_refs):
        c, people = self.campus, rng.sample(names, rng.randint(1, 5))
        traces = [{"reason_refs": [c.refs[n]],
                   "high_need": rng.random() < .3} for n in people]
        broken = rng.random()
        if broken < .06:
            traces[-1].pop("high_need")
        elif broken < .12:
            traces[-1]["high_need"] = rng.choice(["true", 1, None])
        elif broken < .18:
            traces.pop()
        elif broken < .24 and broken_refs:
            traces[-1]["reason_refs"].append("not-a-uuid")
        rows = []
        for n in people:
            for channel in ("sms", "email"):
                state = rng.choice(("queued", "dispatched", "gateway_accepted",
                                    "outcome_ambiguous", "failed",
                                    "endpoint_suppressed"))
                rows.append((n, channel, state,
                             None if state in ("queued", "endpoint_suppressed")
                             else rng.choice((5, 45, 500)),
                             rng.choice(("no_endpoint", "opted_out",
                                         "declaration_revoked",
                                         "opted_out", "no_endpoint"))
                             if state == "endpoint_suppressed" else None))
        c.notice(dict.fromkeys(people, False), traces=traces, rows=rows,
                 state=rng.choice(("notice_active", "notice_resolved",
                                   "expired", "dispatch_expired")))


if __name__ == "__main__":
    unittest.main()
