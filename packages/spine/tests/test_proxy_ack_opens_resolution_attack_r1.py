"""THE PROXY ACKNOWLEDGMENT THAT OPENS RESOLUTION, ATTACKED (#846 round one, #487).

The candidate makes `POST /api/console/assignments/{id}/acknowledge-on-behalf`
open resolution exactly as the assignee's own ack does, and takes the card
lock FOR UPDATE where it took FOR SHARE. These witnesses drive the console's
public routes under signed-in seats on a real PostgreSQL, and put the
on-behalf act beside the other acts that take the same card: a reassignment,
a second press, the work order's poll, the escalation sweep.

HOW A RACE IS HELD. One act is parked on a `threading.Event` at a named point
inside its own transaction (after the lock it takes), and stays parked until
the test releases it. The other act is then started; the bounded look at
`pg_blocking_pids` only confirms that THIS act's own backend is blocked by
the parked act's own backend, a state the parked act holds by construction.
No outcome depends on catching a short wait. Deadlocks are counted from the
database's own `pg_stat_database.deadlocks`, read after the racing backends
have exited (a backend flushes its counters before it leaves
`pg_stat_activity`).

The campus is this file's own (`...0000000487a1`); every seat is fictional.
"""
import os
import pathlib
import sys
import threading
import time
import unittest
from datetime import timedelta
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

TENANT = "00000000-0000-4000-8000-0000000487a1"
PW = "meridian-sandbox"
#: D1 redirects the unanswered hand-off; D2 presses on the absent seat's
#: behalf; ALICE is the first assignee, BOB the seat the work is moved to.
D1 = "dispatch-achebe"
D2 = "dispatch-moreau"
ALICE = "facilities-day-a"
BOB = "facilities-night-b"
ON_BEHALF = "/api/console/assignments/{}/acknowledge-on-behalf"
DIRECT = "/api/console/assignments/{}/acknowledge"
REASSIGN = "/api/console/assignments/{}/reassign"
REASON = "the day seat radioed from the boiler room"


class _Park:
    """Parks the FIRST arrival at a named point until `release` is set, and
    records the parked backend's pid."""

    def __init__(self):
        self.reached = threading.Event()
        self.release = threading.Event()
        self.pid = None
        self.used = False

    def park(self, conn):
        if self.used:
            return
        self.used = True
        self.pid = conn.info.backend_pid
        self.reached.set()
        if not self.release.wait(60):
            raise RuntimeError("the parked act was never released")


class _Spy:
    """Records the backend of the Nth entry into a wrapped store call."""

    def __init__(self, real, nth=1):
        self.real, self.nth, self.calls = real, nth, 0
        self.entered = threading.Event()
        self.pid = None

    def __call__(self, conn, **kw):
        self.calls += 1
        if self.calls == self.nth:
            self.pid = conn.info.backend_pid
            self.entered.set()
        return self.real(conn, **kw)


