"""THE DATABASE DATES AN APPEAL'S ACT, AND THE ACT CHECKS IT (issue #651;
issue #858). Failure modes: the slice's FAILURE-MODES list (F1-F14).

#806 dates a seat's answer and take-over under the appeal's lock with the later
of the clock and the newest moment already staged for that appeal, so the fold
seals an appeal's acts in the order they took its lock. Here the schema holds
that rule for every writer (`spine.an_appeal_act_follows_its_appeal`, 0143),
only on a row that arrives with the insert's own default moment, and each act
checks the moment it was given (`appeal._stage_under_the_lock`): a keeper gone,
disabled, emptied or set to fire on replica only is refused at the act,
nothing written. And the answer's wait for older transactions refuses, with
its own words, when the database is not tracking the activity it waits on.

Every witness drives the public entries: her report and her contest
(`POST /api/reports` with her receipt), the console's answer and take-over
routes in a signed-in fictional seat's session, and her page (`GET
/r/{receipt}`). States are built by rows and DDL of the owner (the keeper's
state, a restored row, a row ahead of the clock), never by speed.

Every identity, campus and seat is fictional (the fictional campus registry's
seats; `example.edu`)."""
import json
import os
import threading
import time
import uuid
from datetime import timedelta
from unittest import mock

import psycopg
from psycopg.conninfo import conninfo_to_dict, make_conninfo

from packages.spine.tests import db_util
from packages.spine.tests import test_appeal_holder_answers as base

T1, SOLO = base.T1, base.SOLO
OPS, DEAN, OKAFOR = base.OPS, base.DEAN, base.OKAFOR
KEEPER = "an_appeal_act_follows_its_appeal"
#: The walk's own copies of the refusals' words, never the product's
#: constants: the new ones (#858) and the one they must not reuse.
#: `activity_untracked` is shown in ONE state since #865's round three: the
#: wait's own session (a new connection per request) does not track, so the
#: setting is off for its login, its database, the server or its
#: connection, and an operator's setting is the remedy. (Round two's
#: ~~"The database is not tracking every session's activity, ... an
#: operator must restore tracking for every session."~~ was also shown for
#: another session's transaction, where no setting reaches it: round two's
#: finding X1. Round one's words are true again of the one state left.)
UNTRACKED = ("The database is not tracking its activity, so who may answer "
             "this appeal cannot be read. Nothing was written; an operator "
             "must turn tracking back on.")
#: `start_unread`: another session of this database holds, across two of
#: the wait's polls, a transaction that shows no start (begun untracked; or
#: its start never recorded, though it tracks again; or a WAL sender's). It
#: clears when that transaction ends, so it carries `Retry-After` as
#: `record_unsettled` does.
UNREAD = ("Who may answer this appeal cannot be read yet: an open database "
          "transaction does not show when it began. Nothing was written; try "
          "again in a moment, and if it persists, an operator must end that "
          "transaction.")
UNSETTLED = ("Who may answer this appeal cannot be read yet: a database "
             "transaction that began before this appeal was opened has not "
             "finished. Nothing was written; try again in a moment.")
#: (round one: ~~"The record could not date this act in its appeal's order.
#: Nothing was written."~~: it named no one to act, and a retry does not
#: clear a missing keeper)
UNKEPT = ("The record could not date this act in its appeal's order. Nothing "
          "was written; an operator must repair how the record dates acts.")


def _owner_session(*, dbname=None, untracked=False, in_transaction=False):
    """A new owner's session on the class's own cluster (`base._Campus`
    builds the class's database): on this database or `dbname`, tracking
    off when `untracked`. Module-level, for the fixtures below."""
    dsn = make_conninfo(db_util.DSN, **({"dbname": dbname} if dbname else {}),
                        **({"options": "-c track_activities=off"}
                           if untracked else {}))
    return psycopg.connect(dsn, autocommit=not in_transaction)


def _a_new_session_shows(setting):
    """What a session started now reads for `setting`: the server's value
    once the postmaster has reloaded (it signals every backend as it
    does)."""
    with _owner_session() as fresh:
        return fresh.execute(f"SHOW {setting}").fetchone()[0]


