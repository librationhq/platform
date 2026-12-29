"""A WORKER ENDS AFTER A REPORT IS IN FRONT OF STAFF AND BEFORE ITS READING IS
OVER (#3981).

The next beat writes the conclusion the reading could not write: the machine
did not finish, a person is needed. It says so in the words of any other
reading that failed, it asks no model, and the report stays where the landing
or a person put it.

The worker that ends is a process of its own, and it ends in the middle of a
model call, with no `except` and no `finally` run. Everything else is asked of
`worker.beat` on the fictional campus of `test_living_loop`. Nothing here waits
for a length of time: each story waits for a row or for an event. Fictional
data only.
"""
import contextlib
import itertools
import json
import os
import subprocess
import sys
import threading
import time
import unittest
import uuid
from types import SimpleNamespace
from unittest import mock

import psycopg
from psycopg.conninfo import make_conninfo
from psycopg.pq import TransactionStatus

from packages.spine import worker
from packages.spine.intake import damper
from packages.spine.notify import serious_event as se
from packages.spine.store.envelope import shred_envelope
from packages.spine.store.fold import fold_staging
from packages.spine.tests import db_util
from packages.spine.tests import test_living_loop as loop
from packages.spine.tenancy import TenancyContextError
from packages.spine.triage.ratify import dispose_not_campus, ratify
from packages.spine.understand import pipeline
from packages.spine.understand.contracts import Abstained
from packages.spine.understand.runs import record_step

T1, NOW, SEAT = loop.T1, loop.NOW, loop.SEAT
APP_DSN = make_conninfo(db_util.DSN, options="-c role=spine_app")
CONCLUSIONS = ["understand.pipeline_completed", "understand.pipeline_degraded"]
#: Behind every card: a round that stands here looks at none of them.
LAST = str(uuid.UUID(int=2**128 - 1))
ENDED = 9
_SLOW = {"card_landing_seconds": 0.5, "first_progress_seconds": 900,
         "hard_timeout_seconds": 900}
_LANDED = ("EXISTS (SELECT 1 FROM spine.event_staging s WHERE s.card_id = "
           "c.card_id AND s.literal = 'understand.card_landed')")
_ASKED = (" AND (SELECT count(*) FROM spine.ai_runs a WHERE "
          "a.card_id = c.card_id AND a.step = 'u6') = ")
QUESTION = {"drafted_question": "Which door did you try?"}
#: What the step answers that sees the danger.
DANGER = {"u1": {"emergency_like": True}, "u4": {"urgency": "urgent"}}
#: How a worker ends: in the model call of this step, once this is true of the
#: card it reads, and what the steps before it had answered.
ENDINGS = {
    "landed": ("u2", _LANDED, {}),
    "refused": ("u3", "c.base = 'triage_review' AND NOT " + _LANDED,
                {"u2": Abstained(cause="refusal")}),
    "in danger, with a question": (
        "u7", _LANDED + _ASKED + "1",
        {"u1": {"emergency_like": True}, "u6": QUESTION}),
    # two workers, one after the other, over the same report
    "first: in danger, with a question": (
        "u7", "c.base = 'understanding'" + _ASKED + "1",
        {"u1": {"emergency_like": True}, "u6": QUESTION}),
    "second: in danger, and no answer to the question's step": (
        "u7", _LANDED + _ASKED + "2",
        {"u1": {"emergency_like": True},
         "u6": Abstained(cause="transport_error")}),
    "first: urgent, with a question": (
        "u7", "c.base = 'understanding'" + _ASKED + "1",
        {"u4": {"urgency": "critical"}, "u6": QUESTION}),
    "second: with a question, and no answer about the urgency": (
        "u7", _LANDED + _ASKED + "2",
        {"u4": Abstained(cause="hard_timeout"), "u6": QUESTION}),
}


def _mind(answers=None, asked=None, call=None):
    """The scripted mind of the living loop, with other answers for some steps;
    `asked` collects the cards it is asked about."""
    mind = loop.LivingLoop._understanding(None)

    def prompts(conn, card_id, *how, **more):
        if asked is not None:
            asked.append(str(card_id))
        return mind.prompts_for(conn, card_id, *how, **more)

    def answer(step, *how):
        if call is not None:
            call(step)
        other = (answers or {}).get(step, {})
        return other if isinstance(other, Abstained) else {
            **mind.call(step, *how), **other}
    return mind._replace(prompts_for=prompts, call=answer)


def _breaks(mind):
    """The same mind, and an error ends every reading."""
    def prompts(*how, **more):
        mind.prompts_for(*how, **more)
        raise AssertionError("no prompt")
    return mind._replace(prompts_for=prompts)


