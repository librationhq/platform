"""The #808 reviewer's tests about the waiting alarm's hold, carried to
#690's slice one.

These tests are the #808 reviewer's (the attack on pull request #808,
rounds one to three; its module `test_alarm_never_waits_attack` at the
reviewer's round-three head `a92e01f1`), carried with their bodies
unchanged wherever they can run on this slice; the lines that changed say
"SLICE ONE" beside them, and the maker's CARRIED list says why. The tests of
#808's door-side bounds (the seal, the queue write's bound, the deferred
seals) are slice two's and are not carried here.

Slice one is the hold alone, on main: a seat's act a live hold would refuse
is refused while a member's alarm for a report on the card waits in the web
door's queue (`route/apply.py`, `commit_action`), and the act asks for the
web door's channel lock with a try, never a wait. Main queues an alarm
past the web door's cap; that is how these tests make one wait.

Entries are public: `POST /api/reports` with her receipt, the console's
routes (as the signed-in fictional seat) or their own functions inside a
transaction held open, and the intake worker's drain tick. States are held
by construction (the cap full; the channel lock held by a second session);
a wait is read from what a session waited on (`pg_stat_activity`,
`pg_blocking_pids`), never from seconds on a clock. The doors and the drain
run as the application's own login (`spine_app`). Fictional campus and
identities only.
"""
import os
import pathlib
import sys
import threading
import time
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.intake import damper  # noqa: E402
from packages.spine.runtime_identity import open_app_connection  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import test_alarm_waiting_holds as nw  # noqa: E402  SLICE ONE
from packages.spine.tests import test_repeat_alarm_holds as made  # noqa: E402

BOUND = made.BOUND


def _blocked_or_done(conn, thread, blockers=None, needle=""):
    """Until a session of this database waits on a lock (held by one of
    `blockers`, when given: `pg_blocking_pids`) in a statement that contains
    `needle`, or `thread` has finished. Returns `(True, the statement)` when
    the wait was observed, `(False, None)` when the thread finished first.
    Bounded: a failure, never a sleep that passes."""
    deadline = time.monotonic() + BOUND
    while time.monotonic() < deadline:
        row = conn.execute(
            "SELECT left(regexp_replace(query, '\\s+', ' ', 'g'), 160) "
            "FROM pg_stat_activity WHERE datname = current_database() AND "
            "pid <> pg_backend_pid() AND wait_event_type = 'Lock' AND "
            "(%s::int[] IS NULL OR pg_blocking_pids(pid) && %s::int[]) "
            "AND strpos(query, %s) > 0 LIMIT 1",
            (blockers, blockers, needle)).fetchone()
        if row is not None:
            return True, row[0]
        if not thread.is_alive():
            return False, None
        time.sleep(0.05)
    raise AssertionError("fixture: neither a lock wait nor the end came")


