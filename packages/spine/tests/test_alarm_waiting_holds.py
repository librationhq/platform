"""A seat's close never overtakes a member's alarm that is waiting in the
web door's queue (#690, slice one, after #808 was closed at its third
review round).

An alarm the web door could not open at once waits in `spine.intake_overflow`
as a tripwire-lane row naming her report. On main that happens to an alarm
past the web door's cap in a flood; the drain opens it later and, on a card
that can hold, holds the card. Until then the card reads `none`, and an act a
live hold would refuse (a not-campus close, the worker's terminal pass)
could close the card first, leaving the drain a closed card that nothing
holds. What these tests hold (`route/apply.py`, `commit_action`):

  * while an alarm for a report on the card waits in the queue, every act
    a live hold would refuse is refused (409), nothing written; once the
    drain lands the alarm, the real hold refuses it;
  * what waits but cannot hold blocks nothing: a calm contest; an alarm
    whose card does not exist yet; an alarm on a card that cannot hold; a
    poisoned row blocks only until its dead letter;
  * the act never waits on the web door: it asks for the door's channel
    lock with a TRY; held by a door that is writing, the act is refused as
    busy, nothing written, and decided on retry; the lock is the act's
    transaction's and goes with it;
  * the worker's terminal pass is refused the same way, through the same
    engine.

Entries are public: `POST /api/reports` with her receipt and without, the
console's not-campus and reopen routes (as the signed-in fictional seat),
the route's own function inside a transaction held open, the intake
worker's drain tick, and the worker's terminal pass over its database
double. States are built by construction (the cap full; a door paused by an
injected wait inside its own transaction; a planted queue row where the
door on main never writes one); never by speed. The doors and the drain run
as the application's own login (`spine_app`). Fictional campus and
identities only.
"""
import contextlib
import json
import os
import pathlib
import sys
import threading
import time
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402

from packages.spine.intake import damper  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import test_repeat_alarm_holds as made  # noqa: E402

BOUND = made.BOUND


def _answered(runs):
    """Joins every `(thread, box)` of `runs` against ONE deadline (`BOUND`)
    and says which have finished: a reply that never came is read at the
    test's own assertion."""
    deadline = time.monotonic() + BOUND
    for thread, _ in runs:
        thread.join(max(0.0, deadline - time.monotonic()))
    return [not thread.is_alive() for thread, _ in runs]


def _deadlocks(conn):
    return conn.execute("SELECT deadlocks FROM pg_stat_database WHERE "
                        "datname = current_database()").fetchone()[0]


#: A test-only login that IS the application's role, as
#: `test_overflow_mark_and_scrub`'s probe is: NOSUPERUSER NOBYPASSRLS
#: NOINHERIT, one membership, `spine_app` (0116), which it becomes at
#: connection start. Made in each class's own cluster and dropped with it.
APP_LOGIN, APP_PASSWORD = "waiting_holds_app_login", "waiting-holds-login"


def _make_app_login(cls):
    with psycopg.connect(db_util.DSN, autocommit=True) as owner:
        owner.execute("DROP ROLE IF EXISTS " + APP_LOGIN)
        owner.execute(
            "CREATE ROLE " + APP_LOGIN + " LOGIN PASSWORD '" + APP_PASSWORD
            + "' NOSUPERUSER NOBYPASSRLS NOINHERIT NOCREATEDB NOCREATEROLE "
            "NOREPLICATION")
        owner.execute("GRANT spine_app TO " + APP_LOGIN)
    cls.addClassCleanup(_drop_app_login)
    cls.app_dsn = make_conninfo(db_util.DSN, user=APP_LOGIN,
                                password=APP_PASSWORD,
                                options="-c role=spine_app")


def _drop_app_login():
    # a role is the cluster's: it goes, or the next class in this process
    # finds the cluster changed and rebuilds
    db_util.stop_db()
    admin = db_util.DSN.rsplit("/", 1)[0] + "/template1"
    with psycopg.connect(admin, autocommit=True) as conn:
        conn.execute("DROP ROLE IF EXISTS " + APP_LOGIN)


