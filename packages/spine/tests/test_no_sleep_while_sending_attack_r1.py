"""Attack, round 1, on "the worker does not sleep while people wait for their text" (#3954), by its independent reviewer.

The real `run_forever`, the real approval route and a real database, the worker connected as `spine_app`. Time is
virtual: only a call on the wire and a sleep of the loop move it. The provider is a stub with a state of its own (it
throttles, it drops off the network), so that what a pause is worth to a person can be read from the rows.

Each case holds its state open by construction. The first three passed before #3954, failed on its first version and
pass since its cure. The last is open. Fictional data only.
"""
import functools
import itertools
import os
import pathlib
import sys
import unittest
from datetime import timedelta
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.notify.budget import SendBudget  # noqa: E402
from packages.spine.notify.provider import SendAmbiguous, SendNotAttempted  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import wired_campus as wc  # noqa: E402

T1 = wc.T1
THROTTLED = "throttled by the provider, outcome not certain: HTTP 429"


class Killed(BaseException):
    """The process dies here: nothing after this line of the worker runs."""


class Campus(unittest.TestCase):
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
        self.numbers = itertools.count(100)  # this database's own: `wc.number()` holds 99 for a whole process
        self.t, self.log, self.reports, self.calls = 0.0, [], [], []
        self.at_beat = lambda n: None
        start, real = wc.db_now(self.conn), worker.beat

        def beat(*a, **kw):
            self.log.append(("beat", self.t))
            self.at_beat(len(self.reports))
            out = real(*a, **kw)
            self.reports.append(out)
            return out
        for patch in (mock.patch.object(worker, "wall_clock", lambda: start + timedelta(seconds=self.t)),
                      mock.patch.object(worker, "SendBudget", functools.partial(SendBudget, clock=lambda: self.t)),
                      mock.patch.object(worker, "_sleep_unless_stopped", self.sleep),
                      mock.patch.object(worker, "beat", beat)):
            self.enterContext(patch)

    def sleep(self, seconds):
        if seconds > 0:
            self.log.append(("sleep", seconds))
            self.t += seconds
            self.sleeps -= 1
        return self.sleeps <= 0

    def work(self, send, *, sleeps):
        """The standing loop on the wire `send(endpoint)`, until its `sleeps`-th sleep."""
        case, self.sleeps = self, sleeps

        class Wire:
            wire = "fake"

            def send(self, *, endpoint, body, client_ref):
                case.calls.append((case.t, endpoint))
                answer = send(endpoint)
                if isinstance(answer, BaseException):
                    raise answer
                return f"SM{len(case.calls):032x}"
        if hasattr(send, "open_send"):  # asked of the class (`provider.opened`)
            Wire.open_send = lambda _, **kw: send.open_send(**kw)
        worker.run_forever(db_util.DSN + "?options=-c%20role%3Dspine_app", tenant_id=T1, adapter=Wire())

    def approved(self, n, urgency):
        notice, _ = wc.drafted(self.conn, self.ontology, {
            f"{wc.letters()}{'abcdefghijklmnopqrstuvwxyz'[i]}": {"endpoint": f"+1212555{next(self.numbers):04d}"}
            for i in range(n)}, urgency=urgency)
        wc.approve(self.client, notice)
        return notice

    def states(self, notice):
        return sorted(r[0] for r in wc.rows(self.conn, notice).values())

    def killed_mid_send(self, n, urgency):
        """A notice whose worker died in its first call: one row `sending`, the rest `queued`, `dispatching`."""
        notice = self.approved(n, urgency)

        def dies(endpoint):
            self.t += 1.0
            raise Killed
        with self.assertRaises(Killed):
            self.work(dies, sleeps=9)
        self.assertEqual(self.states(notice), ["queued"] * (n - 1) + ["sending"])
        self.assertEqual(wc.notice_state(self.conn, notice)[0], "dispatching")
        self.t += 70.0  # the supervisor starts it again; the dead worker's row is past the 60 s sweep
        self.log.clear()
        self.reports.clear()
        self.calls.clear()
        return notice


class ANoticeCutInTheMiddleCanStillBeEnded(Campus):
    def test_an_operator_can_end_a_notice_that_a_lost_connection_cut_in_the_middle(self):
        """24 people, ten seconds a text; the database connection is lost in the first call and the loop reconnects.
        `_resume_stranded` makes such a notice active once none of its rows moved for 60 seconds: a beat that spent
        its budget must be followed by the ordinary pause for the next one to find that stillness. An operator says
        the incident is over three minutes after the connection was lost, with people still waiting."""
        notice = self.approved(24, "urgent")
        lost, answer, texted_after = [], [], []

        def others(_):
            self.t += 0.5  # the beat's other steps are never free: two beats are never exactly 60 seconds apart
        self.at_beat = others

        def send(endpoint):
            self.t += 10.0
            if not lost:
                lost.append(self.t)
                self.conn.execute("SELECT pg_terminate_backend(pid) FROM pg_stat_activity WHERE pid <> "
                                  "pg_backend_pid() AND datname = current_database() AND "
                                  "usename = 'postgres' AND backend_type = 'client backend'")
            elif answer:
                texted_after.append(endpoint)
            elif self.t >= lost[0] + 180.0:
                wc.sign_in(self.client)
                r = self.client.post(f"/api/console/notices/{notice}/resolve", json={"reason": "the outage is over"})
                answer.append((r.status_code, r.text[:200]))
        with self.assertLogs("packages.spine.worker", "WARNING"):
            self.work(send, sleeps=12)
        self.assertEqual([code for code, _ in answer], [200], answer)
        self.assertEqual(texted_after, [], "people were texted about an incident a named human had declared over")
        self.assertGreater(self.states(notice).count("endpoint_suppressed"), 0, "nobody was left to spare")


