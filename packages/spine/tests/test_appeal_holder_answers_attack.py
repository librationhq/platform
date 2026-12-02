"""THE ATTACK ON #651 (only the seat that holds an appeal answers it, and that
seat is never one whose act she contests), round one, by a reviewer who
built none of it.

Every witness drives the public entries the change's own module drives: her
report and her contest (`POST /api/reports`, the contest with her receipt),
the console's routes in a signed-in fictional seat's session, and her page
(`GET /r/{receipt}`, holding only her receipt). Each state is held open by a
lock or an uncommitted transaction of the test's own, never by the
machine's speed. Every identity, campus, seat and endpoint here is fictional
(the fictional campus registry's seats; `example.edu`; `555-01xx`).
"""
import json
import os
import pathlib
import sys
import unittest
import uuid
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.tests import test_appeal_holder_answers as base  # noqa: E402

T1, PW, BOUND = base.T1, base.PW, base.BOUND
DEAN, OPS, OKAFOR = base.DEAN, base.OPS, base.OKAFOR


def _role_of(dsn):
    """Who a console connection opened on `dsn` is, on the class's own
    database (`_Campus` builds it): the role, superuser, bypasses RLS."""
    with base.psycopg.connect(dsn) as conn:
        return conn.execute(
            "SELECT current_user, r.rolsuper, r.rolbypassrls FROM pg_roles r "
            "WHERE r.rolname = current_user").fetchone()


class LateAct(base._Campus):
    """The time edge: an act on her card whose transaction began before her
    contest and commits only after the seat answered it."""

    def _seat_client(self, handle):
        client = base._client()
        self.addCleanup(client.close)
        r = client.post("/api/console/session/login",
                        json={"handle": handle, "password": PW})
        self.assertEqual(r.status_code, 200, r.text)
        return client

    def _settled(self, thread, waiters):
        """Until `thread` has returned or `waiters` sessions wait on a lock
        (bounded): a held lock, never the machine's speed."""
        deadline = base.time.monotonic() + BOUND
        while base.time.monotonic() < deadline:
            if not thread.is_alive():
                return
            if self.conn.execute(
                    "SELECT count(*) FROM pg_stat_activity WHERE "
                    "wait_event_type = 'Lock' AND pid <> pg_backend_pid()"
                    ).fetchone()[0] >= waiters:
                return
            base.time.sleep(0.05)
        raise AssertionError("fixture: neither returned nor waited")

    def test_K1_a_seat_s_act_begun_before_her_contest_and_committed_after_its_answer(self):  # noqa: E501
        """The journey's worst case, by a race the change does not close.
        ops-lead is the on-call. It closes her report as not the campus's
        (`POST /cards/{id}/not-campus`); that transaction BEGINS, and then
        waits on her card's row lock (held here by the test's own
        transaction, as any act on the card holds it). She contests her
        report meanwhile: the close is not committed, so her contest is
        routed to ops-lead, who answers it (200). The close then commits,
        staged at its transaction's start, before her contest opened.

        The record now shows what the change exists to prevent: the seat
        that closed her report as not the campus's, before she contested,
        sealed the answer to her contest. By the change's own reading of
        the record (`appeal._contests`, as of her appeal's opening),
        ops-lead is a seat she contests, and ops-lead answered her."""
        from packages.spine import appeal
        self._on_call(OPS)
        mine = self._report("k1-late-close")
        card = mine["card_id"]
        # the test's own lock on her card's row, of the strength the
        # statespec engine takes (`route/apply.py`); her contest's own
        # writes take only the key-share lock a foreign key takes
        lock = self._connection(autocommit=False)
        lock.execute("SELECT 1 FROM spine.cards WHERE tenant_id = %s AND "
                     "card_id = %s FOR NO KEY UPDATE", (T1, card))
        closer = self._seat_client(OPS)
        t_close, b_close = base._run(lambda: closer.post(
            f"/api/console/cards/{card}/not-campus",
            json={"reason": "Fictional: the lights are the city's."}))
        base._waiters(self.conn, 1)            # the close has begun, waiting
        # she contests meanwhile (in a thread of its own, so a cure that
        # makes her contest wait for her card cannot hang the test)
        t_her, b_her = base._run(lambda: self._contest(mine))
        self._settled(t_her, 2)
        t_ans = None
        if not t_her.is_alive():
            aid = base._result(self, t_her, b_her)["appeal_id"]
            answerer = self._seat_client(OPS)
            t_ans, b_ans = base._run(lambda: answerer.post(
                f"/api/console/appeals/{aid}/answer",
                json={"outcome": "correctly_not_covered",
                      "reason": "Fictional: the lights are the city's."}))
            self._settled(t_ans, 2)
        lock.commit()
        closed = base._result(self, t_close, b_close)
        if t_ans is not None:
            answered = base._result(self, t_ans, b_ans)
        else:
            aid = base._result(self, t_her, b_her)["appeal_id"]
            answered = self._answer(OPS, aid, "correctly_not_covered")
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (T1,))
            cur.execute("SELECT created_at, answered_by FROM spine.appeals "
                        "WHERE tenant_id = %s AND appeal_id = %s", (T1, aid))
            since, answered_by = cur.fetchone()
            contested = appeal._contests(cur, T1, card, since, OPS)
        self.assertFalse(
            contested and answered_by == OPS,
            "the seat whose act stands on her report before her contest "
            f"answered it: close {closed.status_code}, answer "
            f"{answered.status_code} {answered.text}; the record reads "
            f"{OPS} contested on her card as of her contest, and her "
            f"contest answered by {answered_by}")


