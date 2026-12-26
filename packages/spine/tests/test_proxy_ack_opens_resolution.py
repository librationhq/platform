"""A PROXY ACKNOWLEDGMENT OPENS RESOLUTION, ONCE, IN THE DISPATCHER'S NAME (#487).

Ruling 5 of 2026-09-02 (F-007 (A)): *"a proxy acknowledgment OPENS the
resolve track; the on-behalf close fires `resolve_ack` exactly as the
assignee's own ack does; attribution stays the dispatcher's per 0122's
seal."* As found, `assign/store.py::acknowledge_on_behalf` moved the
assignment row and sealed the dispatcher's act but never took the card's
resolve edge, so a card acknowledged on behalf sat at
`(active, owner_assigned)` for good: the assignee's own ack could no longer
match, the work-order walk could not start, and no escalation clock ran.

Every witness here drives the public entry,
`POST /api/console/assignments/{id}/acknowledge-on-behalf`, under a
dispatcher's own signed-in session, and reads the receiving side: the
route's answer, the dispatcher's and the assignee's lane, the card's
tuple, the staged seals, and the sealed chain as the console ledger
serves it. The direct ack (`…/acknowledge`, the assignee's own session)
is the reference each proxy case is held equal to.

The failure modes these witness, named before they were written:
  F1 the proxy ack leaves the card at `owner_assigned`;
  F2 the step or the ack taken twice (in sequence, or two presses at once);
  F3 the step taken outside the lock the direct path holds (a FOR SHARE
     opening read upgraded inside the act deadlocks a sibling press);
  F4 the dispatcher's attribution lost or replaced in the sealed chain;
  F5 a terminal, pre-track, already-moved or held card;
  F6 a refused resolve step leaving the acknowledgment half-written;
  F7 the status-first walk skipped or run where it must not be, and the
     work-order walk unable to proceed afterwards.

Round two (#846's review, round one): both acks keyed their write on the
CARD, so a reassignment landing between the route's guard and the store's
lock was answered by acknowledging the NEW seat's assignment. The store now
writes only the assignment the press NAMED, under the card lock:
  G1 a press held behind an in-flight reassignment writes nothing, on
     either path, and answers the route's own not-the-live-one sentence;
  G3 the store refuses an assignment of another card or another campus;
  G10 the store refuses an ack that names no assignment, on either path.
(G2, the committed-reassign window, is the reviewer's module's.)

HOW A RACE IS HELD (round two, the reviewer's method): one act is parked
at a named point inside its own transaction, after the lock it takes, and
the other act's OWN backend is confirmed blocked by the parked act's OWN
backend before the parked act is released; deadlocks are counted from
`pg_stat_database.deadlocks` after the racing backends have exited.

The campus is this file's own (`…0000000000ba`, unclaimed across
packages/spine/tests when written); every seat and handle is fictional.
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

from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

TENANT = "00000000-0000-4000-8000-0000000000ba"
PW = "meridian-sandbox"
#: The dispatcher who answers for the absent assignee, a second dispatcher
#: who presses at the same moment, and the assignee herself.
DISPATCHER = "dispatch-okafor"
SECOND = "dispatch-lindqvist"
ASSIGNEE = "facilities-day"
#: The seat the work is redirected to when the assignee does not answer.
NIGHT = "grounds-night"
#: A rival campus, for the store's cross-campus refusal (G3).
RIVAL = "00000000-0000-4000-8000-0000000000bb"
REASSIGN = "/api/console/assignments/{}/reassign"


class _Park:
    """Parks the FIRST arrival at a named point until `release` is set,
    and records the parked backend's pid."""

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
ON_BEHALF = "/api/console/assignments/{}/acknowledge-on-behalf"
DIRECT = "/api/console/assignments/{}/acknowledge"


