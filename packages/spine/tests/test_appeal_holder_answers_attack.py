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
        EXPECTED_FAILURE: no owning issue yet; her contest that arrives after the holder's own act on her report is held and answered by a seat other than that holder (or opens its own appeal routed past it)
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

    @unittest.expectedFailure
    def test_K7_her_page_says_a_named_human_holds_it_after_that_seat_left(self):  # noqa: E501
        """OPEN (there before this change, which does not touch her page:
        on its base the same row read the same way). ops-lead holds her
        contest, then leaves (its seat disabled, as journey 2 marks a seat
        that left). The seat's own clock read says nobody holds it
        (`GET /api/console/stale`, `held_by` null, #634), and since this
        change nobody can answer it until another seat takes it over; her
        page still tells her "A named human holds that."
        EXPECTED_FAILURE: no owning issue yet (near #490, presence and the named fallback when the holder is away); her page reads a contest whose holder has left as held by nobody, in the sentence it already has for that
        EXPECTED_FAILURE_PATH: packages/spine/appeal.py
        EXPECTED_FAILURE_PATH: packages/spine/api/receipt_door.py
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

    @unittest.expectedFailure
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
        EXPECTED_FAILURE: no owning issue yet; a take-over's or an answer's moment is never dragged past the clock by another row's moment, or the seat that answered her earlier contest is contested whatever its moment
        EXPECTED_FAILURE_PATH: packages/spine/appeal.py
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


if __name__ == "__main__":
    unittest.main()