def _round_at(card_id):
    """The round over the cards stands here when the next beat begins."""
    return mock.patch.object(worker, "_ROUND", {T1: card_id}, create=True)


def the_worker_that_ends(how):
    """Run in its own process: one beat, and then the process is gone."""
    ends_at, once, answers = ENDINGS[how]
    asked = []

    def call(step):
        if step == ends_at:
            with psycopg.connect(db_util.DSN, autocommit=True) as conn:
                while not conn.execute(
                        "SELECT " + once + " FROM spine.cards c "
                        "WHERE c.card_id = %s", (asked[0],)).fetchone()[0]:
                    time.sleep(.05)
            os._exit(ENDED)
    slow = {**_SLOW, **({} if once.startswith(_LANDED)
                        else {"card_landing_seconds": 900})}
    with mock.patch.dict(pipeline.BUDGETS, slow):
        worker.beat(worker._connect(APP_DSN, T1), tenant_id=T1, now=NOW,
                    understanding=_mind(answers, asked, call),
                    window_at=lambda _now: "business_hours")


class TheReadingThatNeverEnded(unittest.TestCase):
    _report = loop.LivingLoop._report
    _sign_in = loop.LivingLoop._sign_in

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        loop.prepare_living_campus(cls)

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def setUp(self):
        self.enterContext(mock.patch.dict(     # one class, many reports a minute
            damper.ADMISSION, {"unverified_per_window": 500}))
        self.worker = self._worker()

    def _worker(self):
        conn = worker._connect(APP_DSN, T1)
        self.addCleanup(conn.close)
        return conn

    def _pass(self, understanding=None, conn=None):
        return worker.beat(conn or self.worker, tenant_id=T1, now=NOW,
                           understanding=understanding,
                           window_at=lambda _now: "business_hours")

    def _sql(self, sql, *params):
        return self.conn.execute(sql, params).fetchall()

    def _base(self, card):
        return self._sql("SELECT base FROM spine.cards WHERE card_id = %s",
                         card)[0][0]

    def _concluded(self, card):
        return self._sql(
            "SELECT literal, payload FROM spine.event_staging WHERE "
            "card_id = %s AND literal = ANY(%s) ORDER BY created_at",
            card, CONCLUSIONS)

    def _left_behind(self, text, how="landed"):
        """A report that a worker put in front of staff before it ended."""
        card = self._report(text)
        self._a_worker_ends(card, how)
        return card

    def _a_worker_ends(self, card, how="landed", base="triage_review"):
        ended = subprocess.run(
            [sys.executable, "-c",
             f"import {__name__} as t; t.the_worker_that_ends({how!r})"],
            env={**os.environ}, capture_output=True, text=True, timeout=300)
        self.assertEqual(ended.returncode, ENDED, ended.stderr[-2000:])
        self.assertEqual((self._base(card), self._concluded(card)),
                         (base, []))

    def _two_left_behind(self, older, newer):
        one = self._left_behind(older)
        with psycopg.connect(db_util.DSN) as person:
            # so the second worker that ends cannot conclude the first report
            person.execute("SELECT 1 FROM spine.cards WHERE card_id = %s "
                           "FOR UPDATE", (one,))
            return one, self._left_behind(newer)

    def _queue(self):
        self._sign_in()
        r = self.client.get("/api/console/queue")
        self.assertEqual(r.status_code, 200, r.text)
        return {row["card_id"]: {**row, "place": place}
                for place, row in enumerate(r.json()["rows"])}

    def test_the_next_beat_says_that_the_reading_did_not_end(self):
        """In the words, at the rank and in the place of a reading that failed:
        `after` is one, in the same beat."""
        before = self._report("No light on the first floor.")
        self._pass(_mind({"u2": {"confidence": 0.1}}))
        card = self._left_behind("No light on the second floor.")
        after = self._report("No light on the third floor.")
        listed, posture, asked = (
            self._queue(), self.client.get("/api/intake/safety-posture").json(),
            [])
        with _round_at(LAST):
            out = self._pass(_breaks(_mind(asked=asked)))
        self.assertEqual((out["errors"], out.get("half_read_concluded")),
                         ({}, 1))
        self.assertEqual(set(asked), {after}, "a model was asked about a card "
                         "whose reading is over")
        [(literal, said)], [(todays, words)] = (self._concluded(card),
                                                self._concluded(after))
        self.assertEqual((literal, said), (todays, {
            **words, "build_failed": "ReadingNotConcluded"}))
        self.assertEqual(self._sql(
            "SELECT card_id::text FROM spine.event_staging WHERE literal = "
            "ANY(%s) AND card_id = ANY(%s::uuid[]) ORDER BY created_at",
            CONCLUSIONS, [card, after]), [(card,), (after,)],
            "it waited for the beat's own readings")
        now = self._queue()
        self.assertEqual([listed[c]["assist_state"] for c in (before, card)],
                         ["declined", "not_run"])
        self.assertEqual(
            {k: v for k, v in now[card].items() if k != "assist_state"},
            {k: v for k, v in listed[card].items() if k != "assist_state"})
        self.assertEqual((now[card]["assist_state"], now[card]["intake_rank"]),
                         (now[after]["assist_state"], now[after]["intake_rank"]))
        self.assertLess(now[before]["place"], now[card]["place"])
        self.assertLess(now[card]["place"], now[after]["place"])
        self.assertEqual(posture, self.client.get(
            "/api/intake/safety-posture").json())
        self.assertEqual(self._sql(
            "SELECT (SELECT count(*) FROM spine.pages WHERE card_id = %s), "
            "(SELECT count(*) FROM spine.escalation_tasks WHERE card_id = %s)",
            card, card), [(0, 0)])
        for _ in range(3):
            self._pass(_mind())
        self.assertEqual(len(self._concluded(card)), 1)

    def test_what_a_person_did_meanwhile_stands(self):
        ratified = self._left_behind("No light on the fourth floor.")
        ratify(self.conn, tenant_id=T1, card_id=ratified,
               issue_class="utility.electric_power", entity_ref=loop.HALL,
               urgency="critical", safety_adjacent=True, actor_ref=SEAT,
               reason="the hall is dark")
        self.assertEqual(self._pass()["errors"], {})
        self.assertEqual(
            (self._base(ratified), len(self._concluded(ratified)), self._sql(
                "SELECT urgency, safety_adjacent, owner_ref FROM spine.notices "
                "WHERE card_id = %s", ratified)),
            ("active", 1, [("critical", True, loop.DESK)]))

        closed = self._left_behind("A lamp in the town park is out.")
        dispose_not_campus(self.conn, tenant_id=T1, card_id=closed,
                           actor_ref=SEAT, reason="the park is the city's")
        self.assertEqual(self._pass()["errors"], {})
        self.assertEqual((self._base(closed), self._concluded(closed)),
                         ("closed_not_campus", []))

    def _the_next_beat_concludes(self, card):
        """Though the landing is folded and the round is nowhere near it."""
        self.assertEqual(self._concluded(card), [])
        self.assertEqual(self._sql(
            "SELECT folded FROM spine.event_staging WHERE card_id = %s "
            "AND literal = 'understand.card_landed'", card), [(True,)])
        with _round_at(LAST):
            self.assertEqual(self._pass()["errors"], {})
        self.assertEqual(len(self._concluded(card)), 1)

    def test_a_beat_never_waits_for_the_person_at_the_card(self):
        card = self._left_behind("No light on the fifth floor.")
        self.worker.execute("SET lock_timeout = '3s'")
        with psycopg.connect(db_util.DSN) as person:
            person.execute("SELECT 1 FROM spine.cards WHERE card_id = %s "
                           "FOR UPDATE", (card,))
            self.assertEqual(self._pass()["errors"], {})
        self._the_next_beat_concludes(card)

    def test_an_error_costs_one_report_one_beat(self):
        """Not the next half-read report, and not the rest of the beat."""
        one, other = self._two_left_behind(
            "No light on the ninth floor.", "No light on the thirteenth floor.")
        later, tried = self._report("No light on the tenth floor."), []

        def the_first_fails(conn, **how):
            tried.append(how["card_id"])
            if len(tried) == 1:
                raise psycopg.errors.QueryCanceled("canceling statement")
            return pipeline.conclude_half_read(conn, **how)
        with mock.patch.object(worker, "conclude_half_read", the_first_fails,
                               create=True):
            out = self._pass(_mind())
        self.assertEqual(out["errors"], {
            "half_read_concluded": "QueryCanceled: canceling statement"})
        self.assertEqual((sorted(tried), out["half_read_concluded"]),
                         (sorted([one, other]), 1))
        self.assertEqual(len(self._concluded(later)), 1, "the beat ended")
        self._the_next_beat_concludes(tried[0])

    def test_a_reading_that_fails_and_cannot_say_so(self):
        """The worker lives on: an error ends the reading of a landed card, and
        its conclusion meets the error too."""
        card = self._report("No light on the twelfth floor.")

        def ends(step):
            if step == "u2":
                while self._base(card) != "triage_review":
                    time.sleep(.05)
        with mock.patch.dict(pipeline.BUDGETS, _SLOW), mock.patch.object(
                pipeline, "_seal_pipeline",
                side_effect=psycopg.errors.QueryCanceled("canceling")):
            self._pass(_mind(call=ends))
        self._the_next_beat_concludes(card)

    def test_a_reading_that_still_runs_is_not_cut_short(self):
        """Two workers overlap at a deploy. The newer one sees a landed card
        without a conclusion while the older one still reads it; and once more,
        with the older one done between its look and its act."""
        thinking, go_on = threading.Event(), threading.Event()
        self.addCleanup(go_on.set)

        def slow(step):
            if step == "u2":
                thinking.set()
                go_on.wait(600)
        card = self._report("No light on the sixth floor.")
        older = threading.Thread(
            target=worker._understand, args=(self._worker(),),
            kwargs={"tenant_id": T1, "now": NOW,
                    "understanding": _mind(call=slow)})
        tried = []

        def once_it_is_done(conn, **how):
            go_on.set()
            older.join(300)
            tried.append((how["card_id"],
                          pipeline.conclude_half_read(conn, **how)))
            return tried[-1][1]
        with mock.patch.dict(pipeline.BUDGETS, _SLOW):
            older.start()
            self.assertTrue(thinking.wait(300))
            while self._base(card) != "triage_review":
                time.sleep(.05)
            meanwhile = self._pass()
            self.assertEqual(self._concluded(card), [])
            with mock.patch.object(worker, "conclude_half_read",
                                   once_it_is_done, create=True):
                too_late = self._pass()
        self.assertEqual((meanwhile["errors"], too_late["errors"], tried),
                         ({}, {}, [(card, False)]))
        self.assertEqual([said for said, _ in self._concluded(card)],
                         ["understand.pipeline_completed"])

    def test_a_card_the_model_refused_is_concluded_too(self):
        """It is in front of staff without a landing at the deadline."""
        card = self._left_behind("No light on the seventh floor.", "refused")
        rank = self._queue()[card]["intake_rank"]
        with _round_at(LAST):
            self._pass()
        self.assertEqual(len(self._concluded(card)), 1)
        self.assertEqual(self._queue()[card]["intake_rank"], rank)

    def test_the_newest_landing_is_looked_at_first(self):
        """The oldest in a long backlog may have waited for the chain for days;
        the report a restart hit is the newest."""
        older, newer = self._two_left_behind(
            "No light on the fourteenth floor.", "No light on the roof.")
        with mock.patch.object(worker, "CARDS_LOOKED_AT", 1, create=True), \
                mock.patch.object(worker, "_SEEN", {}, create=True), \
                _round_at(LAST):
            self._pass()
        self.assertEqual([len(self._concluded(c)) for c in (older, newer)],
                         [0, 1])
        self.assertTrue(pipeline.conclude_half_read(
            self.worker, tenant_id=T1, card_id=older))

    def _on_an_old_list(self, room, meanwhile, answers=None):
        """Two workers. This one has two reports on its list and is slow with
        the first; `meanwhile` is what the other does with the second. Then
        this one reads the second as well."""
        self._report(f"No light in room {room}.")
        card, asked, did = self._report(f"No light behind room {room}."), [], []

        def slow(step):
            if step == "u2" and not did:
                did.append("begun")
                meanwhile(card)
                did.append("done")
        with mock.patch.dict(pipeline.BUDGETS, _SLOW):
            out = self._pass(_mind(answers, asked, slow))
        self.assertEqual((did, out["errors"]), (["begun", "done"], {}))
        self.assertIn(card, asked, "it passed the report by")
        return card

    def _answers(self, card):
        """The steps whose answer staff can open."""
        self._sign_in()
        r = self.client.get(f"/api/console/cards/{card}/evidence")
        self.assertEqual(r.status_code, 200, r.text)
        return [row["step"] for row in r.json()
                if row["claim"] and "cause" not in row["claim"]]

    def test_a_reading_without_an_answer_does_not_cost_the_next_one(self):
        """One call fails, and the other worker's reading ends as it should,
        with nothing answered. This worker has the report on its list and reads
        it: a danger that only the model hears must not be missed."""
        def one_failed_call(step):
            if step == "u1":
                raise ConnectionError("the wire broke once")

        def reads_in_vain(card):
            self._pass(_mind(call=one_failed_call), conn=self._worker())
            [(said, how)] = self._concluded(card)
            self.assertEqual(
                (said, how["cause"], how["steps_degraded"],
                 how.get("build_failed"), self._answers(card)),
                ("understand.pipeline_degraded", ["transport_error"], ["u1"],
                 None, []))
        with self.subTest("the answers stand on record"):
            card = self._on_an_old_list(1, reads_in_vain)
            self.assertEqual(self._answers(card),
                             ["u1", "u2", "u3", "u4", "u6", "u7", "u8"])
        with self.subTest("a refusal is the danger floor"):
            card = self._on_an_old_list(
                2, reads_in_vain, {"u2": Abstained(cause="refusal")})
            row = self._queue()[card]
            self.assertEqual((row["intake_rank"], row["overlay"]), (1, "engaged"))

    def test_what_two_conclusions_say_and_show(self):
        """The price of that: "the machine did not finish", and then the
        finished reading. The record keeps both, in that order. The list goes on
        showing the first, with the line above it, and no later beat changes
        that; the answers of the finished reading can be opened."""
        def it_ends_and_is_started_again(card):
            self._a_worker_ends(card)
            self._pass(conn=self._worker())

        def an_error_ends_its_reading(card):
            self._pass(_breaks(_mind()), conn=self._worker())
        for room, meanwhile, why in (
                (3, it_ends_and_is_started_again, "ReadingNotConcluded"),
                (4, an_error_ends_its_reading, "AssertionError")):
            with self.subTest(meanwhile.__name__):
                card = self._on_an_old_list(room, meanwhile)
                self._pass(_mind())
                self.assertEqual(
                    [(said, how.get("build_failed"))
                     for said, how in self._concluded(card)],
                    [("understand.pipeline_degraded", why),
                     ("understand.pipeline_completed", None)])
                self.assertEqual(
                    (self._base(card), self._queue()[card]["assist_state"]),
                    ("triage_review", "raw_degraded"))
                self.assertEqual(
                    self.client.get("/api/console/queue").json()["assist_banner"],
                    "AI assist degraded — raw triage")
                self.assertIn("u2", self._answers(card))

    def test_the_question_stays_the_responders(self):
        """The dead reading had drafted a question for a person who may be in
        danger: the conclusion says that it never goes back to them."""
        card = self._left_behind("I cannot get out of the stairwell.",
                                 "in danger, with a question")
        self._pass()
        [(_, said)] = self._concluded(card)
        self.assertIs(said.get("clarify_responder_only"), True, json.dumps(said))

    def test_what_an_earlier_reading_left_is_not_lost(self):
        """Two workers end over one report, one after the other, each in a beat
        of its own: the first before the report was in front of staff, the
        second after. The second got no answer where the first had the question,
        or the danger. Staff can open that question, so it stays theirs."""
        for first, second in (
                ("first: in danger, with a question",
                 "second: in danger, and no answer to the question's step"),
                ("first: urgent, with a question",
                 "second: with a question, and no answer about the urgency")):
            with self.subTest(second):
                card = self._report("The door to the stairs does not open.")
                self._a_worker_ends(card, first, "understanding")
                self._a_worker_ends(card, second)
                self.assertEqual(self._sql(
                    "SELECT c.overlay, r.intake_priority FROM spine.cards c "
                    "JOIN spine.reports r USING (tenant_id, card_id) "
                    "WHERE c.card_id = %s", card), [("none", "normal")])
                self.assertEqual(self._pass()["half_read_concluded"], 1)
                [(_, said)] = self._concluded(card)
                self._sign_in()
                self.assertIn(QUESTION["drafted_question"], self.client.get(
                    f"/api/console/cards/{card}/evidence").text)
                self.assertIs(said.get("clarify_responder_only"), True,
                              json.dumps(said))

    def test_a_reading_that_fails_at_every_beat_is_remembered_once(self):
        """However its campus is spelled; and beside a full memory it is the
        one that is kept."""
        card = self._report("No light in the attic.")
        full = [str(uuid.uuid4()) for _ in range(5 * worker.CARDS_LOOKED_AT)]
        with mock.patch.object(worker, "_SEEN", {T1: full}), mock.patch.object(
                pipeline, "_seal_pipeline",
                side_effect=psycopg.errors.QueryCanceled("canceling")):
            for spelling in (T1, T1.replace("-", ""), T1):
                report = worker._understand(
                    self.worker, tenant_id=spelling, now=NOW,
                    understanding=_breaks(_mind()))
                self.assertEqual([f["card_id"] for f in report["failures"]],
                                 [card])
            self.assertEqual(worker._SEEN, {
                T1: [card, *full][:2 * worker.CARDS_LOOKED_AT]})
        self._pass(_mind())
        self.assertEqual(len(self._concluded(card)), 1)

    def test_while_people_have_the_loop_and_the_ai_is_off(self):
        card = self._left_behind("No light on the eighth floor.")
        mode = se.activate_serious_event_mode(
            self.conn, tenant_id=T1, actor_ref=SEAT, now=NOW,
            reason="Water main break across the campus", ttl_minutes=30)
        try:
            self._pass()
            self.assertEqual(len(self._concluded(card)), 1)
        finally:
            se.stand_down_serious_event_mode(
                self.conn, tenant_id=T1, mode_id=mode.mode_id, actor_ref=SEAT,
                reason="The main is closed again", now=NOW)

    def test_a_landing_folded_before_anybody_saw_it_is_found_by_the_round(self):
        """Two cards a beat, so one round is as many beats as half the campus
        has cards. It stands at the card itself, behind five others: it has to
        begin again and to go on. A card that no reading ever touched gets no
        conclusion."""
        never_read = self._sql(
            "INSERT INTO spine.cards (tenant_id, card_id, base) SELECT %s, "
            "unnest(%s::uuid[]), 'triage_review' RETURNING card_id::text",
            T1, [str(uuid.UUID(int=n)) for n in range(1, 6)])
        card = self._left_behind("No light on the eleventh floor.")
        fold_staging(self.conn, tenant_id=T1)
        [(cards, unfolded)] = self._sql(
            "SELECT (SELECT count(*) FROM spine.cards), (SELECT count(*) FROM "
            "spine.event_staging WHERE NOT folded)")
        self.assertEqual(unfolded, 0)
        with _round_at(LAST), mock.patch.object(worker, "_SEEN", {}, create=True):
            self.assertEqual(worker._half_read_cards(
                self.worker, tenant_id=T1), [], "a look at every landing ever")
        with mock.patch.object(worker, "CARDS_LOOKED_AT", 2, create=True), \
                _round_at(card):
            for _ in range(cards // 2 + 2):
                self.assertEqual(self._pass()["errors"], {})
        self.assertEqual(len(self._concluded(card)), 1)
        for other, in never_read:
            self.assertEqual(self._concluded(other), [], "nobody read it")


class WhatIsOnRecord(unittest.TestCase):
    """The reports here are put on record by hand, with the runs of one reading
    or two in the form `record_step` gives them. The rule: once any reading left
    a question for the person who reported, and any reading, or the intake's own
    sign of distress, says that this person may be in danger, the conclusion
    says that the question is the responder's."""
    _sql = TheReadingThatNeverEnded._sql
    _concluded = TheReadingThatNeverEnded._concluded
    _worker = TheReadingThatNeverEnded._worker
    _pass = TheReadingThatNeverEnded._pass

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.conn.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def setUp(self):
        self.worker = self._worker()
        self.enterContext(mock.patch.object(worker, "_SEEN", {}))
        self.enterContext(mock.patch.object(worker, "_ROUND", {T1: LAST}))

    def _half_read(self, *readings, distress=False, at_once=False,
                   reporters=("wren@example.edu",)):
        """`readings`: `{step: the model's answer}` each. `at_once` gives every
        run of the card the same `created_at`."""
        card = str(uuid.uuid4())
        reports = [str(uuid.uuid4()) for _ in reporters]
        self.conn.execute(
            "INSERT INTO spine.cards (tenant_id, card_id, base, overlay) VALUES "
            "(%s, %s, 'triage_review', %s)",
            (T1, card, "engaged" if distress else "none"))
        for report, who in zip(reports, reporters):
            self.conn.execute(
                "INSERT INTO spine.reports (report_id, tenant_id, card_id, "
                "source_channel, verification_tier, reporter_ref, content_text, "
                "provenance, intake_priority) VALUES (%s, %s, %s, 'member_web', "
                "'unverified', %s, 'the door does not open', '{}', 'normal')",
                (report, T1, card, who))
        with self.conn.transaction() if at_once else contextlib.nullcontext():
            for reading in readings:
                for step, answer in reading.items():
                    record_step(
                        self.conn, tenant_id=T1, card_id=card, step=step,
                        model_id="stub-model", model_version="v0",
                        prompt="scripted", response=answer,
                        input_refs=[f"report:{r}" for r in reports])
        self.conn.execute(
            "INSERT INTO spine.event_staging (tenant_id, card_id, literal, "
            "payload) VALUES (%s, %s, 'understand.card_landed', '{}')",
            (T1, card))
        return card

    def _mark(self, card):
        [(literal, said)] = self._concluded(card)
        self.assertEqual((literal, said["build_failed"]), (
            "understand.pipeline_degraded", "ReadingNotConcluded"))
        self.assertIn(said.get("clarify_responder_only", "absent"),
                      (True, "absent"))
        return "clarify_responder_only" in said

    def test_the_mark_is_only_ever_added(self):
        """Every pair of readings, in both orders, with the runs one after the
        other or all at the same moment, with the sign of distress or without."""
        def left(danger=None, asked=None, **answers):
            say = {step: loop._confident(step) for step in ("u1", "u4", "u6")}
            for step, more in {**({danger: DANGER[danger]} if danger else {}),
                               **({"u6": QUESTION} if asked else {})}.items():
                say[step] = {**say[step], **more}
            return {**say, **answers}, danger is not None, bool(asked)
        nothing = Abstained(cause="transport_error")
        kinds = {
            "ended before its first answer": ({}, False, False),
            "no danger, no question": left(),
            "no danger, a question": left(asked=True),
            "danger by u1, no question": left("u1"),
            "danger by u1, a question": left("u1", asked=True),
            "danger by u4, a question": left("u4", asked=True),
            "danger by u1, u6 refused": left(
                "u1", u6=Abstained(cause="refusal")),
            "no step answered": left(u1=nothing, u4=nothing, u6=nothing),
        }
        wrong = []
        for (one, (first, danger1, asked1)), (two, (then, danger2, asked2)) in (
                itertools.product(kinds.items(), repeat=2)):
            for distress, at_once in itertools.product((False, True), repeat=2):
                card = self._half_read(first, then, distress=distress,
                                       at_once=at_once)
                self.assertTrue(pipeline.conclude_half_read(
                    self.worker, tenant_id=T1, card_id=card))
                rule = (asked1 or asked2) and (danger1 or danger2 or distress)
                if self._mark(card) is not rule:
                    wrong.append((one, two, f"{distress=}", f"{at_once=}", rule))
        self.assertEqual(wrong, [], f"{len(wrong)} of {4 * len(kinds) ** 2}")

    def test_a_question_whose_words_are_gone_still_counts(self):
        """The person who reported erased their words, or the report is of two
        people and the question was never kept: nobody can look any more
        whether there was one, and the reading itself would have said so."""
        danger = {"u1": {**loop._confident("u1"), "emergency_like": True},
                  "u6": {**loop._confident("u6"), **QUESTION}}
        calm = {**danger, "u1": loop._confident("u1")}
        for reading, rule in ((danger, True), (calm, False)):
            erased = self._half_read(reading)
            [(key,)] = self._sql("SELECT dek_id::text FROM spine.dek_registry "
                                 "WHERE card_id = %s", erased)
            shred_envelope(self.conn, tenant_id=T1, dek_id=key)
            two = self._half_read(reading, reporters=(
                "wren@example.edu", "tam@example.edu"))
            self.assertEqual(self._sql(
                "SELECT card_id::text, prose FROM spine.ai_prose WHERE "
                "card_id = ANY(%s::uuid[]) AND prose <> '{}'", [erased, two]),
                [])
            for card in (erased, two):
                self.assertTrue(pipeline.conclude_half_read(
                    self.worker, tenant_id=T1, card_id=card))
                self.assertIs(self._mark(card), rule)

    def test_an_output_that_nobody_can_read(self):
        """The database asks no form of `ai_runs.output`, and such a row can
        never be corrected. Every report has its conclusion in one beat, and a
        danger that another reading saw still counts."""
        cards = []
        for danger in (True, False):
            for odd in ("null", "[]", '["emergency_like"]', '"critical"', "42",
                        "true", "{}", '{"emergency_like": null, "urgency": 4}',
                        '{"urgency": ["critical"], "self": 1}',
                        '{"_prose_withheld": 7, "urgency": {"critical": 1}}',
                        "1" + 5000 * "0"):
                card = self._half_read({
                    "u1": {**loop._confident("u1"), "emergency_like": danger},
                    "u6": {**loop._confident("u6"), **QUESTION}})
                for step in ("u1", "u4", "u6"):
                    self.conn.execute(
                        "INSERT INTO spine.ai_runs (tenant_id, card_id, step, "
                        "model_id, model_version, prompt_hash, input_refs, "
                        "output) VALUES (%s, %s, %s, 'stub-model', 'v0', "
                        "'\\x01', '[]', %s)", (T1, card, step, odd))
                cards.append((card, odd[:40], danger))
        out = self._pass()
        self.assertEqual(out["errors"], {})
        for card, odd, danger in cards:
            with self.subTest(odd, danger=danger):
                self.assertIs(self._mark(card), danger)

    def test_one_spelling_of_a_campus_and_a_card(self):
        """PostgreSQL reads a UUID in capitals or without its hyphens as the
        same one. So do the lease and what a worker remembers of a campus."""
        card, other = self._half_read({}), self._worker()
        spellings = [(T1.replace("-", ""), card), (T1, card.upper()),
                     (T1.upper(), "{" + card + "}")]
        for held, asked in [((T1, card), s) for s in spellings] + [
                (s, (T1, card)) for s in spellings]:
            with self.subTest(held=held, asked=asked), pipeline._card_lease(
                    self.worker, *held):
                self.assertFalse(pipeline.conclude_half_read(
                    other, tenant_id=asked[0], card_id=asked[1]))
        self.assertEqual(self._concluded(card), [])
        for tenant, _ in spellings:
            self.assertIn(card, worker._half_read_cards(
                self.worker, tenant_id=tenant))
        self.assertEqual((list(worker._SEEN), list(worker._ROUND)), ([T1], [T1]))

    def test_no_transaction_stays_open(self):
        """On a connection that opens one by itself, with half-read cards or
        without, and when the look refuses. The lease is refused there, and that
        is an error, not a reading that still runs."""
        self.worker.autocommit = False
        for _ in range(2):
            worker._half_read_cards(self.worker, tenant_id=T1)
            self.assertEqual(self.worker.info.transaction_status,
                             TransactionStatus.IDLE)
            card = self._half_read({})
        with self.assertRaisesRegex(ValueError, "AUTOCOMMIT"):
            pipeline.conclude_half_read(self.worker, tenant_id=T1, card_id=card)
        with self.assertRaises(TenancyContextError):
            worker._half_read_cards(self.worker, tenant_id=str(uuid.uuid4()))
        self.assertEqual(self.worker.info.transaction_status,
                         TransactionStatus.IDLE)

    def test_what_the_memory_drops_the_round_finds(self):
        """Six reports that cannot be concluded, and a worker that looks at one
        card a beat. It remembers no more than its two looks can find, no card
        twice, and still tries every one again and again."""
        cards = [self._half_read({}) for _ in range(6)]
        [(all_cards,)] = self._sql("SELECT count(*) FROM spine.cards")
        tried = []

        def fails(conn, **how):
            tried.append(how["card_id"])
            raise psycopg.errors.QueryCanceled("canceling statement")
        with mock.patch.object(worker, "conclude_half_read", fails), \
                mock.patch.object(worker, "CARDS_LOOKED_AT", 1):
            worker._conclude_half_read(self.worker, tenant_id=T1,
                                       out={"errors": {}})
            fold_staging(self.conn, tenant_id=T1)
            for _ in range(2 * (all_cards + 2)):
                worker._conclude_half_read(self.worker, tenant_id=T1,
                                           out={"errors": {}})
                kept = worker._SEEN[T1]
                self.assertLessEqual(len(kept), 2)
                self.assertEqual(len(kept), len(set(kept)))
            self.assertGreaterEqual(min(map(tried.count, cards)), 2)
            found = worker._half_read_cards(self.worker, tenant_id=T1)
            before = list(worker._SEEN[T1])
            found.append("somebody else's")
            self.assertEqual(worker._SEEN[T1], before)
        for card in cards:
            self.assertTrue(pipeline.conclude_half_read(
                self.worker, tenant_id=T1, card_id=card))


class WhatEndsTheStep(unittest.TestCase):
    """Before its last report, and with it the beat. No database."""

    def _step(self, conclude, looks=("one", "two")):
        self.conn, self.tried = SimpleNamespace(closed=False), []

        def one(_conn, *, tenant_id, card_id):
            self.tried.append(card_id)
            return conclude()
        with mock.patch.object(worker, "_half_read_cards",
                               side_effect=[looks]) as self.looked, \
                mock.patch.object(worker, "conclude_half_read", one):
            worker._conclude_half_read(self.conn, tenant_id=T1,
                                       out={"errors": {}})

    def test_a_stop_request(self):
        with mock.patch.object(worker, "_STOPPING", True):
            self._step(lambda: True)
        self.assertEqual((self.looked.call_count, self.tried), (0, []))
        with mock.patch.object(worker, "_STOPPING", False):
            self._step(lambda: setattr(worker, "_STOPPING", True) or True)
        self.assertEqual(self.tried, ["one"])

    def test_a_connection_that_breaks_is_the_beats_to_know(self):
        with self.assertRaises(psycopg.InterfaceError):
            self._step(mock.Mock(side_effect=psycopg.InterfaceError("broken")))
        self.assertEqual(self.tried, ["one"])
        with self.assertRaises(psycopg.InterfaceError):
            self._step(None, looks=psycopg.InterfaceError("broken"))

    def test_a_connection_found_closed_at_the_end(self):
        """Nothing raised, and the next step must not begin on it."""
        with self.assertRaises(psycopg.OperationalError):
            self._step(lambda: setattr(self.conn, "closed", True) or False)
        self.assertEqual(self.tried, ["one", "two"])


if __name__ == "__main__":
    unittest.main()
