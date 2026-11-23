"""#690: a person's alarm, and the campus's door behind it, never wait on a
card's row lock without a bound.

What these tests hold (`appeal.py`, `open_appeal` and `submit_appeal`;
`intake/damper.py`, `RowHeld` and the drain):
  * her alarm on a card whose overlay is not `none` (held, or its hold ran)
    takes no lock on the card's row: a holder of that row never delays her
    reply, nor the campus's door behind her;
  * every lock wait under the campus's appeal lock is bounded by
    `appeal.ROW_WAIT_MS`; past it she is answered at once, with the 911
    line, and her appeal is queued as one past the web door's cap is, never
    dropped; the drain opens it under the same rule once the holder lets
    go, and a held case reaches the on-call by the sweep, as a queued alarm
    always has;
  * (round two) the drain opens a queued appeal under its own bound,
    `appeal.QUEUED_ROW_WAIT_MS`, never the door's: nobody's reply, and not
    the worker's tick, waits on a queued row (N-1); a calm contest past the
    bound is kept, lands once, and her page says it waits in line (C-1);
  * (round three, after #634) her appeal's clock starts inside the bound:
    a bounded-out alarm leaves no appeal and no clock, and once drained her
    clock runs from when the door received her (K-1);
  * the bound never outlives the appeal's own decision;
  * the handoff sweep is not changed (its contract pins the card's row FOR
    UPDATE across the provider call): an alarm that must write on a card
    the sweep is working is answered within the bound and lands after.

Each failure mode is named in the maker's FAILURE-MODES list (W, R, T, B, Q,
D, O) and each test's docstring names the modes it holds and where it is
red on the base (`1f4603ab`). Entries are public: `POST /api/reports` with a
receipt and without, `POST /r/{receipt}`, the console's routes as the
signed-in fictional seat or the routes' own functions inside a transaction
held open, the intake worker's drain tick, the worker's beat (the handoff
sweep with the fake provider; page delivery to a fake wire). Every wait is
held open by construction: a row lock on a second connection kept until
the reply has arrived, an injected wait inside a transaction, or the
product's own beat paused inside the provider call. (#690 round two, D4:
every door and every drain that lands a bounded-out alarm, and the beat
that pages the on-call for one, runs as `APP_LOGIN`, a login that is the
application's role `spine_app` and nothing more, never as the owner; the
owner's connection is the fixture only.) "Answered without
waiting" is read from the holder still holding when the reply came, and
from a reply that a bounded wait could not have produced. Fictional campus
and identities only.
"""
import contextlib
import datetime
import html
import json
import os
import pathlib
import sys
import threading
import time
import unittest
import uuid
from unittest import mock
from urllib.parse import urlencode

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402

from packages.spine.intake import damper  # noqa: E402
from packages.spine.intake.tripwire import TRIPWIRE_VERSION  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import test_repeat_alarm_holds as made  # noqa: E402

SEAT, ONCALL, EP_ONCALL = made.SEAT, made.ONCALL, made.EP_ONCALL
BOUND = made.BOUND


def _answered(runs):
    """Joins every `(thread, box)` of `runs` against ONE deadline (`BOUND`),
    then says which have finished: a reply that never came is read here,
    at the test's own assertion, not at a join."""
    deadline = time.monotonic() + BOUND
    for thread, _ in runs:
        thread.join(max(0.0, deadline - time.monotonic()))
    return [not thread.is_alive() for thread, _ in runs]


def _deadlocks(conn):
    return conn.execute("SELECT deadlocks FROM pg_stat_database WHERE "
                        "datname = current_database()").fetchone()[0]


#: #690 round two (D4): a test-only login that IS the application's role,
#: as `test_overflow_mark_and_scrub`'s probe is: NOSUPERUSER NOBYPASSRLS
#: NOINHERIT, holding one membership, `spine_app` (0116: RLS-bound, no
#: DELETE on any `spine` table), which it becomes at connection start. Made
#: in each class's own database cluster and dropped with it.
APP_LOGIN, APP_PASSWORD = "never_waits_app_login", "never-waits-login"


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
    # finds the cluster changed and rebuilds (`test_overflow_mark_and_scrub`)
    db_util.stop_db()
    admin = db_util.DSN.rsplit("/", 1)[0] + "/template1"
    with psycopg.connect(admin, autocommit=True) as conn:
        conn.execute("DROP ROLE IF EXISTS " + APP_LOGIN)


def _app(self):
    """The intake worker's own connection: the application's login, on this
    test's campus (`db_util.TENANT`, which the governed handoff's fixture
    sets per test)."""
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
    """The door's own connection, as the application's login (`APP_LOGIN`:
    0116's `spine_app`, which RLS binds)."""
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


def _held(self):
    """Her report, and her first alarm, which holds her card."""
    report, tag = self._report()
    alarm = made._alarm(tag)
    first = self._contest(report["receipt"], alarm)
    self.assertEqual(self._card(report["card_id"])[0], "engaged",
                     "fixture: her first alarm did not hold her card")
    return report, alarm, first["appeal_id"]


def _reopened(self):
    """Her first alarm on a closed card (sealed true, nothing held),
    then a named human's reopen: a card that can hold and is not."""
    report, alarm, first = self._first_alarm_on_a_closed_card(
        "closed_not_campus")
    self.assertEqual(self._reopen(report["card_id"]).status_code, 200)
    self.assertEqual(self._card(report["card_id"]),
                     ("none", "reopened_for_correction"))
    return report, alarm, first


def _queue(self):
    """The rows still WAITING (#510, founder ruling 160: a landed row is
    marked `drained_at` and stays, with her words removed; the queue is
    `damper.ACTIVE`). The last column says whether a drain DEFERRED the row
    (a `not_before` was written: a door's queue write leaves it empty).
    (#690 round five, HOSTED: it read `not_before > now()`, a comparison
    with the drain's one-second deferral clock, which a slow runner could
    pass between the drain and the read.)"""
    return self._rows(
        "SELECT payload->'appeal'->>'report_id', payload->>'content_text',"
        " priority, not_before IS NOT NULL FROM spine.intake_overflow "
        "WHERE tenant_id = %s AND " + damper.ACTIVE + " ORDER BY "
        "enqueued_at", db_util.TENANT)


def _done(self):
    """The rows that LEFT the queue (#510): each marked, and what is left of
    its payload, which must be the door's channel word and nothing of hers."""
    return self._rows(
        "SELECT priority, payload FROM spine.intake_overflow WHERE "
        "tenant_id = %s AND drained_at IS NOT NULL ORDER BY enqueued_at",
        db_util.TENANT)


def _quarantined(self):
    """Dead letters written since this test began (`setUp`'s baseline: a
    test that plants a poisoned row leaves its dead letter in the class's
    database, and the quarantine keeps every row)."""
    return self._rows("SELECT count(*) FROM spine.staging_quarantine "
                      "WHERE tenant_id = %s", db_util.TENANT)[0][0] - getattr(
                          self, "_dead_before", 0)


def _due(self):
    """FIXTURE: the deferral's second has passed (`damper.
    HELD_RETRY_SECONDS`): a row write, never a sleep."""
    self._rows("UPDATE spine.intake_overflow SET not_before = now() - "
               "interval '1 second' WHERE tenant_id = %s AND not_before "
               "IS NOT NULL AND " + damper.ACTIVE + " RETURNING overflow_id",
               db_util.TENANT)


@contextlib.contextmanager
def _row_held(self, card_id, mode="FOR UPDATE"):
    """A second session holds her card's row (the sweep's own mode by
    default, `handoff._rows`) until the block ends; yields a function
    that says whether it still holds it, read from pg_locks."""
    holder = self._seat_conn()
    pid = holder.info.backend_pid
    with holder.transaction():
        holder.execute(f"SELECT 1 FROM spine.cards WHERE tenant_id = %s "
                       f"AND card_id = %s {mode}",
                       (db_util.TENANT, card_id))

        def holding():
            # its transaction is still open, with the row lock's table
            # lock on cards granted (a row lock lives in the row, its
            # holder's RowShareLock in pg_locks)
            return bool(self.conn.execute(
                "SELECT count(*) FROM pg_locks WHERE pid = %s AND "
                "granted AND relation = 'spine.cards'::regclass AND "
                "mode = 'RowShareLock'", (pid,)).fetchone()[0])
        self.assertTrue(holding(), "fixture: the holder holds nothing")
        yield holding


class _Borrowed:
    """The maker of #669's helpers, borrowed by name so none of its tests
    runs twice."""
    _rows = made.RepeatAlarmHolds._rows
    _card = made.RepeatAlarmHolds._card
    _appeals = made.RepeatAlarmHolds._appeals
    _state = made.RepeatAlarmHolds._state
    _opened = made.RepeatAlarmHolds._opened
    _opened_on = made.RepeatAlarmHolds._opened_on
    _hit = made.RepeatAlarmHolds._hit
    _report = made.RepeatAlarmHolds._report
    _contest = made.RepeatAlarmHolds._contest
    _burst_live = made.RepeatAlarmHolds._burst_live
    _sign_in = made.RepeatAlarmHolds._sign_in
    _seat = made.RepeatAlarmHolds._seat
    _close = made.RepeatAlarmHolds._close
    _reopen = made.RepeatAlarmHolds._reopen
    _age = made.RepeatAlarmHolds._age
    _release = made.RepeatAlarmHolds._release
    _first_alarm_on_a_closed_card = (
        made.RepeatAlarmHolds._first_alarm_on_a_closed_card)
    _repeat = made.RepeatAlarmHolds._repeat
    _folds_into = made.RepeatAlarmHolds._folds_into
    _holds_on_its_own = made.RepeatAlarmHolds._holds_on_its_own

    # the mixin's own helpers, module-level so this class reads no
    # database it does not build (`test_suite_integrity`)
    _seat_conn = _seat_conn
    _held = _held
    _reopened = _reopened
    _queue = _queue
    _done = _done
    _app = _app
    _quarantined = _quarantined
    _due = _due
    _row_held = _row_held