class ProxyAckOpensResolution(unittest.TestCase):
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
                "synthetic) VALUES (%s,'proxy-ack-lane','Proxy Ack "
                "College',true)", (TENANT,))
            cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                        (TENANT,))
            for seat in (DISPATCHER, SECOND, ASSIGNEE, NIGHT):
                cur.execute(
                    "INSERT INTO spine.operators (tenant_id, handle, "
                    "display_name, password_hash) VALUES (%s,%s,%s,"
                    "crypt(%s,gen_salt('bf')))", (TENANT, seat, seat, PW))
        cls.sessions = {}
        # THE RIVAL CAMPUS, on its own connection acting as that campus: one
        # card, one open assignment to one of its own seats.
        from datetime import datetime, timedelta, timezone

        from packages.spine.assign.store import assign_card
        cls.rival = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.rival.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s,'proxy-ack-rival','Proxy Ack Rival "
                "College',true)", (RIVAL,))
            cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                        (RIVAL,))
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, "
                "display_name, password_hash) VALUES (%s,'rival-seat',"
                "'Rival Seat',crypt(%s,gen_salt('bf')))", (RIVAL, PW))
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base, resolve, protect) "
                "VALUES (%s,'active','owner_assigned','impact_assessing') "
                "RETURNING card_id", (RIVAL,))
            cls.rival_card = str(cur.fetchone()[0])
        now = datetime.now(timezone.utc)
        cls.rival_assignment = assign_card(
            cls.rival, tenant_id=RIVAL, card_id=cls.rival_card,
            assignee_ref="rival-seat", assigned_by="rival-seat",
            ack_deadline=now + timedelta(minutes=30), now=now)

    @classmethod
    def tearDownClass(cls):
        for client in cls.sessions.values():
            client.close()
        cls.conn.close()
        cls.rival.close()

    # ── fixtures ─────────────────────────────────────────────────────────
    def seat(self, handle):
        """Her own client, signed in with her own seat. A server error is
        ANSWERED (500), never raised into the caller's thread, so a racing
        press reports what the person would have seen."""
        if handle not in self.sessions:
            client = self.TestClient(self.app, raise_server_exceptions=False)
            r = client.post("/api/console/session/login",
                            json={"handle": handle, "password": PW})
            self.assertEqual(r.status_code, 200, r.text)
            self.sessions[handle] = client
        return self.sessions[handle]

    def _card(self, base="active", resolve="owner_assigned",
              protect="impact_assessing", overlay="none"):
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base, resolve, protect, "
                "overlay) VALUES (%s,%s,%s,%s,%s) RETURNING card_id",
                (TENANT, base, resolve, protect, overlay))
            return str(cur.fetchone()[0])

    def _assigned(self, card):
        r = self.seat(DISPATCHER).post(
            f"/api/console/cards/{card}/assign",
            json={"assignee_ref": ASSIGNEE, "ack_minutes": 30})
        self.assertEqual(r.status_code, 200, r.text)
        return r.json()["assignment_id"]

    def _proxy(self, assignment, by=DISPATCHER,
               reason="the day seat radioed from the boiler room"):
        return self.seat(by).post(ON_BEHALF.format(assignment),
                                  json={"reason": reason})

    def _direct(self, assignment):
        return self.seat(ASSIGNEE).post(DIRECT.format(assignment), json={})

    def _tuple(self, card):
        with self.conn.cursor() as cur:
            cur.execute("SELECT base, resolve, protect, overlay FROM "
                        "spine.cards WHERE tenant_id = %s AND card_id = %s",
                        (TENANT, card))
            return cur.fetchone()

    def _row(self, assignment):
        with self.conn.cursor() as cur:
            cur.execute("SELECT state, acknowledged_by, acknowledged_at "
                        "FROM spine.assignment_states WHERE tenant_id = %s "
                        "AND assignment_id = %s", (TENANT, assignment))
            return cur.fetchone()

    def _staged(self, card):
        with self.conn.cursor() as cur:
            cur.execute("SELECT literal, payload FROM spine.event_staging "
                        "WHERE tenant_id = %s AND card_id = %s "
                        "ORDER BY created_at, staging_seq", (TENANT, card))
            return cur.fetchall()

    def _acks_staged(self, card):
        return [(lit, p) for lit, p in self._staged(card)
                if lit in ("assign.acknowledged",
                           "assign.acknowledged_on_behalf")]

    def _lane(self, handle):
        r = self.seat(handle).get("/api/console/dispatch")
        self.assertEqual(r.status_code, 200, r.text)
        return [a["assignment_id"] for a in r.json()["assignments"]]

    def _fold_clean(self):
        fold_staging(self.conn, tenant_id=TENANT)
        with self.conn.cursor() as cur:
            cur.execute("SELECT reason FROM spine.staging_quarantine "
                        "WHERE tenant_id = %s AND reconciled_at IS NULL",
                        (TENANT,))
            self.assertEqual([r[0] for r in cur.fetchall()], [],
                             "a seal quarantined at the fold: the act has "
                             "no permanent record")

    def _reassign(self, assignment, to=NIGHT):
        return self.seat(DISPATCHER).post(REASSIGN.format(assignment), json={
            "assignee_ref": to, "ack_minutes": 30,
            "reason": "the day seat has not answered its radio"})

    def _deadlocks(self):
        with psycopg.connect(db_util.DSN, autocommit=True) as c:
            c.execute("SELECT pg_stat_clear_snapshot()")
            return c.execute(
                "SELECT deadlocks FROM pg_stat_database WHERE datname = "
                "current_database()").fetchone()[0]

    def _wait_blocked(self, waiter, blocker):
        """Confirms the waiter's OWN backend is blocked by the parked act's
        OWN backend — a state the parked act holds until it is released."""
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

    def _work_order(self, card):
        from packages.spine.workorder.contract import Created
        from packages.spine.workorder.store import OwnStore, draft_work_order
        wo, out = draft_work_order(self.conn, tenant_id=TENANT, card_id=card,
                                   port=OwnStore(self.conn, TENANT))
        self.assertIsInstance(out, Created)
        return wo, out.their_ref

    def _poll(self, wo, ref, status):
        from packages.spine.workorder.contract import PollResult
        from packages.spine.workorder.store import record_poll
        return record_poll(self.conn, tenant_id=TENANT, wo_id=wo,
                           result=PollResult(their_ref=ref, status=status))

    # ── F1 ───────────────────────────────────────────────────────────────
    def test_the_PROXY_ack_moves_the_card_EXACTLY_as_the_DIRECT_ack_does(
            self):
        """F1, the defect as found. Twin cards at `(active,
        owner_assigned)`, the tuple routing lands: one acknowledged by the
        assignee in her own session, one by the dispatcher on her behalf.
        Both must end `(active, acknowledged)` with protect and overlay
        untouched, both rows `assignee_acknowledged` with their time, and
        both assignments gone from the lane the dispatcher and the
        assignee read."""
        direct_card, proxy_card = self._card(), self._card()
        direct, proxy = (self._assigned(direct_card),
                         self._assigned(proxy_card))
        self.assertIn(proxy, self._lane(DISPATCHER),
                      "the assignment never reached the lane, so its "
                      "leaving below proves nothing")
        r = self._direct(direct)
        self.assertEqual(r.status_code, 200, r.text)
        r = self._proxy(proxy)
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(r.json(), {"assignment_id": proxy,
                                    "state": "assignee_acknowledged",
                                    "acknowledged_by": DISPATCHER,
                                    "on_behalf_of": ASSIGNEE})
        self.assertEqual(self._tuple(direct_card),
                         ("active", "acknowledged", "impact_assessing",
                          "none"),
                         "the reference moved: the direct ack no longer "
                         "opens resolution, so this comparison is void")
        self.assertEqual(
            self._tuple(proxy_card), self._tuple(direct_card),
            "the proxy acknowledgment left the card where the direct one "
            "moves it: a card acknowledged on behalf never opens "
            "resolution, and nothing later moves it")
        self.assertEqual(self._row(proxy)[0], "assignee_acknowledged")
        self.assertIsNotNone(self._row(proxy)[2])
        for handle in (DISPATCHER, ASSIGNEE):
            self.assertNotIn(proxy, self._lane(handle),
                             f"{handle}'s lane still waits on an "
                             "assignment acknowledged on her behalf")

    # ── F2a ──────────────────────────────────────────────────────────────
    def test_a_LATER_ack_of_either_kind_is_REFUSED_and_moves_NOTHING(self):
        """F2a. After the dispatcher answered for her, the assignee's own
        press, and a second dispatcher's press, are each told the work is
        already acknowledged (the store's own sentence, 409); the card
        stays at `acknowledged` (no second edge, never `in_progress`, never
        a 500 from a second `resolve_ack` the engine refuses), and the card
        carries exactly ONE acknowledgment seal, the dispatcher's."""
        card = self._card()
        assignment = self._assigned(card)
        r = self._proxy(assignment)
        self.assertEqual(r.status_code, 200, r.text)
        after_first = self._tuple(card)
        self.assertEqual(after_first[:2], ("active", "acknowledged"))
        mine = self._direct(assignment)
        self.assertEqual(mine.status_code, 409, mine.text)
        self.assertIn("already acknowledged", mine.json()["detail"])
        theirs = self._proxy(assignment, by=SECOND,
                             reason="pressing it from the night desk too")
        self.assertEqual(theirs.status_code, 409, theirs.text)
        self.assertIn("already acknowledged", theirs.json()["detail"])
        self.assertEqual(self._tuple(card), after_first,
                         "a refused later ack moved the card")
        acks = self._acks_staged(card)
        self.assertEqual([lit for lit, _ in acks],
                         ["assign.acknowledged_on_behalf"],
                         "a later press sealed a second acknowledgment")
        self.assertEqual(acks[0][1]["_actor"],
                         {"type": "human", "ref": DISPATCHER})
        self.assertEqual(self._row(assignment)[1], DISPATCHER,
                         "a refused press rewrote the closer")

    # ── F2b · F3 ─────────────────────────────────────────────────────────
    def test_TWO_presses_at_once_answer_ONE_200_and_ONE_409_never_a_deadlock(
            self):
        """F2b and F3. The first press is parked inside its own transaction,
        after its seal and before the resolve step; the second press's OWN
        backend is confirmed blocked by the first's; then the first
        proceeds. With the card lock taken once, first, FOR UPDATE (the
        direct path's law), the second waits at its opening read, then
        meets the moved row and refuses with the store's sentence. With a
        FOR SHARE opening read upgraded by the resolve step, two on-behalf
        presses each hold the share lock and wait on each other, and
        PostgreSQL kills one: a 500 for a person who pressed a lawful
        button, and a deadlock the database counts.

        Three pairings: two dispatchers; the dispatcher held while the
        assignee presses; the assignee held while the dispatcher
        presses."""
        from packages.spine.api import console_api
        from packages.spine.assign import store as store_mod
        pairings = (
            ("two dispatchers", "assign.acknowledged_on_behalf",
             "acknowledge_on_behalf", 2,
             lambda a: self._proxy(a),
             lambda a: self._proxy(a, by=SECOND,
                                   reason="pressing it from the night desk")),
            ("dispatcher held, assignee presses",
             "assign.acknowledged_on_behalf", "acknowledge_assignment", 1,
             lambda a: self._proxy(a), lambda a: self._direct(a)),
            ("assignee held, dispatcher presses", "assign.acknowledged",
             "acknowledge_on_behalf", 1,
             lambda a: self._direct(a), lambda a: self._proxy(a)),
        )
        for name, held_literal, second_fn, nth, first, second in pairings:
            with self.subTest(name):
                self.seat(DISPATCHER), self.seat(SECOND), self.seat(ASSIGNEE)
                card = self._card()
                assignment = self._assigned(card)
                before = self._deadlocks()
                park = _Park()
                spy = _Spy(getattr(console_api, second_fn), nth=nth)
                real_stage = store_mod._stage

                def stage(cur, tenant_id, card_id, literal, payload,
                          _held=held_literal, _park=park):
                    real_stage(cur, tenant_id, card_id, literal, payload)
                    if literal == _held:
                        _park.park(cur.connection)

                with mock.patch.object(store_mod, "_stage", stage), \
                        mock.patch.object(console_api, second_fn, spy):
                    try:
                        ft, fout = self._thread(lambda: first(assignment))
                        self.assertTrue(park.reached.wait(30),
                                        "the first press never parked")
                        st, sout = self._thread(lambda: second(assignment))
                        self.assertTrue(spy.entered.wait(30),
                                        "the second press never reached "
                                        "the store")
                        self._wait_blocked(spy.pid, park.pid)
                    finally:
                        park.release.set()
                    one, two = self._joined(ft, fout), self._joined(st, sout)
                self._wait_gone([park.pid, spy.pid])
                self.assertEqual(self._deadlocks(), before,
                                 f"{name}: a deadlock was counted: "
                                 f"{one.text} | {two.text}")
                self.assertEqual((one.status_code, two.status_code),
                                 (200, 409), f"{name}: {one.text} | {two.text}")
                self.assertIn("already acknowledged", two.json()["detail"])
                self.assertEqual(self._tuple(card)[:2],
                                 ("active", "acknowledged"))
                self.assertEqual(len(self._acks_staged(card)), 1,
                                 "two presses at once sealed two "
                                 "acknowledgments")

    # ── G1 · G5 · G6 · G8 (round two) ────────────────────────────────────
    def test_a_press_HELD_behind_a_REASSIGN_writes_NOTHING_on_EITHER_path(
            self):
        """G1. The dispatcher redirects the assignee's unanswered hand-off
        to the night seat; the redirect is parked inside its transaction
        after it closed the old row. A press on the OLD row passes the
        route's guard (the row still reads `assigned` outside the lock),
        and its store call is confirmed blocked by the redirect's backend;
        then the redirect commits. On BOTH paths (the assignee's own
        press, a dispatcher's press on her behalf) the press must write
        only the assignment it NAMED — which is now history — so: 409, the
        night seat's row `assigned` with no closer, no acknowledgment
        sealed, the card at `owner_assigned`, the new assignment still on
        the lane, no deadlock counted.

        G5 · G6: the refusal is the route family's own answer for a row
        that is not the live one, EQUAL to what the route's guard says when
        the same row is pressed again — never "already acknowledged"
        (nobody acknowledged anything) and never "nobody holds it" (the
        night seat does).

        G8: a store whose write is keyed on the CARD again acknowledges the
        night seat's row here — on the direct path in the night seat's own
        name, a statement it never made."""
        from packages.spine.api import console_api
        from packages.spine.assign import store as store_mod
        paths = (
            ("the assignee's own press", "acknowledge_assignment",
             lambda a: self._direct(a)),
            ("a dispatcher's press on her behalf", "acknowledge_on_behalf",
             lambda a: self._proxy(a, by=SECOND)),
        )
        for name, fn, press in paths:
            with self.subTest(name):
                self.seat(DISPATCHER), self.seat(SECOND), self.seat(ASSIGNEE)
                card = self._card()
                old = self._assigned(card)
                before = self._deadlocks()
                park = _Park()
                spy = _Spy(getattr(console_api, fn))
                real_stage = store_mod._stage

                def stage(cur, tenant_id, card_id, literal, payload,
                          _park=park):
                    real_stage(cur, tenant_id, card_id, literal, payload)
                    if literal == "assign.reassigned":
                        _park.park(cur.connection)

                with mock.patch.object(store_mod, "_stage", stage), \
                        mock.patch.object(console_api, fn, spy):
                    try:
                        rt, rout = self._thread(lambda: self._reassign(old))
                        self.assertTrue(park.reached.wait(30),
                                        "the redirect never parked")
                        pt, pout = self._thread(lambda: press(old))
                        self.assertTrue(spy.entered.wait(30),
                                        "the press never reached the store")
                        self._wait_blocked(spy.pid, park.pid)
                    finally:
                        park.release.set()
                    moved = self._joined(rt, rout)
                    pressed = self._joined(pt, pout)
                self.assertEqual(moved.status_code, 200, moved.text)
                new = moved.json()["assignment_id"]
                self._wait_gone([park.pid, spy.pid])
                self.assertEqual(self._deadlocks(), before,
                                 f"{name}: a deadlock was counted")
                self.assertEqual(
                    pressed.status_code, 409,
                    f"{name}: a press on the old row landed: {pressed.text}; "
                    f"the night seat's row is {self._row(new)}, the acks "
                    f"{[(lit, p['_actor']['ref']) for lit, p in self._acks_staged(card)]}")
                self.assertEqual(self._row(new), ("assigned", None, None),
                                 f"{name}: the night seat's assignment was "
                                 "closed by a press aimed at the old one")
                self.assertEqual(self._acks_staged(card), [])
                self.assertEqual(self._tuple(card)[:2],
                                 ("active", "owner_assigned"))
                self.assertIn(new, self._lane(DISPATCHER),
                              "the night seat's owed assignment left the lane")
                guard = press(old)
                self.assertEqual(guard.status_code, 409, guard.text)
                self.assertEqual(
                    pressed.json()["detail"], guard.json()["detail"],
                    f"{name}: the store's refusal and the route's guard "
                    "answer the same fact in different words")
                self.assertIn("not the card's live one",
                              pressed.json()["detail"])

    # ── G3 (round two) ───────────────────────────────────────────────────
    def test_the_STORE_writes_only_the_NAMED_assignment_never_another_cards_or_campus(
            self):
        """G3. The route derives the card from the named row in its own
        campus, so it cannot hand the store a mismatched pair; the store is
        the one place that must refuse one. Each ack, handed card A with
        card B's assignment, or with a rival campus's assignment, refuses
        (a `ValueError`, the 409 family) and writes nothing: both rows stay
        `assigned` with no closer, nothing is staged, no card moves."""
        from datetime import datetime, timezone

        from packages.spine.assign.store import (acknowledge,
                                                 acknowledge_on_behalf)
        # the clock is read at the act, after the assignment: an earlier
        # one would let the schema's own clock CHECK refuse a wrong write
        # and mask it.
        acts = (
            ("acknowledge", lambda card, named: acknowledge(
                self.conn, tenant_id=TENANT, card_id=card,
                assignment_id=named, now=datetime.now(timezone.utc))),
            ("acknowledge_on_behalf", lambda card, named: acknowledge_on_behalf(
                self.conn, tenant_id=TENANT, card_id=card,
                assignment_id=named, by=DISPATCHER,
                reason="answering for the day seat",
                now=datetime.now(timezone.utc))),
        )
        for name, act in acts:
            for what in ("another card's", "another campus's"):
                with self.subTest(f"{name}, {what} assignment"):
                    # fresh cards per case, so a write that lands in one
                    # case is that case's failure and no other's
                    a_card, b_card = self._card(), self._card()
                    a, b = self._assigned(a_card), self._assigned(b_card)
                    named = (b if what == "another card's"
                             else self.rival_assignment)
                    with self.assertRaises(ValueError):
                        act(a_card, named)
                    self.assertEqual(self._row(a), ("assigned", None, None))
                    self.assertEqual(self._row(b), ("assigned", None, None))
                    for card in (a_card, b_card):
                        self.assertEqual(self._acks_staged(card), [])
                        self.assertEqual(self._tuple(card)[:2],
                                         ("active", "owner_assigned"))
                    with self.rival.cursor() as cur:
                        cur.execute(
                            "SELECT state, acknowledged_by FROM "
                            "spine.assignment_states WHERE assignment_id = %s",
                            (self.rival_assignment,))
                        self.assertEqual(cur.fetchone(), ("assigned", None))
                        cur.execute(
                            "SELECT resolve FROM spine.cards WHERE "
                            "card_id = %s", (self.rival_card,))
                        self.assertEqual(cur.fetchone()[0], "owner_assigned")

    # ── F4 ───────────────────────────────────────────────────────────────
    def test_the_SEALED_chain_names_the_DISPATCHER_and_ONLY_the_dispatcher(
            self):
        """F4. Opening resolution must not borrow the direct path's seal
        (`assign.acknowledged` is the ASSIGNEE's own statement) nor mint a
        resolve word under a machine's name: `resolve_ack` is INTERNAL and
        seals nothing. After the fold, the card's chain as the console
        ledger serves it is `assign.assigned` then ONE
        `assign.acknowledged_on_behalf`, a seat's act by the dispatcher,
        `for` the assignee, and the chain walks clean."""
        card = self._card()
        assignment = self._assigned(card)
        r = self._proxy(assignment)
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(self._tuple(card)[:2], ("active", "acknowledged"),
                         "the act did not open resolution, so its record "
                         "below is the record of the defect")
        self.assertEqual([lit for lit, _ in self._staged(card)],
                         ["assign.assigned", "assign.acknowledged_on_behalf"],
                         "opening resolution staged a word beside the "
                         "dispatcher's own seal")
        self.assertEqual(self._row(assignment)[1], DISPATCHER,
                         "the row no longer names the dispatcher as closer")
        self._fold_clean()
        r = self.seat(DISPATCHER).get(f"/api/console/cards/{card}/ledger")
        self.assertEqual(r.status_code, 200, r.text)
        ledger = r.json()
        entries = [(e["literal"], e["actor_type"], e["actor_ref"],
                    e["actor_kind"]) for e in ledger["entries"]]
        self.assertEqual(entries, [
            ("assign.assigned", "human", DISPATCHER, "seat"),
            ("assign.acknowledged_on_behalf", "human", DISPATCHER, "seat"),
        ], "the sealed chain does not name the dispatcher, and only the "
           "dispatcher, as the actor of the on-behalf act")
        self.assertEqual(ledger["chain"]["breaks"], 0,
                         ledger["chain"]["first_break"])
        with self.conn.cursor() as cur:
            cur.execute("SELECT payload->>'for', payload->>'by' FROM "
                        "spine.events WHERE tenant_id = %s AND card_id = %s "
                        "AND literal = 'assign.acknowledged_on_behalf'",
                        (TENANT, card))
            self.assertEqual(cur.fetchall(), [(ASSIGNEE, DISPATCHER)])

    # ── F5 ───────────────────────────────────────────────────────────────
    def test_TERMINAL_PRE_TRACK_PAST_and_HELD_cards_behave_EXACTLY_as_the_direct_ack(
            self):
        """F5. Each case driven both ways on twin cards, and the proxy
        held to the direct ack's ending:
          * terminal: 409 naming TERMINAL, nothing written either way;
          * pre-track (`triaged`): the ack lands, the tuple is left alone;
          * already past `owner_assigned`: the ack lands, the tuple is left
            alone (asking the engine for an edge it must refuse would roll
            a lawful ack back);
          * held by a live overlay (`engaged`): the resolve guard does not
            read the overlay, so resolution opens and the hold stands."""
        cases = (
            ("terminal", dict(), "closed_not_campus", 409, None),
            ("pre-track", dict(base="triaged", resolve="none",
                               protect="none"), None, 200,
             ("triaged", "none", "none", "none")),
            ("past owner_assigned", dict(resolve="in_progress"), None, 200,
             ("active", "in_progress", "impact_assessing", "none")),
            ("held by the overlay", dict(overlay="engaged"), None, 200,
             ("active", "acknowledged", "impact_assessing", "engaged")),
        )
        for name, shape, terminal, code, expected in cases:
            with self.subTest(name):
                endings = {}
                for kind, press in (("direct", self._direct),
                                    ("proxy", self._proxy)):
                    card = self._card(**shape)
                    assignment = self._assigned(card)
                    if terminal:
                        with self.conn.cursor() as cur:
                            cur.execute(
                                "UPDATE spine.cards SET base = %s WHERE "
                                "tenant_id = %s AND card_id = %s",
                                (terminal, TENANT, card))
                    before = self._tuple(card)
                    r = press(assignment)
                    self.assertEqual(r.status_code, code, f"{kind}: {r.text}")
                    if code == 409:
                        self.assertIn("TERMINAL", r.json()["detail"])
                        self.assertEqual(self._row(assignment),
                                         ("assigned", None, None),
                                         f"{kind}: a refused ack wrote")
                        self.assertEqual(self._acks_staged(card), [])
                        self.assertEqual(self._tuple(card), before)
                    else:
                        self.assertEqual(self._row(assignment)[0],
                                         "assignee_acknowledged")
                    endings[kind] = self._tuple(card)
                if expected is not None:
                    self.assertEqual(endings["direct"], expected,
                                     "the reference moved")
                self.assertEqual(endings["proxy"], endings["direct"],
                                 f"{name}: the proxy ack ended the card "
                                 "where the direct ack does not")

    # ── G10 (round two's review) ─────────────────────────────────────────
    def test_the_STORE_refuses_an_ack_that_NAMES_NO_assignment_on_EITHER_path(
            self):
        """G10. The id is the press's whole claim about WHICH work it
        answers, so the store gives it no default: a call that names no
        assignment is refused at the call (the required keyword), on each
        path, and nothing is written — the row stays `assigned` with no
        closer, nothing is staged, the card stays at `owner_assigned`. A
        default that fell back to the card's live row would be round two's
        card-keyed write again, for the next caller that forgets the id."""
        from datetime import datetime, timezone

        from packages.spine.assign.store import (acknowledge,
                                                 acknowledge_on_behalf)
        acts = (
            ("acknowledge", lambda card: acknowledge(
                self.conn, tenant_id=TENANT, card_id=card,
                now=datetime.now(timezone.utc))),
            ("acknowledge_on_behalf", lambda card: acknowledge_on_behalf(
                self.conn, tenant_id=TENANT, card_id=card, by=DISPATCHER,
                reason="answering for the day seat",
                now=datetime.now(timezone.utc))),
        )
        for name, act in acts:
            with self.subTest(name):
                card = self._card()
                assignment = self._assigned(card)
                with self.assertRaises(TypeError) as caught:
                    act(card)
                self.assertIn("assignment_id", str(caught.exception),
                              f"{name}: refused, but not for the missing id")
                self.assertEqual(self._row(assignment),
                                 ("assigned", None, None),
                                 f"{name}: an ack naming no assignment wrote")
                self.assertEqual(self._acks_staged(card), [])
                self.assertEqual(self._tuple(card)[:2],
                                 ("active", "owner_assigned"))

    # ── F6 ───────────────────────────────────────────────────────────────
    def test_a_REFUSED_resolve_step_ROLLS_BACK_the_whole_act(self):
        """F6. The engine re-reads the card under its own lock and holds
        the caller's claim to it; here it is made to refuse `resolve_ack`
        (the real engine, handed a claim the card does not meet). The
        acknowledgment is the act of opening resolution, so it must not
        land without it: 409 carrying the engine's sentence, the row still
        `assigned` with no closer and no time, nothing staged, the card
        unmoved. Then, unrefused, the dispatcher's press is lawful."""
        from packages.spine.assign import store as store_mod
        real = store_mod.commit_action

        def refusing(conn, tenant_id, card_id, action_name, payload, **kw):
            if action_name == "resolve_ack":
                kw["expect_resolve"] = "in_progress"
            return real(conn, tenant_id, card_id, action_name, payload, **kw)

        card = self._card()
        assignment = self._assigned(card)
        with mock.patch.object(store_mod, "commit_action", refusing):
            r = self._proxy(assignment)
        self.assertEqual(r.status_code, 409, r.text)
        self.assertIn("'resolve_ack' expected the card in",
                      r.json()["detail"])
        self.assertEqual(self._row(assignment), ("assigned", None, None),
                         "the resolve step was refused and the "
                         "acknowledgment landed anyway: half an act")
        self.assertEqual(self._acks_staged(card), [],
                         "the refused act left its seal staged")
        self.assertEqual(self._tuple(card)[:2], ("active", "owner_assigned"))
        self.assertIn(assignment, self._lane(DISPATCHER))
        r = self._proxy(assignment)
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(self._tuple(card)[:2], ("active", "acknowledged"))

    # ── F7 ───────────────────────────────────────────────────────────────
    def test_the_STATUS_FIRST_walk_runs_on_the_proxy_ack_exactly_where_the_direct_ack_runs_it(
            self):
        """F7, before the ack. Each case set up on twin cards and
        acknowledged both ways:
          * their `in_progress` recorded first (`status_synced`):
            `in_progress`;
          * our own close typed `done` first: `work_done`;
          * our own close typed `released` first: `acknowledged` only
            (F-008 (A): a lease release walks nothing);
          * a work order merely `linked`: `acknowledged` only.
        The walk's edges are INTERNAL: the only seal the ack adds is its
        own."""
        def in_progress_first(card):
            wo, ref = self._work_order(card)
            self.assertEqual(self._poll(wo, ref, "in_progress"),
                             "status_synced")

        def closed_first(cause):
            def setup(card):
                wo, _ = self._work_order(card)
                r = self.seat(DISPATCHER).post(
                    f"/api/console/work-orders/{wo}/close",
                    json={"cause": cause})
                self.assertEqual(r.status_code, 200, r.text)
            return setup

        def linked_only(card):
            self._work_order(card)

        cases = (
            ("their in_progress first", in_progress_first, "in_progress"),
            ("our done close first", closed_first("done"), "work_done"),
            ("our released close first", closed_first("released"),
             "acknowledged"),
            ("linked only", linked_only, "acknowledged"),
        )
        for name, setup, expected in cases:
            with self.subTest(name):
                endings = {}
                for kind, press, literal in (
                        ("direct", self._direct, "assign.acknowledged"),
                        ("proxy", self._proxy,
                         "assign.acknowledged_on_behalf")):
                    card = self._card()
                    setup(card)
                    assignment = self._assigned(card)
                    self.assertEqual(self._tuple(card)[:2],
                                     ("active", "owner_assigned"))
                    before = [lit for lit, _ in self._staged(card)]
                    r = press(assignment)
                    self.assertEqual(r.status_code, 200, f"{kind}: {r.text}")
                    endings[kind] = self._tuple(card)
                    self.assertEqual(
                        [lit for lit, _ in self._staged(card)],
                        before + [literal],
                        f"{kind}: the walk minted a word beside the ack's "
                        "own seal")
                self.assertEqual(endings["direct"][:2], ("active", expected),
                                 "the reference moved")
                self.assertEqual(endings["proxy"], endings["direct"],
                                 f"{name}: the proxy ack's walk differs "
                                 "from the direct ack's")

    def test_after_the_PROXY_ack_the_WORK_ORDER_walk_PROCEEDS(self):
        """F7, after the ack: the card acknowledged on behalf is on the
        track, so the work order's own later acts move it. Their
        `in_progress`, polled after, takes `resolve_start`; the console
        close typed `done` then walks to `work_done`."""
        card = self._card()
        wo, ref = self._work_order(card)
        assignment = self._assigned(card)
        r = self._proxy(assignment)
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(self._tuple(card)[:2], ("active", "acknowledged"))
        self.assertEqual(self._poll(wo, ref, "in_progress"), "status_synced")
        self.assertEqual(self._tuple(card)[:2], ("active", "in_progress"),
                         "their in_progress did not start the work on a "
                         "card acknowledged on behalf")
        r = self.seat(DISPATCHER).post(f"/api/console/work-orders/{wo}/close",
                                       json={"cause": "done"})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(self._tuple(card)[:2], ("active", "work_done"),
                         "the done close did not finish the work on a card "
                         "acknowledged on behalf")


if __name__ == "__main__":
    unittest.main()
