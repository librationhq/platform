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

    @unittest.expectedFailure
    def test_a_card_acknowledged_before_its_track_opened_still_WALKS_to_work_done(self):
        """FINDING 2 (OPEN: there before #706, which neither touches nor
        reaches it). Routed after its acknowledgement, the card opens at
        `owner_assigned` beneath it; `resolve_ack`'s one caller is the
        acknowledgement already spent, and every other walker starts at
        `acknowledged`, so their `in_progress` and `closed` leave it there.
        EXPECTED_FAILURE: #931 (#706 attack, finding 2): a card whose assignment was acknowledged before its resolve track opened walks that track, because the act that opens it (here the manual route) refuses or opens it at `acknowledged`, so their in_progress and closed reach work_done
        EXPECTED_FAILURE_PATH: packages/spine/route/apply.py
        EXPECTED_FAILURE_PATH: packages/spine/assign/store.py
        """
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


if __name__ == "__main__":
    unittest.main()
