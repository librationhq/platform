"""Attack, round one, on "an approved notice is sent before the reports are read".

The early passes send ORDINARY notices too, and what those take is no longer there for an urgent notice a human approves
while the reports are read. Before the change every notice approved up to the end of the reading stood in one pass, in the
order of its urgency; now the ordinary one has gone first. Two things are finite, and both are witnessed here:

  (1) the beat's seconds of sending (`SEND_BUDGET_SECONDS`): the urgent notice gets what is left of them;
  (2) the campus's cap of people told in 24 hours: the urgent notice is held until a second person signs.

`TheReadingBehindTheSending` is the other way round: what the sending can do to the reading.

Each act is `worker.beat` or a console route. The state is held by construction: time is virtual and moves only when a model
round or a text says it took time, and the urgent notice is approved inside the first report's first model call. Fictional
data only.
"""
import functools
import os
import pathlib
import sys
import threading
import unittest
from datetime import timedelta
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.notify import lifecycle  # noqa: E402
from packages.spine.notify.budget import SendBudget  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import wired_campus as wc  # noqa: E402
from packages.spine.understand.client import CallResult  # noqa: E402
from packages.spine.understand.health_store import DbProviderHealth  # noqa: E402
from packages.spine.understand.pipeline import ROUNDS  # noqa: E402
from packages.spine.understand.prompts import prompts_for  # noqa: E402

T1 = wc.T1
ROUND_S = 8.845  # a healthy completion, `pipeline.BREAKER`'s own measured figure
TEXT_S = 0.25


def _campus(case):
    case.addCleanup(worker._SEND_CUT.clear)
    case.enterContext(mock.patch.dict(os.environ, SPINE_DATABASE_URL=db_util.DSN, SPINE_TENANT_ID=T1,
                                      SPINE_SESSION_SECRET="test-session-secret"))
    from fastapi.testclient import TestClient
    from packages.spine.api.app import app
    case.client = TestClient(app)
    case.conn = psycopg.connect(db_util.DSN, autocommit=True)
    case.addCleanup(case.conn.close)
    case.ontology = wc.open_release(case.conn)
    case.start = wc.db_now(case.conn)
    case.t, case.calls, case.halls, case.on_first_call = 0.0, 0, 0, None
    case.lock = threading.Lock()
    case.enterContext(mock.patch.object(worker, "wall_clock", lambda: case.start + timedelta(seconds=case.t)))
    case.enterContext(mock.patch.object(worker, "SendBudget", functools.partial(SendBudget, clock=lambda: case.t)))
    case.mind = worker.Understanding(
        call=case.model, prompts_for=prompts_for, model_for=lambda step: ("stub", "stub-model"),
        taxonomy_release=worker._taxonomy_release_in_force(case.conn), window_at=wc.AFTER_HOURS,
        health=DbProviderHealth(lambda: psycopg.connect(db_util.DSN, autocommit=True)))


class AnUrgentNoticeAfterAnOrdinaryOne(unittest.TestCase):
    wire = "fake"

    def setUp(self):
        self.addCleanup(db_util.stop_db)
        db_util.start_db()
        _campus(self)

    def model(self, step, prompt, on_progress):
        with self.lock:
            self.calls += 1
            if step in {r[0] for r in ROUNDS}:
                self.t += ROUND_S
            if self.calls == 1:
                self.on_first_call()
        on_progress()
        answer = {"u1": {"campus_relevant": True, "emergency_like": False, "person_implicating": False},
                  "u2": {"leaf": "access.entrance"}, "u3": {"graph_release_ref": wc.RELEASE, "candidates": []},
                  "u4": {"urgency": "routine", "safety_adjacent": False, "person_implicating": False},
                  "u7": {"issue_description": "a light that is out"}}.get(step, {})
        return CallResult({"rationale": "The report says a light is out in a hall.", "confidence": 0.9, **answer},
                          100, 50, "stub-model")

    def send(self, *, endpoint, body, client_ref):
        self.t += TEXT_S
        return f"SM{client_ref}"

    def drafted(self, people, urgency):
        base, self.halls = self.halls * 200, self.halls + 1
        return wc.drafted(self.conn, self.ontology, {
            f"{wc.letters()}{'abcdefghij'[i // 100]}{'abcdefghij'[i // 10 % 10]}{'abcdefghij'[i % 10]}":
            {"endpoint": f"+12{(base + i) // 100:03d}55501{(base + i) % 100:02d}"} for i in range(people)},
            urgency=urgency)[0]

    def _urgent_after_ordinary(self, ordinary, urgent):
        """`ordinary` people wait for an ordinary notice when the beat begins, and an urgent one for `urgent` people is
        approved while the first of three reports is read. Returns the states of the urgent notice's rows after it."""
        wc.approve(self.client, self.drafted(ordinary, "elevated"))
        notice = self.drafted(urgent, "critical")
        for i in range(3):
            r = self.client.post("/api/reports", json={
                "reporter_ref": f"reader{i}@example.edu", "content_text": f"The light by stair {i} is out."})
            self.assertEqual(r.status_code, 200, r.text)
        self.on_first_call = lambda: wc.approve(self.client, notice)
        out = worker.beat(self.conn, tenant_id=T1, adapter=self, understanding=self.mind)
        self.assertEqual(out["understanding"]["understood"], 3)
        return sorted(r[0] for r in wc.rows(self.conn, notice).values()), out

    def test_an_urgent_notice_approved_while_a_report_is_read_has_the_beats_seconds_BEFORE_an_ordinary_one(self):
        """90 people are told something ordinary, 60 something urgent: 37.5 s of texts for a beat that has 30. The urgent
        60 need 15 of them, and must have them, whichever notice was approved first."""
        states, _ = self._urgent_after_ordinary(90, 60)
        self.assertEqual(states, ["dispatched"] * 60,
                         "an ordinary notice took the seconds of an urgent one approved on the same beat")

    def test_an_urgent_notice_approved_while_a_report_is_read_has_the_days_CAP_before_an_ordinary_one(self):
        """100 people and 60 people: more than the 150 the campus may tell in a day, so one of the two notices is held for
        a second signature. It must not be the urgent one."""
        states, out = self._urgent_after_ordinary(100, 60)
        self.assertEqual(states, ["dispatched"] * 60,
                         f"an ordinary notice took the cap, and the urgent one is held: {out['dispatch']['refused']}")