class EveryRefusalAsTheAppRole(base._Campus):
    """Every refusal, through the console's routes on the application's own
    database role (`spine_app`: NOSUPERUSER, NOBYPASSRLS), and every table
    of the schema counted before and after: nothing written anywhere, her
    page byte for byte the same, and no refusal or listing showing who
    asked. Then the lawful take-over and answer on the same role."""

    def _app_dsn(self):
        """A login for the application's own role on this test database
        only (as `test_appeal_clock._app_login` does), taken away after."""
        self._q("ALTER ROLE spine_app LOGIN PASSWORD 'holder-attack-test'")
        self.addCleanup(self._q, "ALTER ROLE spine_app NOLOGIN PASSWORD NULL")
        return (f"postgresql://spine_app:holder-attack-test@127.0.0.1:"
                f"{base.db_util.PORT}/postgres")

    def _every_table(self):
        names = [n for (n,) in self._q(
            "SELECT c.relname FROM pg_class c WHERE c.relnamespace = "
            "'spine'::regnamespace AND c.relkind IN ('r', 'p') "
            "ORDER BY c.relname")]
        return {n: self._q(f"SELECT count(*) FROM spine.{n}")[0][0]
                for n in names}

    def _client_as(self, handle):
        client = base._client()
        self.addCleanup(client.close)
        r = client.post("/api/console/session/login",
                        json={"handle": handle, "password": PW})
        self.assertEqual(r.status_code, 200, r.text)
        return client

    def test_K2_every_refusal_writes_nothing_anywhere_on_the_app_role(self):
        from packages.spine import escalation
        self._on_call(DEAN)
        who = "k2-who-asked"
        mine = self._report(who)
        self._not_campus(DEAN, mine["card_id"])
        aid = self._contest(mine)["appeal_id"]
        self.assertEqual(self._row(aid)[:2], ("routed", OKAFOR))
        # a question with no object, held by the on-call (dean-rivera), and
        # a card dean-rivera answered the clock on (a row-only act) before
        # she asked
        clocked = self._report("k2-clocked")
        with self.conn.transaction(), self.conn.cursor() as cur:
            task = escalation.open_task(cur, tenant_id=T1,
                                        card_id=clocked["card_id"],
                                        kind="card_waiting_owner_assigned")
        r = self._as(DEAN, "POST", f"/api/console/stale/{task}/resolve",
                     {"reason": "Fictional: the owner has it."})
        self.assertEqual(r.status_code, 200, r.text)
        asked = self._ask("k2-asker")
        qid = asked["appeal_id"]
        self.assertEqual(self._row(qid)[:2], ("routed", DEAN))
        # a real card of another fictional campus
        os.environ["SPINE_TENANT_ID"] = base.FAR
        try:
            far_card = self._report("k2-far")["card_id"]
        finally:
            os.environ["SPINE_TENANT_ID"] = T1
        self.enterContext(mock.patch.dict(
            os.environ, {"SPINE_DATABASE_URL": self._app_dsn()}))
        self.assertEqual(_role_of(os.environ["SPINE_DATABASE_URL"]),
                         ("spine_app", False, False),
                         "fixture: not the app's role")
        seats = {h: self._client_as(h) for h in
                 (DEAN, OPS, OKAFOR, "shield-officer")}
        page, qpage = (self._her_page(mine["receipt"]),
                       self._her_page(asked["receipt"]))
        before = self._every_table()
        answer = {"outcome": "covered", "reason": base.REASON}
        take = {"reason": base.TAKE}
        refusals = [
            (DEAN, f"{aid}/answer", answer, 403, "contested"),
            (OPS, f"{aid}/answer", answer, 403, "not_yours"),
            (DEAN, f"{aid}/take-over", take, 403, "contested"),
            (OKAFOR, f"{aid}/take-over", take, 409, "already_yours"),
            ("shield-officer", f"{aid}/answer", answer, 403, "shield_seat"),
            ("shield-officer", f"{aid}/take-over", take, 403,
             "shield_seat"),
            (OPS, f"{aid}/take-over", {"reason": " ​ "}, 422, None),
            (OPS, f"{aid}/take-over", {"reason": base.TAKE, "to": OPS},
             422, None),
            (OPS, f"{uuid.uuid4()}/take-over", take, 404, None),
            (OKAFOR, f"{aid}/answer",
             {**answer, "checked_cards": [mine["card_id"]]}, 409, None),
            (DEAN, f"{qid}/answer", answer, 409, None),
            (DEAN, f"{qid}/answer",
             {**answer, "checked_cards": [str(uuid.uuid4())]}, 409, None),
            (DEAN, f"{qid}/answer",
             {**answer, "checked_cards": [far_card]}, 409, None),
            (DEAN, f"{qid}/answer",
             {**answer, "checked_cards": [mine["card_id"], far_card]}, 409,
             None),
            (DEAN, f"{qid}/answer",
             {**answer, "checked_cards": [mine["card_id"]] * 2}, 409, None),
            (DEAN, f"{qid}/answer",
             {**answer, "checked_cards": [clocked["card_id"]]}, 403,
             "contested_on_a_named_card"),
            (OKAFOR, f"{qid}/answer", {**answer, "checked_cards": []}, 403,
             "not_yours"),
        ]
        texts = []
        for handle, path, body, status, code in refusals:
            with self.subTest(handle=handle, path=path.split("/")[-1],
                              code=code, status=status):
                r = seats[handle].post(f"/api/console/appeals/{path}",
                                       json=body)
                texts.append(r.text)
                self.assertEqual(r.status_code, status, r.text)
                if code is not None:
                    self.assertEqual(r.json()["detail"]["code"], code,
                                     r.text)
                after = self._every_table()
                self.assertEqual(
                    {k: (before[k], after[k]) for k in before
                     if before[k] != after.get(k)}, {},
                    "a refusal wrote")
        for handle in seats:
            texts.append(seats[handle].get("/api/console/appeals").text)
        for text in texts:
            self.assertNotIn(who, text, "a refusal or listing shows who "
                                        "asked")
        self.assertEqual((self._her_page(mine["receipt"]),
                          self._her_page(asked["receipt"])), (page, qpage),
                         "her page moved on a refusal")
        # the lawful acts, on the same role
        r = seats[OPS].post(f"/api/console/appeals/{aid}/take-over",
                            json=take)
        self.assertEqual(r.status_code, 200, r.text)
        r = seats[OPS].post(f"/api/console/appeals/{aid}/answer",
                            json={**answer, "outcome": "should_have_been"})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(self._row(aid), ("answered", OPS,
                                          "should_have_been", OPS))
        r = seats[DEAN].post(f"/api/console/appeals/{qid}/answer",
                             json={**answer, "checked_cards": []})
        self.assertEqual(r.status_code, 200, r.text)


