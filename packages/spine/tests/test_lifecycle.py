"""D6 — THE ACTS THAT LET A NOTICE END (Q-30, ruled: build order D6 first).

Until this slice, nothing in the system could end a notice. Every writer
of `spine.notices.state` stopped at `notice_active`: ops clears a water
outage in four hours and the institution's own page says "in effect" for
six more days, because `run_send`'s 7-day seed clock was the only ending.
The four endings have been ratified everywhere EXCEPT in an act: 0003's
CHECK carries the states, 0002 carries the literals (`notice.resolved`,
`notice.expired`, `notice.withdrawn`, `notice.rejected`), the statespec
carries the edges, and the notice page renders all four honestly — to
rows no production path could reach. D6 is the writer all of that has
been waiting for.

THE RATIFIED EDGES, from `statespec/model.py`, not invented:
  * resolve: notice_active → notice_resolved — "the honest lifecycle
    end; its audience is SERVED";
  * expire: notice_active → expired — same law;
  * withdraw: draft/pending_approval → withdrawn — "§5.9 (B-4): drafter
    abandons pre-approval — a DRAFT-side terminal; terminates the draft,
    NEVER the audience obligation";
  * reject: draft/pending_approval → rejected — "approver declines";
    the same from-states as withdraw since D-081 (founder, 2026-08-14:
    "WIDEN REFUSE TO MATCH SIGN"), which is what B-4 always called them
    both — DRAFT-side terminals.

THE COVENANT'S SHAPE, from `record_approval`'s own pattern: a named human
(non-blank), a non-empty reason, the state move and its seal in ONE
transaction.

THE HELD-ROW HALF IS THE SAME ACT: a resolved notice's still-queued rows
are WITHDRAWN-NOT-SENT — moved to `endpoint_suppressed` with the reason
on the row (the `declaration_revoked` precedent already made that state
the record's never-sent-with-a-reason terminal; a NEW state would be
unratified vocabulary). `verify_hold_epoch`'s state leg and
`release_deferred`'s scan then have nothing to skip: the rows are ENDED,
not stranded.
"""
import json
import os
import pathlib
import sys
import threading
import time
import unittest
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.notify.compose import record_approval  # noqa: E402
from packages.spine.notify.confession import (  # noqa: E402
    compose_and_approve_confession, mint_correction_audience)
from packages.spine.notify.correction import (  # noqa: E402
    issue_correction, reopen_for_correction)
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.lifecycle import (  # noqa: E402
    complete_protect, expire_due_notices, expire_notice, reject_notice, resolve_notice,
    withdraw_notice, withdraw_from_approved_notice)
from packages.spine.notify.send import _activate, _move  # noqa: E402
from packages.spine.notify.dispatch import EpochStale  # noqa: E402
from packages.spine.notify.reassess import reassess_notice  # noqa: E402
from packages.spine.notify.send import release_deferred  # noqa: E402
from packages.spine.protect import discharge_audience  # noqa: E402
from packages.spine.route.apply import commit_action  # noqa: E402
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
RELEASE = "lifecycle-graph/v1"
NOW = datetime(2026, 8, 6, 14, 0, tzinfo=timezone.utc)
_NA1_AUTHORIZER = {"operator_id": "00000000-0000-4000-8000-0000000000a1",
                   "handle": "ops-lead"}
#: The seeded sandbox password (migration 0092), for the acting-route tests.
PW = "meridian-sandbox"
#: The tuple `routing_success` leaves — (base, resolve, protect) — where
#: `assess_and_draft` meets a real card (D-6's witnesses start here).
ROUTED = ("active", "owner_assigned", "impact_assessing")


class Adapter:
    wire = "fake"

    def __init__(self):
        self.sent = []

    def send(self, *, endpoint, body, client_ref):
        self.sent.append(endpoint)
        return f"SM-{client_ref[:8]}"


def initialize_lifecycle(cls):
    os.environ["SPINE_DATABASE_URL"] = db_util.DSN
    os.environ["SPINE_TENANT_ID"] = T1
    # A FIXED signing secret so the acting-route tests (withdraw-from-
    # approved behind require_operator) can sign in deterministically.
    os.environ["SPINE_SESSION_SECRET"] = "test-session-secret"
    from fastapi.testclient import TestClient

    from packages.spine.api.app import app
    cls.client = TestClient(app)
    cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
    with cls.conn.cursor() as cur:
        cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
        cur.execute("SELECT release_id FROM spine.ontology_types "
                    "WHERE kind='edge' LIMIT 1")
        cls.ontology = cur.fetchone()[0]
        cur.execute(
            "INSERT INTO spine.releases (release_id, kind, ratified_by, "
            "ratified_at, note) VALUES (%s,'graph','founder (D6)',"
            "'2026-08-07','the lifecycle campus') ON CONFLICT DO NOTHING",
            (RELEASE,))
        cur.execute(
            "INSERT INTO spine.graph_releases (tenant_id, release_id, "
            "ontology_release, compiled_from) VALUES (%s,%s,%s,%s) "
            "ON CONFLICT DO NOTHING",
            (T1, RELEASE, cls.ontology,
             '{"source":"synthetic fixture","ingestion_run":"d6"}'))
        for sfx in ("res", "exp", "wd", "rej", "held", "page", "guard",
                    # safety fork #1 (withdraw-from-approved) fixtures:
                    "wfa", "fly", "cas1", "cas2", "blank", "route",
                    "noauth", "bodyname", "route409", "route422",
                    "forbidbody",
                    # D-6 (the protect track): "nobody" is a place no
                    # member is attached to — a zero-audience estimate.
                    "served", "fx1", "nobody", "offtrack",
                    # U11f (the protect track's remaining laws).
                    "apprv", "conf", "confg", "rerun",
                    # U11g (off the live span, the reopen, reassess).
                    "offspan", "reopen", "reas",
                    # U11h (a draft off the span; the orphan; P6).
                    "livectl", "left0", "left1", "orphan", "p6",
                    # U11j (a reopened card's stale draft; the race).
                    "reop0", "reop1", "race0", "race1",
                    # R-1 (the rail's card predicate).
                    "r1arm", "fexzero", "fexclock", "fexflight", "fexactive",
                    "fexrace", "fexbad", "fexgood"):
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                "ontology_release, node_id, node_type, label, "
                "epistemic_class, provenance) VALUES "
                "(%s,%s,%s,%s,'space',%s,'asserted_fact',%s) "
                "ON CONFLICT DO NOTHING",
                (T1, RELEASE, cls.ontology, f"space-d6-{sfx}",
                 f"Lifecycle Hall {sfx}",
                 '{"source_document": "plan.pdf"}'))