class TheReadingBehindTheSending(unittest.TestCase):
    """The sending now stands before the reading. So whatever ends, stops or lengthens it meets the reports unread:

      (3) a database session that ends in the sending of every beat;
      (4) a stop asked while an early pass sends;
      (5) the notices that end by their own clock, whose seconds were in no share."""
    wire = "fake"
    model, drafted = AnUrgentNoticeAfterAnOrdinaryOne.model, AnUrgentNoticeAfterAnOrdinaryOne.drafted

    def setUp(self):
        self.addCleanup(db_util.stop_db)
        db_util.start_db()
        _campus(self)
        self.on_first_call, self.texts, self.on_text = lambda: None, 0, None

    def send(self, *, endpoint, body, client_ref):
        self.texts += 1
        self.t += TEXT_S
        if self.on_text is not None:
            self.on_text()
        return f"SM{client_ref}"

    def reports(self, n):
        for i in range(n):
            r = self.client.post("/api/reports", json={
                "reporter_ref": f"reader{i}@example.edu", "content_text": f"The light by stair {i} is out."})
            self.assertEqual(r.status_code, 200, r.text)

    def test_reports_are_read_although_the_sending_ends_the_session_on_every_beat(self):
        """The session ends at the first text of each of three beats, and the worker reconnects as `run_forever` does."""
        self.reports(3)
        for _ in range(3):
            wc.approve(self.client, self.drafted(1, "urgent"))
        for _ in range(3):
            conn = worker._connect(db_util.DSN, T1)
            pid = conn.info.backend_pid
            self.on_text = lambda: self.conn.execute("SELECT pg_terminate_backend(%s)", (pid,))
            with self.assertRaises(worker.WORLD):
                worker.beat(conn, tenant_id=T1, adapter=self, understanding=self.mind)
            conn.close()
        unread = self.conn.execute(
            "SELECT count(*) FROM spine.cards c JOIN spine.reports r USING (tenant_id, card_id) "
            "WHERE c.tenant_id = %s AND c.base = 'received'", (T1,)).fetchone()[0]
        self.assertEqual(unread, 0, "three beats, and nobody has looked at a report")

    def test_a_stop_asked_while_the_worker_sends_does_not_begin_the_reading(self):
        self.reports(10)
        wc.approve(self.client, self.drafted(3, "urgent"))
        self.addCleanup(setattr, worker, "_STOPPING", False)
        at = []

        def stop():
            at.append(self.calls)
            worker._STOPPING = True
        self.on_text = stop
        worker.beat(self.conn, tenant_id=T1, adapter=self, understanding=self.mind)
        self.assertEqual(self.calls - at[0], 0, "model calls begun after the stop")

    def test_the_notices_that_end_do_not_hold_the_first_look_past_the_early_share(self):
        """60 standing notices end by their own clock; each end takes half a second of the database."""
        self.conn.execute("UPDATE spine.send_policy SET value = jsonb_set(value, '{cap}', '100000') "
                          "WHERE policy_key = 'blast_radius_cap'")
        ids = [self.drafted(1, "elevated") for _ in range(60)]
        for n in ids:
            wc.approve(self.client, n)
        for _ in range(2):
            worker.beat(self.conn, tenant_id=T1, adapter=self, understanding=self.mind)
        self.conn.execute("UPDATE spine.notices SET expiry = clock_timestamp() - interval '1 minute' "
                          "WHERE tenant_id = %s AND notice_id = ANY(%s::uuid[])", (T1, ids))
        self.reports(1)
        began, looks, real, step = self.t, [], lifecycle._end_notice, 0.5

        def end(*a, **kw):
            self.t += step
            return real(*a, **kw)
        self.calls, self.on_first_call = 0, lambda: looks.append(self.t - ROUND_S - began)
        with mock.patch.object(lifecycle, "_end_notice", end):
            out = worker.beat(self.conn, tenant_id=T1, adapter=self, understanding=self.mind)
        self.assertEqual(out["lifecycle"]["expired"], 60)
        self.assertLessEqual(looks[0], 20.0 + step, "new reports wait 'by at most 20 seconds, plus the one step under way'")



if __name__ == "__main__":
    unittest.main()
