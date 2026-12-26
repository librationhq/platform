"""The standing worker does not sleep while people wait for their text.

A beat stops handing rows to the wire once `SEND_BUDGET_SECONDS` are spent. `run_forever` then slept the whole interval
with the rest of the audience `queued`. The budget such a beat spent now counts towards the interval, if the wire took
somebody's message, the beat's report leaves none of its answers in doubt, and no notice stands cut in the middle. The
ways that can fail, each a witness below (or in `test_no_sleep_while_sending_attack_r1`, its reviewer's):

  (1) it still sleeps with a tail waiting, or it never sleeps again once the tail is gone;
  (2) a wire that is down, or that refuses, turns the loop into a busy one;
  (3) a beat starts sooner than the interval after the last one did, so what is bounded per beat (serious-event mode's
      two ordinary notices above all) goes out faster than on a quiet day;
  (4) a stop is not read before the next beat starts;
  (5) the reconnect backoff is skipped, or a connection lost just as a beat ends ends the worker with it;
  (6) a provider that throttles gets no pause, whoever's message met it: a resident's, the on-call's page, a code;
  (7) a word of the report that the loop does not know, or a report that is missing, is read as "all is well";
  (8) a notice cut in the middle never finds the still minute that makes it active, so no human can end it.

The loop is the real `run_forever` over a real database. Time is virtual: a text, a connect and a sleep move it, and
nothing else does. Fictional data only.
"""
import functools
import os
import pathlib
import sys
import unittest
from datetime import timedelta
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.notify.budget import SEND_BUDGET_SECONDS, SendBudget  # noqa: E402
from packages.spine.notify.provider import SendAmbiguous, SendNotAttempted, SendRefused  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import wired_campus as wc  # noqa: E402

T1 = wc.T1


