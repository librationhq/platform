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
            for seat in (DISPATCHER, SECOND, ASSIGNEE):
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
        """F2b and F3. The first press is held inside its own transaction,
        after its seal and before the resolve step, until the second
        press is seen WAITING on a database lock; then it proceeds. With
        the card lock taken once, first, FOR UPDATE (the direct path's
        law), the second waits at its opening read, then meets the moved
        row and refuses with the store's sentence. With a FOR SHARE
        opening read upgraded by the resolve step, two on-behalf presses
        each hold the share lock and wait on each other, and PostgreSQL
        kills one: a 500 for a person who pressed a lawful button.

        Three pairings: two dispatchers; the dispatcher held while the
        assignee presses; the assignee held while the dispatcher
        presses."""
        from packages.spine.assign import store as store_mod
        pairings = (
            ("two dispatchers", "assign.acknowledged_on_behalf",
             lambda a: self._proxy(a),
             lambda a: self._proxy(a, by=SECOND,
                                   reason="pressing it from the night desk")),
            ("dispatcher held, assignee presses",
             "assign.acknowledged_on_behalf",
             lambda a: self._proxy(a), lambda a: self._direct(a)),
            ("assignee held, dispatcher presses", "assign.acknowledged",
             lambda a: self._direct(a), lambda a: self._proxy(a)),
        )
        for name, held_literal, first, second in pairings:
            with self.subTest(name):
                self.seat(DISPATCHER), self.seat(SECOND), self.seat(ASSIGNEE)
                card = self._card()
                assignment = self._assigned(card)
                watcher = psycopg.connect(db_util.DSN, autocommit=True)
                outcome = {"waited": False, "held": 0}
                racer = threading.Thread(
                    target=lambda: outcome.__setitem__(
                        "second", second(assignment)))
                real = store_mod._stage

                def hold_then_proceed(cur, tenant_id, card_id, literal,
                                      payload, _held=held_literal):
                    real(cur, tenant_id, card_id, literal, payload)
                    if literal != _held or outcome["held"]:
                        return
                    outcome["held"] += 1
                    racer.start()
                    for _ in range(200):
                        with watcher.cursor() as w:
                            w.execute(
                                "SELECT count(*) FROM pg_stat_activity "
                                "WHERE datname = current_database() "
                                "AND wait_event_type = 'Lock'")
                            if w.fetchone()[0] > 0:
                                outcome["waited"] = True
                                break
                        time.sleep(0.05)

                try:
                    with mock.patch.object(store_mod, "_stage",
                                           hold_then_proceed):
                        outcome["first"] = first(assignment)
                        racer.join(30)
                finally:
                    watcher.close()
                self.assertFalse(racer.is_alive(), "the second press hung")
                self.assertTrue(outcome["waited"],
                                "the second press was never seen waiting "
                                "on a lock: the interleaving was not forced "
                                "and this proves nothing")
                codes = (outcome["first"].status_code,
                         outcome["second"].status_code)
                self.assertEqual(
                    codes, (200, 409),
                    f"{name}: {outcome['first'].text} | "
                    f"{outcome['second'].text}")
                self.assertIn("already acknowledged",
                              outcome["second"].json()["detail"])
                self.assertEqual(self._tuple(card)[:2],
                                 ("active", "acknowledged"))
                self.assertEqual(len(self._acks_staged(card)), 1,
                                 "two presses at once sealed two "
                                 "acknowledgments")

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
