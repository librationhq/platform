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

from packages.spine import walk, worker
from packages.spine.intake import damper
from packages.spine.notify import serious_event as se
from packages.spine.store.fold import fold_staging
from packages.spine.tests import db_util
from packages.spine.tests import test_living_loop as loop
from packages.spine.triage.ratify import dispose_not_campus, ratify
from packages.spine.understand import pipeline
from packages.spine.understand.contracts import Abstained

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
#: How a worker ends: in the model call of this step, once this is true of the
#: card it reads, and what the steps before it had answered.
ENDINGS = {
    "landed": ("u2", _LANDED, {}),
    "refused": ("u3", "c.base = 'triage_review' AND NOT " + _LANDED,
                {"u2": Abstained(cause="refusal")}),
    "in danger, with a question": (
        "u7", _LANDED + " AND EXISTS (SELECT 1 FROM spine.ai_runs a WHERE "
        "a.card_id = c.card_id AND a.step = 'u6')",
        {"u1": {"emergency_like": True},
         "u6": {"drafted_question": "Which door did you try?"}}),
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
    slow = {**_SLOW, **({"card_landing_seconds": 900} if how == "refused"
                        else {})}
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
            "card_id = %s AND literal = ANY(%s)", card, CONCLUSIONS)

    def _left_behind(self, text, how="landed"):
        """A report that a worker put in front of staff before it ended."""
        card = self._report(text)
        self._a_worker_ends(card, how)
        return card

    def _a_worker_ends(self, card, how="landed"):
        ended = subprocess.run(
            [sys.executable, "-c",
             f"import {__name__} as t; t.the_worker_that_ends({how!r})"],
            env={**os.environ}, capture_output=True, text=True, timeout=300)
        self.assertEqual(ended.returncode, ENDED, ended.stderr[-2000:])
        self.assertEqual((self._base(card), self._concluded(card)),
                         ("triage_review", []))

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

    def _on_an_old_list(self, room, meanwhile):
        """Two workers. This one has three reports on its list and is slow with
        the first; `meanwhile` is what the other does with the second. Whether
        this one read the second too, and what is said of it."""
        first = self._report(f"No light in room {room}.")
        card, asked, did = self._report(f"No light behind room {room}."), [], []
        third = self._report(f"No light above room {room}.")

        def slow(step):
            if step == "u2" and not did:
                did.append("begun")
                meanwhile(card)
                did.append("done")
        with mock.patch.dict(pipeline.BUDGETS, _SLOW):
            out = self._pass(_mind(asked=asked, call=slow))
        self.assertEqual((did, out["errors"]), (["begun", "done"], {}))
        self.assertEqual([len(self._concluded(c)) for c in (first, third)],
                         [1, 1])
        return (card in asked, self._concluded(card),
                self._queue()[card]["assist_state"])

    def test_a_concluded_report_is_not_read_again_from_an_old_list(self):
        """It would get a second conclusion that contradicts the first."""
        def it_ends_and_is_started_again(card):
            self._a_worker_ends(card)
            self._pass(conn=self._worker())

        def an_error_ends_its_reading(card):
            self._pass(_breaks(_mind()), conn=self._worker())
        for room, meanwhile, why in (
                (1, it_ends_and_is_started_again, "ReadingNotConcluded"),
                (2, an_error_ends_its_reading, "AssertionError")):
            with self.subTest(meanwhile.__name__):
                read, concluded, screen = self._on_an_old_list(room, meanwhile)
                self.assertEqual(
                    [(said, how.get("build_failed")) for said, how in concluded],
                    [("understand.pipeline_degraded", why)])
                self.assertEqual((read, screen), (False, "raw_degraded"))

    def test_a_report_without_a_conclusion_is_read_from_an_old_list(self):
        """In front of staff, and its worker ended: this one still reads it."""
        read, concluded, screen = self._on_an_old_list(3, self._a_worker_ends)
        self.assertEqual([said for said, _ in concluded],
                         ["understand.pipeline_completed"])
        self.assertEqual((read, screen), (True, "understood"))

    def test_nothing_comes_between_the_question_and_the_reading(self):
        """The other worker reads the report to its end in the last moment
        before this one has the lease, and ends before the card moves on."""
        card, asked = self._report("No light in the lift."), []
        lease, other = pipeline._card_lease, self._worker()

        def at_the_last_moment(conn, tenant_id, card_id):
            if (conn, card_id) == (self.worker, card):
                with mock.patch.object(walk, "_advance_to_triaged",
                                       side_effect=RuntimeError("it ended")):
                    worker._understand(other, tenant_id=T1, now=NOW,
                                       understanding=_mind())
            return lease(conn, tenant_id, card_id)
        with mock.patch.object(pipeline, "_card_lease", at_the_last_moment):
            out = self._pass(_mind(asked=asked))
        self.assertEqual((asked, out["understanding"]["failures"]), ([], []))
        self.assertEqual(self._base(card), "understanding")
        self._pass(_mind())
        self.assertEqual((self._base(card), [s for s, _ in self._concluded(card)]),
                         ("triaged", ["understand.pipeline_completed"]))

    def test_a_report_put_back_to_waiting_is_read(self):
        """By hand, after a reading that failed: its old conclusion does not
        keep it from being read."""
        for waits in ("received", "understanding"):
            with self.subTest(waits):
                card = self._report(f"No light in the hall, {waits}.")
                self._pass(_breaks(_mind()))
                self.conn.execute("UPDATE spine.cards SET base = %s "
                                  "WHERE card_id = %s", (waits, card))
                self._pass(_mind())
                self.assertEqual(
                    sorted(said for said, _ in self._concluded(card)),
                    CONCLUSIONS)

    def test_the_question_stays_the_responders(self):
        """The dead reading had drafted a question for a person who may be in
        danger: the conclusion says that it never goes back to them."""
        card = self._left_behind("I cannot get out of the stairwell.",
                                 "in danger, with a question")
        self._pass()
        [(_, said)] = self._concluded(card)
        self.assertIs(said.get("clarify_responder_only"), True, json.dumps(said))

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