class HerNextContest(base._Campus):
    """Her contest after the holder's own act on her report."""

    @unittest.expectedFailure
    def test_K5_her_contest_of_the_holder_s_own_close_is_answered_by_the_holder(self):  # noqa: E501
        """OPEN (there before this change, which neither touches the
        identity collapse nor makes this reachable: on its base any seat
        answered). ops-lead is the on-call and holds her first contest. It
        then closes her report as not the campus's. She contests again, in
        other words, about that close: canon's identity collapse folds her
        new contest into her open one (`open_appeal`'s identity leg; her new
        words are not kept), and ops-lead, whose close came after the first
        contest opened, is not contested on it and answers it. She is
        answered by the seat whose act she contests.
        EXPECTED_FAILURE: #809, her contest that arrives after the holder's own act on her report is held and answered by a seat other than that holder (or opens its own appeal routed past it)
        EXPECTED_FAILURE_PATH: packages/spine/appeal.py
        """
        self._on_call(OPS)
        mine = self._report("k5-collapse")
        first = self._contest(mine, "Nobody told me about the outage.")
        self.assertEqual(self._row(first["appeal_id"])[:2], ("routed", OPS))
        self._not_campus(OPS, mine["card_id"])
        second = self._contest(mine, "Closing my report as not the "
                                     "campus's is wrong.")
        r = self._answer(OPS, second["appeal_id"], "correctly_not_covered")
        self.assertNotEqual(
            r.status_code, 200,
            "the seat whose close she contested answered her contest of it "
            "(folded into her first: "
            f"{second['appeal_id'] == first['appeal_id']}): "
            f"{r.text}")


class HerPageWhenTheHolderLeft(base._Campus):
    """Her page's one line about who holds her contest, read while the seat
    that holds it has left the directory."""

    # (#651 round three, D3: ~~@unittest.expectedFailure~~ and the mark's
    # three lines below removed: her page reads a contest whose holder has
    # left as held by nobody, so it passes plainly)
    def test_K7_her_page_says_a_named_human_holds_it_after_that_seat_left(self):  # noqa: E501
        """OPEN (there before this change, which does not touch her page:
        on its base the same row read the same way). ops-lead holds her
        contest, then leaves (its seat disabled, as journey 2 marks a seat
        that left). The seat's own clock read says nobody holds it
        (`GET /api/console/stale`, `held_by` null, #634), and since this
        change nobody can answer it until another seat takes it over; her
        page still tells her "A named human holds that."
        """
        self._on_call(OPS)
        mine = self._report("k7-left")
        aid = self._contest(mine)["appeal_id"]
        self.assertEqual(self._row(aid)[:2], ("routed", OPS))
        self._q("UPDATE spine.operators SET active = false WHERE "
                "tenant_id = %s AND handle = %s", T1, OPS)
        self.addCleanup(self._q, "UPDATE spine.operators SET active = true "
                        "WHERE tenant_id = %s AND handle = %s", T1, OPS)
        page = self._her_page(mine["receipt"])
        self.assertNotIn(base.HELD, page,
                         "her page says a named human holds her contest; the "
                         "seat that holds it has left and cannot answer it")
        self.assertIn(base.UNHELD, page)


class AheadOfTheClock(base._Campus):
    """The lock-order cure's `GREATEST(clock, newest staged for that
    appeal)` (round two's D2) against one staged moment ahead of the
    database's clock."""

    # (#651 round three, D2: ~~@unittest.expectedFailure~~ and the mark's two
    # lines below removed: "before her appeal" is read by the record's own
    # sequence as well as by the moment, so it passes plainly)
    def test_K6_one_moment_ahead_of_the_clock_frees_the_seat_that_answered_her_first_contest(self):  # noqa: E501
        """OPEN (under a condition nobody has said we support: a staged
        moment ahead of the database's clock, as a clock that ran ahead and
        stepped back leaves; the cure's own docstring names a clock that
        steps back). One of her first contest's staged rows carries a moment
        a day ahead. Every later take-over and answer of that contest is
        dragged to that moment (`_stage_under_the_lock`), so when she
        contests again, dean-rivera, which took her first contest over and
        answered it, reads as acting AFTER her second contest opened: not
        contested, it holds her second contest and answers it. The issue
        lists "the seat that answered an earlier contest of the same
        report" as contested.
        """
        self._on_call(OPS)
        mine = self._report("k6-ahead")
        card = mine["card_id"]
        first = self._contest(mine, "The first look was wrong.")["appeal_id"]
        # FIXTURE: one row of her first contest staged a day ahead of the
        # clock, in the shape the appeal clock stages its seal
        # (`escalation.sweep_appeal_clocks`), by the owner as a clock that
        # ran ahead would have left it
        self._q("INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload, created_at) VALUES (%s, %s, "
                "'report.stale_escalated', %s, now() + interval '1 day')",
                T1, card, json.dumps({
                    "kind": "appeal_unanswered", "appeal_id": first,
                    "clock_minutes": 60, "clock_version": "fictional",
                    "routed_to": OPS,
                    "_actor": {"type": "system_job",
                               "ref": "escalation.sweep"}}))
        self.assertEqual(self._take(DEAN, first).status_code, 200)
        self.assertEqual(self._answer(DEAN, first).status_code, 200)
        # the order past dean-rivera: the on-call and the campus-wide
        # on-call role have their own acts on her card
        self._not_campus(OPS, card)
        self._stage_act(card, "notice.approved",
                        {"notice_id": str(uuid.uuid4())},
                        {"type": "human", "ref": OKAFOR})
        again = self._contest(mine, "And the second look too.")["appeal_id"]
        self.assertNotEqual(again, first)
        held = self._row(again)[1]
        r = self._answer(DEAN, again)
        self.assertFalse(
            held == DEAN or r.status_code == 200,
            f"the seat that answered her first contest holds ({held}) or "
            f"answers ({r.status_code}) her second")


