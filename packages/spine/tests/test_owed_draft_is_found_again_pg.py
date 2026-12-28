"""A ROUTED CARD THAT LOST ITS DRAFT IS FOUND AGAIN, AND DRAFTED ONCE.

Routing commits, then drafting starts. An error, a dying worker or a
serious-event mode between the two left a card that no organ looked at again:
routed, on a named desk, and no notice for the people it concerns.

`TheLostDraft` drives only `worker.beat` on the fictional campus of
`test_living_loop` and reads the record: every test in it is red without the
block `_redraft_owed`. `TheQuestion` holds the other side: who is never drafted
for, how often a card is tried, and what the question costs.

Fictional data only.
"""
import contextlib
import json
import threading
import time
import unittest
from datetime import timedelta
from unittest import mock

import psycopg
from psycopg.conninfo import make_conninfo

from packages.spine import worker
from packages.spine.assign import store
from packages.spine.notify import compose, draft, lifecycle, send
from packages.spine.notify import serious_event as se
from packages.spine.notify.templates import NoLawfulTemplate
from packages.spine.protect import discharge_audience
from packages.spine.route.apply import override
from packages.spine.tests import db_util
from packages.spine.tests import test_living_loop as loop
from packages.spine.triage.ratify import ratify
from packages.spine.understand import pipeline

T1 = loop.T1
NOW = loop.NOW
SEAT = loop.SEAT
APP_DSN = make_conninfo(db_util.DSN, options="-c role=spine_app")
A_PASSING_ERROR = psycopg.errors.QueryCanceled("canceling statement")


class Killed(BaseException):
    """The process is gone: no `except Exception` runs and nothing more is
    written. The connection is replaced, as a new process would."""


class Campus:
    """One campus, a worker's own connection on it, and reads of the record."""

    _report = loop.LivingLoop._report
    _sign_in = loop.LivingLoop._sign_in
    _understanding = loop.LivingLoop._understanding

    @classmethod
    def _open(cls):
        loop.prepare_living_campus(cls)
        cls.addClassCleanup(cls.conn.close)

    def setUp(self):
        self.worker = self._worker()

    def _worker(self):
        conn = worker._connect(APP_DSN, T1)
        self.addCleanup(conn.close)
        return conn

    def _pass(self, conn=None, now=NOW, understanding=None):
        return worker.beat(conn or self.worker, tenant_id=T1, now=now,
                           understanding=understanding or self._understanding(),
                           window_at=lambda _now: "business_hours")

    def _urgent_mind(self):
        """A mind whose U4 says: urgent, and somebody's safety is at stake."""
        mind = self._understanding("urgent")
        return mind._replace(call=lambda step, *how: {
            **mind.call(step, *how),
            **({"safety_adjacent": True} if step == "u4" else {})})

    def _passes(self, n, **how):
        return [self._pass(**how) for _ in range(n)]

    def _sql(self, sql, *params):
        with self.conn.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchall() if cur.description else []

    def _drafts(self, card):
        return self._sql(
            "SELECT state, urgency, safety_adjacent, owner_ref, audience_idx "
            "FROM spine.notices WHERE tenant_id = %s AND card_id = %s "
            "ORDER BY created_at", T1, card)

    def _staged(self, card, literal):
        return self._sql(
            "SELECT count(*) FROM spine.event_staging WHERE tenant_id = %s "
            "AND card_id = %s AND literal = %s", T1, card, literal)[0][0]

    def _axes(self, card):
        return self._sql("SELECT base, protect FROM spine.cards WHERE "
                         "tenant_id = %s AND card_id = %s", T1, card)[0]

    def _ratified(self, urgency="urgent", safety_adjacent=True):
        """A card a person carried out of triage with their own class."""
        [(card,)] = self._sql(
            "INSERT INTO spine.cards (tenant_id, base) VALUES "
            "(%s, 'triage_review') RETURNING card_id::text", T1)
        ratify(self.conn, tenant_id=T1, card_id=card,
               issue_class="utility.electric_power", entity_ref=loop.HALL,
               urgency=urgency, safety_adjacent=safety_adjacent,
               actor_ref=SEAT, reason="the hall is dark")
        return card

    @contextlib.contextmanager
    def _drafting(self, *raises):
        """The first calls of `assess_and_draft` raise these, the rest work."""
        real, left = worker.assess_and_draft, list(raises)

        def once(conn, **how):
            if left:
                raise left.pop(0)
            return real(conn, **how)
        with mock.patch.object(worker, "assess_and_draft", once):
            yield

    def _dies(self, where, name, after=True):
        """One pass of a worker that dies at `name`, then a new worker."""
        real = getattr(where, name)

        def dying(*args, **how):
            if after:
                real(*args, **how)
            raise Killed(name)
        with mock.patch.object(where, name, dying), \
                self.assertRaises(Killed):
            self._pass()
        self.worker.close()
        self.worker = self._worker()


