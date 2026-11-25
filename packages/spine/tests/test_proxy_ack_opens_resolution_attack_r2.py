"""THE KEYED ACKNOWLEDGMENT, ATTACKED (#846 round two, #487 and #849).

Round two's cure makes both acknowledgments write only the assignment the
press NAMED (`assign/store.py::_ACK_THE_NAMED_ROW`), under the card lock each
takes FOR UPDATE. These witnesses drive the console's public routes under
signed-in seats on a real PostgreSQL and put each press beside the acts that
take the same card:
  1. a reassignment parked at each of its points, with a press on either path
     behind it;
  2. a press parked under its own lock, with a reassignment behind it;
  3. the committed window (#849) with the route's clock read AFTER the
     reassignment landed, so the schema's clock CHECK cannot mask a
     misdirected write (round one's #849 fixtures read the clock first, and
     on the uncured store they failed with a 500, not with the misdirected
     seal);
  4. every refusal the two routes give, read for its truth, with nothing
     written;
  5. an overlay engaging through the statespec's engine, either order;
  6. a named human answering the escalation clock, at three points.

HOW A RACE IS HELD (as round one). One act is parked on an Event at a named
point inside its own transaction and stays parked until released; the bounded
look at `pg_blocking_pids` only confirms that the other act's OWN backend is
blocked by the parked act's OWN backend. Where an act must NOT be blocked, its
thread is joined while the other stays parked. Deadlocks are read from
`pg_stat_database.deadlocks` after the racing backends exited.

The campus is this file's own (`...0000000487a2`), with a rival campus
(`...0000000487a3`); every seat is fictional.
"""
import os
import pathlib
import sys
import threading
import time
import unittest
import uuid
from datetime import datetime as _real_datetime
from datetime import timedelta, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.tests import db_util  # noqa: E402

TENANT = "00000000-0000-4000-8000-0000000487a2"
RIVAL = "00000000-0000-4000-8000-0000000487a3"
PW = "meridian-sandbox"
D1 = "dispatch-achebe"     # redirects the unanswered hand-off
D2 = "dispatch-moreau"     # presses on the absent seat's behalf
ALICE = "facilities-day-a"
BOB = "facilities-night-b"
ON_BEHALF = "/api/console/assignments/{}/acknowledge-on-behalf"
DIRECT = "/api/console/assignments/{}/acknowledge"
REASSIGN = "/api/console/assignments/{}/reassign"
NOT_LIVE = "not the card's live one"
ALREADY = "already acknowledged"


class _Park:
    """Parks the FIRST arrival at a named point until `release` is set."""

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
    """Records the backend of the first entry into a wrapped store call."""

    def __init__(self, real):
        self.real = real
        self.entered = threading.Event()
        self.pid = None

    def __call__(self, conn, **kw):
        if self.pid is None:
            self.pid = conn.info.backend_pid
            self.entered.set()
        return self.real(conn, **kw)


class _ParkingCursor:
    """A cursor that parks right after a statement `when` names."""

    def __init__(self, cur, when, park):
        self._cur, self._when, self._park = cur, when, park

    def __enter__(self):
        self._cur.__enter__()
        return self

    def __exit__(self, *exc):
        return self._cur.__exit__(*exc)

    def __getattr__(self, name):
        return getattr(self._cur, name)

    def execute(self, sql, params=None):
        out = self._cur.execute(sql, params)
        if self._when(sql):
            self._park.park(self._cur.connection)
        return out


class _ParkingConn:
    def __init__(self, conn, when, park):
        self._conn, self._when, self._park = conn, when, park

    def __getattr__(self, name):
        return getattr(self._conn, name)

    def cursor(self, *a, **kw):
        return _ParkingCursor(self._conn.cursor(*a, **kw), self._when,
                              self._park)