class AtHerDoorsAsTheApplication(nw._Borrowed, unittest.TestCase):
    """A named human's act on her held card, or a lock on her campus's own
    row, inside a transaction held open. One class database."""

    @classmethod
    def setUpClass(cls):
        env = mock.patch.dict(os.environ, {
            "SPINE_DATABASE_URL": db_util.DSN,
            "SPINE_TENANT_ID": db_util.TENANT,
            "SPINE_SESSION_SECRET": "test-session-secret",
        })
        env.start()
        cls.addClassCleanup(env.stop)
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.client = made._client()
        cls.addClassCleanup(cls.client.close)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)
        cls.conn.execute("SELECT set_config('app.tenant_id', %s, false)",
                         (db_util.TENANT,))
        cls.conn.execute(
            "INSERT INTO spine.oncall_contacts (tenant_id, contact_ref) "
            "VALUES (%s, %s)", (db_util.TENANT, made.ONCALL))
        nw._make_app_login(cls)
        # (#482) the routes serve on the application's login, not the owner's
        os.environ["SPINE_DATABASE_URL"] = cls.app_dsn

    def setUp(self):
        self.client.cookies.clear()
        self.enterContext(mock.patch.dict(
            damper.ADMISSION, {"unverified_per_window": 500}))
        self.conn.execute("DELETE FROM spine.intake_overflow WHERE "
                          "tenant_id = %s", (db_util.TENANT,))

    def test_her_alarm_past_the_bound_is_not_overtaken_by_a_later_close(self):
        """BLOCKING (attack on #808, round one). Her report's card can hold
        (fresh, `none`). A seat's act holds its row (FOR NO KEY UPDATE, a
        seat's mode) past the bound; she sends her first alarm from her
        receipt, as `spine_app`, and is answered at once: queued, with the
        911 line. The holder lets go. Before any drain comes (the worker's
        five-second tick, or the next web report), a seat closes the card as
        not this campus's, by the console's own route: nothing on the card
        says an alarm is waiting for it, so the close is admitted. The
        drain then opens her alarm on a closed card: sealed true, held by
        nothing, no hold for the sweep to page. Her alarm came first; the
        close came after and won. Without the bound (main), she waits out
        the holder, her alarm engages the card, and the same close is
        refused by the live hold (`early_not_campus`)."""
        from packages.spine.api import app as app_module
        from packages.spine.intake import worker as intake_worker
        report, tag = self._report()
        alarm = made._alarm(tag)
        card = report["card_id"]
        self.assertEqual(self._card(card)[0], "none")
        her = made._client()
        self.addCleanup(her.close)
        with mock.patch.object(app_module, "_conn",
                               nw._app_conn(self.app_dsn)), \
                mock.patch.dict(damper.ADMISSION,
                                {"unverified_per_window": 0}):
            # SLICE ONE: queued past the web door's cap, main's own road to
            # the queue (#690's 250 ms bound, which queued it here at
            # #808, is slice two's)
            th, bh = made._run(lambda: self._contest(report["receipt"],
                                                     alarm, her))
            nw._answered([(th, bh)])
            sent = made._result(self, th, bh)
        self.assertTrue(sent["emergency_redirect"])
        # after she was answered: a named human's close, by the route
        closed = self._seat(f"/api/console/cards/{card}/not-campus",
                            {"reason": "Fictional: not this campus."})
        self._due()
        tick = intake_worker.drain_tick(self._app(), tenant_id=db_util.TENANT)
        self.assertEqual(len(self._appeals(report["report_id"])), 1,
                         "fixture: her alarm was not opened")
        self.assertEqual(
            (self._card(card)[0], closed.status_code),
            ("engaged", 409),
            f"her alarm ({sent['disposition']}, drained "
            f"{tick['drained']}), sent while her card could hold, holds "
            "nothing: a close that came after it was admitted while it "
            "waited in the queue")

    def test_alarms_waiting_at_the_door_and_closes_behind_them_never_deadlock(self):
        """BLOCKING (attack on #808, round two: the cure's D2). Six cards
        that can hold. An arrival holds the web door's channel lock
        (`{campus}:member_web`, a session holding it by construction, as a
        report in flight does); six members' alarms, one per card, wait on
        it at the door, as `spine_app`. Then a seat's not-campus close on
        each card, by the route's own function: each takes its card's row
        (`commit_action`'s FOR NO KEY UPDATE), passes its guard, and waits,
        holding that row and with no bound, on the same channel lock
        (`route/apply.py::_an_alarm_waits`), behind the alarms. The arrival
        lets go. Each alarm in turn holds the channel lock and meets its
        card's row, held by the close behind it: a cycle the alarm's bound
        would end, but an alarm still waiting on the channel lock past the
        database's deadlock timeout finds it first, and the database
        breaks it by killing a waiter. What is asked: no deadlock (the
        issue's acceptance: the database's deadlock count unchanged); every
        alarm answered (queued or appealed, never an error); every close
        refused, because every alarm came first; and after the drain every
        card held."""
        from packages.spine.api import app as app_module
        from packages.spine.intake import worker as intake_worker
        from packages.spine.triage import ratify
        n = 6
        cards = []
        for _ in range(n):
            report, tag = self._report()
            cards.append((report, made._alarm(tag)))
        d0 = nw._deadlocks(self.conn)
        arrival = self._seat_conn()

        def waiting_on_the_channel(k):
            # read from pg_stat_activity: k sessions wait on an advisory lock
            deadline = time.monotonic() + BOUND
            while time.monotonic() < deadline:
                if self.conn.execute(
                        "SELECT count(*) FROM pg_stat_activity WHERE "
                        "datname = current_database() AND wait_event_type = "
                        "'Lock' AND wait_event = 'advisory'").fetchone()[0] \
                        >= k:
                    return
                time.sleep(0.01)
            raise AssertionError("fixture: the waits never came")

        def alarm_at(c, report, words):
            r = c.post("/api/reports", json={
                "content_text": words, "appeal": {"receipt": report["receipt"]}})
            return r.status_code, r.json().get("disposition")

        def close(seat, report):
            with seat.transaction():
                try:
                    ratify.dispose_not_campus(
                        seat, tenant_id=db_util.TENANT,
                        card_id=report["card_id"], actor_ref=made.SEAT,
                        reason="Fictional: not this campus.")
                    return "closed"
                except Exception as exc:  # noqa: BLE001 - the outcome is read
                    return type(exc).__name__
        with mock.patch.object(app_module, "_conn",
                               nw._app_conn(self.app_dsn)):
            with arrival.transaction():
                arrival.execute("SELECT pg_advisory_xact_lock(hashtext(%s))",
                                (f"{db_util.TENANT}:member_web",))
                alarms = []
                for report, words in cards:
                    c = made._client()
                    self.addCleanup(c.close)
                    alarms.append(made._run(
                        lambda c=c, r=report, w=words: alarm_at(c, r, w)))
                waiting_on_the_channel(n)
                closes = [made._run(lambda s=self._seat_conn(), r=report:
                                    close(s, r)) for report, _ in cards]
                # SLICE ONE: the acts never wait on the channel lock (a
                # try), so they are not counted among its waiters: each
                # close is decided while the arrival still holds the lock
                nw._answered(closes)
            nw._answered(alarms + closes)
            told = [b.get("result", type(b.get("error")).__name__)
                    for _, b in alarms]
            closed = [made._result(self, t, b) for t, b in closes]
        deadlocks = nw._deadlocks(self.conn) - d0
        self._due()
        intake_worker.drain_tick(self._app(), tenant_id=db_util.TENANT)
        finals = [self._card(r["card_id"])[0] for r, _ in cards]
        self.assertEqual(
            (deadlocks, [t for t in told if not isinstance(t, tuple)],
             [c for c in closed if c == "DeadlockDetected"]), (0, [], []),
            f"alarms {told}; closes {closed}; cards after the drain "
            f"{finals}: the close waits on the web door's channel lock "
            "holding her card's row, and the database broke the cycle by "
            "killing a waiter")
        self.assertEqual((closed, finals),
                         (["ActionRefused"] * n, ["engaged"] * n))
        # SLICE ONE: and no session is left holding an advisory lock
        self.assertEqual(self.conn.execute(
            "SELECT count(*) FROM pg_locks WHERE locktype = 'advisory'"
            ).fetchone()[0], 0, "a lock was left held")

    def test_reports_behind_alarms_and_retried_closes_never_deadlock(self):
        """BLOCKING (attack on #808, round three: the cure's F1 leaves
        R2-1's cycle, shortened to the act's 50 ms). Twelve cards that can
        hold. An arrival holds the web door's channel lock (a session
        holding it by construction, as a report in flight or a convoy of
        contests does); twelve members' alarms, one per card, wait on it at
        the door, then four other members' emergency reports, as
        `spine_app`. A seat's not-campus close on each card is then tried
        and, refused "an alarm may be arriving ... try again", tried again,
        as its sentence says: each try holds its card's row and waits up to
        50 ms on the channel lock, queued behind the reports. The arrival
        lets go when the first report has waited 0.85 s by the database's
        own clock, so the reports' own deadlock checks (the database's 1 s)
        come while the alarms take the channel lock in turn and meet their
        cards' rows, each held by a close waiting on that lock behind the
        reports. What is asked: no deadlock (the issue's acceptance: the
        database's deadlock count unchanged); every report admitted and
        every alarm answered, never an error; every close refused; and
        after the drain every card held. The cure's lock table says a
        session that waits on the channel lock holding nothing is never
        aborted, only reordered; measured, the reports are aborted. Built
        three times in the test, since the database's check comes on its
        own timer: the count must stay unchanged in all three."""
        n, m = 12, 4
        rounds = []
        for _ in range(3):
            rounds.append(self._one_convoy(n, m))
        self.assertEqual(
            [(r["deadlocks"], r["not_admitted"], r["errors"]) for r in rounds],
            [(0, [], [])] * 3,
            f"three convoys {rounds}: a close holding her card's row waits "
            "on the web door's channel lock, and the database broke the "
            "cycle by killing a waiter")
        for r in rounds:
            self.assertEqual((r["closed"], r["finals"]),
                             (["ActionRefused"] * n, ["engaged"] * n))
        # SLICE ONE: and no session is left holding an advisory lock
        self.assertEqual(self.conn.execute(
            "SELECT count(*) FROM pg_locks WHERE locktype = 'advisory'"
            ).fetchone()[0], 0, "a lock was left held")

    def _one_convoy(self, n, m):
        from packages.spine.api import app as app_module
        from packages.spine.intake import worker as intake_worker
        from packages.spine.route.apply import (  # SLICE ONE: its words
            DOOR_BUSY_REFUSAL as ALARM_MAY_BE_ARRIVING)
        from packages.spine.triage import ratify
        cards = []
        for _ in range(n):
            report, tag = self._report()
            cards.append((report, made._alarm(tag)))
        d0 = nw._deadlocks(self.conn)
        arrival = self._seat_conn()

        def until(pred):
            deadline = time.monotonic() + BOUND
            while time.monotonic() < deadline:
                if pred():
                    return
                time.sleep(0.01)
            raise AssertionError("fixture: never came")

        def waiting_on_the_channel():
            return self.conn.execute(
                "SELECT count(*) FROM pg_stat_activity WHERE datname = "
                "current_database() AND wait_event_type = 'Lock' AND "
                "wait_event = 'advisory'").fetchone()[0]

        def post(c, body):
            try:
                r = c.post("/api/reports", json=body)
                return r.status_code, r.json().get("disposition")
            except Exception as exc:  # noqa: BLE001 - the outcome is read
                return type(exc).__name__
        stop = time.monotonic() + BOUND

        def close_until_decided(report):
            # one connection a try, as the console's route has one a request
            while time.monotonic() < stop:
                # (#482: ~~the owner's~~) the console route's own login,
                # admitted as the route admits it
                with open_app_connection(self.app_dsn,
                                         db_util.TENANT) as seat:
                    seat.execute("SELECT set_config('app.tenant_id', %s, "
                                 "false)", (db_util.TENANT,))
                    with seat.transaction():
                        try:
                            ratify.dispose_not_campus(
                                seat, tenant_id=db_util.TENANT,
                                card_id=report["card_id"],
                                actor_ref=made.SEAT,
                                reason="Fictional: not this campus.")
                            return "closed"
                        except Exception as exc:  # noqa: BLE001
                            if ALARM_MAY_BE_ARRIVING not in str(exc):
                                return type(exc).__name__
            return "never decided"
        with mock.patch.object(app_module, "_conn",
                               nw._app_conn(self.app_dsn)):
            with arrival.transaction():
                arrival.execute("SELECT pg_advisory_xact_lock(hashtext(%s))",
                                (f"{db_util.TENANT}:member_web",))
                alarms = []
                for report, words in cards:
                    c = made._client()
                    self.addCleanup(c.close)
                    alarms.append(made._run(lambda c=c, r=report, w=words: post(
                        c, {"content_text": w,
                            "appeal": {"receipt": r["receipt"]}})))
                until(lambda: waiting_on_the_channel() >= n)
                reports = []
                for i in range(m):
                    c = made._client()
                    self.addCleanup(c.close)
                    reports.append(made._run(lambda c=c, i=i: post(c, {
                        "reporter_ref": f"behind-{i}@example.edu",
                        "content_text": "There is smoke in the fictional "
                                        f"behind lab {i}."})))
                until(lambda: waiting_on_the_channel() >= n + m)
                closes = [made._run(lambda r=report: close_until_decided(r))
                          for report, _ in cards]
                # the arrival lets go at 0.85 s of the first report's wait,
                # read from the database's own clock
                until(lambda: self.conn.execute(
                    "SELECT coalesce(max(extract(epoch FROM "
                    "clock_timestamp() - query_start)), 0) >= 0.85 FROM "
                    "pg_stat_activity WHERE datname = current_database() "
                    "AND wait_event = 'advisory' AND pid <> %s AND query "
                    "LIKE %s", (arrival.info.backend_pid,
                                "%advisory_xact_lock%")).fetchone()[0])
            nw._answered(alarms + reports + closes)
            told = [made._result(self, t, b) for t, b in alarms]
            filed = [made._result(self, t, b) for t, b in reports]
            closed = [made._result(self, t, b) for t, b in closes]
        self._due()
        intake_worker.drain_tick(self._app(), tenant_id=db_util.TENANT)
        finals = [self._card(r["card_id"])[0] for r, _ in cards]
        # the database's statistics are flushed after the fact: read until
        # they settle or the bound passes
        deadline = time.monotonic() + 2
        seen = nw._deadlocks(self.conn) - d0
        while time.monotonic() < deadline:
            time.sleep(0.1)
            seen = nw._deadlocks(self.conn) - d0
        return {"deadlocks": seen,
                "not_admitted": [f for f in filed if f != (200, "admitted")],
                "errors": [t for t in told if not isinstance(t, tuple)],
                "closed": closed, "finals": finals}

    def test_a_refused_act_never_leaves_the_web_door_locked(self):
        """BLOCKING (attack on #808, round three: the cure's F1). The
        waiting-alarm read takes the web door's channel lock as a SESSION
        lock, inside a savepoint, under a 50 ms lock timeout, and treats the
        timeout as "an alarm may be arriving" (`route/apply.py`,
        `_an_alarm_waits`). When the lock is granted as the timeout fires,
        the database still cancels the statement: the savepoint rolls back,
        but a session lock is not a transaction's and is not given back, and
        the code returns without unlocking. The session goes on holding the
        campus's channel lock after its act has ended. On the worker's
        connection, which the beat keeps open from beat to beat and on
        which its terminal pass drives this same engine, it holds it for as
        long as the worker runs: every report and every alarm at the web
        door then waits for it without a bound (the door's own wait on that
        lock), the intake drain's try fails each tick, and every seat's act
        on a card that can hold is refused.
        Built: a session at the web door takes the channel lock and lets it
        go after 40 to 60 ms (swept, one millisecond a step), while a seat's
        not-campus close on a card that can hold, by the route's own
        function on one long-lived connection, asks for it under the act's
        50 ms bound; the close is rolled back each time, so the card stays
        able to hold. After each try, whatever the close's outcome, the
        seat's connection must hold no advisory lock. (A race, so it is
        swept 400 times; at this head about one try in twenty leaves the
        lock held.) Once one is left, another member's report at the web
        door is read waiting on it."""
        from packages.spine.route.apply import ActionRefused
        from packages.spine.triage import ratify
        report, tag = self._report()
        card, key = report["card_id"], f"{db_util.TENANT}:member_web"
        door, seat = self._seat_conn(), self._seat_conn()
        spid = seat.info.backend_pid

        class Undo(Exception):
            pass
        left, outcomes, blocked = [], {}, None
        for i in range(400):
            door.execute("BEGIN")
            door.execute("SELECT pg_advisory_xact_lock(hashtext(%s))", (key,))
            timer = threading.Timer(0.040 + (i % 21) * 0.001,
                                    lambda: door.execute("COMMIT"))
            timer.start()
            try:
                with seat.transaction():
                    try:
                        ratify.dispose_not_campus(
                            seat, tenant_id=db_util.TENANT, card_id=card,
                            actor_ref=made.SEAT,
                            reason="Fictional: not this campus.")
                        outcome = "admitted"
                    except ActionRefused as exc:
                        outcome = ("may be arriving" if "may be arriving"
                                   in str(exc) else "refused")
                    raise Undo
            except Undo:
                pass
            timer.join()
            outcomes[outcome] = outcomes.get(outcome, 0) + 1
            held = self.conn.execute(
                "SELECT count(*) FROM pg_locks WHERE pid = %s AND locktype = "
                "'advisory' AND granted", (spid,)).fetchone()[0]
            if held:
                left.append(outcome)
                if blocked is None:
                    # another member's report at the web door, meanwhile
                    other = made._client()
                    self.addCleanup(other.close)
                    tr, br = made._run(lambda: other.post(
                        "/api/reports", json={
                            "reporter_ref": "door-locked@example.edu",
                            "content_text": "The fictional door-locked hall "
                                            "light is out."}))
                    waited, _ = _blocked_or_done(self.conn, tr, [spid])
                    blocked = waited
                    seat.execute("SELECT pg_advisory_unlock_all()")
                    made._result(self, tr, br)
                else:
                    seat.execute("SELECT pg_advisory_unlock_all()")
        self.assertEqual(self._card(card), ("none", "received"),
                         "fixture: the card moved")
        self.assertEqual(
            left, [], f"after {len(left)} of 400 tries ({outcomes}) the "
            "seat's connection still held the web door's channel lock once "
            "its act had ended; another member's report at the door waited "
            f"on it: {blocked}")

    def test_OPEN_a_refused_close_names_an_alarm_only_when_one_may_be_for_this_report(self):
        """OPEN (attack on #808, round three: the cure's F1; owned by #821).
        A card that can hold, and no alarm for it anywhere: the queue holds
        nothing for it and no door is writing one. Another member's report
        is in flight at the web door, holding its channel lock (a session
        holding it by construction). A seat's not-campus close by the
        console's route is refused, 409, "an alarm may be arriving for this
        report at this moment, so this act cannot be decided now. Nothing
        was written; try again." Nothing about this report is arriving: the
        web door was busy with someone else's. The seat is told of an alarm
        for this report on a ground that says nothing about this report.
        (SLICE ONE closes #821: unmarked; the round-three words it must not
        carry are named literally, as they no longer exist in the product.)
        """
        ALARM_MAY_BE_ARRIVING = "an alarm may be arriving for this report"
        report, tag = self._report()
        card = report["card_id"]
        self.assertEqual(self._queue(), [], "fixture: something waits")
        other = self._seat_conn()
        with other.transaction():
            other.execute("SELECT pg_advisory_xact_lock(hashtext(%s))",
                          (f"{db_util.TENANT}:member_web",))
            closed = self._seat(f"/api/console/cards/{card}/not-campus",
                                {"reason": "Fictional: not this campus."})
        self.assertEqual(closed.status_code, 409, closed.text)
        self.assertNotIn(ALARM_MAY_BE_ARRIVING, closed.text,
                         "the seat was told an alarm may be arriving for "
                         "this report when none was")


if __name__ == "__main__":
    unittest.main()