class TheStandingLoop(unittest.TestCase):
    def setUp(self):
        self.addCleanup(db_util.stop_db)
        db_util.start_db()
        self.enterContext(mock.patch.dict(os.environ, SPINE_DATABASE_URL=db_util.DSN, SPINE_TENANT_ID=T1,
                                          SPINE_SESSION_SECRET="test-session-secret"))
        from fastapi.testclient import TestClient
        from packages.spine.api.app import app
        self.client = TestClient(app)
        self.conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(self.conn.close)
        self.ontology = wc.open_release(self.conn)
        self.t, self.sent, self.log, self.starts = 0.0, [], [], []
        start = wc.db_now(self.conn)
        real = worker.beat

        def beat(*a, **kw):
            began = self.t
            self.starts.append(began)
            out = real(*a, **kw)
            self.log.append(("beat", self.t - began))
            return out

        for patch in (mock.patch.object(worker, "wall_clock", lambda: start + timedelta(seconds=self.t)),
                      mock.patch.object(worker, "SendBudget", functools.partial(SendBudget, clock=lambda: self.t)),
                      mock.patch.object(worker, "_sleep_unless_stopped", self.sleep),
                      mock.patch.object(worker, "beat", beat)):
            self.enterContext(patch)
        self.addCleanup(setattr, worker, "_STOPPING", False)

    def sleep(self, seconds):
        """`_sleep_unless_stopped`, on the virtual clock: nothing left to wait is no sleep. The run ends at its
        `self.sleeps`-th sleep."""
        if seconds <= 0:
            return worker._stop_requested()
        self.log.append(("sleep", seconds))
        self.t += seconds
        return worker._stop_requested() or [k for k, _ in self.log].count("sleep") >= self.sleeps

    def approved(self, n):
        notice, _ = wc.drafted(self.conn, self.ontology, {f"{wc.letters()}{'abcdefghij'[i]}": {} for i in range(n)})
        wc.approve(self.client, notice)
        return notice

    def run_the_worker(self, wire, *, sleeps, **kw):
        self.sleeps = sleeps
        return worker.run_forever(db_util.DSN, tenant_id=T1, adapter=wire, **kw)

    def lose_the_connection(self):
        """Every session but this test's own is ended, the worker's among them."""
        self.conn.execute("SELECT pg_terminate_backend(pid) FROM pg_stat_activity WHERE pid <> pg_backend_pid() AND "
                          "datname = current_database() AND backend_type = 'client backend'")

    def states(self, notice):
        return sorted(r[0] for r in wc.rows(self.conn, notice).values())

    def wire(self, seconds, answer=None):
        case = self

        class Wire:
            wire = "fake"

            def send(self, *, endpoint, body, client_ref):
                case.t += seconds
                case.sent.append(endpoint)
                if answer is not None:
                    raise answer
                return f"SM{len(case.sent):032x}"
        return Wire()

    def test_the_whole_audience_is_texted_before_the_first_sleep(self):
        """(1)"""
        notice = self.approved(8)
        self.run_the_worker(self.wire(10.0), sleeps=2)
        self.assertEqual(self.states(notice), ["dispatched"] * 8)
        self.assertEqual(len(self.sent), len(set(self.sent)), "somebody was texted twice")
        # three texts fill a beat's budget: two full beats, the tail, a sleep, an idle beat, a sleep
        self.assertEqual(self.log, [("beat", 30.0), ("beat", 30.0), ("beat", 20.0), ("sleep", worker.BEAT_SECONDS),
                                    ("beat", 0.0), ("sleep", worker.BEAT_SECONDS)])
        self.assertGreaterEqual(self.log[0][1], SEND_BUDGET_SECONDS)

    def test_a_wire_that_is_DOWN_or_REFUSES_sleeps_after_every_beat(self):
        """(2) Each notice's try waits out ten seconds, so the budget runs out with notices still waiting, and
        nobody's message is taken."""
        class Down:
            wire = "fake"

            def open_send(wire, *, endpoint, body, client_ref):
                self.t += 10.0
                raise SendNotAttempted("not attempted: the provider could not be reached")
            send = open_send

        for name, wire in (("down", Down()), ("refuses", self.wire(10.0, SendRefused("no")))):
            with self.subTest(wire=name):
                for _ in range(5):
                    self.approved(1)
                self.log.clear()
                self.run_the_worker(wire, sleeps=3)
                self.assertEqual([k for k, _ in self.log], ["beat", "sleep"] * 3, self.log)
                self.assertGreaterEqual(self.log[0][1], SEND_BUDGET_SECONDS)  # the budget did run out

    def test_no_beat_starts_sooner_than_the_interval_after_the_last_one(self):
        """(3) At the shipped interval, and at a longer one: the budget is counted towards it, never past it."""
        for interval, pauses in ((worker.BEAT_SECONDS, []), (50, [20.0, 20.0])):
            with self.subTest(interval=interval):
                notice = self.approved(8)
                self.log.clear()
                self.starts.clear()
                self.run_the_worker(self.wire(10.0), sleeps=len(pauses) + 1, interval=interval)
                self.assertEqual(self.states(notice), ["dispatched"] * 8)
                self.assertEqual([s for k, s in self.log if k == "sleep"], [*pauses, interval])
                gaps = [b - a for a, b in zip(self.starts, self.starts[1:])]
                self.assertEqual(len(gaps), 2)
                self.assertGreaterEqual(min(gaps), interval)

    def test_a_wire_that_THROTTLES_gets_its_pause(self):
        """(6) One answer in the beat is unsure, as a 429 is, and two texts are taken: the loop sleeps, then sends
        the rest."""
        notice = self.approved(5)
        wire = self.wire(10.0)
        real = wire.send

        def send(**kw):
            ref = real(**kw)
            if len(self.sent) == 2:
                raise SendAmbiguous("throttled by the provider, outcome not certain: HTTP 429")
            return ref
        wire.send = send
        self.run_the_worker(wire, sleeps=2)
        self.assertEqual(self.log, [("beat", 30.0), ("sleep", worker.BEAT_SECONDS),
                                    ("beat", 20.0), ("sleep", worker.BEAT_SECONDS)])
        self.assertEqual(self.states(notice), ["dispatched"] * 4 + ["outcome_ambiguous"])

    def test_a_PAGE_that_meets_the_throttle_gets_its_second_try_after_the_pause(self):
        """(6) Three texts are taken, and then the provider wants 25 quiet seconds. The page that fell due meanwhile
        meets the 429 at the end of that beat. A page has two tries, the second in the next beat's first step: at once
        is into the same throttle, and nobody would page the on-call again."""
        wc.set_roster(self.client)
        notice = self.approved(5)
        wire = self.wire(10.0)
        real, page, quiet_since = wire.send, [], []

        def send(**kw):
            throttled = quiet_since and self.t - quiet_since[-1] < 25.0
            ref = real(**kw)
            if throttled:
                quiet_since.append(self.t)
                raise SendAmbiguous("throttled by the provider, outcome not certain: HTTP 429")
            if len(self.sent) == 3:
                page.append(wc.breach_page(self.conn))
                quiet_since.append(self.t)
            return ref
        wire.send = send
        self.run_the_worker(wire, sleeps=2)
        self.assertEqual([(slot, n, state) for slot, n, state, _ in wc.attempts(self.conn, page[0])],
                         [("primary", 1, "unknown"), ("primary", 2, "accepted")])
        self.assertEqual(self.states(notice), ["dispatched"] * 5)

    def test_a_stop_asked_while_sending_starts_no_further_beat(self):
        """(4)"""
        notice = self.approved(5)
        wire = self.wire(10.0)
        real = wire.send

        def send(**kw):
            if len(self.sent) == 2:
                worker._STOPPING = True
            return real(**kw)
        wire.send = send
        self.run_the_worker(wire, sleeps=1)
        self.assertEqual([k for k, _ in self.log], ["beat"])
        self.assertEqual(self.states(notice), ["dispatched"] * 3 + ["queued"] * 2)

    def test_a_connection_lost_with_people_waiting_still_waits_out_the_backoff(self):
        """(5)"""
        notice = self.approved(5)
        beat = worker.beat

        def second_beat_loses_the_world(*a, **kw):
            if len(self.log) == 1:
                self.log.append(("lost", 0.0))
                raise psycopg.OperationalError("the server went away")
            return beat(*a, **kw)
        with mock.patch.object(worker, "beat", second_beat_loses_the_world):
            self.run_the_worker(self.wire(10.0), sleeps=2)
        self.assertEqual(self.log, [("beat", 30.0), ("lost", 0.0), ("sleep", worker.BACKOFF_SECONDS),
                                    ("beat", 20.0), ("sleep", worker.BEAT_SECONDS)])
        self.assertEqual(self.states(notice), ["dispatched"] * 5)

    def test_a_connection_lost_just_as_a_beat_ends_does_not_end_the_worker(self):
        """(5) What the loop asks the database between two beats meets the dead connection first. It has no answer
        then, so the pause stays, and the next beat finds the loss and reconnects."""
        notice = self.approved(5)
        beat = worker.beat

        def lost_after_the_first(*a, **kw):
            out = beat(*a, **kw)
            if len(self.log) == 1:
                self.lose_the_connection()
            return out
        with mock.patch.object(worker, "beat", lost_after_the_first):
            self.run_the_worker(self.wire(10.0), sleeps=3)
        self.assertEqual(self.log, [("beat", 30.0), ("sleep", worker.BEAT_SECONDS), ("sleep", worker.BACKOFF_SECONDS),
                                    ("beat", 20.0), ("sleep", worker.BEAT_SECONDS)])
        self.assertEqual(self.states(notice), ["dispatched"] * 5)

    def test_a_notice_cut_BETWEEN_two_texts_can_be_ended_with_people_still_waiting(self):
        """(8) The connection is lost with nobody's text under way, so no row is left `sending` and no word of a later
        report tells of the cut: only the notice does, still `dispatching`. (A row left `sending` is swept a minute
        later, and that word alone brings a pause back: the reviewer's case does not need the notice's state.)"""
        notice = self.approved(10)
        lost = []

        def clock():  # the budget asks it before each row
            if len(self.sent) == 1 and not lost:
                lost.append(self.states(notice))
                self.lose_the_connection()
            return self.t
        with mock.patch.object(worker, "SendBudget", functools.partial(SendBudget, clock=clock)), \
                self.assertLogs("packages.spine.worker", "WARNING"):
            self.run_the_worker(self.wire(10.5), sleeps=3)  # the backoff, and a pause after each of two beats
        self.assertEqual(lost, [["dispatched"] + ["queued"] * 9])
        self.assertEqual(self.states(notice), ["dispatched"] * 7 + ["queued"] * 3)
        wc.sign_in(self.client)
        r = self.client.post(f"/api/console/notices/{notice}/resolve", json={"reason": "the outage is over"})
        self.assertEqual(r.status_code, 200, r.text[:200])
        self.assertEqual(self.states(notice), ["dispatched"] * 7 + ["endpoint_suppressed"] * 3)