class ProxyAckAttackR2(unittest.TestCase):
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
            for tenant, slug in ((TENANT, "keyed-ack-attack"),
                                 (RIVAL, "keyed-ack-rival")):
                cur.execute(
                    "INSERT INTO spine.tenants (tenant_id, slug, "
                    "display_name, synthetic) VALUES (%s,%s,%s,true)",
                    (tenant, slug, slug.replace("-", " ").title()))
            cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                        (RIVAL,))
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base, resolve, protect, "
                "overlay) VALUES (%s,'active','owner_assigned',"
                "'impact_assessing','none') RETURNING card_id", (RIVAL,))
            cls.rival_card = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.assignment_states (tenant_id, card_id, "
                "state, assignee_ref, assigned_by, assigned_at, ack_deadline, "
                "updated_at) VALUES (%s,%s,'assigned',%s,%s,now(),"
                "now() + interval '30 minutes', now()) "
                "RETURNING assignment_id",
                (RIVAL, cls.rival_card, ALICE, D1))
            cls.rival_assignment = str(cur.fetchone()[0])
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
        return str(self.conn.execute(
            "INSERT INTO spine.cards (tenant_id, base, resolve, protect, "
            "overlay) VALUES (%s,'active','owner_assigned',"
            "'impact_assessing','none') RETURNING card_id",
            (TENANT,)).fetchone()[0])

    def _assigned(self, card, to=ALICE):
        r = self.seat(D1).post(f"/api/console/cards/{card}/assign",
                               json={"assignee_ref": to, "ack_minutes": 30})
        self.assertEqual(r.status_code, 200, r.text)
        return r.json()["assignment_id"]

    def _proxy(self, assignment, by=D2):
        return self.seat(by).post(ON_BEHALF.format(assignment), json={
            "reason": "the day seat radioed from the boiler room"})

    def _direct(self, assignment, by=ALICE):
        return self.seat(by).post(DIRECT.format(assignment), json={})

    def _press(self, path):
        return {"direct": lambda a: self._direct(a),
                "proxy": lambda a: self._proxy(a)}[path]

    def _closer(self, path):
        return ALICE if path == "direct" else D2

    def _literal(self, path):
        return ("assign.acknowledged" if path == "direct"
                else "assign.acknowledged_on_behalf")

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
            "spine.assignment_states WHERE assignment_id = %s",
            (assignment,)).fetchone()

    def _rows(self, card):
        return self.conn.execute(
            "SELECT assignee_ref, state, acknowledged_by FROM "
            "spine.assignment_states WHERE tenant_id = %s AND card_id = %s "
            "ORDER BY assignment_id", (TENANT, card)).fetchall()

    def _staged(self, card):
        return self.conn.execute(
            "SELECT literal, payload FROM spine.event_staging WHERE "
            "tenant_id = %s AND card_id = %s ORDER BY created_at, "
            "staging_seq", (TENANT, card)).fetchall()

    def _acks_staged(self, card):
        return [(lit, p["_actor"]["ref"]) for lit, p in self._staged(card)
                if lit in ("assign.acknowledged",
                           "assign.acknowledged_on_behalf")]

    def _lane(self):
        r = self.seat(D1).get("/api/console/dispatch")
        self.assertEqual(r.status_code, 200, r.text)
        return [a["assignment_id"] for a in r.json()["assignments"]]

    def _past_deadline(self, assignment):
        self.conn.execute(
            "UPDATE spine.assignment_states SET assigned_at = now() - "
            "interval '40 minutes', ack_deadline = now() - interval "
            "'10 minutes' WHERE assignment_id = %s", (assignment,))

    def _deadlocks(self):
        with psycopg.connect(db_util.DSN, autocommit=True) as c:
            c.execute("SELECT pg_stat_clear_snapshot()")
            return c.execute(
                "SELECT deadlocks FROM pg_stat_database WHERE datname = "
                "current_database()").fetchone()[0]

    def _wait_blocked(self, waiter, blocker):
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

    def _joined(self, t, out, within=60):
        t.join(within)
        self.assertFalse(t.is_alive(), "an act hung")
        if "error" in out:
            raise out["error"]
        return out["r"]

    # ── 1. the reassignment parked at each point, a press behind it ──────
    def test_a_REASSIGN_parked_at_EACH_point_and_a_press_on_EITHER_path_behind_it_writes_NOTHING(
            self):
        """D1's reassignment of Alice's assignment to Bob is parked at one
        of four points inside its transaction; a press on Alice's row (her
        own, or D2's on her behalf) passes the route's guard and is seen
        blocked by D1's backend; D1 commits. Each press must answer 409 with
        the route family's not-the-live-one sentence, Bob's row stays
        `assigned` with no closer, nothing is sealed, the card stays at
        `owner_assigned`, Bob stays on the lane, and no deadlock is
        counted."""
        from packages.spine.api import console_api
        from packages.spine.assign import store as store_mod
        real_stage = store_mod._stage
        real_exists = store_mod._require_operator_exists
        points = (
            "after its card lock, before it closes the named row",
            "after it closes the named row and seals that",
            "after it mints the new row, before that row's seal",
            "after its last seal, before its commit",
        )
        fns = {"direct": "acknowledge_assignment",
               "proxy": "acknowledge_on_behalf"}
        self._signed_in()
        for point in points:
            for path in ("direct", "proxy"):
                with self.subTest(point=point, path=path):
                    card = self._card()
                    alice = self._assigned(card, ALICE)
                    before = self._deadlocks()
                    park = _Park()
                    fn = fns[path]
                    spy = _Spy(getattr(console_api, fn))

                    def exists(cur, tenant_id, ref, _p=park, _pt=point):
                        real_exists(cur, tenant_id, ref)
                        if _pt == points[0]:
                            _p.park(cur.connection)

                    def stage(cur, tenant_id, card_id, literal, payload,
                              _p=park, _pt=point):
                        if (_pt == points[2]
                                and literal == "assign.assigned"):
                            _p.park(cur.connection)
                        real_stage(cur, tenant_id, card_id, literal, payload)
                        if ((_pt == points[1]
                             and literal == "assign.reassigned")
                                or (_pt == points[3]
                                    and literal == "assign.assigned")):
                            _p.park(cur.connection)

                    with mock.patch.object(store_mod, "_stage", stage), \
                            mock.patch.object(store_mod,
                                              "_require_operator_exists",
                                              exists), \
                            mock.patch.object(console_api, fn, spy):
                        try:
                            rt, rout = self._thread(
                                lambda: self._reassign(alice, BOB))
                            self.assertTrue(park.reached.wait(30),
                                            "the reassignment never parked")
                            pt, pout = self._thread(
                                lambda: self._press(path)(alice))
                            self.assertTrue(spy.entered.wait(30),
                                            "the press never reached the "
                                            "store")
                            self._wait_blocked(spy.pid, park.pid)
                        finally:
                            park.release.set()
                        moved = self._joined(rt, rout)
                        pressed = self._joined(pt, pout)
                    self.assertEqual(moved.status_code, 200, moved.text)
                    bob = moved.json()["assignment_id"]
                    self._wait_gone([park.pid, spy.pid])
                    self.assertEqual(self._deadlocks(), before,
                                     "a deadlock was counted")
                    self.assertEqual(
                        pressed.status_code, 409,
                        f"the press on Alice's row landed: {pressed.text}; "
                        f"rows {self._rows(card)}, acks "
                        f"{self._acks_staged(card)}")
                    self.assertIn(NOT_LIVE, pressed.json()["detail"])
                    self.assertEqual(self._row(bob), ("assigned", None, BOB))
                    self.assertEqual(self._acks_staged(card), [])
                    self.assertEqual(self._tuple(card)[:2],
                                     ("active", "owner_assigned"))
                    self.assertIn(bob, self._lane())

    # ── 2. the press parked under its lock, a reassignment behind it ─────
    def test_a_PRESS_parked_under_its_lock_and_a_REASSIGN_behind_it_land_ONE_act_each_truly(
            self):
        """The press (Alice's own, or D2's for her) is parked under its
        FOR UPDATE card lock, either before its write or after its seal;
        D1's reassignment of the same row is seen blocked by it; the press
        commits. The press lands on Alice's row with its own closer; the
        reassignment is refused with its own ACKNOWLEDGED sentence and mints
        no row for Bob; one seal; the card opens resolution; no deadlock."""
        from packages.spine.api import console_api
        from packages.spine.assign import store as store_mod
        real_stage = store_mod._stage
        real_refuse = store_mod._refuse_a_terminal_card
        self._signed_in()
        for point in ("after its card lock, before its write",
                      "after its seal"):
            for path in ("direct", "proxy"):
                with self.subTest(point=point, path=path):
                    card = self._card()
                    alice = self._assigned(card, ALICE)
                    before = self._deadlocks()
                    park = _Park()
                    spy = _Spy(console_api.reassign)

                    def refuse(cur, tenant_id, card_id, act, *,
                               lock="FOR SHARE", _p=park, _pt=point):
                        out = real_refuse(cur, tenant_id, card_id, act,
                                          lock=lock)
                        if _pt.startswith("after its card") and \
                                lock == "FOR UPDATE":
                            _p.park(cur.connection)
                        return out

                    def stage(cur, tenant_id, card_id, literal, payload,
                              _p=park, _pt=point, _lit=self._literal(path)):
                        real_stage(cur, tenant_id, card_id, literal, payload)
                        if _pt == "after its seal" and literal == _lit:
                            _p.park(cur.connection)

                    with mock.patch.object(store_mod, "_stage", stage), \
                            mock.patch.object(store_mod,
                                              "_refuse_a_terminal_card",
                                              refuse), \
                            mock.patch.object(console_api, "reassign", spy):
                        try:
                            pt, pout = self._thread(
                                lambda: self._press(path)(alice))
                            self.assertTrue(park.reached.wait(30),
                                            "the press never parked")
                            rt, rout = self._thread(
                                lambda: self._reassign(alice, BOB))
                            self.assertTrue(spy.entered.wait(30))
                            self._wait_blocked(spy.pid, park.pid)
                        finally:
                            park.release.set()
                        pressed = self._joined(pt, pout)
                        moved = self._joined(rt, rout)
                    self._wait_gone([park.pid, spy.pid])
                    self.assertEqual(self._deadlocks(), before)
                    self.assertEqual(pressed.status_code, 200, pressed.text)
                    self.assertEqual(moved.status_code, 409, moved.text)
                    self.assertIn("ACKNOWLEDGED", moved.json()["detail"])
                    self.assertEqual(
                        self._rows(card),
                        [(ALICE, "assignee_acknowledged",
                          self._closer(path))])
                    self.assertEqual(self._acks_staged(card),
                                     [(self._literal(path),
                                       self._closer(path))])
                    self.assertEqual(self._tuple(card)[:2],
                                     ("active", "acknowledged"))

    # ── 3. the committed window, the route's clock read after it ─────────
    def test_the_COMMITTED_window_with_the_routes_clock_read_AFTER_the_reassign_writes_NOTHING_on_EITHER_path(
            self):
        """#849, without the clock mask. D1's reassignment runs to its
        commit through its own route at the moment the press's route reads
        its clock: after the route's guard read Alice's row as `assigned`,
        before the store's lock. The press's clock is then later than Bob's
        assignment, so 0049's clock CHECK cannot refuse a misdirected write
        and only the keyed write can. Each press: 409, not-the-live-one,
        Bob's row `assigned` with no closer, nothing sealed, the card at
        `owner_assigned`."""
        from packages.spine.api import console_api
        self._signed_in()
        for path in ("direct", "proxy"):
            with self.subTest(path=path):
                card = self._card()
                alice = self._assigned(card, ALICE)
                box = {"fired": False}
                test = self

                class _Clock(_real_datetime):
                    @classmethod
                    def now(cls, tz=None):
                        if not box["fired"]:
                            box["fired"] = True
                            box["moved"] = test._reassign(alice, BOB)
                        return _real_datetime.now(tz)

                with mock.patch.object(console_api, "datetime", _Clock):
                    pressed = self._press(path)(alice)
                self.assertTrue(box["fired"], "the route read no clock")
                self.assertEqual(box["moved"].status_code, 200,
                                 box["moved"].text)
                bob = box["moved"].json()["assignment_id"]
                self.assertEqual(
                    (pressed.status_code, self._acks_staged(card)),
                    (409, []),
                    f"the press on Alice's row answered {pressed.text}; "
                    f"rows {self._rows(card)}")
                self.assertIn(NOT_LIVE, pressed.json()["detail"])
                self.assertEqual(self._row(bob), ("assigned", None, BOB))
                self.assertEqual(self._tuple(card)[:2],
                                 ("active", "owner_assigned"))

    # ── 4. every refusal, read for its truth ─────────────────────────────
    def test_every_REFUSAL_through_the_two_routes_is_TRUE_and_writes_NOTHING(
            self):
        """Each case on its own card, pressed through the public routes:
          * the named row was reassigned (sequentially): 409, not the live
            one, on both paths;
          * already acknowledged: the dispatcher's retry after a lost reply,
            the assignee after the dispatcher, the dispatcher after the
            assignee: 409, "already acknowledged";
          * an id that never existed, and another campus's assignment: the
            flat 404 on both paths, the rival row untouched;
          * a 0007 `unassigned` row: the on-behalf press is 409 "nobody
            currently holds it"; the assignee's route answers 403 (the row
            names no assignee).
        After each, the card's rows, seals and tuple are as before the
        refused press."""
        from packages.spine.api import console_api
        self._signed_in()
        flat = console_api._FLAT_MISS_ASSIGNMENT

        def snapshot(card):
            return (self._rows(card), [lit for lit, _ in self._staged(card)],
                    self._tuple(card))

        def reassigned(path):
            card = self._card()
            alice = self._assigned(card, ALICE)
            self.assertEqual(self._reassign(alice).status_code, 200)
            return card, alice, (409, NOT_LIVE)

        def retried(path):
            """`path` names who acknowledged first, then who presses."""
            card = self._card()
            alice = self._assigned(card, ALICE)
            first = (self._direct(alice) if path.startswith("direct first")
                     else self._proxy(alice))
            self.assertEqual(first.status_code, 200, first.text)
            return card, alice, (409, ALREADY)

        def unassigned(path):
            card = self._card()
            row = str(self.conn.execute(
                "INSERT INTO spine.assignment_states (tenant_id, card_id) "
                "VALUES (%s, %s) RETURNING assignment_id",
                (TENANT, card)).fetchone()[0])
            return card, row, ((409, "nobody currently holds it")
                               if path == "proxy" else (403, "another seat"))

        cases = (
            ("reassigned", "direct", reassigned, self._direct),
            ("reassigned", "proxy", reassigned, self._proxy),
            ("retry after a lost reply", "proxy first, proxy again",
             retried, self._proxy),
            ("the assignee after the dispatcher", "proxy first, then direct",
             retried, self._direct),
            ("the dispatcher after the assignee", "direct first, then proxy",
             retried, self._proxy),
            ("unassigned 0007 row", "proxy", unassigned, self._proxy),
            ("unassigned 0007 row", "direct", unassigned, self._direct),
        )
        for what, path, setup, press in cases:
            with self.subTest(what=what, path=path):
                card, named, (code, words) = setup(path)
                was = snapshot(card)
                r = press(named)
                self.assertEqual(r.status_code, code, r.text)
                self.assertIn(words, r.json()["detail"])
                self.assertEqual(snapshot(card), was,
                                 f"{what}: a refused press wrote")
        rival_was = self.conn.execute(
            "SELECT state, acknowledged_by, acknowledged_at FROM "
            "spine.assignment_states WHERE assignment_id = %s",
            (self.rival_assignment,)).fetchone()
        for what, named in (("never existed", str(uuid.uuid4())),
                            ("another campus's", self.rival_assignment)):
            for path, press in (("direct", self._direct),
                                ("proxy", self._proxy)):
                with self.subTest(what=what, path=path):
                    r = press(named)
                    self.assertEqual((r.status_code, r.json()["detail"]),
                                     (404, flat))
        self.assertEqual(self.conn.execute(
            "SELECT state, acknowledged_by, acknowledged_at FROM "
            "spine.assignment_states WHERE assignment_id = %s",
            (self.rival_assignment,)).fetchone(), rival_was)
        self.assertEqual(self.conn.execute(
            "SELECT count(*) FROM spine.event_staging WHERE card_id = %s",
            (self.rival_card,)).fetchone()[0], 0)

    # ── 5. an overlay engaging beside the press, either order ────────────
    def test_an_OVERLAY_engaging_and_the_PRESS_in_either_order_end_ENGAGED_and_ACKNOWLEDGED_with_ZERO_deadlocks(
            self):
        """The tripwire's road onto a live card is the statespec's engine
        (`commit_action(..., "overlay_engage", ...)`), which locks the card
        FOR NO KEY UPDATE first. Either it is parked after its lock and the
        on-behalf press is seen blocked by it, or the press is parked after
        its seal and the engine is seen blocked by it. Both orders end
        `(active, acknowledged, impact_assessing, engaged)`, with no
        deadlock counted."""
        from packages.spine.api import console_api
        from packages.spine.assign import store as store_mod
        from packages.spine.route import apply as apply_mod
        real_guard = apply_mod._guard_and_effect
        real_stage = store_mod._stage
        self._signed_in()
        for order in ("overlay first", "press first"):
            with self.subTest(order):
                card = self._card()
                alice = self._assigned(card, ALICE)
                before = self._deadlocks()
                park = _Park()
                spy = _Spy(console_api.acknowledge_on_behalf)
                engine = self._tenant_conn()
                engine_pid = engine.info.backend_pid

                def guard(action_name, before_state, belt=None, _p=park,
                          _o=order):
                    if _o == "overlay first" and \
                            action_name == "overlay_engage":
                        _p.park(engine)
                    return real_guard(action_name, before_state, belt)

                def stage(cur, tenant_id, card_id, literal, payload,
                          _p=park, _o=order):
                    real_stage(cur, tenant_id, card_id, literal, payload)
                    if _o == "press first" and \
                            literal == "assign.acknowledged_on_behalf":
                        _p.park(cur.connection)

                def engage():
                    return apply_mod.commit_action(
                        engine, TENANT, card, "overlay_engage",
                        {"reason": "a second report named smoke on site",
                         "_actor": {"type": "system_job",
                                    "ref": "attack.r2.tripwire"}})

                try:
                    with mock.patch.object(apply_mod, "_guard_and_effect",
                                           guard), \
                            mock.patch.object(store_mod, "_stage", stage), \
                            mock.patch.object(console_api,
                                              "acknowledge_on_behalf", spy):
                        try:
                            if order == "overlay first":
                                at, aout = self._thread(engage)
                                self.assertTrue(park.reached.wait(30))
                                bt, bout = self._thread(
                                    lambda: self._proxy(alice))
                                self.assertTrue(spy.entered.wait(30))
                                self._wait_blocked(spy.pid, engine_pid)
                            else:
                                at, aout = self._thread(
                                    lambda: self._proxy(alice))
                                self.assertTrue(park.reached.wait(30))
                                bt, bout = self._thread(engage)
                                self._wait_blocked(engine_pid, park.pid)
                        finally:
                            park.release.set()
                        a, b = self._joined(at, aout), self._joined(bt, bout)
                finally:
                    engine.close()
                pressed = b if order == "overlay first" else a
                self._wait_gone([spy.pid, engine_pid])
                self.assertEqual(self._deadlocks(), before)
                self.assertEqual(pressed.status_code, 200, pressed.text)
                self.assertEqual(self._tuple(card)[:4],
                                 ("active", "acknowledged",
                                  "impact_assessing", "engaged"))

    # ── 6. a named human answering the clock beside the press ────────────
    def test_RESOLVE_STALE_TASK_beside_the_PRESS_at_three_points_both_land_with_ZERO_deadlocks(
            self):
        """Alice's clock ran out and the sweep opened an `assignment_ack`
        task. D1 answers it through `/api/console/stale/{id}/resolve` while
        D2 presses on Alice's behalf:
          * the answer parked after its task UPDATE, before its card UPDATE:
            the press must not wait on it at all (joined while parked);
          * the answer parked after its card UPDATE: the press is seen
            blocked by it;
          * the press parked after its seal: the answer's card UPDATE is
            seen blocked by it.
        Each: both 200, the task answered, `stale_pending` false, the card
        `acknowledged`, no deadlock counted."""
        from packages.spine import escalation
        from packages.spine.api import console_api
        from packages.spine.assign import store as store_mod
        real_stage = store_mod._stage
        real_resolve = console_api.resolve_stale_task
        self._signed_in()
        points = ("answer parked after its task UPDATE",
                  "answer parked after its card UPDATE",
                  "press parked after its seal")
        for point in points:
            with self.subTest(point):
                card = self._card()
                alice = self._assigned(card, ALICE)
                self._past_deadline(alice)
                sweeper = self._tenant_conn()
                try:
                    escalation.sweep_stale(sweeper, tenant_id=TENANT)
                finally:
                    sweeper.close()
                task = str(self.conn.execute(
                    "SELECT task_id FROM spine.escalation_tasks WHERE "
                    "card_id = %s AND kind = 'assignment_ack' AND "
                    "resolved_at IS NULL", (card,)).fetchone()[0])
                before = self._deadlocks()
                park = _Park()
                spy = _Spy(console_api.acknowledge_on_behalf)
                box = {"entered": threading.Event()}

                def when(sql, _pt=point):
                    return ((_pt == points[0] and sql.startswith(
                        "UPDATE spine.escalation_tasks"))
                        or (_pt == points[1] and sql.startswith(
                            "UPDATE spine.cards c SET stale_pending")))

                def resolve(conn, _box=box, _when=when, _p=park, **kw):
                    _box["pid"] = conn.info.backend_pid
                    _box["entered"].set()
                    return real_resolve(_ParkingConn(conn, _when, _p), **kw)

                def stage(cur, tenant_id, card_id, literal, payload,
                          _p=park, _pt=point):
                    real_stage(cur, tenant_id, card_id, literal, payload)
                    if _pt == points[2] and \
                            literal == "assign.acknowledged_on_behalf":
                        _p.park(cur.connection)

                def answer():
                    return self.seat(D1).post(
                        f"/api/console/stale/{task}/resolve",
                        json={"reason": "the dispatcher reached the day "
                                        "seat by radio"})

                with mock.patch.object(console_api, "resolve_stale_task",
                                       resolve), \
                        mock.patch.object(store_mod, "_stage", stage), \
                        mock.patch.object(console_api,
                                          "acknowledge_on_behalf", spy):
                    try:
                        if point == points[2]:
                            pt, pout = self._thread(lambda: self._proxy(alice))
                            self.assertTrue(park.reached.wait(30))
                            at, aout = self._thread(answer)
                            self.assertTrue(box["entered"].wait(30),
                                            "the answer never reached its "
                                            "store")
                            self._wait_blocked(box["pid"], park.pid)
                        else:
                            at, aout = self._thread(answer)
                            self.assertTrue(park.reached.wait(30))
                            pt, pout = self._thread(lambda: self._proxy(alice))
                            self.assertTrue(spy.entered.wait(30))
                            if point == points[0]:
                                pt.join(30)
                                self.assertFalse(
                                    pt.is_alive(),
                                    "the press waited on an answer that "
                                    "holds only the task row")
                            else:
                                self._wait_blocked(spy.pid, park.pid)
                    finally:
                        park.release.set()
                    answered = self._joined(at, aout)
                    pressed = self._joined(pt, pout)
                self._wait_gone([box.get("pid"), spy.pid])
                self.assertEqual(self._deadlocks(), before)
                self.assertEqual(answered.status_code, 200, answered.text)
                self.assertEqual(pressed.status_code, 200, pressed.text)
                self.assertEqual(self._tuple(card)[:2],
                                 ("active", "acknowledged"))
                self.assertFalse(self._tuple(card)[4],
                                 "stale_pending stayed set after its last "
                                 "task was answered")


if __name__ == "__main__":
    unittest.main()