class TheLostDraft(Campus, unittest.TestCase):
    """Each way to lose a draft; then five passes; then exactly one draft."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls._open()

    def _found_once(self, card, urgency="elevated", safety_adjacent=False,
                    now=NOW):
        self.assertEqual(self._staged(card, "route.resolved"), 1,
                         "the story did not lose a draft, but a routing")
        for out in self._passes(5, now=now):
            self.assertEqual(out["errors"], {})
        self.assertEqual(
            self._drafts(card),
            [("draft", urgency, safety_adjacent, loop.DESK, 0)],
            "a routed card whose draft was lost must have exactly one draft, "
            "with the class its first try would have used")
        self.assertEqual(self._staged(card, "notice.drafted"), 1)
        self.assertEqual(self._axes(card), ("active", "guiding"))

    def test_one_passing_error(self):
        card = self._report("The hall has no power, says a first report.")
        with self._drafting(A_PASSING_ERROR):
            self._pass(understanding=self._urgent_mind())
        self._found_once(card, "urgent", True)

    def test_one_passing_error_while_the_notice_is_composed(self):
        card = self._report("The hall has no power, says a second report.")
        real, left = draft.compose_notice, [A_PASSING_ERROR]

        def once(conn, **how):
            if left:
                raise left.pop()
            return real(conn, **how)
        with mock.patch.object(draft, "compose_notice", once):
            self._pass()
        self._found_once(card)

    def test_one_passing_error_on_a_card_a_person_ratified(self):
        card = self._ratified("urgent", True)
        with self._drafting(A_PASSING_ERROR):
            self._pass()
        self._found_once(card, "urgent", True)

    def test_a_worker_that_dies_after_the_routing(self):
        card = self._report("The hall has no power, says a third report.")
        self._dies(worker, "assess_and_draft", after=False)
        self.assertEqual(self._staged(card, "impact.assessed"), 0)
        self._found_once(card)

    def test_a_worker_that_dies_after_the_snapshot(self):
        card = self._report("The hall has no power, says a fourth report.")
        self._dies(draft, "seal_assessment")
        self.assertEqual(self._axes(card), ("active", "impact_assessing"))
        self.assertEqual(self._staged(card, "impact.assessed"), 1)
        self._found_once(card)

    def test_a_worker_that_dies_after_the_move_to_guiding(self):
        card = self._report("The hall has no power, says a fifth report.")
        self._dies(draft, "compose_notice", after=False)
        self.assertEqual(self._axes(card), ("active", "guiding"))
        self._found_once(card)

    def test_a_serious_event_mode_that_starts_in_between(self):
        """It rests while the mode is live and drafts when it is over."""
        card = self._report("The hall has no power, says a sixth report.")
        real, mode = worker.understand_and_route, []

        def then_the_mode_starts(conn, **how):
            walked = real(conn, **how)
            mode.append(se.activate_serious_event_mode(
                self.conn, tenant_id=T1, actor_ref=SEAT, now=NOW,
                reason="Water main break across the campus", ttl_minutes=30))
            return walked
        try:
            with mock.patch.object(worker, "understand_and_route",
                                   then_the_mode_starts):
                self._pass()
            self._passes(3)
            self.assertEqual(self._axes(card), ("active", "impact_assessing"))
            self.assertEqual((self._drafts(card),
                              self._staged(card, "impact.assessed")), ([], 0),
                             "the machine drafted while people had the loop")
        finally:
            se.stand_down_serious_event_mode(
                self.conn, tenant_id=T1, mode_id=mode[0].mode_id,
                actor_ref=SEAT, reason="The main is closed again",
                now=NOW + timedelta(minutes=1))
        self._found_once(card, now=NOW + timedelta(minutes=2))


class TheQuestion(Campus, unittest.TestCase):
    """Who is owed, who is not, how often a card is tried, what it costs."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls._open()

    def setUp(self):
        """A worker that has gone on for hours, whenever the tests began."""
        super().setUp()
        self.enterContext(mock.patch.object(
            worker, "_undisturbed_since", time.monotonic() - 9999))

    def tearDown(self):
        """No card of one test is owed in the next."""
        self._sql("UPDATE spine.cards SET base = 'routing_exception' "
                  "WHERE tenant_id = %s AND base = 'active'", T1)

    def _seal(self, card, literal, payload, ago=0):
        self._sql(
            "INSERT INTO spine.event_staging (tenant_id, card_id, literal, "
            "payload, created_at) VALUES (%s, %s, %s, %s, "
            "now() - make_interval(secs => %s))",
            T1, card, literal, json.dumps(payload), ago)

    def _routed(self, *, ago=0, tries=0, tried_ago=0, place=loop.HALL,
                resolve="owner_assigned", slot=False, **routing):
        """A card the machine routed `ago` seconds ago, that lost its draft
        `tries` times after the snapshot, the last time `tried_ago` ago; with
        `slot`, after its audience was seated."""
        [(card,)] = self._sql(
            "INSERT INTO spine.cards (tenant_id, base, resolve, protect) "
            "VALUES (%s, 'active', %s, %s) RETURNING card_id::text",
            T1, resolve, "guiding" if slot else "impact_assessing")
        if slot:
            self._sql("INSERT INTO spine.audiences (tenant_id, card_id, "
                      "audience_idx) VALUES (%s, %s, 0)", T1, card)
        self._route(card, ago=ago, place=place, **routing)
        for _ in range(tries):
            self._seal(card, "impact.assessed", {
                "recipient_count": 4,
                "_actor": {"type": "system_job", "ref": "criteria"}},
                tried_ago)
        return card

    def _route(self, card, ago=0, place=loop.HALL, **routing):
        self._seal(card, "route.resolved", {
            "owner_ref": loop.DESK, "issue_class": "utility.electric_power",
            "issue_class_run": "00000000-0000-4000-8000-0000000000aa",
            "backups": [], "reached": [place], "unknown_entities": [],
            "_actor": {"type": "system_job", "ref": "route.resolve"},
            **routing}, ago)

    def _owed(self, card):
        return bool(worker._owed_drafts(self.worker, tenant_id=T1,
                                        card_id=card))

    def _redraft(self, conn=None, now=NOW):
        return worker._redraft_owed(conn or self.worker, tenant_id=T1, now=now)

    # ── who is not owed ────────────────────────────────────────────────
    def _left_alone(self, card, drafts=0, looks=0):
        """Three passes: not tried, and so neither drafted nor failed."""
        for out in self._passes(3):
            self.assertNotIn("owed_draft", out)
        self.assertEqual((len(self._drafts(card)),
                          self._staged(card, "impact.assessed")),
                         (drafts, looks))

    def test_a_draft_a_person_ended_is_not_drafted_again(self):
        for act in (lifecycle.reject_notice, lifecycle.withdraw_notice):
            with self.subTest(act=act.__name__):
                card = self._report(f"No power in the hall: {act.__name__}")
                self._pass()
                [(notice,)] = self._sql(
                    "SELECT notice_id::text FROM spine.notices "
                    "WHERE tenant_id = %s AND card_id = %s", T1, card)
                act(self.conn, tenant_id=T1, notice_id=notice, actor_ref=SEAT,
                    reason="nobody needs this one")
                self._left_alone(card, drafts=1, looks=1)

    def test_an_audience_a_person_discharged_gets_no_draft(self):
        card = self._report("No power in the hall, and a person sees to it.")
        self._dies(draft, "compose_notice", after=False)
        self.assertTrue(self._owed(card))
        self._sql("INSERT INTO spine.audiences (tenant_id, card_id, "
                  "audience_idx) VALUES (%s, %s, 1)", T1, card)
        discharge_audience(self.conn, tenant_id=T1, card_id=card,
                           audience_idx=0, actor_ref=SEAT,
                           reason="everyone was told in person")
        self.assertEqual(self._axes(card), ("active", "guiding"),
                         "with another audience waiting the track stays open")
        self._left_alone(card, looks=1)

    def test_a_card_placed_by_hand_is_not_drafted_yet_2156(self):
        """Not yet: issue #2156 is open, and nobody ruled that it stay so.
        Whoever closes it changes this test."""
        [(card,)] = self._sql(
            "INSERT INTO spine.cards (tenant_id, base) VALUES "
            "(%s, 'routing_exception') RETURNING card_id::text", T1)
        override(self.conn, tenant_id=T1, card_id=card, owner_ref=loop.DESK,
                 actor_ref=SEAT, reason="the night desk takes this")
        self.assertEqual(self._axes(card), ("active", "impact_assessing"))
        self._left_alone(card)

    def test_a_confirmed_repair_gets_no_draft_if_a_person_can_end_it(self):
        over = self._routed(resolve="verified_resolved", slot=True, tries=1)
        self._left_alone(over, looks=1)
        discharge_audience(self.conn, tenant_id=T1, card_id=over,
                           audience_idx=0, actor_ref=SEAT,
                           reason="it was repaired before anyone was warned")
        self.assertEqual(self._axes(over), ("active", "protect_complete"))

    def test_a_card_that_only_a_draft_can_end_gets_one(self):
        """Work reported done may come back (`resolve_reopen`); and a card
        without a slot has nothing that a person could discharge."""
        for state in ({"resolve": "work_done", "slot": True, "tries": 1},
                      {"resolve": "work_done"},
                      {"resolve": "verified_resolved"}):
            with self.subTest(**state):
                card = self._routed(**state)
                self._redraft()
                self.assertEqual(len(self._drafts(card)), 1)

    def test_a_pass_that_can_route_nothing_drafts_nothing(self):
        card = self._routed()
        out = worker.beat(self.worker, tenant_id=T1)
        self.assertEqual((out["errors"], self._drafts(card)), ({}, []))
        self._pass()
        self.assertEqual(len(self._drafts(card)), 1)

    def test_a_card_shielded_since_its_routing_gets_no_draft(self):
        card = self._report("No power in the hall, and it is about a person.")
        self._dies(worker, "assess_and_draft", after=False)
        self._sql("UPDATE spine.reports SET shield_level = 'elevated' "
                  "WHERE card_id = %s", card)
        self.assertTrue(self._owed(card))
        self._left_alone(card)

    def test_a_card_that_is_not_active_is_not_owed(self):
        card = self._routed()
        self.assertTrue(self._owed(card))
        for base, resolve, prior in (
                ("merged", "none", None), ("closed_not_campus", "none", None),
                ("closed_unverified", "closed_unverified", None),
                ("reopened_for_correction", "none", "closed_not_campus"),
                ("triaged", "none", None), ("routing_exception", "none", None)):
            with self.subTest(base=base):
                self._sql("UPDATE spine.cards SET base = %s, resolve = %s, "
                          "prior_terminal = %s WHERE card_id = %s",
                          base, resolve, prior, card)
                self.assertFalse(self._owed(card))

    def test_nobody_affected_is_recorded_once_and_left(self):
        card = self._routed(place=loop.ANNEX)
        for _ in range(3):
            self.assertEqual(self._redraft(), {"drafted": 0, "failures": []})
        self.assertEqual(self._axes(card), ("active", "impact_estimated"))
        self.assertEqual((self._drafts(card),
                          self._staged(card, "impact.assessed")), ([], 1))

    def test_what_a_person_did_since_the_question_counts(self):
        """The card is asked about again when its turn comes."""
        card = self._routed(tries=1)
        self._sql("UPDATE spine.cards SET protect = 'guiding' "
                  "WHERE card_id = %s", card)
        self._sql("INSERT INTO spine.audiences (tenant_id, card_id, "
                  "audience_idx) VALUES (%s, %s, 0)", T1, card)
        ask, acted = worker._owed_drafts, []

        def then_a_person_acts(conn, *, tenant_id, card_id=None):
            owed = ask(conn, tenant_id=tenant_id, card_id=card_id)
            if card_id is None and owed:
                acted.append(discharge_audience(
                    self.conn, tenant_id=T1, card_id=card, audience_idx=0,
                    actor_ref=SEAT, reason="everyone was told in person"))
            return owed
        with mock.patch.object(worker, "_owed_drafts", then_a_person_acts):
            self.assertEqual(self._redraft(), {"drafted": 0, "failures": []})
        self.assertEqual(len(acted), 1)
        self.assertEqual((self._drafts(card),
                          self._staged(card, "impact.assessed")), ([], 1))

    # ── one draft for one routing ──────────────────────────────────────
    def test_a_card_routed_again_gets_a_new_draft_beside_its_old_one(self):
        card = self._report("No power in the hall, and later again.")
        self._pass()
        self.assertEqual(len(self._drafts(card)), 1)
        self._sql("UPDATE spine.audiences SET status = 'served' "
                  "WHERE card_id = %s", card)
        self._sql("UPDATE spine.cards SET protect = 'impact_assessing' "
                  "WHERE card_id = %s", card)
        self.assertFalse(self._owed(card))
        self._route(card, ago=3600)     # newer by its place, not by its clock
        for _ in range(3):
            self._redraft()
        self.assertEqual(len(self._drafts(card)), 2)

    def test_a_second_worker_between_the_routing_and_the_draft(self):
        """Two workers overlap at every deploy: the second sees a card routed
        and not drafted while the first is about to draft it."""
        other = self._worker()
        for ratified, source in ((False, "understand_and_route"),
                                 (True, "route_card")):
            with self.subTest(source=source):
                card = (self._ratified() if ratified else
                        self._report("No power, and two workers see it."))
                real, seen = getattr(worker, source), []

                def then_the_other(conn, **how):
                    result = real(conn, **how)
                    if conn is self.worker:
                        seen.append(self._redraft(other)["drafted"])
                    return result
                with mock.patch.object(worker, source, then_the_other):
                    self.assertEqual(self._pass()["errors"], {})
                self.assertEqual(seen, [1])
                self.assertEqual(len(self._drafts(card)), 1)

    def test_two_workers_that_ask_at_the_same_moment(self):
        """Both see the card owed, and each waits a moment for the other
        before it drafts: under the lease the other never comes."""
        for seated in (False, True):
            with self.subTest(seated=seated):
                card = self._routed()
                if seated:
                    with self._no_sentence():
                        self._redraft()
                self._both_at_once()
                self.assertEqual((len(self._drafts(card)),
                                  self._staged(card, "impact.assessed")),
                                 (1, 1 + seated))

    def _both_at_once(self):
        ask, asked = worker._owed_drafts, threading.Barrier(2, timeout=90)
        real, drafting = worker.assess_and_draft, threading.Barrier(2)

        def together(conn, *, tenant_id, card_id=None):
            owed = ask(conn, tenant_id=tenant_id, card_id=card_id)
            asked.wait()
            return owed

        def side_by_side(conn, **how):
            with contextlib.suppress(threading.BrokenBarrierError):
                drafting.wait(5)
            return real(conn, **how)
        with mock.patch.object(worker, "_owed_drafts", together), \
                mock.patch.object(worker, "assess_and_draft", side_by_side):
            threads = [threading.Thread(target=self._redraft, args=(conn,))
                       for conn in (self.worker, self._worker())]
            for t in threads:
                t.start()
            for t in threads:
                t.join(120)

    def test_a_worker_that_still_thinks_holds_up_no_draft(self):
        """The pass of the older worker goes on after its card has landed with
        a person (D-137). She carries the card on, and the newer worker routes
        it: the draft is there at that pass, not when the thinking ends."""
        thinking, go_on = threading.Event(), threading.Event()
        self.addCleanup(go_on.set)
        mind = self._understanding()

        def slow(step, *how):
            if step == "u7":
                thinking.set()
                go_on.wait(900)     # held open by the test, not by time
            return mind.call(step, *how)
        card = self._report("No power, and a slow mind.")
        newer = self._worker()
        older = threading.Thread(
            target=worker._understand, args=(self.worker,),
            kwargs={"tenant_id": T1, "now": NOW,
                    "understanding": mind._replace(call=slow)})
        with mock.patch.dict(pipeline.BUDGETS, {
                "card_landing_seconds": 3, "first_progress_seconds": 900,
                "hard_timeout_seconds": 900}):
            older.start()
            self.assertTrue(thinking.wait(300))
            for _ in range(900):
                if self._axes(card)[0] == "triage_review":
                    break
                time.sleep(.2)
            ratify(self.conn, tenant_id=T1, card_id=card,
                   issue_class="utility.electric_power", entity_ref=loop.HALL,
                   urgency="critical", safety_adjacent=True, actor_ref=SEAT,
                   reason="the hall is dark")
            out, still = self._pass(newer), older.is_alive()
            during = self._drafts(card)
            go_on.set()
            older.join(300)
        self._pass(newer)
        self.assertTrue(still)
        self.assertEqual(during, [("draft", "critical", True, loop.DESK, 0)],
                         out["ratified"])
        self.assertEqual(self._drafts(card), during)

    def test_a_session_that_dies_while_it_drafts_frees_the_card(self):
        card, dying, other = self._routed(), self._worker(), self._worker()
        meanwhile = []

        def dies(conn, **how):
            if conn is dying:
                meanwhile.append(self._redraft(other))
                conn.pgconn.finish()    # no unlock can be sent any more
                raise Killed("the process is gone")
            return real(conn, **how)
        real = worker.assess_and_draft
        with mock.patch.object(worker, "assess_and_draft", dies):
            with contextlib.suppress(BaseException):
                self._redraft(dying)
            self.assertEqual([[f["card_id"] for f in out["failures"]]
                              for out in meanwhile], [[card]])
            self.assertEqual(self._drafts(card), [])
            for _ in range(100):    # the server notices it on its own time
                if self._redraft(other)["drafted"]:
                    break
                time.sleep(.1)
        self.assertEqual(len(self._drafts(card)), 1)

    # ── the class of the lost draft ────────────────────────────────────
    def test_distress_raises_the_class_as_the_first_try_would(self):
        sealed = self._routed(intake_distress=True)
        since = self._routed()
        self._sql("UPDATE spine.cards SET overlay = 'engaged' "
                  "WHERE card_id = %s", since)
        self._redraft()
        for card in (sealed, since):
            self.assertEqual([d[1:3] for d in self._drafts(card)],
                             [("critical", True)])

    def test_a_class_nobody_can_read_is_shown_as_unclassified(self):
        """No U4 answer on the record: the approver is shown the unclassified
        sentence, and the draft claims no class."""
        card = self._routed()
        self._redraft()
        self.assertEqual(self._sql(
            "SELECT urgency, safety_adjacent, template_id FROM spine.notices "
            "WHERE card_id = %s", card),
            [(None, False, "ordinary.unclassified")])

    # ── it ends ────────────────────────────────────────────────────────
    @contextlib.contextmanager
    def _no_sentence(self, but_for=()):
        """No ratified sentence fits a notice, but for these classes."""
        real = compose.select_and_fill

        def pick(conn, *, urgency, **how):
            if urgency in but_for:
                return real(conn, urgency=urgency, **how)
            raise NoLawfulTemplate("none ratified")
        with mock.patch.object(compose, "select_and_fill", pick), \
                mock.patch.object(worker, "select_and_fill", pick):
            yield

    def test_a_card_that_can_never_be_drafted_is_assessed_once(self):
        """Each pass tries again, and seals nothing for it."""
        with self._no_sentence():
            card = self._report("No power, and no sentence for it.")
            first = self._pass()
            later = [self._redraft() for _ in range(20)]
        failed = {"drafted": 0, "failures": [
            {"card_id": card, "error": "NoLawfulTemplate: none ratified"}]}
        self.assertEqual([first["owed_draft"], *later], [failed] * 21)
        self.assertEqual(self._staged(card, "impact.assessed"), 1)
        self._redraft()     # the trouble is over
        self.assertEqual((len(self._drafts(card)),
                          self._staged(card, "impact.assessed")), (1, 2))

    def test_words_are_looked_for_in_the_class_the_card_has_now(self):
        card = self._routed()
        with self._no_sentence(but_for=("critical",)):
            self._redraft()
            self.assertEqual(self._drafts(card), [])
            self._sql("UPDATE spine.cards SET overlay = 'engaged' "
                      "WHERE card_id = %s", card)
            self._redraft()
        self.assertEqual([d[1] for d in self._drafts(card)], ["critical"])

    # ── for whom the new draft is ──────────────────────────────────────
    def _lives(self, who, since=timedelta(days=-30), until=None):
        """`who` lives in the hall from NOW + `since` to NOW + `until`."""
        self._sql(
            "INSERT INTO spine.memberships (tenant_id, member_ref, entity_ref, "
            "relation, valid_from, valid_to, source, as_of, mirrored_at) "
            "VALUES (%s, %s, %s, 'residence', %s, %s, 'sis.housing', %s, %s)",
            T1, who, loop.HALL, NOW + since, until and NOW + until,
            NOW - timedelta(hours=1), NOW)
        self.addCleanup(self._leaves, who)

    def _leaves(self, who):
        self._sql("UPDATE spine.memberships SET superseded_at = now() WHERE "
                  "tenant_id = %s AND member_ref = %s "
                  "AND superseded_at IS NULL", T1, who)

    def _told(self, card):
        """Whom the send would tell, from the newest assessment of the card:
        the one that an approval binds."""
        [(count, traces)] = self._sql(
            "SELECT recipient_count, inclusion_traces FROM "
            "spine.impact_snapshots WHERE tenant_id = %s AND card_id = %s "
            "ORDER BY created_at DESC, snapshot_id DESC LIMIT 1", T1, card)
        with self.conn.cursor() as cur:
            signed, told, _ = send._signed_audience(
                cur, tenant_id=T1, traces=traces)
        self.assertEqual(len(signed), count)
        return set(told)

    def _lost_after_its_seat(self):
        card = self._routed()
        with self._no_sentence():
            self._redraft()
        self.assertEqual((self._axes(card)[1], len(self._drafts(card)),
                          self._staged(card, "impact.assessed")),
                         ("guiding", 0, 1))
        return card

    def test_the_draft_is_for_those_who_are_there_at_the_new_try(self):
        """Since the first try one person moved in, one moved out, and one
        took back what they had declared."""
        residents = {loop.WREN, loop.OKAFOR, loop.NADIA, loop.TAM}
        self._lives("loop-joss")
        self._sql("INSERT INTO spine.declared_dependencies (tenant_id, "
                  "member_ref, target_ref, target_kind, relation, placed_at) "
                  "VALUES (%s, 'loop-rey', %s, 'space', 'depends on it', %s)",
                  T1, loop.HALL, NOW - timedelta(days=5))
        card = self._lost_after_its_seat()
        self.assertEqual(self._told(card),
                         residents | {"loop-joss", "loop-rey"})
        self._lives("loop-ida")
        self._leaves("loop-joss")
        self._sql("UPDATE spine.declared_dependencies SET revoked_at = now() "
                  "WHERE tenant_id = %s AND member_ref = 'loop-rey'", T1)
        self._redraft()
        self.assertEqual((len(self._drafts(card)),
                          self._staged(card, "impact.assessed")), (1, 2))
        self.assertEqual(self._told(card), residents | {"loop-ida"})

    def test_a_try_a_day_later_looks_at_that_day(self):
        """The first look was over its last day at the second try: who came
        into the time it looks at is told, who went out of it is not."""
        residents = {loop.WREN, loop.OKAFOR, loop.NADIA, loop.TAM}
        self._lives("loop-kit", since=draft.IMPACT_WINDOW[1]
                    + timedelta(hours=12))
        self._lives("loop-lou", until=timedelta(hours=-12))
        card = self._lost_after_its_seat()
        self.assertEqual(self._told(card), residents | {"loop-lou"})
        self._redraft(now=NOW + timedelta(days=1))
        self.assertEqual((len(self._drafts(card)),
                          self._staged(card, "impact.assessed")), (1, 2))
        self.assertEqual(self._told(card), residents | {"loop-kit"})

    def test_a_seated_card_with_nobody_left_is_recorded_once_and_left(self):
        card = self._lost_after_its_seat()
        lost = worker._lost_draft
        with mock.patch.object(worker, "OWED_DRAFT_REST_S", 0):
            with mock.patch.object(worker, "_lost_draft", lambda conn, **how: {
                    **lost(conn, **how), "entities": [loop.ANNEX]}):
                for _ in range(3):
                    self.assertEqual(self._redraft(),
                                     {"drafted": 0, "failures": []})
            self._left_alone(card, looks=2)

    def test_a_day_of_failing_seals_little(self):
        """24 hours on a moved clock, a pass every minute, after two hours
        every ten: one card that no sentence fits, one that fails before its
        seat and one that fails after it, when its notice is written."""
        moved = "(now() + coalesce(nullif(current_setting(" \
                "'test.ahead', true), ''), '0')::interval)"
        for table in ("event_staging", "impact_snapshots"):
            self._sql(f"ALTER TABLE spine.{table} ALTER created_at "
                      f"SET DEFAULT {moved}")
            self.addCleanup(self._sql, f"ALTER TABLE spine.{table} "
                            "ALTER created_at SET DEFAULT now()")

        def at(minute):
            self.worker.execute("SELECT set_config('test.ahead', %s, false)",
                                (f"{minute} minutes",))
            return self._redraft()
        self.addCleanup(at, 0)
        no_words, no_seat, no_notice = cards = [
            self._routed() for _ in range(3)]

        def no_words_for_one(where):
            """`select_and_fill` is not told the card, its caller is."""
            real = getattr(*where)

            def call(conn, *, card_id, **how):
                with self._no_sentence() if card_id == no_words \
                        else contextlib.nullcontext():
                    return real(conn, card_id=card_id, **how)
            return mock.patch.object(*where, call)

        def fails(where, card):
            real = getattr(*where)

            def call(conn, *, card_id, **how):
                if card_id == card:
                    raise RuntimeError("this fails every time")
                return real(conn, card_id=card_id, **how)
            return mock.patch.object(*where, call)

        def sealed(card):
            return self._sql("SELECT count(*) FROM spine.event_staging "
                             "WHERE card_id = %s", card)[0][0] - 1  # routing
        with mock.patch.object(worker, "_OWED_DRAFTS",
                               worker._OWED_DRAFTS.replace("now()", moved)):
            with no_words_for_one((worker, "_draft_again")), \
                    fails((draft, "_estimate_and_guide"), no_seat), \
                    fails((draft, "compose_notice"), no_notice):
                for minute in (*range(120), *range(120, 1440, 10)):
                    self.assertEqual(at(minute)["drafted"], 0)
            self.assertEqual(sealed(no_words), 1)
            for card in (no_seat, no_notice):
                self.assertGreater(sealed(card), 20)
                self.assertLessEqual(sealed(card), 33)
            at(1440 + 65)       # the trouble is over: all within 64 minutes
            self.assertEqual([len(self._drafts(c)) for c in cards], [1, 1, 1])

    def test_the_rest_doubles_up_to_an_hour(self):
        """The tries are read from the record, so a restart changes nothing."""
        for tries, waits in ((1, 0), (2, 60), (3, 120), (6, 960),
                             (12, 960), (13, 3840), (40, 3840)):
            with self.subTest(tries=tries):
                self.assertTrue(self._owed(self._routed(
                    ago=9999, tries=tries, tried_ago=waits + 1)))
                if waits:
                    self.assertFalse(self._owed(self._routed(
                        ago=9999, tries=tries, tried_ago=waits - 30)))

    def test_ten_cards_that_fail_for_ever_do_not_stand_in_front(self):
        bad = {self._routed(ago=60) for _ in range(worker.CARDS_PER_BEAT)}
        good = self._routed()
        real = worker.assess_and_draft

        def some_fail(conn, *, card_id, **how):
            if card_id in bad:
                raise RuntimeError("this one always fails")
            return real(conn, card_id=card_id, **how)
        with mock.patch.object(worker, "assess_and_draft", some_fail):
            for _ in range(30):     # by chance left out 30 times: 11 ** -30
                self._redraft()
        self.assertEqual(len(self._drafts(good)), 1)
        self.assertEqual(sum(self._staged(c, "impact.assessed") for c in bad),
                         0)

    def test_a_card_that_ends_the_worker_ends_it_seldom(self):
        """Nothing is written when a try kills the process, so a card waits
        until the process has proved itself, whatever earlier tries wrote."""
        for tries in (0, 1, 13):
            old, young = [self._routed(ago=ago, tries=tries, tried_ago=5000)
                          for ago in (3600, 60)]
            for lived, owed in ((5, (False, False)), (100, (False, True)),
                                (500, (False, True)), (700, (True, True))):
                with self.subTest(tries=tries, lived=lived), \
                        self._lived(lived):
                    self.assertEqual(
                        (self._owed(old), self._owed(young)), owed)

    def _lived(self, seconds):
        return mock.patch.object(worker, "_undisturbed_since",
                                 time.monotonic() - seconds)

    def test_a_card_that_ends_each_worker_costs_the_others_nothing(self):
        """Its audience was sealed once; each later try ends the process
        before it has written anything. Three starts of the worker."""
        bad = self._routed(ago=3600, tries=1, tried_ago=3500)
        real = worker._draft_again

        def ends(conn, *, card_id, **how):
            if card_id == bad:
                raise Killed("the process is gone")
            return real(conn, card_id=card_id, **how)

        def mark():
            return self._sql("SELECT last_beat_at FROM spine.tenants "
                             "WHERE tenant_id = %s", T1)[0][0]
        with mock.patch.object(worker, "_draft_again", ends):
            for start in range(3):
                with self.subTest(start=start):
                    self.worker.close()
                    self.worker = self._worker()
                    before, lost = mark(), self._routed(ago=60, tries=1)
                    with self._lived(5):
                        new = self._report(f"No power, call {start}.")
                        out = self._pass()
                    self.assertEqual(
                        (out["errors"], out["understanding"]["drafted"],
                         "owed_draft" in out), ({}, 1, False))
                    self.assertNotEqual(mark(), before)
                    with self._lived(100):
                        self.assertEqual(self._pass()["owed_draft"],
                                         {"drafted": 1, "failures": []})
                    with self._lived(700), self.assertRaises(Killed):
                        self._pass()
                    self.assertEqual([len(self._drafts(c)) for c in
                                      (new, lost, bad)], [1, 1, 0])

    def test_a_card_that_ends_the_beat_ends_it_seldom(self):
        """An error of the world leaves the beat, and `run_forever` starts
        over in the same process: the same rest."""
        card = self._routed(ago=3600)
        self.assertTrue(self._owed(card))
        with self._drafting(MemoryError("too many people")), \
                self.assertRaises(MemoryError):
            self._pass()
        self.assertFalse(self._owed(card))
        for out in self._passes(3):
            self.assertNotIn("owed_draft", out)

    def test_one_pass_drafts_for_ten_cards_at_most(self):
        cards = [self._routed() for _ in range(23)]
        self.assertEqual([self._redraft()["drafted"] for _ in range(4)],
                         [10, 10, 3, 0])
        self.assertEqual({len(self._drafts(c)) for c in cards}, {1})

    def test_a_clock_that_was_set_back_holds_nothing_up(self):
        card = self._routed(ago=-3600)      # routed "in an hour"
        self._redraft()
        self.assertEqual(len(self._drafts(card)), 1)

    # ── a failure here costs only this ─────────────────────────────────
    def test_an_error_in_the_block_costs_the_beat_nothing(self):
        well = self._pass()
        with mock.patch.object(worker, "_owed_drafts",
                               side_effect=RuntimeError("no answer")):
            hurt = self._pass()
        self.assertEqual(hurt["errors"],
                         {"owed_draft": "RuntimeError: no answer"})
        self.assertEqual(set(well) | {"errors"}, set(hurt))
        self.assertNotIn("owed_draft", well)

    def test_a_question_that_gets_no_answer_is_ended(self):
        """The last organ leaves the table locked by somebody else."""
        real = worker._member_code
        other = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(other.close)

        free = threading.Timer(60, other.rollback)  # else this test hangs too

        def then_locked(conn, **how):
            free.start()
            other.execute("BEGIN")
            other.execute("LOCK TABLE spine.audiences IN ACCESS EXCLUSIVE MODE")
            return real(conn, **how)
        with mock.patch.object(worker, "_member_code", then_locked):
            hurt = worker.beat(self.worker, tenant_id=T1, now=NOW,
                               window_at=lambda _now: "business_hours",
                               adapter=loop.FakeWire())
        free.cancel()
        other.rollback()
        self.assertEqual(list(hurt["errors"]), ["owed_draft"])
        self.assertIn("QueryCanceled", hurt["errors"]["owed_draft"])
        self.assertEqual(self.worker.execute(
            "SHOW statement_timeout").fetchone(), ("0",))

    def test_a_stopping_worker_starts_no_draft(self):
        card = self._routed()
        with mock.patch.object(worker, "_STOPPING", True):
            self.assertNotIn("owed_draft", self._pass())
            self.assertEqual(self._redraft(), {"drafted": 0, "failures": []})
        self.assertEqual(self._drafts(card), [])

    # ── somebody holds the card ────────────────────────────────────────
    def test_one_open_request_stops_nobody_else(self):
        """The desk acknowledges a card that lost its draft, before or after
        its seat, and that request stays open (held by the test, not by time).
        The started worker goes on: a new report gets its draft, a stop is
        heard. Afterwards the card gets its own, once."""
        for seated in (False, True):
            with self.subTest(seated=seated):
                self._one_open_request(seated)

    def _one_open_request(self, seated):
        card = self._report(f"No power, and the desk is on it. {seated}")
        with mock.patch.object(worker, "_redraft_owed", return_value={}), \
                self._no_sentence() if seated else \
                self._drafting(A_PASSING_ERROR):
            self._pass()
        self.assertEqual((self._axes(card)[1], self._drafts(card)), (
            "guiding" if seated else "impact_assessing", []))
        self._sign_in()
        assigned = self.client.post(f"/api/console/cards/{card}/assign", json={
            "assignee_ref": SEAT, "ack_minutes": 60})
        self.assertEqual(assigned.status_code, 200, assigned.text)
        path = (f"/api/console/assignments/{assigned.json()['assignment_id']}"
                "/acknowledge")
        inside, go_on = threading.Event(), threading.Event()
        self.addCleanup(go_on.set)
        stage, beat, answers, beats = store._stage, worker.beat, [], []

        def stays_open(cur, tenant_id, card_id, literal, payload, *a, **how):
            if literal == "assign.acknowledged":
                inside.set()
                go_on.wait(900)
            return stage(cur, tenant_id, card_id, literal, payload, *a, **how)

        def counted(conn, **how):
            beats.append(beat(conn, **how))
            return beats[-1]

        def until(what):
            """Or until somebody has waited for a lock for 20 seconds."""
            for _ in range(6000):
                if what() or self._sql(
                        "SELECT 1 FROM pg_stat_activity WHERE wait_event_type "
                        "= 'Lock' AND now() - query_start > interval '20 s'"):
                    return
                time.sleep(.1)
        with mock.patch.object(store, "_stage", stays_open), \
                mock.patch.object(worker, "beat", counted), \
                mock.patch.object(worker, "_STOPPING", False):
            press = threading.Thread(daemon=True, target=lambda: answers.append(
                self.client.post(path, json={})))
            run = threading.Thread(daemon=True, target=worker.run_forever, args=(
                APP_DSN,), kwargs={
                    "tenant_id": T1, "interval": 0,
                    "understanding": self._understanding(),
                    "window_at": lambda _now: "business_hours"})
            press.start()
            self.assertTrue(inside.wait(300))
            run.start()
            try:
                until(lambda: len(beats) > 1)
                self.assertGreater(len(beats), 1, "one open request on one "
                                   "card stands the worker still")
                new = self._report(f"There is water in the lift. {seated}")
                until(lambda: self._drafts(new))
                self.assertEqual(len(self._drafts(new)), 1)
                passes = list(beats)    # a stop may cut the next one short
                worker._STOPPING = True
                run.join(300)
                self.assertFalse(run.is_alive(), "it does not hear a stop")
                for out in passes:
                    self.assertEqual(out["owed_draft"], {
                        "drafted": 0, "failures": [], "held": [card]})
                self.assertEqual(self._staged(card, "impact.assessed"), seated)
            finally:
                worker._STOPPING = True
                go_on.set()
                press.join(300)
                run.join(300)
        self.assertEqual([a.status_code for a in answers], [200])
        self._passes(2)
        self.assertEqual((len(self._drafts(card)),
                          self._staged(card, "impact.assessed")),
                         (1, 1 + seated))

    @contextlib.contextmanager
    def _held(self):
        """Another session that holds the cards it is told to hold, until this
        ends. A worker that waits for it is refused after ten seconds: these
        tests turn red, they do not hang."""
        self.worker.execute("SET statement_timeout = '10s'")
        with psycopg.connect(db_util.DSN) as other:
            yield lambda cards, lock: other.execute(
                "SELECT 1 FROM spine.cards WHERE card_id = ANY(%s::uuid[]) "
                + lock, (cards,))

    def test_held_cards_are_named_and_stand_in_nobodys_way(self):
        """As many as one pass takes, held in each way the draft cannot pass."""
        cards = [self._routed(slot=n % 2 == 1, tries=n % 2)
                 for n in range(worker.CARDS_PER_BEAT)]
        free = self._routed()
        named = set()
        with self._held() as hold:
            for n, lock in enumerate(
                    ("FOR UPDATE", "FOR NO KEY UPDATE", "FOR SHARE")):
                hold(cards[n::3], lock)
            for _ in range(30):     # by chance left out 30 times: 11 ** -30
                out = self._redraft()
                named.update(out.get("held", ()))
                self.assertEqual((len(out.get("held", ())) + out["drafted"],
                                  out["failures"]), (len(cards), []))
        self.assertEqual((named, len(self._drafts(free))), (set(cards), 1))
        self.assertEqual([self._staged(c, "impact.assessed") for c in cards],
                         [n % 2 for n in range(len(cards))],
                         "a held card was assessed for nothing")
        self.assertEqual(self._redraft(), {"drafted": 10, "failures": []})
        self.assertEqual({len(self._drafts(c)) for c in cards}, {1})

    def test_a_card_somebody_takes_in_the_middle_of_its_try(self):
        """Right before its assessment is sealed, and right after it."""
        real = draft.seal_assessment
        for lock, sealed in (("FOR UPDATE", 0), ("FOR NO KEY UPDATE", 1)):
            with self.subTest(sealed=sealed), self._held() as hold:
                card = self._routed()

                def taken(*args, **how):
                    out = real(*args, **how) if sealed else None
                    hold([card], lock)
                    return out if sealed else real(*args, **how)
                with mock.patch.object(draft, "seal_assessment", taken):
                    self.assertEqual(self._redraft(), {
                        "drafted": 0, "failures": [], "held": [card]})
                self.assertEqual(self._staged(card, "impact.assessed"), sealed)
            self._redraft()
            self.assertEqual((len(self._drafts(card)),
                              self._staged(card, "impact.assessed")),
                             (1, sealed + 1))

    def _waits(self, conn):
        return conn.execute("SHOW lock_timeout").fetchone()[0]

    def test_only_the_late_try_gives_up_early(self):
        """The first try waits as long as the connection does, and so does
        every step after the late one, also when an error ended the beat."""
        self.worker.execute("SET lock_timeout = '7s'")
        card, seen = self._report("No power, and two errors."), []
        with self._drafting(A_PASSING_ERROR, MemoryError("too many people")):
            real = worker.assess_and_draft

            def noted(conn, **how):
                seen.append(self._waits(conn))
                return real(conn, **how)
            with mock.patch.object(worker, "assess_and_draft", noted):
                with self.assertRaises(MemoryError):
                    self._pass()
                self.assertEqual(self._waits(self.worker), "7s")
                with self._lived(9999):
                    self._pass()
                self.assertEqual(self._waits(self.worker), "7s")
        self.assertEqual(seen, ["7s", "250ms", "250ms"])
        self.assertEqual(len(self._drafts(card)), 1)

    def test_a_connection_that_cannot_be_set_back_is_closed(self):
        """Else every later step would give up early, and nobody would know."""
        class Refused(psycopg.Cursor):
            def execute(self, query, params=None, **how):
                if refusals and params == ("7s",):
                    query, params = refusals.pop(), None
                return super().execute(query, params, **how)
        for times in (1, 2):
            with self.subTest(times=times):
                conn, refusals = self._worker(), ["SELECT 1/0"] * times
                conn.execute("SET lock_timeout = '7s'")
                conn.cursor_factory = Refused
                self._routed()
                self.assertEqual(self._redraft(conn)["drafted"], 1)
                self.assertEqual((conn.closed, refusals), (times == 2, []))
                if times == 1:
                    self.assertEqual(self._waits(conn), "7s")

    # ── what it costs ──────────────────────────────────────────────────
    def test_the_question_does_not_grow_with_the_history(self):
        """Rows read by the question, with a history and with four times it:
        cards at rest and what they left on the record."""
        def rows():
            with self.worker.cursor() as cur:
                cur.execute("EXPLAIN (ANALYZE, FORMAT JSON) "
                            + worker._OWED_DRAFTS, {
                                "tenant": T1, "card": None, "lived": 1e6,
                                "proof": 600, "rest": 60, "limit": 10})
                [plan] = cur.fetchone()[0]
            seen, walk = 0, [plan["Plan"]]
            while walk:
                node = walk.pop()
                walk += node.get("Plans", [])
                if "Relation Name" in node and \
                        node["Relation Name"] != "cards":
                    seen += node["Actual Loops"] * (
                        node["Actual Rows"]
                        + node.get("Rows Removed by Filter", 0))
            return seen

        def history(n):
            self._sql(
                "WITH c AS (INSERT INTO spine.cards (tenant_id, base, resolve, "
                "protect) SELECT %s, 'merged', 'none', 'none' "
                "FROM generate_series(1, %s) RETURNING tenant_id, card_id), "
                "a AS (INSERT INTO spine.audiences (tenant_id, card_id, "
                "audience_idx, status) SELECT tenant_id, card_id, 0, 'served' "
                "FROM c) INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload, folded) "
                "SELECT tenant_id, card_id, l, '{}', true "
                "FROM c, unnest(ARRAY['route.resolved', 'impact.assessed', "
                "'notice.drafted']) l", T1, n)
            self._sql("ANALYZE spine.cards, spine.audiences, "
                      "spine.event_staging")
        for _ in range(3):
            self._routed()
        history(500)
        once = rows()
        history(1500)
        self.assertLessEqual(abs(rows() - once), 10)
        self.assertLess(once, 60)


if __name__ == "__main__":
    unittest.main()
