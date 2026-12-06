"""#706's attack: the routing override on a card whose work was acknowledged.

#706 adds to ARCHITECTURE.md section 5.2: "The platform refuses a routing
override once the assignment has been acknowledged, pending the founder's
ruling on taking that work away (VOID, ruling 245)."

The reassignment edge (`POST /assignments/{id}/reassign`) does refuse an
acknowledged assignment. The other routing override, `POST /cards/{id}/route`
(`route/apply.py::override`, the door that names itself section 5.2's "a human
can always override"), is admitted for any card in `routing_exception`, and
the assign store lawfully assigns, and the assignee lawfully acknowledges, on
any non-terminal base. So a card assigned and acknowledged while it waits in
its routing exception can still be routed by a human: the sentence's claim is
false of that door (FINDING 1, BLOCKING for #706). And the route then opens
the card's resolve track at `owner_assigned` beneath the acknowledgement,
where nothing walks it (FINDING 2, OPEN: the code was there before #706).

Driven through the console's own routes by signed-in fictional seats, on this
file's own campus, with the application's `spine_app` role on the app's
connection.
"""
import json
import os
import pathlib
import sys
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402

from packages.spine.tests import db_util  # noqa: E402

REPO = pathlib.Path(__file__).resolve().parents[3]
#: This file's own campus (unclaimed across packages/spine/tests when written).
TENANT = "00000000-0000-4000-8000-000000000706"
#: The seeded sandbox password (migration 0092, documented there in the open).
PW = "meridian-sandbox"
DISPATCH = "dispatch-desk"
SEAT = "facilities-day"
APP_DSN = make_conninfo(db_util.DSN, options="-c role=spine_app")
#: The claim #706 adds to section 5.2, word for word up to its qualifier.
CLAIM = ("The platform refuses a routing override once the assignment has "
         "been acknowledged")