class TheReportMustLeaveNoDoubt(unittest.TestCase):
    """(7) What the loop reads of a beat. No database."""

    def report(self):
        return {"errors": {},
                "dispatch": {"armed": 1, "refused": [{"outbox_id": "o", "refused": "over the cap"}], "released": [],
                             "dispatched": [{"notice_id": "n", "accepted": 3, "failed": 0, "ambiguous": 0,
                                             "unroutable": 0, "withheld": 1, "suppressed": 1, "deferred": 0,
                                             "withdrawn": 0, "over_budget": 2}],
                             "reconcile": {"waiting": 1}, "ride_back": {"quiet_hours": 1}, "over_budget": 1},
                "page_delivery": {"sent": 1, "accepted": 1, "refused": 0, "unknown": 0, "escalated": 0, "manual": 0,
                                  "failed": {}},
                "member_code": {"sent": 1}}

    def test_only_a_report_without_a_doubt_starts_the_next_beat_at_once(self):
        self.assertTrue(worker._stopped_mid_send(self.report()))
        notice = lambda out: out["dispatch"]["dispatched"][0]  # noqa: E731
        asks = lambda out: out["dispatch"]["ride_back"]  # noqa: E731
        organ = lambda name: lambda out: out[name]  # noqa: E731
        for where, part, words in (
                ("a notice", notice, ("failed", "ambiguous", "not_attempted", "epoch_refused", "a_later_word")),
                ("the ride-back asks", asks, ("failed", "ambiguous", "not_attempted", "errors", "a_later_word")),
                ("the send organ", organ("dispatch"), ("resumed", "swept", "enclosure", "a_later_word")),
                ("the pages", organ("page_delivery"), ("refused", "unknown", "not_attempted", "failed", "a_later_word")),
                ("the codes", organ("member_code"), ("refused", "ambiguous", "not_attempted", "errors", "a_later_word"))):
            for word in words:
                with self.subTest(where=where, word=word):
                    out = self.report()
                    part(out)[word] = 1
                    self.assertFalse(worker._stopped_mid_send(out))
        for name in ("dispatch", "page_delivery", "member_code"):
            with self.subTest(organ=name):
                out = self.report()
                out["errors"][name] = "ValueError: x"  # it may still hold what moved before the error
                self.assertFalse(worker._stopped_mid_send(out))
                del out[name]
                self.assertFalse(worker._stopped_mid_send(out))

    def test_a_beat_that_texted_NOBODY_or_reached_everybody_is_followed_by_the_pause(self):
        """(1), (2) The budget can run out before the first text, on checks alone: nothing is in doubt, and nobody was
        reached. A page or a code that was taken is no progress of the notice."""
        out = self.report()
        out["dispatch"]["dispatched"][0]["accepted"] = 0
        self.assertFalse(worker._stopped_mid_send(out))
        out = self.report()
        out["dispatch"]["over_budget"] = out["dispatch"]["dispatched"][0]["over_budget"] = 0
        self.assertFalse(worker._stopped_mid_send(out))


if __name__ == "__main__":
    unittest.main()