class _Keeper(base._Campus):

    def _held(self, tag):
        """Her contest of her report, held by the on-call (ops-lead)."""
        self._on_call(OPS)
        mine = self._report(tag)
        aid = self._contest(mine)["appeal_id"]
        self.assertEqual(self._row(aid)[:2], ("routed", OPS),
                         "fixture: not held by the on-call")
        return mine, aid

    def _moments(self, aid, literal=None):
        return [m for lit, m in self._q(
            "SELECT literal, created_at FROM spine.event_staging WHERE "
            "tenant_id = %s AND payload->>'appeal_id' = %s "
            "ORDER BY created_at, staging_seq", T1, aid)
            if literal is None or lit == literal]

    def _clock(self):
        return self._q("SELECT clock_timestamp()")[0][0]

    def _refused_unkept(self, r):
        self.assertEqual(r.status_code, 503, "an act was accepted with no "
                         "keeper to date it: " + r.text)
        self.assertEqual(r.json()["detail"],
                         {"code": "record_unkept", "message": UNKEPT})
        # no retry clears a missing keeper: an operator must act
        self.assertNotIn("retry-after", {k.lower() for k in r.headers},
                         "the unkept refusal sends the seat to a retry")


class KeeperGone(_Keeper):
    """F1, F2: the keeper removed in each way an owner can remove it."""

    def test_M1_an_answer_whose_keeper_is_gone_is_refused_and_writes_nothing(self):  # noqa: E501
        """The design attacker's M1, on this tree."""
        mine, aid = self._held("m1-keeper-gone")
        before = self._written()
        self._q(f"ALTER TABLE spine.event_staging DISABLE TRIGGER {KEEPER}")
        self.addCleanup(self._q, "ALTER TABLE spine.event_staging ENABLE "
                                 f"ALWAYS TRIGGER {KEEPER}")
        r = self._answer(OPS, aid)
        self.assertEqual(r.status_code, 503,
                         "an answer was accepted with no keeper to date it: "
                         + r.text)
        self.assertEqual(r.json()["detail"]["code"], "record_unkept")
        self.assertEqual(self._written(), before, "a refusal wrote")

    def _both_refused(self, tag, remove, restore):
        """The answer by her holder and the take-over by a seat she does not
        contest, each refused `record_unkept`, nothing written, her page
        byte for byte unchanged, her appeal still listed."""
        mine, aid = self._held(tag)
        page, before = self._her_page(mine["receipt"]), self._written()
        remove()
        self.addCleanup(restore)
        self._refused_unkept(self._answer(OPS, aid))
        self._refused_unkept(self._take(OKAFOR, aid))
        self.assertEqual(self._written(), before, "a refusal wrote")
        self.assertEqual(self._her_page(mine["receipt"]), page,
                         "her page moved on a refusal")
        self.assertIsNotNone(self._listed(OPS, aid),
                             "her appeal left the seats' list")
        restore()
        self.assertEqual(self._take(OKAFOR, aid).status_code, 200,
                         "fixture: the act does not walk once restored")

    def test_R1_the_keeper_disabled_refuses_the_answer_and_the_take_over(self):  # noqa: E501
        self._both_refused(
            "r1-disabled",
            lambda: self._q("ALTER TABLE spine.event_staging DISABLE "
                            f"TRIGGER {KEEPER}"),
            lambda: self._q("ALTER TABLE spine.event_staging ENABLE ALWAYS "
                            f"TRIGGER {KEEPER}"))

    def test_R2_the_keeper_emptied_in_place_refuses_both(self):
        [(definition,)] = self._q(
            f"SELECT pg_get_functiondef('spine.{KEEPER}()'::regprocedure)")
        self._both_refused(
            "r2-emptied",
            lambda: self._q(
                f"CREATE OR REPLACE FUNCTION spine.{KEEPER}() RETURNS "
                "trigger LANGUAGE plpgsql SET search_path = pg_catalog, "
                "pg_temp AS $$ BEGIN RETURN NEW; END $$"),
            lambda: self._q(definition))

    def test_R2b_the_keeper_set_to_fire_on_replica_only_refuses_both(self):
        self._both_refused(
            "r2b-replica",
            lambda: self._q("ALTER TABLE spine.event_staging ENABLE REPLICA "
                            f"TRIGGER {KEEPER}"),
            lambda: self._q("ALTER TABLE spine.event_staging ENABLE ALWAYS "
                            f"TRIGGER {KEEPER}"))


