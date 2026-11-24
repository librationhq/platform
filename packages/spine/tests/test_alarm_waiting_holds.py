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

from packages.spine.intake import damper  # noqa: E402
from packages.spine.runtime_identity import open_app_connection  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.app_role_fixture import install_app_login  # noqa: E402,E501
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


#: (#482: ~~a test-only login that IS the application's role, as
#: `test_overflow_mark_and_scrub`'s probe is: NOSUPERUSER NOBYPASSRLS
#: NOINHERIT, one membership, `spine_app` (0116), which it becomes at
#: connection start~~: under the Fold the application's socket is admitted
#: only when its session user IS `spine_app`, so a member login that sets
#: the role is refused.) The application's own login, `spine_app`, made a
#: login in each class's own cluster (`app_role_fixture.install_app_login`,
#: its prior posture restored with the class); every connection the
#: product would open on it here is opened through the product's own
#: admission (`runtime_identity.open_app_connection`).


def _make_app_login(cls):
    cls.app_dsn = install_app_login(cls)


def _app(self):
    """The intake worker's own connection: the application's login, as the
    intake worker opens it (#482: through the socket's admission)."""
    conn = open_app_connection(self.app_dsn, db_util.TENANT)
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
    """The door's own connection, as the application's login, admitted as
    the door admits it (#482: `open_app_connection`)."""
    @contextlib.contextmanager
    def _conn():
        conn = open_app_connection(dsn, db_util.TENANT)
        try:
            yield conn
        finally:
            conn.close()
    return _conn