class RoundTwo(base._Campus):
    """Round two of the attack: the cure's holder rule and its wait."""

    def _contest_reply(self, mine, words):
        """Her contest through the door with her receipt; the door's own
        reply (its `words` are what her report page shows her at once)."""
        self.client.cookies.clear()
        r = self.client.post("/api/reports", json={
            "content_text": words, "appeal": {"receipt": mine["receipt"]}})
        self.assertEqual(r.status_code, 200, r.text)
        return r.json()

    # (#651 round four, E4: ~~@unittest.expectedFailure~~ and the mark's
    # three lines below removed: the door's reply reads the holder rule)
    def test_K8_the_door_s_reply_to_a_folded_contest_says_a_departed_seat_holds_it(self):  # noqa: E501
        """OPEN (there before this change: the door's reply read the row's
        seat before it, and the cure moved her page, the seats' list and
        the refusals to the holder rule but not this reply). ops-lead holds
        her contest and then leaves (its seat disabled). She contests again
        from the same receipt, in calm words, inside the burst: canon's
        identity collapse folds it into her open contest, and the door's
        reply says "A named human holds that." (`open_appeal` returns the
        row's `routed_to` for a collapse, read by `api/app.py`'s reply),
        while her page, read the next moment, says only "You said this was
        wrong." Two member surfaces disagree, and the reply is untrue.
        """
        self._on_call(OPS)
        mine = self._report("k8-folded")
        first = self._contest_reply(mine, "Nobody told me about it.")
        self.assertEqual(first["words"], base.HELD)
        self._q("UPDATE spine.operators SET active = false WHERE "
                "tenant_id = %s AND handle = %s", T1, OPS)
        self.addCleanup(self._q, "UPDATE spine.operators SET active = true "
                        "WHERE tenant_id = %s AND handle = %s", T1, OPS)
        again = self._contest_reply(mine, "Still nobody has told me.")
        self.assertEqual(again["appeal_id"], first["appeal_id"],
                         "fixture: her second contest was not folded")
        page = self._her_page(mine["receipt"])
        self.assertNotIn(base.HELD, page, "fixture: her page reads HELD")
        self.assertEqual(again["words"], base.UNHELD,
                         "the door told her a named human holds her contest; "
                         "its seat has left and her page says nobody does")

    def test_K10_a_seat_whose_act_the_record_dates_after_her_contest_is_barred_and_she_has_nobody(self):  # noqa: E501
        """The cure's sequence leg (round three's D2) against the supported
        way of running: two contests at once on one campus. On the campus
        one human deep (its one seat is its on-call), her contest's
        transaction begins and waits on the campus's appeal lock, held here
        by the test's own transaction exactly as another contest's opening
        holds it (`open_appeal`'s advisory lock). Meanwhile the one seat
        closes her report as not the campus's; that act's transaction
        begins after hers, so the record dates it AFTER her contest, and
        the export seals it after her contest. Her contest then routes:
        the close is visible, and the sequence leg counts every visible act
        as before her (`_BEFORE_ANY_SEQ`), so the one seat is skipped and
        nobody holds her contest; at the answer the sequence leg counts the
        close again (staged before her contest's own row), so the one seat
        is refused as contested, told its act stands on the report she
        contests, and cannot take it over. The issue: a seat whose only acts
        on the card come after her appeal opened is not contested. She is
        left with nobody who can answer."""
        os.environ["SPINE_TENANT_ID"] = base.SOLO
        self.addCleanup(os.environ.__setitem__, "SPINE_TENANT_ID", T1)
        mine = self._report("k10-two-at-once")
        lock = self._connection(autocommit=False)
        lock.execute("SELECT pg_advisory_xact_lock(hashtext(%s))",
                     (f"{base.SOLO}:appeal",))
        her = base._client()
        self.addCleanup(her.close)
        t, box = base._run(lambda: her.post("/api/reports", json={
            "content_text": "Nobody told me about the outage.",
            "appeal": {"receipt": mine["receipt"]}}))
        base._waiters(self.conn, 1)     # her contest has begun, waiting
        self._not_campus(base.LONE, mine["card_id"])
        lock.commit()
        r = base._result(self, t, box)
        self.assertEqual(r.status_code, 200, r.text)
        aid = r.json()["appeal_id"]
        [(after,)] = self._q(
            "SELECT s.created_at > a.created_at FROM spine.event_staging s, "
            "spine.appeals a WHERE s.tenant_id = %s AND s.card_id = %s "
            "AND s.literal = 'report.dispositioned' AND a.appeal_id = %s",
            base.SOLO, mine["card_id"], aid, tenant=base.SOLO)
        self.assertTrue(after, "fixture: the close is not dated after her "
                               "contest")
        # the sealed record a stranger reads: the close after her contest
        self._fold(base.SOLO)
        [(sealed_after,)] = self._q(
            "SELECT d.seq > o.seq FROM spine.events d, spine.events o "
            "WHERE d.tenant_id = %s AND d.card_id = %s "
            "AND d.literal = 'report.dispositioned' AND o.tenant_id = %s "
            "AND o.literal = 'appeal.opened' AND o.payload->>'appeal_id' = %s",
            base.SOLO, mine["card_id"], base.SOLO, aid, tenant=base.SOLO)
        self.assertTrue(sealed_after, "fixture: the chain seals the close "
                                      "before her contest")
        held = self._row(aid, base.SOLO)[:2]
        answered = self._answer(base.LONE, aid)
        took = self._take(base.LONE, aid)
        self.assertTrue(
            held == ("routed", base.LONE) or answered.status_code == 200
            or took.status_code == 200,
            "the campus's one seat, whose only act the record dates after "
            f"her contest, does not hold it ({held}) and is refused its "
            f"answer ({answered.status_code} {answered.text}) and its "
            f"take-over ({took.status_code}): nobody can answer her")

    # (#651 round four, E5: ~~@unittest.expectedFailure~~ and the mark's two
    # lines below removed: the refusal names its own cause, so this
    # assertion passes plainly. What #814 owns, the wait's database-wide
    # scope and that no operator is told a session holds every campus's
    # contests, has no assertion here.)
    def test_K9_another_campus_s_open_transaction_refuses_her_holder_with_a_sentence_about_her_report(self):  # noqa: E501
        """OPEN (under a condition nobody has said we support: a session
        left inside a transaction, here one of ANOTHER fictional campus,
        that has read and written nothing of hers). The cure's wait
        (`appeal._settle`) waits for every transaction of the database that
        began before her contest, of any campus. While one stays open, her
        holder's answer and every take-over are refused 503 `card_busy`,
        whose sentence says "An act on the report this appeal concerns is
        still being written": untrue of the state it is shown for, since
        nothing on her report is being written. Her clock still runs and
        escalates (#634); nobody is told that a session holds every campus's
        contests.
        """
        from packages.spine import worker
        self._on_call(OPS)
        mine = self._report("k9-elsewhere")
        # another fictional campus's session opens a transaction, reads its
        # own campus only, and stays open (an abandoned session's shape)
        far = self._connection(autocommit=False)
        far.execute("SELECT set_config('app.tenant_id', %s, false)",
                    (base.FAR,))
        far.execute("SELECT count(*) FROM spine.cards WHERE tenant_id = %s",
                    (base.FAR,))
        aid = self._contest(mine)["appeal_id"]
        self.assertEqual(self._row(aid)[:2], ("routed", OPS))
        before, page = self._written(), self._her_page(mine["receipt"])
        r = self._answer(OPS, aid)
        took = self._take(OKAFOR, aid)
        self.assertEqual(self._written(), before, "a busy refusal wrote")
        self.assertEqual(self._her_page(mine["receipt"]), page)
        # her clock still runs out and escalates while the session is open
        self._q("UPDATE spine.appeal_clocks SET started_at = started_at - "
                "interval '300 minutes' WHERE tenant_id = %s AND "
                "appeal_id = %s", T1, aid)
        worker.beat(self.conn, tenant_id=T1, adapter=base.FakeWire(),
                    window_at=lambda now: "after_hours")
        [(escalated,)] = self._q(
            "SELECT escalated_at FROM spine.appeal_clocks WHERE "
            "tenant_id = %s AND appeal_id = %s", T1, aid)
        self.assertIsNotNone(escalated, "her clock stopped")
        far.rollback()
        self.assertEqual(self._answer(OPS, aid).status_code, 200,
                         "fixture: the holder could not answer at all")
        for refused in (r, took):
            self.assertFalse(
                refused.status_code == 503
                and "the report this appeal concerns" in refused.text,
                "a transaction of another campus that touched nothing of hers "
                f"refused her holder, saying an act on her report is being "
                f"written: {refused.status_code} {refused.text}")