class KeeperBounds(_Keeper):
    """F3-F8: what the keeper does, and what it never touches."""

    def test_M2_a_seat_s_restored_take_over_still_bars_it_from_her_later_contest(self):  # noqa: E501
        """The design attacker's M2, on this tree: a data-only restore's
        COPY names the moment, and the keeper keeps it."""
        self._on_call(OPS)
        mine = self._report("m2-restored")
        card = mine["card_id"]
        aid = self._contest(mine)["appeal_id"]
        [(since,)] = self._q("SELECT created_at FROM spine.appeals WHERE "
                             "tenant_id = %s AND appeal_id = %s", T1, aid)
        earlier, moment = str(uuid.uuid4()), since - timedelta(hours=1)
        # FIXTURE: the load step of a data-only restore: an earlier
        # contest's take-over by dean-rivera on her card, with its moment
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (T1,))
            with cur.copy("COPY spine.event_staging (tenant_id, card_id, "
                          "literal, payload, created_at) FROM STDIN") as cp:
                cp.write_row((T1, card, "appeal.routed", json.dumps({
                    "appeal_id": earlier, "to": DEAN, "from": None,
                    "reason": "Fictional: the desk had it.",
                    "_actor": {"type": "human", "ref": DEAN}}), moment))
        took = self._take(DEAN, aid)
        answered = self._answer(DEAN, aid)
        self.assertEqual(
            (took.status_code, answered.status_code, self._row(aid)[3]),
            (403, 403, None),
            "the seat whose act she contests took her contest over and "
            "answered it: " + took.text + " " + answered.text)
        self.assertEqual(took.json()["detail"]["code"], "contested")
        self.assertEqual(self._moments(earlier), [moment],
                         "the restore's moment was rewritten")

    def test_K2_an_answer_is_dated_after_its_appeal_and_never_before_its_clock(self):  # noqa: E501
        mine, aid = self._held("k2-dated")
        clock = self._clock()
        r = self._answer(OPS, aid)
        self.assertEqual(r.status_code, 200, r.text)
        [answered] = self._moments(aid, "appeal.answered")
        self.assertGreaterEqual(answered, clock, "the answer was dated "
                                "before the clock it was given")
        self.assertEqual(max(self._moments(aid)), answered,
                         "the answer is not the appeal's last act")

    def test_K3_a_moment_ahead_on_her_appeal_is_inherited_never_passed_over(self):  # noqa: E501
        """#813's GROUND, documented, not cured. A row of her appeal dated a
        day ahead (a clock that ran ahead and stepped back; 0131's ceiling)
        is inherited by the appeal's later acts, never passed over: #806's
        own rule keeps the appeal's order whatever the clock did. Its known
        cost, that the seat which answered her first contest can answer
        her second once the clock passes the inherited moment (the
        attacker's K13), is #813's and stays marked there."""
        mine, aid = self._held("k3-ahead")
        self._q("INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload, created_at) VALUES (%s, %s, "
                "'report.stale_escalated', %s, now() + interval '1 day')",
                T1, mine["card_id"], json.dumps({
                    "kind": "appeal_unanswered", "appeal_id": aid,
                    "_actor": {"type": "system_job",
                               "ref": "escalation.sweep"}}))
        [ahead] = self._moments(aid, "report.stale_escalated")
        self.assertEqual(self._take(DEAN, aid).status_code, 200)
        self.assertEqual(self._answer(DEAN, aid).status_code, 200)
        taken = [m for m in self._moments(aid, "appeal.routed")
                 if m >= ahead]
        [answered] = self._moments(aid, "appeal.answered")
        self.assertEqual(len(taken), 1, "the take-over passed over a moment "
                         "her appeal already holds")
        self.assertGreaterEqual(answered, taken[0],
                                "the answer was dated before the take-over")

    def test_K4_another_campus_s_rows_naming_her_appeal_drag_nothing(self):
        mine, aid = self._held("k4-campus")
        [(far_card,)] = self._q("INSERT INTO spine.cards (tenant_id) VALUES "
                                "(%s) RETURNING card_id", SOLO, tenant=SOLO)
        self._q("INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload, created_at) VALUES (%s, %s, "
                "'report.stale_escalated', %s, now() + interval '7 days')",
                SOLO, far_card, json.dumps({
                    "kind": "appeal_unanswered", "appeal_id": aid,
                    "_actor": {"type": "system_job",
                               "ref": "escalation.sweep"}}), tenant=SOLO)
        self.assertEqual(self._answer(OPS, aid).status_code, 200)
        [answered] = self._moments(aid, "appeal.answered")
        self.assertLess(answered, self._clock() + timedelta(minutes=1),
                        "her answer was dragged to another campus's moment")

    def test_K4b_another_appeal_s_rows_on_her_card_drag_nothing(self):
        mine, aid = self._held("k4b-appeal")
        self._q("INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload, created_at) VALUES (%s, %s, "
                "'report.stale_escalated', %s, now() + interval '1 day')",
                T1, mine["card_id"], json.dumps({
                    "kind": "appeal_unanswered",
                    "appeal_id": str(uuid.uuid4()),
                    "_actor": {"type": "system_job",
                               "ref": "escalation.sweep"}}))
        self.assertEqual(self._answer(OPS, aid).status_code, 200)
        [answered] = self._moments(aid, "appeal.answered")
        self.assertLess(answered, self._clock() + timedelta(minutes=1),
                        "her answer was dragged to another appeal's moment")

    def test_K6_a_loader_s_supplied_moment_is_never_touched(self):
        mine, aid = self._held("k6-loader")
        other = str(uuid.uuid4())
        # (#696: ~~the act alone~~: an `appeal.answered` commits only with
        # the answered appeal it names, so the loader restores both, the
        # appeal born answered and its act, in one transaction)
        with self.conn.transaction():
            self._q("INSERT INTO spine.appeals (appeal_id, tenant_id, "
                    "card_id, opened_by, concerns, state, answer_class, "
                    "answered_by) VALUES (%s, %s, %s, "
                    "'k6-loader@example.edu', '{\"uncovered_claim\": {}}', "
                    "'answered', 'covered', %s)",
                    other, T1, mine["card_id"], DEAN)
            [(moment,)] = self._q(
                "INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload, created_at) VALUES (%s, %s, "
                "'appeal.answered', %s, now() - interval '3 days') "
                "RETURNING created_at",
                T1, mine["card_id"], json.dumps({
                    "appeal_id": other, "outcome": "covered",
                    "reason": "Fictional: restored.",
                    "_actor": {"type": "human", "ref": DEAN}}))
        self.assertEqual(self._moments(other), [moment])
        self.assertLess(moment, self._clock() - timedelta(days=2),
                        "the loader's moment was re-dated")

    def test_K7_her_opening_and_the_machine_s_route_keep_their_own_moment(self):  # noqa: E501
        mine, aid = self._held("k7-untouched")
        [(opened_at,)] = self._q("SELECT created_at FROM spine.appeals WHERE "
                                 "tenant_id = %s AND appeal_id = %s", T1, aid)
        self.assertEqual(self._moments(aid, "appeal.opened"), [opened_at])
        self.assertEqual(self._moments(aid, "appeal.routed"), [opened_at],
                         "the machine's route was re-dated")


