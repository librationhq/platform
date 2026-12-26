"""Journey B composite end-to-end witness: mid-dispatch expiry + attempt-vs-reach
honesty + holder naming (`held_by`) + high-need page delivery vs acknowledgement.

Journey B asks: *"Notice expires during dispatch; operator distinguishes
attempted send from confirmed reach and sees who owes follow-up."*

Existing witnesses each cover one half of this journey in isolation:
  - `test_dispatch_expiry_serves.py` drives mid-dispatch expiry and delivery
    rungs, asserting `notice_owner_ref` but never `held_by` on
    `GET /api/console/escalations` or `GET /api/console/dispatch`.
  - `test_follow_up_names_a_human.py` asserts `held_by` on both routes without
    walking the mixed delivery-honesty rungs (`gateway_accepted`, `dispatched`,
    `failed`, `outcome_ambiguous`, late carrier DLR, withdrawn email, and
    no-phone high-need) alongside `page_delivery_attempts` vs human page
    acknowledgement.

This module composes the full Journey B path on one fictional campus through
the public doors (`TestClient(app)`, `worker.beat`, `record_dlr`,
`GET /n/{token}`, signed-in `GET /api/console/cards/{card}/notices`,
`GET /api/console/escalations`, `GET /api/console/dispatch`,
`PUT /api/console/oncall/roster`, `POST /api/console/pages/{page_id}/acknowledge`,
`POST /api/console/cards/{card}/assign`,
`POST /api/console/assignments/{assignment_id}/reassign`, and
`POST /api/console/escalations/{task_id}/resolve`):

  K1  A provider-accepted SMS (`dispatched`), a wire-refused SMS (`failed`),
      an ambiguous SMS (`outcome_ambiguous`), a late-accepted / late-DLR SMS
      (`dispatch_expired` + post-expiry `gateway_accepted`), or a high-need
      no-phone recipient is misread as confirmed reach or dropped from
      follow-up.
  K2  A pre-expiry carrier-confirmed recipient (`gateway_accepted` sealed in
      `notice.expired.reached_at_end`) receives a spurious follow-up task.
  K3  Any SMS or email delivery rung claims a read (`claims_read=True` or
      `honesty="confirmed"`), or the recipient page `/n/{token}` hides expiry.
  K4  Follow-up tasks name only the graph duty seat (`notice_owner_ref`)
      instead of an active, sign-in-capable console seat (`held_by`) on both
      `GET /api/console/escalations` and `GET /api/console/dispatch`.
  K5  A holder departure or card reassignment leaves stale `held_by` on either
      route, extends `ack_due`, or drops the `from_holding` chain.
  K6  An accepted SMS page delivery attempt on `GET /api/console/dispatch`
      masquerades as human acknowledgement (`acked_at`), allows an unaddressed
      seat to acknowledge, leaks pager/member endpoints, or closes the
      underlying high-need resident follow-up on page acknowledgement.

All clocks are passed in (`now`, `send_clock`, `window_at`) or read from the
database clock; nothing sleeps. Fictional data only (`example.edu`, dialable
`201-555-01xx` E.164 numbers).
"""
from __future__ import annotations

import os
import pathlib
import sys
import unittest
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from pydantic import ValidationError  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.api.console_api import AckIn  # noqa: E402
from packages.spine.console.dispatch_read import (  # noqa: E402
    DispatchAttempt, DispatchFollowUp, DispatchPage, OpenDispatch)
from packages.spine.console.escalation_read import (  # noqa: E402
    Escalation, OpenEscalations)
from packages.spine.console.notice_read import (  # noqa: E402
    CardNotice, CardNotices, DeliveryRung, _classify)
from packages.spine.notify import restore_reach  # noqa: E402
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.provider import (  # noqa: E402
    SendAmbiguous, SendRefused)
from packages.spine.notify.send import record_dlr  # noqa: E402
from packages.spine.notify.twilio_shape import (  # noqa: E402
    is_dialable_fictional_number)
from packages.spine.notify.withheld import withheld_why  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T = db_util.TENANT
NOW = datetime(2026, 8, 14, 14, 0, tzinfo=timezone.utc)
CAMPUS_TZ = "America/Los_Angeles"
PASSWORD = "meridian-sandbox"  # 0092's seeded fictional seat password
APPROVER = "dean-rivera"
DISPATCHER = "ops-lead"
#: A routed duty seat of the fictional graph (0032), not a console seat.
DUTY = "seat-access-coordinator"
REASON = "dispatch_expired"
APP_LOGIN = "jb_witness_gate_a"
APP_PASSWORD = "jb-witness-fictional"

ONCALL_1, BACKUP_1 = "jb-oncall-a", "jb-backup-a"
ONCALL_2, BACKUP_2 = "jb-oncall-b", "jb-backup-b"
ASSIGNEE_A, ASSIGNEE_B = "jb-assign-a", "jb-assign-b"

# Dialable fictional numbers (201-555-01xx E.164).
PHONE_REACHED = "+12015550171"
PHONE_DISPATCHED = "+12015550172"
PHONE_REFUSED = "+12015550173"
PHONE_AMBIGUOUS = "+12015550174"
PHONE_FLYING = "+12015550175"
PHONE_ASSIGN_REACHED = "+12015550176"
PHONE_ASSIGN_UNREACHED = "+12015550177"
PAGER_1 = "+12015550181"
BACKUP_PAGER_1 = "+12015550182"
PAGER_2 = "+12015550183"
BACKUP_PAGER_2 = "+12015550184"

