"""The attack on #690 (pull request #808): round one at `8b164669`, round
two at `de0b2fd9` (the cure).

The issue's first line: "A person who sends an alarm gets her reply, and
its 911 line, at once: her alarm never waits on her card's row while a
worker or a seat holds it". Round one's findings, each now held by a test
that passes at `de0b2fd9`:

  * her receipt page's 911 page waited at the deflection's seal (cured:
    the seal is taken NOWAIT and deferred);
  * a close that came after her queued alarm overtook it (cured: a waiting
    alarm counts as a hold, `route/apply.py`);
  * the queue write the bound falls back on had no bound (re-aimed in
    round two to what it meant, and unmarked: cured).

Round two's findings, on the cure:

  * BLOCKING. The act that reads the queue for a waiting alarm holds her
    card's row and then waits, with no bound, on the web door's channel
    lock; alarms waiting on that lock at the door hold it in turn and meet
    the card's row: the database finds the cycle and kills a waiter. Her
    alarm is lost with a server error and the close it should have
    blocked is admitted.
  * OPEN (no owning issue yet). A deferred seal is written once per press
    and counts against the web door's cap: another member's emergency
    report is queued behind one card's deferred seals.
  * OPEN (#816). A deferred seal, and the contact attempt it records, carry
    the drain's moment, not when she was shown the guidance.

Entries are public: `POST /api/reports` with her receipt and without,
`POST /r/{receipt}`, the render route, the console's routes (as the
signed-in fictional seat) or their own functions inside a transaction held
open, the intake worker's drain tick, and the product's own worker beat
paused inside the provider call. States are held by construction (a row
lock or the channel lock on a second session, the beat paused inside the
call); a wait is read from what a session waited on (`pg_stat_activity`,
`pg_blocking_pids`), never from seconds on a clock. The doors and the
drain run as the application's own login (`spine_app`). Fictional campus
and identities only.
"""
import html
import os
import pathlib
import sys
import threading
import time
import unittest
from unittest import mock
from urllib.parse import urlencode

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.intake import damper  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import test_alarm_never_waits as nw  # noqa: E402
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


def _from_her_page(client, receipt, words):
    """Her receipt page's own form (ruling 261), url-encoded."""
    return client.post(f"/r/{receipt}", content=urlencode({"why": words}),
                       headers={"content-type":
                                "application/x-www-form-urlencoded"})