class HerAlarmNeverWaits(_Borrowed, unittest.TestCase):
    """Part A, the bound, the queue road and the pairs. One class database."""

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
            "VALUES (%s, %s)", (db_util.TENANT, ONCALL))
        _make_app_login(cls)

    def setUp(self):
        self.client.cookies.clear()
        self.enterContext(mock.patch.dict(
            damper.ADMISSION, {"unverified_per_window": 500}))
        # (#690 round five, HOSTED) a row a drain deferred is claimable
        # again only when a test says so (`_due`, a row write), never
        # because a slow runner let the one-second deferral pass inside a
        # drain's pass
        self.enterContext(mock.patch.object(damper, "HELD_RETRY_SECONDS",
                                            3600))
        # every test starts with an empty queue: a row one test left would
        # be drained by the next test's first web report
        self.conn.execute("DELETE FROM spine.intake_overflow WHERE "
                          "tenant_id = %s", (db_util.TENANT,))
        self._dead_before = 0
        self._dead_before = self._quarantined()

    # ── W: a held card's row held; her reply and the campus behind her ───
    def test_W1_W4_her_repeat_on_a_held_card_and_the_campus_never_wait_on_its_row(self):
        """W-1, W-4, O-4. Her card is held by her first alarm; a second
        session holds its row FOR UPDATE (the sweep's mode) for the whole
        test. As the application's role, at the web door: her repeat;
        another member's emergency report; another member's first alarm on
        their own report; a third member's calm contest. Every one is
        answered while the holder still holds: her repeat folds into her
        first alarm (a bounded wait would have queued it), the report is
        admitted with the 911 line, the other alarm holds the other card,
        the calm contest is opened.

        Red on the base: her repeat waits on the row (the base reads it FOR
        NO KEY UPDATE for every anchored alarm) and so does everyone behind
        her; the threads are still running when the holder is checked."""
        report, alarm, first = self._held()
        other, other_tag = self._report()
        third, third_tag = self._report()
        self._burst_live(report["report_id"], alarm)
        clients = [made._client() for _ in range(4)]
        for c in clients:
            self.addCleanup(c.close)
        from packages.spine.api import app as app_module
        with mock.patch.object(app_module, "_conn", _app_conn(self.app_dsn)), \
                self._row_held(report["card_id"]) as holding:
            runs = [made._run(f) for f in (
                lambda: self._contest(report["receipt"], alarm, clients[0]),
                lambda: clients[1].post("/api/reports", json={
                    "reporter_ref": f"other-{other_tag}@example.edu",
                    "content_text":
                        f"There is smoke in the fictional {other_tag} lab."}),
                lambda: self._contest(other["receipt"], made._alarm(other_tag),
                                      clients[2]),
                lambda: self._contest(third["receipt"], made._calm(third_tag),
                                      clients[3]))]
            answered = _answered(runs)
            still = holding()
        self.assertEqual((answered, still), ([True] * 4, True),
                         "a reply waited behind the session holding her held "
                         "card's row")
        again, filed, theirs, calm = [made._result(self, t, b)
                                      for t, b in runs]
        self.assertEqual((again["disposition"], again["appeal_id"],
                          again["emergency_redirect"]),
                         ("appealed", first, True),
                         "her repeat on a held card did not fold at once")
        self.assertEqual((filed.status_code, filed.json()["disposition"],
                          filed.json()["emergency_redirect"]),
                         (200, "admitted", True), filed.text)
        self.assertEqual((theirs["disposition"], theirs["emergency_redirect"]),
                         ("appealed", True))
        self.assertEqual(self._card(other["card_id"])[0], "engaged")
        self.assertEqual(calm["disposition"], "appealed")
        self.assertEqual(self._appeals(report["report_id"]), [first])

    def test_W2_her_repeat_while_a_seats_contact_attempt_is_in_flight(self):
        """W-2 (and D, her alarm against the release's first step, the act
        first). A named human's contact attempt on her held card runs inside
        a transaction held open (the route's own function, which takes the
        card's row FOR UPDATE); her repeat and then a new alarm of hers with
        other words come in. Both are answered while the seat's transaction
        is open: the repeat folds at once (no lock on a held card's row);
        the new alarm, whose own appeal needs a key share on that row, is
        queued with the 911 line at the bound. The seat commits; the drain
        opens the new alarm as her own act, sealed true. No deadlock.

        Red on the base at the first assertion: her repeat waits on the
        seat's lock."""
        from packages.spine.triage import release
        report, alarm, first = self._held()
        self._age(report["card_id"])
        self._burst_live(report["report_id"], alarm)
        seat = self._seat_conn()
        her = made._client()
        self.addCleanup(her.close)
        d0 = _deadlocks(self.conn)
        with seat.transaction():
            release.record_contact_attempt(
                seat, tenant_id=db_util.TENANT, card_id=report["card_id"],
                actor_ref=SEAT, reason="Fictional: the seat called.")
            t1, b1 = made._run(lambda: self._contest(report["receipt"], alarm,
                                                     her))
            t1.join(BOUND)
            first_done = not t1.is_alive()
            t2, b2 = made._run(lambda: self._contest(
                report["receipt"], "There is a fire in the fictional annex.",
                her))
            t2.join(BOUND)
            second_done = not t2.is_alive()
        again, other = made._result(self, t1, b1), made._result(self, t2, b2)
        self.assertEqual((first_done, second_done), (True, True),
                         "her alarm waited on a seat's open transaction on "
                         "her held card")
        self.assertEqual((again["disposition"], again["appeal_id"]),
                         ("appealed", first))
        self.assertEqual((other["disposition"], other["emergency_redirect"]),
                         ("queued", True))
        self.assertEqual(self._card(report["card_id"])[0], "contact_attempted")
        [drained] = damper.drain_overflow(
            self._app(), tenant_id=db_util.TENANT, source_channel="member_web",
            limit=5)
        self.assertEqual(self._appeals(report["report_id"]),
                         [first, drained["appeal_id"]])
        self.assertEqual(self._hit(drained["appeal_id"]),
                         {"version": TRIPWIRE_VERSION, "hit": True})
        self.assertEqual(_deadlocks(self.conn), d0)

    def test_W5_W6_her_alarm_on_a_card_that_can_hold_with_its_row_held_past_the_bound(self):
        """W-5, W-6, W-4, O-2, O-4. Her card can hold (reopened, `none`); a
        second session holds its row (a seat's mode, FOR NO KEY UPDATE)
        until every reply below has arrived. As the application's role:
        her repeat at the web door, and the same alarm from her receipt
        page; another member's emergency report after her, whose own
        door's drain meets her two queued alarms. Each is answered while
        the holder still holds: hers as queued, with the 911 line and
        nothing that says a named human holds it (the JSON reply carries no
        words; the page leads with the safety line and says it waits in
        line); the report admitted. Her two alarms are kept as two queue
        rows at the tripwire's priority, each deferred once by that drain,
        nothing in quarantine, nothing engaged, no appeal written. The
        holder lets go; once the deferral has passed (FIXTURE), the intake
        worker's drain tick opens them under the same rule: the
        first opens her own appeal and act and engages the card, the second
        folds into it. (The page that reaches the on-call is
        `HeldCaseReachesTheOnCall`.)

        Red on the base at the first assertion: her alarm waits for the
        holder with no bound."""
        from packages.spine.api import app as app_module
        from packages.spine.api import receipt_door
        from packages.spine.intake import worker as intake_worker
        from packages.spine import ride_back
        report, alarm, first = self._reopened()
        other, other_tag = self._report()
        self._burst_live(report["report_id"], alarm)
        her, page, theirs = made._client(), made._client(), made._client()
        for c in (her, page, theirs):
            self.addCleanup(c.close)
        with mock.patch.object(app_module, "_conn", _app_conn(self.app_dsn)), \
                self._row_held(report["card_id"],
                               "FOR NO KEY UPDATE") as holding:
            # one after another, so the order below is the order of acts
            answered, replies = [], []
            for act in (
                    lambda: self._contest(report["receipt"], alarm, her),
                    lambda: page.post(
                        f"/r/{report['receipt']}", content=urlencode(
                            {"why": alarm}),
                        headers={"content-type":
                                 "application/x-www-form-urlencoded"}),
                    # her two queued alarms are met by this report's own
                    # drain (the door's): each turned back once, deferred
                    lambda: theirs.post("/api/reports", json={
                        "reporter_ref": f"other-{other_tag}@example.edu",
                        "content_text": f"There is smoke in the fictional "
                                        f"{other_tag} lab."})):
                run = made._run(act)
                answered += _answered([run])
                replies.append(run)
                if not answered[-1]:
                    break
            still = holding()
            kept = self._queue()
            card_meanwhile = self._card(report["card_id"])
        self.assertEqual((answered, still), ([True] * 3, True),
                         "a reply waited for the holder of a card that can "
                         "hold, with no bound")
        queued, paged, filed = [made._result(self, t, b) for t, b in replies]
        self.assertEqual(
            (queued["disposition"], queued["emergency_redirect"],
             queued.get("words"), queued.get("appeal_id")),
            ("queued", True, None, None),
            "past the bound she was not told 911 and queued, or was told "
            "something the record does not hold")
        self.assertEqual(paged.status_code, 200, paged.text)
        self.assertIn(html.escape(ride_back.SAFETY), paged.text)
        self.assertIn(html.escape(receipt_door.CONTEST_QUEUED), paged.text)
        self.assertNotIn(html.escape(receipt_door.CONTEST_RECEIVED),
                         paged.text)
        self.assertEqual((filed.status_code, filed.json()["disposition"]),
                         (200, "admitted"), filed.text)
        self.assertEqual(kept, [(report["report_id"], alarm,
                                 "tripwire_lexicon", True)] * 2,
                         "her alarm was not kept in the queue, whole")
        self.assertEqual(card_meanwhile, ("none", "reopened_for_correction"))
        self.assertEqual(self._appeals(report["report_id"]), [first])
        self.assertEqual(self._quarantined(), 0)

        # the holder let go: the worker's drain applies the same rule
        self._due()
        self._burst_live(report["report_id"], alarm)
        tick = intake_worker.drain_tick(self._app(), tenant_id=db_util.TENANT)
        self.assertEqual(tick["drained"], 2, tick)
        self.assertEqual(self._queue(), [])
        # #510: both rows stay, marked done, holding none of her words
        self.assertEqual(self._done(), [("tripwire_lexicon",
                                         {"source_channel": "member_web"})] * 2)
        appeals = self._appeals(report["report_id"])
        self.assertEqual(len(appeals), 2, "the drain did not open her own")
        self._holds_on_its_own(report, alarm, [first],
                               again={"appeal_id": appeals[1]})
        self.assertEqual(self._opened_on(report["card_id"]), 2,
                         "two queued identical alarms sealed two new acts")

    def test_R1_T2_the_reopen_held_past_the_bound_and_two_identical_alarms_behind_it(self):
        """R-1 (C-2's order with the reopen held past the bound), T-2.
        The seat's reopen holds the card's row, uncommitted, until both of
        her identical alarms have been answered: each is queued, with the
        911 line, while the reopen still holds. The reopen commits; the
        drain opens the first as her own act, which engages the reopened
        card, and folds the second into it: one engagement, one new act.

        Red on the base at the first assertion: both wait for the reopen."""
        from packages.spine.notify.correction import reopen_for_correction
        report, alarm, first = self._first_alarm_on_a_closed_card(
            "closed_not_campus")
        self._burst_live(report["report_id"], alarm)
        seat = self._seat_conn()
        one, two = made._client(), made._client()
        self.addCleanup(one.close)
        self.addCleanup(two.close)
        with seat.transaction():
            reopen_for_correction(seat, tenant_id=db_util.TENANT,
                                  card_id=report["card_id"], actor_ref=SEAT,
                                  reason="Fictional: it was ours after all.")
            runs = [made._run(lambda c=c: self._contest(report["receipt"],
                                                        alarm, c))
                    for c in (one, two)]
            answered = _answered(runs)
        self.assertEqual(answered, [True, True],
                         "her alarm waited for the seat's reopen with no "
                         "bound")
        replies = [made._result(self, t, b) for t, b in runs]
        self.assertEqual([(r["disposition"], r["emergency_redirect"])
                          for r in replies], [("queued", True)] * 2)
        self.assertEqual(self._card(report["card_id"]),
                         ("none", "reopened_for_correction"))
        self._burst_live(report["report_id"], alarm)
        drained = damper.drain_overflow(self._app(), tenant_id=db_util.TENANT,
                                        source_channel="member_web", limit=5)
        self.assertEqual(len(drained), 2, drained)
        own = drained[0]["appeal_id"]
        self.assertEqual(drained[1]["appeal_id"], own,
                         "the second identical alarm did not fold into the "
                         "act that held her card")
        self._holds_on_its_own(report, alarm, [first],
                               again={"appeal_id": own})
        self.assertEqual(self._opened_on(report["card_id"]), 2)

    def test_W8_her_alarm_never_waits_without_a_bound_on_an_answer_in_flight(self):
        """W-8 (C-4's construction held past the bound). Her card is closed;
        the seat's answer to her first alarm holds that appeal's row,
        uncommitted, until her repeat has been answered. Her repeat would
        read her open appeals under a share lock; it is answered while the
        answer still holds, queued with the 911 line. The answer commits;
        the drain opens her repeat as her own contest, routed to a named
        human; the closed card is held by nothing.

        Red on the base at the first assertion: her repeat waits for the
        answer with no bound, holding the campus's locks."""
        from packages.spine import appeal
        report, alarm, first = self._first_alarm_on_a_closed_card(
            "closed_not_campus")
        self._burst_live(report["report_id"], alarm)
        seat = self._seat_conn()
        her = made._client()
        self.addCleanup(her.close)
        with seat.transaction():
            appeal.answer_appeal(seat, tenant_id=db_util.TENANT,
                                 appeal_id=first, by=SEAT, outcome="covered",
                                 reason="The fictional notice was reviewed.")
            thread, box = made._run(
                lambda: self._contest(report["receipt"], alarm, her))
            [answered] = _answered([(thread, box)])
        self.assertTrue(answered, "her alarm waited on a seat's answer with "
                        "no bound")
        again = made._result(self, thread, box)
        self.assertEqual((again["disposition"], again["emergency_redirect"]),
                         ("queued", True))
        self._burst_live(report["report_id"], alarm)
        [drained] = damper.drain_overflow(
            self._app(), tenant_id=db_util.TENANT, source_channel="member_web",
            limit=5)
        self.assertNotEqual(drained["appeal_id"], first)
        self.assertEqual(self._state(drained["appeal_id"]), "routed")
        self.assertEqual(self._hit(drained["appeal_id"]),
                         {"version": TRIPWIRE_VERSION, "hit": True})
        self.assertEqual(self._card(report["card_id"]),
                         ("none", "closed_not_campus"))

    # ── Q: the queue road ────────────────────────────────────────────────
    def test_Q1_Q2_Q4_the_cap_reached_and_the_drain_meets_her_held_row(self):
        """Q-1, Q-2, Q-4, O-4. Past the web door's cap her alarm on a card
        that can hold is queued (as before), and so is another member's
        report behind it. Her card's row is then held by a second session.
        The drain, as the application's role, claims her row first (the
        tripwire's lane) and meets the held row: the drain returns at its
        own bound (round two: `appeal.QUEUED_ROW_WAIT_MS`) with nothing
        landed; her row stays queued, whole, deferred,
        never quarantined. Then a third member's report at the door: its
        own drain passes her deferred row without waiting on it and lands
        the report behind it, and the third report is admitted, all while
        the holder holds. The holder lets go; once the deferral has passed
        (FIXTURE), the drain engages her card by her own act.

        Red on the base at the first assertion: the drain waits on her
        card's row with no bound (the drain call is still running)."""
        report, alarm, first = self._reopened()
        self._burst_live(report["report_id"], alarm)
        # the web door's cap full by construction (#690 round five, HOSTED:
        # it read the window's count and set the cap to it, and a report
        # leaving the 60 s window in between left the cap unfilled)
        with mock.patch.dict(damper.ADMISSION,
                             {"unverified_per_window": 0}):
            q = self._contest(report["receipt"], alarm)
            tag = uuid.uuid4().hex[:12]
            behind = self.client.post("/api/reports", json={
                "reporter_ref": f"behind-{tag}@example.edu",
                "content_text": f"The fictional {tag} door is stuck."})
        self.assertEqual((q["disposition"], behind.json()["disposition"]),
                         ("queued", "queued"))
        third = made._client()
        self.addCleanup(third.close)
        app = self._app()
        with self._row_held(report["card_id"]) as holding:
            thread, box = made._run(lambda: damper.drain_overflow(
                app, tenant_id=db_util.TENANT, source_channel="member_web",
                limit=1))
            [drain_returned] = _answered([(thread, box)])
            still = holding()
            if drain_returned:
                deferred = self._queue()
                quarantined = self._quarantined()
                # the door's opportunistic drain, inside another report
                tf, bf = made._run(lambda: third.post("/api/reports", json={
                    "reporter_ref": f"third-{tag}@example.edu",
                    "content_text": f"The fictional {tag} lift is stuck."}))
                [third_done] = _answered([(tf, bf)])
                after_third = self._queue()
                after_third_done = self._done()
                still = still and holding()
        self.assertEqual((drain_returned, still), (True, True),
                         "the drain waited on her held card's row with no "
                         "bound")
        drained = made._result(self, thread, box)
        filed = made._result(self, tf, bf)
        self.assertEqual(drained, [], "the drain landed her alarm on a card "
                         "whose row was held")
        mine = (report["report_id"], alarm, "tripwire_lexicon", True)
        self.assertEqual(
            deferred,
            [mine, (None, f"The fictional {tag} door is stuck.", "normal",
                    False)],
            "her alarm was not kept, whole and deferred, ahead of the report "
            "behind it")
        self.assertEqual(quarantined, 0, "her alarm was taken for poison")
        self.assertEqual((third_done, filed.status_code,
                          filed.json()["disposition"]),
                         (True, 200, "admitted"), filed.text)
        self.assertEqual(after_third, [mine],
                         "the door's drain did not go on past her deferred "
                         "row to the report behind it")
        # #510: the report behind it landed: its row is marked done and
        # keeps none of that member's words
        self.assertEqual(after_third_done,
                         [("normal", {"source_channel": "member_web"})])
        self.assertEqual(self._quarantined(), 0)
        self._due()
        self._burst_live(report["report_id"], alarm)
        [hers] = damper.drain_overflow(
            app, tenant_id=db_util.TENANT, source_channel="member_web",
            limit=5)
        self._holds_on_its_own(report, alarm, [first],
                               again={"appeal_id": hers["appeal_id"]})

    def test_Q3_the_drain_applies_the_same_rule_to_a_closed_card(self):
        """Q-3. Her card is closed (`none`, a terminal: her alarm still
        locks its row, since a reopen could make it holdable). The row is
        held past the bound: her repeat is queued with the 911 line. The
        holder lets go; the drain folds the repeat into her first alarm and
        holds nothing.

        Red on the base at the first assertion: her repeat waits."""
        report, alarm, first = self._first_alarm_on_a_closed_card(
            "closed_not_campus")
        self._burst_live(report["report_id"], alarm)
        her = made._client()
        self.addCleanup(her.close)
        with self._row_held(report["card_id"], "FOR NO KEY UPDATE"):
            thread, box = made._run(
                lambda: self._contest(report["receipt"], alarm, her))
            [answered] = _answered([(thread, box)])
        self.assertTrue(answered, "her alarm waited with no bound")
        again = made._result(self, thread, box)
        self.assertEqual((again["disposition"], again["emergency_redirect"]),
                         ("queued", True))
        self._burst_live(report["report_id"], alarm)
        [drained] = damper.drain_overflow(
            self._app(), tenant_id=db_util.TENANT, source_channel="member_web",
            limit=5)
        self.assertEqual(drained["appeal_id"], first)
        self.assertEqual(self._appeals(report["report_id"]), [first])
        self.assertEqual(self._card(report["card_id"]),
                         ("none", "closed_not_campus"))

    # ── N: the drain never makes another member pay her bound ────────────
    def test_N1_another_members_report_never_waits_on_her_queued_held_alarms(self):
        """N-1 (the independent check's finding 1; #690 round two, D2).
        Three members' alarms, each on her own card that can hold, each
        card's row held FOR UPDATE by a second session until the reply below
        has been read. At the door, as the application's login, each alarm
        is answered within her own bound (her first attempt keeps
        `appeal.ROW_WAIT_MS`) and queued. Then another member's report,
        whose door carries the opportunistic drain over those three rows,
        with the door's bound lifted far past the test's deadline: a drain
        that waited on a queued row by the door's bound would still be
        waiting when the reply is read. What it waited on is read from the
        database (no backend is blocked by anyone) and from the bound each
        queued row was opened under (a hook on `appeal._bound`). Its reply
        comes while every holder holds; each row was opened under the
        drain's own bound; the worker's tick, run the same way, waits on
        none either; each row is still queued, whole, deferred, never
        quarantined. The holders let go; once the deferral has passed
        (FIXTURE), the intake worker's tick, as the application's login,
        lands each once: her own act, which holds her card. A second tick
        lands nothing.

        Red on round one (54730189) at the first assertion after the
        fixtures: the report's drain waits on the first held row by the
        door's bound, so its reply has not come and a backend is blocked."""
        from packages.spine import appeal
        from packages.spine.api import app as app_module
        from packages.spine.intake import worker as intake_worker
        three = [self._reopened() for _ in range(3)]
        app = self._app()
        filer = made._client()
        self.addCleanup(filer.close)
        tag = uuid.uuid4().hex[:12]
        seen = []
        real_bound = appeal._bound

        def bound(cur, *args):
            # what this row may wait, read back from the database
            before = real_bound(cur, *args)
            cur.execute("SELECT setting::int FROM pg_settings WHERE name = "
                        "'lock_timeout'")
            seen.append(cur.fetchone()[0])
            return before

        def blocked():
            return self._rows(
                "SELECT count(*) FROM pg_stat_activity WHERE pid <> "
                "pg_backend_pid() AND cardinality(pg_blocking_pids(pid)) > 0"
            )[0][0]
        with contextlib.ExitStack() as stack:
            stack.enter_context(mock.patch.object(
                app_module, "_conn", _app_conn(self.app_dsn)))
            stack.enter_context(mock.patch.object(appeal, "_bound", bound))
            holding = [stack.enter_context(self._row_held(r["card_id"]))
                       for r, _, _ in three]
            # one after another, each against the deadline: a door with no
            # bound would wait here for the holder, never return
            door, replies = [], []
            for report, alarm, _ in three:
                self._burst_live(report["report_id"], alarm)
                ran = made._run(lambda r=report, a=alarm: self._contest(
                    r["receipt"], a))
                door += _answered([ran])
                replies.append(ran)
                if not door[-1]:
                    break
            at_the_door = list(seen)
            seen.clear()
            answered = waits = ticked = tick_waits = None
            if door == [True] * 3:
                with mock.patch.object(appeal, "ROW_WAIT_MS",
                                       3 * BOUND * 1000):
                    run = made._run(lambda: filer.post("/api/reports", json={
                        "reporter_ref": f"filer-{tag}@example.edu",
                        "content_text":
                            f"The fictional {tag} door is stuck."}))
                    [answered] = _answered([run])
                    waits = blocked()
                    still = [h() for h in holding]
                    at_the_report = list(seen)
                    seen.clear()
                    if answered and not waits:
                        # the worker's tick, the same way (deferral passed)
                        self._due()
                        tick = made._run(lambda: intake_worker.drain_tick(
                            app, tenant_id=db_util.TENANT))
                        [ticked] = _answered([tick])
                        tick_waits = blocked()
                        at_the_tick = list(seen)
            waiting = self._queue()
            quarantined = self._quarantined()
        self.assertEqual(door, [True] * 3,
                         "her alarm waited at the door with no bound")
        replies = [made._result(self, t, b) for t, b in replies]
        self.assertEqual([(r["disposition"], r["emergency_redirect"])
                          for r in replies], [("queued", True)] * 3,
                         "fixture: her alarms were not queued at the bound")
        # each alarm's open, then its queue write (round four, D3: bounded
        # too), both under her own bound
        self.assertEqual(at_the_door, [appeal.ROW_WAIT_MS] * 6,
                         "her own first attempt at the door lost its bound")
        self.assertEqual(
            (answered, waits, still), (True, 0, [True] * 3),
            "another member's report waited on her queued alarms' held rows "
            "(the door's drain paid the bound for each)")
        filed = made._result(self, *run)
        self.assertEqual((filed.status_code, filed.json()["disposition"]),
                         (200, "admitted"), filed.text)
        self.assertEqual(at_the_report, [appeal.QUEUED_ROW_WAIT_MS] * 3,
                         "the door's drain opened a queued alarm under more "
                         "than the drain's own bound")
        self.assertEqual((ticked, tick_waits), (True, 0),
                         "the worker's tick waited on a queued alarm's held "
                         "row")
        self.assertEqual(made._result(self, *tick)["drained"], 0)
        self.assertEqual(at_the_tick, [appeal.QUEUED_ROW_WAIT_MS] * 3)
        self.assertEqual(
            waiting, [(r["report_id"], alarm, "tripwire_lexicon", True)
                      for r, alarm, _ in three],
            "her alarms were not kept, whole and deferred")
        self.assertEqual(quarantined, 0, "her alarm was taken for poison")
        for report, _, first in three:
            self.assertEqual(self._appeals(report["report_id"]), [first])
            self.assertEqual(self._card(report["card_id"]),
                             ("none", "reopened_for_correction"))

        # the holders let go: each lands once, as the application's login
        self._due()
        for report, alarm, _ in three:
            self._burst_live(report["report_id"], alarm)
        tick = intake_worker.drain_tick(app, tenant_id=db_util.TENANT)
        self.assertEqual(tick["drained"], 3, tick)
        for report, alarm, first in three:
            appeals = self._appeals(report["report_id"])
            self.assertEqual(len(appeals), 2, "her queued alarm landed "
                             "other than once")
            self._holds_on_its_own(report, alarm, [first],
                                   again={"appeal_id": appeals[1]})
            self.assertEqual(self._opened_on(report["card_id"]), 2)
        again = intake_worker.drain_tick(app, tenant_id=db_util.TENANT)
        self.assertEqual(again["drained"], 0, again)
        self.assertEqual(self._queue(), [])
        self.assertEqual(self._done(), [("tripwire_lexicon",
                                         {"source_channel": "member_web"})] * 3)

    # ── K: her appeal's clock (#634) meets the bound ─────────────────────
    def test_K1_a_bounded_out_alarm_leaves_no_clock_and_lands_clocked_from_her_door(self):
        """K-1 (#690 round three, after main's #634: her appeal's clock
        starts inside `open_appeal`, `escalation.start_appeal_clock`, under
        the bound). The clock's insert takes one lock of its own, its
        table's ROW EXCLUSIVE; a second session holds `spine.appeal_clocks`
        IN SHARE MODE (what a plain CREATE INDEX on it takes) until said
        otherwise. Her first alarm on her own card, at the door as the
        application's login, gets as far as her appeal's insert and the
        card's engage, then meets the held table at her clock's insert: she
        is answered within the bound, queued, with the 911 line, and nothing
        of it is left half-written (no appeal, no clock, no staged act, her
        card not engaged; the queue row whole). The intake worker's tick,
        as the application's login, meets the same table at the drain's
        own bound and turns the row back: still nothing written, the row
        deferred, never quarantined. FIXTURE: she asked ten minutes ago
        (the queue row's own received time and `enqueued_at` moved back: a
        row write, never a sleep). The holder lets go; the tick lands her
        alarm once: her appeal, her act, her card engaged, and her clock
        started at the time the door received her (`provenance.time`, the
        earlier of it and the database's clock), not at the drain.

        No cure of its own: main's clock merged inside the bound, which is
        what this holds. Red if the clock's start moves outside the bound
        (her reply waits on the table) or if the drain loses her received
        time (her clock starts at the drain, ten minutes late)."""
        from packages.spine.api import app as app_module
        from packages.spine.intake import worker as intake_worker
        report, tag = self._report()
        alarm = made._alarm(tag)
        card = report["card_id"]
        app = self._app()
        her = made._client()
        self.addCleanup(her.close)

        def written():
            return self._rows(
                "SELECT (SELECT count(*) FROM spine.appeals WHERE tenant_id "
                "= %s AND concerns->>'report_id' = %s), (SELECT count(*) "
                "FROM spine.appeal_clocks k JOIN spine.appeals a USING "
                "(tenant_id, appeal_id) WHERE k.tenant_id = %s AND "
                "a.concerns->>'report_id' = %s), (SELECT count(*) FROM "
                "spine.event_staging WHERE tenant_id = %s AND card_id = %s "
                "AND literal = 'appeal.opened')", db_util.TENANT,
                report["report_id"], db_util.TENANT, report["report_id"],
                db_util.TENANT, card)[0]
        holder = self._seat_conn()
        with holder.transaction():
            holder.execute("LOCK TABLE spine.appeal_clocks IN SHARE MODE")
            with mock.patch.object(app_module, "_conn",
                                   _app_conn(self.app_dsn)):
                run = made._run(lambda: self._contest(report["receipt"],
                                                      alarm, her))
                [answered] = _answered([run])
            at_the_door = written()
            card_then = self._card(card)
            kept = self._queue()
            ticked = None
            if answered:
                self._due()
                tick = made._run(lambda: intake_worker.drain_tick(
                    app, tenant_id=db_util.TENANT))
                [ticked] = _answered([tick])
                at_the_drain = written()
                deferred = self._queue()
        self.assertTrue(answered, "her alarm waited on her clock's table "
                        "with no bound")
        queued = made._result(self, *run)
        self.assertEqual((queued["disposition"], queued["emergency_redirect"],
                          queued.get("appeal_id")), ("queued", True, None))
        self.assertEqual((at_the_door, card_then[0]), ((0, 0, 0), "none"),
                         "a bounded-out alarm left an appeal, a clock, an "
                         "act or an engaged card behind")
        self.assertEqual(kept, [(report["report_id"], alarm,
                                 "tripwire_lexicon", False)])
        self.assertTrue(ticked, "the drain waited on her clock's table")
        self.assertEqual(made._result(self, *tick)["drained"], 0)
        self.assertEqual(at_the_drain, (0, 0, 0))
        self.assertEqual(deferred, [(report["report_id"], alarm,
                                     "tripwire_lexicon", True)])
        self.assertEqual(self._quarantined(), 0)

        # FIXTURE: she asked ten minutes ago
        [(asked,)] = self._rows(
            "UPDATE spine.intake_overflow SET enqueued_at = enqueued_at - "
            "interval '10 minutes', payload = jsonb_set(payload, "
            "'{provenance,time}', to_jsonb(to_char(((payload->'provenance'"
            "->>'time')::timestamptz - interval '10 minutes') AT TIME ZONE "
            "'UTC', 'YYYY-MM-DD\"T\"HH24:MI:SS.US\"+00:00\"'))) WHERE "
            "tenant_id = %s AND " + damper.ACTIVE + " RETURNING "
            "(payload->'provenance'->>'time')::timestamptz",
            db_util.TENANT)
        self._due()
        tick = intake_worker.drain_tick(app, tenant_id=db_util.TENANT)
        self.assertEqual(tick["drained"], 1, tick)
        self.assertEqual(written(), (1, 1, 1))
        self.assertEqual(self._card(card)[0], "engaged")
        [(started, created)] = self._rows(
            "SELECT k.started_at, a.created_at FROM "
            "spine.appeal_clocks k JOIN spine.appeals a USING (tenant_id, "
            "appeal_id) WHERE k.tenant_id = %s AND "
            "a.concerns->>'report_id' = %s", db_util.TENANT,
            report["report_id"])
        self.assertEqual(started, asked,
                         "her clock did not start when the door received "
                         "her")
        self.assertGreaterEqual(created - started,
                                datetime.timedelta(minutes=9),
                                "fixture: the drain was not later than her "
                                "asking")
        self.assertEqual(intake_worker.drain_tick(
            app, tenant_id=db_util.TENANT)["drained"], 0)

    # ── P: her receipt page's seal (round four, D1) ──────────────────────
    def _seals(self, card):
        return self._rows(
            "SELECT literal, count(*) FROM spine.event_staging WHERE "
            "tenant_id = %s AND card_id = %s AND literal IN "
            "('redirect.deflection_sealed', 'redirect.contact_attempted') "
            "GROUP BY literal ORDER BY literal", db_util.TENANT, card)

    def _deferred_seals(self):
        return self._rows(
            "SELECT payload FROM spine.intake_overflow WHERE tenant_id = %s "
            "AND " + damper.ACTIVE + " AND payload ? 'seal' ORDER BY "
            "enqueued_at", db_util.TENANT)

    def test_P1_her_page_is_answered_and_her_seal_lands_once_after_the_holder(self):
        """P-1 (the attack on #808's first finding; #690 round four, D1).
        Her card is held by her first alarm, sent at the report door (no
        render sealed). A named human's contact attempt runs inside a
        transaction held open (the route's own function: her card's row
        FOR UPDATE). She sends the same alarm again from her receipt page,
        as the application's login: her 911 page comes back while the seat
        still holds the row, and nothing of the seal was written then; the
        seal she is owed waits in the queue with the moment she was shown
        the page and none of her words. The seat commits; the intake
        worker's tick, as the application's login, writes the seal once (the
        card already `contact_attempted` by the seat, so no second advance);
        a second tick writes nothing.

        Red on the head the attack judged (`8b164669`): her page waits for
        the seat's transaction at the seal's `FOR UPDATE OF c`."""
        from packages.spine.api import app as app_module
        from packages.spine.api import receipt_door
        from packages.spine.intake import worker as intake_worker
        from packages.spine.triage import release
        report, alarm, first = self._held()
        card = report["card_id"]
        self._age(card)
        self._burst_live(report["report_id"], alarm)
        self.assertEqual(self._seals(card), [], "fixture: already sealed")
        seat = self._seat_conn()
        page = made._client()
        self.addCleanup(page.close)
        with mock.patch.object(app_module, "_conn", _app_conn(self.app_dsn)):
            with seat.transaction():
                release.record_contact_attempt(
                    seat, tenant_id=db_util.TENANT, card_id=card,
                    actor_ref=SEAT, reason="Fictional: the seat called.")
                run = made._run(lambda: page.post(
                    f"/r/{report['receipt']}",
                    content=urlencode({"why": alarm}),
                    headers={"content-type":
                             "application/x-www-form-urlencoded"}))
                [answered] = _answered([run])
                held_then = self._seals(card)
                kept = self._deferred_seals()
        self.assertTrue(answered, "her 911 page waited for the seat's "
                        "transaction on her card")
        shown = made._result(self, *run)
        self.assertEqual(shown.status_code, 200, shown.text)
        self.assertIn(html.escape(receipt_door.DEFLECTION_HEADING), shown.text)
        self.assertEqual(self._appeals(report["report_id"]), [first])
        self.assertEqual(held_then, [], "a seal was written past the bound")
        [(deferred,)] = kept
        self.assertEqual(set(deferred), {"source_channel", "seal",
                                         "provenance"})
        self.assertEqual(deferred["seal"], {"report_id": report["report_id"]})
        self.assertTrue(deferred["provenance"]["time"])

        app = self._app()
        tick = intake_worker.drain_tick(app, tenant_id=db_util.TENANT)
        self.assertEqual(tick["drained"], 1, tick)
        self.assertEqual(self._seals(card), [
            ("redirect.contact_attempted", 1),
            ("redirect.deflection_sealed", 1)],
            "her seal did not land once (the seat's own attempt is the one "
            "contact_attempted)")
        self.assertEqual(self._deferred_seals(), [])
        self.assertEqual(intake_worker.drain_tick(
            app, tenant_id=db_util.TENANT)["drained"], 0)
        self.assertIn(("redirect.deflection_sealed", 1), self._seals(card))

    def test_P2_the_render_route_never_waits_and_its_deferred_seal_is_one(self):
        """P-2 (#690 round four, D1, the class: the render route is her
        door too). Her emergency report holds her card (born `engaged`,
        nothing sealed). A second session holds the card's row FOR UPDATE
        (the sweep's mode). Her page's render confirmation, as the
        application's login, is answered while the holder holds: `sealed:
        false` (true: nothing is sealed yet) and the seal deferred. Her
        page confirms again (still held): a second deferral, nothing
        written. The holder lets go; the tick writes ONE seal and ONE
        advance (`engaged` -> `contact_attempted`): the second deferred row
        finds it sealed. A later confirmation answers `already_sealed`
        without taking the row's lock."""
        from packages.spine.api import app as app_module
        from packages.spine.intake import worker as intake_worker
        tag = uuid.uuid4().hex[:12]
        filed = self.client.post("/api/reports", json={
            "reporter_ref": f"her-{tag}@example.edu",
            "content_text": made._alarm(tag)})
        self.assertEqual(filed.status_code, 200, filed.text)
        her = filed.json()
        card = her["card_id"]
        self.assertEqual(self._card(card)[0], "engaged")
        callers = [made._client() for _ in range(3)]
        for c in callers:
            self.addCleanup(c.close)

        def confirm(c):
            return lambda: c.post(
                f"/api/reports/{her['report_id']}/deflection-rendered",
                json={"render_token": her["render_token"]})
        with mock.patch.object(app_module, "_conn", _app_conn(self.app_dsn)):
            with self._row_held(card) as holding:
                runs, answered = [], []
                for c in callers[:2]:
                    runs.append(made._run(confirm(c)))
                    answered += _answered(runs[-1:])
                    if not answered[-1]:
                        break
                still = holding()
                held_then = self._seals(card)
            self.assertEqual((answered, still), ([True, True], True),
                             "her render confirmation waited for the holder")
            replies = [made._result(self, t, b) for t, b in runs]
            self.assertEqual([(r.status_code, r.json()) for r in replies],
                             [(200, {"sealed": False,
                                     "already_sealed": False})] * 2)
            self.assertEqual(held_then, [])
            self.assertEqual(len(self._deferred_seals()), 2)
            tick = intake_worker.drain_tick(self._app(),
                                            tenant_id=db_util.TENANT)
            self.assertEqual(tick["drained"], 2, tick)
            self.assertEqual(self._seals(card), [
                ("redirect.contact_attempted", 1),
                ("redirect.deflection_sealed", 1)])
            self.assertEqual(self._card(card)[0], "contact_attempted")
            with self._row_held(card) as holding:
                again = made._run(confirm(callers[2]))
                [done] = _answered([again])
                still = holding()
        self.assertEqual((done, still), (True, True))
        later = made._result(self, *again)
        self.assertEqual((later.status_code, later.json()),
                         (200, {"sealed": True, "already_sealed": True}))

    def test_P3_a_deferred_seal_is_never_written_for_a_hold_that_ended(self):
        """P-3 (#690 round four, D1: never a false seal). As P-1, with a
        plain holder of the row; the holder lets go and a named human then
        releases the hold (attempt, then confirmation). The drain finds no
        live deflection on her card and writes no seal: the queue row is
        finished, nothing sealed, nothing dead-lettered (the rule refused
        it; the drain's log line says so, by class)."""
        from packages.spine.api import app as app_module
        from packages.spine.intake import worker as intake_worker
        report, alarm, first = self._held()
        card = report["card_id"]
        self._burst_live(report["report_id"], alarm)
        page = made._client()
        self.addCleanup(page.close)
        with mock.patch.object(app_module, "_conn", _app_conn(self.app_dsn)):
            with self._row_held(card):
                run = made._run(lambda: page.post(
                    f"/r/{report['receipt']}",
                    content=urlencode({"why": alarm}),
                    headers={"content-type":
                             "application/x-www-form-urlencoded"}))
                [answered] = _answered([run])
        self.assertTrue(answered)
        self.assertEqual(made._result(self, *run).status_code, 200)
        self.assertEqual(len(self._deferred_seals()), 1)
        self._release(card)
        self.assertNotIn(self._card(card)[0], ("engaged",
                                               "contact_attempted"))
        tick = intake_worker.drain_tick(self._app(), tenant_id=db_util.TENANT)
        self.assertEqual(tick["drained"], 1, tick)
        self.assertNotIn(("redirect.deflection_sealed", 1), self._seals(card),
                         "a seal was written for a hold that had ended")
        self.assertEqual(self._deferred_seals(), [])
        self.assertEqual(self._quarantined(), 0)

    # ── H: a waiting alarm counts as a hold (round four, D2) ─────────────
    def _not_campus(self, card):
        return self._seat(f"/api/console/cards/{card}/not-campus",
                          {"reason": "Fictional: not this campus."})

    def _refused_as_waiting(self, reply):
        from packages.spine.route.apply import WAITING_ALARM_REFUSAL
        return (reply.status_code, WAITING_ALARM_REFUSAL in reply.text)

    def _queued_at_the_bound(self, report, words):
        """Her alarm, as the application's login, while a seat's mode holds
        her card's row past the bound: answered, queued, with 911."""
        from packages.spine.api import app as app_module
        her = made._client()
        self.addCleanup(her.close)
        with mock.patch.object(app_module, "_conn", _app_conn(self.app_dsn)):
            with self._row_held(report["card_id"], "FOR NO KEY UPDATE"):
                run = made._run(lambda: self._contest(report["receipt"],
                                                      words, her))
                [answered] = _answered([run])
        self.assertTrue(answered, "fixture: she waited for the holder")
        sent = made._result(self, *run)
        self.assertEqual((sent["disposition"], sent["emergency_redirect"]),
                         ("queued", True), "fixture: not queued")

    def test_H1_a_close_after_her_queued_alarm_is_refused_until_it_lands(self):
        """H-1 (the attack on #808's second finding; #690 round four, D2).
        Her report's card can hold (`none`). Her first alarm meets its row
        held past the bound and is queued. The holder lets go; a seat's
        not-campus close, by the console's route, comes after her alarm and
        before any drain: refused, naming the alarm that waits, nothing
        written. The intake worker's tick, as the application's login,
        lands her alarm: her card engaged. The same close again: refused by
        the live hold itself. The database's deadlock count is unchanged.

        Red on the head the attack judged (`8b164669`): the close is
        admitted (200) and her alarm lands on a closed card that nothing
        holds."""
        from packages.spine.intake import worker as intake_worker
        d0 = _deadlocks(self.conn)
        report, tag = self._report()
        card = report["card_id"]
        self._queued_at_the_bound(report, made._alarm(tag))
        first = self._not_campus(card)
        self.assertEqual(self._refused_as_waiting(first), (409, True),
                         first.text)
        self.assertEqual(self._card(card)[0], "none")
        self._due()
        tick = intake_worker.drain_tick(self._app(), tenant_id=db_util.TENANT)
        self.assertEqual(tick["drained"], 1, tick)
        self.assertEqual(self._card(card)[0], "engaged")
        again = self._not_campus(card)
        self.assertEqual((again.status_code, self._card(card)[0]),
                         (409, "engaged"), again.text)
        self.assertNotIn("waiting to be opened", again.text)
        self.assertEqual(_deadlocks(self.conn), d0)

    def test_H2_the_flood_and_the_queue_rows_that_hold_nothing(self):
        """H-2 (#690 round four, D2: the population, each case witnessed).
        (a) An alarm queued past the web door's cap in a flood (main's own
        road, no holder): the close is refused while it waits, and the
        drain then holds the card. (b) Her calm contest queued at the bound
        (not an alarm): the close on its card is admitted. (c) An
        un-anchored alarm queued past the cap, whose card does not exist
        yet: a close on another member's card is admitted. (d) Her alarm
        queued on a card that cannot hold (closed): a named human's reopen
        is admitted; the alarm blocks nothing a live hold would not.
        (e) A queued alarm row that is poison: the close is refused while
        it waits; the drain dead-letters it (into the quarantine, which the
        paging lane pages: loud), and the block ends with it."""
        from packages.spine.intake import worker as intake_worker
        app = self._app()
        # (a) the flood
        flooded, tag = self._report()
        # the web door's cap full by construction (#690 round five, HOSTED:
        # it read the window's count and set the cap to it, and a report
        # leaving the 60 s window in between left the cap unfilled)
        with mock.patch.dict(damper.ADMISSION,
                             {"unverified_per_window": 0}):
            q = self._contest(flooded["receipt"], made._alarm(tag))
        self.assertEqual(q["disposition"], "queued")
        self.assertEqual(self._refused_as_waiting(
            self._not_campus(flooded["card_id"])), (409, True))
        self.assertEqual(intake_worker.drain_tick(
            app, tenant_id=db_util.TENANT)["drained"], 1)
        self.assertEqual(self._card(flooded["card_id"])[0], "engaged")
        # (b) a calm contest waits: it holds nothing
        calm_report, calm_tag = self._report()
        with self._row_held(calm_report["card_id"]):
            from packages.spine.api import app as app_module
            with mock.patch.object(app_module, "_conn",
                                   _app_conn(self.app_dsn)):
                run = made._run(lambda: self._contest(
                    calm_report["receipt"], made._calm(calm_tag)))
                [answered] = _answered([run])
        self.assertTrue(answered)
        self.assertEqual(made._result(self, *run)["disposition"], "queued")
        closed = self._not_campus(calm_report["card_id"])
        self.assertEqual(closed.status_code, 200, closed.text)
        # (c) an un-anchored alarm waits; its card is born at the drain
        other, other_tag = self._report()
        # the web door's cap full by construction (#690 round five, HOSTED:
        # it read the window's count and set the cap to it, and a report
        # leaving the 60 s window in between left the cap unfilled)
        with mock.patch.dict(damper.ADMISSION,
                             {"unverified_per_window": 0}):
            bare = self.client.post("/api/reports", json={
                "reporter_ref": f"bare-{other_tag}@example.edu",
                "content_text": made._alarm(other_tag),
                "appeal": {"where": "the fictional quad"}})
        self.assertEqual(bare.json()["disposition"], "queued", bare.text)
        closed = self._not_campus(other["card_id"])
        self.assertEqual(closed.status_code, 200, closed.text)
        # (d) a card that cannot hold: her alarm waits, the reopen passes
        report, alarm, first = self._first_alarm_on_a_closed_card(
            "closed_not_campus")
        self._burst_live(report["report_id"], alarm)
        self._queued_at_the_bound(report, alarm)
        self.assertEqual(self._reopen(report["card_id"]).status_code, 200)
        # (e) a poisoned alarm row: refused while it waits, then the block
        # ends with its dead letter
        poisoned, ptag = self._report()
        self._rows(
            "INSERT INTO spine.intake_overflow (tenant_id, payload, "
            "priority) VALUES (%s, %s, 'tripwire_lexicon') RETURNING 1",
            db_util.TENANT, json.dumps({
                "source_channel": "member_web", "reporter_ref": None,
                "verification_tier": "unverified", "content_text": 12345,
                "provenance": {}, "occurred_at": None,
                "appeal": {"where": None, "when": None,
                           "report_id": poisoned["report_id"]}}))
        self.assertEqual(self._refused_as_waiting(
            self._not_campus(poisoned["card_id"])), (409, True))
        q0 = self._quarantined()
        intake_worker.drain_tick(app, tenant_id=db_util.TENANT)
        self.assertEqual(self._quarantined(), q0 + 1,
                         "the poisoned row was not dead-lettered")
        closed = self._not_campus(poisoned["card_id"])
        self.assertEqual(closed.status_code, 200, closed.text)

    def test_H3_a_close_meets_a_door_that_has_bounded_out_and_not_committed(self):
        """H-3 (#690 round four, D2; round five, F1: the act never waits on
        her door's lock). Her door has bounded out and written her queue
        row, and is paused before it commits (an injected wait after
        `appeal._queue`), holding the web door's channel lock. A seat's
        close, by the route, takes her card's row and asks for that lock
        under its own bound (`route.apply.ALARM_READ_WAIT_MS`): it cannot
        have it, so it is refused while her door still holds the lock (409,
        an alarm may be arriving; nothing written). Her door commits; the
        same close is refused again, now naming her waiting alarm. No
        deadlock.

        Round four's form of this test let the close WAIT on the channel
        lock with no bound; that wait, holding the card's row, was the
        attack's round-two cycle (R2-1)."""
        from packages.spine import appeal
        from packages.spine.api import app as app_module
        from packages.spine.route.apply import ALARM_MAY_BE_ARRIVING
        d0 = _deadlocks(self.conn)
        report, tag = self._report()
        card = report["card_id"]
        entered, go = threading.Event(), threading.Event()
        real = appeal._queue

        def queue_then_pause(*args, **kwargs):
            out = real(*args, **kwargs)
            entered.set()
            if not go.wait(BOUND):
                raise AssertionError("fixture: never released")
            return out
        her = made._client()
        self.addCleanup(her.close)
        with mock.patch.object(app_module, "_conn", _app_conn(self.app_dsn)), \
                mock.patch.object(appeal, "_queue", queue_then_pause):
            with self._row_held(card, "FOR NO KEY UPDATE"):
                th, bh = made._run(lambda: self._contest(
                    report["receipt"], made._alarm(tag), her))
                self.assertTrue(entered.wait(BOUND), "fixture: no queue")
            tc, bc = made._run(lambda: self._not_campus(card))
            [decided] = _answered([(tc, bc)])
            door_still_paused = not go.is_set() and th.is_alive()
            go.set()
            closed = made._result(self, tc, bc)
            sent = made._result(self, th, bh)
        self.assertEqual((decided, door_still_paused), (True, True),
                         "the close waited for her door's lock while it "
                         "held her card's row")
        self.assertEqual((closed.status_code,
                          ALARM_MAY_BE_ARRIVING in closed.text), (409, True),
                         closed.text)
        self.assertEqual(sent["disposition"], "queued")
        again = self._not_campus(card)
        self.assertEqual(self._refused_as_waiting(again), (409, True),
                         again.text)
        self.assertEqual(self._card(card)[0], "none")
        self.assertEqual(_deadlocks(self.conn), d0)

    # ── V: her statement a deadlock's victim (round five, F3) ────────────
    def test_V1_her_alarm_killed_to_break_a_cycle_is_answered_and_kept(self):
        """V-1 (#690 round five, decision F3). No product path builds a
        cycle with her door any more (the lock table's rule), so one is
        built by a FIXTURE session that no product path resembles: it holds
        her campus's appeal lock, and its own deadlock check is set to a
        minute (the owner's session may), so the database's check runs only
        in hers. Her first alarm on a card that can hold, at the report door
        as the application's login: she takes the web door's channel lock
        and is held there (an injected wait in her own transaction) until
        the fixture is SEEN waiting on that lock (`pg_stat_activity`). Then
        she asks for the appeal lock: the cycle is complete before her wait
        begins, so her check (at the database's 1 s) finds it, by
        construction, however slow the runner. The database kills her
        statement; the deadlock count rises by one (read until the
        database's statistics show it: they are flushed after the fact).
        She is answered as if the bound had fired: 200, queued, with the 911
        flag; her alarm kept once in the queue, whole; nothing else written;
        and the fixture then gets its lock.

        Red without F3's handler: the deadlock's error leaves the door as a
        server error, nothing kept."""
        from packages.spine import appeal
        from packages.spine.api import app as app_module
        report, tag = self._report()
        alarm = made._alarm(tag)
        her = made._client()
        self.addCleanup(her.close)
        fixture = psycopg.connect(db_util.DSN)
        self.addCleanup(fixture.close)
        fixture.execute("SET deadlock_timeout = '60s'")
        fixture.execute("SELECT pg_advisory_xact_lock(hashtext(%s))",
                        (f"{db_util.TENANT}:appeal",))
        fpid = fixture.info.backend_pid
        d0 = _deadlocks(self.conn)
        holding_the_channel, go = threading.Event(), threading.Event()
        real_counts = appeal.damper.window_counts

        def counts_then_wait(*args, **kwargs):
            # her first statement after the channel lock: she holds it now
            holding_the_channel.set()
            if not go.wait(BOUND):
                raise AssertionError("fixture: never released")
            return real_counts(*args, **kwargs)

        def seen_waiting(pid):
            deadline = time.monotonic() + BOUND
            while time.monotonic() < deadline:
                if self._rows("SELECT count(*) FROM pg_stat_activity WHERE "
                              "pid = %s AND wait_event = 'advisory'",
                              pid)[0][0]:
                    return True
                time.sleep(0.01)
            return False
        with mock.patch.object(app_module, "_conn", _app_conn(self.app_dsn)), \
                mock.patch.object(appeal.damper, "window_counts",
                                  counts_then_wait):
            run = made._run(lambda: her.post("/api/reports", json={
                "content_text": alarm,
                "appeal": {"receipt": report["receipt"]}}))
            self.assertTrue(holding_the_channel.wait(BOUND),
                            "fixture: she never took the channel lock")
            closing = made._run(lambda: fixture.execute(
                "SELECT pg_advisory_xact_lock(hashtext(%s))",
                (f"{db_util.TENANT}:member_web",)))
            self.assertTrue(seen_waiting(fpid),
                            "fixture: the fixture never waited on the "
                            "channel lock")
            go.set()
            [answered] = _answered([run])
            [fixture_got_it] = _answered([closing])
        fixture.rollback()
        self.assertEqual((answered, fixture_got_it), (True, True))
        reply = made._result(self, *run)
        deadline = time.monotonic() + BOUND
        while (_deadlocks(self.conn) - d0 < 1
               and time.monotonic() < deadline):
            time.sleep(0.05)
        self.assertEqual(_deadlocks(self.conn) - d0, 1,
                         "fixture: the cycle was not broken by the database")
        self.assertEqual((reply.status_code, reply.json().get("disposition"),
                          reply.json().get("emergency_redirect")),
                         (200, "queued", True),
                         f"her alarm, killed to break a cycle, was answered "
                         f"{reply.status_code}: {reply.text[:120]}")
        self.assertEqual(self._queue(), [(report["report_id"], alarm,
                                          "tripwire_lexicon", False)])
        self.assertEqual(self._appeals(report["report_id"]), [])
        self.assertEqual(self._card(report["card_id"])[0], "none")

    # ── S: her campus's own row held (round four, D3) ────────────────────
    def _campus_held_until(self, release_on_wait=False):
        """A second session holds her campus's own row FOR UPDATE (the lock
        the governed handoff's ratify and revoke take). Returns the holder's
        connection, already inside its transaction; with `release_on_wait`,
        a thread that ends that transaction the moment another session is
        seen waiting on it (`pg_blocking_pids`), never by a clock."""
        holder = psycopg.connect(db_util.DSN)
        self.addCleanup(holder.close)
        holder.execute("SELECT set_config('app.tenant_id', %s, false)",
                       (db_util.TENANT,))
        holder.execute("SELECT 1 FROM spine.tenants WHERE tenant_id = %s "
                       "FOR UPDATE", (db_util.TENANT,))
        if not release_on_wait:
            return holder, None
        pid = holder.info.backend_pid
        seen = threading.Event()

        def watch():
            deadline = time.monotonic() + BOUND
            while time.monotonic() < deadline:
                if self._rows("SELECT count(*) FROM pg_stat_activity WHERE "
                              "%s = ANY (pg_blocking_pids(pid))", pid)[0][0]:
                    seen.set()
                    holder.commit()
                    return
                time.sleep(0.01)
        watcher = threading.Thread(target=watch, daemon=True)
        watcher.start()
        return holder, (watcher, seen)

    def _her_new_alarm_written(self, report, words):
        return self._rows(
            "SELECT (SELECT count(*) FROM spine.appeals WHERE tenant_id = %s "
            "AND concerns->>'report_id' = %s AND concerns->>'description' = "
            "%s), (SELECT count(*) FROM spine.intake_overflow WHERE "
            "tenant_id = %s AND payload->>'content_text' = %s)",
            db_util.TENANT, report["report_id"], words, db_util.TENANT,
            words)[0]

    def test_S1_her_alarm_is_answered_within_the_total_while_her_campus_row_is_held(self):
        """S-1 (the attack on #808's OPEN finding; #690 round four, D3). Her
        card is held by her first alarm. A second session holds her
        campus's own row FOR UPDATE until both her replies below have come:
        every write of her new alarm (her appeal, or her queue row) shares
        that row through its foreign key, so neither can be written. As the
        application's login, at the report door and from her receipt page,
        she is answered while the holder still holds, each within the door's
        total (`appeal.SAVE_WITHIN_MS`), with the door's own answer for a
        contest it could not save: the report door's failure status with
        the 911 flag; her page's outage page, its standing 911 line first.
        Nothing of either was written.

        Red without the queue write's bound: her reply waits for the holder
        (inside the campus's web-door lock), and the holder never lets go
        before the deadline."""
        from packages.spine.api import app as app_module
        from packages.spine.api import receipt_door
        from packages.spine import ride_back
        report, alarm, first = self._held()
        words = "There is a fire in the fictional campus hall."
        her, page = made._client(), made._client()
        self.addCleanup(her.close)
        self.addCleanup(page.close)
        holder, _ = self._campus_held_until()
        with mock.patch.object(app_module, "_conn", _app_conn(self.app_dsn)):
            runs = []
            answered = []
            for act in (
                    lambda: her.post("/api/reports", json={
                        "content_text": words,
                        "appeal": {"receipt": report["receipt"]}}),
                    lambda: page.post(
                        f"/r/{report['receipt']}",
                        content=urlencode({"why": words}),
                        headers={"content-type":
                                 "application/x-www-form-urlencoded"})):
                runs.append(made._run(act))
                answered += _answered(runs[-1:])
                if not answered[-1]:
                    break
            still = not holder.closed and self._rows(
                "SELECT count(*) FROM pg_stat_activity WHERE pid = %s AND "
                "state = 'idle in transaction'", holder.info.backend_pid
            )[0][0] == 1
            holder.rollback()
        self.assertEqual((answered, still), ([True, True], True),
                         "her alarm waited for the holder of her campus's "
                         "row past the door's total")
        reply, shown = [made._result(self, t, b) for t, b in runs]
        self.assertEqual((reply.status_code,
                          reply.json()["emergency_redirect"]), (503, True),
                         reply.text)
        self.assertEqual(shown.status_code, 503, shown.text)
        self.assertIn(html.escape(ride_back.SAFETY), shown.text)
        self.assertIn(html.escape(receipt_door.UNAVAILABLE), shown.text)
        self.assertEqual(self._her_new_alarm_written(report, words), (0, 0),
                         "a contest she was told was not saved was written")
        self.assertEqual(self._appeals(report["report_id"]), [first])

    def test_S2_a_holder_of_her_campus_row_that_lets_go_inside_the_total(self):
        """S-2 (#690 round four, D3). The same holder, which ends its
        transaction the moment it sees another session waiting on it (read
        from `pg_blocking_pids`, never a clock). Her new alarm, at the
        report door as the application's login, waits for it at most one
        bound, and is then saved once: opened, or queued; never both,
        never neither."""
        from packages.spine.api import app as app_module
        from packages.spine import appeal
        report, alarm, first = self._held()
        words = "There is a fire in the fictional campus annex."
        her = made._client()
        self.addCleanup(her.close)
        # (#690 round five, HOSTED) the total is S-1's subject, not this
        # test's: lifted here, so her tries go on until the holder, which
        # lets go when it SEES her wait, has let go, however slow the runner
        self.enterContext(mock.patch.object(appeal, "SAVE_WITHIN_MS",
                                            BOUND * 1000))
        holder, (watcher, seen) = self._campus_held_until(release_on_wait=True)
        with mock.patch.object(app_module, "_conn", _app_conn(self.app_dsn)):
            run = made._run(lambda: her.post("/api/reports", json={
                "content_text": words,
                "appeal": {"receipt": report["receipt"]}}))
            [answered] = _answered([run])
        watcher.join(BOUND)
        self.assertTrue(seen.is_set(), "fixture: she never waited on the "
                        "holder")
        self.assertTrue(answered)
        reply = made._result(self, *run)
        self.assertEqual(reply.status_code, 200, reply.text)
        self.assertIn(reply.json()["disposition"], ("appealed", "queued"))
        self.assertEqual(sorted(self._her_new_alarm_written(report, words)),
                         [0, 1], "her alarm was saved other than once")

    # ── listed: main's own report path (round four, the doors' class) ────
    @unittest.expectedFailure
    def test_OPEN_a_report_at_her_doors_is_answered_while_her_campus_row_is_held(self):
        """OPEN (#690 round four, listed by the doors' audit, `DOORS.md`;
        no owning issue yet). A report, not a contest, at the report door
        and at the text door, as the application's login, while a second
        session holds her campus's own row FOR UPDATE: each waits on it
        with no bound (the card's insert shares that row through its
        foreign key, under the channel's lock, at the session's lock
        timeout of none), as on main. Read from `pg_blocking_pids`, then
        the holder lets go. Outside #690 (it is every report's own write,
        not an alarm's road), listed for the orchestrator to file.
        EXPECTED_FAILURE: #815, a report at the web or text door never waits without a bound on a lock (her campus's row through the card's insert, a content key's row), so a holder of her campus's row never delays a report's reply
        EXPECTED_FAILURE_PATH: packages/spine/intake/intake.py
        EXPECTED_FAILURE_PATH: packages/spine/intake/damper.py
        """
        from packages.spine.api import app as app_module
        tag = uuid.uuid4().hex[:10]
        waited = []
        with mock.patch.object(app_module, "_conn", _app_conn(self.app_dsn)):
            for act in (
                    lambda c: c.post("/api/reports", json={
                        "reporter_ref": f"r-{tag}@example.edu",
                        "content_text": f"The fictional {tag} lamp is out."}),
                    lambda c: c.post("/webhooks/sms/inbound", json={
                        "from_number": "+15550144",
                        "body": f"the fictional {tag} lift is stuck"})):
                holder, _ = self._campus_held_until()
                pid = holder.info.backend_pid
                client = made._client()
                self.addCleanup(client.close)
                th, bh = made._run(lambda: act(client))
                seen = False
                deadline = time.monotonic() + BOUND
                while th.is_alive() and time.monotonic() < deadline:
                    if self._rows("SELECT count(*) FROM pg_stat_activity "
                                  "WHERE %s = ANY (pg_blocking_pids(pid))",
                                  pid)[0][0]:
                        seen = True
                        break
                    time.sleep(0.01)
                holder.rollback()
                self.assertEqual(made._result(self, th, bh).status_code, 200)
                waited.append(seen)
        self.assertEqual(waited, [False, False],
                         "a report waited on her campus's row with no bound")

    # ── C: her calm contest past the bound ───────────────────────────────
    def test_C1_her_calm_contest_past_the_bound_is_kept_and_her_page_says_so(self):
        """C-1 (the independent check's finding 2; #690 round two, D3). Her
        report tripped the wire, so her card was born held and she has no
        contest yet; a second session holds its row FOR UPDATE (the sweep's
        mode) for the first half. As the application's login she contests
        it in calm words at the JSON door, then in the same words from her
        receipt page: a calm contest's own appeal needs a key share on that
        row, so each is answered within the bound and kept in the queue.
        The JSON reply says queued, without the 911 line (her words were
        calm). Her page is her status page with the sentence the page
        already has for a contest that waits (`CONTEST_QUEUED`), marked as
        the page marks it; not the §5.8 deflection (its heading and its 911
        sentences), and not the received line. Both rows wait in the normal
        lane, her words whole. The holder lets go; the intake worker's tick,
        as the application's login, lands the first as her appeal and
        collapses the second into it (the identity leg, as today); an
        identical third contest, taken at once, collapses into the same
        appeal; her page then leads with her contest, held, and nothing of
        it waits in line.

        Red on round one at her page: it says nothing of the contest it
        kept. Red under the check's mutant m5 (the calm contest answered
        "queued" and dropped): nothing waits, and nothing lands."""
        from packages.spine import appeal
        from packages.spine.api import app as app_module
        from packages.spine.api import receipt_door
        from packages.spine.intake import worker as intake_worker
        tag = uuid.uuid4().hex[:12]
        filed = self.client.post("/api/reports", json={
            "reporter_ref": f"her-{tag}@example.edu",
            "content_text": made._alarm(tag)})
        self.assertEqual(filed.status_code, 200, filed.text)
        report = filed.json()
        self.assertEqual(self._card(report["card_id"])[0], "engaged",
                         "fixture: her report did not hold her card")
        self.assertEqual(self._appeals(report["report_id"]), [])
        calm = made._calm(tag)
        app = self._app()
        page = made._client()
        self.addCleanup(page.close)
        with mock.patch.object(app_module, "_conn",
                               _app_conn(self.app_dsn)), \
                self._row_held(report["card_id"]) as holding:
            # one after another, each against the deadline: a door with no
            # bound would wait here for the holder, never return
            answered, runs = [], []
            for act in (
                    lambda: self._contest(report["receipt"], calm),
                    lambda: page.post(
                        f"/r/{report['receipt']}",
                        content=urlencode({"why": calm}),
                        headers={"content-type":
                                 "application/x-www-form-urlencoded"})):
                runs.append(made._run(act))
                answered += _answered(runs[-1:])
                if not answered[-1]:
                    break
            still = holding()
            waiting = self._queue()
        self.assertEqual((answered, still), ([True] * 2, True),
                         "her calm contest waited for the holder with no "
                         "bound")
        queued, mine = [made._result(self, t, b) for t, b in runs]
        self.assertEqual((queued["disposition"], queued["emergency_redirect"],
                          queued.get("appeal_id")), ("queued", False, None))
        self.assertEqual(mine.status_code, 200, mine.text)
        self.assertIn(receipt_door._drafted(receipt_door.CONTEST_QUEUED),
                      mine.text, "her page was silent about the contest it "
                      "kept")
        self.assertIn(html.escape(receipt_door.CONTEST_LABEL), mine.text,
                      "her answer was not her status page")
        for absent in (receipt_door.DEFLECTION_HEADING,
                       *receipt_door.DEFLECTION_SAYS,
                       receipt_door.CONTEST_RECEIVED):
            self.assertNotIn(html.escape(absent), mine.text,
                             "her calm contest was answered as an emergency, "
                             "or as received")
        self.assertEqual(waiting,
                         [(report["report_id"], calm, "normal", False)] * 2,
                         "her calm contest was not kept, whole")
        self.assertEqual(self._appeals(report["report_id"]), [])
        self.assertEqual(self._quarantined(), 0)

        tick = intake_worker.drain_tick(app, tenant_id=db_util.TENANT)
        self.assertEqual(tick["drained"], 2, tick)
        [one] = self._appeals(report["report_id"])
        self.assertEqual(self._queue(), [])
        self.assertEqual(self._done(), [("normal",
                                         {"source_channel": "member_web"})] * 2)
        again = self._contest(report["receipt"], calm)
        self.assertEqual((again["disposition"], again["appeal_id"]),
                         ("appealed", one))
        self.assertEqual(self._appeals(report["report_id"]), [one])
        shown = self.client.get(f"/r/{report['receipt']}")
        self.assertEqual(shown.status_code, 200, shown.text)
        # her one contest leads her page now, held by a named human, and
        # nothing of it waits in line
        self.assertIn(receipt_door._drafted(appeal.HELD), shown.text)
        self.assertNotIn(html.escape(receipt_door.CONTEST_QUEUED), shown.text)

    # ── W-7: the bound never leaks ───────────────────────────────────────
    def test_W7_the_bound_never_outlives_the_appeals_decision(self):
        """W-7. On one connection whose session sets its own lock timeout,
        inside one transaction (as the door's drain runs inside another
        member's report): her alarm opened, a repeat folded, a calm contest
        collapsed by the identity leg, and a drain whose row is turned back
        by a held row. After each, inside that same transaction, the lock
        timeout is the session's own; after the transaction, too.

        Red on the base at the bound-out: the base has no bound of its own,
        so the drain waits out the session's 7 s and then fails with the
        lock timeout, as the world, instead of keeping her alarm queued."""
        from packages.spine import appeal
        report, alarm, first = self._reopened()
        conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(conn.close)
        conn.execute("SELECT set_config('app.tenant_id', %s, false)",
                     (db_util.TENANT,))
        conn.execute("SET lock_timeout = '7s'")
        seen = []

        def timeout():
            seen.append(conn.execute("SHOW lock_timeout").fetchone()[0])
        self._burst_live(report["report_id"], alarm)
        with conn.transaction():
            appeal.open_appeal(conn, tenant_id=db_util.TENANT, by=None,
                               words=alarm, report_id=report["report_id"])
            timeout()
            appeal.open_appeal(conn, tenant_id=db_util.TENANT, by=None,
                               words=alarm, report_id=report["report_id"])
            timeout()
            calm = made._calm("west")
            appeal.open_appeal(conn, tenant_id=db_util.TENANT, by=None,
                               words=calm, report_id=report["report_id"])
            appeal.open_appeal(conn, tenant_id=db_util.TENANT, by=None,
                               words=calm, report_id=report["report_id"])
            timeout()
        timeout()
        # a queued alarm on a card whose row is held: the drain turns it back
        other, other_tag = self._report()
        # the web door's cap full by construction (#690 round five, HOSTED:
        # it read the window's count and set the cap to it, and a report
        # leaving the 60 s window in between left the cap unfilled)
        with mock.patch.dict(damper.ADMISSION,
                             {"unverified_per_window": 0}):
            q = self._contest(other["receipt"], made._alarm(other_tag))
        self.assertEqual(q["disposition"], "queued")
        with self._row_held(other["card_id"]):
            def drain():
                with conn.transaction():
                    out = damper.drain_overflow(
                        conn, tenant_id=db_util.TENANT,
                        source_channel="member_web", limit=1)
                    timeout()
                    return out
            thread, box = made._run(drain)
            [returned] = _answered([(thread, box)])
        timeout()
        self.assertTrue(returned, "the drain waited with no bound")
        self.assertNotIn("error", box, "the drain failed on a held row "
                         "instead of keeping her alarm queued")
        self.assertEqual(made._result(self, thread, box), [])
        self.assertEqual(seen, ["7s"] * 6,
                         "the appeal's bound outlived its own decision")

    # ── D: every pair, both orders; the database's deadlock count ────────
    def _act_first(self, act, alarm_act):
        """`act(seat)` inside a transaction held open; her alarm must be
        answered while it is held (her wait is bounded); then the act
        commits. Returns her reply."""
        seat = self._seat_conn()
        with seat.transaction():
            act(seat)
            thread, box = made._run(alarm_act)
            thread.join(BOUND)
            answered = not thread.is_alive()
        self.assertTrue(answered, "her alarm waited on the act with no bound")
        return made._result(self, thread, box)

    def _alarm_first(self, pause_at, alarm_act, act):
        """Her alarm paused inside its own transaction (an injected wait
        at `pause_at`, after her locks); the act starts on a seat's
        connection; then she is released. Both must finish."""
        from packages.spine import appeal
        pause = made._Pause(getattr(appeal, pause_at))
        seat = self._seat_conn()
        with mock.patch.object(appeal, pause_at, pause):
            th, bh = made._run(alarm_act)
            self.assertTrue(pause.entered.wait(BOUND),
                            "fixture: her alarm never reached its pause")

            def run_act():
                with seat.transaction():
                    return act(seat)
            ts, bs = made._run(run_act)
            made._waiting_or_done(self.conn, ts)
            pause.go.set()
            th.join(BOUND)
            ts.join(BOUND)
        self.assertFalse(th.is_alive() or ts.is_alive(),
                         "fixture: a side never finished")
        return bh, bs

    def test_D_every_pair_with_her_alarm_in_both_orders_never_deadlocks(self):
        """D. Her alarm against: the seat's answer, the reopen, the
        not-campus close, the release's two steps (the contact attempt, the
        confirmation), another alarm of hers, and the fold of the staged
        acts; each in both orders, held open by construction. None
        deadlocks: the database's deadlock count is unchanged; each outcome
        is one the rules allow (a closed card never holds; a terminal never
        carries a live hold).

        Red on the base at the first `_act_first`: her alarm waits on the
        act with no bound."""
        from packages.spine import appeal
        from packages.spine.notify.correction import reopen_for_correction
        from packages.spine.store.fold import fold_staging
        from packages.spine.triage import ratify, release
        d0 = _deadlocks(self.conn)
        her = made._client()
        self.addCleanup(her.close)
        reason = "Fictional: the seat's act."

        def contest(report, words):
            return lambda: self._contest(report["receipt"], words, her)

        # the answer, both orders (C-4 and C-6 are the bounded forms)
        report, alarm, first = self._first_alarm_on_a_closed_card(
            "closed_not_campus")
        self._burst_live(report["report_id"], alarm)
        self._act_first(lambda s: appeal.answer_appeal(
            s, tenant_id=db_util.TENANT, appeal_id=first, by=SEAT,
            outcome="covered", reason=reason), contest(report, alarm))
        report, alarm, first = self._first_alarm_on_a_closed_card(
            "closed_not_campus")
        self._burst_live(report["report_id"], alarm)
        self._alarm_first("_recorded_appeal_hit", contest(report, alarm),
                          lambda s: appeal.answer_appeal(
                              s, tenant_id=db_util.TENANT, appeal_id=first,
                              by=SEAT, outcome="covered", reason=reason))

        # the reopen, both orders
        for order in ("act", "alarm"):
            report, alarm, first = self._first_alarm_on_a_closed_card(
                "closed_not_campus")
            self._burst_live(report["report_id"], alarm)
            reopen = (lambda r: lambda s: reopen_for_correction(
                s, tenant_id=db_util.TENANT, card_id=r["card_id"],
                actor_ref=SEAT, reason=reason))(report)
            if order == "act":
                self._act_first(reopen, contest(report, alarm))
            else:
                self._alarm_first("_recorded_appeal_hit",
                                  contest(report, alarm), reopen)
            self.assertEqual(self._card(report["card_id"])[1],
                             "reopened_for_correction")

        # the not-campus close against her FIRST alarm, both orders
        for order in ("act", "alarm"):
            report, tag = self._report()
            close = (lambda r: lambda s: ratify.dispose_not_campus(
                s, tenant_id=db_util.TENANT, card_id=r["card_id"],
                actor_ref=SEAT, reason=reason))(report)
            if order == "act":
                self._act_first(close, contest(report, made._alarm(tag)))
            else:
                self._alarm_first("_stage", contest(report, made._alarm(tag)),
                                  close)
            overlay, base = self._card(report["card_id"])
            self.assertFalse(base == "closed_not_campus"
                             and overlay != "none",
                             "a closed card carries a live hold")

        # the release's two steps, both orders, on a held card
        for step in ("attempt", "confirm"):
            for order in ("act", "alarm"):
                report, alarm, first = self._held()
                self._age(report["card_id"])
                if step == "confirm":
                    attempted = self._seat(
                        f"/api/console/cards/{report['card_id']}"
                        "/contact-attempted", {"reason": reason})
                    self.assertEqual(attempted.status_code, 200,
                                     attempted.text)
                fn = (release.record_contact_attempt if step == "attempt"
                      else release.confirm_handoff)
                act = (lambda r, f: lambda s: f(
                    s, tenant_id=db_util.TENANT, card_id=r["card_id"],
                    actor_ref=SEAT, reason=reason))(report, fn)
                words = f"There is a fire in the fictional {step} wing."
                if order == "act":
                    self._act_first(act, contest(report, words))
                else:
                    self._alarm_first("_stage", contest(report, words), act)

        # another alarm of hers with other words, both at once, on a held card
        report, alarm, first = self._held()
        pause = made._Pause(appeal._stage)
        two = made._client()
        self.addCleanup(two.close)
        with mock.patch.object(appeal, "_stage", pause):
            t1, b1 = made._run(contest(report, "There is a fire in the "
                                               "fictional north wing."))
            self.assertTrue(pause.entered.wait(BOUND))
            t2, b2 = made._run(lambda: self._contest(
                report["receipt"], "There is a fire in the fictional south "
                "wing.", two))
            made._waiting_or_done(self.conn, t2)
            pause.go.set()
            made._result(self, t1, b1)
            made._result(self, t2, b2)

        # the fold of the staged acts, both orders
        report, alarm, first = self._held()
        self._act_first(lambda s: fold_staging(s, tenant_id=db_util.TENANT),
                        contest(report, "There is a fire in the fictional "
                                        "east wing."))
        report, alarm, first = self._held()
        self._alarm_first("_stage", contest(
            report, "There is a fire in the fictional west wing."),
            lambda s: fold_staging(s, tenant_id=db_util.TENANT))
        self.assertEqual(_deadlocks(self.conn), d0, "a pair deadlocked")