def _seat_conn(self):
    """A seat's act's own connection, as the console's route opens one: the
    application's login, admitted (#482: ~~the owner's~~)."""
    seat = open_app_connection(self.app_dsn, db_util.TENANT)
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
        # (#482) admitted as the door admits it, then paused at the same
        # statement: the pausing cursor is put on the admitted connection
        conn = open_app_connection(dsn, db_util.TENANT)
        conn.cursor_factory = Cursor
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
        # (#482) the routes serve on the application's login, not the owner's
        os.environ["SPINE_DATABASE_URL"] = cls.app_dsn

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


    # ── round two: the seat's read, and the gaps the mutations found ─────
    def _holds_read(self, card):
        """`GET /api/console/cards/{id}/holds` as the signed-in seat."""
        self._sign_in()
        try:
            read = self.client.get(f"/api/console/cards/{card}/holds")
        finally:
            self.client.cookies.clear()
        self.assertEqual(read.status_code, 200, read.text)
        return read.json()

    def _plant(self, tenant, report_id, words, lane, done=False):
        self._rows(
            "INSERT INTO spine.intake_overflow (tenant_id, payload, priority,"
            " drained_at) VALUES (%s, %s, %s, CASE WHEN %s THEN now() END) "
            "RETURNING 1", tenant,
            json.dumps({"source_channel": "member_web"} if done else {
                "source_channel": "member_web", "reporter_ref": None,
                "verification_tier": "unverified", "content_text": words,
                "provenance": {}, "occurred_at": None,
                "appeal": {"where": None, "when": None,
                           "report_id": report_id}}), lane, done)

    def test_A6_the_holds_read_carries_the_alarm_the_act_holds_for(self):
        """A-6 (#826 round one, R4; round two). The seat's holds read and
        the act answer from ONE definition (the same query, the same "the
        card can hold now"), so they never disagree in either direction.
        For each card below: the read's `alarm_waiting`, and whether a
        not-campus close (or, on a closed card, the reopen) is refused for
        a waiting alarm, must be the same answer. (a) her alarm queued past
        the cap: both yes. (b) nothing queued: both no. (c) a calm contest
        waiting (planted, the shape the door writes): both no. (d) another
        campus's waiting alarm row naming this report (planted under the
        other campus): both no. (e) a finished, scrubbed row (planted as the
        drain leaves one): both no. (f) her alarm queued on a card that
        cannot hold (closed): the read no, and the reopen admitted. Then
        (a)'s alarm drained (on main the next member's report carries the
        drain): the read no, the card held by its overlay.

        Red at `cd7b965b`: the read carries no `alarm_waiting` at all."""
        from packages.spine.intake import worker as intake_worker
        from packages.spine.route import apply
        other = "00000000-0000-4000-8000-0000000006c1"
        self._rows("INSERT INTO spine.tenants (tenant_id, slug, display_name,"
                   " synthetic) VALUES (%s, 'waiting-holds-neighbour', "
                   "'Waiting Holds Neighbour College (synthetic)', true) "
                   "ON CONFLICT (tenant_id) DO NOTHING RETURNING 1", other)

        def both(card):
            read = self._holds_read(card).get("alarm_waiting")
            closed = self._not_campus(card)
            return (read, closed.status_code == 409
                    and apply.ALARM_WAITING_REFUSAL in closed.text)
        answers = {}
        # (a)
        waiting, wtag = self._report()
        self._queued_past_the_cap(waiting, made._alarm(wtag))
        answers["a"] = both(waiting["card_id"])
        # (b)
        bare, _ = self._report()
        answers["b"] = both(bare["card_id"])
        # (c)
        calm, ctag = self._report()
        self._plant(db_util.TENANT, calm["report_id"], made._calm(ctag),
                    "normal")
        answers["c"] = both(calm["card_id"])
        # (d)
        theirs, ttag = self._report()
        self._plant(other, theirs["report_id"], made._alarm(ttag),
                    "tripwire_lexicon")
        answers["d"] = both(theirs["card_id"])
        # (e)
        done, dtag = self._report()
        self._plant(db_util.TENANT, done["report_id"], made._alarm(dtag),
                    "tripwire_lexicon", done=True)
        answers["e"] = both(done["card_id"])
        self.assertEqual(answers, {"a": (True, True), "b": (False, False),
                                   "c": (False, False), "d": (False, False),
                                   "e": (False, False)},
                         "the seat's read and the act disagree")
        # (f)
        report, alarm, first = self._first_alarm_on_a_closed_card(
            "closed_not_campus")
        self._burst_live(report["report_id"], alarm)
        self._queued_past_the_cap(report, alarm)
        self.assertFalse(self._holds_read(report["card_id"])["alarm_waiting"])
        self.assertEqual(self._reopen(report["card_id"]).status_code, 200)
        # (a) drained (by the next member's report, whose door carries the
        # drain on main, or by the worker's tick): held by its overlay, no
        # longer by a waiting alarm
        intake_worker.drain_tick(self._app(), tenant_id=db_util.TENANT)
        self.assertEqual(self._rows(
            "SELECT count(*) FROM spine.intake_overflow WHERE tenant_id = %s "
            "AND drained_at IS NULL AND payload->'appeal'->>'report_id' = %s",
            db_util.TENANT, waiting["report_id"])[0][0], 0,
            "fixture: her alarm was not drained")
        after = self._holds_read(waiting["card_id"])
        self.assertEqual((after["overlay"], after["alarm_waiting"]),
                         ("engaged", False))

    def test_A7_the_terminal_acts_are_held_on_the_real_database(self):
        """A-7 (#826 round one's mutation: the set narrowed to drop
        `seal_proof` and `reterminalize` was caught by no test of the real
        database). Their producer is the worker's terminal pass, which
        reaches them only through a correction's return and a lapsed
        ride-back ask; so each is driven by its own function,
        `route.apply.commit_action`, as the application's login, on a card
        put at its gate: `reterminalize` on a card reopened by the seat's
        route (`reopened_for_correction`), `close_unverified` on a card put
        at `(active, work_done, protect_complete)` by a row write (FIXTURE,
        as `test_terminal_organ`'s cards are born). While her alarm about the
        card's report waits past the cap, each is refused naming it, nothing
        written."""
        from packages.spine.route.apply import (ALARM_WAITING_REFUSAL,
                                                ActionRefused, commit_action)
        app = self._app()
        # reterminalize
        report, alarm, first = self._first_alarm_on_a_closed_card(
            "closed_not_campus")
        self.assertEqual(self._reopen(report["card_id"]).status_code, 200)
        self._burst_live(report["report_id"], alarm)
        self._queued_past_the_cap(report, alarm)
        before = self._card(report["card_id"])
        with self.assertRaises(ActionRefused) as held:
            commit_action(app, db_util.TENANT, report["card_id"],
                          "reterminalize",
                          {"from_correction": [], "prior_terminal":
                           "closed_not_campus",
                           "_actor": {"type": "system_job",
                                      "ref": "worker.terminal"}},
                          expect_base="reopened_for_correction")
        self.assertEqual(str(held.exception), ALARM_WAITING_REFUSAL)
        self.assertEqual(self._card(report["card_id"]), before)
        # close_unverified
        report, tag = self._report()
        self._rows(
            "UPDATE spine.cards SET base = 'active', resolve = 'work_done', "
            "protect = 'protect_complete' WHERE tenant_id = %s AND card_id "
            "= %s RETURNING card_id", db_util.TENANT, report["card_id"])
        self._queued_past_the_cap(report, made._alarm(tag))
        with self.assertRaises(ActionRefused) as held:
            commit_action(app, db_util.TENANT, report["card_id"],
                          "close_unverified",
                          {"ask_id": None,
                           "_actor": {"type": "system_job",
                                      "ref": "worker.terminal"}},
                          expect_base="active", expect_resolve="work_done")
        self.assertEqual(str(held.exception), ALARM_WAITING_REFUSAL)
        self.assertEqual(self._card(report["card_id"])[1], "active")

    def test_A8_two_acts_at_once_never_refuse_each_other(self):
        """A-8 (#826 round one's mutation: the try made exclusive was
        caught only by a statement-text pin on the double). Two seats'
        not-campus closes, on two cards that can hold, nothing waiting for
        either, by the route's own function on two connections as the
        application's login. The first is held open at a known point after
        its try and its read (an injected wait at its card write,
        `route.apply._write`, released by the test). The second is decided
        while the first is still held: admitted, never refused as busy.
        Then the first goes on and is admitted too."""
        from packages.spine.route import apply
        from packages.spine.triage import ratify
        one, _ = self._report()
        two, _ = self._report()
        entered, go = threading.Event(), threading.Event()
        real_write = apply._write
        calls = []

        def write_then_wait(*args, **kwargs):
            calls.append(1)
            if len(calls) == 1:
                entered.set()
                if not go.wait(BOUND):
                    raise AssertionError("fixture: never released")
            return real_write(*args, **kwargs)

        def close(card):
            seat = self._app()
            ratify.dispose_not_campus(
                seat, tenant_id=db_util.TENANT, card_id=card,
                actor_ref=made.SEAT, reason="Fictional: not this campus.")
            return "admitted"
        with mock.patch.object(apply, "_write", write_then_wait):
            t1, b1 = made._run(lambda: close(one["card_id"]))
            self.assertTrue(entered.wait(BOUND), "fixture: no first act")
            t2, b2 = made._run(lambda: close(two["card_id"]))
            [second_done] = _answered([(t2, b2)])
            first_still_open = t1.is_alive() and not go.is_set()
            go.set()
            first = made._result(self, t1, b1)
        second = b2.get("result", repr(b2.get("error")))
        self.assertEqual((second_done, first_still_open, second, first),
                         (True, True, "admitted", "admitted"),
                         "an act refused another act on another card")

    def test_A9_the_read_follows_the_try_so_a_committing_door_is_never_missed(self):
        """A-9 (#826 round one's mutation: the queue read moved before the
        try was caught only by the double's order pin; A3 cannot catch it,
        since there the try still fails after the read). Her door has
        written her alarm's queue row past the cap and not committed (her
        own connection paused after the INSERT). A seat's close, on a
        connection whose cursor, right after it reads the queue, releases
        her door and waits until her door has COMMITTED before the act goes
        on (events and a join, never a clock): with the try first, the act
        never reaches that read while her door holds the lock (it answers
        busy at its try); with the read first, it would read before her
        commit and then win the try. The close must never be admitted."""
        from packages.spine.api import app as app_module
        from packages.spine.triage import ratify
        report, tag = self._report()
        card = report["card_id"]
        entered, go, paused = _after_the_queue_write(self.app_dsn)
        her = made._client()
        self.addCleanup(her.close)
        read_done, door_committed = threading.Event(), threading.Event()
        either = threading.Event()   # the act decided, or the act's read

        class AfterTheRead(psycopg.Cursor):
            def execute(self, query, params=None, **kw):
                out = super().execute(query, params, **kw)
                if ("FROM spine.intake_overflow o" in str(query)
                        and not read_done.is_set()):
                    read_done.set()
                    either.set()
                    if not door_committed.wait(BOUND):
                        raise AssertionError("fixture: no commit")
                return out
        # (#482) the seat's connection admitted as the console's route
        # admits it, then paused after its read as before
        seat = open_app_connection(self.app_dsn, db_util.TENANT)
        seat.cursor_factory = AfterTheRead
        self.addCleanup(seat.close)
        seat.execute("SELECT set_config('app.tenant_id', %s, false)",
                     (db_util.TENANT,))

        def close():
            try:
                ratify.dispose_not_campus(
                    seat, tenant_id=db_util.TENANT, card_id=card,
                    actor_ref=made.SEAT, reason="Fictional: not this campus.")
                return "admitted"
            except Exception as exc:  # noqa: BLE001 - the outcome is read
                return str(exc)
            finally:
                either.set()
        with mock.patch.dict(damper.ADMISSION, {"unverified_per_window": 0}):
            with mock.patch.object(app_module, "_conn", paused):
                th, bh = made._run(lambda: self._contest(
                    report["receipt"], made._alarm(tag), her))
                self.assertTrue(entered.wait(BOUND),
                                "fixture: no queue write")
            tc, bc = made._run(close)
            self.assertTrue(either.wait(BOUND), "fixture: the act never "
                            "decided nor read")
            go.set()
            made._result(self, th, bh)   # her door has committed
            door_committed.set()
            outcome = made._result(self, tc, bc)
        self.assertNotEqual(outcome, "admitted",
                            "a close was admitted over her alarm, whose door "
                            "committed after the act's read")
        self.assertEqual(self._card(card)[0], "none")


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


    def test_A10_a_failing_proof_check_holds_where_it_held_before(self):
        """A-10 (#826 round one, R2; #842). The seal's payload (the proof
        check) now runs before the door's lock is tried. Its failure must
        surface exactly where it did: a card the hold refuses holds at
        `guard` (the worker's own rule: "a held card holds at `guard`, never
        at `seal`"), and only an admitted card holds at `seal`. Nothing is
        written either way. And the proof check runs before the door's try
        (the order the double records)."""
        from packages.spine import worker
        start = self.store.state
        order = self.store.order

        def unsealable(*_a, **_k):
            order.append("proof check")
            raise worker._Unsealable("fictional: no checkpoint verifies")
        self.checkpoint.side_effect = unsealable
        self.store.alarm_waits = True
        order.clear()
        held = self._beat()
        self.assertEqual(held["held"], [{"card_id": self.rb.CARD,
                                         "layer": "guard",
                                         "detail": "close_unverified"}])
        self.assertEqual((self.store.state, self.store.events), (start, []))
        self.assertLess(order.index("proof check"), order.index("door try"))
        self.assertFalse(self.store.door_held)
        self.store.alarm_waits = False
        held = self._beat()
        self.assertEqual(held["held"], [{"card_id": self.rb.CARD,
                                         "layer": "seal",
                                         "detail": "fictional: no checkpoint "
                                                   "verifies"}])
        self.assertEqual((self.store.state, self.store.events), (start, []))
        self.assertFalse(self.store.door_held)

if __name__ == "__main__":
    unittest.main()