def _app(self):
    """The intake worker's own connection: the application's login."""
    conn = psycopg.connect(self.app_dsn, autocommit=True)
    self.addCleanup(conn.close)
    conn.execute("SELECT set_config('app.tenant_id', %s, false)",
                 (db_util.TENANT,))
    who = conn.execute("SELECT current_user, r.rolsuper, r.rolbypassrls "
                       "FROM pg_roles r WHERE r.rolname = session_user"
                       ).fetchone()
    self.assertEqual(who, ("spine_app", False, False),
                     "fixture: the drain does not run as the application")
    return conn


def _app_conn(dsn):
    """The door's own connection, as the application's login."""
    @contextlib.contextmanager
    def _conn():
        conn = psycopg.connect(dsn, autocommit=True)
        try:
            yield conn
        finally:
            conn.close()
    return _conn


def _seat_conn(self):
    seat = psycopg.connect(db_util.DSN, autocommit=True)
    self.addCleanup(seat.close)
    seat.execute("SELECT set_config('app.tenant_id', %s, false)",
                 (db_util.TENANT,))
    return seat


def _queue(self):
    """The rows still WAITING (`damper.ACTIVE`): report, words, lane, and
    whether a drain deferred the row (a `not_before` was written)."""
    return self._rows(
        "SELECT payload->'appeal'->>'report_id', payload->>'content_text',"
        " priority, not_before IS NOT NULL FROM spine.intake_overflow "
        "WHERE tenant_id = %s AND " + damper.ACTIVE + " ORDER BY "
        "enqueued_at", db_util.TENANT)


def _quarantined(self):
    """Dead letters written since this test began (`setUp`'s baseline)."""
    return self._rows("SELECT count(*) FROM spine.staging_quarantine "
                      "WHERE tenant_id = %s", db_util.TENANT)[0][0] - getattr(
                          self, "_dead_before", 0)


def _due(self):
    """FIXTURE: a drain's deferral has passed (`damper.HELD_RETRY_SECONDS`):
    a row write, never a sleep."""
    self._rows("UPDATE spine.intake_overflow SET not_before = now() - "
               "interval '1 second' WHERE tenant_id = %s AND not_before "
               "IS NOT NULL AND " + damper.ACTIVE + " RETURNING overflow_id",
               db_util.TENANT)


class _Borrowed:
    """#669's helpers (`test_repeat_alarm_holds`), borrowed by name so none
    of its tests runs twice; and this module's own."""
    _rows = made.RepeatAlarmHolds._rows
    _card = made.RepeatAlarmHolds._card
    _appeals = made.RepeatAlarmHolds._appeals
    _report = made.RepeatAlarmHolds._report
    _contest = made.RepeatAlarmHolds._contest
    _burst_live = made.RepeatAlarmHolds._burst_live
    _sign_in = made.RepeatAlarmHolds._sign_in
    _seat = made.RepeatAlarmHolds._seat
    _reopen = made.RepeatAlarmHolds._reopen
    _close = made.RepeatAlarmHolds._close
    _hit = made.RepeatAlarmHolds._hit
    _opened = made.RepeatAlarmHolds._opened
    _first_alarm_on_a_closed_card = (
        made.RepeatAlarmHolds._first_alarm_on_a_closed_card)

    _app = _app
    _seat_conn = _seat_conn
    _queue = _queue
    _quarantined = _quarantined
    _due = _due


def _after_the_queue_write(dsn):
    """Her door's own connection, paused right after it writes her queue
    row (`INSERT INTO spine.intake_overflow`), inside her transaction: the
    row is written and not committed, and her door still holds the web
    door's channel lock. Returns `(entered, go, conn)`: the door's
    connection factory, and the events that say it paused and release
    it."""
    entered, go = threading.Event(), threading.Event()

    class Cursor(psycopg.Cursor):
        def execute(self, query, params=None, **kw):
            out = super().execute(query, params, **kw)
            if ("INSERT INTO spine.intake_overflow" in str(query)
                    and not entered.is_set()):
                entered.set()
                if not go.wait(BOUND):
                    raise AssertionError("fixture: never released")
            return out

    @contextlib.contextmanager
    def _conn():
        conn = psycopg.connect(dsn, autocommit=True, cursor_factory=Cursor)
        try:
            yield conn
        finally:
            conn.close()
    return entered, go, _conn


