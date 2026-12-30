"""Notices of one rank leave in the order they were approved.

The worker puts every notice approved since its last pass on the rail in one statement, so they shared one `created_at` and
a random `outbox_id` broke the tie; texts that waited came due at one moment, and the notice's id broke that tie. "Leave the
building" and its correction "stay in your room" could reach a phone the wrong way round. The ways that can fail, each a
witness below:

  (1) approved while the worker was away, for minutes or for hours;
  (2) approved while a pass reads the reports, before it sends;
  (3) held by a freeze and let go when it is lifted;
  (4) in a serious event, whose own schedule sorts the rail again and lets two ordinary notices through a beat;
  (5) a place on the rail is dated after the present, or before a notice that already stood there;
  (6) tried while the text service could not be reached, and sent on the pass after it is back;
  (7) kept for the end of the quiet hours, which is one moment for all of them;
  (8) tried in vain, and a new urgent notice waits beside them: the worker then asks for the corrections, the life-safety
      notices and the ordinary ones each with a query of its own, and one of them may keep the old order;
  (9) the same of the query for both upper ranks, which nothing in the product asks today.

The order is read at the text service: one person, one phone, `EACH` notices of each rank. They are approved in falling order
of their ids, so an order by id is wrong every time, and an order by chance is right once in 720 for one rank. Approval goes
round the ranks from the lowest, so the ranks must still come first. The worker's connection is the application role
`spine_app`, where row-level security binds; the desk's is the owner's. Fictional data only.
"""
import functools
import json
import os
import pathlib
import sys
import unittest
from datetime import timedelta, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.notify import provider  # noqa: E402
from packages.spine.notify.budget import SendBudget  # noqa: E402
from packages.spine.notify.confession import authorize_confession_send  # noqa: E402
from packages.spine.notify.correction import issue_correction  # noqa: E402
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.serious_event import activate_serious_event_mode  # noqa: E402
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import wired_campus as wc  # noqa: E402
from packages.spine.understand.client import CallResult  # noqa: E402
from packages.spine.understand.health_store import DbProviderHealth  # noqa: E402
from packages.spine.understand.prompts import prompts_for  # noqa: E402

T1 = wc.T1
RANKS = ("critical", "urgent", "routine")   # the order they leave in
EACH = 6