ALL_FICTIONAL_PHONES = (
    PHONE_REACHED, PHONE_DISPATCHED, PHONE_REFUSED, PHONE_AMBIGUOUS,
    PHONE_FLYING, PHONE_ASSIGN_REACHED, PHONE_ASSIGN_UNREACHED,
    PAGER_1, BACKUP_PAGER_1, PAGER_2, BACKUP_PAGER_2,
)

ATTEMPT_KEYS = frozenset({
    "slot", "try_no", "state", "seat_ref", "created_at", "observed_at",
})
FOLLOW_UP_KEYS = frozenset({
    "task_id", "notice_id", "card_id", "holding_id", "held_by",
    "held_since", "ack_due",
})


def _daytime(_moment):
    """Campus window seam held at business hours so high-need paging proves
    its any-hour law without reading a wall clock."""
    return "business_hours"


def _at(value):
    return datetime.fromisoformat(value) if isinstance(value, str) else value


class _Carrier:
    """Stand-in SMS wire for both `dispatch` and `page_delivery`: `fates` maps
    an endpoint to `accept`, `refuse`, `ambiguous`, or a callable run inside
    `send()` while the call is in flight."""

    wire = "fake"

    def __init__(self, fates=None):
        self.fates = dict(fates or {})
        self.sent = []

    def send(self, *, endpoint, body, client_ref):
        self.sent.append(endpoint)
        fate = self.fates.get(endpoint, "accept")
        if fate == "refuse":
            raise SendRefused("the fictional carrier refused this number")
        if fate == "ambiguous":
            raise SendAmbiguous("the fictional transport dropped before reply")
        if callable(fate):
            fate()
        return f"SM-{str(client_ref)[:12]}"

    def lookup(self, *, client_ref):
        return None


class _Mail:
    """Stand-in email wire: provider accept lands at `dispatched`, never reach."""

    wire = "fake"

    def __init__(self):
        self.sent = []

    def send(self, *, endpoint, subject, body, client_ref):
        self.sent.append(endpoint)
        return f"SES-{str(client_ref)[:12]}"

    def lookup(self, *, client_ref):
        return None


class JourneyBOfflineContractCheck(unittest.TestCase):
    """Fast no-DB falsifiability checks pinning the exact response contracts,
    delivery-honesty classifications, withheld-reason parsing, and dialable
    fictional numbers used by the live-PG Journey B composite witness."""

    def test_delivery_honesty_classification_never_claims_read_for_sms_or_email(
            self):
        for state in ("gateway_accepted", "dispatched", "outcome_ambiguous",
                      "sending", "queued", "carrier_delivered"):
            with self.subTest(state=state):
                self.assertEqual(_classify(state), ("presumed", False))
        for state in ("failed", "endpoint_suppressed"):
            with self.subTest(state=state):
                self.assertEqual(_classify(state), ("did_not_go", False))
        # Non-vacuity: confirmed_read is the sole state that earns confirmed.
        self.assertEqual(_classify("confirmed_read"), ("confirmed", True))
        self.assertEqual(withheld_why("no_endpoint"), "no_endpoint")
        self.assertEqual(
            withheld_why("notice dispatch_expired: never sent — expiry passed"),
            "notice_dispatch_expired")

    def test_console_response_models_pin_exact_journey_b_fields_and_forbid_extras(
            self):
        self.assertEqual(set(DispatchAttempt.model_fields), ATTEMPT_KEYS)
        self.assertEqual(set(DispatchFollowUp.model_fields), FOLLOW_UP_KEYS)
        self.assertNotIn("member_ref", DispatchFollowUp.model_fields)
        self.assertTrue({
            "task_id", "member_ref", "notice_id", "reason", "high_need",
            "opened_at", "notice_owner_ref", "notice_urgency",
            "notice_harm_correction", "notice_state", "holding_id",
            "held_by", "holder_basis", "held_since", "ack_due",
        } == set(Escalation.model_fields))
        self.assertTrue({
            "page_id", "subject_kind", "subject_id", "card_id",
            "contact_ref", "channel", "sent_at", "ack_deadline",
            "stale_sealed_at", "manual_required_at", "attempts",
            "item_count",
        } == set(DispatchPage.model_fields))
        self.assertEqual(
            set(OpenDispatch.model_fields),
            {"pages", "assignments", "follow_ups"})
        self.assertEqual(set(OpenEscalations.model_fields), {"escalations"})
        self.assertEqual(
            set(CardNotices.model_fields), {"card_id", "notices"})
        self.assertTrue({
            "notice_id", "state", "owner_ref", "urgency", "harm_correction",
            "expiry", "approval", "recipient_count", "deliveries",
            "confession", "words", "approvable", "unapprovable_reason",
            "aggregate_cap_hold", "rendering_hash", "approvable_detail",
        } == set(CardNotice.model_fields))
        self.assertEqual(
            set(DeliveryRung.model_fields),
            {"channel", "state", "count", "honesty", "claims_read", "why",
             "refused"})

        # Extra fields are forbidden on every crossed API boundary.
        with self.assertRaises(ValidationError):
            DispatchAttempt(
                slot="primary", try_no=1, state="accepted",
                seat_ref=ONCALL_1, created_at=NOW, observed_at=NOW,
                endpoint=PAGER_1)
        with self.assertRaises(ValidationError):
            DispatchFollowUp(
                task_id="t1", notice_id="n1", card_id="c1", holding_id="h1",
                held_by=ONCALL_1, held_since=NOW, ack_due=NOW,
                member_ref="jb-f-highneed")
        with self.assertRaises(ValidationError):
            AckIn(acked_by=ONCALL_1)
        self.assertEqual(AckIn().model_dump(), {})

    def test_every_fictional_phone_in_this_witness_is_dialable(self):
        for phone in ALL_FICTIONAL_PHONES:
            with self.subTest(phone=phone):
                self.assertTrue(is_dialable_fictional_number(phone), phone)