class AlarmWaitingHolds(_Borrowed, unittest.TestCase):
    """One class database."""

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
        _make_app_login(cls)

    def setUp(self):
        self.client.cookies.clear()
        self.enterContext(mock.patch.dict(
            damper.ADMISSION, {"unverified_per_window": 500}))
        self.conn.execute("DELETE FROM spine.intake_overflow WHERE "
                          "tenant_id = %s", (db_util.TENANT,))
        self._dead_before = 0
        self._dead_before = self._quarantined()

    # ── helpers ──────────────────────────────────────────────────────────
    def _not_campus(self, card):
        return self._seat(f"/api/console/cards/{card}/not-campus",
                          {"reason": "Fictional: not this campus."})

    def _queued_past_the_cap(self, report, words):
        """Her contest at the report door, as the application's login, with
        the web door's cap full (main's own road to the queue)."""
        from packages.spine.api import app as app_module
        with mock.patch.object(app_module, "_conn", _app_conn(self.app_dsn)), \
                mock.patch.dict(damper.ADMISSION,
                                {"unverified_per_window": 0}):
            sent = self._contest(report["receipt"], words)
        self.assertEqual(sent["disposition"], "queued",
                         "fixture: not queued past the cap")
        return sent

    def _refused_with(self, reply, sentence_name):
        """(status, whether the reply carries the named refusal)."""
        from packages.spine.route import apply
        return (reply.status_code,
                getattr(apply, sentence_name, "\0") in reply.text)

    # ── A: the hold ──────────────────────────────────────────────────────
    def test_A1_a_close_never_overtakes_her_alarm_queued_past_the_cap(self):
        """A-1. Her report's card can hold (`none`). Her first alarm meets
        the web door's cap and is queued (main's own road), with the 911
        flag. A seat's not-campus close, by the console's route, comes after
        her alarm and before any drain: refused (409), naming the alarm
        that waits, nothing written. The intake worker's tick, as the
        application's login, lands her alarm: her card engaged. The same
        close again: refused by the live hold itself. No deadlock.

        Red on main: the close is admitted (200), and the drain then opens
        her alarm on a closed card that nothing holds."""
        from packages.spine.intake import worker as intake_worker
        d0 = _deadlocks(self.conn)
        report, tag = self._report()
        card = report["card_id"]
        sent = self._queued_past_the_cap(report, made._alarm(tag))
        self.assertTrue(sent["emergency_redirect"])
        first = self._not_campus(card)
        self.assertEqual(first.status_code, 409,
                         "a close came after her waiting alarm and was "
                         f"admitted: {first.text}")
        self.assertEqual(self._refused_with(first, "ALARM_WAITING_REFUSAL"),
                         (409, True), first.text)
        self.assertEqual(self._card(card)[0], "none")
        tick = intake_worker.drain_tick(self._app(), tenant_id=db_util.TENANT)
        self.assertEqual(tick["drained"], 1, tick)
        self.assertEqual(self._card(card)[0], "engaged")
        again = self._not_campus(card)
        self.assertEqual(
            (again.status_code, self._card(card)[0],
             self._refused_with(again, "ALARM_WAITING_REFUSAL")[1]),
            (409, "engaged", False), again.text)
        self.assertEqual(_deadlocks(self.conn), d0)

    def test_A2_what_waits_and_what_holds_nothing(self):
        """A-2, the population, each case on main's own roads. (a) A calm
        contest waiting for her report holds nothing: the close on its card
        is admitted. Main's door never queues an anchored calm contest (it
        is not gated by the cap), so its row is PLANTED, in the shape
        `appeal._queue` writes. (b) An un-anchored alarm past the cap waits;
        its card does not exist yet: a close on another member's card is
        admitted. (c) Her alarm past the cap on a card that cannot hold
        (closed): a named human's reopen is admitted; the alarm blocks
        nothing a live hold would not. (d) A poisoned alarm row (PLANTED,
        words the door would never write) blocks the close while it waits;
        the drain dead-letters it into the quarantine, unreconciled and not
        yet paged, which is what the paging lane pages; and the block ends
        with it: the close is admitted.

        Red on main at (d): the close is admitted while the row waits."""
        from packages.spine.intake import worker as intake_worker
        app = self._app()

        def plant(report_id, words, lane):
            self._rows(
                "INSERT INTO spine.intake_overflow (tenant_id, payload, "
                "priority) VALUES (%s, %s, %s) RETURNING 1", db_util.TENANT,
                json.dumps({"source_channel": "member_web",
                            "reporter_ref": None,
                            "verification_tier": "unverified",
                            "content_text": words, "provenance": {},
                            "occurred_at": None,
                            "appeal": {"where": None, "when": None,
                                       "report_id": report_id}}), lane)
        # (a)
        calm_report, calm_tag = self._report()
        plant(calm_report["report_id"], made._calm(calm_tag), "normal")
        closed = self._not_campus(calm_report["card_id"])
        self.assertEqual(closed.status_code, 200, closed.text)
        self.conn.execute("DELETE FROM spine.intake_overflow WHERE "
                          "tenant_id = %s", (db_util.TENANT,))
        # (b)
        other, other_tag = self._report()
        from packages.spine.api import app as app_module
        with mock.patch.object(app_module, "_conn", _app_conn(self.app_dsn)), \
                mock.patch.dict(damper.ADMISSION,
                                {"unverified_per_window": 0}):
            bare = self.client.post("/api/reports", json={
                "reporter_ref": f"bare-{other_tag}@example.edu",
                "content_text": made._alarm(other_tag),
                "appeal": {"where": "the fictional quad"}})
        self.assertEqual(bare.json()["disposition"], "queued", bare.text)
        closed = self._not_campus(other["card_id"])
        self.assertEqual(closed.status_code, 200, closed.text)
        self.conn.execute("DELETE FROM spine.intake_overflow WHERE "
                          "tenant_id = %s", (db_util.TENANT,))
        # (c)
        report, alarm, first = self._first_alarm_on_a_closed_card(
            "closed_not_campus")
        self._burst_live(report["report_id"], alarm)
        self._queued_past_the_cap(report, alarm)
        self.assertEqual(self._reopen(report["card_id"]).status_code, 200)
        self.conn.execute("DELETE FROM spine.intake_overflow WHERE "
                          "tenant_id = %s", (db_util.TENANT,))
        # (d)
        poisoned, ptag = self._report()
        plant(poisoned["report_id"], 12345, "tripwire_lexicon")
        refused = self._not_campus(poisoned["card_id"])
        self.assertEqual(refused.status_code, 409,
                         "a close was admitted while a poisoned alarm row "
                         f"waited: {refused.text}")
        intake_worker.drain_tick(app, tenant_id=db_util.TENANT)
        self.assertEqual(self._quarantined(), 1,
                         "the poisoned row was not dead-lettered")
        self.assertEqual(self._rows(
            "SELECT count(*) FROM spine.staging_quarantine WHERE tenant_id "
            "= %s AND paged_at IS NULL AND reconciled_at IS NULL",
            db_util.TENANT)[0][0] >= 1, True,
            "the dead letter is not in the paging lane's set")
        closed = self._not_campus(poisoned["card_id"])
        self.assertEqual(closed.status_code, 200, closed.text)

    def test_A3_a_close_meeting_a_door_that_is_writing(self):
        """A-3, the try. (i) Her door has queued her alarm past the cap and
        is paused before it commits (her door's own connection waits right
        after its queue INSERT), holding the web door's channel lock. A seat's
        close, by the console's route, is decided while her door still
        holds it: refused as busy (409, nothing written), never waiting on
        her door. Her door commits; the same close is refused again, now
        naming her waiting alarm. (ii) Another member's REPORT is paused at
        the web door holding the same lock (an injected wait in its own
        transaction), and no alarm exists for this card: the close is
        refused as busy, with a sentence that names no alarm for this
        report (#821); the report goes on; the same close on retry is
        admitted. After every act, the seat's connection holds no advisory
        lock.

        Red on main at (i): the close is admitted while her alarm waits."""
        from packages.spine.api import app as app_module
        report, tag = self._report()
        card = report["card_id"]
        entered, go, paused = _after_the_queue_write(self.app_dsn)
        her = made._client()
        self.addCleanup(her.close)
        with mock.patch.dict(damper.ADMISSION, {"unverified_per_window": 0}):
            with mock.patch.object(app_module, "_conn", paused):
                th, bh = made._run(lambda: self._contest(
                    report["receipt"], made._alarm(tag), her))
                self.assertTrue(entered.wait(BOUND),
                                "fixture: no queue write")
            tc, bc = made._run(lambda: self._not_campus(card))
            [decided] = _answered([(tc, bc)])
            door_still_paused = th.is_alive() and not go.is_set()
            go.set()
            closed = made._result(self, tc, bc)
            sent = made._result(self, th, bh)
        self.assertEqual((decided, door_still_paused), (True, True),
                         "the close waited for her door's lock")
        self.assertEqual(closed.status_code, 409,
                         f"a close was admitted while her door wrote her "
                         f"alarm: {closed.text}")
        self.assertEqual(self._refused_with(closed, "DOOR_BUSY_REFUSAL"),
                         (409, True), closed.text)
        self.assertEqual(sent["disposition"], "queued")
        again = self._not_campus(card)
        self.assertEqual(self._refused_with(again, "ALARM_WAITING_REFUSAL"),
                         (409, True), again.text)
        self.assertEqual(self._card(card)[0], "none")
        # (ii) another member's report holds the door; no alarm for this card
        self.conn.execute("DELETE FROM spine.intake_overflow WHERE "
                          "tenant_id = %s", (db_util.TENANT,))
        mine, mtag = self._report()
        entered, go = threading.Event(), threading.Event()
        real_counts = damper.window_counts

        def counts_then_wait(*args, **kwargs):
            if not entered.is_set():
                entered.set()
                if not go.wait(BOUND):
                    raise AssertionError("fixture: never released")
            return real_counts(*args, **kwargs)
        other = made._client()
        self.addCleanup(other.close)
        with mock.patch.object(app_module, "_conn", _app_conn(self.app_dsn)), \
                mock.patch.object(damper, "window_counts", counts_then_wait):
            tr, br = made._run(lambda: other.post("/api/reports", json={
                "reporter_ref": f"other-{mtag}@example.edu",
                "content_text": f"The fictional {mtag} lamp is out."}))
            self.assertTrue(entered.wait(BOUND), "fixture: no report")
            busy = self._not_campus(mine["card_id"])
            go.set()
            filed = made._result(self, tr, br)
        self.assertEqual(self._refused_with(busy, "DOOR_BUSY_REFUSAL"),
                         (409, True), busy.text)
        self.assertNotIn("alarm", busy.json()["detail"].lower(),
                         "a busy door was told as an alarm for this report")
        self.assertEqual(filed.json()["disposition"], "admitted", filed.text)
        retried = self._not_campus(mine["card_id"])
        self.assertEqual(retried.status_code, 200, retried.text)

    def test_A4_the_act_never_leaves_the_door_lock_held(self):
        """A-4. The lock the act asks for is its transaction's (a
        transaction-level try): held by nobody once the act ends, on every
        road it can take. On one long-lived connection (as the worker keeps
        one from beat to beat), a seat's close by the route's own function:
        refused while an alarm waits; refused as busy while another session
        holds the lock; refused inside a transaction the caller then rolls
        back; and refused when the read itself fails (a statement the
        database refuses, injected). After each, the connection holds no
        advisory lock (`pg_locks`), and another member's report at the web
        door is admitted at once."""
        from packages.spine.route import apply
        from packages.spine.route.apply import ActionRefused
        from packages.spine.triage import ratify
        report, tag = self._report()
        card = report["card_id"]
        self._queued_past_the_cap(report, made._alarm(tag))
        seat = self._seat_conn()
        spid = seat.info.backend_pid

        def close():
            ratify.dispose_not_campus(
                seat, tenant_id=db_util.TENANT, card_id=card,
                actor_ref=made.SEAT, reason="Fictional: not this campus.")

        def held():
            return self.conn.execute(
                "SELECT count(*) FROM pg_locks WHERE pid = %s AND locktype "
                "= 'advisory'", (spid,)).fetchone()[0]
        outcomes = []
        # refused: an alarm waits
        with self.assertRaises(ActionRefused):
            close()
        outcomes.append(held())
        # at once, so a lock left held fails here and not later, when
        # the next door would wait for it without a bound (main's door)
        self.assertEqual(outcomes[-1], 0, "the act left the web door's "
                         "lock held after: an alarm waited")
        # refused: busy
        door = self._seat_conn()
        with door.transaction():
            door.execute("SELECT pg_advisory_xact_lock(hashtext(%s))",
                         (f"{db_util.TENANT}:member_web",))
            with self.assertRaises(ActionRefused):
                close()
        outcomes.append(held())
        # at once, so a lock left held fails here and not later, when
        # the next door would wait for it without a bound (main's door)
        self.assertEqual(outcomes[-1], 0, "the act left the web door's "
                         "lock held after: the door was busy")

        # refused inside the caller's transaction, then rolled back
        class Undo(Exception):
            pass
        with self.assertRaises(Undo):
            with seat.transaction():
                with self.assertRaises(ActionRefused):
                    close()
                raise Undo
        outcomes.append(held())
        # at once, so a lock left held fails here and not later, when
        # the next door would wait for it without a bound (main's door)
        self.assertEqual(outcomes[-1], 0, "the act left the web door's "
                         "lock held after: the caller rolled back")
        # the read itself refused by the database
        real = apply._ALARM_WAITS_SQL
        with mock.patch.object(apply, "_ALARM_WAITS_SQL",
                               real.replace("SELECT EXISTS",
                                            "SELECT 1/0 = 1 AND EXISTS", 1)):
            with self.assertRaises(psycopg.errors.DivisionByZero):
                close()
        outcomes.append(held())
        # at once, so a lock left held fails here and not later, when
        # the next door would wait for it without a bound (main's door)
        self.assertEqual(outcomes[-1], 0, "the act left the web door's "
                         "lock held after: the read failed")
        self.assertEqual(outcomes, [0, 0, 0, 0],
                         "the act left the web door's lock held")
        filed = self.client.post("/api/reports", json={
            "reporter_ref": f"after-{tag}@example.edu",
            "content_text": f"The fictional {tag} lamp is out."})
        self.assertEqual(filed.json()["disposition"], "admitted", filed.text)