class ProxyAckAttackR1(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = TENANT
        os.environ["SPINE_SESSION_SECRET"] = "test-session-secret"
        from fastapi.testclient import TestClient

        from packages.spine.api.app import app
        cls.TestClient, cls.app = TestClient, app
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s,'proxy-ack-attack','Proxy Ack Attack "
                "College',true)", (TENANT,))
            cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                        (TENANT,))
            for seat in (D1, D2, ALICE, BOB):
                cur.execute(
                    "INSERT INTO spine.operators (tenant_id, handle, "
                    "display_name, password_hash) VALUES (%s,%s,%s,"
                    "crypt(%s,gen_salt('bf')))", (TENANT, seat, seat, PW))
        cls.sessions = {}

    @classmethod
    def tearDownClass(cls):
        for client in cls.sessions.values():
            client.close()
        cls.conn.close()

    # ── fixtures ─────────────────────────────────────────────────────────
    def seat(self, handle):
        if handle not in self.sessions:
            client = self.TestClient(self.app, raise_server_exceptions=False)
            r = client.post("/api/console/session/login",
                            json={"handle": handle, "password": PW})
            self.assertEqual(r.status_code, 200, r.text)
            self.sessions[handle] = client
        return self.sessions[handle]

    def _signed_in(self):
        for handle in (D1, D2, ALICE, BOB):
            self.seat(handle)

    def _tenant_conn(self):
        conn = psycopg.connect(db_util.DSN, autocommit=True)
        conn.execute("SELECT set_config('app.tenant_id',%s,false)", (TENANT,))
        return conn

    def _card(self):
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base, resolve, protect, "
                "overlay) VALUES (%s,'active','owner_assigned',"
                "'impact_assessing','none') RETURNING card_id", (TENANT,))
            return str(cur.fetchone()[0])

    def _assigned(self, card, to=ALICE):
        r = self.seat(D1).post(f"/api/console/cards/{card}/assign",
                               json={"assignee_ref": to, "ack_minutes": 30})
        self.assertEqual(r.status_code, 200, r.text)
        return r.json()["assignment_id"]

    def _proxy(self, assignment, by=D2, reason=REASON):
        return self.seat(by).post(ON_BEHALF.format(assignment),
                                  json={"reason": reason})

    def _direct(self, assignment, by=ALICE):
        return self.seat(by).post(DIRECT.format(assignment), json={})

    def _reassign(self, assignment, to=BOB):
        return self.seat(D1).post(REASSIGN.format(assignment), json={
            "assignee_ref": to, "ack_minutes": 30,
            "reason": "the day seat has not answered its radio"})

    def _tuple(self, card):
        return self.conn.execute(
            "SELECT base, resolve, protect, overlay, stale_pending FROM "
            "spine.cards WHERE tenant_id = %s AND card_id = %s",
            (TENANT, card)).fetchone()

    def _row(self, assignment):
        return self.conn.execute(
            "SELECT state, acknowledged_by, assignee_ref FROM "
            "spine.assignment_states WHERE tenant_id = %s AND "
            "assignment_id = %s", (TENANT, assignment)).fetchone()

    def _staged(self, card):
        return self.conn.execute(
            "SELECT literal, payload FROM spine.event_staging WHERE "
            "tenant_id = %s AND card_id = %s ORDER BY created_at, "
            "staging_seq", (TENANT, card)).fetchall()

    def _acks_staged(self, card):
        return [(lit, p) for lit, p in self._staged(card)
                if lit in ("assign.acknowledged",
                           "assign.acknowledged_on_behalf")]

    def _lane(self, handle=D1):
        r = self.seat(handle).get("/api/console/dispatch")
        self.assertEqual(r.status_code, 200, r.text)
        return [a["assignment_id"] for a in r.json()["assignments"]]

    def _open_tasks(self, card):
        return self.conn.execute(
            "SELECT kind FROM spine.escalation_tasks WHERE tenant_id = %s "
            "AND card_id = %s AND resolved_at IS NULL ORDER BY kind",
            (TENANT, card)).fetchall()

    def _past_deadline(self, assignment):
        """The assignee's ack clock ran out: the row's own clock, moved."""
        self.conn.execute(
            "UPDATE spine.assignment_states SET assigned_at = now() - "
            "interval '40 minutes', ack_deadline = now() - interval "
            "'10 minutes' WHERE tenant_id = %s AND assignment_id = %s",
            (TENANT, assignment))

    def _deadlocks(self):
        with psycopg.connect(db_util.DSN, autocommit=True) as c:
            c.execute("SELECT pg_stat_clear_snapshot()")
            return c.execute(
                "SELECT deadlocks FROM pg_stat_database WHERE datname = "
                "current_database()").fetchone()[0]

    def _wait_blocked(self, waiter, blocker):
        """Confirms the waiter's OWN backend is blocked by the parked act's
        OWN backend. The parked act holds this state until released."""
        with psycopg.connect(db_util.DSN, autocommit=True) as w:
            end = time.monotonic() + 20
            while time.monotonic() < end:
                if w.execute("SELECT %s = ANY(pg_blocking_pids(%s))",
                             (blocker, waiter)).fetchone()[0]:
                    return
                time.sleep(0.05)
        self.fail(f"backend {waiter} was never blocked by {blocker}: the "
                  "interleaving was not forced and this proves nothing")

    def _wait_gone(self, pids):
        """The racing backends have exited, so their counters are flushed."""
        pids = [p for p in pids if p is not None]
        with psycopg.connect(db_util.DSN, autocommit=True) as w:
            end = time.monotonic() + 20
            while time.monotonic() < end:
                if not w.execute("SELECT count(*) FROM pg_stat_activity "
                                 "WHERE pid = ANY(%s)", (pids,)
                                 ).fetchone()[0]:
                    return
                time.sleep(0.05)
        self.fail(f"backends {pids} never exited")

    @staticmethod
    def _thread(fn):
        out = {}

        def run():
            try:
                out["r"] = fn()
            except BaseException as exc:  # reported, never swallowed
                out["error"] = exc
        t = threading.Thread(target=run)
        t.start()
        return t, out

    def _joined(self, t, out):
        t.join(60)
        self.assertFalse(t.is_alive(), "an act hung")
        if "error" in out:
            raise out["error"]
        return out["r"]

    # ── 1. BLOCKING: the press lands on a seat it was not aimed at ───────
    def test_a_PROXY_press_held_behind_a_REASSIGN_acknowledges_NOBODY_it_was_not_aimed_at(
            self):
        """Two dispatchers answer the same silent hand-off: D1 redirects
        Alice's assignment to Bob, D2 presses "acknowledge on her behalf" on
        the row her lane showed (Alice's). D1's reassignment is parked inside
        its transaction after it closed Alice's row; D2's press passes the
        route's live-row guard (Alice's row still reads `assigned`) and its
        store call is seen blocked by D1's backend. Then D1 commits.

        The press was aimed at Alice's assignment, which is now history: the
        route's own law ("the named row must BE the live row") says it is
        refused, 409, and Bob's fresh assignment stays owed, on the lane,
        with the card at `owner_assigned`. With the card lock taken FOR
        UPDATE the store waits behind the reassignment, re-reads under a
        fresh snapshot, and closes BOB's acknowledgment in D2's name, opens
        resolution, and answers 200 naming Alice's assignment as
        acknowledged."""
        from packages.spine.api import console_api
        from packages.spine.assign import store as store_mod
        self._signed_in()
        card = self._card()
        alice = self._assigned(card, ALICE)
        before = self._deadlocks()
        park = _Park()
        spy = _Spy(console_api.acknowledge_on_behalf)
        real_stage = store_mod._stage

        def stage(cur, tenant_id, card_id, literal, payload):
            real_stage(cur, tenant_id, card_id, literal, payload)
            if literal == "assign.reassigned":
                park.park(cur.connection)

        with mock.patch.object(store_mod, "_stage", stage), \
                mock.patch.object(console_api, "acknowledge_on_behalf", spy):
            try:
                rt, rout = self._thread(lambda: self._reassign(alice, BOB))
                self.assertTrue(park.reached.wait(30), "reassign never parked")
                pt, pout = self._thread(lambda: self._proxy(alice, by=D2))
                self.assertTrue(spy.entered.wait(30), "press never reached "
                                "the store")
                self._wait_blocked(spy.pid, park.pid)
            finally:
                park.release.set()
            moved = self._joined(rt, rout)
            pressed = self._joined(pt, pout)
        self.assertEqual(moved.status_code, 200, moved.text)
        bob = moved.json()["assignment_id"]
        self._wait_gone([park.pid, spy.pid])
        self.assertEqual(self._deadlocks(), before, "a deadlock was counted")
        self.assertEqual(
            pressed.status_code, 409,
            "D2 pressed on Alice's assignment and the act landed on another "
            f"seat's: {pressed.text}; Bob's row is now {self._row(bob)}, the "
            f"card {self._tuple(card)[:2]}, and the sealed acks "
            f"{[(lit, p.get('for'), p.get('by')) for lit, p in self._acks_staged(card)]}")
        self.assertEqual(self._row(bob), ("assigned", None, BOB),
                         "Bob's acknowledgment was closed by a press aimed "
                         "at Alice's assignment")
        self.assertEqual(self._acks_staged(card), [])
        self.assertEqual(self._tuple(card)[:2], ("active", "owner_assigned"))
        self.assertIn(bob, self._lane(D1),
                      "Bob's owed assignment left the lane: nobody will ask "
                      "him again")

    # ── 2. OPEN: the same fault when the reassignment lands first ────────
    @unittest.expectedFailure
    def test_OPEN_a_PROXY_press_overtaken_by_a_committed_REASSIGN_acknowledges_nobody_it_was_not_aimed_at(
            self):
        """EXPECTED_FAILURE: #TBD-ack-acts-on-the-live-row, the ack store keys its CAS on the CARD and the routes check the named row outside the store's lock, so a reassignment that commits between the route's live-row guard and the store's lock is answered by acknowledging the NEW seat's assignment (on main too, before this change; the change adds the opening of resolution to it).
        EXPECTED_FAILURE_PATH: packages/spine/assign/store.py
        EXPECTED_FAILURE_PATH: packages/spine/api/console_api.py

        Deterministic: the reassignment runs to its commit through its own
        route at the store's door, after the on-behalf route's guard."""
        from packages.spine.api import console_api
        self._signed_in()
        card = self._card()
        alice = self._assigned(card, ALICE)
        real = console_api.acknowledge_on_behalf
        box = {}

        def overtaken(conn, **kw):
            box["moved"] = self._reassign(alice, BOB)
            return real(conn, **kw)

        with mock.patch.object(console_api, "acknowledge_on_behalf",
                               overtaken):
            pressed = self._proxy(alice, by=D2)
        self.assertEqual(box["moved"].status_code, 200, box["moved"].text)
        bob = box["moved"].json()["assignment_id"]
        self.assertEqual(self._acks_staged(card), [],
                         f"the press for Alice answered {pressed.text}")
        self.assertEqual(self._row(bob), ("assigned", None, BOB))
        self.assertEqual(pressed.status_code, 409, pressed.text)

    @unittest.expectedFailure
    def test_OPEN_a_DIRECT_press_overtaken_by_a_committed_REASSIGN_never_mints_the_new_seats_statement(
            self):
        """EXPECTED_FAILURE: #TBD-ack-acts-on-the-live-row, Alice's own press on her assignment, overtaken by a reassignment to Bob that commits between the route's assignee guard and the store's lock, seals `assign.acknowledged` with BOB as its human actor: a statement Bob never made (on main, untouched by this change).
        EXPECTED_FAILURE_PATH: packages/spine/assign/store.py
        EXPECTED_FAILURE_PATH: packages/spine/api/console_api.py
        """
        from packages.spine.api import console_api
        self._signed_in()
        card = self._card()
        alice = self._assigned(card, ALICE)
        real = console_api.acknowledge_assignment
        box = {}

        def overtaken(conn, **kw):
            box["moved"] = self._reassign(alice, BOB)
            return real(conn, **kw)

        with mock.patch.object(console_api, "acknowledge_assignment",
                               overtaken):
            pressed = self._direct(alice, by=ALICE)
        self.assertEqual(box["moved"].status_code, 200, box["moved"].text)
        bob = box["moved"].json()["assignment_id"]
        self.assertEqual(
            [(lit, p["_actor"]["ref"]) for lit, p in self._acks_staged(card)],
            [], f"Alice's press answered {pressed.text}")
        self.assertEqual(self._row(bob), ("assigned", None, BOB))
        self.assertEqual(pressed.status_code, 409, pressed.text)

    # ── 3. two presses at once: one outcome, no deadlock counted ─────────
    def test_TWO_on_behalf_presses_at_once_are_ONE_200_ONE_409_and_ZERO_deadlocks(
            self):
        """D2's press is parked after its seal, under its card lock; D1's
        press is seen blocked by D2's own backend; then D2 commits. One 200,
        one 409 with the store's sentence, one seal, the card at
        `acknowledged`, and the database counts no deadlock."""
        from packages.spine.api import console_api
        from packages.spine.assign import store as store_mod
        self._signed_in()
        card = self._card()
        alice = self._assigned(card, ALICE)
        before = self._deadlocks()
        park = _Park()
        spy = _Spy(console_api.acknowledge_on_behalf, nth=2)
        real_stage = store_mod._stage

        def stage(cur, tenant_id, card_id, literal, payload):
            real_stage(cur, tenant_id, card_id, literal, payload)
            if literal == "assign.acknowledged_on_behalf":
                park.park(cur.connection)

        with mock.patch.object(store_mod, "_stage", stage), \
                mock.patch.object(console_api, "acknowledge_on_behalf", spy):
            try:
                ft, fout = self._thread(lambda: self._proxy(alice, by=D2))
                self.assertTrue(park.reached.wait(30))
                st, sout = self._thread(lambda: self._proxy(
                    alice, by=D1, reason="pressing it from the night desk"))
                self.assertTrue(spy.entered.wait(30))
                self._wait_blocked(spy.pid, park.pid)
            finally:
                park.release.set()
            first, second = self._joined(ft, fout), self._joined(st, sout)
        self._wait_gone([park.pid, spy.pid])
        self.assertEqual(self._deadlocks(), before,
                         f"deadlock counted: {first.text} | {second.text}")
        self.assertEqual((first.status_code, second.status_code), (200, 409),
                         f"{first.text} | {second.text}")
        self.assertIn("already acknowledged", second.json()["detail"])
        self.assertEqual(len(self._acks_staged(card)), 1)
        self.assertEqual(self._tuple(card)[:2], ("active", "acknowledged"))

    # ── 4. the work order's poll and the press, both orders ──────────────
    def test_the_POLL_and_the_PRESS_in_either_order_end_IN_PROGRESS_with_ZERO_deadlocks(
            self):
        """Their `in_progress` recorded by `record_poll` and the on-behalf
        press, each parked under its card lock while the other is seen
        blocked by it. Either order must end `(active, in_progress)`, the
        direct ack's ending, with one seal and no deadlock counted."""
        from packages.spine.api import console_api
        from packages.spine.assign import store as store_mod
        from packages.spine.workorder import store as wo_mod
        from packages.spine.workorder.contract import PollResult
        from packages.spine.workorder.store import OwnStore, draft_work_order
        self._signed_in()
        for order in ("poll first", "press first"):
            with self.subTest(order):
                card = self._card()
                wo, out = draft_work_order(self.conn, tenant_id=TENANT,
                                           card_id=card,
                                           port=OwnStore(self.conn, TENANT))
                alice = self._assigned(card, ALICE)
                before = self._deadlocks()
                park = _Park()
                spy = _Spy(console_api.acknowledge_on_behalf)
                poll_conn = self._tenant_conn()
                poll_pid = poll_conn.info.backend_pid

                def poll():
                    return wo_mod.record_poll(
                        poll_conn, tenant_id=TENANT, wo_id=wo,
                        result=PollResult(their_ref=out.their_ref,
                                          status="in_progress"))
                real_seal, real_stage = wo_mod._seal, store_mod._stage

                def seal(cur, tenant_id, card_id, literal, payload):
                    real_seal(cur, tenant_id, card_id, literal, payload)
                    if order == "poll first" and card_id == card:
                        park.park(cur.connection)

                def stage(cur, tenant_id, card_id, literal, payload):
                    real_stage(cur, tenant_id, card_id, literal, payload)
                    if (order == "press first" and literal ==
                            "assign.acknowledged_on_behalf"):
                        park.park(cur.connection)

                try:
                    with mock.patch.object(wo_mod, "_seal", seal), \
                            mock.patch.object(store_mod, "_stage", stage), \
                            mock.patch.object(console_api,
                                              "acknowledge_on_behalf", spy):
                        try:
                            if order == "poll first":
                                at, aout = self._thread(poll)
                                self.assertTrue(park.reached.wait(30))
                                bt, bout = self._thread(
                                    lambda: self._proxy(alice))
                                self.assertTrue(spy.entered.wait(30))
                                self._wait_blocked(spy.pid, park.pid)
                            else:
                                at, aout = self._thread(
                                    lambda: self._proxy(alice))
                                self.assertTrue(park.reached.wait(30))
                                bt, bout = self._thread(poll)
                                self._wait_blocked(poll_pid, park.pid)
                        finally:
                            park.release.set()
                        a, b = self._joined(at, aout), self._joined(bt, bout)
                finally:
                    poll_conn.close()
                pressed, polled = (b, a) if order == "poll first" else (a, b)
                self._wait_gone([spy.pid, poll_pid])
                self.assertEqual(self._deadlocks(), before)
                self.assertEqual(pressed.status_code, 200, pressed.text)
                self.assertEqual(polled, "status_synced")
                self.assertEqual(self._tuple(card)[:2],
                                 ("active", "in_progress"),
                                 f"{order}: the work never started")
                self.assertEqual(len(self._acks_staged(card)), 1)

    # ── 5. the escalation sweep, between its task and its card write ─────
    def test_the_SWEEP_parked_holding_the_card_KEY_SHARE_and_the_PRESS_end_with_ZERO_deadlocks(
            self):
        """Alice's clock ran out. The sweep's ack arm is parked after its
        task INSERT (whose foreign key holds the card FOR KEY SHARE) and
        before its own card UPDATE; the press, now FOR UPDATE, is seen
        blocked by it. Released, the sweep's upgrade must not wait behind
        the press, and the press then lands: 200, `acknowledged`, no
        deadlock counted."""
        from packages.spine import escalation
        from packages.spine.api import console_api
        self._signed_in()
        card = self._card()
        alice = self._assigned(card, ALICE)
        self._past_deadline(alice)
        before = self._deadlocks()
        park = _Park()
        spy = _Spy(console_api.acknowledge_on_behalf)
        real_open_task = escalation.open_task

        class Parked:
            def __init__(self, cur):
                self._cur = cur

            def __getattr__(self, name):
                return getattr(self._cur, name)

            def execute(self, sql, params=None):
                if (sql.startswith("UPDATE spine.cards SET stale_pending")
                        and params and str(params[1]) == card):
                    park.park(self._cur.connection)
                return self._cur.execute(sql, params)

        def open_task(cur, **kw):
            return real_open_task(Parked(cur), **kw)

        sweep_conn = self._tenant_conn()
        try:
            with mock.patch.object(escalation, "open_task", open_task), \
                    mock.patch.object(console_api, "acknowledge_on_behalf",
                                      spy):
                try:
                    wt, wout = self._thread(lambda: escalation.sweep_stale(
                        sweep_conn, tenant_id=TENANT))
                    self.assertTrue(park.reached.wait(30), "sweep never parked")
                    pt, pout = self._thread(lambda: self._proxy(alice))
                    self.assertTrue(spy.entered.wait(30))
                    self._wait_blocked(spy.pid, park.pid)
                finally:
                    park.release.set()
                swept = self._joined(wt, wout)
                pressed = self._joined(pt, pout)
        finally:
            sweep_conn.close()
        self._wait_gone([spy.pid, park.pid])
        self.assertEqual(self._deadlocks(), before)
        self.assertEqual(swept["ack_tasks"], 1)
        self.assertEqual(pressed.status_code, 200, pressed.text)
        self.assertEqual(self._tuple(card)[:2], ("active", "acknowledged"))

    @unittest.expectedFailure
    def test_OPEN_the_SWEEP_never_escalates_an_assignment_ALREADY_acknowledged_on_behalf(
            self):
        """EXPECTED_FAILURE: #TBD-ack-sweep-stale-read, the escalation sweep's ack arm reads `assigned` rows in one statement and opens each task later without re-reading the row under the card's lock, so an acknowledgment that commits in between is escalated as unanswered (on main too, for both kinds of ack; not touched by this change).
        EXPECTED_FAILURE_PATH: packages/spine/escalation.py

        The press is parked after its seal, holding the card; the sweep
        reads Alice's row as still `assigned`, and its task INSERT is seen
        blocked by the press. The press commits; the sweep must not then
        open an `assignment_ack` task, set `stale_pending` or seal
        `assign.stale_escalated` for an assignment that is acknowledged."""
        from packages.spine import escalation
        from packages.spine.assign import store as store_mod
        self._signed_in()
        card = self._card()
        alice = self._assigned(card, ALICE)
        self._past_deadline(alice)
        park = _Park()
        real_stage = store_mod._stage

        def stage(cur, tenant_id, card_id, literal, payload):
            real_stage(cur, tenant_id, card_id, literal, payload)
            if literal == "assign.acknowledged_on_behalf":
                park.park(cur.connection)

        sweep_conn = self._tenant_conn()
        sweep_pid = sweep_conn.info.backend_pid
        try:
            with mock.patch.object(store_mod, "_stage", stage):
                try:
                    pt, pout = self._thread(lambda: self._proxy(alice))
                    self.assertTrue(park.reached.wait(30))
                    wt, wout = self._thread(lambda: escalation.sweep_stale(
                        sweep_conn, tenant_id=TENANT))
                    self._wait_blocked(sweep_pid, park.pid)
                finally:
                    park.release.set()
                pressed = self._joined(pt, pout)
                self._joined(wt, wout)
        finally:
            sweep_conn.close()
        self.assertEqual(pressed.status_code, 200, pressed.text)
        self.assertEqual(self._row(alice)[0], "assignee_acknowledged")
        self.assertEqual(
            (self._open_tasks(card), self._tuple(card)[4],
             [lit for lit, _ in self._staged(card)
              if lit == "assign.stale_escalated"]),
            ([], False, []),
            "an acknowledged assignment was escalated as unanswered")

    # ── 6. a refusal at the END of the walk rolls back the whole act ─────
    def test_a_REFUSED_last_step_of_the_STATUS_FIRST_walk_rolls_back_EVERYTHING(
            self):
        """Our own close typed `done` came first, so the press walks three
        edges. The engine is made to refuse the LAST one, after
        `resolve_ack` and `resolve_start` were written in their savepoints:
        409, the row still `assigned` with no closer, no ack seal, the card
        back at `owner_assigned`."""
        from packages.spine.assign import store as store_mod
        from packages.spine.workorder.store import OwnStore, draft_work_order
        self._signed_in()
        card = self._card()
        wo, _ = draft_work_order(self.conn, tenant_id=TENANT, card_id=card,
                                 port=OwnStore(self.conn, TENANT))
        r = self.seat(D1).post(f"/api/console/work-orders/{wo}/close",
                               json={"cause": "done"})
        self.assertEqual(r.status_code, 200, r.text)
        alice = self._assigned(card, ALICE)
        real = store_mod.commit_action

        def refusing(conn, tenant_id, card_id, action_name, payload, **kw):
            if action_name == "resolve_work_done":
                kw["expect_resolve"] = "acknowledged"
            return real(conn, tenant_id, card_id, action_name, payload, **kw)

        with mock.patch.object(store_mod, "commit_action", refusing):
            pressed = self._proxy(alice)
        self.assertEqual(pressed.status_code, 409, pressed.text)
        self.assertIn("'resolve_work_done' expected", pressed.json()["detail"])
        self.assertEqual(self._row(alice), ("assigned", None, ALICE))
        self.assertEqual(self._acks_staged(card), [])
        self.assertEqual(self._tuple(card)[:2], ("active", "owner_assigned"))
        pressed = self._proxy(alice)
        self.assertEqual(pressed.status_code, 200, pressed.text)
        self.assertEqual(self._tuple(card)[:2], ("active", "work_done"))

    # ── 7. attribution across the journey that follows ──────────────────
    def test_through_the_JOURNEY_the_ledger_names_the_absent_assignee_as_actor_of_NOTHING(
            self):
        """Assign, acknowledge on her behalf, their `in_progress`, our close
        typed `done`, fold: the card reaches `work_done`, and the console
        ledger names Alice as the actor of no entry, carries no
        `assign.acknowledged`, names D2 for the on-behalf act and walks
        with zero breaks."""
        from packages.spine.workorder.contract import PollResult
        from packages.spine.workorder.store import (OwnStore,
                                                    draft_work_order,
                                                    record_poll)
        self._signed_in()
        card = self._card()
        wo, out = draft_work_order(self.conn, tenant_id=TENANT, card_id=card,
                                   port=OwnStore(self.conn, TENANT))
        alice = self._assigned(card, ALICE)
        self.assertEqual(self._proxy(alice, by=D2).status_code, 200)
        self.assertEqual(record_poll(
            self.conn, tenant_id=TENANT, wo_id=wo,
            result=PollResult(their_ref=out.their_ref,
                              status="in_progress")), "status_synced")
        r = self.seat(D1).post(f"/api/console/work-orders/{wo}/close",
                               json={"cause": "done"})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(self._tuple(card)[:2], ("active", "work_done"))
        fold_staging(self.conn, tenant_id=TENANT)
        r = self.seat(D1).get(f"/api/console/cards/{card}/ledger")
        self.assertEqual(r.status_code, 200, r.text)
        ledger = r.json()
        entries = [(e["literal"], e["actor_type"], e["actor_ref"])
                   for e in ledger["entries"]]
        self.assertEqual(ledger["chain"]["breaks"], 0,
                         ledger["chain"]["first_break"])
        self.assertNotIn(ALICE, [ref for _, _, ref in entries], entries)
        self.assertNotIn("assign.acknowledged",
                         [lit for lit, _, _ in entries], entries)
        self.assertIn(("assign.acknowledged_on_behalf", "human", D2), entries)

    def test_the_ASSIGNEE_pressing_ON_BEHALF_of_herself_opens_resolution_in_HER_name_only(
            self):
        """Any witnessed seat may drive the on-behalf route, the assignee's
        own included (the route's docstring). Twin cards: Alice's own ack,
        and Alice's on-behalf press for herself. The tuples are equal, and
        the on-behalf seal names Alice as `for`, `by` and actor, never
        borrowing the direct ack's `assign.acknowledged`."""
        self._signed_in()
        direct_card, proxy_card = self._card(), self._card()
        direct = self._assigned(direct_card, ALICE)
        proxy = self._assigned(proxy_card, ALICE)
        self.assertEqual(self._direct(direct).status_code, 200)
        r = self._proxy(proxy, by=ALICE, reason="answering from my own seat")
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(self._tuple(proxy_card), self._tuple(direct_card))
        self.assertEqual(self._tuple(proxy_card)[:2], ("active", "acknowledged"))
        acks = self._acks_staged(proxy_card)
        self.assertEqual(
            [(lit, p["for"], p["by"], p["_actor"]) for lit, p in acks],
            [("assign.acknowledged_on_behalf", ALICE, ALICE,
              {"type": "human", "ref": ALICE})])

    # ── 8. the declared limit: the same on both paths ────────────────────
    def test_the_DECLARED_LIMIT_after_either_ack_the_sweep_opens_the_SAME_tasks(
            self):
        """The maker's limit: an acknowledged card that stalls has no
        escalation clock. Held to equality, never to absence: twin cards,
        one acknowledged by Alice, one on her behalf; both clocks run out;
        one sweep. Each card carries the same open tasks."""
        from packages.spine import escalation
        self._signed_in()
        endings = {}
        for kind in ("direct", "proxy"):
            card = self._card()
            alice = self._assigned(card, ALICE)
            press = self._direct if kind == "direct" else self._proxy
            self.assertEqual(press(alice).status_code, 200)
            self.conn.execute(
                "UPDATE spine.assignment_states SET ack_deadline = now() - "
                "interval '10 minutes', assigned_at = now() - interval "
                "'40 minutes', acknowledged_at = now() - interval "
                "'20 minutes' WHERE tenant_id = %s AND assignment_id = %s",
                (TENANT, alice))
            endings[kind] = card
        sweep_conn = self._tenant_conn()
        try:
            escalation.sweep_stale(sweep_conn, tenant_id=TENANT)
        finally:
            sweep_conn.close()
        self.assertEqual(self._open_tasks(endings["proxy"]),
                         self._open_tasks(endings["direct"]))
        self.assertEqual(self._tuple(endings["proxy"]),
                         self._tuple(endings["direct"]))


if __name__ == "__main__":
    unittest.main()