class RouteOverrideOnAcknowledgedWork(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = APP_DSN
        os.environ["SPINE_TENANT_ID"] = TENANT
        os.environ["SPINE_SESSION_SECRET"] = "test-session-secret"
        from fastapi.testclient import TestClient
        from packages.spine.api.app import app
        cls.app, cls.TestClient = app, TestClient
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s,'route-override-acked',"
                "'Route Override College',true)", (TENANT,))
            cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                        (TENANT,))
            for seat in (DISPATCH, SEAT):
                cur.execute(
                    "INSERT INTO spine.operators (tenant_id, handle, "
                    "display_name, password_hash) VALUES (%s,%s,%s,"
                    "crypt(%s,gen_salt('bf')))", (TENANT, seat, seat, PW))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()

    def _client(self, handle):
        c = self.TestClient(self.app)
        r = c.post("/api/console/session/login",
                   json={"handle": handle, "password": PW})
        self.assertEqual(r.status_code, 200, r.text)
        return c

    def _tuple(self, card):
        with self.conn.cursor() as cur:
            cur.execute("SELECT base, resolve, protect FROM spine.cards "
                        "WHERE tenant_id = %s AND card_id = %s",
                        (TENANT, card))
            return cur.fetchone()

    def _record(self, card):
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT assignment_id::text, state, assignee_ref, "
                "acknowledged_at, acknowledged_by, updated_at FROM "
                "spine.assignment_states WHERE tenant_id = %s AND "
                "card_id = %s ORDER BY assigned_at", (TENANT, card))
            rows = cur.fetchall()
            cur.execute("SELECT literal, payload FROM spine.event_staging "
                        "WHERE tenant_id = %s AND card_id = %s",
                        (TENANT, card))
            staged = sorted((l, json.dumps(p, sort_keys=True))
                            for l, p in cur.fetchall())
        return {"tuple": self._tuple(card), "rows": rows, "staged": staged}

    def _acknowledged_in_routing_exception(self):
        """A card waiting in its routing exception, assigned by the
        dispatcher and acknowledged by its assignee, all through the
        console's routes (the assign store refuses only a terminal base)."""
        d = self._client(DISPATCH)
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'routing_exception') RETURNING card_id",
                        (TENANT,))
            card = str(cur.fetchone()[0])
        r = d.post(f"/api/console/cards/{card}/assign",
                   json={"assignee_ref": SEAT, "ack_minutes": 30})
        self.assertEqual(r.status_code, 200, r.text)
        aid = r.json()["assignment_id"]
        r = self._client(SEAT).post(
            f"/api/console/assignments/{aid}/acknowledge", json={})
        self.assertEqual(r.status_code, 200, r.text)
        return d, card, aid

    def test_the_ROUTE_override_is_refused_once_acknowledged_while_canon_says_so(self):
        """FINDING 1 (BLOCKING for #706). The fault: ARCHITECTURE.md
        section 5.2's added sentence claims a refusal that
        `route/apply.py::override` (its `commit_action` asks only
        `expect_base="routing_exception"`) and `POST /cards/{id}/route`
        do not make. Fails while canon makes the claim and the door
        admits the override; holds if either changes."""
        claimed = CLAIM in (REPO / "ARCHITECTURE.md").read_text()
        d, card, assignment_id = self._acknowledged_in_routing_exception()
        before = self._record(card)
        reason = "the grounds desk owns this lot"
        r = d.post(f"/api/console/cards/{card}/route",
                   json={"owner_ref": "grounds-desk", "reason": reason})
        if claimed:
            self.assertEqual(
                r.status_code, 409,
                "canon says the platform refuses a routing override once "
                "the assignment has been acknowledged; the section 5.2 "
                f"override was admitted: {r.status_code} {r.text}")
            self.assertEqual(self._record(card), before)
            return

        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(r.json().get("routed"), "manual")
        after = self._record(card)
        self.assertEqual(after["rows"], before["rows"])
        self.assertEqual(
            [row[:3] for row in after["rows"]],
            [(assignment_id, "assignee_acknowledged", SEAT)])
        decisions = [json.loads(payload) for literal, payload in after["staged"]
                     if literal == "route.resolved"]
        self.assertEqual(len(decisions), 1)
        self.assertEqual(decisions[0]["override_reason"], reason)
        self.assertEqual(decisions[0]["overrides"], "routing_exception")

    def test_a_card_acknowledged_before_its_track_opened_still_WALKS_to_work_done(self):
        """FINDING 2 (#931): a card whose assignment was acknowledged before
        its resolve track opened catches up to `acknowledged` when the manual
        route opens the track, so subsequent `in_progress` and `closed` polls
        walk the card to `work_done`."""
        from packages.spine.workorder.contract import Created, PollResult
        from packages.spine.workorder.store import (
            OwnStore, draft_work_order, record_poll)
        d, card, _ = self._acknowledged_in_routing_exception()
        r = d.post(f"/api/console/cards/{card}/route",
                   json={"owner_ref": "grounds-desk",
                         "reason": "the grounds desk owns this lot"})
        if r.status_code == 409:
            return   # refused: nothing was opened beneath the acknowledgement
        self.assertEqual(r.status_code, 200, r.text)
        wo, out = draft_work_order(self.conn, tenant_id=TENANT, card_id=card,
                                   port=OwnStore(self.conn, TENANT))
        self.assertIsInstance(out, Created)
        for status in ("in_progress", "closed"):
            record_poll(self.conn, tenant_id=TENANT, wo_id=wo,
                        result=PollResult(their_ref=out.their_ref,
                                          status=status))
        self.assertEqual(
            self._tuple(card)[:2], ("active", "work_done"),
            "their work order went in_progress and closed, and the card's "
            "resolve track never left owner_assigned")

    def _in_routing_exception(self):
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'routing_exception') RETURNING card_id",
                        (TENANT,))
            return str(cur.fetchone()[0])

    def test_acknowledged_opens_at_acknowledged_and_unacknowledged_at_owner_assigned(self):
        """An already-acknowledged card opens its resolve track directly at
        `acknowledged` (with no duplicate ack seal), while an unassigned,
        unacknowledged, or reassigned-and-unacknowledged card still opens at
        `owner_assigned`."""
        from packages.spine.workorder.contract import Created, PollResult
        from packages.spine.workorder.store import (
            OwnStore, draft_work_order, record_poll)

        # (1) Already acknowledged -> opens at acknowledged; no duplicate ack seal.
        d, acked_card, _ = self._acknowledged_in_routing_exception()
        r = d.post(f"/api/console/cards/{acked_card}/route",
                   json={"owner_ref": "grounds-desk",
                         "reason": "the grounds desk owns this lot"})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(
            self._tuple(acked_card),
            ("active", "acknowledged", "impact_assessing"))
        rec = self._record(acked_card)
        self.assertEqual(
            [lit for lit, _ in rec["staged"] if lit == "assign.acknowledged"],
            ["assign.acknowledged"])
        self.assertEqual(
            [lit for lit, _ in rec["staged"] if lit == "route.resolved"],
            ["route.resolved"])

        # (2) No assignment -> opens at owner_assigned.
        unassigned = self._in_routing_exception()
        r = d.post(f"/api/console/cards/{unassigned}/route",
                   json={"owner_ref": "grounds-desk",
                         "reason": "routing an unassigned exception"})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(
            self._tuple(unassigned),
            ("active", "owner_assigned", "impact_assessing"))

        # (3) Assigned but NOT acknowledged -> opens at owner_assigned; a
        #     work-order poll does not advance resolve until ack arrives.
        unacked = self._in_routing_exception()
        r = d.post(f"/api/console/cards/{unacked}/assign",
                   json={"assignee_ref": SEAT, "ack_minutes": 30})
        self.assertEqual(r.status_code, 200, r.text)
        unacked_aid = r.json()["assignment_id"]
        r = d.post(f"/api/console/cards/{unacked}/route",
                   json={"owner_ref": "grounds-desk",
                         "reason": "routing an unacknowledged exception"})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(
            self._tuple(unacked),
            ("active", "owner_assigned", "impact_assessing"))
        self.assertEqual(
            [row[1:3] for row in self._record(unacked)["rows"]],
            [("assigned", SEAT)])
        wo, out = draft_work_order(self.conn, tenant_id=TENANT,
                                   card_id=unacked,
                                   port=OwnStore(self.conn, TENANT))
        self.assertIsInstance(out, Created)
        record_poll(self.conn, tenant_id=TENANT, wo_id=wo,
                    result=PollResult(their_ref=out.their_ref,
                                      status="in_progress"))
        self.assertEqual(self._tuple(unacked)[:2],
                         ("active", "owner_assigned"))
        r = self._client(SEAT).post(
            f"/api/console/assignments/{unacked_aid}/acknowledge", json={})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(
            self._tuple(unacked),
            ("active", "in_progress", "impact_assessing"))

        # (4) Reassigned history row + new unacknowledged row -> owner_assigned.
        reassigned = self._in_routing_exception()
        r = d.post(f"/api/console/cards/{reassigned}/assign",
                   json={"assignee_ref": SEAT, "ack_minutes": 30})
        self.assertEqual(r.status_code, 200, r.text)
        old_aid = r.json()["assignment_id"]
        r = d.post(f"/api/console/assignments/{old_aid}/reassign",
                   json={"assignee_ref": DISPATCH, "ack_minutes": 30,
                         "reason": "day shift handoff"})
        self.assertEqual(r.status_code, 200, r.text)
        r = d.post(f"/api/console/cards/{reassigned}/route",
                   json={"owner_ref": "grounds-desk",
                         "reason": "routing after reassignment"})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(
            self._tuple(reassigned),
            ("active", "owner_assigned", "impact_assessing"))

    def test_proxy_acknowledged_card_before_manual_route_walks_to_work_done(self):
        """A card acknowledged on behalf by the dispatcher before manual route
        also opens at `acknowledged`, keeps the dispatcher's attribution, and
        walks `in_progress` -> `closed` -> `work_done`."""
        from packages.spine.workorder.contract import Created, PollResult
        from packages.spine.workorder.store import (
            OwnStore, draft_work_order, record_poll)
        d = self._client(DISPATCH)
        card = self._in_routing_exception()
        r = d.post(f"/api/console/cards/{card}/assign",
                   json={"assignee_ref": SEAT, "ack_minutes": 30})
        self.assertEqual(r.status_code, 200, r.text)
        aid = r.json()["assignment_id"]
        r = d.post(f"/api/console/assignments/{aid}/acknowledge-on-behalf",
                   json={"reason": "day seat radioed from the north lot"})
        self.assertEqual(r.status_code, 200, r.text)

        r = d.post(f"/api/console/cards/{card}/route",
                   json={"owner_ref": "grounds-desk",
                         "reason": "the grounds desk owns this lot"})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(
            self._tuple(card),
            ("active", "acknowledged", "impact_assessing"))
        rec = self._record(card)
        self.assertEqual(
            [(row[1], row[2], row[4]) for row in rec["rows"]],
            [("assignee_acknowledged", SEAT, DISPATCH)])
        self.assertEqual(
            [lit for lit, _ in rec["staged"]
             if lit == "assign.acknowledged_on_behalf"],
            ["assign.acknowledged_on_behalf"])

        wo, out = draft_work_order(self.conn, tenant_id=TENANT, card_id=card,
                                   port=OwnStore(self.conn, TENANT))
        self.assertIsInstance(out, Created)
        for status in ("in_progress", "closed"):
            record_poll(self.conn, tenant_id=TENANT, wo_id=wo,
                        result=PollResult(their_ref=out.their_ref,
                                          status=status))
        self.assertEqual(self._tuple(card)[:2], ("active", "work_done"))

    def test_pre_route_work_order_progress_is_caught_up_on_manual_route(self):
        """When an already-acknowledged card ALSO has recorded work-order
        progress before manual route opens the resolve track, the route
        catches up the track to match the work order — and respects F-008's
        guard for a `released` close."""
        from packages.spine.workorder.contract import Created, PollResult
        from packages.spine.workorder.store import (
            OwnStore, close_work_order, draft_work_order, record_poll)

        cases = (
            ("in_progress", "in_progress"),
            ("their_closed", "work_done"),
            ("own_done", "work_done"),
            ("own_released", "acknowledged"),
        )
        for kind, expected_resolve in cases:
            with self.subTest(kind=kind):
                d, card, _ = self._acknowledged_in_routing_exception()
                wo, out = draft_work_order(
                    self.conn, tenant_id=TENANT, card_id=card,
                    port=OwnStore(self.conn, TENANT))
                self.assertIsInstance(out, Created)
                if kind == "in_progress":
                    record_poll(self.conn, tenant_id=TENANT, wo_id=wo,
                                result=PollResult(their_ref=out.their_ref,
                                                  status="in_progress"))
                elif kind == "their_closed":
                    record_poll(self.conn, tenant_id=TENANT, wo_id=wo,
                                result=PollResult(their_ref=out.their_ref,
                                                  status="closed"))
                elif kind == "own_done":
                    close_work_order(self.conn, tenant_id=TENANT, wo_id=wo,
                                     cause="done", reason="repair finished",
                                     actor_ref=SEAT)
                elif kind == "own_released":
                    close_work_order(self.conn, tenant_id=TENANT, wo_id=wo,
                                     cause="released", reason="cmms silent",
                                     actor_ref=DISPATCH)
                self.assertEqual(self._tuple(card)[:2],
                                 ("routing_exception", "none"))
                r = d.post(f"/api/console/cards/{card}/route",
                           json={"owner_ref": "grounds-desk",
                                 "reason": "the grounds desk owns this lot"})
                self.assertEqual(r.status_code, 200, r.text)
                self.assertEqual(
                    self._tuple(card),
                    ("active", expected_resolve, "impact_assessing"))

    def test_refused_resolve_ack_during_manual_route_rolls_back_the_override(self):
        """`manual_route` and `resolve_ack` share one transaction: if
        `resolve_ack` is refused, the card stays in `routing_exception` and no
        `route.resolved` seal lands."""
        from packages.spine.route import apply as apply_mod

        real = apply_mod.commit_action

        def refusing(conn, tenant_id, card_id, action_name, payload, **kw):
            if action_name == "resolve_ack":
                kw["expect_resolve"] = "in_progress"
            return real(conn, tenant_id, card_id, action_name, payload, **kw)

        d, card, _ = self._acknowledged_in_routing_exception()
        before = self._record(card)
        with mock.patch.object(apply_mod, "commit_action", refusing):
            r = d.post(f"/api/console/cards/{card}/route",
                       json={"owner_ref": "grounds-desk",
                             "reason": "the grounds desk owns this lot"})
        self.assertEqual(r.status_code, 409, r.text)
        self.assertEqual(self._record(card), before)

        r = d.post(f"/api/console/cards/{card}/route",
                   json={"owner_ref": "grounds-desk",
                         "reason": "the grounds desk owns this lot"})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(
            self._tuple(card),
            ("active", "acknowledged", "impact_assessing"))


if __name__ == "__main__":
    unittest.main()