class BlindWait(_Keeper):
    """F9, F10 (#858): the wait refuses with its own words when it cannot see
    the activity it waits on, and every other refusal keeps its words."""

    def _product_login(self):
        """The login the product connects as (`SPINE_DATABASE_URL`, which
        `base._Campus` points at the class's database)."""
        return conninfo_to_dict(os.environ["SPINE_DATABASE_URL"])["user"]

    def _untracked(self):
        # FIXTURE: an operator turns activity tracking off for the login the
        # product connects as; every session it opens from here on starts
        # with it off (the test's own owner connection is already open)
        login = self._product_login()
        self._q(f'ALTER ROLE "{login}" SET track_activities = off')
        self.addCleanup(self._q, f'ALTER ROLE "{login}" RESET '
                                 "track_activities")

    def _refused_untracked(self, r):
        self.assertEqual(r.status_code, 503, "an act settled while its wait "
                         "could see no activity: " + r.text)
        self.assertEqual(r.json()["detail"],
                         {"code": "activity_untracked", "message": UNTRACKED})
        self.assertNotIn("retry-after", {k.lower() for k in r.headers},
                         "the refusal sends the seat to a retry")

    def test_B1_untracked_the_answer_is_refused_with_its_own_words(self):
        mine, aid = self._held("b1-untracked")
        page, before = self._her_page(mine["receipt"]), self._written()
        self._untracked()
        self._refused_untracked(self._answer(OPS, aid))
        self.assertEqual(self._written(), before, "a refusal wrote")
        self.assertEqual(self._her_page(mine["receipt"]), page)

    def test_B2_untracked_the_take_over_is_refused_with_its_own_words(self):
        mine, aid = self._held("b2-untracked")
        before = self._written()
        self._untracked()
        self._refused_untracked(self._take(OKAFOR, aid))
        self.assertEqual(self._written(), before, "a refusal wrote")

    def test_B3_tracked_the_wait_keeps_its_own_refusal_and_words(self):
        """With tracking on nothing changes: an act begun before her contest
        and still in flight is waited for, then told as unsettled, in the
        unchanged words, with its `Retry-After`; committed, the answer
        walks."""
        self._on_call(OPS)
        mine = self._report("b3-tracked")
        act = self._connection(autocommit=False)
        act.execute("SELECT now()")   # its transaction has begun
        aid = self._contest(mine)["appeal_id"]
        r = self._answer(OPS, aid)
        self.assertEqual(r.status_code, 503, r.text)
        self.assertEqual(r.json()["detail"],
                         {"code": "record_unsettled", "message": UNSETTLED})
        from packages.spine import appeal
        self.assertEqual(r.headers.get("retry-after"),
                         str(int(appeal.SETTLE_SECONDS)))
        act.commit()
        self.assertEqual(self._answer(OPS, aid).status_code, 200)

    def _untracked_session(self, *, dbname=None, in_transaction):
        """FIXTURE: a session of the owner's that tracks nothing (started
        with `track_activities` off), on this database or another, idle or
        inside a transaction begun now."""
        conn = _owner_session(dbname=dbname, untracked=True,
                              in_transaction=in_transaction)
        self.addCleanup(conn.close)
        conn.execute("SELECT now()")
        [(pid,)] = conn.execute("SELECT pg_backend_pid()").fetchall()
        self.assertEqual(
            self._q("SELECT state FROM pg_stat_activity WHERE pid = %s", pid),
            [("disabled",)], "fixture: the session is tracked")
        return conn

    def test_W2_a_switch_made_during_the_wait_s_own_poll_refuses(self):
        """The guard holds for the whole wait, not only its first read: an
        act begun before her contest keeps the wait polling (a tracked
        transaction, seen); while it polls, an operator turns tracking off
        for the server; the wait's next poll refuses, in its own words,
        rather than go on reading activity the server no longer tracks.
        The wait is parked at its own poll's sleep (an injected wait at a
        known point), never caught by speed."""
        from packages.spine import appeal
        self._on_call(OPS)
        mine = self._report("w2-server-switch")
        act = self._connection(autocommit=False)
        act.execute("SELECT now()")   # its transaction has begun
        self.addCleanup(act.rollback)
        aid = self._contest(mine)["appeal_id"]
        polling, go = threading.Event(), threading.Event()

        class Clock:
            monotonic = staticmethod(time.monotonic)

            @staticmethod
            def sleep(seconds):
                if not polling.is_set():
                    polling.set()
                    if not go.wait(base.BOUND):
                        raise AssertionError("fixture: never released")
                time.sleep(seconds)

        def server(setting, reads):
            # FIXTURE: an operator sets tracking for the server and reloads;
            # read from sessions started after it until one reads `reads`
            # (a state that holds once reached), so neither this test nor
            # the next starts a session before the setting takes effect
            self._q(f"ALTER SYSTEM {setting}")
            self._q("SELECT pg_reload_conf()")
            deadline = time.monotonic() + base.BOUND
            while _a_new_session_shows("track_activities") != reads:
                self.assertLess(time.monotonic(), deadline,
                                "fixture: the server never reloaded")
        self.addCleanup(server, "RESET track_activities", "on")
        with mock.patch.object(appeal, "time", Clock):
            t, box = base._run(lambda: self._answer(OPS, aid))
            self.assertTrue(polling.wait(base.BOUND),
                            "fixture: the wait never polled")
            # the postmaster has reloaded, and so signalled every backend,
            # once a session it starts reads the new setting
            server("SET track_activities = off", "off")
            go.set()
            r = base._result(self, t, box)
        self._refused_untracked(r)

    def test_W3_an_untracked_session_with_no_transaction_does_not_refuse(self):  # noqa: E501
        """THE CHOICE (round one's W1 cure, narrowed): an untracked session
        that holds no transaction cannot hold an act dated before her
        appeal. An act's moment in this tree is its transaction's start
        (`now()`), or for an answer and a take-over the clock under the
        appeal's lock; a transaction that session begins from here on
        starts after her appeal opened. The wait refuses an untracked
        session only while it holds a transaction (its own virtual
        transaction's lock, which `pg_locks` shows whatever the session
        tracks), whose start it cannot read."""
        mine, aid = self._held("w3-idle-untracked")
        self._untracked_session(in_transaction=False)
        self.assertEqual(self._answer(OPS, aid).status_code, 200)

    def test_W4_another_database_s_untracked_transaction_does_not_refuse(self):  # noqa: E501
        """Only a client session of THIS database can stage an act on her
        card; a session of another database cannot write this one's
        staging."""
        mine, aid = self._held("w4-other-database")
        self._untracked_session(dbname="template1", in_transaction=True)
        self.assertEqual(self._answer(OPS, aid).status_code, 200)

    def _refused_unread(self, r):
        from packages.spine import appeal
        self.assertEqual(r.status_code, 503, "an act settled over a "
                         "transaction whose start it cannot read: " + r.text)
        self.assertEqual(r.json()["detail"],
                         {"code": "start_unread", "message": UNREAD})
        self.assertEqual(r.headers.get("retry-after"),
                         str(int(appeal.SETTLE_SECONDS)),
                         "the refusal clears when that transaction ends")

    def _unread_both_ways(self, tag, act):
        """Her contest held by the on-call, opened after `act`'s
        transaction began: the answer and the take-over are both refused,
        nothing is written, and once that transaction ends (it stages
        nothing) the answer walks: the refusal clears by itself."""
        self._on_call(OPS)
        mine = self._report(tag)
        act.execute("SELECT now()")   # its transaction has begun
        aid = self._contest(mine)["appeal_id"]
        self.assertEqual(self._row(aid)[:2], ("routed", OPS),
                         "fixture: not held by the on-call")
        before = self._written()
        self._refused_unread(self._answer(OPS, aid))
        self._refused_unread(self._take(OKAFOR, aid))
        self.assertEqual(self._written(), before, "a refusal wrote")
        act.rollback()
        self.assertEqual(self._answer(OPS, aid).status_code, 200)

    def test_W6_a_transaction_begun_untracked_is_refused_until_it_ends(self):  # noqa: E501
        """THIS MODULE'S OWN WITNESS of the others clause (round two's
        table: with the clause removed only the reviewer's W1 and W1b went
        red). A session started with tracking off holds a transaction begun
        before her contest: the wait cannot read its start."""
        act = _owner_session(untracked=True, in_transaction=True)
        self.addCleanup(act.close)
        self._unread_both_ways("w6-begun-untracked", act)

    def test_W6b_a_transaction_whose_start_was_never_recorded_is_refused_until_it_ends(self):  # noqa: E501
        """The third state the words must be true of: the session tracks
        again (here its own `SET`; the reviewer's X1 does it at the server)
        but its transaction's start was never recorded, and no setting
        reaches it."""
        act = _owner_session(untracked=True, in_transaction=True)
        self.addCleanup(act.close)
        act.execute("SELECT now()")
        act.execute("SET track_activities = on")
        [(pid,)] = act.execute("SELECT pg_backend_pid()").fetchall()
        self.assertEqual(
            self._q("SELECT state, xact_start FROM pg_stat_activity "
                    "WHERE pid = %s", pid),
            [("idle in transaction", None)], "fixture: its start is read")
        self._unread_both_ways("w6b-start-unrecorded", act)

    def test_W7_a_transaction_with_no_start_that_ends_before_the_next_poll_does_not_refuse(self):  # noqa: E501
        """THE INSTANT (round two's note, measured in round three): a
        tracked transaction takes its virtual transaction's lock an instant
        before its start is recorded, and `pg_locks` and the sessions'
        statistics are two reads, so an honest busy session can show a
        held transaction with no start at one poll (measured: 27 of 358
        polls at the wait's own 50 ms, against a session committing short
        transactions; none was the same transaction with no start 50 ms
        later). The wait refuses only a transaction it sees with no start
        at two consecutive polls; one that has ended by the next poll was
        never dated after it, and is committed or gone. Built here, by
        construction, with an untracked session that holds a transaction at
        the wait's first poll and ends it right after that poll's read (a
        hook at the named statement, never speed): the answer walks."""
        from packages.spine import appeal
        mine, aid = self._held("w7-ends-before-the-next-poll")
        act = _owner_session(untracked=True, in_transaction=True)
        self.addCleanup(act.close)
        act.execute("SELECT now()")
        real, ended = psycopg.Cursor.execute, []

        def execute(cur, query, params=None, **kw):
            result = real(cur, query, params, **kw)
            if (not ended and isinstance(query, str)
                    and appeal._UNSEEN in query):
                ended.append(query)
                act.rollback()   # it ends before the wait's next poll
            return result
        with mock.patch.object(psycopg.Cursor, "execute", execute):
            r = self._answer(OPS, aid)
        self.assertTrue(ended, "fixture: the wait never read _UNSEEN")
        self.assertEqual(r.status_code, 200, "an honest transaction that "
                         "ended between two polls refused her holder: "
                         + r.text)

    class _Bound:
        """FIXTURE: an injected clock for the wait's bound. Each of the
        wait's sleeps between polls advances it one second, so the bound is
        reached after a known number of polls, never by real seconds."""

        def __init__(self):
            self.now, self.sleeps = 0.0, 0

        def monotonic(self):
            return self.now

        def sleep(self, seconds):
            self.sleeps += 1
            self.now += 1.0

    def _poll_hook(self, act, churn):
        """FIXTURE: a hook at the wait's own poll statement (the one that
        reads `_UNSEEN`). With `churn`, right after each poll's read the
        untracked session `act` ends its transaction and begins another, so
        every poll sees a DIFFERENT transaction with no start. Returns the
        patch and the list of polls seen, each `act`'s virtual transaction
        as it stood at that poll."""
        from packages.spine import appeal
        real, polls = psycopg.Cursor.execute, []

        def vxid():
            return act.execute(
                "SELECT virtualtransaction FROM pg_locks WHERE pid = "
                "pg_backend_pid() AND locktype = 'virtualxid'").fetchone()[0]

        def execute(cur, query, params=None, **kw):
            hit = isinstance(query, str) and appeal._UNSEEN in query
            if hit:
                polls.append(vxid())
            result = real(cur, query, params, **kw)
            if hit and churn:
                act.rollback()
                act.execute("SELECT 1")   # a new transaction, no start
            return result
        return mock.patch.object(psycopg.Cursor, "execute", execute), polls

    def _at_the_bound(self, tag, *, older, churn):
        """Her contest held by the on-call; an untracked session holds a
        transaction (churned or held); an older tracked transaction in
        flight or not. The answer runs under the injected bound and the
        poll hook. Returns the reply, the polls, the clock, and what was
        written before."""
        from packages.spine import appeal
        self._on_call(OPS)
        mine = self._report(tag)
        if older:
            prior = self._connection(autocommit=False)
            prior.execute("SELECT now()")   # begun before her contest
            self.addCleanup(prior.rollback)
        act = _owner_session(untracked=True, in_transaction=True)
        self.addCleanup(act.close)
        act.execute("SELECT now()")
        aid = self._contest(mine)["appeal_id"]
        self.assertEqual(self._row(aid)[:2], ("routed", OPS),
                         "fixture: not held by the on-call")
        before, clock = self._written(), self._Bound()
        hook, polls = self._poll_hook(act, churn)
        with mock.patch.object(appeal, "time", clock), hook:
            r = self._answer(OPS, aid)
        self.assertEqual(self._written(), before, "a refusal wrote")
        self.assertIsNotNone(self._listed(OPS, aid),
                             "her appeal left the seats' list")
        return r, polls, clock

    def test_W8_churning_transactions_with_no_start_refuse_at_the_bound(self):  # noqa: E501
        """THE BOUND'S OWN BRANCH: no older transaction is in flight, but
        at every poll some session holds a transaction with no start, a
        DIFFERENT one each time, so the re-read never refuses and the wait
        cannot settle. At its bound it refuses, `start_unread`, with
        `Retry-After`, writing nothing; her appeal stays listed.
        WHY REFUSE AND NOT SETTLE: each of those transactions' starts is
        unreadable, so any one could be an act dated before her appeal;
        settling would be the unsafe choice. The refusal writes nothing
        and is retried. An honest busy campus reaches this only if EVERY
        poll of the bound sees some transaction with no start (round
        three's probe saw one in 27 of 358 polls at 50 ms, so every one of
        the bound's hundred polls is improbable, though possible); then a
        seat waits one retry, never a wrong answer."""
        from packages.spine import appeal
        r, polls, clock = self._at_the_bound("w8-churn", older=False,
                                             churn=True)
        self.assertGreaterEqual(clock.now, appeal.SETTLE_SECONDS,
                                "fixture: the wait did not reach its bound")
        self.assertGreater(len(polls), 1, "fixture: one poll only")
        self.assertEqual(len(set(polls)), len(polls),
                         "fixture: a poll saw the same transaction twice")
        self._refused_unread(r)

    def test_W8b_churning_with_an_older_transaction_in_flight_is_unsettled_at_the_bound(self):  # noqa: E501
        """With an older tracked transaction also in flight at the bound,
        `record_unsettled` wins: its words (a transaction that began
        before this appeal has not finished) are then true, and it carries
        the same `Retry-After`."""
        from packages.spine import appeal
        r, polls, clock = self._at_the_bound("w8b-churn-older", older=True,
                                             churn=True)
        self.assertGreaterEqual(clock.now, appeal.SETTLE_SECONDS,
                                "fixture: the wait did not reach its bound")
        self.assertEqual(len(set(polls)), len(polls),
                         "fixture: a poll saw the same transaction twice")
        self.assertEqual(r.status_code, 503, r.text)
        self.assertEqual(r.json()["detail"],
                         {"code": "record_unsettled", "message": UNSETTLED})
        self.assertEqual(r.headers.get("retry-after"),
                         str(int(appeal.SETTLE_SECONDS)))

    def test_W8c_the_same_transaction_with_no_start_refuses_before_the_bound(self):  # noqa: E501
        """The same transaction with no start still held, with an older
        transaction also in flight, never reaches the bound: the second
        poll that sees it refuses, `start_unread`, after one sleep."""
        r, polls, clock = self._at_the_bound("w8c-held-older", older=True,
                                             churn=False)
        self.assertEqual(len(polls), 2, "refused at its second sighting")
        self.assertEqual(polls[0], polls[1])
        self.assertEqual(clock.sleeps, 1)
        self._refused_unread(r)

    def test_W5_untracked_an_answered_or_unknown_appeal_keeps_its_reply(self):  # noqa: E501
        """The guard runs where the wait reads the record, after the appeal
        is found: an answered appeal is still 409 and an id this campus
        does not have is still the flat 404 (round one's P10)."""
        mine, aid = self._held("w5-replies")
        self.assertEqual(self._answer(OPS, aid).status_code, 200)
        self._untracked()
        self.assertEqual(self._answer(OPS, aid).status_code, 409)
        self.assertEqual(self._answer(OPS, str(uuid.uuid4())).status_code,
                         404)

