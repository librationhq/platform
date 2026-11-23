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

    @unittest.expectedFailure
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
        EXPECTED_FAILURE: no owning issue yet; the door's reply to a contest folded into an open one reads its holder by the same rule as her page (an active seat, otherwise nobody)
        EXPECTED_FAILURE_PATH: packages/spine/appeal.py
        EXPECTED_FAILURE_PATH: packages/spine/api/app.py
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

    @unittest.expectedFailure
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
        EXPECTED_FAILURE: no owning issue yet; a transaction that is not writing her card does not refuse her holder, or the refusal's sentence says what the wait read (a transaction of the database still in flight), never an act on her report
        EXPECTED_FAILURE_PATH: packages/spine/appeal.py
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


if __name__ == "__main__":
    unittest.main()