class HerReceiptPageWhileTheSweepCalls(nw._Borrowed, unittest.TestCase):
    """The issue's own proof: the product's beat, as `spine_app`, paused
    inside the provider call with her card's row held FOR UPDATE (the
    contract's step 8). Each test gets its own fictional campus (the
    governed handoff's isolated-store fixture)."""

    @classmethod
    def setUpClass(cls):
        import importlib
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        nw._make_app_login(cls)
        cls.api = importlib.import_module("packages.spine.api.app")

    def setUp(self):
        from packages.spine.tests import test_governed_handoff as gh
        gh.handoff_isolated_store_fixture(self)
        self.enterContext(mock.patch.dict(
            damper.ADMISSION, {"unverified_per_window": 500}))

    # borrowed by attribute, so the maker's class is not collected here
    _paused_beat = nw.TheSweepsProviderCallHoldsNoAlarm._paused_beat
    _emergency_report = nw.TheSweepsProviderCallHoldsNoAlarm._emergency_report

    def test_her_repeat_from_her_receipt_page_is_answered_while_the_sweep_calls_the_provider(self):
        """BLOCKING (attack on #808, round one). Her emergency report holds
        her card; her first alarm is opened on it. The worker's beat, as
        `spine_app`, is paused inside the provider call, her card's row held
        FOR UPDATE. She sends the same alarm again from her receipt page,
        as `spine_app`. `open_appeal` folds it without touching the card's
        row (the change's cure), and then the route seals the deflection
        (`_seal_deflection`: `SELECT ... FOR UPDATE OF c`, no lock timeout)
        before it returns her page: her 911 page waits for the provider
        call. The same alarm through `POST /api/reports` is answered at
        once (`test_alarm_never_waits`, W-3): the door decides how long a
        person in danger waits for the 911 line."""
        from packages.spine.api import app as app_module
        from packages.spine.api import receipt_door
        her = self._emergency_report("ghijkl")
        alarm = "There is smoke in the fictional stairwell, help."
        first = self._contest(her["receipt"], alarm)
        self.assertEqual(first["disposition"], "appealed")
        entered, go, run, accept, beats, fake_cls = self._paused_beat()
        self._burst_live(her["report_id"], alarm)
        page = made._client()
        self.addCleanup(page.close)
        with mock.patch.object(fake_cls, "accept", accept), \
                mock.patch.object(app_module, "_conn",
                                  nw._app_conn(self.app_dsn)):
            beat = threading.Thread(target=run, daemon=True)
            beat.start()
            self.assertTrue(entered.wait(BOUND), ("fixture: the beat never "
                                                  "reached the call", beats))
            th, bh = made._run(lambda: _from_her_page(page, her["receipt"],
                                                      alarm))
            waited, on = _blocked_or_done(self.conn, th)
            in_flight = beat.is_alive() and not go.is_set()
            answered = not th.is_alive()
            go.set()
            beat.join(BOUND)
        shown = made._result(self, th, bh)
        self.assertEqual(shown.status_code, 200, shown.text)
        self.assertIn(html.escape(receipt_door.DEFLECTION_HEADING), shown.text)
        self.assertEqual(self._appeals(her["report_id"]),
                         [first["appeal_id"]], "fixture: her repeat did not "
                         "fold")
        self.assertEqual(
            (waited, answered, in_flight), (False, True, True),
            "her 911 page, for an alarm on her held card sent from her "
            f"receipt page, waited for the provider call (waiting on: {on})")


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

    def setUp(self):
        self.client.cookies.clear()
        self.enterContext(mock.patch.dict(
            damper.ADMISSION, {"unverified_per_window": 500}))
        self.conn.execute("DELETE FROM spine.intake_overflow WHERE "
                          "tenant_id = %s", (db_util.TENANT,))

    def test_her_repeat_from_her_receipt_page_is_answered_while_a_seats_contact_attempt_is_open(self):
        """BLOCKING (attack on #808, round one), the second road to the
        same fault. Her card is held by her first alarm. A named human's
        contact attempt runs inside a transaction held open (the route's
        own function, which takes the card's row FOR UPDATE). She sends
        the same alarm again from her receipt page, as `spine_app`: it
        folds at once, and then the deflection's seal waits for the seat's
        transaction before her 911 page is returned. W-2 holds the same
        repeat through `POST /api/reports`, answered at once."""
        from packages.spine.api import app as app_module
        from packages.spine.api import receipt_door
        from packages.spine.triage import release
        report, alarm, first = self._held()
        self._age(report["card_id"])
        self._burst_live(report["report_id"], alarm)
        seat = self._seat_conn()
        page = made._client()
        self.addCleanup(page.close)
        with mock.patch.object(app_module, "_conn",
                               nw._app_conn(self.app_dsn)):
            with seat.transaction():
                release.record_contact_attempt(
                    seat, tenant_id=db_util.TENANT,
                    card_id=report["card_id"], actor_ref=made.SEAT,
                    reason="Fictional: the seat called.")
                th, bh = made._run(lambda: _from_her_page(
                    page, report["receipt"], alarm))
                waited, on = _blocked_or_done(
                    self.conn, th, [seat.info.backend_pid])
                answered = not th.is_alive()
            shown = made._result(self, th, bh)
        self.assertEqual(shown.status_code, 200, shown.text)
        self.assertIn(html.escape(receipt_door.DEFLECTION_HEADING), shown.text)
        self.assertEqual(self._appeals(report["report_id"]), [first],
                         "fixture: her repeat did not fold")
        self.assertEqual(
            (waited, answered), (False, True),
            "her 911 page, for an alarm on her held card sent from her "
            "receipt page, waited for a seat's open transaction on that "
            f"card (waiting on: {on})")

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
                               nw._app_conn(self.app_dsn)):
            with self._row_held(card, "FOR NO KEY UPDATE"):
                th, bh = made._run(lambda: self._contest(report["receipt"],
                                                         alarm, her))
                # her reply, read while the holder still holds (the
                # change's bound; without it she waits for the holder)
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

    def test_her_alarm_past_the_bound_is_answered_while_her_campus_row_is_held(self):
        """Round one's OPEN finding (no owning issue then), re-aimed in
        round two to what it meant, and unmarked. Her card is held by her
        first alarm. A session holds her campus's own row (`spine.tenants`)
        FOR UPDATE, the lock the governed handoff's ratify and revoke take
        (`triage/handoff.py`), until both her replies below have come. She
        sends a new alarm in other words at the web door and from her
        receipt page, as `spine_app`. Every write of hers takes a key share
        on that row, so nothing of hers can be saved while it is held: what
        round one found was that the write the bound falls back on, her
        queue row, then waited for the holder with no bound at all, and her
        911 reply came only when the holder let go. What is asked now: each
        reply comes while the holder still holds, says truthfully that
        nothing was saved (no `queued`, no `appealed`), carries the 911 line
        (the JSON's flag; her page's standing safety line first), and
        nothing of hers is written; once the holder lets go, her press again
        is saved, once. (Round one, unmarked, failed at `(True, False) !=
        (False, True)`, waiting on the queue's insert.)"""
        from packages.spine import ride_back
        from packages.spine.api import app as app_module
        from packages.spine.api import receipt_door
        report, alarm, first = self._held()
        new = "There is a fire in the fictional campus hall."
        holder = self._seat_conn()
        her, page = made._client(), made._client()
        self.addCleanup(her.close)
        self.addCleanup(page.close)
        queued_before = self._queue()
        with mock.patch.object(app_module, "_conn",
                               nw._app_conn(self.app_dsn)):
            with holder.transaction():
                holder.execute("SELECT 1 FROM spine.tenants WHERE "
                               "tenant_id = %s FOR UPDATE", (db_util.TENANT,))
                runs = [made._run(lambda: her.post("/api/reports", json={
                            "content_text": new,
                            "appeal": {"receipt": report["receipt"]}})),
                        made._run(lambda: _from_her_page(
                            page, report["receipt"], new))]
                answered = nw._answered(runs)
                still = bool(self.conn.execute(
                    "SELECT count(*) FROM pg_stat_activity WHERE pid = %s "
                    "AND state = 'idle in transaction'",
                    (holder.info.backend_pid,)).fetchone()[0])
                written = (self._appeals(report["report_id"]), self._queue())
            told, shown = [made._result(self, t, b) for t, b in runs]
            again = her.post("/api/reports", json={
                "content_text": new,
                "appeal": {"receipt": report["receipt"]}})
        self.assertEqual((answered, still), ([True, True], True),
                         "her reply waited for the holder of her campus's "
                         "row")
        self.assertEqual(
            (told.status_code, told.json().get("disposition"),
             told.json().get("emergency_redirect")), (503, None, True),
            "she was not told truthfully that nothing was saved, with the "
            f"911 line: {told.text}")
        safety = html.escape(ride_back.SAFETY)
        self.assertEqual(
            (shown.status_code, safety in shown.text,
             html.escape(receipt_door.CONTEST_QUEUED) in shown.text),
            (503, True, False), shown.text)
        self.assertEqual(written, ([first], queued_before),
                         "something of hers was written while nothing could "
                         "be saved")
        self.assertEqual((again.status_code, again.json()["disposition"]),
                         (200, "appealed"), again.text)
        self.assertEqual(len(self._appeals(report["report_id"])), 2,
                         "her press again was not saved exactly once")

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
                waiting_on_the_channel(2 * n)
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

    def _engaged_unsealed(self, label):
        """A member's emergency report through the web door: its card held
        (`engaged`), the deflection not yet confirmed (no seal)."""
        filed = self.client.post("/api/reports", json={
            "content_text": f"There is a fire near the fictional {label} "
                            "hall"})
        self.assertEqual(filed.status_code, 200, filed.text)
        her = filed.json()
        self.assertEqual(self._card(her["card_id"])[0], "engaged")
        return her

    @unittest.expectedFailure
    def test_OPEN_her_deferred_seals_never_queue_another_members_report(self):
        """OPEN (attack on #808, round two: the cure's D1; no owning issue
        yet). Her emergency report holds her card; its row is held (the
        handoff sweep's mode, as across its provider call). Her page
        confirms the deflection six times (the render route, which the
        member page calls on render and on each retry): each press is
        answered `sealed: false` and writes one more deferred seal, in the
        tripwire lane of the web door's queue, with nothing to tell them
        apart. Those rows count against the web door's cap as reports do
        (`damper.window_counts`), and the door's own drain spends its turns
        on them and can land none. Another member's emergency report then
        arrives with the window three short of the cap: it is queued, not
        admitted, so no card and no hold until a later drain, and the member
        page tells that person the campus is receiving an unusual number of
        reports. OPEN, not blocking: with the in-process provider a hold of
        a card's row is brief and the rows drain within a tick; it is real
        with a provider that answers slowly (not wired) or presses repeated
        while a row is held. (The change declares that deferred seals count
        in the backlog; not that one card writes one per press.)
        EXPECTED_FAILURE: no owning issue yet, one card's deferred seal is kept once, and a deferred seal never counts against the web door's cap nor takes the drain's turns from a member's report
        EXPECTED_FAILURE_PATH: packages/spine/deflection.py
        EXPECTED_FAILURE_PATH: packages/spine/intake/damper.py
        """
        from packages.spine.api import app as app_module
        with mock.patch.object(app_module, "_conn",
                               nw._app_conn(self.app_dsn)):
            her = self._engaged_unsealed("seal-press")
            other = made._client()
            self.addCleanup(other.close)
            with self._row_held(her["card_id"]):
                pressed = [self.client.post(
                    f"/api/reports/{her['report_id']}/deflection-rendered",
                    json={"render_token": her["render_token"]}).json()
                    for _ in range(6)]
                landed, _ = damper.window_counts(
                    self.conn, tenant_id=db_util.TENANT,
                    source_channel="member_web")
                with mock.patch.dict(damper.ADMISSION,
                                     {"unverified_per_window": landed + 3}):
                    theirs = other.post("/api/reports", json={
                        "reporter_ref": "seal-press-other@example.edu",
                        "content_text": "There is smoke in the fictional "
                                        "seal-press lab."})
        self.assertEqual(pressed, [{"sealed": False,
                                    "already_sealed": False}] * 6)
        self.assertEqual(
            (theirs.status_code, theirs.json()["disposition"],
             theirs.json()["emergency_redirect"]), (200, "admitted", True),
            "another member's emergency report was queued behind her "
            f"deferred seals ({len(self._queue())} rows waiting)")

    @unittest.expectedFailure
    def test_OPEN_a_deferred_seal_records_when_she_was_shown_the_guidance(self):
        """OPEN (attack on #808, round two: the cure's D1, declared; owned by
        #816). Her emergency report holds her card; its row is held when
        her page confirms the deflection, so the seal is deferred. FIXTURE:
        she was shown the page ten minutes before the drain (the queue
        row's `provenance.time` and `enqueued_at`, a row write, as the
        clock's K-1 does). The drain writes `redirect.deflection_sealed`
        and ruling 4's `redirect.contact_attempted`, which records the
        showing as the contact attempt: both carry the drain's moment, and
        nothing in either says when she was shown the guidance. The record
        of when a person in danger was shown the emergency line, and of when
        the system's contact attempt happened, is ten minutes late, and
        whatever reads the handoff's clocks from it starts them late.
        EXPECTED_FAILURE: #816, a deflection's seal written late records when she was shown the page (its payload, or a sibling literal the governed handoff admits)
        EXPECTED_FAILURE_PATH: packages/spine/deflection.py
        EXPECTED_FAILURE_PATH: packages/spine/triage/handoff.py
        """
        import datetime
        import json as _json
        from packages.spine.api import app as app_module
        from packages.spine.intake import worker as intake_worker
        with mock.patch.object(app_module, "_conn",
                               nw._app_conn(self.app_dsn)):
            her = self._engaged_unsealed("seal-late")
            with self._row_held(her["card_id"]):
                pressed = self.client.post(
                    f"/api/reports/{her['report_id']}/deflection-rendered",
                    json={"render_token": her["render_token"]}).json()
        self.assertEqual(pressed["sealed"], False)
        [(oid, said)] = self._rows(
            "SELECT overflow_id, payload->'provenance'->>'time' FROM "
            "spine.intake_overflow WHERE tenant_id = %s AND payload ? 'seal' "
            "AND drained_at IS NULL", db_util.TENANT)
        shown = (datetime.datetime.fromisoformat(said)
                 - datetime.timedelta(minutes=10))
        self._rows("UPDATE spine.intake_overflow SET enqueued_at = "
                   "enqueued_at - interval '10 minutes', payload = jsonb_set("
                   "payload, '{provenance,time}', to_jsonb(%s::text)) WHERE "
                   "tenant_id = %s AND overflow_id = %s RETURNING 1",
                   shown.isoformat(), db_util.TENANT, oid)
        intake_worker.drain_tick(self._app(), tenant_id=db_util.TENANT)
        records = self._rows(
            "SELECT literal, created_at, payload FROM spine.event_staging "
            "WHERE tenant_id = %s AND card_id = %s AND literal IN "
            "('redirect.deflection_sealed', 'redirect.contact_attempted') "
            "ORDER BY literal", db_util.TENANT, her["card_id"])
        self.assertEqual([r[0] for r in records],
                         ["redirect.contact_attempted",
                          "redirect.deflection_sealed"],
                         "fixture: the deferred seal did not land")
        late = [(literal, (at - shown).total_seconds())
                for literal, at, payload in records
                if abs((at - shown).total_seconds()) > 60
                and (payload if isinstance(payload, dict)
                     else _json.loads(payload)).get("shown_at")
                != shown.isoformat()]
        self.assertEqual(late, [], "the record says she was shown the "
                         "guidance, and contacted, later than she was")

if __name__ == "__main__":
    unittest.main()