class TheTerminalPassIsHeldToo(unittest.TestCase):
    """A-5. The worker's terminal pass drives the same engine
    (`close_unverified` of a lapsed ride-back ask, `test_ride_back_terminal_
    eligibility`'s database double, which pins the statements' order and
    that the act's lock goes with its transaction)."""

    @classmethod
    def setUpClass(cls):
        from packages.spine.tests import test_ride_back_terminal_eligibility
        cls.rb = test_ride_back_terminal_eligibility

    def setUp(self):
        self.rb.FictionalTerminalEligibility.setUp(self)

    def _beat(self):
        return self.rb.FictionalTerminalEligibility.beat(self)

    def test_A5_the_terminal_pass_holds_while_an_alarm_waits_or_the_door_writes(self):
        """While an alarm waits for the card's report, and again while the
        web door is writing, the terminal pass's close is held at the guard:
        nothing written, the card unchanged, the act's transaction ended
        with the lock (the double's own record). With neither, it closes,
        once.

        Red on main: the close is written while the alarm waits."""
        start = self.store.state
        self.store.alarm_waits = True
        held = self._beat()
        self.assertEqual(held.get("closed"), None, held)
        self.assertEqual((self.store.state, self.store.events), (start, []))
        self.assertEqual(held["held"], [{"card_id": self.rb.CARD,
                                         "layer": "guard",
                                         "detail": "close_unverified"}])
        self.assertFalse(self.store.door_held)
        self.store.alarm_waits, self.store.door_busy = False, True
        self.store.order.clear()
        held = self._beat()
        self.assertEqual((self.store.state, self.store.events), (start, []))
        self.assertNotIn("alarm read", self.store.order)
        self.assertFalse(self.store.door_held)
        self.store.door_busy = False
        closed = self._beat()
        self.assertEqual(closed.get("closed"), 1)
        self.assertEqual(self.store.state, self.rb.CLOSED)


if __name__ == "__main__":
    unittest.main()