class WhatTheBeatsReportDoesNotSay(Campus):
    """Trouble on the wire that no count of the report names."""

    def test_a_throttle_met_by_a_RESUMED_notice_gets_its_pause(self):
        """An urgent notice is taken (two texts), then the provider answers "too many" to the notice a dead worker
        left, until it has been left alone for 25 seconds, and a third notice waits. `_resume_stranded` answers
        counts of NOTICES only, so the 429 is in no count the loop reads."""
        self.killed_mid_send(4, "elevated")
        urgent = self.approved(2, "urgent")
        waiting = self.approved(2, "elevated")
        provider = {"closed": False, "last": 0.0}
        hit = []

        def send(endpoint):
            """Open; closed after the two urgent texts; open again for good once left alone for 25 seconds."""
            if provider["closed"] and self.t - provider["last"] >= 25.0:
                provider["closed"] = None
            throttled = provider["closed"] is True
            self.t += 10.0
            provider["last"] = self.t
            if throttled:
                hit.append(endpoint)
                return SendAmbiguous(THROTTLED)
            if provider["closed"] is False and len(self.calls) == 2:
                provider["closed"] = True
        self.work(send, sleeps=3)
        self.assertEqual(self.states(urgent), ["dispatched"] * 2)
        self.assertEqual(self.log[1], ("sleep", worker.BEAT_SECONDS),
                         f"the provider answered 429 and the next beat started at once: {self.log}")
        self.assertEqual(len(hit), 1, "more people were sent into the throttle")
        self.assertEqual(self.states(waiting), ["dispatched"] * 2)

    def test_a_provider_that_drops_off_AFTER_the_ten_minutes_gets_its_pause(self):
        """People have been owed a text for ten minutes (the provider was down). It answers for two urgent texts, then
        is gone for 25 seconds. The first owed row meets it as the budget ends: it is past the bound, so the drive
        counts it `failed` and not `not_attempted`."""
        owed = self.approved(6, "elevated")

        class Reached:
            """`open_send`: nothing leaves while the provider is down; a try waits out its connect deadline."""
            down = True

            def __call__(wire, endpoint):
                self.t += 10.0

            def open_send(wire, *, endpoint, body, client_ref):
                if wire.down is True or (wire.down and wire.down[0] <= self.t < wire.down[1]):
                    self.t += 5.0
                    raise SendNotAttempted("not attempted: the provider could not be reached")
                case = self

                class Open:
                    def send(self):
                        case.calls.append((case.t, endpoint))
                        case.t += 12.5
                        return f"SM{len(case.calls):032x}"

                    def close(self):
                        pass
                return Open()
        wire = Reached()
        self.work(wire, sleeps=1)
        self.assertEqual(self.states(owed), ["queued"] * 6)
        self.t += 600.0
        self.log.clear()
        self.reports.clear()
        urgent = self.approved(2, "urgent")
        wire.down = (self.t + 25.0, self.t + 50.0)
        self.approved(2, "elevated")
        self.work(wire, sleeps=3)
        self.assertEqual(self.states(urgent), ["dispatched"] * 2)
        self.assertEqual(self.log[1], ("sleep", worker.BEAT_SECONDS),
                         f"the provider could not be reached and the next beat started at once: {self.log}")
        self.assertEqual(self.states(owed).count("failed"), 1, "failed unasked, though the outage was over")


class APaceTheProviderAllowsToday(Campus):
    @unittest.expectedFailure
    def test_a_provider_that_takes_five_a_minute_refuses_nobody(self):
        """EXPECTED_FAILURE: #550 (no real provider is wired, and nobody has stated the rate at which one takes texts).
        EXPECTED_FAILURE_PATH: packages/spine/notify/wires.py
        EXPECTED_FAILURE_PATH: packages/spine/worker.py

        Three texts fill a beat. With a pause after every beat the loop sends three a minute; without it, six. A
        provider that takes five in any 60 seconds then answers 429 to people whom the slower loop reached. In texts of
        a quarter of a second: a provider that takes more than about two and fewer than four a second."""
        notice = self.approved(7, "urgent")
        taken = []

        def send(endpoint):
            now = self.t
            self.t += 10.0
            if sum(t > now - 60.0 for t in taken) >= 5:
                return SendAmbiguous(THROTTLED)
            taken.append(now)
        self.work(send, sleeps=3)
        self.assertEqual(self.states(notice), ["dispatched"] * 7)


if __name__ == "__main__":
    unittest.main()