class RoundThree(base._Campus):
    """Round three of the attack: the record's one order (round four's E1,
    E2), driven by the product's own routes on the campus one human deep
    (its one seat is its on-call), each state held by a lock or an open
    transaction of the test's own, never by speed."""

    def _solo(self):
        os.environ["SPINE_TENANT_ID"] = base.SOLO
        self.addCleanup(os.environ.__setitem__, "SPINE_TENANT_ID", T1)
        return base.SOLO

    def _sealed_before(self, card, literal, aid, tenant):
        """After one fold, whether the chain a stranger reads seals the act
        `literal` on `card` before her contest's opening."""
        self._fold(tenant)
        [(before,)] = self._q(
            "SELECT x.seq < o.seq FROM spine.events x, spine.events o "
            "WHERE x.tenant_id = %s AND x.card_id = %s AND x.literal = %s "
            "AND o.tenant_id = %s AND o.literal = 'appeal.opened' "
            "AND o.payload->>'appeal_id' = %s",
            tenant, card, literal, tenant, aid, tenant=tenant)
        return before

    def _seat_client(self, handle):
        client = base._client()
        self.addCleanup(client.close)
        r = client.post("/api/console/session/login",
                        json={"handle": handle, "password": PW})
        self.assertEqual(r.status_code, 200, r.text)
        return client

    def test_K10b_the_one_seat_s_close_begun_before_her_contest_bars_it_and_nobody_answers_by_its_wait(self):  # noqa: E501
        """Cell: the act's transaction BEGAN before hers, staged AFTER her
        contest's row, committed AFTER the one seat's answer was tried, its
        writer HOLDS her card (the not-campus close), ONE seat. The answer
        waits and is refused `record_unsettled` while the close is in
        flight, writing nothing; once the close lands, the seat is refused
        as contested. The chain seals the close before her contest. Never
        the forbidden pair; nobody else exists (the issue's "nobody else")."""
        solo = self._solo()
        mine = self._report("k10b-begun-before")
        card = mine["card_id"]
        lock = self._connection(autocommit=False)
        lock.execute("SELECT set_config('app.tenant_id', %s, false)", (solo,))
        lock.execute("SELECT 1 FROM spine.cards WHERE tenant_id = %s AND "
                     "card_id = %s FOR NO KEY UPDATE", (solo, card))
        closer = self._seat_client(base.LONE)
        t, box = base._run(lambda: closer.post(
            f"/api/console/cards/{card}/not-campus",
            json={"reason": "Fictional: the lights are the city's."}))
        base._waiters(self.conn, 1)            # the close has begun
        aid = self._contest(mine)["appeal_id"]
        self.assertEqual(self._row(aid, solo)[:2], ("routed", base.LONE))
        before = self._written(solo)
        r = self._answer(base.LONE, aid)
        self.assertEqual((r.status_code, r.json()["detail"]["code"]),
                         (503, "record_unsettled"), r.text)
        self.assertEqual(self._written(solo), before, "a busy refusal wrote")
        lock.commit()
        self.assertEqual(base._result(self, t, box).status_code, 200)
        self._refused(self._answer(base.LONE, aid), 403, "contested",
                      base.LONE, False)
        self.assertTrue(self._sealed_before(card, "report.dispositioned",
                                            aid, solo))
        self.assertEqual(self._staged(aid, "appeal.answered", solo), [])

    def test_K10c_the_one_seat_s_page_acknowledgment_during_her_contest_leaves_it_her_holder(self):  # noqa: E501
        """Cell: the act's transaction began AFTER hers, staged BEFORE her
        contest's row, committed BEFORE routing, its writer FREE of her card
        (the page acknowledgment), ONE seat. Her contest waits on the
        campus's appeal lock (held by the test as another contest's opening
        holds it) while the seat acknowledges a page on her card. By the
        record the acknowledgment is after her contest: the seat holds her
        contest and answers it, and the chain seals the acknowledgment after
        her contest. FIXTURE for the machine's half: the page written by
        `paging._page`, the lane's one writer."""
        from packages.spine import paging
        solo = self._solo()
        mine = self._report("k10c-acknowledged")
        card = mine["card_id"]
        pager = self._connection()
        pager.execute("SELECT set_config('app.tenant_id', %s, false)", (solo,))
        self.assertEqual(paging._page(
            pager, tenant_id=solo, subject_kind="escalation_task",
            subject_id=str(uuid.uuid4()), card_id=card, contact_ref=base.LONE,
            channel="sms", ack_minutes=15, extra={}), 1)
        [(page_id,)] = self._q("SELECT page_id::text FROM spine.pages WHERE "
                               "tenant_id = %s AND card_id = %s", solo, card,
                               tenant=solo)
        lock = self._connection(autocommit=False)
        lock.execute("SELECT pg_advisory_xact_lock(hashtext(%s))",
                     (f"{solo}:appeal",))
        her = base._client()
        self.addCleanup(her.close)
        t, box = base._run(lambda: her.post("/api/reports", json={
            "content_text": "Nobody told me about the outage.",
            "appeal": {"receipt": mine["receipt"]}}))
        base._waiters(self.conn, 1)
        r = self._as(base.LONE, "POST", f"/api/console/pages/{page_id}/"
                     "acknowledge", {})
        self.assertEqual(r.status_code, 200, r.text)
        lock.commit()
        aid = base._result(self, t, box).json()["appeal_id"]
        self.assertEqual(self._row(aid, solo)[:2], ("routed", base.LONE))
        self.assertEqual(self._answer(base.LONE, aid).status_code, 200)
        self.assertFalse(self._sealed_before(card, "page.acknowledged",
                                             aid, solo))

    def test_K10d_the_one_seat_s_clock_answer_begun_before_her_contest_is_counted_after_its_wait(self):  # noqa: E501
        """Cell: an act recorded on a ROW alone (the clock answered on her
        card, `POST /stale/{task}/resolve`), its transaction BEGUN before
        hers, held at its last step (the card's row it clears) until AFTER
        the seat's answer was tried, ONE seat. The answer is refused
        `record_unsettled` while it is in flight; once it lands, dated
        before her contest, the seat is refused as contested."""
        from packages.spine import escalation
        solo = self._solo()
        mine = self._report("k10d-clock")
        card = mine["card_id"]
        opener = self._connection()
        opener.execute("SELECT set_config('app.tenant_id', %s, false)",
                       (solo,))
        with opener.transaction(), opener.cursor() as cur:
            task = escalation.open_task(cur, tenant_id=solo, card_id=card,
                                        kind="card_waiting_owner_assigned")
        lock = self._connection(autocommit=False)
        lock.execute("SELECT set_config('app.tenant_id', %s, false)", (solo,))
        lock.execute("SELECT 1 FROM spine.cards WHERE tenant_id = %s AND "
                     "card_id = %s FOR NO KEY UPDATE", (solo, card))
        resolver = self._seat_client(base.LONE)
        t, box = base._run(lambda: resolver.post(
            f"/api/console/stale/{task}/resolve",
            json={"reason": "Fictional: the owner has it."}))
        base._waiters(self.conn, 1)
        aid = self._contest(mine)["appeal_id"]
        self.assertEqual(self._row(aid, solo)[:2], ("routed", base.LONE))
        r = self._answer(base.LONE, aid)
        self.assertEqual((r.status_code, r.json()["detail"]["code"]),
                         (503, "record_unsettled"), r.text)
        lock.commit()
        self.assertEqual(base._result(self, t, box).status_code, 200)
        self._refused(self._answer(base.LONE, aid), 403, "contested",
                      base.LONE, False)

    def test_K10e_an_act_tied_with_her_contest_s_moment_is_read_in_the_fold_s_order(self):  # noqa: E501
        """The boundary: an act with the SAME recorded moment as her
        contest, on either side of her contest's own sequence. FIXTURE: the
        two rows written by the owner with her appeal's own moment (no lock
        can make two transactions start in one microsecond). The reading
        and the chain must agree: the one staged after her (a higher
        sequence) is after her and its seat is not contested; the one given
        a lower sequence is before her and its seat is contested."""
        from packages.spine import appeal
        self._on_call(OPS)
        mine = self._report("k10e-tie")
        card = mine["card_id"]
        aid = self._contest(mine)["appeal_id"]
        [(since, her_seq)] = self._q(
            "SELECT a.created_at, o.staging_seq FROM spine.appeals a, "
            "spine.event_staging o WHERE a.appeal_id = %s AND o.literal = "
            "'appeal.opened' AND o.payload->>'appeal_id' = %s", aid, aid)
        self._q("INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload, created_at) VALUES (%s, %s, "
                "'notice.approved', %s, %s)", T1, card, json.dumps({
                    "notice_id": str(uuid.uuid4()),
                    "_actor": {"type": "human", "ref": OKAFOR}}), since)
        # (`staging_seq` is an order, not a key: 0096 makes it no unique)
        self._q("INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload, created_at, staging_seq) VALUES (%s, %s, "
                "'notice.approved', %s, %s, %s)", T1, card, json.dumps({
                    "notice_id": str(uuid.uuid4()),
                    "_actor": {"type": "human", "ref": DEAN}}), since,
                her_seq - 1)
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (T1,))
            read = {h: appeal._contests(cur, T1, card, since, h, aid)
                    for h in (OKAFOR, DEAN)}
        self._fold()
        chain = dict(self._q(
            "SELECT x.actor_ref, x.seq < o.seq FROM spine.events x, "
            "spine.events o WHERE x.tenant_id = %s AND x.card_id = %s "
            "AND x.literal = 'notice.approved' AND o.literal = "
            "'appeal.opened' AND o.payload->>'appeal_id' = %s", T1, card,
            aid))
        self.assertEqual(read, {OKAFOR: False, DEAN: True})
        self.assertEqual(read, chain, "the reading and the chain disagree")

    # (#814's listing, 814.1 L: K11 is re-aimed to its told branch, what an
    # operator is told beside her listed contest; its wait assertion moves,
    # unchanged, to K11w below, which keeps the half #814 still owns.)
    def test_K11_another_campus_s_open_transaction_is_shown_beside_her_contest(self):  # noqa: E501
        """#814's told branch, as the listing (814.1 L) shows it. K11's own
        state: a session of another fictional campus left inside a
        transaction that has read nothing of hers and written nothing.
        Beside her listed contest, the console's read of her campus's open
        contests (`GET /api/console/appeals`, as her holder) shows what
        holds it, in facts only: the session; since when its transaction
        began; that it has written nothing yet, never that ending it loses
        nothing; that it is idle; that nothing waits behind it; that it
        uses the product's own login; each in the module's declared words,
        filled with those facts, under the DRAFT mark. Her contest is
        unchanged; nothing of the far campus shows (its last statement
        carries the far campus's fixture values as literals, sent with no
        parameters, so a leak of the session's statement fails here); and
        once its transaction ends, the cause is no longer shown.
        """
        import datetime
        import string

        from packages.spine import appeal, ride_back
        self._on_call(OPS)
        mine = self._report("k11-shown")
        far = self._connection(autocommit=False)
        far.execute("SELECT set_config('app.tenant_id', %s, false)",
                    (base.FAR,))
        [(began,)] = far.execute("SELECT now()").fetchall()
        far.execute(            # no parameters: its text holds the literals
            "SELECT count(*) FROM spine.cards c JOIN spine.tenants t ON "
            f"t.tenant_id = c.tenant_id WHERE c.tenant_id = '{base.FAR}' "
            "AND t.slug = 'appeal-far' "
            "AND t.display_name = 'Appeal Far College'")
        aid = self._contest(mine)["appeal_id"]
        written = self._written()

        def listed():
            r = self._as(OPS, "GET", "/api/console/appeals")
            self.assertEqual(r.status_code, 200, r.text)
            hers = [a for a in r.json()["appeals"] if a["appeal_id"] == aid]
            self.assertEqual(len(hers), 1, "fixture: her contest is not "
                                           "listed once")
            return r.text, hers[0]

        text, item = listed()
        self.assertIn("what_holds_it", item,
                      "the cause is not shown beside her listed contest")
        holds = item["what_holds_it"]
        self.assertIs(holds.get("read"), True,
                      f"the sessions were not read: {holds}")
        shown = [s for s in holds.get("sessions") or []
                 if s.get("pid") == far.info.backend_pid]
        self.assertEqual(len(shown), 1, "the session that holds her contest "
                                        f"is not shown once: {holds}")
        [held] = shown
        self.assertEqual(
            {k: held.get(k) for k in ("by_the_wait", "written", "activity",
                                      "waited_on_by", "login")},
            {"by_the_wait": True, "written": "nothing_yet",
             "activity": "idle", "waited_on_by": [], "login": "same"},
            "the facts shown are not the session's")
        try:
            since = datetime.datetime.fromisoformat(
                held.get("transaction_started_at"))
        except (TypeError, ValueError):
            since = None
        self.assertEqual(since, began, "not when its transaction began: "
                                       f"{held.get('transaction_started_at')}")
        words = getattr(appeal, "WHAT_HOLDS_IT_WORDS", None)
        said = ("id", "holds", "nothing_yet", "idle", "behind_none",
                "login_same", "head")
        self.assertIsInstance(words, dict, "the module declares no words "
                                           "for what holds her contest")
        self.assertLessEqual(set(said), set(words), "the module's words lack "
                                                    "a fact shown")
        facts = {k: v for k, v in held.items() if k not in ("words", "mark")}
        for key in said:
            named = {f for _, f, _, _ in string.Formatter().parse(words[key])
                     if f}
            self.assertLessEqual(named, set(facts), f"{key}: its words name "
                                                    "what the session lacks")
        self.assertEqual(held.get("words"),
                         {k: words[k].format(**facts) for k in said},
                         "not the module's words, filled with its facts, "
                         "whole")
        self.assertEqual(held.get("mark"), ride_back.DRAFT_MARK,
                         "the words are not under the DRAFT mark")
        for literal in (base.FAR, "appeal-far", "Appeal Far College"):
            self.assertNotIn(literal.lower(), text.lower(),
                             "the far campus shows in her campus's listing")
        for claim in ("loses nothing", "safe", "campus"):
            self.assertNotIn(claim, text.lower(),
                             "the listing says more than the facts")
        far.rollback()
        _, after = listed()
        self.assertEqual((after.get("what_holds_it") or {}).get("sessions"),
                         [], "the cause is still shown after the far "
                             "transaction ended")
        self.assertEqual(
            {k: v for k, v in after.items() if k != "what_holds_it"},
            {k: v for k, v in item.items() if k != "what_holds_it"},
            "her listed contest changed")
        self.assertEqual(self._written(), written, "her contest's row "
                                                   "changed")

    @unittest.expectedFailure
    def test_K11w_another_campus_s_open_transaction_refuses_her_holder_at_all(self):  # noqa: E501
        """OPEN (the wait's database-wide scope, decided on #651 as issue
        #814, which stays open for the wait itself; under a condition
        nobody has said we support: a session left inside a transaction,
        here one of another fictional campus that has read nothing of
        hers). While it stays open, her holder's answer and every take-over
        are refused 503. K11, re-aimed, asserts that an operator is told
        what holds her contest; this keeps K11's wait assertion, unchanged,
        so the half #814 owns keeps a failing test of its own.
        EXPECTED_FAILURE: #814, a transaction that has not written and cannot write her card does not hold her holder's answer or a take-over
        EXPECTED_FAILURE_PATH: packages/spine/appeal.py
        """
        self._on_call(OPS)
        mine = self._report("k11-elsewhere")
        far = self._connection(autocommit=False)
        far.execute("SELECT set_config('app.tenant_id', %s, false)",
                    (base.FAR,))
        far.execute("SELECT count(*) FROM spine.cards WHERE tenant_id = %s",
                    (base.FAR,))
        aid = self._contest(mine)["appeal_id"]
        r = self._answer(OPS, aid)
        far.rollback()
        self.assertNotEqual(r.status_code, 503,
                            "another campus's open transaction refused her "
                            f"holder: {r.text}")

    @unittest.expectedFailure
    def test_K13_a_staged_moment_ahead_that_the_clock_then_passes_frees_the_seat_that_answered_her_first_contest(self):  # noqa: E501
        """OPEN (under a condition nobody has said we support: a staged
        moment ahead of the database's clock, as a clock that ran ahead
        leaves; beyond the declared L6, which names only the acts recorded
        on a row alone). One row of her first contest is staged twenty
        seconds ahead. dean-rivera takes that contest over and answers it;
        both acts are dragged to that moment (`_stage_under_the_lock`, the
        keeper of 0143), and staged before her second contest; the worker's
        fold seals only what is due (#482, slice W), so his acts wait. Her
        second contest is opened while the moment is still ahead, so the
        sequence places dean-rivera's acts before it and routing skips it
        (nobody holds it: the other two seats acted on her card). Then the
        clock passes the moment and the fold seals his acts AFTER her second
        contest, the order of their moment, which the reading follows too;
        and dean-rivera, the seat that answered her first contest, takes her
        second over and answers it.
        EXPECTED_FAILURE: #813, the seat that answered her first contest neither holds nor answers her second once the clock has passed a moment ahead that dated its acts
        EXPECTED_FAILURE_PATH: packages/spine/appeal.py
        """
        self._on_call(OPS)
        mine = self._report("k13-passed")
        card = mine["card_id"]
        first = self._contest(mine, "The first look was wrong.")["appeal_id"]
        self._q("INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload, created_at) VALUES (%s, %s, "
                "'report.stale_escalated', %s, now() + interval "
                "'20 seconds')", T1, card, json.dumps({
                    "kind": "appeal_unanswered", "appeal_id": first,
                    "clock_minutes": 60, "clock_version": "fictional",
                    "routed_to": OPS,
                    "_actor": {"type": "system_job",
                               "ref": "escalation.sweep"}}))
        self.assertEqual(self._take(DEAN, first).status_code, 200)
        self.assertEqual(self._answer(DEAN, first).status_code, 200)
        [(ahead,)] = self._q(
            "SELECT max(created_at) FROM spine.event_staging WHERE "
            "tenant_id = %s AND payload->>'appeal_id' = %s AND "
            "payload->'_actor'->>'ref' = %s", T1, first, DEAN)
        self._fold()                      # the beat: his acts, ahead, wait
        self._not_campus(OPS, card)
        self._stage_act(card, "notice.approved",
                        {"notice_id": str(uuid.uuid4())},
                        {"type": "human", "ref": OKAFOR})
        again = self._contest(mine, "And the second look too.")["appeal_id"]
        [(opened_ahead,)] = self._q(
            "SELECT created_at < %s FROM spine.appeals WHERE appeal_id = %s",
            ahead, again)
        self.assertTrue(opened_ahead, "fixture: the clock passed the moment "
                                      "before her second contest opened")
        self.assertEqual(self._row(again)[:2], ("opened", None),
                         "fixture: routing did not skip dean-rivera")
        deadline = base.time.monotonic() + 60
        while not self._q("SELECT clock_timestamp() > %s", ahead)[0][0]:
            self.assertLess(base.time.monotonic(), deadline,
                            "fixture: the clock never passed the moment")
            base.time.sleep(0.2)
        self._fold()
        [(sealed_after,)] = self._q(
            "SELECT x.seq > o.seq FROM spine.events x, spine.events o "
            "WHERE x.tenant_id = %s AND x.literal = 'appeal.answered' "
            "AND x.payload->>'appeal_id' = %s AND x.actor_ref = %s "
            "AND o.tenant_id = %s AND o.literal = 'appeal.opened' "
            "AND o.payload->>'appeal_id' = %s", T1, first, DEAN, T1, again)
        self.assertTrue(sealed_after, "fixture: the chain does not seal her "
                                      "first contest's answer after her "
                                      "second contest, in its moment's order")
        took = self._take(DEAN, again)
        answered = self._answer(DEAN, again)
        self.assertFalse(
            took.status_code == 200 or answered.status_code == 200,
            "the seat that answered her first contest took over "
            f"({took.status_code}) and answered ({answered.status_code}) her "
            "second, once the clock passed the moment its acts were dated")


if __name__ == "__main__":
    unittest.main()