class Lifecycle(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        initialize_lifecycle(cls)

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()

    def _drafted(self, sfx, phone="+12015550190", routed=False):
        space = f"space-d6-{sfx}"
        with self.conn.cursor() as cur:
            base, resolve, protect = (
                ROUTED if routed else ("triaged", "none", "none"))
            cur.execute("INSERT INTO spine.cards (tenant_id, base, resolve, "
                        "protect) VALUES (%s,%s,%s,%s) RETURNING card_id",
                        (T1, base, resolve, protect))
            card = str(cur.fetchone()[0])
            ref = f"d6-{sfx}-00"
            cur.execute(
                "INSERT INTO spine.memberships (tenant_id, member_ref, "
                "entity_ref, relation, valid_from, source, as_of, "
                "mirrored_at) VALUES (%s,%s,%s,'residence',%s,'sis.housing',"
                "%s,%s) ON CONFLICT DO NOTHING",
                (T1, ref, space, NOW - timedelta(days=30),
                 NOW - timedelta(hours=1), NOW))
            cur.execute(
                "INSERT INTO spine.member_contacts (tenant_id, member_ref, "
                "channel, endpoint, source, as_of, mirrored_at) "
                "SELECT %s,%s,'sms',%s,'sis.contacts',%s,%s WHERE NOT "
                "EXISTS (SELECT 1 FROM spine.member_contacts WHERE "
                "member_ref = %s AND superseded_at IS NULL)",
                (T1, ref, phone, NOW - timedelta(hours=1), NOW, ref))
        drafted = assess_and_draft(self.conn, tenant_id=T1, card_id=card,
                                   entities=[space], owner_ref="ops-lead",
                                   now=NOW)
        return drafted["notice_id"], card, ref

    def _active(self, sfx, phone="+12015550190", held_until=None, routed=False):
        """A notice_active notice, optionally with one still-held row."""
        notice, card, ref = self._drafted(sfx, phone, routed=routed)
        record_approval(self.conn, tenant_id=T1, notice_id=notice,
                        approver_ref="dean-rivera",
                        reason="the outage affects Lifecycle Hall")
        with self.conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.notices SET state = 'dispatching', "
                "expiry = COALESCE(expiry, now() + interval '7 days') "
                "WHERE notice_id = %s", (notice,))
            if held_until is not None:
                cur.execute(
                    "INSERT INTO spine.delivery_projections (tenant_id, "
                    "notice_id, recipient_ref, channel, endpoint, state, "
                    "deferred_until, detail) VALUES (%s,%s,%s,'sms',%s,"
                    "'queued',%s,'held for quiet hours')",
                    (T1, notice, ref, phone, held_until))
            cur.execute("UPDATE spine.notices SET state = 'notice_active' "
                        "WHERE notice_id = %s", (notice,))
        return notice, card, ref

    def _approved(self, sfx, phone="+12015550190"):
        """A notice sitting at 'approved' — drafted, then a named human's
        approval recorded (record_approval moves draft→approved and seals
        the approval_id). UNDISPATCHED: the state the whole safety fork is
        about. Returns (notice, card, ref, approval_id)."""
        notice, card, ref = self._drafted(sfx, phone)
        approval_id = record_approval(
            self.conn, tenant_id=T1, notice_id=notice,
            approver_ref="dean-rivera",
            reason="the outage affects Lifecycle Hall")
        return notice, card, ref, approval_id

    def _seal_of(self, card, literal):
        with self.conn.cursor() as cur:
            cur.execute("SELECT payload FROM spine.event_staging WHERE "
                        "card_id = %s AND literal = %s", (card, literal))
            return cur.fetchall()

    def test_RESOLVE_moves_seals_and_ENDS_the_held_rows_in_one_act(self):
        """The whole point of D6 in one witness: ops clears the outage,
        a named human resolves with a reason, the state moves, the seal
        lands, and the still-held row is ENDED — never sent, never
        stranded, its reason on the row."""
        notice, card, ref = self._active(
            "held", held_until=datetime.now(timezone.utc) + timedelta(hours=6))
        out = resolve_notice(self.conn, tenant_id=T1, notice_id=notice,
                             actor_ref="ops-lead",
                             reason="water restored to Lifecycle Hall")
        with self.conn.cursor() as cur:
            cur.execute("SELECT state FROM spine.notices WHERE "
                        "notice_id = %s", (notice,))
            self.assertEqual(cur.fetchone()[0], "notice_resolved")
            cur.execute("SELECT state, detail FROM "
                        "spine.delivery_projections WHERE notice_id = %s",
                        (notice,))
            state, detail = cur.fetchone()
        self.assertEqual(state, "endpoint_suppressed",
                         "the held row was left queued — stranded behind "
                         "a resolved notice")
        self.assertIn("resolved", (detail or "").lower(),
                      "the ended row does not say why it was never sent")
        seals = self._seal_of(card, "notice.resolved")
        self.assertEqual(len(seals), 1, "the act did not seal")
        payload = seals[0][0]
        self.assertEqual(payload["actor_ref"], "ops-lead")
        self.assertIn("water restored", payload["reason"])
        self.assertEqual(payload["held_rows_withdrawn"], 1,
                         "the seal does not carry the withheld count")
        self.assertEqual(out["held_rows_withdrawn"], 1)
        # and the sweeper has NOTHING to skip: the rows are ended.
        adapter = Adapter()
        swept = release_deferred(self.conn, tenant_id=T1, adapter=adapter)
        self.assertNotIn("+12015550190", adapter.sent,
                         "a resolved notice's row was driven to the wire")

    def test_the_PAGE_finally_meets_a_REAL_resolved_notice(self):
        """The page's over-state messages were built and witnessed against
        hand-driven rows; this is the first PRODUCTION-SHAPED producer
        reaching them."""
        from fastapi.testclient import TestClient
        from packages.spine.api.app import app
        client = TestClient(app)
        notice, card, ref = self._active(
            "page", phone="+12015550191",
            held_until=datetime.now(timezone.utc) + timedelta(hours=6))
        with self.conn.cursor() as cur:
            cur.execute("SELECT page_token FROM spine.delivery_projections "
                        "WHERE notice_id = %s", (notice,))
            token = cur.fetchone()[0]
        resolve_notice(self.conn, tenant_id=T1, notice_id=notice,
                       actor_ref="ops-lead", reason="incident closed")
        r = client.get(f"/n/{token}")
        self.assertEqual(r.status_code, 200)
        self.assertIn("has been resolved", r.text,
                      "the page does not tell the reader the notice is "
                      "over — the overclaim D6 exists to end")
        self.assertNotIn("is valid until", r.text)

    def test_the_seal_SURVIVES_THE_FOLD_into_the_chain_itself(self):
        """**THE DOOR'S P0, AS A WITNESS.** The first version sealed with
        actor_type "named_human" — a word 0002's CHECK does not ratify —
        so every ending's event would have raised at fold, been
        quarantined, marked folded, and NEVER retried: the one act that
        most needs to be provably a named human's, permanently absent
        from the chain, silently. Every prior witness read
        `event_staging` — one table short of the truth. This one runs the
        fold and reads `spine.events.actor_type` off the chain."""
        from packages.spine.store.fold import fold_staging
        notice, card, ref = self._active(
            "res", phone="+12015550197",
            held_until=datetime.now(timezone.utc) + timedelta(hours=6))
        resolve_notice(self.conn, tenant_id=T1, notice_id=notice,
                       actor_ref="ops-lead", reason="incident closed")
        fold_staging(self.conn, tenant_id=T1)
        with self.conn.cursor() as cur:
            cur.execute("SELECT actor_type FROM spine.events WHERE "
                        "card_id = %s AND literal = 'notice.resolved'",
                        (card,))
            row = cur.fetchone()
        self.assertIsNotNone(row, "the ending never reached the chain — "
                                  "quarantined at fold, silently")
        self.assertEqual(row[0], "human")
        # and the per-row endings folded beside it.
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.events WHERE "
                        "card_id = %s AND literal = "
                        "'delivery.endpoint_suppressed' AND "
                        "payload->>'why' = 'notice_resolved'", (card,))
            per_row = cur.fetchone()[0]
        self.assertGreaterEqual(per_row, 1,
                                "the chain carries an aggregate and no "
                                "names — a verifier replaying it would "
                                "reconstruct the rows still queued")

    def test_EXPIRE_is_the_same_act_shape(self):
        notice, card, ref = self._active("exp", phone="+12015550192")
        expire_notice(self.conn, tenant_id=T1, notice_id=notice,
                      actor_ref="ops-lead",
                      reason="the notice window ended with the incident "
                             "still monitored")
        with self.conn.cursor() as cur:
            cur.execute("SELECT state FROM spine.notices WHERE "
                        "notice_id = %s", (notice,))
            self.assertEqual(cur.fetchone()[0], "expired")
        self.assertEqual(len(self._seal_of(card, "notice.expired")), 1)

    def test_WITHDRAW_and_REJECT_are_draft_side_acts(self):
        """(The rows-exist refusal in `_end_notice` is deliberately
        UNWITNESSED: rows are minted only inside run_send's dispatch
        transaction, and no path returns a rowed notice to a draft-side
        state — the guard is belt-and-suspenders for a state the machine
        cannot reach. The first version's name claimed a refusal it never
        witnessed.)"""
        # withdraw from draft: lawful.
        notice, card, ref = self._drafted("wd", phone="+12015550193")
        withdraw_notice(self.conn, tenant_id=T1, notice_id=notice,
                        actor_ref="ops-lead", reason="superseded draft")
        with self.conn.cursor() as cur:
            cur.execute("SELECT state FROM spine.notices WHERE "
                        "notice_id = %s", (notice,))
            self.assertEqual(cur.fetchone()[0], "withdrawn")
        self.assertEqual(len(self._seal_of(card, "notice.withdrawn")), 1)
        # reject from pending_approval: lawful.
        notice2, card2, _ = self._drafted("rej", phone="+12015550194")
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.notices SET state = "
                        "'pending_approval' WHERE notice_id = %s",
                        (notice2,))
        reject_notice(self.conn, tenant_id=T1, notice_id=notice2,
                      actor_ref="dean-rivera",
                      reason="the draft names the wrong building")
        self.assertEqual(len(self._seal_of(card2, "notice.rejected")), 1)

    def test_UNLAWFUL_moves_and_BLANK_actors_refuse(self):
        notice, card, ref = self._active("guard", phone="+12015550195")
        # resolve twice: the second must refuse (no re-resolution).
        resolve_notice(self.conn, tenant_id=T1, notice_id=notice,
                       actor_ref="ops-lead", reason="done")
        with self.assertRaises(ValueError):
            resolve_notice(self.conn, tenant_id=T1, notice_id=notice,
                           actor_ref="ops-lead", reason="done again")
        # withdraw an ACTIVE notice: draft-side only.
        notice2, _, _ = self._active("res", phone="+12015550196")
        with self.assertRaises(ValueError):
            withdraw_notice(self.conn, tenant_id=T1, notice_id=notice2,
                            actor_ref="ops-lead", reason="no")
        # a blank actor or reason is not an act.
        with self.assertRaises(ValueError):
            resolve_notice(self.conn, tenant_id=T1, notice_id=notice2,
                           actor_ref="  ", reason="x")
        with self.assertRaises(ValueError):
            resolve_notice(self.conn, tenant_id=T1, notice_id=notice2,
                           actor_ref="ops-lead", reason="")

    # ── SAFETY FORK #1: withdraw-from-approved (the act) ────────────────────
    def test_WITHDRAW_FROM_APPROVED_recalls_supersedes_and_seals(self):
        """The fork in one witness: a named human ends an approved-but-
        undispatched notice. The state moves to the terminal 'withdrawn', the
        sealed approval is SUPERSEDED (approval_id cleared, the superseded id
        carried into the withdrawal event), and the approval event STANDS —
        the record reads 'approved by X, then withdrawn by Y for reason Z'."""
        notice, card, ref, approval_id = self._approved("wfa", "+12015550198")
        with self.conn.cursor() as cur:
            cur.execute("SELECT state, approval_id FROM spine.notices "
                        "WHERE notice_id = %s", (notice,))
            state, appid = cur.fetchone()
        self.assertEqual(state, "approved")
        self.assertEqual(str(appid), approval_id, "precondition: sealed approval")
        out = withdraw_from_approved_notice(
            self.conn, tenant_id=T1, notice_id=notice, actor_ref="dean-rivera",
            reason="wrong building named — recalled before dispatch")
        self.assertEqual(out["state"], "withdrawn")
        self.assertEqual(out["superseded_approval_id"], approval_id)
        # the terminal row: withdrawn, and the approval SUPERSEDED (cleared).
        with self.conn.cursor() as cur:
            cur.execute("SELECT state, approval_id FROM spine.notices "
                        "WHERE notice_id = %s", (notice,))
            state2, appid2 = cur.fetchone()
        self.assertEqual(state2, "withdrawn")
        self.assertIsNone(appid2, "the superseded approval_id was not cleared")
        # the withdrawal event names the human + reason + the superseded id.
        seals = self._seal_of(card, "notice.withdrawn")
        self.assertEqual(len(seals), 1, "the act did not seal")
        p = seals[0][0]
        self.assertEqual(p["actor_ref"], "dean-rivera")
        self.assertIn("wrong building", p["reason"])
        self.assertEqual(p["from_state"], "approved")
        self.assertEqual(p["superseded_approval_id"], approval_id,
                         "the withdrawal does not point back at the approval")
        # APPEND-ONLY: the approval event STILL STANDS, un-erased.
        approved_seal = self._seal_of(card, "notice.approved")
        self.assertEqual(len(approved_seal), 1,
                         "the approval event was erased — it must STAND")
        self.assertEqual(approved_seal[0][0]["approval_id"], approval_id)

    def test_a_WITHDRAWN_approved_notice_CANNOT_FLY(self):
        """The safety property: the wrong approval is now recallable AND
        unflyable. The dispatch fence (`notify/send.py`, ~:441) moves a notice
        to 'dispatching' ONLY `WHERE state = 'approved'` — a withdrawn notice
        matches nothing, so it can never dispatch. This exercises the fence's
        own CAS against the withdrawn row."""
        notice, card, ref, _ = self._approved("fly", "+12015550199")
        withdraw_from_approved_notice(
            self.conn, tenant_id=T1, notice_id=notice, actor_ref="dean-rivera",
            reason="recalled")
        with self.conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.notices SET state = 'dispatching' "
                "WHERE tenant_id = %s AND notice_id = %s "
                "AND state = 'approved' RETURNING notice_id",
                (T1, notice))
            moved = cur.fetchall()
            cur.execute("SELECT state FROM spine.notices WHERE notice_id = %s",
                        (notice,))
            still = cur.fetchone()[0]
        self.assertEqual(moved, [], "the fence moved a withdrawn notice to "
                                    "dispatching — the wrong approval flew")
        self.assertEqual(still, "withdrawn")

    def test_withdraw_from_approved_REFUSES_a_non_approved_notice(self):
        """The CAS: withdraw-from-approved moves ONLY from 'approved'. A draft
        (that is the draft-side withdraw's job) and a live notice both refuse,
        with the actual state in the error."""
        draft, _, _ = self._drafted("cas1", "+12015550150")
        with self.assertRaises(ValueError):
            withdraw_from_approved_notice(
                self.conn, tenant_id=T1, notice_id=draft,
                actor_ref="dean-rivera", reason="not approved yet")
        live, _, _ = self._active("cas2", "+12015550151")
        with self.assertRaises(ValueError):
            withdraw_from_approved_notice(
                self.conn, tenant_id=T1, notice_id=live,
                actor_ref="dean-rivera", reason="already flew")

    def test_withdraw_from_approved_REFUSES_blank_reason_and_actor(self):
        notice, _, _, _ = self._approved("blank", "+12015550152")
        with self.assertRaises(ValueError):
            withdraw_from_approved_notice(
                self.conn, tenant_id=T1, notice_id=notice,
                actor_ref="dean-rivera", reason="   ")
        with self.assertRaises(ValueError):
            withdraw_from_approved_notice(
                self.conn, tenant_id=T1, notice_id=notice,
                actor_ref="  ", reason="a real reason")
        # both refusals wrote nothing — the notice is still approvable/flyable.
        with self.conn.cursor() as cur:
            cur.execute("SELECT state FROM spine.notices WHERE notice_id = %s",
                        (notice,))
            self.assertEqual(cur.fetchone()[0], "approved")

    def test_withdraw_from_approved_is_LOOKUPERROR_for_a_ghost(self):
        """A notice this tenant cannot see (absent / cross-tenant) is a
        LookupError — a different fact from 'wrong state' (a ValueError). The
        route turns this into the flat 404, never 'exists but wrong state'."""
        import uuid as _uuid
        with self.assertRaises(LookupError):
            withdraw_from_approved_notice(
                self.conn, tenant_id=T1, notice_id=str(_uuid.uuid4()),
                actor_ref="dean-rivera", reason="ghost")

    # ── SAFETY FORK #1: the act BEHIND THE AUTH GUARD (the route) ───────────
    def _sign_in(self, handle="dean-rivera", password=PW):
        self.client.cookies.clear()
        return self.client.post("/api/console/session/login",
                                json={"handle": handle, "password": password})

    def test_route_WITHDRAWS_and_seals_the_SESSION_operator(self):
        """POST /api/console/notices/{id}/withdraw behind require_operator:
        the withdrawer is the SESSION's witnessed operator (dean-rivera), the
        reason is the body's, and the seal names the session name."""
        notice, card, ref, approval_id = self._approved("route", "+12015550153")
        self.assertEqual(self._sign_in().status_code, 200)
        r = self.client.post(
            f"/api/console/notices/{notice}/withdraw",
            json={"reason": "recalled from the console by a named human"})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(r.json()["state"], "withdrawn")
        self.assertEqual(r.json()["superseded_approval_id"], approval_id)
        seals = self._seal_of(card, "notice.withdrawn")
        self.assertEqual(len(seals), 1)
        self.assertEqual(seals[0][0]["actor_ref"], "dean-rivera",
                         "the sealed withdrawer must be the SESSION operator")

    def test_route_REFUSES_without_a_session(self):
        """No cookie → the acting-plane guard's flat 401, before any notice
        lookup. A read stays open; this ACT does not."""
        notice, _, _, _ = self._approved("noauth", "+12015550154")
        self.client.cookies.clear()
        r = self.client.post(f"/api/console/notices/{notice}/withdraw",
                             json={"reason": "no session"})
        self.assertEqual(r.status_code, 401, r.text)
        # the notice was NOT withdrawn — the guard refused before the act.
        with self.conn.cursor() as cur:
            cur.execute("SELECT state FROM spine.notices WHERE notice_id = %s",
                        (notice,))
            self.assertEqual(cur.fetchone()[0], "approved")

    def test_route_DERIVES_the_withdrawer_from_the_session_NOT_the_body(self):
        """A reason-only body + the session → the seal names the SESSION
        operator. The withdrawer comes from the signed cookie; there is no
        body field it can come from."""
        notice, card, ref, _ = self._approved("bodyname", "+12015550155")
        self.assertEqual(self._sign_in(handle="ops-lead").status_code, 200)
        r = self.client.post(
            f"/api/console/notices/{notice}/withdraw",
            json={"reason": "recalled"})
        self.assertEqual(r.status_code, 200, r.text)
        seal = self._seal_of(card, "notice.withdrawn")[0][0]
        self.assertEqual(seal["actor_ref"], "ops-lead",
                         "the seal does not name the session operator")

    def test_route_REFUSES_a_body_that_TRIES_to_name_a_withdrawer(self):
        """The withdraw door's parity nit, taken as the honest posture: a body
        that smuggles a withdrawer is REFUSED (extra=forbid → 422), NOT
        silently dropped. On an identity-bearing act, quietly discarding the
        client's stated actor and attributing to the session operator is the
        reinterpretation the covenant distrusts — the request is refused
        outright. RED at be70bdf (extra ignored → 200 with the drop); GREEN
        with WithdrawIn's extra=forbid, matching LoginIn."""
        notice, card, ref, _ = self._approved("forbidbody", "+12015550156")
        self.assertEqual(self._sign_in(handle="ops-lead").status_code, 200)
        r = self.client.post(
            f"/api/console/notices/{notice}/withdraw",
            json={"reason": "recalled", "withdrawer": "ghost-in-the-body"})
        self.assertEqual(r.status_code, 422, r.text)
        self.assertEqual(self._seal_of(card, "notice.withdrawn"), [],
                         "a refused withdraw still sealed an event")

    def test_route_flat_404_for_a_notice_this_seat_cannot_see(self):
        """A nonexistent (or cross-tenant — the same tenant-scoped miss) id
        answers the flat 404, never 409 'wrong state': the route is not an
        enumeration oracle for which notice ids exist."""
        import uuid as _uuid
        self.assertEqual(self._sign_in().status_code, 200)
        r = self.client.post(
            f"/api/console/notices/{_uuid.uuid4()}/withdraw",
            json={"reason": "ghost"})
        self.assertEqual(r.status_code, 404, r.text)

    def test_route_409_for_a_non_approved_notice_and_422_for_blank_reason(self):
        """The wrong-state CAS refusal is a 409 (distinct from the 404 miss);
        a blank reason is a 422 — each refusal its own honest answer."""
        live, _, _ = self._active("route409", "+12015550156")
        self.assertEqual(self._sign_in().status_code, 200)
        r = self.client.post(f"/api/console/notices/{live}/withdraw",
                             json={"reason": "already flew"})
        self.assertEqual(r.status_code, 409, r.text)
        appr, _, _, _ = self._approved("route422", "+12015550157")
        blank = self.client.post(f"/api/console/notices/{appr}/withdraw",
                                json={"reason": "   "})
        self.assertEqual(blank.status_code, 422, blank.text)

    # ── D-6: THE PROTECT TRACK MOVES, AND COMPLETION IS REAL ────────────────
    def _protect(self, card):
        """The card's protect axis and its audience slots' statuses."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT protect FROM spine.cards WHERE tenant_id = %s "
                        "AND card_id = %s", (T1, card))
            protect = cur.fetchone()[0]
            cur.execute("SELECT status FROM spine.audiences WHERE "
                        "tenant_id = %s AND card_id = %s "
                        "ORDER BY audience_idx", (T1, card))
            return protect, [r[0] for r in cur.fetchall()]

    def _staged(self, card):
        with self.conn.cursor() as cur:
            cur.execute("SELECT literal FROM spine.event_staging WHERE "
                        "tenant_id = %s AND card_id = %s", (T1, card))
            return sorted(r[0] for r in cur.fetchall())

    def _redraft(self, card, sfx):
        """Another draft on the SAME card and slot — `assess_and_draft`'s own
        named residual (F4: a second call drafts a second notice on slot 0)."""
        return assess_and_draft(self.conn, tenant_id=T1, card_id=card,
                                entities=[f"space-d6-{sfx}"],
                                owner_ref="ops-lead", now=NOW)["notice_id"]

    def test_a_RESOLVED_notice_marks_its_audience_SERVED_and_the_card_reaches_protect_complete(self):
        """D-6's positive witness over REAL rows. A card where routing leaves
        it is drafted, and the protect track MOVES — impact_assessing →
        impact_estimated → guiding, by the statespec's own effects, riding
        the `impact.assessed` the assessment staged and sealing nothing more.
        Approved and flown, it HOLDS at guiding (a notice is live). A named
        human resolves it: the audience is SERVED and, in the same act, the
        card reaches protect_complete — the resolve its only new seal."""
        notice, card, _ = self._active("served", phone="+12015550180",
                                       routed=True)
        self.assertEqual(self._protect(card), ("guiding", ["unserved"]),
                         "the draft did not move the protect track to "
                         "guiding, or a live notice did not hold it there")
        self.assertEqual(
            self._staged(card),
            ["impact.assessed", "notice.approved", "notice.drafted"],
            "the move re-sealed or minted a word: it rides the "
            "assessment's own impact.assessed and seals nothing more")
        resolve_notice(self.conn, tenant_id=T1, notice_id=notice,
                       actor_ref="ops-lead",
                       reason="the lifts in Lifecycle Hall are back")
        self.assertEqual(self._protect(card),
                         ("protect_complete", ["served"]),
                         "the notice's honest end served the card's only "
                         "audience and the protect track did not complete")
        self.assertEqual(
            self._staged(card),
            ["impact.assessed", "notice.approved", "notice.drafted",
             "notice.resolved"],
            "completion sealed a word of its own — protect_complete is "
            "INTERNAL; the resolve is its record")

    def test_REJECTING_every_draft_NEVER_completes_the_protect_track(self):
        """**AC-1's D-057 NEGATIVE LEG — THE PROTECT-DISCHARGE LAW (§5.9,
        cures FX-1).** *"Reject/withdraw every draft on a card with a
        ratified audience and run completion — a card that completes its
        protect track on draft disposal alone is red."* Every disposal edge
        the lifecycle has is driven on ONE guiding card — rejected, withdrawn
        from draft, withdrawn after approval — and completion is then run by
        hand. The audience stays owed and the track stays `guiding` after
        each. Any re-mint of FX-1 turns this red: a disposal that serves the
        audience (`_SERVES` widened), or a completion predicate that reads
        the drafts instead of the obligations.

        **AND IT IS NOT VACUOUS.** The same card's obligation, ended
        honestly — a fourth draft, approved, flown and resolved — completes
        the track, so a completion that never fires cannot pass here."""
        first, card, _ = self._drafted("fx1", phone="+12015550181", routed=True)
        owed = ("guiding", ["unserved"])
        self.assertEqual(self._protect(card), owed)
        reject_notice(self.conn, tenant_id=T1, notice_id=first,
                      actor_ref="dean-rivera",
                      reason="the draft names the wrong wing")
        self.assertEqual(self._protect(card), owed,
                         "FX-1 RE-MINTED: a REJECTED draft ended the "
                         "audience's obligation")
        second = self._redraft(card, "fx1")
        withdraw_notice(self.conn, tenant_id=T1, notice_id=second,
                        actor_ref="ops-lead", reason="superseded draft")
        self.assertEqual(self._protect(card), owed,
                         "FX-1 RE-MINTED: a WITHDRAWN draft ended the "
                         "audience's obligation")
        third = self._redraft(card, "fx1")
        record_approval(self.conn, tenant_id=T1, notice_id=third,
                        approver_ref="dean-rivera",
                        reason="the outage affects Lifecycle Hall")
        withdraw_from_approved_notice(
            self.conn, tenant_id=T1, notice_id=third,
            actor_ref="dean-rivera", reason="recalled before it flew")
        self.assertEqual(self._protect(card), owed,
                         "FX-1 RE-MINTED: an approval RECALLED before "
                         "flight ended the audience's obligation")
        # AND RUN COMPLETION — the law's own leg, by hand.
        with self.conn.transaction(), self.conn.cursor() as cur:
            self.assertFalse(
                complete_protect(cur, tenant_id=T1, card_id=card),
                "FX-1 RE-MINTED: completion ran over three disposed drafts "
                "and an audience nobody told, and completed")
        self.assertEqual(self._protect(card), owed)

        # THE ANCHOR: the obligation ended honestly completes the track.
        fourth = self._redraft(card, "fx1")
        record_approval(self.conn, tenant_id=T1, notice_id=fourth,
                        approver_ref="dean-rivera",
                        reason="the outage affects Lifecycle Hall")
        with self.conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.notices SET state = 'dispatching', "
                "expiry = COALESCE(expiry, now() + interval '7 days') "
                "WHERE notice_id = %s", (fourth,))
            cur.execute("UPDATE spine.notices SET state = 'notice_active' "
                        "WHERE notice_id = %s", (fourth,))
        resolve_notice(self.conn, tenant_id=T1, notice_id=fourth,
                       actor_ref="ops-lead", reason="the wing is lit again")
        self.assertEqual(self._protect(card),
                         ("protect_complete", ["served"]),
                         "the anchor failed: an obligation SERVED did not "
                         "complete the track, so the negatives above prove "
                         "nothing")

    def test_a_ZERO_audience_estimate_RESTS_and_a_card_off_the_track_is_NOT_moved(self):
        """The mover's two quiet cases. An estimate that names nobody moves
        the track to impact_estimated and STOPS: `guide` needs an audience,
        and the zero-audience ending is a named operator's
        `no_impact_determination`, never this orchestrator's. And the move
        is a compare-and-swap: a card not at (active, impact_assessing) is
        drafted and left exactly where it was."""
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base, resolve, "
                        "protect) VALUES (%s,%s,%s,%s) RETURNING card_id",
                        (T1, *ROUTED))
            card = str(cur.fetchone()[0])
        out = assess_and_draft(self.conn, tenant_id=T1, card_id=card,
                               entities=["space-d6-nobody"],
                               owner_ref="ops-lead", now=NOW)
        self.assertEqual((out["recipient_count"], out["notice_id"]), (0, None))
        self.assertEqual(self._protect(card), ("impact_estimated", []),
                         "a zero-audience estimate did not rest at "
                         "impact_estimated")
        self.assertEqual(self._staged(card), ["impact.assessed"])
        _, triaged, _ = self._drafted("offtrack", phone="+12015550182")
        self.assertEqual(self._protect(triaged), ("none", ["unserved"]),
                         "the mover wrote over a card it had no edge from")

    def test_NEITHER_path_completes_protect_VACUOUSLY(self):
        """`obligations_met` is `all()` over the audiences, and `all()` over
        nothing is True — the vacuity every hand on this law has met.

        **The generic engine refuses.** `commit_action` guards on a
        default-axes fiction (`route/apply.py`'s ⚠), so handed
        `protect_complete` on a card whose audience is still OWED it must
        REFUSE rather than complete it falsely — and it does, because the
        fiction's protect is `none`. That is why the law lives in
        `complete_protect`'s own statement.

        **And that statement refuses a card with NO audience row.** A
        `guiding` card with none is a state no mover makes (`guide` needs an
        audience); completing it would be the vacuity itself, and a
        zero-audience estimate ends by `no_impact_determination`, a named
        operator's act — never by this one."""
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base, resolve, "
                        "protect) VALUES (%s,'active','owner_assigned',"
                        "'guiding') RETURNING card_id", (T1,))
            owed = str(cur.fetchone()[0])
            cur.execute("INSERT INTO spine.audiences (tenant_id, card_id, "
                        "audience_idx) VALUES (%s,%s,0)", (T1, owed))
            cur.execute("INSERT INTO spine.cards (tenant_id, base, resolve, "
                        "protect) VALUES (%s,'active','owner_assigned',"
                        "'guiding') RETURNING card_id", (T1,))
            empty = str(cur.fetchone()[0])
        with self.assertRaises(ValueError) as caught:
            commit_action(self.conn, T1, owed, "protect_complete", None,
                          expect_base="active")
        self.assertIn("forbids", str(caught.exception))
        self.assertEqual(self._protect(owed), ("guiding", ["unserved"]),
                         "the generic engine completed a card whose "
                         "audience is still owed — the vacuity, live")
        with self.conn.transaction(), self.conn.cursor() as cur:
            self.assertFalse(
                complete_protect(cur, tenant_id=T1, card_id=empty),
                "completion ran over NO audience at all — all() over "
                "nothing, sealed as a met obligation")
        self.assertEqual(self._protect(empty), ("guiding", []))

    # ── U11f — the protect track's remaining laws (doors 4450, 4449) ─────
    def _lawful(self, card):
        """The STORED card, hydrated into the statespec's tuple and held to
        every invariant the explorer proves — I1 (the discharge law) and I6
        (guiding holds while any notice is live) the ones in play here.
        Since U11g it hydrates the overlay, the prior terminal (I7) and the
        escalation axis too, and returns the state it judged."""
        from packages.spine.statespec.explore import INVARIANTS
        from packages.spine.statespec.model import (
            Aud, Base, CardState, Notice, NoticeObj, Overlay, Protect,
            Resolve)
        with self.conn.cursor() as cur:
            cur.execute("SELECT base, resolve, protect, overlay, "
                        "prior_terminal, stale_pending FROM spine.cards "
                        "WHERE tenant_id = %s AND card_id = %s", (T1, card))
            base, resolve, protect, overlay, prior, stale = cur.fetchone()
            cur.execute("SELECT status FROM spine.audiences WHERE "
                        "tenant_id = %s AND card_id = %s "
                        "ORDER BY audience_idx", (T1, card))
            audiences = tuple(Aud(r[0]) for r in cur.fetchall())
            cur.execute("SELECT state, audience_idx FROM spine.notices "
                        "WHERE tenant_id = %s AND card_id = %s", (T1, card))
            notices = tuple(NoticeObj(Notice(st), i)
                            for st, i in cur.fetchall())
        s = CardState(base=Base(base), resolve=Resolve(resolve),
                      protect=Protect(protect), overlay=Overlay(overlay),
                      audiences=audiences, notices=notices,
                      prior_terminal=Base(prior) if prior else None,
                      stale_pending=stale)
        self.assertEqual([inv.__name__ for inv in INVARIANTS if not inv(s)],
                         [], f"the stored card breaks the statespec: {s}")
        return s

    def _fly(self, notice):
        with self.conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.notices SET state = 'dispatching', "
                "expiry = COALESCE(expiry, now() + interval '7 days') "
                "WHERE tenant_id = %s AND notice_id = %s", (T1, notice))
            cur.execute("UPDATE spine.notices SET state = 'notice_active' "
                        "WHERE tenant_id = %s AND notice_id = %s",
                        (T1, notice))

    def test_a_COMPLETED_track_REFUSES_to_approve_a_resting_draft(self):
        """Door 4450 A2, probe G's shape. A routed card is drafted to
        `guiding`; notice 1 is approved and flown; a second draft rests on
        the same slot; resolving notice 1 serves the slot and completes the
        track. The statespec's `_prog` enables no submit or approve from
        (active, protect_complete) — a resting draft is disposed of, never
        advanced — and `record_approval` never read the card: the second
        draft was approvable and would have flown under `protect_complete`
        (I6). Refused now, in the store's own ValueError (the console's 409),
        with nothing written; and disposal stays lawful."""
        first, card, _ = self._active("apprv", phone="+12015550183",
                                      routed=True)
        second = self._redraft(card, "apprv")
        resolve_notice(self.conn, tenant_id=T1, notice_id=first,
                       actor_ref="ops-lead", reason="the east lift is back")
        done = ("protect_complete", ["served"])
        self.assertEqual(self._protect(card), done)
        with self.assertRaises(ValueError) as caught:
            record_approval(self.conn, tenant_id=T1, notice_id=second,
                            approver_ref="dean-rivera",
                            reason="the outage affects Lifecycle Hall")
        self.assertIn("completed its protect track", str(caught.exception))
        self.assertEqual(self._protect(card), done,
                         "the refused approval moved the protect axis")
        with self.conn.cursor() as cur:
            cur.execute("SELECT state, approval_id FROM spine.notices WHERE "
                        "tenant_id = %s AND notice_id = %s", (T1, second))
            self.assertEqual(cur.fetchone(), ("draft", None),
                             "a draft ADVANCED on a completed track")
            cur.execute("SELECT count(*) FROM spine.approvals WHERE "
                        "tenant_id = %s AND card_id = %s", (T1, card))
            self.assertEqual(cur.fetchone()[0], 1,
                             "the refusal left an approval row behind")
        self._lawful(card)
        reject_notice(self.conn, tenant_id=T1, notice_id=second,
                      actor_ref="dean-rivera",
                      reason="the incident is over; nobody left to tell")
        self.assertEqual(self._protect(card), done)

    def test_a_CONFESSION_REOPENS_a_completed_track_and_the_stored_card_stays_lawful(
            self):
        """Door 4450 A1, probe H's shape — the presumed ruling (SR-7). A
        card drafted, approved, flown and resolved reaches
        `protect_complete`. A confession is minted and approved: it seats a
        fresh OWED slot and an approved notice, and before U11f the card
        still read `protect_complete` over both — I1 and I6 broken in stored
        state. The statespec's `audience_added` now reopens the track in
        the confession's own transaction ~~and `impact.expanded` records the
        naming human's claim~~ **and seals nothing of its own: it rides the
        mint's `impact.assessed` (U11f-b, 2026-09-24; doors 4463 A4, 4484
        A2)**. The confession flies and resolves: complete
        again, every step lawful — and no `impact.expanded` row exists in
        the staging table or the folded chain."""
        notice, card, ref = self._active("conf", phone="+12015550184",
                                         routed=True)
        resolve_notice(self.conn, tenant_id=T1, notice_id=notice,
                       actor_ref="ops-lead", reason="the lifts are back")
        self.assertEqual(self._protect(card), ("protect_complete", ["served"]))
        snapshot = mint_correction_audience(
            self.conn, tenant_id=T1, card_id=card,
            corrected_notice_id=notice, harmed_recipients=[ref])
        minted = self._staged(card)
        confession = compose_and_approve_confession(
            self.conn, tenant_id=T1, card_id=card,
            confession_snapshot_id=snapshot, approver_ref="dean-rivera",
            reason="the notice sent residents toward the closed stair",
            authorizer=_NA1_AUTHORIZER, expiry=NOW + timedelta(days=2))
        self.assertEqual(self._protect(card),
                         ("guiding", ["served", "unserved"]),
                         "a completed track took an owed audience and an "
                         "approved notice and stayed complete")
        self._lawful(card)
        # ~~sealed = self._seal_of(card, "impact.expanded")
        # self.assertEqual(len(sealed), 1, "the edge refines to "
        #                  "impact.expanded and the act sealed no such word")
        # self.assertEqual(
        #     {k: sealed[0][0][k] for k in
        #      ("audience_ref", "snapshot_id", "by", "_actor")},
        #     {"audience_ref": "1", "snapshot_id": snapshot,
        #      "by": "dean-rivera",
        #      "_actor": {"type": "human", "ref": "dean-rivera"}})~~
        # — RETIRED 2026-09-24 (U11f-b): the reopen rides the mint's seal.
        # The act staged its notice's two words and NOTHING of its own — no
        # `impact.expanded`, no second `impact.assessed` …
        self.assertEqual(
            self._staged(card),
            sorted(minted + ["notice.approved", "notice.drafted"]),
            "the reopen staged a word of its own: it rides the mint's "
            "impact.assessed and seals nothing more")
        # … and the seal it rides is the mint's, for exactly this snapshot.
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.event_staging WHERE "
                        "tenant_id = %s AND card_id = %s AND "
                        "literal = 'impact.assessed' AND "
                        "payload->>'snapshot_id' = %s", (T1, card, snapshot))
            self.assertEqual(cur.fetchone()[0], 1,
                             "the mint's impact.assessed is not the one "
                             "seal carrying the confession's snapshot")
        self._fly(confession)
        self._lawful(card)
        resolve_notice(self.conn, tenant_id=T1, notice_id=confession,
                       actor_ref="ops-lead",
                       reason="the harmed residents were told in person")
        self.assertEqual(self._protect(card),
                         ("protect_complete", ["served", "served"]),
                         "the confession served its audience and the "
                         "reopened track did not complete again")
        self._lawful(card)
        # NO `impact.expanded` ANYWHERE — staged or folded, in this tenant.
        fold_staging(self.conn, tenant_id=T1)
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.event_staging WHERE "
                        "tenant_id = %s AND literal = 'impact.expanded'",
                        (T1,))
            self.assertEqual(cur.fetchone()[0], 0,
                             "impact.expanded was staged: the word is his "
                             "to rule, and nothing here may seal it first")
            cur.execute("SELECT count(*) FROM spine.events WHERE "
                        "tenant_id = %s AND literal = 'impact.expanded'",
                        (T1,))
            self.assertEqual(cur.fetchone()[0], 0,
                             "impact.expanded reached the sealed chain")
            cur.execute("SELECT count(*) FROM spine.events WHERE "
                        "tenant_id = %s AND card_id = %s AND "
                        "literal = 'impact.assessed' AND "
                        "payload->>'snapshot_id' = %s", (T1, card, snapshot))
            self.assertEqual(cur.fetchone()[0], 1,
                             "the mint's seal the reopen rides never "
                             "reached the chain")

    def test_a_CONFESSION_on_a_GUIDING_track_appends_its_audience_and_leaves_protect(
            self):
        """The other half of the edge: `guiding` stays `guiding` — the
        confession's slot is owed beside the one still being served."""
        notice, card, ref = self._active("confg", phone="+12015550185",
                                         routed=True)
        self.assertEqual(self._protect(card), ("guiding", ["unserved"]))
        snapshot = mint_correction_audience(
            self.conn, tenant_id=T1, card_id=card,
            corrected_notice_id=notice, harmed_recipients=[ref])
        compose_and_approve_confession(
            self.conn, tenant_id=T1, card_id=card,
            confession_snapshot_id=snapshot, approver_ref="dean-rivera",
            reason="the notice sent residents toward the closed stair",
            authorizer=_NA1_AUTHORIZER, expiry=NOW + timedelta(days=2))
        self.assertEqual(self._protect(card),
                         ("guiding", ["unserved", "unserved"]))
        self._lawful(card)

    def test_re_running_the_ASSESSMENT_on_a_COMPLETED_card_leaves_the_axis(
            self):
        """Door 4450 A5 (i): `_estimate_and_guide` is a compare-and-swap on
        (active, impact_assessing), so a second `assess_and_draft` on a
        completed card drafts (F4's named residual) and moves nothing."""
        notice, card, _ = self._active("rerun", phone="+12015550186",
                                       routed=True)
        resolve_notice(self.conn, tenant_id=T1, notice_id=notice,
                       actor_ref="ops-lead", reason="the lifts are back")
        done = ("protect_complete", ["served"])
        self.assertEqual(self._protect(card), done)
        self.assertIsNotNone(self._redraft(card, "rerun"))
        self.assertEqual(self._protect(card), done,
                         "a re-run assessment moved a completed track")

    # ── U11g — off the live span, the reopen, reassess (door 4463) ───────
    def _completed(self, sfx, phone):
        """A routed card drafted, approved, flown and resolved: its track
        completes over the one slot the notice served."""
        notice, card, ref = self._active(sfx, phone=phone, routed=True)
        resolve_notice(self.conn, tenant_id=T1, notice_id=notice,
                       actor_ref="ops-lead", reason="the lifts are back")
        self.assertEqual(self._protect(card), ("protect_complete", ["served"]))
        return notice, card, ref

    def _leave_active(self, card, base):
        """Written directly: no production writer commits
        `resolve_pending_proof` or `seal_proof` yet (U11e's organ). The
        resolve track moves with it, as 0003's I3 demands."""
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.cards SET base = %s, "
                        "resolve = 'verified_resolved' WHERE tenant_id = %s "
                        "AND card_id = %s", (base, T1, card))

    def _rows(self, card):
        """The card and its audience slots, byte for byte."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT c::text FROM spine.cards c WHERE "
                        "c.tenant_id = %s AND c.card_id = %s", (T1, card))
            row = cur.fetchone()[0]
            cur.execute("SELECT a::text FROM spine.audiences a WHERE "
                        "a.tenant_id = %s AND a.card_id = %s "
                        "ORDER BY a.audience_idx", (T1, card))
            return row, [r[0] for r in cur.fetchall()]

    def test_a_CONFESSION_OFF_the_live_span_is_REFUSED_and_ROUTED_to_reopen(
            self):
        """Door 4463 A1, probe P3's shape. A completed card leaves `active`
        for `resolved_pending_proof` (0003's I3 forces its track complete).
        The statespec enables `audience_added` only on `active`, so the
        confession's compare-and-swap misses — and before U11g the act went
        on: it seated an OWED slot under `protect_complete` (I1 broken) and
        `record_approval`, which refuses only (active, protect_complete),
        approved a notice the model forbids off `active`. Refused now, BY
        NAME with the route, and the whole act rolls back."""
        notice, card, ref = self._completed("offspan", "+12015550187")
        self._leave_active(card, "resolved_pending_proof")
        snapshot = mint_correction_audience(
            self.conn, tenant_id=T1, card_id=card,
            corrected_notice_id=notice, harmed_recipients=[ref])
        before = self._rows(card)
        with self.assertRaises(ValueError) as caught:
            compose_and_approve_confession(
                self.conn, tenant_id=T1, card_id=card,
                confession_snapshot_id=snapshot, approver_ref="dean-rivera",
                reason="the notice sent residents toward the closed stair",
                authorizer=_NA1_AUTHORIZER, expiry=NOW + timedelta(days=2))
        self.assertIn("reopen_for_correction", str(caught.exception))
        self.assertEqual(self._rows(card), before,
                         "the refused confession moved the card or seated "
                         "an owed slot")
        self.assertEqual(self._seal_of(card, "impact.expanded"), [])
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.approvals WHERE "
                        "tenant_id = %s AND card_id = %s", (T1, card))
            self.assertEqual(cur.fetchone()[0], 1,
                             "the refusal left a confession approval")
            cur.execute("SELECT count(*) FROM spine.notices WHERE "
                        "tenant_id = %s AND card_id = %s", (T1, card))
            self.assertEqual(cur.fetchone()[0], 1,
                             "the refusal left a confession notice")
        self._lawful(card)

    def test_a_CONFESSION_on_a_REOPENED_card_rides_the_FROZEN_audience(self):
        """Door 4463 A2, settled by the hand on canon's letter (§5.9: *"a
        fresh notice lifecycle opens on the (frozen) sealed
        audience-of-record"*). A resolved card is reopened by a named human:
        the base moves, the prior terminal is kept, and `verified_resolved`
        and `protect_complete` stay for the return (I3). The confession then
        composes on the slot the card already carries — no new slot, no
        `impact.expanded`, the track untouched — flies, and resolves with
        every invariant holding and nothing blocking the terminal gate."""
        from packages.spine.statespec.model import terminals_unblocked
        notice, card, ref = self._completed("reopen", "+12015550188")
        self._leave_active(card, "resolved")
        out = reopen_for_correction(
            self.conn, tenant_id=T1, card_id=card, actor_ref="dean-rivera",
            reason="residents were sent toward the closed stair")
        self.assertEqual(out["base"], "reopened_for_correction")
        with self.conn.cursor() as cur:
            cur.execute("SELECT base, prior_terminal, resolve, protect FROM "
                        "spine.cards WHERE tenant_id = %s AND card_id = %s",
                        (T1, card))
            self.assertEqual(cur.fetchone(),
                             ("reopened_for_correction", "resolved",
                              "verified_resolved", "protect_complete"))
        [(sealed,)] = self._seal_of(card, "card.reopened")
        self.assertEqual(sealed["_actor"],
                         {"type": "human", "ref": "dean-rivera"})
        self._lawful(card)
        snapshot = mint_correction_audience(
            self.conn, tenant_id=T1, card_id=card,
            corrected_notice_id=notice, harmed_recipients=[ref])
        confession = compose_and_approve_confession(
            self.conn, tenant_id=T1, card_id=card,
            confession_snapshot_id=snapshot, approver_ref="dean-rivera",
            reason="the notice sent residents toward the closed stair",
            authorizer=_NA1_AUTHORIZER, expiry=NOW + timedelta(days=2))
        self.assertEqual(self._protect(card), ("protect_complete", ["served"]),
                         "the confession seated a slot or moved the track on "
                         "a card whose audience-of-record is frozen")
        self.assertEqual(self._seal_of(card, "impact.expanded"), [])
        with self.conn.cursor() as cur:
            cur.execute("SELECT state, audience_idx, harm_correction FROM "
                        "spine.notices WHERE tenant_id = %s AND "
                        "notice_id = %s", (T1, confession))
            self.assertEqual(cur.fetchone(), ("approved", 0, True))
        self._lawful(card)
        self._fly(confession)
        self._lawful(card)
        resolve_notice(self.conn, tenant_id=T1, notice_id=confession,
                       actor_ref="ops-lead",
                       reason="the harmed residents were told in person")
        self.assertEqual(self._protect(card), ("protect_complete", ["served"]))
        s = self._lawful(card)
        self.assertTrue(terminals_unblocked(s),
                        f"the resolved confession left the card held: {s}")

    def test_a_REASSESSMENT_taking_the_LAST_notice_out_of_flight_completes(
            self):
        """Door 4463 A6, probe P6's shape. A guiding card's first notice
        resolves (its slot SERVED) while a second, approved, still flies. A
        criteria change invalidates the second — approved → pending_approval
        — and that was the last notice in flight over ended obligations, so
        the track completes in the same act; before U11g it stranded at
        `guiding`, law met. The re-approval U11f's rule then refuses."""
        first, card, _ = self._active("reas", phone="+12015550189", routed=True)
        second = self._redraft(card, "reas")
        record_approval(self.conn, tenant_id=T1, notice_id=second,
                        approver_ref="dean-rivera",
                        reason="the outage affects Lifecycle Hall")
        resolve_notice(self.conn, tenant_id=T1, notice_id=first,
                       actor_ref="ops-lead", reason="the east lift is back")
        self.assertEqual(self._protect(card), ("guiding", ["served"]),
                         "§5.9: guiding holds while any notice is live")
        out = reassess_notice(self.conn, tenant_id=T1, card_id=card,
                              notice_id=second, entities=["space-d6-reas"],
                              now=NOW, criteria_version="criteria/v2-u11g")
        self.assertEqual(out["classification"], "invalidated", out)
        self.assertEqual(self._protect(card), ("protect_complete", ["served"]),
                         "the reassessment took the last notice out of "
                         "flight over ended obligations and the track "
                         "stranded at guiding, law met")
        self._lawful(card)
        with self.assertRaises(ValueError) as caught:
            record_approval(self.conn, tenant_id=T1, notice_id=second,
                            approver_ref="dean-rivera",
                            reason="re-seen after the criteria change")
        self.assertIn("completed its protect track", str(caught.exception))

    # ── U11h — off the live span: a resting draft, the orphan, terminals
    # (door 4471 O1, A1, A2) ──────────────────────────────────────────────
    def _would_arm(self, notice):
        """How many rail items `worker._arm_approved` puts up for THIS
        notice — driven for real, inside a transaction that rolls back, so
        no other witness's rail moves."""
        with self.conn.transaction(force_rollback=True):
            worker._arm_approved(self.conn, tenant_id=T1)
            with self.conn.cursor() as cur:
                cur.execute("SELECT count(*) FROM spine.outbox WHERE "
                            "tenant_id = %s AND payload_ref->>'notice_id' = "
                            "%s", (T1, notice))
                return cur.fetchone()[0]

    def _mints(self, card):
        """C1a's irreversible traces on this card — sealed snapshots and
        staged `impact.assessed` — each counted under the tenant."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.impact_snapshots WHERE "
                        "tenant_id = %s AND card_id = %s", (T1, card))
            snapshots = cur.fetchone()[0]
            cur.execute("SELECT count(*) FROM spine.event_staging WHERE "
                        "tenant_id = %s AND card_id = %s AND "
                        "literal = 'impact.assessed'", (T1, card))
            return snapshots, cur.fetchone()[0]

    def test_a_RESTING_draft_on_a_card_that_has_LEFT_the_live_span_is_REFUSED(
            self):
        """Door 4471 O1, its §6(1) normal path. A routed card is drafted to
        `guiding` with the draft resting; a named human discharges the slot
        (a draft is not in flight), so the track completes and U11f's
        refusal holds while the card is active. Attestation takes `resolve`
        to `verified_resolved` and U11e's organ moves the base — written
        here as they write them. Before U11h `record_approval` refused only
        `(active, protect_complete)`: it approved this draft, the worker
        armed it, and it flew to an audience a named human had discharged
        (I5 broken on `resolved`). Refused now by name, in the store and at
        the console's door; the same door still approves a live card."""
        self.assertEqual(self._sign_in().status_code, 200)
        live, live_card, _ = self._drafted("livectl", phone="+12015550160", routed=True)
        [shown_live] = [n for n in self.client.get(
            f"/api/console/cards/{live_card}/notices").json()["notices"]
            if n["notice_id"] == live]
        r = self.client.post(f"/api/console/notices/{live}/approve",
                             json={"reason": "the outage affects the hall",
                                   "words_sha256": shown_live["words"]["words_sha256"]})
        self.assertEqual(r.status_code, 200, r.text)
        for i, base in enumerate(("resolved_pending_proof", "resolved")):
            draft, card, _ = self._drafted(
                f"left{i}", phone="+1201" + f"555016{i + 1}", routed=True)
            self.assertEqual(self._protect(card), ("guiding", ["unserved"]))
            discharge_audience(self.conn, tenant_id=T1, card_id=card,
                               audience_idx=0, actor_ref="dean-rivera",
                               reason="the wing emptied before anyone "
                                      "was told")
            self.assertEqual(self._protect(card),
                             ("protect_complete", ["discharged"]))
            with self.assertRaises(ValueError) as caught:
                record_approval(self.conn, tenant_id=T1, notice_id=draft,
                                approver_ref="dean-rivera",
                                reason="the outage affects the hall")
            self.assertIn("completed its protect track", str(caught.exception))
            self._leave_active(card, base)
            self._lawful(card)
            try:
                record_approval(self.conn, tenant_id=T1, notice_id=draft,
                                approver_ref="dean-rivera",
                                reason="the outage affects the hall")
                said = "APPROVED"
            except ValueError as e:
                said = str(e)
            with self.conn.cursor() as cur:
                cur.execute("SELECT state FROM spine.notices WHERE "
                            "tenant_id = %s AND notice_id = %s", (T1, draft))
                state = cur.fetchone()[0]
            self.assertEqual(
                (state, self._would_arm(draft)), ("draft", 0),
                f"on {base!r} a resting draft was approved and armed toward "
                f"an audience a named human discharged: {said}")
            self.assertIn(f"is {base!r}: it has left the live span", said)
            [shown_draft] = [n for n in self.client.get(
                f"/api/console/cards/{card}/notices").json()["notices"]
                if n["notice_id"] == draft]
            r = self.client.post(
                f"/api/console/notices/{draft}/approve",
                json={"reason": "the outage affects the hall",
                      "words_sha256": shown_draft["words"]["words_sha256"]})
            self.assertEqual(r.status_code, 409, r.text)
            self.assertIn("it has left the live span", r.json()["detail"])
            with self.conn.cursor() as cur:
                cur.execute("SELECT count(*) FROM spine.approvals WHERE "
                            "tenant_id = %s AND card_id = %s", (T1, card))
                approvals = cur.fetchone()[0]
                cur.execute("SELECT count(*) FROM spine.outbox WHERE "
                            "tenant_id = %s AND payload_ref->>'notice_id' = "
                            "%s", (T1, draft))
                armed = cur.fetchone()[0]
                cur.execute("SELECT state FROM spine.notices WHERE "
                            "tenant_id = %s AND notice_id = %s", (T1, draft))
                self.assertEqual((cur.fetchone()[0], approvals, armed),
                                 ("draft", 0, 0))
            self._lawful(card)

    def test_a_CONFESSION_refused_OFF_the_live_span_seals_NOTHING_first(self):
        """Door 4471 A1, its C1 driven through the console. A completed card
        with a sealed correction leaves `active` for
        `resolved_pending_proof`. U11g refused the confession by name, but
        in C1b — after C1c's `mint_correction_audience` had written the one
        irreversible row, so every refused attempt left an orphan
        `impact_snapshots` row and a staged `impact.assessed`. The read now
        sits above the mint: 409 with the route, and neither count moves."""
        notice, card, ref = self._completed("orphan", "+12015550163")
        fold_staging(self.conn, tenant_id=T1)
        with self.conn.cursor() as cur:
            cur.execute("SELECT event_id FROM spine.events WHERE "
                        "tenant_id = %s AND card_id = %s AND "
                        "literal = 'notice.approved'", (T1, card))
            approved_event = str(cur.fetchone()[0])
        issue_correction(self.conn, tenant_id=T1, card_id=card,
                         corrects_event_id=approved_event,
                         reason="the notice sent residents toward the "
                                "closed stair",
                         actor_ref="dean-rivera", harmed_recipients=[ref],
                         corrects_notice_id=notice)
        fold_staging(self.conn, tenant_id=T1)
        with self.conn.cursor() as cur:
            cur.execute("SELECT event_id FROM spine.events WHERE "
                        "tenant_id = %s AND card_id = %s AND "
                        "literal = 'correction.issued'", (T1, card))
            correction = str(cur.fetchone()[0])
        self._leave_active(card, "resolved_pending_proof")
        before = (self._mints(card), self._rows(card))
        self.assertEqual(self._sign_in().status_code, 200)
        r = self.client.post(
            f"/api/console/cards/{card}/confessions",
            json={"correction_event_id": correction,
                  "expiry": (datetime.now(timezone.utc)
                             + timedelta(days=2)).isoformat()})
        self.assertEqual(r.status_code, 409, r.text)
        self.assertIn("POST /cards/{id}/reopen", r.json()["detail"])
        self.assertEqual((self._mints(card), self._rows(card)), before,
                         "the refused confession sealed an orphan snapshot "
                         "or staged an impact.assessed before it refused")
        self._lawful(card)

    def test_a_CONFESSION_on_a_TERMINAL_whose_track_is_OPEN_is_REFUSED(self):
        """Door 4471 A2, its P6 shape: `(closed_not_campus, guiding,
        [served])`, model-reachable by `late_not_campus` and written here as
        the door wrote it (no production mover reaches it today). U11g's
        refusal read only a complete track, so a confession minted while the
        card was active seated an owed slot, sealed `impact.expanded` and
        approved a notice on a terminal — I5 broken. The confession's own
        refusal now covers every terminal, by name with the route, before
        any slot is seated (not merely `record_approval`'s later belt)."""
        notice, card, ref = self._completed("p6", "+12015550164")
        snapshot = mint_correction_audience(
            self.conn, tenant_id=T1, card_id=card,
            corrected_notice_id=notice, harmed_recipients=[ref])
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.cards SET base = 'closed_not_campus', "
                        "protect = 'guiding' WHERE tenant_id = %s AND "
                        "card_id = %s", (T1, card))
        self._lawful(card)
        before = self._rows(card)
        with self.assertRaises(ValueError) as caught:
            compose_and_approve_confession(
                self.conn, tenant_id=T1, card_id=card,
                confession_snapshot_id=snapshot, approver_ref="dean-rivera",
                reason="the notice sent residents toward the closed stair",
                authorizer=_NA1_AUTHORIZER, expiry=NOW + timedelta(days=2))
        self.assertIn("is 'closed_not_campus' with its protect track at "
                      "'guiding'", str(caught.exception))
        self.assertIn("reopen_for_correction", str(caught.exception))
        self.assertEqual(self._rows(card), before,
                         "the refused confession seated a slot on a terminal")
        self.assertEqual(self._seal_of(card, "impact.expanded"), [])
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.approvals WHERE "
                        "tenant_id = %s AND card_id = %s", (T1, card))
            self.assertEqual(cur.fetchone()[0], 1,
                             "the refusal left a confession approval")
        self._lawful(card)

    # ── U11j — on a reopened card only the correction's notices approve; a
    # discharge and an approval on one slot cannot both pass (door 4482) ──
    def test_on_a_REOPENED_card_only_the_CORRECTIONS_notice_is_approved(self):
        """Door 4482 A1, settled on canon's letter: §5.9's reopen opens *"a
        fresh notice lifecycle on the (frozen) sealed audience-of-record"* —
        a correction's. O1's road to `resolved`: the draft rests, a named
        human discharges its slot, the card resolves and is reopened. Before
        U11j `record_approval` took the reopened base as live, approved that
        stale ORDINARY draft, and the worker armed it toward the audience the
        human had discharged. Refused now by name, in the store and at the
        console's door, with nothing written. A second card — its signed
        notice served the slot, a later draft rests — is refused the same
        way, and on it the correction's own notice still approves, flies and
        resolves (U11g's frozen path), and the stale draft still takes the
        end its sentence names."""
        self.assertEqual(self._sign_in().status_code, 200)
        stale0, card0, _ = self._drafted("reop0", phone="+12015550170",
                                         routed=True)
        discharge_audience(self.conn, tenant_id=T1, card_id=card0,
                           audience_idx=0, actor_ref="dean-rivera",
                           reason="the wing emptied before anyone was told")
        signed, card1, ref = self._completed("reop1", "+12015550171")
        stale1 = self._redraft(card1, "reop1")
        for stale, card in ((stale0, card0), (stale1, card1)):
            self._leave_active(card, "resolved")
            reopen_for_correction(
                self.conn, tenant_id=T1, card_id=card,
                actor_ref="dean-rivera",
                reason="residents were sent toward the closed stair")
            self._lawful(card)
            with self.conn.cursor() as cur:
                cur.execute("SELECT count(*) FROM spine.approvals WHERE "
                            "tenant_id = %s AND card_id = %s", (T1, card))
                approvals = cur.fetchone()[0]
            try:
                record_approval(self.conn, tenant_id=T1, notice_id=stale,
                                approver_ref="dean-rivera",
                                reason="the outage affects the hall")
                said = "APPROVED"
            except ValueError as e:
                said = str(e)
            with self.conn.cursor() as cur:
                cur.execute("SELECT state FROM spine.notices WHERE "
                            "tenant_id = %s AND notice_id = %s", (T1, stale))
                state = cur.fetchone()[0]
            self.assertEqual(
                (state, self._would_arm(stale)), ("draft", 0),
                f"a stale ORDINARY draft was approved and armed on a "
                f"reopened card: {said}")
            self.assertIn("is 'reopened_for_correction': ", said)
            self.assertIn("its only lawful ends are reject or withdraw", said)
            [shown_stale] = [n for n in self.client.get(
                f"/api/console/cards/{card}/notices").json()["notices"]
                if n["notice_id"] == stale]
            r = self.client.post(
                f"/api/console/notices/{stale}/approve",
                json={"reason": "the outage affects the hall",
                      "words_sha256": shown_stale["words"]["words_sha256"]})
            self.assertEqual(r.status_code, 409, r.text)
            self.assertIn("only the correction's own notice",
                          r.json()["detail"])
            with self.conn.cursor() as cur:
                cur.execute("SELECT state, approval_id FROM spine.notices "
                            "WHERE tenant_id = %s AND notice_id = %s",
                            (T1, stale))
                self.assertEqual(cur.fetchone(), ("draft", None))
                cur.execute("SELECT count(*) FROM spine.approvals WHERE "
                            "tenant_id = %s AND card_id = %s", (T1, card))
                self.assertEqual(cur.fetchone()[0], approvals,
                                 "the refusal left an approval row behind")
        snapshot = mint_correction_audience(
            self.conn, tenant_id=T1, card_id=card1,
            corrected_notice_id=signed, harmed_recipients=[ref])
        confession = compose_and_approve_confession(
            self.conn, tenant_id=T1, card_id=card1,
            confession_snapshot_id=snapshot, approver_ref="dean-rivera",
            reason="the notice sent residents toward the closed stair",
            authorizer=_NA1_AUTHORIZER, expiry=NOW + timedelta(days=2))
        with self.conn.cursor() as cur:
            cur.execute("SELECT state, audience_idx, harm_correction FROM "
                        "spine.notices WHERE tenant_id = %s AND "
                        "notice_id = %s", (T1, confession))
            self.assertEqual(cur.fetchone(), ("approved", 0, True))
        self._fly(confession)
        resolve_notice(self.conn, tenant_id=T1, notice_id=confession,
                       actor_ref="ops-lead",
                       reason="the harmed residents were told in person")
        reject_notice(self.conn, tenant_id=T1, notice_id=stale1,
                      actor_ref="dean-rivera",
                      reason="the correction told them; this draft is stale")
        self.assertEqual(self._protect(card1),
                         ("protect_complete", ["served"]))
        self._lawful(card1)

    def _race(self, sfx, phone, approve_first):
        """Door 4482 P9 on two connections: a named human approves slot 0's
        draft while another discharges slot 0. The first act pauses inside
        its transaction, after its locks, until the second is seen WAITING
        on a lock (or has finished); both connections carry a statement
        timeout, so a deadlock or a hang fails rather than stalls. Slot 1 is
        owed beside slot 0 (written, `test_console_holds`' two-slot shape),
        so the discharge never completes the track and the approval must
        meet the slot itself. Returns each act's result or exception."""
        import threading
        import time
        from unittest import mock

        from packages.spine import protect
        from packages.spine.notify import compose
        draft, card, _ = self._drafted(sfx, phone=phone, routed=True)
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.audiences (tenant_id, card_id, "
                        "audience_idx) VALUES (%s,%s,1)", (T1, card))
        self._lawful(card)
        conns = {k: psycopg.connect(db_util.DSN, autocommit=True)
                 for k in ("approve", "discharge", "watch")}
        for k in ("approve", "discharge"):
            with conns[k].cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                            (T1,))
                cur.execute("SET statement_timeout = '20s'")
        acts = {
            "approve": lambda c: record_approval(
                c, tenant_id=T1, notice_id=draft, approver_ref="dean-rivera",
                reason="the outage affects the hall"),
            "discharge": lambda c: discharge_audience(
                c, tenant_id=T1, card_id=card, audience_idx=0,
                actor_ref="ops-lead",
                reason="the wing emptied before anyone was told")}
        out = {"waited": False, "draft": draft, "card": card}

        def run(name):
            try:
                out[name] = acts[name](conns[name])
            except Exception as exc:  # the outcome IS the assertion
                out[name] = exc

        first, second = (("approve", "discharge") if approve_first
                         else ("discharge", "approve"))
        racer = threading.Thread(target=run, args=(second,))
        # each act's last call before it writes, with its locks held
        where = ((compose, "snapshot_commitment") if approve_first
                 else (protect, "complete_protect"))
        real = getattr(*where)

        def hold_then_proceed(*a, **kw):
            racer.start()
            pid = conns[second].info.backend_pid
            for _ in range(200):
                with conns["watch"].cursor() as cur:
                    cur.execute("SELECT wait_event_type FROM "
                                "pg_stat_activity WHERE pid = %s", (pid,))
                    if cur.fetchone()[0] == "Lock":
                        out["waited"] = True
                        break
                if not racer.is_alive():
                    break
                time.sleep(0.05)
            return real(*a, **kw)

        try:
            with mock.patch.object(*where, hold_then_proceed):
                run(first)
            racer.join(30)
        finally:
            for c in conns.values():
                c.close()
        self.assertFalse(racer.is_alive(), "the second act never finished")
        return out

    def test_an_APPROVAL_holding_its_locks_makes_a_racing_DISCHARGE_refuse(
            self):
        """Door 4482 A2, its P9 exactly. Before U11j the discharge's
        in-flight predicate read its statement's snapshot, so an approval
        holding its locks was invisible: the CAS passed, the discharge
        waited only at `complete_protect`'s card lock, and BOTH committed —
        a notice approved and armed toward an audience whose sealed
        discharge says it will never be told. The discharge now takes the
        card lock before its CAS: it waits, then meets the approved notice
        in flight and refuses by name, writing nothing."""
        out = self._race("race0", "+12015550172", approve_first=True)
        self.assertIsInstance(out["discharge"], ValueError,
                              f"BOTH acts passed on one slot: {out}")
        self.assertIsInstance(out["approve"], str, out)
        self.assertIn("has a notice in flight (approved)",
                      str(out["discharge"]))
        self.assertTrue(out["waited"], "the discharge was never seen waiting "
                        "on a lock — the interleaving was not forced")
        self.assertEqual(self._protect(out["card"]),
                         ("guiding", ["unserved", "unserved"]))
        self.assertEqual(
            self._seal_of(out["card"], "protect.obligation_discharged"), [])
        self._lawful(out["card"])

    def test_a_DISCHARGE_holding_the_card_makes_a_racing_APPROVAL_refuse(
            self):
        """The other order. The discharge holds the card lock through its
        CAS; the approval waits at the same lock, then reads the slot — now
        discharged — and refuses by name: no approval row, the draft rests,
        nothing armed. Without the slot read it approved over the seal."""
        out = self._race("race1", "+12015550173", approve_first=False)
        self.assertIsInstance(out["approve"], ValueError,
                              f"BOTH acts passed on one slot: {out}")
        self.assertIsInstance(out["discharge"], dict, out)
        self.assertIn("was discharged by a named human", str(out["approve"]))
        self.assertTrue(out["waited"], "the approval was never seen waiting "
                        "on a lock — the interleaving was not forced")
        self.assertEqual(self._protect(out["card"]),
                         ("guiding", ["discharged", "unserved"]))
        with self.conn.cursor() as cur:
            cur.execute("SELECT state, approval_id FROM spine.notices WHERE "
                        "tenant_id = %s AND notice_id = %s",
                        (T1, out["draft"]))
            self.assertEqual(cur.fetchone(), ("draft", None))
            cur.execute("SELECT count(*) FROM spine.approvals WHERE "
                        "tenant_id = %s AND card_id = %s", (T1, out["card"]))
            self.assertEqual(cur.fetchone()[0], 0)
        self.assertEqual(self._would_arm(out["draft"]), 0)
        self._lawful(out["card"])

    # ── R-1 — the rail's own card predicate (door 4482 A5) ───────────────
    def test_an_APPROVED_notice_on_a_card_OFF_the_live_span_is_never_ARMED(
            self):
        """Door 4482 A5: `_arm_approved` read no card, so the one writer of
        `approved` (`record_approval`, which refuses off the span) was the
        only wall between an ordinary approved notice and the wire. Here
        the notice is approved while the card is live — lawful, and the rail
        would take it — and then the card is written off the span beneath
        it, the shape a second writer of `approved` or of the base would
        leave. The rail refuses it for every off-span base, by the same
        `OFF_SPAN` set `record_approval` reads. RED on the base: armed 1."""
        draft, card, _ = self._drafted("r1arm", phone="+12015550165",
                                       routed=True)
        record_approval(self.conn, tenant_id=T1, notice_id=draft,
                        approver_ref="dean-rivera",
                        reason="the outage affects the hall")
        self.assertEqual(self._would_arm(draft), 1,
                         "the control: an approved notice on a live card is "
                         "armed")
        for base in ("resolved_pending_proof", "resolved",
                     "closed_unverified", "closed_not_campus", "merged"):
            with self.subTest(base=base):
                # PR-42: this state is now uncommittable. Retain the real
                # rail guard witness in a rollback-only enclosing transaction;
                # _would_arm already supports a nested savepoint. Direct-store
                # tests separately require each final commit to refuse.
                with self.conn.transaction(force_rollback=True):
                    with self.conn.cursor() as cur:
                        cur.execute(
                            "UPDATE spine.cards SET base = %s, resolve = %s, "
                            "protect = 'protect_complete' WHERE tenant_id = %s "
                            "AND card_id = %s",
                            (base, "closed_unverified"
                             if base == "closed_unverified"
                             else "verified_resolved", T1, card))
                    self.assertEqual(
                        self._would_arm(draft), 0,
                        f"an approved ordinary notice on a {base!r} card was "
                        "put on the rail toward the wire")


    def test_due_dispatch_ends_serving_with_clock_seal_and_no_attempts(self):
        """The existing expiry organ closes a stranded dispatch even if no
        delivery row was ever minted. ~~the audience remains owed~~ Its
        audience is served at that end and the routed card's protect track
        completes, as `expired` does (#483, design A, the founder's decision
        of 2026-11-24); the person it never reached is a named human's last
        inch."""
        notice, card, ref = self._drafted("fexzero", routed=True)
        record_approval(self.conn, tenant_id=T1, notice_id=notice,
                        approver_ref="dean-rivera", reason="fictional hall")
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.notices SET state = 'dispatching', "
                        "expiry = clock_timestamp() WHERE tenant_id = %s "
                        "AND notice_id = %s", (T1, notice))
            cur.execute("SELECT expiry FROM spine.notices WHERE notice_id = %s",
                        (notice,))
            original_expiry = cur.fetchone()[0]
        beat = worker.beat(self.conn, tenant_id=T1, understanding=None,
                           adapter=None, sign=None, window_at=None, now=NOW)
        self.assertEqual(beat["lifecycle"]["dispatch_expired"], 1)
        self.assertGreaterEqual(beat["last_inch"]["opened"], 1)
        self.assertNotIn("lifecycle", beat["errors"])
        self.assertNotIn("last_inch", beat["errors"])
        with self.conn.cursor() as cur:
            cur.execute("SELECT n.state, a.status, c.protect FROM spine.notices n "
                        "JOIN spine.audiences a ON a.tenant_id = n.tenant_id "
                        "AND a.card_id = n.card_id AND a.audience_idx = n.audience_idx "
                        "JOIN spine.cards c ON c.tenant_id = n.tenant_id "
                        "AND c.card_id = n.card_id WHERE n.notice_id = %s",
                        (notice,))
            self.assertEqual(cur.fetchone(),
                             ("dispatch_expired", "served",
                              "protect_complete"))
        seals = [r[0] for r in self._seal_of(card, "notice.expired")
                 if r[0].get("notice_id") == notice]
        self.assertEqual(len(seals), 1)
        self.assertEqual((seals[0]["from_state"], seals[0]["to_state"],
                          seals[0]["expiry"], seals[0]["reached_at_end"]),
                         ("dispatching", "dispatch_expired",
                          original_expiry.isoformat(), []))
        self.assertNotIn("served", seals[0])
        with self.conn.cursor() as cur:
            cur.execute("SELECT task_id,member_ref,reason FROM "
                        "spine.restore_reach_tasks WHERE tenant_id = %s "
                        "AND notice_id = %s", (T1, notice))
            task_id, task_ref, task_reason = cur.fetchone()
        self.assertEqual((task_ref, task_reason), (ref, "dispatch_expired"))
        self.client.cookies.clear()
        self.assertEqual(self.client.get("/api/console/escalations").status_code,
                         401)
        self.assertEqual(self._sign_in().status_code, 200)
        seen = self.client.get("/api/console/escalations")
        self.assertEqual(seen.status_code, 200, seen.text)
        self.assertIn(ref, {e["member_ref"] for e in seen.json()["escalations"]})
        resolved = self.client.post(
            f"/api/console/escalations/{task_id}/resolve",
            json={"reason": "fictional operator checked by phone"})
        self.assertEqual(resolved.status_code, 200, resolved.text)
        with self.conn.cursor() as cur:
            cur.execute("SELECT resolved_by FROM spine.restore_reach_tasks "
                        "WHERE task_id = %s", (task_id,))
            self.assertEqual(cur.fetchone()[0], "dean-rivera")
        self.assertEqual(expire_due_notices(self.conn, tenant_id=T1, now=NOW), [])
        with self.assertRaises(ValueError):
            _activate(self.conn, tenant_id=T1, notice_id=notice)

    def test_inflight_accept_survives_end_and_new_handoff_is_fenced(self):
        notice, card, ref = self._drafted("fexflight")
        record_approval(self.conn, tenant_id=T1, notice_id=notice,
                        approver_ref="dean-rivera", reason="fictional hall")
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.notices SET state = 'dispatching', "
                        "expiry = clock_timestamp() WHERE notice_id = %s",
                        (notice,))
            cur.execute("INSERT INTO spine.delivery_projections "
                        "(tenant_id,notice_id,recipient_ref,channel,endpoint,state) "
                        "VALUES (%s,%s,%s,'sms','+12015550191','sending') "
                        "RETURNING delivery_id", (T1, notice, ref))
            in_flight = cur.fetchone()[0]
            cur.execute("INSERT INTO spine.delivery_projections "
                        "(tenant_id,notice_id,recipient_ref,channel,endpoint,state) "
                        "VALUES (%s,%s,%s,'email','r@example.edu','queued') "
                        "RETURNING delivery_id", (T1, notice, ref))
            queued = cur.fetchone()[0]
        expire_due_notices(self.conn, tenant_id=T1, now=NOW)
        with self.conn.cursor() as cur:
            cur.execute("SELECT state,detail FROM spine.delivery_projections "
                        "WHERE delivery_id = %s", (queued,))
            queued_state, detail = cur.fetchone()
            self.assertEqual(queued_state, "endpoint_suppressed")
            self.assertIn("never sent", detail)
            cur.execute("SELECT state FROM spine.delivery_projections "
                        "WHERE delivery_id = %s", (in_flight,))
            self.assertEqual(cur.fetchone()[0], "sending")
        sealed_rows = [r[0] for r in self._seal_of(
            card, "delivery.endpoint_suppressed")
            if r[0].get("notice_id") == notice]
        self.assertEqual(len(sealed_rows), 1)
        self.assertEqual(sealed_rows[0]["member_ref"], ref)
        # #512 (ruling 161): the provider's accept of the text in flight is
        # `dispatched`; 0144 refuses `sending → gateway_accepted`
        _move(self.conn, tenant_id=T1, card_id=card, delivery_id=in_flight,
              expect="sending", to="dispatched", provider_ref="fake-accept")
        with self.conn.cursor() as cur:
            cur.execute("SELECT state,receipt_ref,page_token FROM spine.delivery_projections "
                        "WHERE delivery_id = %s", (in_flight,))
            state, receipt, token = cur.fetchone()
            self.assertEqual((state, receipt),
                             ("dispatched", "fake-accept"))
            cur.execute("INSERT INTO spine.delivery_projections "
                        "(tenant_id,notice_id,recipient_ref,channel,endpoint,state) "
                        "VALUES (%s,%s,%s,'sms','+12015550191','queued') "
                        "RETURNING delivery_id", (T1, notice, ref + "-late"))
            after_end = cur.fetchone()[0]
        page = self.client.get(f"/n/{token}")
        self.assertEqual(page.status_code, 200, page.text)
        self.assertIn("This notice has expired.", page.text)
        self.assertNotIn("status of this notice could not be determined",
                         page.text)
        with self.assertRaises(EpochStale):
            _move(self.conn, tenant_id=T1, card_id=card,
                  delivery_id=after_end, expect="queued", to="sending",
                  notice_id=notice, wire="fake", channel="sms")

    def test_database_clock_refuses_future_dispatch_then_ends_due_dispatch(self):
        notice, _, _ = self._drafted("fexclock")
        record_approval(self.conn, tenant_id=T1, notice_id=notice,
                        approver_ref="dean-rivera", reason="fictional hall")
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.notices SET state = 'dispatching', "
                        "expiry = clock_timestamp() + interval '60 seconds' "
                        "WHERE tenant_id = %s AND notice_id = %s",
                        (T1, notice))
        # A caller clock past this dispatch's database expiry (60 s ahead)
        # has no authority over it. Five minutes, not a year: an ACTIVE
        # notice still ends on the worker's clock (Q-35, `worker._expire`;
        # main's `test_confession_told_first` w11b), and this campus's other
        # active notices carry clocks days away, so this sweep ends nothing.
        caller_future = datetime.now(timezone.utc) + timedelta(minutes=5)
        self.assertEqual(expire_due_notices(self.conn, tenant_id=T1,
                                            now=caller_future), [])
        with self.conn.cursor() as cur:
            cur.execute("SELECT state FROM spine.notices WHERE notice_id = %s",
                        (notice,))
            self.assertEqual(cur.fetchone()[0], "dispatching")
            cur.execute("UPDATE spine.notices SET expiry = clock_timestamp() "
                        "WHERE tenant_id = %s AND notice_id = %s",
                        (T1, notice))
        self.assertEqual(
            [(e["notice_id"], e["state"]) for e in
             expire_due_notices(self.conn, tenant_id=T1, now=NOW)],
            [(notice, "dispatch_expired")])

    def test_two_sweepers_and_activation_share_one_due_end(self):
        notice, card, ref = self._drafted("fexrace")
        record_approval(self.conn, tenant_id=T1, notice_id=notice,
                        approver_ref="dean-rivera", reason="fictional hall")
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.notices SET state = 'dispatching', "
                        "expiry = clock_timestamp() WHERE notice_id = %s",
                        (notice,))

        start = threading.Barrier(4)

        def contender(activate):
            conn = psycopg.connect(db_util.DSN, autocommit=True,
                                   application_name="fex-race")
            try:
                with conn.cursor() as cur:
                    cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                                (T1,))
                start.wait(timeout=10)
                if activate:
                    try:
                        _activate(conn, tenant_id=T1, notice_id=notice)
                    except ValueError:
                        return []
                    return ["activated"]
                return expire_due_notices(conn, tenant_id=T1, now=NOW)
            finally:
                conn.close()

        with ThreadPoolExecutor(max_workers=3) as pool:
            with self.conn.transaction(), self.conn.cursor() as cur:
                cur.execute("SELECT card_id FROM spine.cards WHERE tenant_id = %s "
                            "AND card_id = %s FOR NO KEY UPDATE", (T1, card))
                futures = [pool.submit(contender, False),
                           pool.submit(contender, False),
                           pool.submit(contender, True)]
                start.wait(timeout=10)
                deadline = time.monotonic() + 10
                waiting = 0
                while time.monotonic() < deadline:
                    cur.execute("SELECT pg_stat_clear_snapshot()")
                    cur.execute("SELECT count(*) FROM pg_stat_activity "
                                "WHERE application_name = 'fex-race' "
                                "AND wait_event_type = 'Lock'")
                    waiting = cur.fetchone()[0]
                    if waiting == 3:
                        break
                    time.sleep(0.05)
                self.assertEqual(waiting, 3, "contenders did not overlap on "
                                 "the notice's parent lock")
            # Exiting this transaction releases the deliberately held lock.
            outcomes = [f.result(timeout=20) for f in futures]
        self.assertEqual(sum(len(o) for o in outcomes), 1)
        self.assertEqual(outcomes[2], [])
        with self.conn.cursor() as cur:
            cur.execute("SELECT state FROM spine.notices WHERE notice_id = %s",
                        (notice,))
            self.assertEqual(cur.fetchone()[0], "dispatch_expired")
        seals = [r[0] for r in self._seal_of(card, "notice.expired")
                 if r[0].get("notice_id") == notice]
        self.assertEqual(len(seals), 1)

    def test_other_tenant_cannot_end_or_activate_this_notice(self):
        other = "00000000-0000-4000-8000-0000000000e5"
        notice, _, _ = self._drafted("fexactive")
        record_approval(self.conn, tenant_id=T1, notice_id=notice,
                        approver_ref="dean-rivera", reason="fictional hall")
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.notices SET state = 'dispatching', "
                        "expiry = clock_timestamp() WHERE notice_id = %s",
                        (notice,))
            cur.execute("INSERT INTO spine.tenants "
                        "(tenant_id,slug,display_name,synthetic) "
                        "VALUES (%s,'fex-other','Other Fictional Campus',true) "
                        "ON CONFLICT DO NOTHING", (other,))
        conn = psycopg.connect(db_util.DSN, autocommit=True)
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                            (other,))
            self.assertEqual(expire_due_notices(conn, tenant_id=other,
                                                now=NOW), [])
            with self.assertRaises(LookupError):
                _activate(conn, tenant_id=other, notice_id=notice)
        finally:
            conn.close()
        with self.conn.cursor() as cur:
            cur.execute("SELECT state FROM spine.notices WHERE notice_id = %s",
                        (notice,))
            self.assertEqual(cur.fetchone()[0], "dispatching")
        expire_due_notices(self.conn, tenant_id=T1)

    def test_one_expiry_failure_is_counted_and_next_notice_still_ends(self):
        from packages.spine.notify import lifecycle

        notices = []
        for suffix in ("fexbad", "fexgood"):
            notice, _, _ = self._drafted(suffix)
            record_approval(self.conn, tenant_id=T1, notice_id=notice,
                            approver_ref="dean-rivera", reason="fictional hall")
            with self.conn.cursor() as cur:
                cur.execute("UPDATE spine.notices SET state = 'dispatching', "
                            "expiry = clock_timestamp() WHERE notice_id = %s",
                            (notice,))
            notices.append(notice)
        original = lifecycle._end_notice

        def one_broken(conn, **kw):
            if kw["notice_id"] == notices[0]:
                raise RuntimeError("fictional malformed record")
            return original(conn, **kw)

        with patch.object(lifecycle, "_end_notice", side_effect=one_broken):
            result = worker._expire(self.conn, tenant_id=T1)
        self.assertEqual(result["dispatch_expired"], 1)
        self.assertEqual(result["expiry_refused"], 1)
        with self.conn.cursor() as cur:
            cur.execute("SELECT state FROM spine.notices WHERE notice_id = %s",
                        (notices[1],))
            self.assertEqual(cur.fetchone()[0], "dispatch_expired")
        # Clean the deliberately refused fixture through the ordinary path.
        self.assertEqual(len(expire_due_notices(self.conn, tenant_id=T1)), 1)


if __name__ == "__main__":
    unittest.main()
