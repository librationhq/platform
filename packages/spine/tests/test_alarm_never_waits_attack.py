"""The attack on #690 (pull request #808, head `8b164669`), round one.

The issue's first line: "A person who sends an alarm gets her reply, and
its 911 line, at once: her alarm never waits on her card's row while a
worker or a seat holds it". The change bounds every lock wait inside
`open_appeal` and queues her alarm past the bound. Three findings:

  * BLOCKING. Her receipt page (`POST /r/{receipt}`) is one of her two
    doors. After `open_appeal` has answered, the route seals the §5.8
    deflection (`api/app.py::_seal_deflection`), which reads her card's row
    `FOR UPDATE OF c` with no lock timeout, before her 911 page is
    returned: on a held card whose row the sweep (across its provider call)
    or a seat holds, her 911 page waits for the holder.
  * BLOCKING. Past the bound her alarm waits in the queue, and nothing on
    her card says so: a close that comes after her alarm, before the drain,
    is admitted, and her alarm then lands on a closed card and holds
    nothing. Without the bound her alarm holds the card first and the
    close is refused.
  * OPEN. The write the bound falls back on (`appeal._queue`) has no bound
    of its own: a holder of her campus's own row delays her 911 reply
    without limit.

Entries are public: `POST /api/reports` with her receipt and without,
`POST /r/{receipt}`, the console's routes (as the signed-in fictional seat)
or their own functions inside a transaction held open, the intake worker's
drain tick, and the product's own worker beat paused inside the provider
call. States are held by construction (a row lock on a second session, the
beat paused inside the call); a wait is read from what a session waited on
(`pg_stat_activity`, `pg_blocking_pids`), never from seconds on a clock.
The doors and the drain run as the application's own login (`spine_app`).
Fictional campus and identities only.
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

    @unittest.expectedFailure
    def test_OPEN_her_alarm_past_the_bound_is_answered_while_her_campus_row_is_held(self):
        """OPEN (attack on #808, round one; no owning issue yet). Her card
        is held by her first alarm. A session holds her campus's own row
        (`spine.tenants`) FOR UPDATE, the lock the governed handoff's
        ratify and revoke take (`triage/handoff.py`). She sends a new alarm
        in other words at the web door, as `spine_app`. Her appeal's insert
        meets that row through its foreign key and is turned back at the
        bound (250 ms), as the change says; then the write the bound falls
        back on, her queue row (`appeal._queue`, whose foreign key names the
        same row), waits for the holder with no bound at all, while her
        request still holds the campus's `member_web` lock. Her 911 reply
        comes only when the holder lets go. OPEN, not blocking: in the
        supported way of running that row is held only by the handoff's own
        short ratify and revoke (250 ms lock timeout, 2 s statement
        timeout), and every report's own insert waits on it on main too; it
        is real for any longer holder of the campus's row, or of the queue's
        table (a plain CREATE INDEX on it).
        EXPECTED_FAILURE: no owning issue yet, a bounded-out alarm's fallback write never waits without a bound (the queue row is written under the bound, or the campus's row is never locked FOR UPDATE), so a holder of the campus's row never delays her 911 reply past the bound
        EXPECTED_FAILURE_PATH: packages/spine/appeal.py
        EXPECTED_FAILURE_PATH: packages/spine/triage/handoff.py
        """
        from packages.spine.api import app as app_module
        report, alarm, first = self._held()
        new = "There is a fire in the fictional campus hall."
        holder = self._seat_conn()
        her = made._client()
        self.addCleanup(her.close)
        with mock.patch.object(app_module, "_conn",
                               nw._app_conn(self.app_dsn)):
            with holder.transaction():
                holder.execute("SELECT 1 FROM spine.tenants WHERE "
                               "tenant_id = %s FOR UPDATE", (db_util.TENANT,))
                th, bh = made._run(lambda: self._contest(report["receipt"],
                                                         new, her))
                waited, on = _blocked_or_done(
                    self.conn, th, [holder.info.backend_pid],
                    "spine.intake_overflow")
                answered = not th.is_alive()
            out = made._result(self, th, bh)
        self.assertEqual((out["disposition"], out["emergency_redirect"]),
                         ("queued", True), "fixture: she was not bounded out")
        self.assertEqual(self._appeals(report["report_id"]), [first])
        self.assertEqual(
            (waited, answered), (False, True),
            "past the bound, her alarm's queue write waited for the holder "
            f"of her campus's row with no bound (waiting on: {on})")


if __name__ == "__main__":
    unittest.main()