class HeldCaseReachesTheOnCall(_Borrowed, unittest.TestCase):
    """W-5's road to a human, from the receiving side: her alarm on a card
    that can hold, held past the bound, is queued; the drain holds her card
    by her own act; the sweep pages the on-call at the fictional pager."""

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

    _authority = made.HerRepeatIsHeldSweptPagedAndVerified._authority

    def _beat(self, app, wire, sign):
        """The worker's beat, as the application's login."""
        from packages.spine import worker
        out = worker.beat(app, tenant_id=db_util.TENANT, adapter=wire,
                          sign=sign, claimant="fictional-never-waits")
        self.assertEqual(out["errors"], {}, out)
        return out

    def setUp(self):
        self.client.cookies.clear()
        self.enterContext(mock.patch.dict(
            damper.ADMISSION, {"unverified_per_window": 500}))

    def test_W5_a_bounded_out_alarm_is_held_by_the_drain_and_paged_by_the_sweep(self):
        """W-5, Q-3, from the receiving side. The campus names its on-call
        and pager (the roster route). Her report's card is closed; her
        first alarm holds nothing; a seat reopens it. Her repeat meets the
        card's row held past the bound and is queued, with the 911 line.
        The holder lets go; the intake worker's drain tick opens her own
        act and engages the card; the card passes the unrendered clock
        (FIXTURE row write, as #669's E); one beat pages the on-call at the
        fictional pager, once; her page says a named human holds her
        contest.

        Red on the base at the first assertion: her repeat waits."""
        from packages.spine import appeal, page_delivery
        from packages.spine.intake import worker as intake_worker
        from packages.spine.tests import test_page_delivery as pd
        sign, _ = self._authority()
        self._sign_in()
        roster = self.client.put("/api/console/oncall/roster", json={
            "primary_ref": ONCALL, "primary_endpoint": EP_ONCALL})
        self.client.cookies.clear()
        self.assertEqual(roster.status_code, 200, roster.text)
        report, alarm, first = self._first_alarm_on_a_closed_card(
            "closed_not_campus")
        self.assertEqual(self._reopen(report["card_id"]).status_code, 200)
        self._burst_live(report["report_id"], alarm)
        her = made._client()
        self.addCleanup(her.close)
        with self._row_held(report["card_id"], "FOR NO KEY UPDATE"):
            thread, box = made._run(
                lambda: self._contest(report["receipt"], alarm, her))
            [answered] = _answered([(thread, box)])
        self.assertTrue(answered, "her alarm waited with no bound")
        queued = made._result(self, thread, box)
        self.assertEqual((queued["disposition"], queued["emergency_redirect"]),
                         ("queued", True))
        self._burst_live(report["report_id"], alarm)
        app = self._app()
        tick = intake_worker.drain_tick(app, tenant_id=db_util.TENANT)
        self.assertEqual(tick["drained"], 1, tick)
        self.assertEqual(self._card(report["card_id"]),
                         ("engaged", "reopened_for_correction"))
        self._age(report["card_id"])
        wire = pd.FakeWire()
        self._beat(app, wire, sign)
        [(page, kind)] = self._rows(
            "SELECT page_id::text, subject_kind FROM spine.pages WHERE "
            "tenant_id = %s AND card_id = %s", db_util.TENANT,
            report["card_id"])
        self.assertEqual(kind, "emergency_handoff")
        self.assertEqual([(e, b) for e, b, _ in wire.sent if e == EP_ONCALL],
                         [(EP_ONCALL,
                           page_delivery.PAGE_BODY.format(page_id=page))],
                         "the on-call's pager received no page for her card")
        quiet = pd.FakeWire()
        self._beat(app, quiet, sign)
        self.assertEqual([s for s in quiet.sent if s[0] == EP_ONCALL], [],
                         "the on-call was paged twice")
        self.client.cookies.clear()
        mine = self.client.get(f"/r/{report['receipt']}")
        self.assertEqual(mine.status_code, 200, mine.text)
        self.assertIn(appeal.HELD, mine.text)