class ApprovedFirstGoesFirst(unittest.TestCase):
    wire = "fake"

    def setUp(self):
        self.addCleanup(db_util.stop_db)
        db_util.start_db()
        self.enterContext(mock.patch.dict(os.environ, SPINE_DATABASE_URL=db_util.DSN, SPINE_TENANT_ID=T1,
                                          SPINE_SESSION_SECRET="test-session-secret"))
        # A beat's seconds never run out here, however slow the machine is.
        self.enterContext(mock.patch.object(worker, "SendBudget", functools.partial(SendBudget, clock=lambda: 0.0)))
        from fastapi.testclient import TestClient
        from packages.spine.api.app import app
        self.client = TestClient(app)
        self.conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(self.conn.close)
        self.worker = worker._connect(db_util.DSN, T1)
        self.addCleanup(self.worker.close)
        self.worker.execute("SET ROLE spine_app")
        ontology = wc.open_release(self.conn)
        self.conn.execute("UPDATE spine.tenants SET timezone = 'UTC' WHERE tenant_id = %s", (T1,))
        self.quiet_hours(3, 4)   # away from the hour this runs at
        self.texts, self.on_first_prompt, self.reachable = [], None, True
        # One hall, one resident, one phone.
        self.resident = f"resident-{wc.letters()}"
        wc.drafted(self.conn, ontology, {self.resident: {}})
        self.hall = self.conn.execute(
            "SELECT node_id FROM spine.graph_nodes WHERE tenant_id = %s AND node_id LIKE 'space-wired-%%'",
            (T1,)).fetchone()[0]

    # ── the stubs ──────────────────────────────────────────────────────
    def open_send(self, **kwargs):
        if not self.reachable:
            raise provider.SendNotAttempted("the text service could not be reached")
        return provider._Later(self, kwargs)

    def send(self, *, endpoint, body, client_ref):
        self.texts.append((endpoint, client_ref))
        return f"SM{client_ref}"

    def prompts(self, *args, **kw):
        """The beat's own thread asks for the prompt and waits for it. A model call it would leave after some seconds."""
        act, self.on_first_prompt = self.on_first_prompt, None
        if act is not None:
            act()
        return prompts_for(*args, **kw)

    def model(self, step, prompt, on_progress):
        on_progress()
        answer = {"u1": {"campus_relevant": True, "emergency_like": False, "person_implicating": False},
                  "u2": {"leaf": "access.entrance"}, "u3": {"graph_release_ref": wc.RELEASE, "candidates": []},
                  "u4": {"urgency": "routine", "safety_adjacent": False, "person_implicating": False},
                  "u7": {"issue_description": "a light that is out"}}.get(step, {})
        return CallResult({"rationale": "The report says a light is out in a hall.", "confidence": 0.9, **answer},
                          100, 50, "stub-model")

    # ── the acts ───────────────────────────────────────────────────────
    def draft_one(self, rank):
        card = str(self.conn.execute(
            "INSERT INTO spine.cards (tenant_id, base) VALUES (%s,'triaged') RETURNING card_id", (T1,)).fetchone()[0])
        return assess_and_draft(self.conn, tenant_id=T1, card_id=card, entities=[self.hall], owner_ref=wc.OWNER,
                                now=wc.NOW, urgency=rank)["notice_id"]

    def draft(self):
        """`EACH` drafts of each rank for the same person, in falling order of their ids."""
        return {rank: sorted((self.draft_one(rank) for _ in range(EACH)), reverse=True) for rank in RANKS}

    def approve(self, drafts):
        for i in range(EACH):
            for rank in reversed(RANKS):
                wc.approve(self.client, drafts[rank][i])

    def beat(self, **kw):
        out = worker.beat(self.worker, tenant_id=T1, adapter=self, **kw)
        self.assertNotIn("dispatch", out["errors"], out["errors"])
        return out["dispatch"]

    def tried_in_vain(self, **more):
        """Every notice approved, and tried by a pass that could not reach the text service."""
        drafts = self.draft()
        self.approve(drafts)
        drafts.update(more)
        self.reachable = False
        self.assertEqual(len(self.beat()["dispatched"]), len(drafts) * EACH)
        self.assertEqual(self.texts, [])
        self.reachable = True
        return drafts

    def corrections(self):
        """`EACH` harm corrections, on the product's own road: a guidance text reaches the resident, a named human says what
        was wrong with it and whom it harmed, and authorizes the correction. In the order they were authorized."""
        guidance = [self.draft_one("urgent") for _ in range(EACH)]
        for notice in guidance:
            wc.approve(self.client, notice)
        self.beat()
        self.assertEqual(len(self.texts), EACH)
        self.texts.clear()
        fold_staging(self.conn, tenant_id=T1)
        seat = str(self.conn.execute("SELECT operator_id FROM spine.operators WHERE tenant_id = %s AND handle = %s",
                                     (T1, wc.SEAT)).fetchone()[0])
        out = []
        for notice in guidance:
            card = str(self.conn.execute("SELECT card_id FROM spine.notices WHERE tenant_id = %s AND notice_id = %s",
                                         (T1, notice)).fetchone()[0])
            sealed = "SELECT event_id FROM spine.events WHERE tenant_id = %s AND card_id = %s AND literal = %s"
            approved = str(self.conn.execute(sealed, (T1, card, "notice.approved")).fetchone()[0])
            issue_correction(self.conn, tenant_id=T1, card_id=card, corrects_event_id=approved, corrects_notice_id=notice,
                             reason="the floor range was wrong", actor_ref=wc.SEAT, harmed_recipients=[self.resident])
            fold_staging(self.conn, tenant_id=T1)
            issued = str(self.conn.execute(sealed, (T1, card, "correction.issued")).fetchone()[0])
            out.append(str(authorize_confession_send(
                self.conn, tenant_id=T1, card_id=card, correction_event_id=issued,
                expiry=wc.db_now(self.conn) + timedelta(days=2), authorizer={"operator_id": seat, "handle": wc.SEAT})))
        return out

    def quiet_hours(self, start, end):
        """The window, in hours from now."""
        now = wc.db_now(self.conn).astimezone(timezone.utc)
        self.conn.execute(
            "UPDATE spine.send_policy SET value = %s WHERE policy_key = 'quiet_hours'",
            (json.dumps({"start": f"{now + timedelta(hours=start):%H:%M}", "end": f"{now + timedelta(hours=end):%H:%M}"}),))

    def freeze(self, on):
        with self.conn.transaction():
            self.conn.execute("SELECT set_config('app.freeze_actor','dean-rivera',true), "
                              "set_config('app.freeze_reason','a drill',true)")
            self.conn.execute("INSERT INTO spine.tenant_send_freeze (tenant_id, frozen, reason) VALUES (%s, %s, 'a drill') "
                              "ON CONFLICT (tenant_id) DO UPDATE SET frozen = EXCLUDED.frozen", (T1, on))

    @staticmethod
    def places(*ranks):
        return [f"{rank} {i + 1}" for rank in ranks for i in range(EACH)]

    def assertLeftInOrder(self, drafts, expected=None):
        notice_of = dict(self.conn.execute(
            "SELECT delivery_id::text, notice_id::text FROM spine.delivery_projections WHERE tenant_id = %s",
            (T1,)).fetchall())
        rank_of = {n: rank for rank, ids in drafts.items() for n in ids}
        self.assertEqual(len({phone for phone, _ in self.texts}), 1, "one person, one phone")
        # As places in the order of approval: "critical 3" is the third critical notice that was approved.
        left = [f"{rank_of[n]} {drafts[rank_of[n]].index(n) + 1}" for n in (notice_of[ref] for _, ref in self.texts)]
        self.assertEqual(left, expected or self.places(*RANKS),
                         f"the phone got them in this order: {', '.join(left)}")

    # ── the witnesses ──────────────────────────────────────────────────
    def test_approved_while_the_worker_was_away(self):
        drafts = self.draft()
        self.approve(drafts)
        self.beat()
        self.assertLeftInOrder(drafts)

    def test_approved_while_a_pass_reads_reports(self):
        drafts = self.draft()
        r = self.client.post("/api/reports", json={
            "reporter_ref": "reader@example.edu", "content_text": "The light by the stair is out."})
        self.assertEqual(r.status_code, 200, r.text)
        self.on_first_prompt = lambda: self.approve(drafts)
        self.beat(understanding=worker.Understanding(
            call=self.model, prompts_for=self.prompts, model_for=lambda step: ("stub", "stub-model"),
            taxonomy_release=worker._taxonomy_release_in_force(self.conn), window_at=wc.AFTER_HOURS,
            health=DbProviderHealth(lambda: psycopg.connect(db_util.DSN, autocommit=True))))
        self.assertIsNone(self.on_first_prompt, "no report was read")
        self.assertLeftInOrder(drafts)

    def test_held_by_a_freeze_and_let_go(self):
        drafts = self.draft()
        self.approve(drafts)
        self.freeze(True)
        self.assertEqual(self.beat()["armed"], len(RANKS) * EACH)
        self.assertEqual(self.texts, [])
        self.freeze(False)
        self.beat()
        self.assertLeftInOrder(drafts)

    def test_in_a_serious_event(self):
        drafts = self.draft()
        activate_serious_event_mode(self.conn, tenant_id=T1, actor_ref=wc.SEAT, reason="a drill",
                                    now=worker.wall_clock(), ttl_minutes=120)
        self.approve(drafts)
        for _ in range(EACH):
            self.beat()
        self.assertLeftInOrder(drafts)

    def test_tried_while_the_text_service_could_not_be_reached(self):
        drafts = self.tried_in_vain()
        self.beat()
        self.assertLeftInOrder(drafts)

    def test_tried_in_vain_and_a_new_urgent_one_waits_beside_them(self):
        drafts = self.tried_in_vain(correction=self.corrections())
        drafts["new"] = [self.draft_one("urgent")]
        wc.approve(self.client, drafts["new"][0])
        self.beat()
        self.assertLeftInOrder(drafts, self.places("correction", "critical", "urgent") + ["new 1"] + self.places("routine"))

    def test_the_query_for_both_upper_ranks(self):
        drafts = self.tried_in_vain()
        worker.release_deferred(self.worker, tenant_id=T1, adapter=self, send_clock=worker.wall_clock(),
                                priority_tier="priority")
        self.assertLeftInOrder(drafts, self.places("critical", "urgent"))

    def test_kept_for_the_end_of_the_quiet_hours(self):
        self.quiet_hours(-1, 1)
        drafts = self.draft()
        self.approve(drafts)
        self.beat()
        self.assertEqual(len(self.texts), (len(RANKS) - 1) * EACH, "the routine ones wait")
        self.beat(send_clock=worker.wall_clock() + timedelta(hours=2))
        self.assertLeftInOrder(drafts)

    def test_no_place_on_the_rail_is_after_the_present_or_before_one_that_stood_there(self):
        first, then = self.draft(), self.draft()
        places = []
        for drafts in (first, then):
            self.approve(drafts)
            with self.worker.transaction():
                worker._arm_approved(self.worker, tenant_id=T1)
                places.append(self.worker.execute(
                    "SELECT min(created_at), max(created_at), now() FROM spine.outbox WHERE tenant_id = %s "
                    "AND payload_ref->>'notice_id' = ANY(%s)",
                    (T1, [n for ids in drafts.values() for n in ids])).fetchone())
        for _, last, present in places:
            self.assertLessEqual(last, present)
        self.assertGreater(places[1][0], places[0][1])


if __name__ == "__main__":
    unittest.main()
