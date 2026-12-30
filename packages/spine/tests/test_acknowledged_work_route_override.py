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
from __future__ import annotations

import json
import os
import pathlib
import sys
import unittest
import uuid
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402

from packages.spine.assign.store import (  # noqa: E402
    acknowledge,
    assign_card,
    reassign,
    stale_assignments,
)
from packages.spine.escalation import sweep_stale  # noqa: E402
from packages.spine.route.apply import override, route_card  # noqa: E402
from packages.spine.route.resolve import Assignment  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.workorder.contract import Created, PollResult  # noqa: E402
from packages.spine.workorder.store import (  # noqa: E402
    OwnStore,
    close_work_order,
    draft_work_order,
    record_poll,
)

REPO = pathlib.Path(__file__).resolve().parents[3]
#: This file's own campus (unclaimed across packages/spine/tests when written).
TENANT = "00000000-0000-4000-8000-000000000706"
#: Rival synthetic campus for #931 cross-tenant isolation witnesses.
OTHER_TENANT = "00000000-0000-4000-8000-000000000707"
#: The seeded sandbox password (migration 0092, documented there in the open).
PW = "meridian-sandbox"
DISPATCH = "dispatch-desk"
SEAT = "facilities-day"
ALT_SEAT = "facilities-night"
GRAPH_RELEASE = "route-override-acked-graph/v0"
ONTOLOGY_RELEASE = "synthetic-campus-ontology/v0"
ASSET_NODE = "asset-lock-aspen"
SEAT_NODE = "seat-security-day"
POLICY_NODE = "policy-security-std"
ISSUE_CLASS = "condition.security_hardware"
ATTEST_CODE = "effect_requires_instrumented_or_regulated_test"
ATTEST_EVIDENCE = (
    "witnessed Aspen Hall entrance hardware replacement and latch test "
    "(record SEC-931)"
)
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
            for seat in (DISPATCH, SEAT, ALT_SEAT):
                cur.execute(
                    "INSERT INTO spine.operators (tenant_id, handle, "
                    "display_name, password_hash) VALUES (%s,%s,%s,"
                    "crypt(%s,gen_salt('bf')))", (TENANT, seat, seat, PW))
            # Minimal deterministic graph release for TENANT so `route_card()`
            # resolves `ISSUE_CLASS` on `ASSET_NODE` in every calendar window.
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s,'graph','test','2026-08-03',"
                "'synthetic campus graph for #931') ON CONFLICT DO NOTHING",
                (GRAPH_RELEASE,))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,%s) "
                "ON CONFLICT DO NOTHING",
                (TENANT, GRAPH_RELEASE, ONTOLOGY_RELEASE,
                 '{"source": "synthetic fixture (#931)"}'))
            prov = (
                '{"source_document": "route-override-acked-plan-v0.pdf", '
                '"page": 1, "ingestion_run": "w-931"}'
            )
            for node_id, node_type, label, attrs in (
                (ASSET_NODE, "asset", "Aspen Hall entrance hardware", "{}"),
                (SEAT_NODE, "duty_seat", "Security hardware duty desk",
                 '{"contact": "security-desk@example.edu", "phone": "+12015550142"}'),
                (POLICY_NODE, "escalation_policy", "Standard security SLA",
                 '{"ack_minutes": {"emergency": 5, "urgent": 15, "normal": 120}, '
                 '"sla_minutes": {"emergency": 30, "urgent": 240, "normal": 1440}}'),
            ):
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                    "ontology_release, node_id, node_type, label, "
                    "epistemic_class, provenance, attrs) VALUES "
                    "(%s,%s,%s,%s,%s,%s,'asserted_fact',%s::jsonb,%s::jsonb) "
                    "ON CONFLICT DO NOTHING",
                    (TENANT, GRAPH_RELEASE, ONTOLOGY_RELEASE, node_id,
                     node_type, label, prov, attrs))
            for edge_type, src, dst, attrs in (
                ("route_to", ASSET_NODE, SEAT_NODE,
                 json.dumps({"issue_class": ISSUE_CLASS})),
                ("governed_by", SEAT_NODE, POLICY_NODE, "{}"),
            ):
                cur.execute(
                    "INSERT INTO spine.graph_edges (tenant_id, release_id, "
                    "ontology_release, edge_type, src_node, dst_node, "
                    "epistemic_class, provenance, attrs) VALUES "
                    "(%s,%s,%s,%s,%s,%s,'asserted_fact',%s::jsonb,%s::jsonb) "
                    "ON CONFLICT DO NOTHING",
                    (TENANT, GRAPH_RELEASE, ONTOLOGY_RELEASE, edge_type,
                     src, dst, prov, attrs))
            # Rival synthetic tenant for cross-tenant isolation witness.
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s,'route-override-acked-other',"
                "'Other Route Override College',true) ON CONFLICT DO NOTHING",
                (OTHER_TENANT,))
            cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                        (OTHER_TENANT,))
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, "
                "display_name, password_hash) VALUES (%s,%s,%s,"
                "crypt(%s,gen_salt('bf'))) ON CONFLICT DO NOTHING",
                (OTHER_TENANT, SEAT, SEAT, PW))
            cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                        (TENANT,))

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
        """FINDING 2 (#931). Routed after its acknowledgement, the card opens
        at `acknowledged` rather than stranding at `owner_assigned`, so their
        `in_progress` and `closed` walk cleanly to `work_done`.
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

    # ── #931 helpers ──────────────────────────────────────────────────
    def _db_now(self) -> datetime:
        with self.conn.cursor() as cur:
            cur.execute("SELECT now()")
            return cur.fetchone()[0]

    def _new_card(self, base: str = "triaged", *, tenant: str = TENANT) -> str:
        with self.conn.cursor() as cur:
            if tenant != TENANT:
                cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                            (tenant,))
            try:
                cur.execute(
                    "INSERT INTO spine.cards (tenant_id, base) VALUES (%s,%s) "
                    "RETURNING card_id",
                    (tenant, base))
                return str(cur.fetchone()[0])
            finally:
                if tenant != TENANT:
                    cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                                (TENANT,))

    def _acknowledged_in_base(self, base: str, *, on_behalf: bool = False):
        """Create a card in `base`, assign it to `SEAT`, and acknowledge it
        (either by `SEAT` or on behalf by `DISPATCH`) through the console."""
        d = self._client(DISPATCH)
        card = self._new_card(base)
        r = d.post(f"/api/console/cards/{card}/assign",
                   json={"assignee_ref": SEAT, "ack_minutes": 30})
        self.assertEqual(r.status_code, 200, r.text)
        aid = r.json()["assignment_id"]
        if on_behalf:
            r = d.post(
                f"/api/console/assignments/{aid}/acknowledge-on-behalf",
                json={"reason": "facilities-day confirmed on campus radio"})
        else:
            r = self._client(SEAT).post(
                f"/api/console/assignments/{aid}/acknowledge", json={})
        self.assertEqual(r.status_code, 200, r.text)
        return d, card, aid

    def _route_via_graph(
        self,
        card: str,
        *,
        conn=None,
        tenant_id: str = TENANT,
        now: datetime | None = None,
        issue_class_run: str | None = None,
    ):
        return route_card(
            conn if conn is not None else self.conn,
            tenant_id=tenant_id,
            card_id=card,
            issue_class=ISSUE_CLASS,
            entities=[ASSET_NODE],
            urgency="urgent",
            calendar_window="business_hours",
            now=now if now is not None else self._db_now(),
            issue_class_run=issue_class_run,
        )

    def _open_tasks(self, card: str) -> list[tuple[str, bool]]:
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT kind, resolved_at IS NULL FROM spine.escalation_tasks "
                "WHERE tenant_id = %s AND card_id = %s ORDER BY kind",
                (TENANT, card))
            return cur.fetchall()

    def _stale_pending(self, card: str) -> bool:
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT stale_pending FROM spine.cards "
                "WHERE tenant_id = %s AND card_id = %s",
                (TENANT, card))
            return cur.fetchone()[0]

    # ── #931 expanded PG18 integration coverage ───────────────────────
    def test_route_card_on_pre_acknowledged_card_walks_to_work_done_and_verified(
        self,
    ):
        """#931: Normal successful routing (`route_card` / `routing_success`
        out of `triaged`) on an already-acknowledged card opens at
        `('active', 'acknowledged')` with zero extra seals, walks
        `in_progress -> closed` to `('active', 'work_done')`, and completes
        verification (`attest_verification` -> `verified_resolved`)."""
        d, card, aid = self._acknowledged_in_base("triaged")
        self.assertEqual(self._tuple(card), ("triaged", "none", "none"))
        before = self._record(card)

        outcome = self._route_via_graph(card, issue_class_run=str(uuid.uuid4()))
        self.assertIsInstance(outcome, Assignment)
        self.assertEqual(outcome.owner_ref, SEAT_NODE)
        self.assertEqual(self._tuple(card), ("active", "acknowledged", "impact_assessing"))

        after = self._record(card)
        self.assertEqual(after["rows"], before["rows"])
        self.assertEqual([row[:3] for row in after["rows"]],
                         [(aid, "assignee_acknowledged", SEAT)])
        self.assertEqual(
            [lit for lit, _ in after["staged"]],
            sorted(["assign.assigned", "assign.acknowledged", "route.resolved"]),
        )

        wo, out = draft_work_order(self.conn, tenant_id=TENANT, card_id=card,
                                   port=OwnStore(self.conn, TENANT))
        self.assertIsInstance(out, Created)
        record_poll(self.conn, tenant_id=TENANT, wo_id=wo,
                    result=PollResult(their_ref=out.their_ref,
                                      status="in_progress"))
        self.assertEqual(self._tuple(card)[:2], ("active", "in_progress"))
        record_poll(self.conn, tenant_id=TENANT, wo_id=wo,
                    result=PollResult(their_ref=out.their_ref,
                                      status="closed"))
        self.assertEqual(self._tuple(card)[:2], ("active", "work_done"))

        # Next step on the track: operator attestation reaches verified_resolved.
        r = d.post(
            f"/api/console/cards/{card}/attest-verification",
            json={"reason_code": ATTEST_CODE, "evidence": ATTEST_EVIDENCE},
        )
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(r.json()["resolve"], "verified_resolved")
        self.assertEqual(self._tuple(card)[:2], ("active", "verified_resolved"))

    def test_acknowledge_on_behalf_before_override_and_route_card_walks_to_work_done(
        self,
    ):
        """#931: `acknowledge_on_behalf` before `override` AND before
        `route_card` opens at `('active', 'acknowledged')`, preserves
        `assign.acknowledged_on_behalf` with zero extra seals, and walks to
        `('active', 'work_done')`."""
        for mode in ("override", "route_card"):
            with self.subTest(mode=mode):
                base = "routing_exception" if mode == "override" else "triaged"
                d, card, aid = self._acknowledged_in_base(base, on_behalf=True)
                before = self._record(card)
                self.assertEqual(
                    [lit for lit, _ in before["staged"]],
                    sorted(["assign.assigned", "assign.acknowledged_on_behalf"]),
                )

                if mode == "override":
                    r = d.post(
                        f"/api/console/cards/{card}/route",
                        json={"owner_ref": "grounds-desk",
                              "reason": "grounds desk owns this walkway"},
                    )
                    self.assertEqual(r.status_code, 200, r.text)
                else:
                    outcome = self._route_via_graph(card)
                    self.assertIsInstance(outcome, Assignment)

                self.assertEqual(
                    self._tuple(card), ("active", "acknowledged", "impact_assessing"))
                after = self._record(card)
                self.assertEqual(after["rows"], before["rows"])
                self.assertEqual(after["rows"][0][0], aid)
                self.assertEqual(after["rows"][0][1], "assignee_acknowledged")
                self.assertEqual(after["rows"][0][4], DISPATCH)
                self.assertEqual(
                    [lit for lit, _ in after["staged"]],
                    sorted([
                        "assign.assigned",
                        "assign.acknowledged_on_behalf",
                        "route.resolved",
                    ]),
                )

                wo, out = draft_work_order(
                    self.conn, tenant_id=TENANT, card_id=card,
                    port=OwnStore(self.conn, TENANT))
                self.assertIsInstance(out, Created)
                for status in ("in_progress", "closed"):
                    record_poll(
                        self.conn, tenant_id=TENANT, wo_id=wo,
                        result=PollResult(their_ref=out.their_ref,
                                          status=status))
                self.assertEqual(
                    self._tuple(card)[:2], ("active", "work_done"))

    def test_preexisting_work_order_before_override_and_route_card_advances_accurately(
        self,
    ):
        """#931: Pre-existing work order at `status_synced` or finished `closed`
        (both `record_poll` foreign `closed` and `close_work_order(...,
        cause='done')`) before `override`/`route_card` lands at `in_progress`
        / `work_done`, while `close_work_order(..., cause='released')` stops
        at `acknowledged`."""
        cases = (
            ("status_synced", "in_progress"),
            ("poll_closed", "work_done"),
            ("close_done", "work_done"),
            ("close_released", "acknowledged"),
        )
        for mode in ("override", "route_card"):
            base = "routing_exception" if mode == "override" else "triaged"
            for wo_case, expected_resolve in cases:
                with self.subTest(mode=mode, wo_case=wo_case):
                    d, card, _ = self._acknowledged_in_base(base)
                    wo, out = draft_work_order(
                        self.conn, tenant_id=TENANT, card_id=card,
                        port=OwnStore(self.conn, TENANT))
                    self.assertIsInstance(out, Created)
                    if wo_case == "status_synced":
                        record_poll(
                            self.conn, tenant_id=TENANT, wo_id=wo,
                            result=PollResult(their_ref=out.their_ref,
                                              status="in_progress"))
                    elif wo_case == "poll_closed":
                        record_poll(
                            self.conn, tenant_id=TENANT, wo_id=wo,
                            result=PollResult(their_ref=out.their_ref,
                                              status="closed"))
                    elif wo_case == "close_done":
                        close_work_order(
                            self.conn, tenant_id=TENANT, wo_id=wo,
                            cause="done",
                            reason="hardware replaced and tested",
                            actor_ref=SEAT)
                    elif wo_case == "close_released":
                        close_work_order(
                            self.conn, tenant_id=TENANT, wo_id=wo,
                            cause="released",
                            reason="re-issued under separate vendor contract",
                            actor_ref=SEAT)
                    # Card is still pre-track until route/override runs.
                    self.assertEqual(self._tuple(card)[:2], (base, "none"))

                    if mode == "override":
                        r = d.post(
                            f"/api/console/cards/{card}/route",
                            json={"owner_ref": "grounds-desk",
                                  "reason": "grounds desk owns this lot"},
                        )
                        self.assertEqual(r.status_code, 200, r.text)
                    else:
                        outcome = self._route_via_graph(card)
                        self.assertIsInstance(outcome, Assignment)

                    self.assertEqual(
                        self._tuple(card)[:2], ("active", expected_resolve))

    def test_ordinary_order_control_route_then_assign_ack_and_wo_walk(self):
        """#931 control: ordinary ordering (route/override -> assign -> ack ->
        WO `in_progress` -> `closed` -> `work_done`) remains untouched."""
        for mode in ("route_card", "override"):
            with self.subTest(mode=mode):
                d = self._client(DISPATCH)
                base = "triaged" if mode == "route_card" else "routing_exception"
                card = self._new_card(base)
                if mode == "route_card":
                    outcome = self._route_via_graph(card)
                    self.assertIsInstance(outcome, Assignment)
                else:
                    r = d.post(
                        f"/api/console/cards/{card}/route",
                        json={"owner_ref": "grounds-desk",
                              "reason": "grounds desk owns this lot"},
                    )
                    self.assertEqual(r.status_code, 200, r.text)
                self.assertEqual(
                    self._tuple(card)[:2], ("active", "owner_assigned"))

                r = d.post(f"/api/console/cards/{card}/assign",
                           json={"assignee_ref": SEAT, "ack_minutes": 30})
                self.assertEqual(r.status_code, 200, r.text)
                aid = r.json()["assignment_id"]
                r = self._client(SEAT).post(
                    f"/api/console/assignments/{aid}/acknowledge", json={})
                self.assertEqual(r.status_code, 200, r.text)
                self.assertEqual(
                    self._tuple(card)[:2], ("active", "acknowledged"))

                wo, out = draft_work_order(
                    self.conn, tenant_id=TENANT, card_id=card,
                    port=OwnStore(self.conn, TENANT))
                self.assertIsInstance(out, Created)
                record_poll(
                    self.conn, tenant_id=TENANT, wo_id=wo,
                    result=PollResult(their_ref=out.their_ref,
                                      status="in_progress"))
                self.assertEqual(
                    self._tuple(card)[:2], ("active", "in_progress"))
                record_poll(
                    self.conn, tenant_id=TENANT, wo_id=wo,
                    result=PollResult(their_ref=out.their_ref,
                                      status="closed"))
                self.assertEqual(
                    self._tuple(card)[:2], ("active", "work_done"))

    def test_second_ack_and_reassignment_refused_after_pre_acked_route_or_override(
        self,
    ):
        """#931 / Ruling 245: after pre-acked `override` or `route_card`, a
        second acknowledgement and any reassignment still return 409 and write
        nothing."""
        for mode in ("override", "route_card"):
            with self.subTest(mode=mode):
                base = "routing_exception" if mode == "override" else "triaged"
                d, card, aid = self._acknowledged_in_base(base)
                if mode == "override":
                    r = d.post(
                        f"/api/console/cards/{card}/route",
                        json={"owner_ref": "grounds-desk",
                              "reason": "grounds desk owns this lot"},
                    )
                    self.assertEqual(r.status_code, 200, r.text)
                else:
                    outcome = self._route_via_graph(card)
                    self.assertIsInstance(outcome, Assignment)
                self.assertEqual(
                    self._tuple(card)[:2], ("active", "acknowledged"))
                snap = self._record(card)

                r_ack2 = self._client(SEAT).post(
                    f"/api/console/assignments/{aid}/acknowledge", json={})
                self.assertEqual(r_ack2.status_code, 409, r_ack2.text)

                r_reassign = d.post(
                    f"/api/console/assignments/{aid}/reassign",
                    json={"assignee_ref": ALT_SEAT,
                          "ack_minutes": 30,
                          "reason": "attempting reassignment after ack"},
                )
                self.assertEqual(r_reassign.status_code, 409, r_reassign.text)
                self.assertEqual(self._record(card), snap)

    def test_stale_work_sweep_preserved_for_unacked_and_unassigned_routed_cards(
        self,
    ):
        """#931: unacknowledged (including after a prior `'reassigned'` history
        row) and unassigned cards routed via `override` or `route_card` stay at
        `('active', 'owner_assigned')` and remain caught by `stale_assignments`
        and `escalation.sweep_stale`."""
        db_now = self._db_now()

        # (a) Assigned-but-unacked cards (with prior 'reassigned' history row)
        unacked_cards: list[str] = []
        for mode in ("override", "route_card"):
            base = "routing_exception" if mode == "override" else "triaged"
            card = self._new_card(base)
            named = assign_card(
                self.conn,
                tenant_id=TENANT,
                card_id=card,
                assignee_ref=ALT_SEAT,
                assigned_by=DISPATCH,
                ack_deadline=db_now - timedelta(minutes=25),
                now=db_now - timedelta(minutes=55),
            )
            reassign(
                self.conn,
                tenant_id=TENANT,
                card_id=card,
                assignment_id=named,
                new_assignee_ref=SEAT,
                by=DISPATCH,
                reason="shift handover before routing",
                ack_deadline=db_now - timedelta(minutes=10),
                now=db_now - timedelta(minutes=40),
            )
            if mode == "override":
                override(
                    self.conn,
                    tenant_id=TENANT,
                    card_id=card,
                    owner_ref="grounds-desk",
                    actor_ref=DISPATCH,
                    reason="grounds desk owns this lot",
                )
            else:
                outcome = self._route_via_graph(card, now=db_now)
                self.assertIsInstance(outcome, Assignment)
            self.assertEqual(
                self._tuple(card)[:2], ("active", "owner_assigned"))
            unacked_cards.append(card)

        stale_ids = {
            s.card_id
            for s in stale_assignments(self.conn, tenant_id=TENANT, now=db_now)
        }
        for card in unacked_cards:
            self.assertIn(card, stale_ids)

        # (b) Unassigned cards routed via override (aged past 240m fallback)
        #     and route_card (sealed 15m ack_deadline already expired).
        unassigned_override = self._new_card("routing_exception")
        with self.conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.cards SET created_at = now() - interval '300 minutes' "
                "WHERE tenant_id = %s AND card_id = %s",
                (TENANT, unassigned_override),
            )
        override(
            self.conn,
            tenant_id=TENANT,
            card_id=unassigned_override,
            owner_ref="grounds-desk",
            actor_ref=DISPATCH,
            reason="grounds desk owns this lot",
        )
        self.assertEqual(
            self._tuple(unassigned_override)[:2], ("active", "owner_assigned"))

        unassigned_route = self._new_card("triaged")
        outcome = self._route_via_graph(
            unassigned_route, now=db_now - timedelta(hours=2))
        self.assertIsInstance(outcome, Assignment)
        self.assertEqual(
            self._tuple(unassigned_route)[:2], ("active", "owner_assigned"))

        sweep_stale(self.conn, tenant_id=TENANT)

        for card in unacked_cards:
            self.assertIn(("assignment_ack", True), self._open_tasks(card))
            self.assertTrue(self._stale_pending(card))
        for card in (unassigned_override, unassigned_route):
            self.assertIn(
                ("card_waiting_owner_assigned", True), self._open_tasks(card))
            self.assertTrue(self._stale_pending(card))

    def test_cross_tenant_acknowledged_row_never_advances_this_tenants_card(
        self,
    ):
        """#931: an `assignee_acknowledged` row in a rival synthetic tenant
        cannot advance this tenant's cards, and RLS / `assert_session_tenant`
        block cross-tenant routing under `spine_app`."""
        db_now = self._db_now()
        other_exc = self._new_card("routing_exception", tenant=OTHER_TENANT)
        other_tri = self._new_card("triaged", tenant=OTHER_TENANT)
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                        (OTHER_TENANT,))
        try:
            for other_card in (other_exc, other_tri):
                aid = assign_card(
                    self.conn,
                    tenant_id=OTHER_TENANT,
                    card_id=other_card,
                    assignee_ref=SEAT,
                    assigned_by=DISPATCH,
                    ack_deadline=db_now + timedelta(minutes=30),
                    now=db_now,
                )
                acknowledge(
                    self.conn,
                    tenant_id=OTHER_TENANT,
                    card_id=other_card,
                    assignment_id=aid,
                    now=db_now + timedelta(minutes=1),
                )
        finally:
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                            (TENANT,))

        own_exc = self._new_card("routing_exception", tenant=TENANT)
        own_tri = self._new_card("triaged", tenant=TENANT)

        with psycopg.connect(APP_DSN, autocommit=True) as app_conn:
            with app_conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                            (TENANT,))
            override(
                app_conn,
                tenant_id=TENANT,
                card_id=own_exc,
                owner_ref="grounds-desk",
                actor_ref=DISPATCH,
                reason="grounds desk owns this lot",
            )
            outcome = self._route_via_graph(own_tri, conn=app_conn, now=db_now)
            self.assertIsInstance(outcome, Assignment)

            self.assertEqual(
                self._tuple(own_exc)[:2], ("active", "owner_assigned"))
            self.assertEqual(
                self._tuple(own_tri)[:2], ("active", "owner_assigned"))

            # Cross-tenant routing attempt with TENANT session is refused.
            with self.assertRaises(ValueError):
                override(
                    app_conn,
                    tenant_id=OTHER_TENANT,
                    card_id=other_exc,
                    owner_ref="grounds-desk",
                    actor_ref=DISPATCH,
                    reason="cross-tenant attempt",
                )
            with self.assertRaises(ValueError):
                self._route_via_graph(
                    other_tri,
                    conn=app_conn,
                    tenant_id=OTHER_TENANT,
                    now=db_now,
                )

        # Rival tenant's cards remain untouched.
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                        (OTHER_TENANT,))
            try:
                cur.execute(
                    "SELECT base, resolve FROM spine.cards "
                    "WHERE tenant_id = %s AND card_id = %s",
                    (OTHER_TENANT, other_exc),
                )
                self.assertEqual(cur.fetchone(), ("routing_exception", "none"))
                cur.execute(
                    "SELECT base, resolve FROM spine.cards "
                    "WHERE tenant_id = %s AND card_id = %s",
                    (OTHER_TENANT, other_tri),
                )
                self.assertEqual(cur.fetchone(), ("triaged", "none"))
            finally:
                cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                            (TENANT,))


if __name__ == "__main__":
    unittest.main()