class TheSweepsProviderCallHoldsNoAlarm(_Borrowed, unittest.TestCase):
    """Part B, and W-3: the product's own beat paused inside the provider
    call (`GovernedHandoffFake.accept`), as the application's role, holding
    her card's row FOR UPDATE as the contract's lock order says (§5, step
    8). Each test gets its own fictional campus (the governed handoff's
    isolated-store fixture)."""

    @classmethod
    def setUpClass(cls):
        import importlib
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        _make_app_login(cls)
        cls.api = importlib.import_module("packages.spine.api.app")

    def setUp(self):
        from packages.spine.tests import test_governed_handoff as gh
        gh.handoff_isolated_store_fixture(self)
        self.enterContext(mock.patch.dict(
            damper.ADMISSION, {"unverified_per_window": 500}))

    def _paused_beat(self):
        """A ratified standing authority, the staged acts folded, the fake
        provider; returns the beat's runner (as `spine_app`, beats until it
        is inside `fake.accept`), the patched `accept` that holds it there,
        and the events that say it entered and release it."""
        from packages.spine import worker
        from packages.spine.tests import test_governed_handoff as gh
        from packages.spine.tests.test_governed_handoff_races import cutc_app
        from packages.spine.triage.handoff_fake import GovernedHandoffFake
        gh.cutc_ratify(self)
        gh.handoff_fold(self)
        _, fake = gh.cutc_fake(self)
        entered, go = threading.Event(), threading.Event()
        real = GovernedHandoffFake.accept

        def accept(this, request, *, entry):
            entered.set()
            # held past every join below: only the test releases it
            if not go.wait(3 * BOUND):
                raise AssertionError("fixture: the call was never released")
            return real(this, request, entry=entry)
        conn = cutc_app(db_util.TENANT)
        self.addCleanup(conn.close)
        beats = []

        def run():
            for _ in range(6):
                beats.append(worker.beat(conn, tenant_id=db_util.TENANT,
                                         adapter=fake,
                                         claimant="fictional-never-waits"))
                if entered.is_set():
                    return
        return entered, go, run, accept, beats, GovernedHandoffFake

    def _emergency_report(self, label):
        filed = self.client.post("/api/reports", json={
            "content_text": f"There is a fire near the fictional library "
                            f"{label}"})
        self.assertEqual(filed.status_code, 200, filed.text)
        her = filed.json()
        rendered = self.client.post(
            f"/api/reports/{her['report_id']}/deflection-rendered",
            json={"render_token": her["render_token"]})
        self.assertEqual(rendered.status_code, 200, rendered.text)
        return her

    def test_W3_B1_her_alarms_and_the_campus_while_the_sweep_calls_the_provider(self):
        """W-3, B-1, O-3, O-4. Her emergency report holds her card; her
        first contest (an alarm) is opened on it. The worker's beat, as
        `spine_app`, is paused inside the provider call with her card's row
        held FOR UPDATE. At the web door, as `spine_app`: her repeat of
        that alarm; a new alarm of hers in other words, which must write
        its own appeal on her card (a key share the sweep's lock refuses);
        another member's emergency report. All three are answered while
        the call is still in flight (the beat's thread still inside
        `accept`): the repeat folds, the new alarm is queued with the 911
        line (bounded), the report is admitted. The call returns; the beat
        finishes with no error; the intake worker's drain then opens the
        new alarm as her own act on her card, sealed true, the card still
        held by the sweep's episode.

        Red on the base at the first assertion: the new alarm waits for the
        provider call, and the campus's door behind it."""
        from packages.spine.api import app as app_module
        from packages.spine.intake import worker as intake_worker
        her = self._emergency_report("mnopqr")
        alarm = "There is smoke in the fictional stairwell, help."
        first = self._contest(her["receipt"], alarm)
        self.assertEqual(first["disposition"], "appealed")
        entered, go, run, accept, beats, fake_cls = self._paused_beat()
        self._burst_live(her["report_id"], alarm)
        clients = [made._client() for _ in range(3)]
        for c in clients:
            self.addCleanup(c.close)
        with mock.patch.object(fake_cls, "accept", accept), \
                mock.patch.object(app_module, "_conn", _app_conn(self.app_dsn)):
            beat = threading.Thread(target=run, daemon=True)
            beat.start()
            self.assertTrue(entered.wait(BOUND), ("fixture: the beat never "
                                                  "reached the call", beats))
            runs = [made._run(f) for f in (
                lambda: self._contest(her["receipt"], alarm, clients[0]),
                lambda: self._contest(her["receipt"], "There is a fire in "
                                      "the fictional stair, help.",
                                      clients[1]),
                lambda: clients[2].post("/api/reports", json={
                    "reporter_ref": "other-member@example.edu",
                    "content_text": "There is smoke in the fictional west "
                                    "lab."}))]
            answered = _answered(runs)
            in_flight = beat.is_alive() and not go.is_set()
            go.set()
            beat.join(BOUND)
        self.assertEqual((answered, in_flight), ([True] * 3, True),
                         "a reply waited for the handoff sweep's provider "
                         "call")
        again, new, filed = [made._result(self, t, b) for t, b in runs]
        self.assertEqual((again["disposition"], again["appeal_id"]),
                         ("appealed", first["appeal_id"]))
        self.assertEqual((new["disposition"], new["emergency_redirect"]),
                         ("queued", True))
        self.assertEqual((filed.status_code, filed.json()["disposition"],
                          filed.json()["emergency_redirect"]),
                         (200, "admitted", True), filed.text)
        self.assertFalse(beat.is_alive())
        self.assertEqual([b["errors"] for b in beats], [{}] * len(beats))
        # (#690 round five, HOSTED) the other member's report, sent beside
        # her alarm, may have run its door's drain over her queued row while
        # the sweep held her card, deferring it: FIXTURE, the deferral passed
        self._due()
        tick = intake_worker.drain_tick(self._app(), tenant_id=db_util.TENANT)
        self.assertEqual(tick["drained"], 1, tick)
        appeals = self._appeals(her["report_id"])
        self.assertEqual(len(appeals), 2)
        self.assertEqual(self._hit(appeals[1]),
                         {"version": TRIPWIRE_VERSION, "hit": True})
        self.assertEqual(self._card(her["card_id"])[0], "contact_attempted")

    def test_D_her_alarm_first_then_the_sweep(self):
        """D, the sweep's order with her alarm first. Her new alarm is
        paused inside its transaction after writing its own appeal on her
        held card (holding a key share on the card's row); the beat runs
        and meets that row. No deadlock: both finish, the beat with no
        error and the deadlock count unchanged; her appeal is written.

        Green on the base (what stays): the base's alarm on a held card
        never locked the row before its writes either."""
        from packages.spine import appeal
        from packages.spine import worker
        from packages.spine.tests import test_governed_handoff as gh
        from packages.spine.tests.test_governed_handoff_races import cutc_app
        her = self._emergency_report("stuvwx")
        gh.cutc_ratify(self)
        gh.handoff_fold(self)
        _, fake = gh.cutc_fake(self)
        d0 = _deadlocks(self.conn)
        pause = made._Pause(appeal._stage)
        conn = cutc_app(db_util.TENANT)
        self.addCleanup(conn.close)
        one = made._client()
        self.addCleanup(one.close)
        with mock.patch.object(appeal, "_stage", pause):
            th, bh = made._run(lambda: self._contest(
                her["receipt"], "There is a fire in the fictional hall.",
                one))
            self.assertTrue(pause.entered.wait(BOUND))
            tb, bb = made._run(lambda: worker.beat(
                conn, tenant_id=db_util.TENANT, adapter=fake,
                claimant="fictional-never-waits"))
            made._waiting_or_done(self.conn, tb)
            pause.go.set()
            mine = made._result(self, th, bh)
            out = made._result(self, tb, bb)
        self.assertEqual(mine["disposition"], "appealed")
        self.assertNotIn("emergency_handoff", out["errors"], out)
        self.assertEqual(_deadlocks(self.conn), d0)


if __name__ == "__main__":
    unittest.main()
