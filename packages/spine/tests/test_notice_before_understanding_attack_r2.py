"""Attack, round two, on "an approved urgent notice is sent before the reports are read".

A notice that an early pass has MET is in no further early pass, although it still waits: the next one drives only what is new. So a
critical notice that could not leave at the beat's start, because a freeze stood, is passed by an urgent notice that a human approves
AFTER the freeze is lifted, while a later report is read. The urgent one takes the day's cap of people; the critical one, approved first
and higher in the organ's own order, is then held for a second signature and reaches nobody. With one pass a beat both stood in it, and
the critical one went first. The third test is the same loss by another road: the look skips a notice whose card another session holds
for a moment, and sends what ranks behind it.

Every act is a console route or `worker.beat`. Time is virtual; what is lifted or approved is done inside a report's own model call, so
nothing depends on the machine's speed. This file needs nothing that the change adds, so it runs on main too. Fictional data only.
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
from packages.spine.notify.budget import SendBudget  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import wired_campus as wc  # noqa: E402
from packages.spine.understand.client import CallResult  # noqa: E402
from packages.spine.understand.health_store import DbProviderHealth  # noqa: E402
from packages.spine.understand.pipeline import ROUNDS  # noqa: E402
from packages.spine.understand.prompts import prompts_for  # noqa: E402

T1 = wc.T1
CARD_CALLS = sum(len(r) for r in ROUNDS) - 1  # U5 is not asked (C5-5)


class ACriticalNoticeThatAnEarlyPassLeavesBehind(unittest.TestCase):
    wire = "fake"

    def setUp(self):
        self.addCleanup(db_util.stop_db)
        db_util.start_db()
        self.addCleanup(getattr(worker, "_SEND_CUT", set()).clear)
        self.enterContext(mock.patch.dict(os.environ, SPINE_DATABASE_URL=db_util.DSN, SPINE_TENANT_ID=T1,
                                          SPINE_SESSION_SECRET="test-session-secret"))
        from fastapi.testclient import TestClient
        from packages.spine.api.app import app
        self.client = TestClient(app)
        self.conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(self.conn.close)
        self.ontology = wc.open_release(self.conn)
        start, self.t, self.calls, self.halls, self.on_call, self.lock = wc.db_now(self.conn), 0.0, 0, 0, {}, threading.Lock()
        self.enterContext(mock.patch.object(worker, "wall_clock", lambda: start + timedelta(seconds=self.t)))
        self.enterContext(mock.patch.object(worker, "SendBudget", functools.partial(SendBudget, clock=lambda: self.t)))
        self.mind = worker.Understanding(
            call=self.model, prompts_for=prompts_for, model_for=lambda step: ("stub", "stub-model"),
            taxonomy_release=worker._taxonomy_release_in_force(self.conn), window_at=wc.AFTER_HOURS,
            health=DbProviderHealth(lambda: psycopg.connect(db_util.DSN, autocommit=True)))

    def model(self, step, prompt, on_progress):
        with self.lock:
            self.calls += 1
            if step in {r[0] for r in ROUNDS}:
                self.t += 8.845
            self.on_call.pop(self.calls, lambda: None)()
        on_progress()
        answer = {"u1": {"campus_relevant": True, "emergency_like": False, "person_implicating": False},
                  "u2": {"leaf": "access.entrance"}, "u3": {"graph_release_ref": wc.RELEASE, "candidates": []},
                  "u4": {"urgency": "routine", "safety_adjacent": False, "person_implicating": False},
                  "u7": {"issue_description": "a light that is out"}}.get(step, {})
        return CallResult({"rationale": "The report says a light is out in a hall.", "confidence": 0.9, **answer}, 100, 50, "stub-model")

    def send(self, *, endpoint, body, client_ref):
        self.t += 0.25
        return f"SM{client_ref}"

    def drafted(self, people, urgency):
        base, self.halls = self.halls * 200, self.halls + 1
        return wc.drafted(self.conn, self.ontology, {
            f"{wc.letters()}{'abcdefghij'[i // 100]}{'abcdefghij'[i // 10 % 10]}{'abcdefghij'[i % 10]}":
            {"endpoint": f"+12{(base + i) // 100:03d}55501{(base + i) % 100:02d}"} for i in range(people)}, urgency=urgency)[0]

    def _switch(self, frozen):
        with self.conn.transaction():
            self.conn.execute("SELECT set_config('app.freeze_actor','dean-rivera',true), set_config('app.freeze_reason','a drill',true)")
            self.conn.execute("INSERT INTO spine.tenant_send_freeze (tenant_id, frozen, reason) VALUES (%s, %s, 'a drill') "
                              "ON CONFLICT (tenant_id) DO UPDATE SET frozen = EXCLUDED.frozen", (T1, frozen))

    def _critical_first_then_urgent(self, critical_people, urgent_people):
        """The critical notice is approved and a freeze stands when the beat begins. The freeze is lifted in report 1 of 3; the urgent
        notice is approved in report 2. Returns the states of the critical notice's rows after the beat, and the beat's report."""
        critical, urgent = self.drafted(critical_people, "critical"), self.drafted(urgent_people, "urgent")
        wc.approve(self.client, critical)
        self._switch(True)
        for i in range(3):
            r = self.client.post("/api/reports", json={"reporter_ref": f"reader{i}@example.edu", "content_text": f"The light by stair {i} is out."})
            self.assertEqual(r.status_code, 200, r.text)
        self.on_call = {1: lambda: self._switch(False), CARD_CALLS + 1: lambda: wc.approve(self.client, urgent)}
        out = worker.beat(self.conn, tenant_id=T1, adapter=self, understanding=self.mind)
        self.assertEqual(out["understanding"]["understood"], 3)
        return sorted(r[0] for r in wc.rows(self.conn, critical).values()), out["dispatch"]

    def test_it_has_the_days_CAP_before_an_urgent_notice_approved_after_the_lift(self):
        """60 people and 100 others: 10 more than the campus may tell in a day, so one of the two notices is held."""
        states, report = self._critical_first_then_urgent(60, 100)
        self.assertEqual(states, ["dispatched"] * 60, f"the critical notice, approved first, is held: {report['refused']}")

    def test_it_has_the_beats_SECONDS_before_an_urgent_notice_approved_after_the_lift(self):
        """60 people and 80 others: under the cap, but 35 s of texts for a beat that has 30. The critical 60 need 15 of them."""
        states, report = self._critical_first_then_urgent(60, 80)
        self.assertEqual(states, ["dispatched"] * 60, "an urgent notice approved last took the seconds of the critical one")

    def test_it_has_the_days_CAP_before_an_urgent_notice_although_its_card_was_HELD_when_the_beat_began(self):
        """No freeze. Both notices are approved before the beat, 60 people and 100 others. Another session holds the critical one's card
        for a moment: from before the beat until report 1 is read. The look before that report skips it, and what ranks behind it goes."""
        critical, urgent = self.drafted(60, "critical"), self.drafted(100, "urgent")
        wc.approve(self.client, critical)
        wc.approve(self.client, urgent)
        r = self.client.post("/api/reports", json={"reporter_ref": "reader@example.edu", "content_text": "The light by stair 1 is out."})
        self.assertEqual(r.status_code, 200, r.text)
        other = psycopg.connect(db_util.DSN)
        self.addCleanup(other.close)
        other.execute("SELECT 1 FROM spine.cards c JOIN spine.notices n USING (tenant_id, card_id) WHERE n.notice_id = %s FOR UPDATE OF c",
                      (critical,))
        self.on_call = {1: other.rollback}
        out = worker.beat(self.conn, tenant_id=T1, adapter=self, understanding=self.mind)
        self.assertEqual(out["understanding"]["understood"], 1)
        self.assertEqual(sorted(r[0] for r in wc.rows(self.conn, critical).values()), ["dispatched"] * 60,
                         f"the critical notice is held: {out['dispatch']['refused']}")


if __name__ == "__main__":
    unittest.main()
