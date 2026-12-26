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

    # (issue #809: ~~@unittest.expectedFailure~~ and the mark's two lines
    # below removed: an anchored contest no longer folds into an open appeal
    # after which a seat acted on her report's card, so her new contest opens
    # its own appeal routed past the acting seat)
    def test_K5_her_contest_of_the_holder_s_own_close_is_answered_by_the_holder(self):  # noqa: E501
        """ops-lead is the on-call and holds her first contest. It then
        closes her report as not the campus's. She contests again, in other
        words, about that close: her new contest must not fold into the open
        one and let ops-lead answer it.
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

    def test_K5b_same_words_other_seat_or_row_act_after_first_contest_opens_a_fresh_contest(self):  # noqa: E501
        """Issue #809 regressions: (a) repeating the exact same calm words
        after the holder's close opens a fresh contest routed past the
        holder, while an immediate third calm repeat with no further act
        folds into that second contest; (b) another seat closing her report
        after her first contest makes `folds_her_next_contest` False and
        keeps her new words routed past that closer; (c) a row-only seat act
        (resolving a stale task) by the holder after her first contest also
        opens a fresh contest routed past the holder."""
        from packages.spine import appeal, escalation

        with self.subTest(case="same_words_after_holder_close"):
            self._on_call(OPS)
            mine = self._report("k5b-same-words")
            words = "Fictional: nobody handled my report properly."
            first = self._contest(mine, words)
            self.assertEqual(self._row(first["appeal_id"])[:2],
                             ("routed", OPS))
            self._not_campus(OPS, mine["card_id"])
            second = self._contest(mine, words)
            self.assertNotEqual(second["appeal_id"], first["appeal_id"])
            self.assertEqual(self._row(second["appeal_id"])[:2],
                             ("routed", OKAFOR))
            self._refused(
                self._answer(OPS, second["appeal_id"],
                             "correctly_not_covered"),
                403, "contested", OKAFOR, False)
            third = self._contest(mine, "Fictional: still waiting on review.")
            self.assertEqual(third["appeal_id"], second["appeal_id"])

        with self.subTest(case="another_seat_close_and_folds_sync"):
            self._on_call(OPS)
            mine = self._report("k5b-other-seat")
            first = self._contest(mine, "Fictional: no response yet.")
            self.assertEqual(self._row(first["appeal_id"])[:2],
                             ("routed", OPS))
            self._not_campus(DEAN, mine["card_id"])
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                            (T1,))
                self.assertFalse(appeal.folds_her_next_contest(
                    cur, tenant_id=T1, report_id=mine["report_id"]))
            second = self._contest(
                mine, "Fictional: closing my report as not campus is wrong.")
            self.assertNotEqual(second["appeal_id"], first["appeal_id"])
            self._refused(self._take(DEAN, second["appeal_id"]),
                          403, "contested", OPS, False)
            self._refused(self._answer(DEAN, second["appeal_id"]),
                          403, "contested", OPS, False)
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                            (T1,))
                self.assertTrue(appeal.folds_her_next_contest(
                    cur, tenant_id=T1, report_id=mine["report_id"]))

        with self.subTest(case="row_only_act_by_holder"):
            self._on_call(OPS)
            mine = self._report("k5b-row-act")
            first = self._contest(mine, "Fictional: nobody looked yet.")
            self.assertEqual(self._row(first["appeal_id"])[:2],
                             ("routed", OPS))
            with self.conn.transaction(), self.conn.cursor() as cur:
                task = escalation.open_task(
                    cur, tenant_id=T1, card_id=mine["card_id"],
                    kind="card_waiting_owner_assigned")
            r = self._as(OPS, "POST", f"/api/console/stale/{task}/resolve",
                         {"reason": "Fictional: owner took the fix."})
            self.assertEqual(r.status_code, 200, r.text)
            second = self._contest(
                mine, "Fictional: resolving the clock did not fix it.")
            self.assertNotEqual(second["appeal_id"], first["appeal_id"])
            self.assertEqual(self._row(second["appeal_id"])[:2],
                             ("routed", OKAFOR))
            self._refused(self._answer(OPS, second["appeal_id"]),
                          403, "contested", OKAFOR, False)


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
        from packages.spine import appeal
        os.environ["SPINE_TENANT_ID"] = base.SOLO
        self.addCleanup(os.environ.__setitem__, "SPINE_TENANT_ID", T1)
        mine = self._report("k10-two-at-once")
        real = appeal._route
        paused = base.threading.Event()
        go = base.threading.Event()

        def route(*args, **kwargs):
            res = real(*args, **kwargs)
            paused.set()
            go.wait(BOUND)
            return res

        her = base._client()
        self.addCleanup(her.close)
        with mock.patch.object(appeal, "_route", route):
            t, box = base._run(lambda: her.post("/api/reports", json={
                "content_text": "Nobody told me about the outage.",
                "appeal": {"receipt": mine["receipt"]}}))
            self.assertTrue(paused.wait(BOUND), "fixture: never routed")
            self._not_campus(base.LONE, mine["card_id"])
            go.set()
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

    # (issue #814, migration 0169: per-card advisory fence replaces database-wide
    # `pg_stat_activity.xact_start` polling, so another campus's open
    # transaction never refuses her holder or any take-over at all.)
    def test_K9_another_campus_s_open_transaction_refuses_her_holder_with_a_sentence_about_her_report(self):  # noqa: E501
        """Issue #814 / migration 0169: a session of ANOTHER fictional campus
        left inside an open transaction that touched nothing on her card does
        NOT refuse her holder's answer or a take-over at all (200 OK), never
        emits a false 503 mentioning her report, and never stalls her appeal
        clock."""
        self._on_call(OPS)
        mine = self._report("k9-elsewhere")
        # another fictional campus's session opens a transaction, reads its
        # own campus only, and stays open (an abandoned session's shape)
        far = self._connection(autocommit=False)
        self.addCleanup(far.rollback)
        far.execute("SELECT set_config('app.tenant_id', %s, false)",
                    (base.FAR,))
        far.execute("SELECT count(*) FROM spine.cards WHERE tenant_id = %s",
                    (base.FAR,))
        aid = self._contest(mine)["appeal_id"]
        self.assertEqual(self._row(aid)[:2], ("routed", OPS))
        took = self._take(OKAFOR, aid)
        self.assertEqual(took.status_code, 200, took.text)
        r = self._answer(OKAFOR, aid)
        self.assertEqual(r.status_code, 200, r.text)
        far.rollback()
        for resp in (r, took):
            self.assertFalse(
                resp.status_code == 503
                and "the report this appeal concerns" in resp.text,
                f"unexpected 503 while another campus held a tx: "
                f"{resp.status_code} {resp.text}")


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
        """Issue #814 / migration 0169 on the one-seat campus:
        (a) while `lock` holds `spine.cards FOR NO KEY UPDATE`, `answer_appeal`
            refuses `503 card_busy` writing nothing;
        (b) a close that only BEGAN before `open_appeal` and stages its act
            AFTER `open_appeal` (once `lock` commits) is dated by 0169's
            `clock_timestamp()` AFTER `open_appeal` (chain & reading agree:
            `_sealed_before == False`, and `base.LONE` answers 200);
        (c) an act staged BEFORE `open_appeal` and still uncommitted holds
            `appeal.card_fence` (`503 card_busy`, writing nothing) and on
            commit bars `base.LONE` as `403 contested` (`_sealed_before ==
            True`, nothing answered)."""
        solo = self._solo()
        # Parts (a) + (b): tx begun before open_appeal, blocked on cards lock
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
        base._waiters(self.conn, 1)            # the close has begun, waiting on card
        aid = self._contest(mine)["appeal_id"]
        self.assertEqual(self._row(aid, solo)[:2], ("routed", base.LONE))
        before = self._written(solo)
        with base.settles_in(0.1):     # refused while the test holds the lock
            r = self._answer(base.LONE, aid)
        self.assertEqual((r.status_code, r.json()["detail"]["code"]),
                         (503, "card_busy"), r.text)
        self.assertEqual(self._written(solo), before, "a busy refusal wrote")
        lock.commit()
        self.assertEqual(base._result(self, t, box).status_code, 200)
        # 0169 stamped clock_timestamp() when report.dispositioned was staged
        # (AFTER open_appeal), so chain & reading agree it is after her contest.
        self.assertFalse(self._sealed_before(card, "report.dispositioned",
                                             aid, solo))
        self.assertEqual(self._answer(base.LONE, aid).status_code, 200)

        # Part (c): act staged BEFORE open_appeal and still uncommitted holds
        # the per-card fence (`503 card_busy`) and on commit bars base.LONE!
        mine2 = self._report("k10b-staged-before")
        card2 = mine2["card_id"]
        act = self._connection(autocommit=False)
        act.execute("SELECT set_config('app.tenant_id', %s, false)", (solo,))
        act.commit()
        act.execute(
            "INSERT INTO spine.event_staging (tenant_id, card_id, literal, "
            "payload) VALUES (%s, %s, 'notice.approved', %s)",
            (solo, card2, json.dumps({
                "notice_id": str(uuid.uuid4()),
                "_actor": {"type": "human", "ref": base.LONE}})))
        aid2 = self._contest(mine2)["appeal_id"]
        self.assertEqual(self._row(aid2, solo)[:2], ("routed", base.LONE))
        before2 = self._written(solo)
        with base.settles_in(0.1):     # refused while the test holds the lock
            r2 = self._answer(base.LONE, aid2)
        self.assertEqual((r2.status_code, r2.json()["detail"]["code"]),
                         (503, "card_busy"), r2.text)
        self.assertEqual(self._written(solo), before2, "a busy refusal wrote")
        act.commit()
        self._refused(self._answer(base.LONE, aid2), 403, "contested",
                      base.LONE, False)
        self.assertTrue(self._sealed_before(card2, "notice.approved",
                                            aid2, solo))
        self.assertEqual(self._staged(aid2, "appeal.answered", solo), [])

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
        from packages.spine import appeal, paging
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
        real = appeal._route
        paused = base.threading.Event()
        go = base.threading.Event()

        def route(*args, **kwargs):
            res = real(*args, **kwargs)
            paused.set()
            go.wait(BOUND)
            return res

        her = base._client()
        self.addCleanup(her.close)
        with mock.patch.object(appeal, "_route", route):
            t, box = base._run(lambda: her.post("/api/reports", json={
                "content_text": "Nobody told me about the outage.",
                "appeal": {"receipt": mine["receipt"]}}))
            self.assertTrue(paused.wait(BOUND), "fixture: never routed")
            r = self._as(base.LONE, "POST", f"/api/console/pages/{page_id}/"
                         "acknowledge", {})
            self.assertEqual(r.status_code, 200, r.text)
            go.set()
            aid = base._result(self, t, box).json()["appeal_id"]
        self.assertEqual(self._row(aid, solo)[:2], ("routed", base.LONE))
        self.assertEqual(self._answer(base.LONE, aid).status_code, 200)
        self.assertFalse(self._sealed_before(card, "page.acknowledged",
                                             aid, solo))

    def test_K10d_the_one_seat_s_clock_answer_begun_before_her_contest_is_counted_after_its_wait(self):  # noqa: E501
        """Issue #814 / migration 0169 for row-only clock resolutions
        (`spine.escalation_tasks`):
        (a) `POST /stale/{task}/resolve` updates `spine.escalation_tasks`
            BEFORE waiting on `lock` (`spine.cards FOR NO KEY UPDATE`),
            holding `appeal.esc_fence` (`503 card_busy`, writing nothing)
            while `lock` is open;
        (b) when `lock` commits, the resolution committed with `resolved_at`
            BEFORE `open_appeal`, so `base.LONE` is `403 contested`;
        (c) a raw clock resolution written BEFORE `open_appeal` and still
            uncommitted without locking `spine.cards` also holds
            `appeal.esc_fence` (`503 card_busy`, writing nothing) and on
            commit bars `base.LONE` as `403 contested`."""
        from packages.spine import escalation
        solo = self._solo()
        # Parts (a) + (b): tx updated escalation_tasks before open_appeal, blocked on cards lock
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
        before = self._written(solo)
        with base.settles_in(0.1):     # refused while the test holds the lock
            r = self._answer(base.LONE, aid)
        self.assertEqual((r.status_code, r.json()["detail"]["code"]),
                         (503, "card_busy"), r.text)
        self.assertEqual(self._written(solo), before, "a busy refusal wrote")
        lock.commit()
        self.assertEqual(base._result(self, t, box).status_code, 200)
        self._refused(self._answer(base.LONE, aid), 403, "contested",
                      base.LONE, False)

        # Part (c): clock resolution written BEFORE open_appeal and uncommitted
        # holds `appeal.esc_fence` (`503 card_busy`) and on commit bars LONE!
        mine2 = self._report("k10d-clock-before")
        card2 = mine2["card_id"]
        with opener.transaction(), opener.cursor() as cur:
            task2 = escalation.open_task(cur, tenant_id=solo, card_id=card2,
                                         kind="card_waiting_owner_assigned")
        act = self._connection(autocommit=False)
        act.execute("SELECT set_config('app.tenant_id', %s, false)", (solo,))
        act.commit()
        act.execute(
            "UPDATE spine.escalation_tasks "
            "SET resolved_at = now(), resolved_by = %s, "
            "resolution_note = 'Fictional: resolved before contest.' "
            "WHERE tenant_id = %s AND task_id = %s AND resolved_at IS NULL",
            (base.LONE, solo, task2))
        aid2 = self._contest(mine2)["appeal_id"]
        self.assertEqual(self._row(aid2, solo)[:2], ("routed", base.LONE))
        before2 = self._written(solo)
        with base.settles_in(0.1):     # refused while the test holds the lock
            r2 = self._answer(base.LONE, aid2)
        self.assertEqual((r2.status_code, r2.json()["detail"]["code"]),
                         (503, "card_busy"), r2.text)
        self.assertEqual(self._written(solo), before2, "a busy refusal wrote")
        act.commit()
        self._refused(self._answer(base.LONE, aid2), 403, "contested",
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

    # (issue #814, migration 0169: ~~@unittest.expectedFailure~~ and the mark's
    # two lines below removed: per-card advisory fence replaces database-wide
    # `pg_stat_activity.xact_start` polling, so another campus's open
    # transaction never refuses her holder at all.)
    def test_K11_another_campus_s_open_transaction_refuses_her_holder_at_all(self):  # noqa: E501
        """Cured under Founder-Authorized A1 (`#814`, migration `0169`).
        Another fictional campus's session left inside an open transaction
        that touched nothing on her card never holds her holder's answer or
        a take-over: her holder answers 200 OK immediately."""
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
        self.assertEqual(r.status_code, 200, r.text)

    # (issue #813, Founder Ruling B4: ~~@unittest.expectedFailure~~ and the
    # mark's two lines below removed: `open_appeal` snapshots clock-ahead
    # staged acts by `staging_id` on `appeal.opened` and joins them back
    # through `staging_quarantine`, so `dean-rivera` stays contested after
    # the clock passes the 0143-dragged moment)
    def test_K13_a_staged_moment_ahead_that_the_clock_then_passes_frees_the_seat_that_answered_her_first_contest(self):  # noqa: E501
        """Cured under Founder Ruling B4 (`#813`). One row of her first contest
        is staged ten minutes ahead. dean-rivera takes that contest over and
        answers it; both acts are dragged to that moment
        (`_stage_under_the_lock`, the keeper of 0143), and staged before her
        second contest; the worker's fold seals only what is due (#482, slice
        W), so his acts wait. Her second contest is opened while the moment is
        still ahead, so routing skips dean-rivera and `open_appeal` seals
        `contested_clock_ahead_staging_ids` on `appeal.opened` (joined back
        through `staging_quarantine`). Once the clock passes the moment and
        the fold seals his acts AFTER her second contest, dean-rivera remains
        contested and can neither take over nor answer her second contest.
        """
        self._on_call(OPS)
        mine = self._report("k13-passed")
        card = mine["card_id"]
        first = self._contest(mine, "The first look was wrong.")["appeal_id"]
        self._q("INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload, created_at) VALUES (%s, %s, "
                "'report.stale_escalated', %s, now() + interval "
                "'10 minutes')", T1, card, json.dumps({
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
        # The clock passes the moment: stepped, and only now, because 0143's
        # and 0169's triggers are pinned to `pg_catalog`'s clock and date the
        # acts staged above; the fold and the seat's check read this one.
        [(left,)] = self._q("SELECT extract(epoch FROM %s - clock_timestamp())", ahead)
        self.addCleanup(base.db_util.reset_clock, self.conn)
        base.db_util.step_clock(float(left) + 1, self.conn)
        self.assertEqual(self._q("SELECT clock_timestamp() > %s, now() > %s", ahead, ahead),
                         [(True, True)], "fixture: the clock did not pass the moment")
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
        # The code, not only "no 200": on this stepped clock a product that
        # forgot him is refused too, but as `record_unkept` (0143's and
        # 0169's triggers date his take-over by the real clock).
        self.assertEqual(
            [(x.status_code, x.json()["detail"]["code"]) for x in (took, answered)],
            [(403, "contested")] * 2,
            "the seat that answered her first contest took over "
            f"({took.status_code}) and answered ({answered.status_code}) her "
            "second, once the clock passed the moment its acts were dated")


if __name__ == "__main__":
    unittest.main()