class JourneyBExpiryReachHolderWitness(unittest.TestCase):
    """Live-PG composite Journey B witness: mid-dispatch expiry, attempt-vs-
    reach honesty across mixed recipient fates, `held_by` holder naming and
    transfer on both console routes, and high-need page delivery vs human
    acknowledgement."""

    @classmethod
    def setUpClass(cls):
        env = mock.patch.dict(os.environ)
        env.start()
        cls.addClassCleanup(env.stop)
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = T
        os.environ["SPINE_SESSION_SECRET"] = "journey-b-expiry-reach-secret"
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True,
                                   application_name="jb-owner")
        cls.addClassCleanup(cls.conn.close)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T,))
            cur.execute(
                "SELECT release_id, ontology_release FROM graph.releases "
                "WHERE tenant_id = %s "
                "ORDER BY ratified_at DESC, release_id DESC LIMIT 1", (T,))
            cls.release, cls.ontology = cur.fetchone()
            cur.execute(
                "UPDATE spine.tenants SET timezone = %s WHERE tenant_id = %s",
                (CAMPUS_TZ, T))
            cur.execute(f"DROP ROLE IF EXISTS {APP_LOGIN}")
            cur.execute(f"CREATE ROLE {APP_LOGIN} LOGIN PASSWORD "
                        f"'{APP_PASSWORD}' NOSUPERUSER NOBYPASSRLS")
            cur.execute(f"GRANT spine_app TO {APP_LOGIN}")
        cls.addClassCleanup(cls._drop_login)
        for handle, name in (
                (ONCALL_1, "Journey B On-Call A"),
                (BACKUP_1, "Journey B Backup A"),
                (ONCALL_2, "Journey B On-Call B"),
                (BACKUP_2, "Journey B Backup B"),
                (ASSIGNEE_A, "Journey B Assignee A"),
                (ASSIGNEE_B, "Journey B Assignee B")):
            cls._seat(handle, name)
        from fastapi.testclient import TestClient

        from packages.spine.api.app import app
        cls.app, cls.TestClient = app, TestClient
        cls.clients = {}

    @classmethod
    def _drop_login(cls):
        with psycopg.connect(db_util.DSN, autocommit=True) as c:
            c.execute("SELECT pg_terminate_backend(pid) FROM "
                      "pg_stat_activity WHERE usename = %s", (APP_LOGIN,))
            c.execute(f"DROP ROLE IF EXISTS {APP_LOGIN}")

    @classmethod
    def _seat(cls, handle, display_name):
        with cls.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, "
                "display_name, password_hash) VALUES (%s, %s, %s, "
                "crypt(%s, gen_salt('bf')))",
                (T, handle, display_name, PASSWORD))

    def _app(self, name):
        """An unprivileged runtime connection as `spine_app` (0116)."""
        dsn = db_util.DSN.replace("postgres:test@",
                                  f"{APP_LOGIN}:{APP_PASSWORD}@")
        conn = psycopg.connect(dsn, autocommit=True, application_name=name)
        self.addCleanup(conn.close)
        with conn.cursor() as cur:
            cur.execute("SET ROLE spine_app")
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T,))
            cur.execute("SELECT current_user, "
                        "(SELECT rolsuper OR rolbypassrls FROM pg_roles "
                        " WHERE rolname = current_user)")
            who, privileged = cur.fetchone()
        self.assertEqual((who, privileged), ("spine_app", False))
        return conn

    def _q(self, sql, args=()):
        with self.conn.cursor() as cur:
            cur.execute(sql, args)
            return cur.fetchall() if cur.description else None

    def _db_now(self):
        return self._q("SELECT now()")[0][0]

    def _client(self, handle):
        if handle not in self.clients:
            browser = self.TestClient(self.app)
            type(self).addClassCleanup(browser.close)
            r = browser.post("/api/console/session/login",
                             json={"handle": handle, "password": PASSWORD})
            self.assertEqual(r.status_code, 200, r.text)
            self.clients[handle] = browser
        return self.clients[handle]

    def _get(self, path, handle=APPROVER):
        r = self._client(handle).get(path)
        self.assertEqual(r.status_code, 200, r.text)
        return r.json()

    def _roster(self, primary, primary_ep, backup=None, backup_ep=None,
                by=APPROVER):
        body = {"primary_ref": primary, "primary_endpoint": primary_ep}
        if backup is not None:
            body.update(backup_ref=backup, backup_endpoint=backup_ep)
        r = self._client(by).put("/api/console/oncall/roster", json=body)
        self.assertEqual(r.status_code, 200, r.text)
        return r.json()

    def _leave(self, handle):
        self._q("UPDATE spine.operators SET active = false "
                "WHERE tenant_id = %s AND handle = %s", (T, handle))

    _n = 0

    def _hall(self):
        type(self)._n += 1
        node = f"space-jb-witness-{self._n:03d}"
        self._q(
            "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
            "ontology_release, node_id, node_type, label, epistemic_class, "
            "provenance) VALUES (%s,%s,%s,%s,'space',%s,'asserted_fact',"
            "'{\"source_document\":\"plan.pdf\"}')",
            (T, self.release, self.ontology, node,
             f"Journey B Hall {self._n}"))
        return node, f"jb{self._n:02d}"

    def _member(self, node, ref, *, sms=None, email=None, declared=False):
        if declared:
            self._q(
                "INSERT INTO spine.declared_dependencies (tenant_id, "
                "member_ref, target_ref, target_kind, relation, placed_at) "
                "VALUES (%s,%s,%s,'space','depends on it',%s)",
                (T, ref, node, NOW - timedelta(days=5)))
        else:
            self._q(
                "INSERT INTO spine.memberships (tenant_id, member_ref, "
                "entity_ref, relation, valid_from, source, as_of, "
                "mirrored_at) VALUES (%s,%s,%s,'residence',%s,'sis.housing',"
                "%s,%s)",
                (T, ref, node, NOW - timedelta(days=30),
                 NOW - timedelta(hours=1), NOW))
        for channel, endpoint in (("sms", sms), ("email", email)):
            if endpoint:
                self._q(
                    "INSERT INTO spine.member_contacts (tenant_id, "
                    "member_ref, channel, endpoint, source, as_of, "
                    "mirrored_at, opted_out) VALUES (%s,%s,%s,%s,"
                    "'sis.contacts',%s,%s,false)",
                    (T, ref, channel, endpoint,
                     NOW - timedelta(hours=1), NOW))

    def _card(self):
        return self._q(
            "INSERT INTO spine.cards (tenant_id, base, resolve, protect) "
            "VALUES (%s,'triaged','none','none') RETURNING card_id::text",
            (T,))[0][0]

    def _approved_notice(self, node, card, *, owner=DUTY, urgency="urgent"):
        d = assess_and_draft(
            self.conn, tenant_id=T, card_id=card, entities=[node],
            owner_ref=owner, now=NOW, urgency=urgency)
        notice = str(d["notice_id"])
        digest = next(
            n["rendering_hash"]
            for n in self._client(APPROVER).get(
                f"/api/console/cards/{card}/notices").json()["notices"]
            if n["notice_id"] == notice
        )
        r = self._client(APPROVER).post(
            f"/api/console/notices/{notice}/approve",
            json={"reason": "the outage affects Journey B Hall",
                  "rendering_hash": digest})
        self.assertEqual(r.status_code, 200, r.text)
        return notice

    def _carrier_delivered(self, notice, ref):
        """Carrier DLR `delivered` for `ref`'s SMS leg on `notice` (SMS-1:
        only the carrier report earns `gateway_accepted`)."""
        [(receipt,)] = self._q(
            "SELECT receipt_ref FROM spine.delivery_projections "
            "WHERE tenant_id = %s AND notice_id = %s AND recipient_ref = %s "
            "AND channel = 'sms'", (T, notice, ref))
        record_dlr(self.conn, tenant_id=T, provider_ref=receipt,
                   status="delivered", channel="sms")

    def _expire_mid_flight(self, notice, ender_conn, *, delivered=()):
        """Injected mid-dispatch clock: pre-expiry carrier DLRs land for
        `delivered`, then `expiry = clock_timestamp()` and a second worker's
        lifecycle organ ends the dispatch while this send is in flight."""
        def during():
            for ref in delivered:
                self._carrier_delivered(notice, ref)
            self._q(
                "UPDATE spine.notices SET expiry = clock_timestamp() "
                "WHERE tenant_id = %s AND notice_id = %s", (T, notice))
            ended = worker._expire(ender_conn, tenant_id=T)
            self.assertEqual(ended.get("dispatch_expired"), 1, ended)
        return during

    def _beat(self, conn, carrier, mail):
        out = worker.beat(
            conn, tenant_id=T, adapter=carrier, email_adapter=mail,
            window_at=_daytime, now=NOW, send_clock=self._db_now())
        for organ in ("lifecycle", "last_inch", "page", "page_delivery"):
            self.assertNotIn(organ, out["errors"], out["errors"])
        return out

    def _escalations_for(self, notice, handle=APPROVER):
        rows = [
            e for e in self._get("/api/console/escalations", handle)[
                "escalations"]
            if e["notice_id"] == notice
        ]
        return rows, {e["member_ref"]: e for e in rows}

    def _dispatch_for(self, notice, handle=APPROVER):
        r = self._client(handle).get("/api/console/dispatch")
        self.assertEqual(r.status_code, 200, r.text)
        body = r.json()
        follow_ups = [f for f in body["follow_ups"] if f["notice_id"] == notice]
        ids = [f["task_id"] for f in follow_ups]
        self.assertEqual(len(ids), len(set(ids)),
                         "dispatch lane listed a follow-up more than once")
        pages = {p["page_id"]: p for p in body["pages"]}
        return {f["task_id"]: f for f in follow_ups}, ids, pages, r.text

    def _holdings(self, task_id):
        cols = ("holding_id", "holder_ref", "basis", "assigned_at",
                "ack_deadline", "ended_at", "ended_reason", "from_holding")
        return [
            dict(zip(cols, row)) for row in self._q(
                "SELECT holding_id::text, holder_ref, basis, assigned_at, "
                "ack_deadline, ended_at, ended_reason, from_holding::text "
                "FROM spine.last_inch_holders "
                "WHERE tenant_id = %s AND task_id = %s "
                "ORDER BY assigned_at, ended_at NULLS LAST", (T, task_id))
        ]

    def _notice_rungs(self, card, notice):
        [shown] = [
            n for n in self._get(f"/api/console/cards/{card}/notices")[
                "notices"]
            if n["notice_id"] == notice
        ]
        rungs = {
            (d["channel"], d["state"], d["why"]): (
                d["count"], d["honesty"], d["claims_read"])
            for d in shown["deliveries"]
        }
        return shown, rungs

    # ── Journey B composite witness ────────────────────────────────────────
    def test_journey_b_mid_dispatch_expiry_attempt_vs_reach_holder_naming_and_high_need_page(
            self):
        """One fictional campus, one duty-seat-owned notice expiring mid-
        dispatch across six mixed recipient fates:
          (a) pre-expiry carrier DLR (`gateway_accepted`) -> confirmed reach,
              ZERO follow-up task;
          (b) provider accept only (`dispatched`) -> attempted send, NOT reach;
          (c) provider refusal (`failed`) -> did not go;
          (d) transport drop (`outcome_ambiguous`) -> attempted/unknown;
          (e) in-flight at expiry + late provider accept + late carrier DLR
              after expiry -> preserves `dispatch_expired` and stays owed;
          (f) declared high-need resident with no phone + queued email
              withdrawn at expiry -> high-need follow-up paged immediately.

        Verifies attempt-vs-reach honesty on `/notices` and `/n/{token}`,
        consistent `held_by` naming and departure handoff (`ONCALL_1` ->
        `BACKUP_1`) across BOTH `/escalations` and `/dispatch`, and page
        delivery attempts (`unknown` try 1 -> `accepted` try 2) vs human
        acknowledgement (`acked_at IS NULL` until `ONCALL_1` acknowledges)."""
        self._roster(ONCALL_1, PAGER_1, BACKUP_1, BACKUP_PAGER_1)
        app = self._app("jb-worker-main")
        node, tag = self._hall()

        reached = f"{tag}-a-reached"
        dispatched = f"{tag}-b-dispatched"
        refused = f"{tag}-c-refused"
        ambiguous = f"{tag}-d-ambiguous"
        flying = f"{tag}-e-flying"
        high_need = f"{tag}-f-highneed"

        self._member(node, reached, sms=PHONE_REACHED)
        self._member(node, dispatched, sms=PHONE_DISPATCHED)
        self._member(node, refused, sms=PHONE_REFUSED)
        self._member(node, ambiguous, sms=PHONE_AMBIGUOUS)
        self._member(node, flying, sms=PHONE_FLYING)
        self._member(node, high_need, email=f"{high_need}@example.edu",
                     declared=True)

        card = self._card()
        notice = self._approved_notice(node, card, owner=DUTY, urgency="urgent")

        # Beat 1: notice expires mid-flight during `flying`; high-need task
        # opens and is paged immediately, with page delivery try 1 ambiguous.
        carrier_1 = _Carrier({
            PHONE_REFUSED: "refuse",
            PHONE_AMBIGUOUS: "ambiguous",
            PHONE_FLYING: self._expire_mid_flight(
                notice, self._app("jb-ender-main"), delivered=[reached]),
            PAGER_1: "ambiguous",
        })
        out1 = self._beat(app, carrier_1, _Mail())
        self.assertEqual(out1["page"].get("high_need_pages"), 1, out1["page"])

        # Confirm the notice ended `dispatch_expired` and sealed ONLY `reached`
        # as proven at expiry (never `dispatched`, `ambiguous`, or `flying`).
        [(reached_delivery_id,)] = self._q(
            "SELECT delivery_id::text FROM spine.delivery_projections "
            "WHERE tenant_id = %s AND notice_id = %s AND recipient_ref = %s "
            "AND channel = 'sms'", (T, notice, reached))
        [(seal,)] = self._q(
            "SELECT payload FROM spine.event_staging WHERE tenant_id = %s "
            "AND card_id = %s AND literal = 'notice.expired' "
            "AND payload->>'notice_id' = %s", (T, card, notice))
        self.assertEqual(seal["to_state"], "dispatch_expired")
        self.assertEqual(seal["reached_at_end"], [reached_delivery_id])
        self.assertEqual(seal["held_rows_withdrawn"], 1)

        # Before late DLR: `/notices` honestly separates `gateway_accepted` (1)
        # from `dispatched` (2: dispatched-only + late-accepted flying),
        # `failed` (1), `outcome_ambiguous` (1), and withheld rows.
        shown_pre, rungs_pre = self._notice_rungs(card, notice)
        self.assertEqual(
            (shown_pre["state"], shown_pre["owner_ref"],
             shown_pre["recipient_count"]),
            ("dispatch_expired", DUTY, 6))
        self.assertEqual(
            rungs_pre[("sms", "gateway_accepted", None)],
            (1, "presumed", False))
        self.assertEqual(
            rungs_pre[("sms", "dispatched", None)],
            (2, "presumed", False))
        self.assertEqual(
            rungs_pre[("sms", "failed", None)],
            (1, "did_not_go", False))
        self.assertEqual(
            rungs_pre[("sms", "outcome_ambiguous", None)],
            (1, "presumed", False))
        self.assertEqual(
            rungs_pre[("sms", "endpoint_suppressed", "no_endpoint")],
            (1, "did_not_go", False))
        self.assertEqual(
            rungs_pre[("email", "endpoint_suppressed",
                       "notice_dispatch_expired")],
            (1, "did_not_go", False))
        self.assertFalse(
            any(claims_read for _, _, claims_read in rungs_pre.values()),
            "an SMS or email delivery rung claimed a read")

        # Before Beat 2: page delivery try 1 is recorded `unknown`, unacked.
        _, _, pages_pre, _ = self._dispatch_for(notice)
        hn_pages_pre = [
            p for p in pages_pre.values()
            if p["subject_kind"] == "restore_reach_high_need"
            and p["card_id"] == card
        ]
        self.assertEqual(len(hn_pages_pre), 1, hn_pages_pre)
        page_id = hn_pages_pre[0]["page_id"]
        self.assertEqual(
            [(a["slot"], a["try_no"], a["state"], a["seat_ref"])
             for a in hn_pages_pre[0]["attempts"]],
            [("primary", 1, "unknown", ONCALL_1)])

        # Late carrier DLR lands AFTER expiry for `flying`, then Beat 2 runs
        # (re-sweeping last inch + retrying page delivery try 2 -> accepted).
        self._carrier_delivered(notice, flying)
        self._beat(app, _Carrier({}), _Mail())

        # ── 1. Attempted send vs confirmed reach (after late DLR) ─────────
        shown, rungs = self._notice_rungs(card, notice)
        self.assertEqual(shown["state"], "dispatch_expired")
        self.assertEqual(
            rungs[("sms", "gateway_accepted", None)], (2, "presumed", False))
        self.assertEqual(
            rungs[("sms", "dispatched", None)], (1, "presumed", False))
        self.assertEqual(
            rungs[("sms", "failed", None)], (1, "did_not_go", False))
        self.assertEqual(
            rungs[("sms", "outcome_ambiguous", None)], (1, "presumed", False))
        self.assertFalse(
            any(honesty == "confirmed" or claims_read
                for _, honesty, claims_read in rungs.values()))
        self.assertEqual(
            restore_reach.reached_only_after_end(
                app, tenant_id=T, notice_id=notice),
            {flying},
            "late carrier DLR was not distinguished from pre-expiry reach")

        # Recipient landing pages honestly show expiry to an unauthenticated
        # member (no operator session, no false live state).
        member_browser = self.TestClient(self.app)
        self.addCleanup(member_browser.close)
        for member_ref, channel in ((dispatched, "sms"), (high_need, "email")):
            [(token,)] = self._q(
                "SELECT page_token::text FROM spine.delivery_projections "
                "WHERE tenant_id = %s AND notice_id = %s "
                "AND recipient_ref = %s AND channel = %s",
                (T, notice, member_ref, channel))
            page_resp = member_browser.get(f"/n/{token}")
            self.assertEqual(page_resp.status_code, 200, page_resp.text)
            self.assertIn("This notice has expired.", page_resp.text)

        # ── 2. Who owes follow-up (`held_by`) on BOTH routes ──────────────
        expected_unreached = {
            dispatched, refused, ambiguous, flying, high_need,
        }
        esc_rows, owed = self._escalations_for(notice)
        self.assertEqual(set(owed), expected_unreached,
                         "unreached set disagrees with pre-expiry reach")
        self.assertNotIn(reached, owed,
                         "pre-expiry carrier-confirmed recipient got a task")
        # High-need sorts first on `/api/console/escalations`.
        self.assertEqual(esc_rows[0]["member_ref"], high_need)
        self.assertTrue(esc_rows[0]["high_need"])
        for member_ref, e in owed.items():
            with self.subTest(member=member_ref):
                self.assertEqual(e["reason"], REASON)
                self.assertEqual(e["notice_state"], "dispatch_expired")
                self.assertEqual(e["notice_owner_ref"], DUTY)
                self.assertEqual(e["high_need"], member_ref == high_need)
                self.assertEqual(e["held_by"], ONCALL_1)
                self.assertNotEqual(e["held_by"], DUTY)
                self.assertEqual(e["holder_basis"], "on_call_contact")
                self.assertIsNotNone(e["holding_id"])
                self.assertIsNotNone(e["held_since"])
                self.assertIsNotNone(e["ack_due"])

        lane_by_task, lane_order, pages, dispatch_text = self._dispatch_for(
            notice, handle=ONCALL_1)
        self.assertEqual(
            set(lane_by_task), {e["task_id"] for e in owed.values()})
        # High-need sorts first on `/api/console/dispatch` too.
        high_need_task = owed[high_need]["task_id"]
        self.assertEqual(lane_order[0], high_need_task)
        for member_ref, e in owed.items():
            f = lane_by_task[e["task_id"]]
            self.assertEqual(set(f), FOLLOW_UP_KEYS)
            self.assertEqual(
                (f["notice_id"], f["card_id"], f["holding_id"], f["held_by"],
                 _at(f["held_since"]), _at(f["ack_due"])),
                (notice, card, e["holding_id"], ONCALL_1,
                 _at(e["held_since"]), _at(e["ack_due"])))
        # Dispatch read carries no resident refs or phone endpoints.
        for secret in (reached, dispatched, refused, ambiguous, flying,
                       high_need, PAGER_1, BACKUP_PAGER_1, PHONE_REACHED):
            self.assertNotIn(secret, dispatch_text)

        # ── 3. Page delivery attempt vs human acknowledgement ─────────────
        self.assertIn(page_id, pages,
                      "accepted SMS page delivery must NOT clear unacked page")
        paged = pages[page_id]
        self.assertEqual(
            (paged["subject_kind"], paged["subject_id"], paged["card_id"],
             paged["contact_ref"], paged["channel"]),
            ("restore_reach_high_need", high_need_task, card, ONCALL_1,
             "seam"))
        self.assertEqual(
            [(a["slot"], a["try_no"], a["state"], a["seat_ref"])
             for a in paged["attempts"]],
            [("primary", 1, "unknown", ONCALL_1),
             ("primary", 2, "accepted", ONCALL_1)])
        for attempt in paged["attempts"]:
            self.assertEqual(set(attempt), ATTEMPT_KEYS)
            self.assertIsNotNone(attempt["observed_at"])

        [(acked_at, acked_by)] = self._q(
            "SELECT acked_at, acked_by FROM spine.pages "
            "WHERE tenant_id = %s AND page_id = %s", (T, page_id))
        self.assertIsNone(acked_at,
                          "delivery acceptance was conflated with human ack")
        self.assertIsNone(acked_by)

        # Unaddressed seat cannot acknowledge another seat's page.
        r_wrong = self._client(APPROVER).post(
            f"/api/console/pages/{page_id}/acknowledge", json={})
        self.assertEqual(r_wrong.status_code, 403, r_wrong.text)

        # Addressed on-call seat acknowledges the page; page leaves the lane,
        # while the high-need resident's follow-up stays open on both routes.
        r_ack = self._client(ONCALL_1).post(
            f"/api/console/pages/{page_id}/acknowledge", json={})
        self.assertEqual(r_ack.status_code, 200, r_ack.text)
        self.assertEqual(
            r_ack.json(), {"page_id": page_id, "acknowledged_by": ONCALL_1})
        [(acked_at_after, acked_by_after)] = self._q(
            "SELECT acked_at, acked_by FROM spine.pages "
            "WHERE tenant_id = %s AND page_id = %s", (T, page_id))
        self.assertIsNotNone(acked_at_after)
        self.assertEqual(acked_by_after, ONCALL_1)
        lane_after_ack, _, pages_after_ack, _ = self._dispatch_for(
            notice, handle=ONCALL_1)
        self.assertNotIn(page_id, pages_after_ack)
        self.assertIn(high_need_task, lane_after_ack,
                      "page ack must not close the unreached resident task")
        self.assertIn(high_need, self._escalations_for(notice)[1])

        # ── 4. Holder transfer (`ONCALL_1` leaves -> `BACKUP_1`) on BOTH ──
        prior_due = {m: _at(e["ack_due"]) for m, e in owed.items()}
        prior_holding = {m: e["holding_id"] for m, e in owed.items()}
        self._leave(ONCALL_1)

        # Immediately on departure, neither route names the departed seat.
        _, departed_owed = self._escalations_for(notice)
        departed_lane, _, _, _ = self._dispatch_for(notice)
        for e in departed_owed.values():
            self.assertEqual((e["held_by"], e["holder_basis"]), (None, None))
            self.assertIsNone(departed_lane[e["task_id"]]["held_by"])

        # Next beat transfers all 5 open tasks to `BACKUP_1` without extending
        # any deadline, consistently across `/escalations` and `/dispatch`.
        self._beat(app, _Carrier({}), _Mail())
        _, transferred_owed = self._escalations_for(notice, handle=BACKUP_1)
        transferred_lane, _, _, _ = self._dispatch_for(notice, handle=BACKUP_1)
        self.assertEqual(set(transferred_owed), expected_unreached)
        for member_ref, e in transferred_owed.items():
            with self.subTest(transferred=member_ref):
                self.assertEqual(
                    (e["held_by"], e["holder_basis"]),
                    (BACKUP_1, "on_call_backup"))
                self.assertNotEqual(
                    e["holding_id"], prior_holding[member_ref])
                self.assertLessEqual(
                    _at(e["ack_due"]), prior_due[member_ref])
                f = transferred_lane[e["task_id"]]
                self.assertEqual(
                    (f["holding_id"], f["held_by"],
                     _at(f["held_since"]), _at(f["ack_due"])),
                    (e["holding_id"], BACKUP_1,
                     _at(e["held_since"]), _at(e["ack_due"])))
                old_h, new_h = self._holdings(e["task_id"])
                self.assertEqual(
                    (old_h["holder_ref"], old_h["ended_reason"]),
                    (ONCALL_1, "holder_left"))
                self.assertEqual(new_h["from_holding"], old_h["holding_id"])

        # ── 5. New holder closes the late-DLR resident's last inch ────────
        flying_task = transferred_owed[flying]["task_id"]
        r_res = self._client(BACKUP_1).post(
            f"/api/console/escalations/{flying_task}/resolve",
            json={"reason": "called the resident and confirmed they read the "
                            "evacuation notice"})
        self.assertEqual(r_res.status_code, 200, r_res.text)
        _, remaining_owed = self._escalations_for(notice, handle=BACKUP_1)
        remaining_lane, _, _, _ = self._dispatch_for(notice, handle=BACKUP_1)
        self.assertNotIn(flying, remaining_owed)
        self.assertNotIn(flying_task, remaining_lane)
        self.assertEqual(set(remaining_owed), expected_unreached - {flying})
        walked = [
            t for t in self._get(
                f"/api/console/cards/{card}/late-disposition")["last_inch"]
            if t["task_id"] == flying_task
        ]
        self.assertEqual(
            [(t["resolved_by"], t["evidence"]) for t in walked],
            [(BACKUP_1, "human_claim")])

    def test_journey_b_card_assignment_reassignment_transfers_holder_on_both_routes(
            self):
        """A card assigned to a duty holder outranks the on-call roster
        (`holder_basis="card_assignee"`); when the card is reassigned to a
        replacement seat and the first assignee goes off-shift, the next beat
        updates `held_by` to the new assignee consistently on BOTH
        `GET /api/console/escalations` and `GET /api/console/dispatch`."""
        self._roster(ONCALL_2, PAGER_2, BACKUP_2, BACKUP_PAGER_2)
        app = self._app("jb-worker-assign")
        node, tag = self._hall()

        reached = f"{tag}-a-reached"
        unreached = f"{tag}-b-dispatched"
        self._member(node, reached, sms=PHONE_ASSIGN_REACHED)
        self._member(node, unreached, sms=PHONE_ASSIGN_UNREACHED)

        card = self._card()
        r_assign = self._client(DISPATCHER).post(
            f"/api/console/cards/{card}/assign",
            json={"assignee_ref": ASSIGNEE_A, "ack_minutes": 30})
        self.assertEqual(r_assign.status_code, 200, r_assign.text)
        assignment_id = r_assign.json()["assignment_id"]

        notice = self._approved_notice(node, card, owner=DUTY, urgency="urgent")
        carrier = _Carrier({
            PHONE_ASSIGN_UNREACHED: self._expire_mid_flight(
                notice, self._app("jb-ender-assign"), delivered=[reached]),
        })
        self._beat(app, carrier, _Mail())

        _, owed = self._escalations_for(notice, handle=ASSIGNEE_A)
        self.assertEqual(set(owed), {unreached})
        self.assertNotIn(reached, owed)
        e = owed[unreached]
        self.assertEqual(
            (e["reason"], e["notice_state"], e["notice_owner_ref"],
             e["held_by"], e["holder_basis"]),
            (REASON, "dispatch_expired", DUTY, ASSIGNEE_A, "card_assignee"))
        lane, _, _, _ = self._dispatch_for(notice, handle=ASSIGNEE_A)
        self.assertEqual(lane[e["task_id"]]["held_by"], ASSIGNEE_A)
        self.assertEqual(lane[e["task_id"]]["holding_id"], e["holding_id"])
        old_due = _at(e["ack_due"])
        old_holding = e["holding_id"]

        # Dispatcher reassigns the card to ASSIGNEE_B and ASSIGNEE_A leaves.
        r_reassign = self._client(DISPATCHER).post(
            f"/api/console/assignments/{assignment_id}/reassign",
            json={"assignee_ref": ASSIGNEE_B, "ack_minutes": 30,
                  "reason": "first assignee went off shift"})
        self.assertEqual(r_reassign.status_code, 200, r_reassign.text)
        self._leave(ASSIGNEE_A)

        self._beat(app, _Carrier({}), _Mail())
        _, after_owed = self._escalations_for(notice, handle=ASSIGNEE_B)
        after_lane, _, _, _ = self._dispatch_for(notice, handle=ASSIGNEE_B)
        e2 = after_owed[unreached]
        self.assertEqual(
            (e2["held_by"], e2["holder_basis"]),
            (ASSIGNEE_B, "card_assignee"))
        self.assertNotEqual(e2["holding_id"], old_holding)
        self.assertLessEqual(_at(e2["ack_due"]), old_due)
        self.assertEqual(
            (after_lane[e2["task_id"]]["held_by"],
             after_lane[e2["task_id"]]["holding_id"]),
            (ASSIGNEE_B, e2["holding_id"]))
        old_h, new_h = self._holdings(e2["task_id"])
        self.assertEqual(
            (old_h["holder_ref"], old_h["ended_reason"]),
            (ASSIGNEE_A, "holder_left"))
        self.assertEqual(new_h["from_holding"], old_h["holding_id"])


if __name__ == "__main__":
    unittest.main()
