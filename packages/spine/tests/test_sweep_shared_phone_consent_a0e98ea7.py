"""Bounded live PG18 characterization sweep: shared-phone SMS consent & routine notice eligibility.

Target commit: a0e98ea7 (tree d480c5a1).
Execution posture:
  * Real PostgreSQL 18 via `db_util.start_db()` (real triggers 0069/0070/0072/0081/0167).
  * Runtime DB role `spine_app` (`NOSUPERUSER NOBYPASSRLS`) under `FORCE ROW LEVEL SECURITY`.
  * Real `POST /webhooks/sms/inbound` with `webhook_auth` (`X-Libration-Signature`),
    real `_sms_consent_on_conn` / `consent_commands.stop_all`, real
    `intake_meta.carrier_message_receipts`, real `notify/send.py` (`_consent_why`,
    `run_send`, `release_deferred`, `_drive_queued`), real `ride_back.askable`,
    real `GET /r/{token}`, real `GET /n/{token}`, real `member_sign_in.request` / `_check`,
    real operator console reads (`GET /api/console/cards/{card_id}/notices`,
    `GET /api/console/cards/{card_id}/ledger`), real `notify/confession.py`, and
    real `notify/restore_reach.py`.
  * Local fake wire seams only (`_LocalFakeSmsReceiver` / `_LocalFakeEmailReceiver`,
    `wire = "fake"`). Zero external network calls, zero live contacts, zero mocks
    of DB, consent, send, or idempotency logic.
  * Fictional numbers strictly from +12015550171 through +12015550179 and
    fictional emails strictly `*@example.edu`. Zero personal names.
  * Scope boundary: exercises service-side storage, HTTP, and dispatch seams only;
    makes zero claims about live carrier behavior or provider opt-out handling.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
import hashlib
import hmac
import json
import os
import pathlib
import secrets
import sys
import unittest
import uuid

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from fastapi.testclient import TestClient  # noqa: E402
import psycopg  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402

from packages.spine import member_sign_in, ride_back  # noqa: E402
from packages.spine.api import app as api_app  # noqa: E402
from packages.spine.api import receipt_door, session as session_mod  # noqa: E402
from packages.spine.notify.compose import record_approval  # noqa: E402
from packages.spine.notify.confession import authorize_confession_send  # noqa: E402
from packages.spine.notify.correction import issue_correction  # noqa: E402
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.restore_reach import open_restore_reach_tasks  # noqa: E402
from packages.spine.notify.send import release_deferred, run_send  # noqa: E402
from packages.spine.route.apply import route_card  # noqa: E402
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests._approver_seed import seed_approver  # noqa: E402

T1 = db_util.TENANT
REAL_TENANT = "00000000-0000-4000-8000-000000005848"

ALLOWED_PHONES = frozenset({
    "+12015550171",
    "+12015550172",
    "+12015550173",
    "+12015550174",
    "+12015550175",
    "+12015550176",
    "+12015550177",
    "+12015550178",
    "+12015550179",
})

PHONE_G1 = "+12015550171"
PHONE_G2 = "+12015550172"
PHONE_G3 = "+12015550173"
PHONE_G4 = "+12015550174"
PHONE_G5 = "+12015550175"
PHONE_G6 = "+12015550176"
PHONE_G7 = "+12015550177"
PHONE_G8 = "+12015550178"
PHONE_G9 = "+12015550179"

SMS_WEBHOOK_SECRET = "fictional-sms-webhook-secret-a0e98ea7"
SESSION_SECRET = "fictional-session-secret-a0e98ea7"

RELEASE = "shared-phone-sweep-graph/v1"
MIRROR_BASE = datetime(2026, 8, 6, 12, 0, tzinfo=timezone.utc)
ASSESS_NOW = datetime(2026, 8, 6, 14, 0, tzinfo=timezone.utc)
# Quiet window is 03:00-03:01 UTC; SEND_CLOCK (14:00 UTC) fires immediately,
# QUIET_CLOCK (03:00:30 UTC) defers routine notices until 03:01 UTC.
SEND_CLOCK = datetime(2026, 8, 6, 14, 0, tzinfo=timezone.utc)
QUIET_CLOCK = datetime(2026, 8, 6, 3, 0, 30, tzinfo=timezone.utc)
RELEASE_CLOCK = datetime(2026, 8, 6, 3, 2, 0, tzinfo=timezone.utc)
QUIET_POLICY = {"start": "03:00", "end": "03:01"}

APPROVER_HANDLE = "ops-approver"
OWNER_HANDLE = "ops-lead"
AUTHORIZER_HANDLE = "ops-authorizer"

_ENV_KEYS = (
    "SPINE_DATABASE_URL",
    "SPINE_TENANT_ID",
    "SPINE_SESSION_SECRET",
    "SPINE_WEBHOOK_REQUIRE_SIGNATURE",
    "SPINE_SMS_WEBHOOK_SECRET",
    "SPINE_SMS_WEBHOOK_URL",
)

EXPECTED_STOP_REPLY = (
    "If this is an emergency, call 911 or campus safety now. "
    "If this number is registered for campus notices, it is now opted out of "
    "routine texts; reply START to opt back in. Emergency alerts may still be sent."
)
EXPECTED_START_REPLY = (
    "If this is an emergency, call 911 or campus safety now. "
    "If this number is registered for campus notices, it is now opted in; "
    "reply STOP to opt out of routine texts."
)
EXPECTED_STOP_ALL_REPLY = (
    "If this is an emergency, call 911 or campus safety now. "
    "If this number is registered for campus notices, routine notices to you "
    "are now stopped by text and by email. Emergency alerts may still be sent. "
    "Reply START to turn routine texts back on. DRAFT \u2014 not seated"
)


class _LocalFakeSmsReceiver:
    """In-process fake SMS seam capturing every handoff without network I/O."""

    wire = "fake"

    def __init__(self) -> None:
        self.sent: list[dict[str, str]] = []

    def send(self, *, endpoint: str, body: str, client_ref: str) -> str:
        assert endpoint in ALLOWED_PHONES, f"unexpected phone outside fictional pool: {endpoint}"
        self.sent.append({
            "endpoint": endpoint,
            "body": body,
            "client_ref": client_ref,
        })
        return f"FAKE-SMS-{client_ref[:8]}-{len(self.sent)}"

    @property
    def endpoints(self) -> list[str]:
        return [item["endpoint"] for item in self.sent]


class _LocalFakeEmailReceiver:
    """In-process fake email seam capturing every handoff without network I/O."""

    wire = "fake"

    def __init__(self) -> None:
        self.sent: list[dict[str, str]] = []

    def send(self, *, endpoint: str, subject: str, body: str, client_ref: str) -> str:
        assert endpoint.endswith("@example.edu"), f"unexpected email domain: {endpoint}"
        self.sent.append({
            "endpoint": endpoint,
            "subject": subject,
            "body": body,
            "client_ref": client_ref,
        })
        return f"FAKE-EMAIL-{client_ref[:8]}-{len(self.sent)}"

    @property
    def endpoints(self) -> list[str]:
        return [item["endpoint"] for item in self.sent]


def _sign_sms_body(raw_body: bytes, secret: str = SMS_WEBHOOK_SECRET) -> str:
    digest = hmac.new(secret.encode("utf-8"), raw_body, hashlib.sha256).hexdigest()
    return f"sha256={digest}"


class _SharedPhonePgBase(unittest.TestCase):
    """Shared live PG18 harness running all runtime paths under `spine_app` + `FORCE RLS`."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()

        prior_env = {k: os.environ.get(k) for k in _ENV_KEYS}

        def _restore_env() -> None:
            for key, value in prior_env.items():
                if value is None:
                    os.environ.pop(key, None)
                else:
                    os.environ[key] = value

        cls.addClassCleanup(_restore_env)

        cls.su_conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.su_conn.close)

        cls.app_dsn = make_conninfo(db_util.DSN, options="-c role=spine_app")
        cls.app_conn = psycopg.connect(cls.app_dsn, autocommit=True)
        cls.addClassCleanup(cls.app_conn.close)

        os.environ["SPINE_DATABASE_URL"] = cls.app_dsn
        os.environ["SPINE_TENANT_ID"] = T1
        os.environ["SPINE_SESSION_SECRET"] = SESSION_SECRET
        os.environ["SPINE_WEBHOOK_REQUIRE_SIGNATURE"] = "1"
        os.environ["SPINE_SMS_WEBHOOK_SECRET"] = SMS_WEBHOOK_SECRET
        os.environ.pop("SPINE_SMS_WEBHOOK_URL", None)

        cls.client = TestClient(api_app.app)
        cls.addClassCleanup(cls.client.close)

        # Verify restricted runtime role and FORCE RLS on all core tables.
        with cls.app_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "SELECT current_user, rolsuper, rolbypassrls "
                "FROM pg_roles WHERE rolname = current_user"
            )
            role_row = cur.fetchone()
            assert role_row == ("spine_app", False, False), role_row
            for tbl in (
                "spine.member_contacts",
                "spine.channel_suppressions",
                "spine.delivery_projections",
                "spine.notices",
                "spine.member_sign_ins",
                "intake_meta.carrier_message_receipts",
            ):
                cur.execute(
                    "SELECT relrowsecurity, relforcerowsecurity "
                    "FROM pg_class WHERE oid = %s::regclass",
                    (tbl,),
                )
                assert cur.fetchone() == (True, True), f"FORCE RLS missing on {tbl}"

        # Verify real DB triggers from 0069/0070/0072/0081/0167 are ENABLE ALWAYS ('A').
        with cls.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            expected_triggers = {
                ("spine.member_contacts", "member_contacts_no_delete"),
                ("spine.member_contacts", "member_contacts_supersede_only"),
                ("spine.member_contacts", "member_contacts_born_present"),
                ("spine.delivery_projections", "delivery_moves_are_lawful"),
                ("spine.channel_suppressions", "channel_suppressions_no_delete"),
                ("spine.channel_suppressions", "channel_suppressions_supersede_only"),
                ("spine.channel_suppressions", "channel_suppressions_born_present"),
                ("intake_meta.carrier_message_receipts", "carrier_message_receipts_guard"),
                ("intake_meta.carrier_message_receipts", "carrier_message_receipts_no_truncate"),
            }
            for table_name, trig_name in expected_triggers:
                cur.execute(
                    "SELECT tgenabled FROM pg_trigger "
                    "WHERE tgrelid = %s::regclass AND tgname = %s AND NOT tgisinternal",
                    (table_name, trig_name),
                )
                row = cur.fetchone()
                assert row == ("A",), f"trigger {trig_name} on {table_name} not ENABLE ALWAYS: {row}"

            # Configure deterministic campus clock and quiet window outside SEND_CLOCK.
            cur.execute(
                "UPDATE spine.tenants SET timezone = 'UTC' WHERE tenant_id = %s",
                (T1,),
            )
            cur.execute(
                "UPDATE spine.send_policy SET value = %s WHERE policy_key = 'quiet_hours'",
                (json.dumps(QUIET_POLICY),),
            )
            cur.execute(
                "SELECT release_id FROM spine.ontology_types WHERE kind = 'edge' LIMIT 1"
            )
            cls.ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, ratified_at, note) "
                "VALUES (%s, 'graph', 'sweep-fixture', '2026-08-06', 'shared phone sweep') "
                "ON CONFLICT DO NOTHING",
                (RELEASE,),
            )
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, ontology_release, compiled_from) "
                "VALUES (%s, %s, %s, %s) ON CONFLICT DO NOTHING",
                (T1, RELEASE, cls.ontology, '{"source":"sweep fixture","ingestion_run":"a0e98ea7"}'),
            )
            seed_approver(cls.su_conn, T1, APPROVER_HANDLE, display_name="Approver Seat")
            seed_approver(cls.su_conn, T1, AUTHORIZER_HANDLE, display_name="Authorizer Seat")
            cur.execute(
                "SELECT operator_id::text FROM spine.operators "
                "WHERE tenant_id = %s AND handle = %s",
                (T1, APPROVER_HANDLE),
            )
            cls.approver_id = cur.fetchone()[0]
            cur.execute(
                "SELECT operator_id::text FROM spine.operators "
                "WHERE tenant_id = %s AND handle = %s",
                (T1, AUTHORIZER_HANDLE),
            )
            cls.authorizer_id = cur.fetchone()[0]

    def _app_conn_for(self, tenant_id: str = T1):
        conn = psycopg.connect(self.app_dsn, autocommit=True)
        self.addCleanup(conn.close)
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
        return conn

    def _ensure_space(self, tenant_id: str, node_id: str, label: str) -> None:
        with self.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, ontology_release, compiled_from) "
                "VALUES (%s, %s, %s, %s) ON CONFLICT DO NOTHING",
                (tenant_id, RELEASE, self.ontology, '{"source":"sweep fixture","ingestion_run":"a0e98ea7"}'),
            )
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, ontology_release, "
                "node_id, node_type, label, epistemic_class, provenance) "
                "VALUES (%s, %s, %s, %s, 'space', %s, 'asserted_fact', %s) "
                "ON CONFLICT DO NOTHING",
                (tenant_id, RELEASE, self.ontology, node_id, label, '{"source_document":"sweep.pdf"}'),
            )

    def _seed_membership(
        self,
        conn,
        tenant_id: str,
        member_ref: str,
        space: str,
        *,
        valid_from: datetime | None = None,
        valid_to: datetime | None = None,
    ) -> str:
        vf = valid_from or (MIRROR_BASE - timedelta(days=30))
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.memberships (tenant_id, member_ref, entity_ref, relation, "
                "valid_from, valid_to, source, as_of, mirrored_at) "
                "VALUES (%s, %s, %s, 'residence', %s, %s, 'sis.housing', %s, %s) "
                "RETURNING membership_id::text",
                (tenant_id, member_ref, space, vf, valid_to, MIRROR_BASE - timedelta(hours=1), MIRROR_BASE),
            )
            return cur.fetchone()[0]

    def _seed_contact(
        self,
        conn,
        tenant_id: str,
        member_ref: str,
        channel: str,
        endpoint: str,
        *,
        opted_out: bool = False,
        source: str = "sis.contacts",
        as_of: datetime | None = None,
        mirrored_at: datetime | None = None,
    ) -> str:
        if channel == "sms":
            self.assertIn(endpoint, ALLOWED_PHONES)
        else:
            self.assertTrue(endpoint.endswith("@example.edu"))
        ts_as_of = as_of or (MIRROR_BASE - timedelta(hours=1))
        ts_mirrored = mirrored_at or MIRROR_BASE
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.member_contacts (tenant_id, member_ref, channel, endpoint, "
                "opted_out, source, as_of, mirrored_at) "
                "VALUES (%s, %s, %s, %s, %s, %s, %s, %s) RETURNING contact_id::text",
                (tenant_id, member_ref, channel, endpoint, opted_out, source, ts_as_of, ts_mirrored),
            )
            return cur.fetchone()[0]

    def _roster_refresh_contact(
        self,
        conn,
        tenant_id: str,
        member_ref: str,
        channel: str,
        new_endpoint: str | None,
        *,
        opted_out: bool = False,
        source: str = "roster_sync",
    ) -> str | None:
        """Real append-only supersede-then-insert roster mirror update under `spine_app` + triggers."""
        if new_endpoint is not None:
            if channel == "sms":
                self.assertIn(new_endpoint, ALLOWED_PHONES)
            else:
                self.assertTrue(new_endpoint.endswith("@example.edu"))
        with conn.transaction(), conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.member_contacts SET superseded_at = now() "
                "WHERE tenant_id = %s AND member_ref = %s AND channel = %s "
                "AND superseded_at IS NULL",
                (tenant_id, member_ref, channel),
            )
            if new_endpoint is None:
                return None
            cur.execute(
                "INSERT INTO spine.member_contacts (tenant_id, member_ref, channel, endpoint, "
                "opted_out, source, as_of, mirrored_at) "
                "VALUES (%s, %s, %s, %s, %s, %s, now(), now()) RETURNING contact_id::text",
                (tenant_id, member_ref, channel, new_endpoint, opted_out, source),
            )
            return cur.fetchone()[0]

    def _post_sms(
        self,
        from_number: str,
        body: str,
        *,
        carrier_message_id: str | None = None,
        tenant_id: str = T1,
        signed: bool = True,
    ):
        self.assertIn(from_number, ALLOWED_PHONES)
        prior_tenant = os.environ.get("SPINE_TENANT_ID")
        os.environ["SPINE_TENANT_ID"] = tenant_id
        try:
            payload: dict[str, str] = {"from_number": from_number, "body": body}
            if carrier_message_id is not None:
                payload["carrier_message_id"] = carrier_message_id
            raw = json.dumps(payload, separators=(",", ":")).encode("utf-8")
            headers = {"Content-Type": "application/json"}
            if signed:
                headers["X-Libration-Signature"] = _sign_sms_body(raw)
            return self.client.post("/webhooks/sms/inbound", content=raw, headers=headers)
        finally:
            if prior_tenant is None:
                os.environ.pop("SPINE_TENANT_ID", None)
            else:
                os.environ["SPINE_TENANT_ID"] = prior_tenant

    def _live_contacts(self, conn, tenant_id: str, member_refs: list[str]) -> dict[tuple[str, str], tuple[str, bool, str]]:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT member_ref, channel, endpoint, opted_out, source "
                "FROM spine.member_contacts "
                "WHERE tenant_id = %s AND member_ref = ANY(%s) AND superseded_at IS NULL "
                "ORDER BY member_ref, channel",
                (tenant_id, member_refs),
            )
            return {(m, ch): (ep, bool(oo), src) for m, ch, ep, oo, src in cur.fetchall()}

    def _all_contacts_count(self, conn, tenant_id: str, member_refs: list[str]) -> int:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT count(*) FROM spine.member_contacts "
                "WHERE tenant_id = %s AND member_ref = ANY(%s)",
                (tenant_id, member_refs),
            )
            return int(cur.fetchone()[0])

    def _live_suppressions(self, conn, tenant_id: str, endpoints: list[str]) -> dict[tuple[str, str], tuple[bool, str]]:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT channel, endpoint, suppressed, source "
                "FROM spine.channel_suppressions "
                "WHERE tenant_id = %s AND endpoint = ANY(%s) AND superseded_at IS NULL "
                "ORDER BY channel, endpoint",
                (tenant_id, endpoints),
            )
            return {(ch, ep): (bool(sup), src) for ch, ep, sup, src in cur.fetchall()}

    def _all_suppressions_count(self, conn, tenant_id: str, endpoints: list[str]) -> int:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT count(*) FROM spine.channel_suppressions "
                "WHERE tenant_id = %s AND endpoint = ANY(%s)",
                (tenant_id, endpoints),
            )
            return int(cur.fetchone()[0])

    def _receipt_rows(self, conn, tenant_id: str, cid: str) -> list[tuple]:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT status_code, disposition, reply_text, emergency_redirect, policy_ref "
                "FROM intake_meta.carrier_message_receipts "
                "WHERE tenant_id = %s AND channel = 'member_sms' AND carrier_message_id = %s",
                (tenant_id, cid),
            )
            return cur.fetchall()

    def _draft_approve_and_send(
        self,
        conn,
        *,
        tenant_id: str,
        space: str,
        urgency: str = "routine",
        safety_adjacent: bool = False,
        include_email: bool = False,
        send_clock: datetime = SEND_CLOCK,
        claimant: str | None = None,
    ) -> dict:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base) VALUES (%s, 'triaged') "
                "RETURNING card_id::text",
                (tenant_id,),
            )
            card_id = cur.fetchone()[0]
        drafted = assess_and_draft(
            conn,
            tenant_id=tenant_id,
            card_id=card_id,
            entities=[space],
            owner_ref=OWNER_HANDLE,
            now=ASSESS_NOW,
            urgency=urgency,
            safety_adjacent=safety_adjacent,
        )
        notice_id = drafted["notice_id"]
        self.assertIsNotNone(notice_id)
        record_approval(
            conn,
            tenant_id=tenant_id,
            notice_id=notice_id,
            approver_ref=APPROVER_HANDLE,
            reason="fictional sweep approval for shared-phone test",
        )
        with conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.notices SET expiry = clock_timestamp() + interval '2 days' "
                "WHERE tenant_id = %s AND notice_id = %s",
                (tenant_id, notice_id),
            )
            cur.execute(
                "INSERT INTO spine.outbox (tenant_id, side_effect_type, payload_ref) "
                "VALUES (%s, 'notice.dispatch', %s) RETURNING outbox_id::text",
                (tenant_id, json.dumps({"notice_id": notice_id})),
            )
            outbox_id = cur.fetchone()[0]
        sms_wire = _LocalFakeSmsReceiver()
        email_wire = _LocalFakeEmailReceiver() if include_email else None
        result = run_send(
            conn,
            tenant_id=tenant_id,
            outbox_id=outbox_id,
            claimant=claimant or f"w-{uuid.uuid4().hex[:8]}",
            adapter=sms_wire,
            email_adapter=email_wire,
            send_clock=send_clock,
        )
        with conn.cursor() as cur:
            cur.execute(
                "SELECT recipient_ref, channel, state, detail, endpoint, page_token::text "
                "FROM spine.delivery_projections "
                "WHERE tenant_id = %s AND notice_id = %s "
                "ORDER BY recipient_ref, channel",
                (tenant_id, notice_id),
            )
            deliveries = {
                (m, ch): {
                    "state": st,
                    "detail": det,
                    "endpoint": ep,
                    "page_token": tok,
                }
                for m, ch, st, det, ep, tok in cur.fetchall()
            }
        return {
            "card_id": card_id,
            "notice_id": notice_id,
            "outbox_id": outbox_id,
            "result": result,
            "sms": sms_wire,
            "email": email_wire,
            "deliveries": deliveries,
        }


class TestGroup1aPriorContactsRefusalAndStart(_SharedPhonePgBase):
    """Group 1a: Prior refusal in `member_contacts(opted_out=true)` only + `START` on +12015550171."""

    def test_prior_contacts_refusal_is_overwritten_by_shared_phone_start(self) -> None:
        conn = self._app_conn_for(T1)
        space = "space-g1a"
        self._ensure_space(T1, space, "North Hall 1A")
        self._seed_membership(conn, T1, "member-a", space)
        self._seed_membership(conn, T1, "member-b", space)
        # Member A previously declined routine texts in member_contacts; B is opted in;
        # zero channel_suppressions rows exist.
        self._seed_contact(conn, T1, "member-a", "sms", PHONE_G1, opted_out=True, source="sis.contacts")
        self._seed_contact(conn, T1, "member-b", "sms", PHONE_G1, opted_out=False, source="sis.contacts")
        self.assertEqual(self._live_suppressions(conn, T1, [PHONE_G1]), {})

        # Pre-START routine notice: A withheld opted_out, B sent.
        pre = self._draft_approve_and_send(conn, tenant_id=T1, space=space, urgency="routine")
        self.assertEqual(pre["deliveries"][("member-a", "sms")]["state"], "endpoint_suppressed")
        self.assertEqual(pre["deliveries"][("member-a", "sms")]["detail"], "opted_out")
        self.assertEqual(pre["deliveries"][("member-b", "sms")]["state"], "dispatched")
        self.assertEqual(pre["sms"].endpoints, [PHONE_G1])
        self.assertEqual(pre["result"]["accepted"], 1)
        self.assertEqual(pre["result"]["suppressed"], 1)

        # START arrives on shared phone with distinct carrier_message_id.
        r = self._post_sms(PHONE_G1, "START", carrier_message_id="cid-g1a-start")
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(
            r.json(),
            {"reply": EXPECTED_START_REPLY, "disposition": "consent", "emergency_redirect": False},
        )

        # Measured DB state: A's refusal is superseded and replaced by opted_out=false ('member_sms_start');
        # B's already-opted-in row stays untouched ('sis.contacts'); channel_suppressions records suppressed=false.
        self.assertEqual(
            self._live_contacts(conn, T1, ["member-a", "member-b"]),
            {
                ("member-a", "sms"): (PHONE_G1, False, "member_sms_start"),
                ("member-b", "sms"): (PHONE_G1, False, "sis.contacts"),
            },
        )
        self.assertEqual(
            self._live_suppressions(conn, T1, [PHONE_G1]),
            {("sms", PHONE_G1): (False, "sms_start")},
        )

        # Post-START routine notice: BOTH A and B are now dispatched (A's prior refusal overwritten).
        post = self._draft_approve_and_send(conn, tenant_id=T1, space=space, urgency="routine")
        self.assertEqual(post["deliveries"][("member-a", "sms")]["state"], "dispatched")
        self.assertEqual(post["deliveries"][("member-b", "sms")]["state"], "dispatched")
        self.assertEqual(post["sms"].endpoints, [PHONE_G1, PHONE_G1])
        self.assertEqual(post["result"]["accepted"], 2)
        self.assertEqual(post["result"]["suppressed"], 0)


class TestGroup1bPriorSmsStopAndStart(_SharedPhonePgBase):
    """Group 1b: Prior SMS `STOP` + `channel_suppressions` + B added/refreshed + `START` on +12015550171."""

    def test_prior_sms_stop_with_refreshed_sharer_is_overwritten_by_start(self) -> None:
        conn = self._app_conn_for(T1)
        space = "space-g1b"
        self._ensure_space(T1, space, "North Hall 1B")
        self._seed_membership(conn, T1, "member-a", space)
        self._seed_membership(conn, T1, "member-b", space)
        self._seed_contact(conn, T1, "member-a", "sms", PHONE_G1, opted_out=False, source="sis.contacts")

        # A stops routine texts via real SMS STOP webhook.
        r_stop = self._post_sms(PHONE_G1, "STOP", carrier_message_id="cid-g1b-stop")
        self.assertEqual(r_stop.status_code, 200, r_stop.text)
        self.assertEqual(r_stop.json()["reply"], EXPECTED_STOP_REPLY)

        # B is subsequently added/refreshed on the shared phone with opted_out=false.
        self._seed_contact(conn, T1, "member-b", "sms", PHONE_G1, opted_out=False, source="sis.contacts")
        self.assertEqual(
            self._live_contacts(conn, T1, ["member-a", "member-b"]),
            {
                ("member-a", "sms"): (PHONE_G1, True, "member_sms_stop"),
                ("member-b", "sms"): (PHONE_G1, False, "sis.contacts"),
            },
        )
        self.assertEqual(
            self._live_suppressions(conn, T1, [PHONE_G1]),
            {("sms", PHONE_G1): (True, "sms_stop")},
        )

        # Pre-START routine notice: channel_suppressions blocks BOTH A and B.
        pre = self._draft_approve_and_send(conn, tenant_id=T1, space=space, urgency="routine")
        self.assertEqual(pre["deliveries"][("member-a", "sms")]["state"], "endpoint_suppressed")
        self.assertEqual(pre["deliveries"][("member-a", "sms")]["detail"], "opted_out")
        self.assertEqual(pre["deliveries"][("member-b", "sms")]["state"], "endpoint_suppressed")
        self.assertEqual(pre["deliveries"][("member-b", "sms")]["detail"], "opted_out")
        self.assertEqual(pre["sms"].endpoints, [])

        # START on shared phone flips channel_suppressions AND overwrites A's prior STOP.
        r_start = self._post_sms(PHONE_G1, "START", carrier_message_id="cid-g1b-start")
        self.assertEqual(r_start.status_code, 200, r_start.text)
        self.assertEqual(r_start.json()["reply"], EXPECTED_START_REPLY)

        self.assertEqual(
            self._live_contacts(conn, T1, ["member-a", "member-b"]),
            {
                ("member-a", "sms"): (PHONE_G1, False, "member_sms_start"),
                ("member-b", "sms"): (PHONE_G1, False, "sis.contacts"),
            },
        )
        self.assertEqual(
            self._live_suppressions(conn, T1, [PHONE_G1]),
            {("sms", PHONE_G1): (False, "sms_start")},
        )

        # Post-START routine notice sends to BOTH A and B.
        post = self._draft_approve_and_send(conn, tenant_id=T1, space=space, urgency="routine")
        self.assertEqual(post["deliveries"][("member-a", "sms")]["state"], "dispatched")
        self.assertEqual(post["deliveries"][("member-b", "sms")]["state"], "dispatched")
        self.assertEqual(post["sms"].endpoints, [PHONE_G1, PHONE_G1])


class TestGroup1cUnstopAndYesParity(_SharedPhonePgBase):
    """Group 1 parity: `UNSTOP` and `YES` behave identically to `START` on shared +12015550171 / +12015550174."""

    def test_unstop_and_yes_match_start_parity_overwriting_prior_refusal(self) -> None:
        conn = self._app_conn_for(T1)
        # Case 1: UNSTOP from starting state 1a (member_contacts opted_out=true only, no suppression).
        space_u = "space-g1-unstop"
        self._ensure_space(T1, space_u, "Parity Hall UNSTOP")
        self._seed_membership(conn, T1, "member-unstop-a", space_u)
        self._seed_membership(conn, T1, "member-unstop-b", space_u)
        self._seed_contact(conn, T1, "member-unstop-a", "sms", PHONE_G1, opted_out=True, source="sis.contacts")
        self._seed_contact(conn, T1, "member-unstop-b", "sms", PHONE_G1, opted_out=False, source="sis.contacts")

        r_u = self._post_sms(PHONE_G1, "UNSTOP", carrier_message_id="cid-g1-unstop")
        self.assertEqual(r_u.status_code, 200, r_u.text)
        self.assertEqual(
            r_u.json(),
            {"reply": EXPECTED_START_REPLY, "disposition": "consent", "emergency_redirect": False},
        )
        self.assertEqual(
            self._live_contacts(conn, T1, ["member-unstop-a", "member-unstop-b"]),
            {
                ("member-unstop-a", "sms"): (PHONE_G1, False, "member_sms_start"),
                ("member-unstop-b", "sms"): (PHONE_G1, False, "sis.contacts"),
            },
        )
        self.assertEqual(
            self._live_suppressions(conn, T1, [PHONE_G1]),
            {("sms", PHONE_G1): (False, "sms_start")},
        )
        post_u = self._draft_approve_and_send(conn, tenant_id=T1, space=space_u, urgency="routine")
        self.assertEqual(post_u["deliveries"][("member-unstop-a", "sms")]["state"], "dispatched")
        self.assertEqual(post_u["deliveries"][("member-unstop-b", "sms")]["state"], "dispatched")
        self.assertEqual(post_u["sms"].endpoints, [PHONE_G1, PHONE_G1])

        # Case 2: YES from starting state 1b (prior SMS STOP + channel_suppressions + refreshed B).
        space_y = "space-g1-yes"
        self._ensure_space(T1, space_y, "Parity Hall YES")
        self._seed_membership(conn, T1, "member-yes-a", space_y)
        self._seed_membership(conn, T1, "member-yes-b", space_y)
        self._seed_contact(conn, T1, "member-yes-a", "sms", PHONE_G4, opted_out=False, source="sis.contacts")
        self.assertEqual(self._post_sms(PHONE_G4, "STOP", carrier_message_id="cid-g1-yes-stop").status_code, 200)
        self._seed_contact(conn, T1, "member-yes-b", "sms", PHONE_G4, opted_out=False, source="sis.contacts")

        r_y = self._post_sms(PHONE_G4, "YES", carrier_message_id="cid-g1-yes")
        self.assertEqual(r_y.status_code, 200, r_y.text)
        self.assertEqual(
            r_y.json(),
            {"reply": EXPECTED_START_REPLY, "disposition": "consent", "emergency_redirect": False},
        )
        self.assertEqual(
            self._live_contacts(conn, T1, ["member-yes-a", "member-yes-b"]),
            {
                ("member-yes-a", "sms"): (PHONE_G4, False, "member_sms_start"),
                ("member-yes-b", "sms"): (PHONE_G4, False, "sis.contacts"),
            },
        )
        self.assertEqual(
            self._live_suppressions(conn, T1, [PHONE_G4]),
            {("sms", PHONE_G4): (False, "sms_start")},
        )
        post_y = self._draft_approve_and_send(conn, tenant_id=T1, space=space_y, urgency="routine")
        self.assertEqual(post_y["deliveries"][("member-yes-a", "sms")]["state"], "dispatched")
        self.assertEqual(post_y["deliveries"][("member-yes-b", "sms")]["state"], "dispatched")
        self.assertEqual(post_y["sms"].endpoints, [PHONE_G4, PHONE_G4])


class TestGroup2StopThenStart(_SharedPhonePgBase):
    """Group 2: `STOP` followed by `START` on shared +12015550172 with idempotent carrier retries."""

    def test_stop_then_start_and_exact_retries_on_shared_phone(self) -> None:
        conn = self._app_conn_for(T1)
        space = "space-g2"
        self._ensure_space(T1, space, "East Hall 2")
        self._seed_membership(conn, T1, "member-a", space)
        self._seed_membership(conn, T1, "member-b", space)
        self._seed_contact(conn, T1, "member-a", "sms", PHONE_G2, opted_out=False)
        self._seed_contact(conn, T1, "member-b", "sms", PHONE_G2, opted_out=False)

        # STOP -> both withheld opted_out; exact retry writes zero duplicate rows.
        r_stop = self._post_sms(PHONE_G2, "STOP", carrier_message_id="cid-g2-stop")
        self.assertEqual(r_stop.status_code, 200, r_stop.text)
        self.assertEqual(r_stop.json()["reply"], EXPECTED_STOP_REPLY)

        self.assertEqual(
            self._live_contacts(conn, T1, ["member-a", "member-b"]),
            {
                ("member-a", "sms"): (PHONE_G2, True, "member_sms_stop"),
                ("member-b", "sms"): (PHONE_G2, True, "member_sms_stop"),
            },
        )
        self.assertEqual(
            self._live_suppressions(conn, T1, [PHONE_G2]),
            {("sms", PHONE_G2): (True, "sms_stop")},
        )
        mc_after_stop = self._all_contacts_count(conn, T1, ["member-a", "member-b"])
        cs_after_stop = self._all_suppressions_count(conn, T1, [PHONE_G2])
        self.assertEqual((mc_after_stop, cs_after_stop), (4, 1))

        # Exact retry of cid-g2-stop -> identical reply, zero duplicate rows.
        r_stop_retry = self._post_sms(PHONE_G2, "STOP", carrier_message_id="cid-g2-stop")
        self.assertEqual(r_stop_retry.status_code, 200, r_stop_retry.text)
        self.assertEqual(r_stop_retry.content, r_stop.content)
        self.assertEqual(self._all_contacts_count(conn, T1, ["member-a", "member-b"]), mc_after_stop)
        self.assertEqual(self._all_suppressions_count(conn, T1, [PHONE_G2]), cs_after_stop)
        self.assertEqual(len(self._receipt_rows(conn, T1, "cid-g2-stop")), 1)

        during_stop = self._draft_approve_and_send(conn, tenant_id=T1, space=space, urgency="routine")
        self.assertEqual(during_stop["deliveries"][("member-a", "sms")]["state"], "endpoint_suppressed")
        self.assertEqual(during_stop["deliveries"][("member-a", "sms")]["detail"], "opted_out")
        self.assertEqual(during_stop["deliveries"][("member-b", "sms")]["state"], "endpoint_suppressed")
        self.assertEqual(during_stop["deliveries"][("member-b", "sms")]["detail"], "opted_out")
        self.assertEqual(during_stop["sms"].endpoints, [])

        # Distinct START -> both eligible again; exact retry writes zero duplicate rows.
        r_start = self._post_sms(PHONE_G2, "START", carrier_message_id="cid-g2-start")
        self.assertEqual(r_start.status_code, 200, r_start.text)
        self.assertEqual(r_start.json()["reply"], EXPECTED_START_REPLY)

        self.assertEqual(
            self._live_contacts(conn, T1, ["member-a", "member-b"]),
            {
                ("member-a", "sms"): (PHONE_G2, False, "member_sms_start"),
                ("member-b", "sms"): (PHONE_G2, False, "member_sms_start"),
            },
        )
        self.assertEqual(
            self._live_suppressions(conn, T1, [PHONE_G2]),
            {("sms", PHONE_G2): (False, "sms_start")},
        )
        mc_after_start = self._all_contacts_count(conn, T1, ["member-a", "member-b"])
        cs_after_start = self._all_suppressions_count(conn, T1, [PHONE_G2])
        self.assertEqual((mc_after_start, cs_after_start), (6, 2))

        r_start_retry = self._post_sms(PHONE_G2, "START", carrier_message_id="cid-g2-start")
        self.assertEqual(r_start_retry.status_code, 200, r_start_retry.text)
        self.assertEqual(r_start_retry.content, r_start.content)
        self.assertEqual(self._all_contacts_count(conn, T1, ["member-a", "member-b"]), mc_after_start)
        self.assertEqual(self._all_suppressions_count(conn, T1, [PHONE_G2]), cs_after_start)
        self.assertEqual(len(self._receipt_rows(conn, T1, "cid-g2-start")), 1)

        after_start = self._draft_approve_and_send(conn, tenant_id=T1, space=space, urgency="routine")
        self.assertEqual(after_start["deliveries"][("member-a", "sms")]["state"], "dispatched")
        self.assertEqual(after_start["deliveries"][("member-b", "sms")]["state"], "dispatched")
        self.assertEqual(after_start["sms"].endpoints, [PHONE_G2, PHONE_G2])


class TestGroup3StopAllSharedPhone(_SharedPhonePgBase):
    """Group 3: `STOP ALL` on shared +12015550173 (`synthetic=true` vs `synthetic=false` control)."""

    def test_stop_all_fictional_and_non_fictional_shared_phone(self) -> None:
        # 3a: synthetic = true (fictional campus T1).
        conn = self._app_conn_for(T1)
        space = "space-g3-fict"
        self._ensure_space(T1, space, "South Hall 3A")
        email_a, email_b = "member-a@example.edu", "member-b@example.edu"
        self._seed_membership(conn, T1, "member-a", space)
        self._seed_membership(conn, T1, "member-b", space)
        self._seed_contact(conn, T1, "member-a", "sms", PHONE_G3, opted_out=False)
        self._seed_contact(conn, T1, "member-b", "sms", PHONE_G3, opted_out=False)
        self._seed_contact(conn, T1, "member-a", "email", email_a, opted_out=False)
        self._seed_contact(conn, T1, "member-b", "email", email_b, opted_out=False)

        r_sa = self._post_sms(PHONE_G3, "STOP ALL", carrier_message_id="cid-g3-stop-all", tenant_id=T1)
        self.assertEqual(r_sa.status_code, 200, r_sa.text)
        self.assertEqual(
            r_sa.json(),
            {"reply": EXPECTED_STOP_ALL_REPLY, "disposition": "consent", "emergency_redirect": False},
        )

        # BOTH A and B have SMS AND private email opted_out=true ('member_sms_stop_all');
        # channel_suppressions has SMS ('sms_stop_all') ONLY, zero email suppression rows.
        self.assertEqual(
            self._live_contacts(conn, T1, ["member-a", "member-b"]),
            {
                ("member-a", "email"): (email_a, True, "member_sms_stop_all"),
                ("member-a", "sms"): (PHONE_G3, True, "member_sms_stop_all"),
                ("member-b", "email"): (email_b, True, "member_sms_stop_all"),
                ("member-b", "sms"): (PHONE_G3, True, "member_sms_stop_all"),
            },
        )
        self.assertEqual(
            self._live_suppressions(conn, T1, [PHONE_G3, email_a, email_b]),
            {("sms", PHONE_G3): (True, "sms_stop_all")},
        )

        # Routine notice on BOTH sms and email: B's private email is also withheld opted_out.
        post_sa = self._draft_approve_and_send(
            conn, tenant_id=T1, space=space, urgency="routine", include_email=True
        )
        for m in ("member-a", "member-b"):
            for ch in ("sms", "email"):
                self.assertEqual(post_sa["deliveries"][(m, ch)]["state"], "endpoint_suppressed")
                self.assertEqual(post_sa["deliveries"][(m, ch)]["detail"], "opted_out")
        self.assertEqual(post_sa["sms"].endpoints, [])
        self.assertEqual(post_sa["email"].endpoints, [])

        # Subsequent START flips SMS back on for BOTH A & B while BOTH private emails stay opted_out=true.
        r_start = self._post_sms(
            PHONE_G3, "START", carrier_message_id="cid-g3-start-post-stop-all", tenant_id=T1
        )
        self.assertEqual(r_start.status_code, 200, r_start.text)
        self.assertEqual(r_start.json()["reply"], EXPECTED_START_REPLY)
        self.assertEqual(
            self._live_contacts(conn, T1, ["member-a", "member-b"]),
            {
                ("member-a", "email"): (email_a, True, "member_sms_stop_all"),
                ("member-a", "sms"): (PHONE_G3, False, "member_sms_start"),
                ("member-b", "email"): (email_b, True, "member_sms_stop_all"),
                ("member-b", "sms"): (PHONE_G3, False, "member_sms_start"),
            },
        )
        self.assertEqual(
            self._live_suppressions(conn, T1, [PHONE_G3, email_a, email_b]),
            {("sms", PHONE_G3): (False, "sms_start")},
        )

        post_start = self._draft_approve_and_send(
            conn, tenant_id=T1, space=space, urgency="routine", include_email=True
        )
        self.assertEqual(post_start["deliveries"][("member-a", "sms")]["state"], "dispatched")
        self.assertEqual(post_start["deliveries"][("member-b", "sms")]["state"], "dispatched")
        self.assertEqual(post_start["deliveries"][("member-a", "email")]["state"], "endpoint_suppressed")
        self.assertEqual(post_start["deliveries"][("member-a", "email")]["detail"], "opted_out")
        self.assertEqual(post_start["deliveries"][("member-b", "email")]["state"], "endpoint_suppressed")
        self.assertEqual(post_start["deliveries"][("member-b", "email")]["detail"], "opted_out")
        self.assertEqual(post_start["sms"].endpoints, [PHONE_G3, PHONE_G3])
        self.assertEqual(post_start["email"].endpoints, [])

        # 3b: synthetic = false control on an isolated non-fictional campus.
        with self.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (REAL_TENANT,))
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic, timezone) "
                "VALUES (%s, 'control-campus-5848', 'Control Campus B', false, 'UTC') "
                "ON CONFLICT (tenant_id) DO NOTHING",
                (REAL_TENANT,),
            )
            seed_approver(self.su_conn, REAL_TENANT, APPROVER_HANDLE, display_name="Approver Seat")
        real_conn = self._app_conn_for(REAL_TENANT)
        real_space = "space-g3-real"
        self._ensure_space(REAL_TENANT, real_space, "South Hall 3B")
        self._seed_membership(real_conn, REAL_TENANT, "member-a", real_space)
        self._seed_membership(real_conn, REAL_TENANT, "member-b", real_space)
        self._seed_contact(real_conn, REAL_TENANT, "member-a", "sms", PHONE_G3, opted_out=False)
        self._seed_contact(real_conn, REAL_TENANT, "member-b", "sms", PHONE_G3, opted_out=False)
        self._seed_contact(real_conn, REAL_TENANT, "member-a", "email", email_a, opted_out=False)
        self._seed_contact(real_conn, REAL_TENANT, "member-b", "email", email_b, opted_out=False)

        r_real = self._post_sms(
            PHONE_G3, "STOP ALL", carrier_message_id="cid-g3-real-stop-all", tenant_id=REAL_TENANT
        )
        self.assertEqual(r_real.status_code, 200, r_real.text)
        self.assertEqual(
            r_real.json(),
            {"reply": EXPECTED_STOP_REPLY, "disposition": "consent", "emergency_redirect": False},
        )
        self.assertNotIn("DRAFT", r_real.json()["reply"])
        self.assertEqual(
            self._live_contacts(real_conn, REAL_TENANT, ["member-a", "member-b"]),
            {
                ("member-a", "email"): (email_a, False, "sis.contacts"),
                ("member-a", "sms"): (PHONE_G3, True, "member_sms_stop"),
                ("member-b", "email"): (email_b, False, "sis.contacts"),
                ("member-b", "sms"): (PHONE_G3, True, "member_sms_stop"),
            },
        )
        self.assertEqual(
            self._live_suppressions(real_conn, REAL_TENANT, [PHONE_G3, email_a, email_b]),
            {("sms", PHONE_G3): (True, "sms_stop")},
        )

        real_send = self._draft_approve_and_send(
            real_conn, tenant_id=REAL_TENANT, space=real_space, urgency="routine", include_email=True
        )
        self.assertEqual(real_send["deliveries"][("member-a", "sms")]["state"], "endpoint_suppressed")
        self.assertEqual(real_send["deliveries"][("member-a", "sms")]["detail"], "opted_out")
        self.assertEqual(real_send["deliveries"][("member-b", "sms")]["state"], "endpoint_suppressed")
        self.assertEqual(real_send["deliveries"][("member-b", "sms")]["detail"], "opted_out")
        # Both private emails remain eligible and fire immediately (re-based since SMS is withheld).
        self.assertEqual(real_send["deliveries"][("member-a", "email")]["state"], "dispatched")
        self.assertEqual(real_send["deliveries"][("member-b", "email")]["state"], "dispatched")
        self.assertEqual(real_send["sms"].endpoints, [])
        self.assertEqual(sorted(real_send["email"].endpoints), [email_a, email_b])


class TestGroup4RosterRefreshAndDriveRecheck(_SharedPhonePgBase):
    """Group 4: Append-only roster refresh under real triggers/RLS and `_drive_queued` `at_drive=True`."""

    def test_4a_stop_survives_roster_refresh_and_blocks_newly_added_sharer(self) -> None:
        conn = self._app_conn_for(T1)
        space = "space-g4a"
        self._ensure_space(T1, space, "West Hall 4A")
        for m in ("member-4a-a", "member-4a-b", "member-4a-c"):
            self._seed_membership(conn, T1, m, space)
        self._seed_contact(conn, T1, "member-4a-a", "sms", PHONE_G4, opted_out=False)
        self._seed_contact(conn, T1, "member-4a-b", "sms", PHONE_G4, opted_out=False)

        r = self._post_sms(PHONE_G4, "STOP", carrier_message_id="cid-g4a-stop")
        self.assertEqual(r.status_code, 200, r.text)

        # Verify DB triggers refuse in-place opted_out rewrite (0070) and DELETE (0069).
        with self.assertRaises(psycopg.errors.RaiseException):
            with conn.cursor() as cur:
                cur.execute(
                    "UPDATE spine.member_contacts SET opted_out = false "
                    "WHERE tenant_id = %s AND member_ref = 'member-4a-a' AND superseded_at IS NULL",
                    (T1,),
                )
        with self.assertRaises(psycopg.errors.InsufficientPrivilege):
            with conn.cursor() as cur:
                cur.execute(
                    "DELETE FROM spine.member_contacts WHERE tenant_id = %s AND member_ref = 'member-4a-a'",
                    (T1,),
                )

        # Lawful append-only roster refresh resets A & B to opted_out=false and adds 3rd sharer C on PHONE_G4.
        self._roster_refresh_contact(conn, T1, "member-4a-a", "sms", PHONE_G4, opted_out=False)
        self._roster_refresh_contact(conn, T1, "member-4a-b", "sms", PHONE_G4, opted_out=False)
        self._seed_contact(conn, T1, "member-4a-c", "sms", PHONE_G4, opted_out=False, source="roster_sync")

        # channel_suppressions still blocks A, B, and newly added C.
        sent = self._draft_approve_and_send(conn, tenant_id=T1, space=space, urgency="routine")
        for m in ("member-4a-a", "member-4a-b", "member-4a-c"):
            self.assertEqual(sent["deliveries"][(m, "sms")]["state"], "endpoint_suppressed")
            self.assertEqual(sent["deliveries"][(m, "sms")]["detail"], "opted_out")
        self.assertEqual(sent["sms"].endpoints, [])

    def test_4b_start_then_roster_refresh_sends_to_both_sharers(self) -> None:
        conn = self._app_conn_for(T1)
        space = "space-g4b"
        self._ensure_space(T1, space, "West Hall 4B")
        self._seed_membership(conn, T1, "member-4b-a", space)
        self._seed_membership(conn, T1, "member-4b-b", space)
        self._seed_contact(conn, T1, "member-4b-a", "sms", PHONE_G5, opted_out=True)
        self._seed_contact(conn, T1, "member-4b-b", "sms", PHONE_G5, opted_out=False)

        self.assertEqual(
            self._post_sms(PHONE_G5, "START", carrier_message_id="cid-g4b-start").status_code, 200
        )
        self.assertEqual(
            self._live_suppressions(conn, T1, [PHONE_G5]),
            {("sms", PHONE_G5): (False, "sms_start")},
        )

        # Roster refresh writes opted_out=false ('roster_sync') for A and B.
        self._roster_refresh_contact(conn, T1, "member-4b-a", "sms", PHONE_G5, opted_out=False)
        self._roster_refresh_contact(conn, T1, "member-4b-b", "sms", PHONE_G5, opted_out=False)

        sent = self._draft_approve_and_send(conn, tenant_id=T1, space=space, urgency="routine")
        self.assertEqual(sent["deliveries"][("member-4b-a", "sms")]["state"], "dispatched")
        self.assertEqual(sent["deliveries"][("member-4b-b", "sms")]["state"], "dispatched")
        self.assertEqual(sent["sms"].endpoints, [PHONE_G5, PHONE_G5])

    def test_4c_i_roster_refresh_silently_reenables_email_after_stop_all(self) -> None:
        conn = self._app_conn_for(T1)
        space = "space-g4ci"
        self._ensure_space(T1, space, "West Hall 4C1")
        ea, eb = "member-4ci-a@example.edu", "member-4ci-b@example.edu"
        self._seed_membership(conn, T1, "member-4ci-a", space)
        self._seed_membership(conn, T1, "member-4ci-b", space)
        self._seed_contact(conn, T1, "member-4ci-a", "sms", PHONE_G6, opted_out=False)
        self._seed_contact(conn, T1, "member-4ci-b", "sms", PHONE_G6, opted_out=False)
        self._seed_contact(conn, T1, "member-4ci-a", "email", ea, opted_out=False)
        self._seed_contact(conn, T1, "member-4ci-b", "email", eb, opted_out=False)

        r = self._post_sms(PHONE_G6, "STOP ALL", carrier_message_id="cid-g4ci-stop-all")
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(r.json()["reply"], EXPECTED_STOP_ALL_REPLY)
        # No email row exists in channel_suppressions.
        self.assertEqual(
            self._live_suppressions(conn, T1, [PHONE_G6, ea, eb]),
            {("sms", PHONE_G6): (True, "sms_stop_all")},
        )

        # Roster refresh supersedes email rows with opted_out=false ('roster_sync').
        self._roster_refresh_contact(conn, T1, "member-4ci-a", "email", ea, opted_out=False)
        self._roster_refresh_contact(conn, T1, "member-4ci-b", "email", eb, opted_out=False)

        # SMS remains suppressed via channel_suppressions, while BOTH emails silently re-enable and send.
        sent = self._draft_approve_and_send(
            conn, tenant_id=T1, space=space, urgency="routine", include_email=True
        )
        self.assertEqual(sent["deliveries"][("member-4ci-a", "sms")]["state"], "endpoint_suppressed")
        self.assertEqual(sent["deliveries"][("member-4ci-b", "sms")]["state"], "endpoint_suppressed")
        self.assertEqual(sent["deliveries"][("member-4ci-a", "email")]["state"], "dispatched")
        self.assertEqual(sent["deliveries"][("member-4ci-b", "email")]["state"], "dispatched")
        self.assertEqual(sent["sms"].endpoints, [])
        self.assertEqual(sorted(sent["email"].endpoints), [ea, eb])

    def test_4c_ii_leaving_shared_phone_leaves_private_email_stuck_opted_out_after_stop_all(self) -> None:
        conn = self._app_conn_for(T1)
        space = "space-g4cii"
        self._ensure_space(T1, space, "West Hall 4C2")
        ea, eb = "member-4cii-a@example.edu", "member-4cii-b@example.edu"
        self._seed_membership(conn, T1, "member-4cii-a", space)
        self._seed_membership(conn, T1, "member-4cii-b", space)
        self._seed_contact(conn, T1, "member-4cii-a", "sms", PHONE_G7, opted_out=False)
        self._seed_contact(conn, T1, "member-4cii-b", "sms", PHONE_G7, opted_out=False)
        self._seed_contact(conn, T1, "member-4cii-a", "email", ea, opted_out=False)
        self._seed_contact(conn, T1, "member-4cii-b", "email", eb, opted_out=False)

        self.assertEqual(
            self._post_sms(PHONE_G7, "STOP ALL", carrier_message_id="cid-g4cii-stop-all").status_code,
            200,
        )

        # Roster refresh moves B's SMS to a new unshared phone +12015550178 without touching B's email.
        self._roster_refresh_contact(conn, T1, "member-4cii-b", "sms", PHONE_G8, opted_out=False)

        # Even sending START from B's new phone +12015550178 does not clear B's private email opt-out.
        self.assertEqual(
            self._post_sms(PHONE_G8, "START", carrier_message_id="cid-g4cii-b-start").status_code,
            200,
        )
        self.assertEqual(
            self._live_contacts(conn, T1, ["member-4cii-a", "member-4cii-b"]),
            {
                ("member-4cii-a", "email"): (ea, True, "member_sms_stop_all"),
                ("member-4cii-a", "sms"): (PHONE_G7, True, "member_sms_stop_all"),
                ("member-4cii-b", "email"): (eb, True, "member_sms_stop_all"),
                ("member-4cii-b", "sms"): (PHONE_G8, False, "roster_sync"),
            },
        )

        sent = self._draft_approve_and_send(
            conn, tenant_id=T1, space=space, urgency="routine", include_email=True
        )
        self.assertEqual(sent["deliveries"][("member-4cii-a", "sms")]["state"], "endpoint_suppressed")
        self.assertEqual(sent["deliveries"][("member-4cii-a", "email")]["state"], "endpoint_suppressed")
        self.assertEqual(sent["deliveries"][("member-4cii-b", "sms")]["state"], "dispatched")
        self.assertEqual(sent["deliveries"][("member-4cii-b", "email")]["state"], "endpoint_suppressed")
        self.assertEqual(sent["deliveries"][("member-4cii-b", "email")]["detail"], "opted_out")
        self.assertEqual(sent["sms"].endpoints, [PHONE_G8])
        self.assertEqual(sent["email"].endpoints, [])

    def test_4d_drive_queued_rechecks_stop_stop_all_and_roster_withdrawal(self) -> None:
        conn = self._app_conn_for(T1)

        # (1) Queued during quiet hours -> STOP before release_deferred -> opted_out.
        s1 = "space-g4d-stop"
        self._ensure_space(T1, s1, "West Hall 4D1")
        self._seed_membership(conn, T1, "member-4d1-a", s1)
        self._seed_membership(conn, T1, "member-4d1-b", s1)
        self._seed_contact(conn, T1, "member-4d1-a", "sms", PHONE_G9, opted_out=False)
        self._seed_contact(conn, T1, "member-4d1-b", "sms", PHONE_G9, opted_out=False)

        queued_stop = self._draft_approve_and_send(
            conn, tenant_id=T1, space=s1, urgency="routine", send_clock=QUIET_CLOCK
        )
        self.assertEqual(queued_stop["result"]["deferred"], 2)
        self.assertEqual(queued_stop["sms"].endpoints, [])
        self.assertEqual(queued_stop["deliveries"][("member-4d1-a", "sms")]["state"], "queued")
        self.assertEqual(queued_stop["deliveries"][("member-4d1-b", "sms")]["state"], "queued")

        self.assertEqual(
            self._post_sms(PHONE_G9, "STOP", carrier_message_id="cid-g4d-stop").status_code, 200
        )
        sms_rel_1 = _LocalFakeSmsReceiver()
        released_1 = release_deferred(
            conn, tenant_id=T1, adapter=sms_rel_1, send_clock=RELEASE_CLOCK
        )
        rel_1_map = {item["notice_id"]: item for item in released_1}
        self.assertEqual(rel_1_map[queued_stop["notice_id"]]["withheld"], 2)
        self.assertEqual(rel_1_map[queued_stop["notice_id"]]["accepted"], 0)
        self.assertEqual(sms_rel_1.endpoints, [])
        with conn.cursor() as cur:
            cur.execute(
                "SELECT recipient_ref, state, detail FROM spine.delivery_projections "
                "WHERE tenant_id = %s AND notice_id = %s ORDER BY recipient_ref",
                (T1, queued_stop["notice_id"]),
            )
            self.assertEqual(
                cur.fetchall(),
                [
                    ("member-4d1-a", "endpoint_suppressed", "opted_out"),
                    ("member-4d1-b", "endpoint_suppressed", "opted_out"),
                ],
            )

        # (2) Queued during quiet hours (SMS + email) -> STOP ALL before release_deferred -> opted_out on both.
        s2 = "space-g4d-sa"
        self._ensure_space(T1, s2, "West Hall 4D2")
        e2a, e2b = "member-4d2-a@example.edu", "member-4d2-b@example.edu"
        self._seed_membership(conn, T1, "member-4d2-a", s2)
        self._seed_membership(conn, T1, "member-4d2-b", s2)
        self._seed_contact(conn, T1, "member-4d2-a", "sms", PHONE_G1, opted_out=False)
        self._seed_contact(conn, T1, "member-4d2-b", "sms", PHONE_G1, opted_out=False)
        self._seed_contact(conn, T1, "member-4d2-a", "email", e2a, opted_out=False)
        self._seed_contact(conn, T1, "member-4d2-b", "email", e2b, opted_out=False)

        queued_sa = self._draft_approve_and_send(
            conn, tenant_id=T1, space=s2, urgency="routine", include_email=True, send_clock=QUIET_CLOCK
        )
        self.assertEqual(queued_sa["result"]["deferred"], 4)

        self.assertEqual(
            self._post_sms(PHONE_G1, "STOP ALL", carrier_message_id="cid-g4d-stop-all").status_code,
            200,
        )
        sms_rel_2, mail_rel_2 = _LocalFakeSmsReceiver(), _LocalFakeEmailReceiver()
        # Advance past both quiet window AND 15-minute cascade stagger so both SMS and email are due.
        release_deferred(
            conn,
            tenant_id=T1,
            adapter=sms_rel_2,
            email_adapter=mail_rel_2,
            send_clock=RELEASE_CLOCK + timedelta(minutes=30),
        )
        self.assertEqual(sms_rel_2.endpoints, [])
        self.assertEqual(mail_rel_2.endpoints, [])
        with conn.cursor() as cur:
            cur.execute(
                "SELECT recipient_ref, channel, state, detail FROM spine.delivery_projections "
                "WHERE tenant_id = %s AND notice_id = %s ORDER BY recipient_ref, channel",
                (T1, queued_sa["notice_id"]),
            )
            self.assertEqual(
                cur.fetchall(),
                [
                    ("member-4d2-a", "email", "endpoint_suppressed", "opted_out"),
                    ("member-4d2-a", "sms", "endpoint_suppressed", "opted_out"),
                    ("member-4d2-b", "email", "endpoint_suppressed", "opted_out"),
                    ("member-4d2-b", "sms", "endpoint_suppressed", "opted_out"),
                ],
            )

        # (3) Queued during quiet hours -> roster withdrawal of A before drive -> no_endpoint for A, sent for B.
        s3 = "space-g4d-wd"
        self._ensure_space(T1, s3, "West Hall 4D3")
        self._seed_membership(conn, T1, "member-4d3-a", s3)
        self._seed_membership(conn, T1, "member-4d3-b", s3)
        self._seed_contact(conn, T1, "member-4d3-a", "sms", PHONE_G2, opted_out=False)
        self._seed_contact(conn, T1, "member-4d3-b", "sms", PHONE_G2, opted_out=False)

        queued_wd = self._draft_approve_and_send(
            conn, tenant_id=T1, space=s3, urgency="routine", send_clock=QUIET_CLOCK
        )
        self.assertEqual(queued_wd["result"]["deferred"], 2)

        # Withdraw A's live SMS contact (superseded_at = now(), no replacement).
        self._roster_refresh_contact(conn, T1, "member-4d3-a", "sms", None)

        sms_rel_3 = _LocalFakeSmsReceiver()
        release_deferred(
            conn, tenant_id=T1, adapter=sms_rel_3, send_clock=RELEASE_CLOCK + timedelta(minutes=30)
        )
        self.assertEqual(sms_rel_3.endpoints, [PHONE_G2])
        with conn.cursor() as cur:
            cur.execute(
                "SELECT recipient_ref, state, detail FROM spine.delivery_projections "
                "WHERE tenant_id = %s AND notice_id = %s ORDER BY recipient_ref",
                (T1, queued_wd["notice_id"]),
            )
            rows_wd = cur.fetchall()
        self.assertEqual(rows_wd[0], ("member-4d3-a", "endpoint_suppressed", "no_endpoint"))
        self.assertEqual(rows_wd[1][0], "member-4d3-b")
        self.assertEqual(rows_wd[1][1], "dispatched")
        self.assertIn("held for quiet hours", rows_wd[1][2])


class TestGroup5ObserverSurfacesAndReplay(_SharedPhonePgBase):
    """Group 5: Anti-oracle, `carrier_message_id` replay after opposite command, and member/operator surfaces."""

    def test_5a_webhook_reply_anti_oracle_and_signature_gate(self) -> None:
        conn = self._app_conn_for(T1)
        # Unsigned request fails closed with HTTP 403 before DB touch.
        unsigned = self._post_sms(PHONE_G4, "STOP", carrier_message_id="cid-g5a-unsigned", signed=False)
        self.assertEqual(unsigned.status_code, 403)
        self.assertEqual(self._receipt_rows(conn, T1, "cid-g5a-unsigned"), [])
        self.assertEqual(self._live_suppressions(conn, T1, [PHONE_G4]), {})

        # 0-member: PHONE_G4, 1-member: PHONE_G5, 2-member shared: PHONE_G6.
        self._seed_contact(conn, T1, "member-5a-1", "sms", PHONE_G5, opted_out=False)
        self._seed_contact(conn, T1, "member-5a-2a", "sms", PHONE_G6, opted_out=False)
        self._seed_contact(conn, T1, "member-5a-2b", "sms", PHONE_G6, opted_out=False)

        for cmd, expected_reply in (
            ("STOP", EXPECTED_STOP_REPLY),
            ("START", EXPECTED_START_REPLY),
            ("STOP ALL", EXPECTED_STOP_ALL_REPLY),
        ):
            with self.subTest(cmd=cmd):
                r0 = self._post_sms(PHONE_G4, cmd, carrier_message_id=f"cid-5a-0-{cmd.replace(' ', '')}")
                r1 = self._post_sms(PHONE_G5, cmd, carrier_message_id=f"cid-5a-1-{cmd.replace(' ', '')}")
                r2 = self._post_sms(PHONE_G6, cmd, carrier_message_id=f"cid-5a-2-{cmd.replace(' ', '')}")
                for resp in (r0, r1, r2):
                    self.assertEqual(resp.status_code, 200, resp.text)
                    self.assertEqual(resp.json()["reply"], expected_reply)
                    self.assertEqual(resp.json()["disposition"], "consent")
                    self.assertIs(resp.json()["emergency_redirect"], False)
                # Byte-for-byte identical JSON across 0, 1, and 2 members.
                self.assertEqual(r0.content, r1.content)
                self.assertEqual(r1.content, r2.content)
                raw_text = r2.content.decode("utf-8")
                self.assertNotIn("member-5a", raw_text)
                self.assertNotIn(PHONE_G6, raw_text)

    def test_5b_original_receipt_replayed_after_later_opposite_command(self) -> None:
        conn = self._app_conn_for(T1)

        # Sequence 1: STOP (cid-1) -> START (cid-2) -> replay cid-1 (exact + cross-sender).
        s1 = "space-g5b-1"
        self._ensure_space(T1, s1, "Observer Hall 1")
        self._seed_membership(conn, T1, "member-5b1-a", s1)
        self._seed_membership(conn, T1, "member-5b1-b", s1)
        self._seed_contact(conn, T1, "member-5b1-a", "sms", PHONE_G1, opted_out=False)
        self._seed_contact(conn, T1, "member-5b1-b", "sms", PHONE_G1, opted_out=False)

        r_stop = self._post_sms(PHONE_G1, "STOP", carrier_message_id="cid-g5b-1")
        self.assertEqual(r_stop.json()["reply"], EXPECTED_STOP_REPLY)
        r_start = self._post_sms(PHONE_G1, "START", carrier_message_id="cid-g5b-2")
        self.assertEqual(r_start.json()["reply"], EXPECTED_START_REPLY)

        mc_before = self._all_contacts_count(conn, T1, ["member-5b1-a", "member-5b1-b"])
        cs_before = self._all_suppressions_count(conn, T1, [PHONE_G1])

        # Exact retry of cid-g5b-1 replays STOP reply with ZERO DB consent mutation.
        r_replay_exact = self._post_sms(PHONE_G1, "STOP", carrier_message_id="cid-g5b-1")
        self.assertEqual(r_replay_exact.status_code, 200)
        self.assertEqual(r_replay_exact.content, r_stop.content)
        self.assertEqual(r_replay_exact.json()["reply"], EXPECTED_STOP_REPLY)
        self.assertEqual(self._all_contacts_count(conn, T1, ["member-5b1-a", "member-5b1-b"]), mc_before)
        self.assertEqual(self._all_suppressions_count(conn, T1, [PHONE_G1]), cs_before)

        # Cross-sender / different-body probe with cid-g5b-1 ALSO replays STOP reply without matching from_number.
        r_replay_cross = self._post_sms(PHONE_G9, "ordinary text probe", carrier_message_id="cid-g5b-1")
        self.assertEqual(r_replay_cross.status_code, 200)
        self.assertEqual(r_replay_cross.content, r_stop.content)
        self.assertEqual(r_replay_cross.json()["disposition"], "consent")
        self.assertEqual(r_replay_cross.json()["reply"], EXPECTED_STOP_REPLY)
        self.assertEqual(self._all_contacts_count(conn, T1, ["member-5b1-a", "member-5b1-b"]), mc_before)
        self.assertEqual(self._all_suppressions_count(conn, T1, [PHONE_G1]), cs_before)

        # Live DB stays opted-in from cid-g5b-2, so routine SMS STILL sends to BOTH A & B.
        send_1 = self._draft_approve_and_send(conn, tenant_id=T1, space=s1, urgency="routine")
        self.assertEqual(send_1["deliveries"][("member-5b1-a", "sms")]["state"], "dispatched")
        self.assertEqual(send_1["deliveries"][("member-5b1-b", "sms")]["state"], "dispatched")
        self.assertEqual(send_1["sms"].endpoints, [PHONE_G1, PHONE_G1])

        # Sequence 2: START (cid-3) -> STOP (cid-4) -> replay cid-3 (exact + cross-sender).
        s2 = "space-g5b-2"
        self._ensure_space(T1, s2, "Observer Hall 2")
        self._seed_membership(conn, T1, "member-5b2-a", s2)
        self._seed_membership(conn, T1, "member-5b2-b", s2)
        self._seed_contact(conn, T1, "member-5b2-a", "sms", PHONE_G2, opted_out=True)
        self._seed_contact(conn, T1, "member-5b2-b", "sms", PHONE_G2, opted_out=True)

        r_s3 = self._post_sms(PHONE_G2, "START", carrier_message_id="cid-g5b-3")
        self.assertEqual(r_s3.json()["reply"], EXPECTED_START_REPLY)
        r_s4 = self._post_sms(PHONE_G2, "STOP", carrier_message_id="cid-g5b-4")
        self.assertEqual(r_s4.json()["reply"], EXPECTED_STOP_REPLY)

        mc_before_2 = self._all_contacts_count(conn, T1, ["member-5b2-a", "member-5b2-b"])
        cs_before_2 = self._all_suppressions_count(conn, T1, [PHONE_G2])

        r_s3_exact = self._post_sms(PHONE_G2, "START", carrier_message_id="cid-g5b-3")
        r_s3_cross = self._post_sms(PHONE_G9, "unrelated probe", carrier_message_id="cid-g5b-3")
        self.assertEqual(r_s3_exact.content, r_s3.content)
        self.assertEqual(r_s3_cross.content, r_s3.content)
        self.assertEqual(r_s3_cross.json()["reply"], EXPECTED_START_REPLY)
        self.assertEqual(self._all_contacts_count(conn, T1, ["member-5b2-a", "member-5b2-b"]), mc_before_2)
        self.assertEqual(self._all_suppressions_count(conn, T1, [PHONE_G2]), cs_before_2)

        # Live DB stays opted-out from cid-g5b-4 -> routine SMS STILL withheld.
        send_2 = self._draft_approve_and_send(conn, tenant_id=T1, space=s2, urgency="routine")
        self.assertEqual(send_2["deliveries"][("member-5b2-a", "sms")]["state"], "endpoint_suppressed")
        self.assertEqual(send_2["deliveries"][("member-5b2-b", "sms")]["state"], "endpoint_suppressed")
        self.assertEqual(send_2["sms"].endpoints, [])

        # Sequence 3: STOP ALL (cid-5, synthetic=true) -> START (cid-6) -> replay cid-5.
        s3 = "space-g5b-3"
        self._ensure_space(T1, s3, "Observer Hall 3")
        e3a, e3b = "member-5b3-a@example.edu", "member-5b3-b@example.edu"
        self._seed_membership(conn, T1, "member-5b3-a", s3)
        self._seed_membership(conn, T1, "member-5b3-b", s3)
        self._seed_contact(conn, T1, "member-5b3-a", "sms", PHONE_G3, opted_out=False)
        self._seed_contact(conn, T1, "member-5b3-b", "sms", PHONE_G3, opted_out=False)
        self._seed_contact(conn, T1, "member-5b3-a", "email", e3a, opted_out=False)
        self._seed_contact(conn, T1, "member-5b3-b", "email", e3b, opted_out=False)

        r_s5 = self._post_sms(PHONE_G3, "STOP ALL", carrier_message_id="cid-g5b-5")
        self.assertEqual(r_s5.json()["reply"], EXPECTED_STOP_ALL_REPLY)
        r_s6 = self._post_sms(PHONE_G3, "START", carrier_message_id="cid-g5b-6")
        self.assertEqual(r_s6.json()["reply"], EXPECTED_START_REPLY)

        r_s5_exact = self._post_sms(PHONE_G3, "STOP ALL", carrier_message_id="cid-g5b-5")
        r_s5_cross = self._post_sms(PHONE_G9, "probe stop all", carrier_message_id="cid-g5b-5")
        self.assertEqual(r_s5_exact.content, r_s5.content)
        self.assertEqual(r_s5_cross.content, r_s5.content)
        self.assertEqual(r_s5_cross.json()["reply"], EXPECTED_STOP_ALL_REPLY)

        # Cross-sender observer distinguishes STOP vs START vs STOP ALL solely from replaying cid.
        self.assertEqual(
            len({
                r_replay_cross.json()["reply"],
                r_s3_cross.json()["reply"],
                r_s5_cross.json()["reply"],
            }),
            3,
        )

        # Verify 0167 immutability trigger refuses active receipt DELETE/UPDATE by spine_app
        # and schema holds zero from_number column.
        with conn.cursor() as cur:
            cur.execute(
                "SELECT column_name FROM information_schema.columns "
                "WHERE table_schema = 'intake_meta' AND table_name = 'carrier_message_receipts' "
                "ORDER BY ordinal_position"
            )
            cols = [r[0] for r in cur.fetchall()]
        self.assertNotIn("from_number", cols)
        self.assertNotIn("endpoint", cols)
        with self.assertRaises(psycopg.errors.CheckViolation):
            with conn.cursor() as cur:
                cur.execute(
                    "DELETE FROM intake_meta.carrier_message_receipts "
                    "WHERE tenant_id = %s AND carrier_message_id = 'cid-g5b-1'",
                    (T1,),
                )

        # Live SMS stays opted-in (sends to both), while both emails stay opted-out.
        send_3 = self._draft_approve_and_send(
            conn, tenant_id=T1, space=s3, urgency="routine", include_email=True
        )
        self.assertEqual(send_3["deliveries"][("member-5b3-a", "sms")]["state"], "dispatched")
        self.assertEqual(send_3["deliveries"][("member-5b3-b", "sms")]["state"], "dispatched")
        self.assertEqual(send_3["deliveries"][("member-5b3-a", "email")]["state"], "endpoint_suppressed")
        self.assertEqual(send_3["deliveries"][("member-5b3-b", "email")]["state"], "endpoint_suppressed")
        self.assertEqual(send_3["sms"].endpoints, [PHONE_G3, PHONE_G3])
        self.assertEqual(send_3["email"].endpoints, [])

    def test_5c_member_and_operator_surfaces_across_shared_phone_consent_transitions(self) -> None:
        conn = self._app_conn_for(T1)
        space_shared = "space-g5c-shared"
        space_a_only = "space-g5c-aonly"
        self._ensure_space(T1, space_shared, "Center Hall 5C")
        self._ensure_space(T1, space_a_only, "Center Hall Solo Wing")
        self._seed_membership(conn, T1, "member-5c-a", space_shared)
        self._seed_membership(conn, T1, "member-5c-b", space_shared)
        self._seed_membership(conn, T1, "member-5c-a", space_a_only)
        self._seed_contact(conn, T1, "member-5c-a", "sms", PHONE_G7, opted_out=False, source="sis.contacts")
        self._seed_contact(conn, T1, "member-5c-b", "sms", PHONE_G7, opted_out=False, source="sis.contacts")

        # ── 1. Report receipt GET /r/{token} ──────────────────────────
        r_rep = self._post_sms(
            PHONE_G7, "corridor lamp out in north stairwell", carrier_message_id="cid-g5c-rep"
        )
        self.assertEqual(r_rep.status_code, 200, r_rep.text)
        with conn.cursor() as cur:
            cur.execute(
                "SELECT report_id::text, card_id::text FROM spine.reports "
                "WHERE tenant_id = %s AND reporter_ref = %s "
                "ORDER BY received_at DESC LIMIT 1",
                (T1, PHONE_G7),
            )
            rep_id, _rep_card = cur.fetchone()
        receipt_tok = receipt_door.token(T1, rep_id)
        r_receipt_before = self.client.get(f"/r/{receipt_tok}")
        self.assertEqual(r_receipt_before.status_code, 200)
        self.assertNotIn("member-5c-a", r_receipt_before.text)
        self.assertNotIn("member-5c-b", r_receipt_before.text)
        self.assertNotIn(PHONE_G7, r_receipt_before.text)

        # ── 2. Notice page GET /n/{token} (minted while eligible) ─────
        sent_pre = self._draft_approve_and_send(conn, tenant_id=T1, space=space_shared, urgency="routine")
        tok_a = sent_pre["deliveries"][("member-5c-a", "sms")]["page_token"]
        tok_b = sent_pre["deliveries"][("member-5c-b", "sms")]["page_token"]
        self.assertNotEqual(tok_a, tok_b)
        # Note: on the shared handset itself, 2 distinct SMS messages (2 distinct /n/{token} URLs) landed.
        self.assertEqual(len(sent_pre["sms"].sent), 2)
        n_a_before = self.client.get(f"/n/{tok_a}")
        n_b_before = self.client.get(f"/n/{tok_b}")
        self.assertEqual((n_a_before.status_code, n_b_before.status_code), (200, 200))
        for page in (n_a_before.text, n_b_before.text):
            self.assertNotIn("member-5c-a", page)
            self.assertNotIn("member-5c-b", page)
            self.assertNotIn(PHONE_G7, page)

        # ── 3. ride_back.askable (2-person snapshot vs 1-person snapshot) ──
        def _build_rb_card(target_space: str, memberships: list[tuple[str, str]]) -> str:
            with conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO spine.cards (tenant_id, base) VALUES (%s, 'triaged') "
                    "RETURNING card_id::text",
                    (T1,),
                )
                cid = cur.fetchone()[0]
                cur.execute(
                    "INSERT INTO spine.reports (tenant_id, card_id, source_channel, "
                    "reporter_ref, verification_tier, shield_level, content_text, "
                    "provenance, intake_priority, received_at) "
                    "VALUES (%s, %s, 'member_sms', %s, 'unverified', 'default', "
                    "'door latch sticking', %s, 'normal', %s)",
                    (T1, cid, PHONE_G7, json.dumps({"endpoint_matched": True}), ASSESS_NOW),
                )
            route_card(
                conn,
                tenant_id=T1,
                card_id=cid,
                issue_class="access.entrance",
                entities=[target_space],
                urgency="routine",
                calendar_window="business_hours",
                now=ASSESS_NOW,
            )
            with conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) "
                    "VALUES (%s, %s, 'claim.ratified', %s)",
                    (
                        T1,
                        cid,
                        json.dumps({
                            "issue_class": "access.entrance",
                            "entities": [target_space],
                            "urgency": "routine",
                            "safety_adjacent": False,
                            "ratification_reason": "fictional sweep ride-back fixture",
                            "_actor": {"type": "human", "ref": APPROVER_HANDLE},
                        }),
                    ),
                )
                traces = [{"reason_refs": [mid]} for _m, mid in memberships]
                cur.execute(
                    "INSERT INTO spine.impact_snapshots (tenant_id, card_id, criteria_version, "
                    "graph_release_ref, memberships_digest, threshold_versions, "
                    "recipient_count, inclusion_traces, harm_correction) "
                    "VALUES (%s, %s, 'criteria/v1', %s, %s, '{}', %s, %s, false)",
                    (T1, cid, RELEASE, b"\x00" * 32, len(memberships), json.dumps(traces)),
                )
            with self.su_conn.cursor() as su_cur:
                su_cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
                su_cur.execute(
                    "UPDATE spine.cards SET base = 'active', resolve = 'work_done', "
                    "protect = 'protect_complete' WHERE tenant_id = %s AND card_id = %s",
                    (T1, cid),
                )
            return cid

        with conn.cursor() as cur:
            cur.execute(
                "SELECT member_ref, membership_id::text FROM spine.memberships "
                "WHERE tenant_id = %s AND entity_ref = %s AND superseded_at IS NULL "
                "ORDER BY member_ref",
                (T1, space_shared),
            )
            shared_mids = cur.fetchall()
            cur.execute(
                "SELECT member_ref, membership_id::text FROM spine.memberships "
                "WHERE tenant_id = %s AND entity_ref = %s AND superseded_at IS NULL",
                (T1, space_a_only),
            )
            a_only_mids = cur.fetchall()

        rb_card_2p = _build_rb_card(space_shared, shared_mids)
        rb_card_1p = _build_rb_card(space_a_only, a_only_mids)

        with conn.cursor() as cur:
            self.assertEqual(
                ride_back.askable(cur, T1, rb_card_2p, at="approve"),
                (False, "people_beyond_the_reporter"),
            )
            self.assertEqual(ride_back.askable(cur, T1, rb_card_1p, at="approve"), (True, None))
            self.assertEqual(ride_back.askable(cur, T1, rb_card_1p, at="send"), (True, None))

        # ── 4. member_sign_in._check on 2-current-member shared phone (+ 1-current/1-departed contrast) ──
        def _check_sign_in(phone: str) -> tuple[str | None, str | None]:
            challenge_hash = hashlib.sha256(secrets.token_bytes(32)).digest()
            member_sign_in.request(
                conn, tenant_id=T1, challenge_hash=challenge_hash, endpoint=phone
            )
            with conn.transaction(), conn.cursor() as cur:
                cur.execute(
                    "SELECT state, challenge_hash, handle_mac, contact_ids, requested_at "
                    "FROM spine.member_sign_ins "
                    "WHERE tenant_id = %s AND challenge_hash = %s FOR UPDATE",
                    (T1, challenge_hash),
                )
                row = cur.fetchone()
                return member_sign_in._check(cur, T1, row)

        # Contrast phone +12015550178: 1 current member + 1 departed member in an isolated space
        # so space_shared stays strictly 2 members (member-5c-a and member-5c-b).
        space_contrast = "space-g5c-contrast"
        self._ensure_space(T1, space_contrast, "Center Hall Contrast Wing")
        self._seed_membership(
            conn, T1, "member-5c-curr", space_contrast, valid_from=MIRROR_BASE - timedelta(days=20)
        )
        self._seed_membership(
            conn,
            T1,
            "member-5c-dep",
            space_contrast,
            valid_from=MIRROR_BASE - timedelta(days=60),
            valid_to=MIRROR_BASE - timedelta(days=2),
        )
        self._seed_contact(
            conn,
            T1,
            "member-5c-dep",
            "sms",
            PHONE_G8,
            opted_out=False,
            source="sis.contacts",
            as_of=MIRROR_BASE - timedelta(days=10),
            mirrored_at=MIRROR_BASE - timedelta(days=10),
        )
        self._seed_contact(
            conn,
            T1,
            "member-5c-curr",
            "sms",
            PHONE_G8,
            opted_out=False,
            source="sis.contacts",
            as_of=MIRROR_BASE - timedelta(hours=1),
            mirrored_at=MIRROR_BASE,
        )

        # Pre-STOP checks:
        self.assertEqual(_check_sign_in(PHONE_G7), ("not_on_file", None))
        self.assertEqual(_check_sign_in(PHONE_G8), (None, PHONE_G8))

        # ── Apply STOP on shared PHONE_G7 (and contrast PHONE_G8) ─────
        self.assertEqual(
            self._post_sms(PHONE_G7, "STOP", carrier_message_id="cid-g5c-stop-7").status_code, 200
        )
        self.assertEqual(
            self._post_sms(PHONE_G8, "STOP", carrier_message_id="cid-g5c-stop-8").status_code, 200
        )

        # Receipt /r/{token} and notice page /n/{token} are unchanged and leak nothing about STOP.
        self.assertEqual(self.client.get(f"/r/{receipt_tok}").content, r_receipt_before.content)
        n_a_after_stop = self.client.get(f"/n/{tok_a}")
        self.assertEqual(n_a_after_stop.status_code, 200)
        self.assertNotIn("opted_out", n_a_after_stop.text)
        self.assertNotIn("member-5c-b", n_a_after_stop.text)

        # ride_back.askable after STOP: 2p stays people_beyond_the_reporter; 1p fails opted_out
        # at approve/send while answer/withdraw stay (True, None).
        with conn.cursor() as cur:
            self.assertEqual(
                ride_back.askable(cur, T1, rb_card_2p, at="approve"),
                (False, "people_beyond_the_reporter"),
            )
            self.assertEqual(ride_back.askable(cur, T1, rb_card_1p, at="approve"), (False, "opted_out"))
            self.assertEqual(ride_back.askable(cur, T1, rb_card_1p, at="send"), (False, "opted_out"))
            self.assertEqual(ride_back.askable(cur, T1, rb_card_1p, at="answer"), (True, None))
            self.assertEqual(ride_back.askable(cur, T1, rb_card_1p, at="withdraw"), (True, None))

        # member_sign_in._check after STOP:
        # 2-current-member PHONE_G7 STILL returns not_on_file (checked before suppression);
        # 1-current + 1-departed PHONE_G8 returns suppressed.
        self.assertEqual(_check_sign_in(PHONE_G7), ("not_on_file", None))
        self.assertEqual(_check_sign_in(PHONE_G8), ("suppressed", None))

        # ── 5. Operator console notices & ledger read surfaces ────────
        sent_stopped = self._draft_approve_and_send(conn, tenant_id=T1, space=space_shared, urgency="routine")
        fold_staging(conn, tenant_id=T1)

        op_cookie = session_mod.mint_token(self.approver_id, T1)
        self.client.cookies.set(session_mod.SESSION_COOKIE, op_cookie)
        self.addCleanup(self.client.cookies.clear)
        r_notices = self.client.get(f"/api/console/cards/{sent_stopped['card_id']}/notices")
        self.assertEqual(r_notices.status_code, 200, r_notices.text)
        notices_json = r_notices.json()
        self.assertEqual(len(notices_json["notices"]), 1)
        rungs = notices_json["notices"][0]["deliveries"]
        self.assertEqual(
            rungs,
            [{
                "channel": "sms",
                "state": "endpoint_suppressed",
                "count": 2,
                "honesty": "did_not_go",
                "claims_read": False,
                "why": "opted_out",
                "refused": None,
            }],
        )
        # Operator aggregate notice read carries zero member_ref, phone, or member_contacts.source.
        notices_raw = r_notices.text
        self.assertNotIn("member-5c-a", notices_raw)
        self.assertNotIn("member-5c-b", notices_raw)
        self.assertNotIn(PHONE_G7, notices_raw)
        self.assertNotIn("member_sms_stop", notices_raw)

        r_ledger = self.client.get(f"/api/console/cards/{sent_stopped['card_id']}/ledger")
        self.assertEqual(r_ledger.status_code, 200, r_ledger.text)
        sup_entries = [
            e for e in r_ledger.json()["entries"] if e["literal"] == "delivery.endpoint_suppressed"
        ]
        self.assertEqual(len(sup_entries), 2)
        for entry in sup_entries:
            self.assertEqual(entry["actor_kind"], "machine")
            self.assertEqual(entry["actor_ref"], "notify.send")
        self.assertNotIn("member-5c-a", r_ledger.text)
        self.assertNotIn("member-5c-b", r_ledger.text)

        # Raw persisted delivery_projections + event_staging record per-member opted_out (no source column).
        with conn.cursor() as cur:
            cur.execute(
                "SELECT recipient_ref, state, detail, endpoint FROM spine.delivery_projections "
                "WHERE tenant_id = %s AND notice_id = %s ORDER BY recipient_ref",
                (T1, sent_stopped["notice_id"]),
            )
            self.assertEqual(
                cur.fetchall(),
                [
                    ("member-5c-a", "endpoint_suppressed", "opted_out", PHONE_G7),
                    ("member-5c-b", "endpoint_suppressed", "opted_out", PHONE_G7),
                ],
            )
            cur.execute(
                "SELECT payload->>'member_ref', payload->>'channel', payload->>'why' "
                "FROM spine.event_staging "
                "WHERE tenant_id = %s AND card_id = %s AND literal = 'delivery.endpoint_suppressed' "
                "ORDER BY payload->>'member_ref'",
                (T1, sent_stopped["card_id"]),
            )
            self.assertEqual(
                cur.fetchall(),
                [
                    ("member-5c-a", "sms", "opted_out"),
                    ("member-5c-b", "sms", "opted_out"),
                ],
            )

        # ── Apply START on PHONE_G7 and PHONE_G8 ──────────────────────
        self.assertEqual(
            self._post_sms(PHONE_G7, "START", carrier_message_id="cid-g5c-start-7").status_code, 200
        )
        self.assertEqual(
            self._post_sms(PHONE_G8, "START", carrier_message_id="cid-g5c-start-8").status_code, 200
        )

        # Receipt /r/{token} still byte-identical; ride_back 1p flips back to (True, None).
        self.assertEqual(self.client.get(f"/r/{receipt_tok}").content, r_receipt_before.content)
        with conn.cursor() as cur:
            self.assertEqual(ride_back.askable(cur, T1, rb_card_1p, at="approve"), (True, None))
            self.assertEqual(ride_back.askable(cur, T1, rb_card_1p, at="send"), (True, None))
            self.assertEqual(
                ride_back.askable(cur, T1, rb_card_2p, at="approve"),
                (False, "people_beyond_the_reporter"),
            )

        # member_sign_in._check after START:
        # PHONE_G7 (2 current members) remains not_on_file;
        # PHONE_G8 (1 current member whose live row is now source='member_sms_start') ALSO
        # returns not_on_file because Ruling #504 requires a campus-originated live source.
        self.assertEqual(_check_sign_in(PHONE_G7), ("not_on_file", None))
        self.assertEqual(_check_sign_in(PHONE_G8), ("not_on_file", None))

        # Apply STOP ALL on PHONE_G7: /r/{token} and /n/{token} stay invariant (zero leakage).
        self.assertEqual(
            self._post_sms(PHONE_G7, "STOP ALL", carrier_message_id="cid-g5c-stopall-7").status_code,
            200,
        )
        self.assertEqual(self.client.get(f"/r/{receipt_tok}").content, r_receipt_before.content)
        n_b_after_sa = self.client.get(f"/n/{tok_b}")
        self.assertEqual(n_b_after_sa.status_code, 200)
        self.assertNotIn("member-5c-a", n_b_after_sa.text)
        self.assertNotIn("member-5c-b", n_b_after_sa.text)
        self.assertNotIn("opted_out", n_b_after_sa.text)
        self.assertNotIn(PHONE_G7, n_b_after_sa.text)


class TestGroup6EmergencyStrictlySeparate(_SharedPhonePgBase):
    """Group 6: Q-38 emergency override, R1 `harm_correction` veto + restore-reach, and inbound harm reports."""

    def _run_emergency_and_confession_matrix(
        self,
        conn,
        *,
        phone: str,
        space: str,
        member_a: str,
        member_b: str,
        email_a: str,
        email_b: str,
        command: str,
        cid: str,
    ) -> None:
        self._ensure_space(T1, space, f"Safety Hall {command.replace(' ', '')}")
        self._seed_membership(conn, T1, member_a, space)
        self._seed_membership(conn, T1, member_b, space)
        self._seed_contact(conn, T1, member_a, "sms", phone, opted_out=False)
        self._seed_contact(conn, T1, member_b, "sms", phone, opted_out=False)
        self._seed_contact(conn, T1, member_a, "email", email_a, opted_out=False)
        self._seed_contact(conn, T1, member_b, "email", email_b, opted_out=False)

        # First draft & approve a baseline harming notice before stopping consent (for R1 confession).
        harming = self._draft_approve_and_send(conn, tenant_id=T1, space=space, urgency="routine")
        fold_staging(conn, tenant_id=T1)
        with conn.cursor() as cur:
            cur.execute(
                "SELECT event_id::text FROM spine.events "
                "WHERE tenant_id = %s AND card_id = %s AND literal = 'notice.approved' "
                "ORDER BY recorded_at DESC LIMIT 1",
                (T1, harming["card_id"]),
            )
            approved_event_id = cur.fetchone()[0]

        # Apply STOP or STOP ALL on shared phone.
        r_cmd = self._post_sms(phone, command, carrier_message_id=cid)
        self.assertEqual(r_cmd.status_code, 200, r_cmd.text)

        # 1. Q-38 emergency classes STILL SEND through STOP and STOP ALL for BOTH A and B.
        for label, urg, saf in (
            ("urgent", "urgent", False),
            ("critical", "critical", False),
            ("safety_adjacent", "routine", True),
        ):
            with self.subTest(command=command, q38_class=label):
                em = self._draft_approve_and_send(
                    conn,
                    tenant_id=T1,
                    space=space,
                    urgency=urg,
                    safety_adjacent=saf,
                    include_email=True,
                )
                for m in (member_a, member_b):
                    self.assertEqual(em["deliveries"][(m, "sms")]["state"], "dispatched")
                    self.assertEqual(em["deliveries"][(m, "email")]["state"], "dispatched")
                self.assertEqual(em["sms"].endpoints, [phone, phone])
                self.assertEqual(sorted(em["email"].endpoints), [email_a, email_b])

        # 2. R1 harm_correction veto: STILL withholds (opted_out) and opens last-inch restore-reach tasks.
        is_harm = issue_correction(
            conn,
            tenant_id=T1,
            card_id=harming["card_id"],
            corrects_event_id=approved_event_id,
            reason="fictional guidance correction naming both sharers",
            actor_ref=APPROVER_HANDLE,
            harmed_recipients=[member_a, member_b],
            corrects_notice_id=harming["notice_id"],
        )
        self.assertTrue(is_harm)
        fold_staging(conn, tenant_id=T1)
        with conn.cursor() as cur:
            cur.execute(
                "SELECT event_id::text FROM spine.events "
                "WHERE tenant_id = %s AND card_id = %s AND literal = 'correction.issued' "
                "ORDER BY recorded_at DESC LIMIT 1",
                (T1, harming["card_id"]),
            )
            correction_event_id = cur.fetchone()[0]
            cur.execute("SELECT clock_timestamp() + interval '2 days'")
            conf_expiry = cur.fetchone()[0]

        conf_notice_id = authorize_confession_send(
            conn,
            tenant_id=T1,
            card_id=harming["card_id"],
            correction_event_id=correction_event_id,
            expiry=conf_expiry,
            authorizer={"operator_id": self.authorizer_id, "handle": AUTHORIZER_HANDLE},
        )
        with conn.cursor() as cur:
            cur.execute(
                "SELECT outbox_id::text FROM spine.outbox "
                "WHERE tenant_id = %s AND side_effect_type = 'notice.dispatch' "
                "AND payload_ref->>'notice_id' = %s",
                (T1, conf_notice_id),
            )
            conf_outbox_id = cur.fetchone()[0]

        conf_sms, conf_mail = _LocalFakeSmsReceiver(), _LocalFakeEmailReceiver()
        run_send(
            conn,
            tenant_id=T1,
            outbox_id=conf_outbox_id,
            claimant=f"w-conf-{uuid.uuid4().hex[:8]}",
            adapter=conf_sms,
            email_adapter=conf_mail,
            send_clock=SEND_CLOCK,
        )
        # SMS is withheld opted_out for BOTH A & B after both STOP and STOP ALL.
        self.assertEqual(conf_sms.endpoints, [])
        with conn.cursor() as cur:
            cur.execute(
                "SELECT recipient_ref, channel, state, detail FROM spine.delivery_projections "
                "WHERE tenant_id = %s AND notice_id = %s ORDER BY recipient_ref, channel",
                (T1, conf_notice_id),
            )
            rows = {(m, ch): (st, det) for m, ch, st, det in cur.fetchall()}
        self.assertEqual(rows[(member_a, "sms")], ("endpoint_suppressed", "opted_out"))
        self.assertEqual(rows[(member_b, "sms")], ("endpoint_suppressed", "opted_out"))
        if command == "STOP ALL":
            self.assertEqual(conf_mail.endpoints, [])
            self.assertEqual(rows[(member_a, "email")], ("endpoint_suppressed", "opted_out"))
            self.assertEqual(rows[(member_b, "email")], ("endpoint_suppressed", "opted_out"))
        else:
            # After SMS-only STOP, email was never opted out, so confession email dispatches
            # while SMS is withheld opted_out (and restore-reach still opens because dispatched < reached).
            self.assertEqual(sorted(conf_mail.endpoints), [email_a, email_b])
            self.assertEqual(rows[(member_a, "email")][0], "dispatched")
            self.assertEqual(rows[(member_b, "email")][0], "dispatched")

        # Last-inch restore-reach opens tasks for BOTH A and B.
        opened = {
            item["member_ref"]: item
            for item in open_restore_reach_tasks(conn, tenant_id=T1, notice_id=conf_notice_id)
        }
        self.assertEqual(set(opened), {member_a, member_b})
        for m in (member_a, member_b):
            self.assertEqual(opened[m]["reason"], "endpoint_suppressed")
            self.assertTrue(opened[m]["opened"])
        with conn.cursor() as cur:
            cur.execute(
                "SELECT member_ref, reason, resolved_at FROM spine.restore_reach_tasks "
                "WHERE tenant_id = %s AND notice_id = %s ORDER BY member_ref",
                (T1, conf_notice_id),
            )
            self.assertEqual(
                cur.fetchall(),
                [
                    (member_a, "endpoint_suppressed", None),
                    (member_b, "endpoint_suppressed", None),
                ],
            )

    def test_6a_q38_emergency_sends_and_r1_harm_correction_withholds_after_stop_and_stop_all(self) -> None:
        conn = self._app_conn_for(T1)
        self._run_emergency_and_confession_matrix(
            conn,
            phone=PHONE_G1,
            space="space-g6-stop",
            member_a="member-6s-a",
            member_b="member-6s-b",
            email_a="member-6s-a@example.edu",
            email_b="member-6s-b@example.edu",
            command="STOP",
            cid="cid-g6-stop",
        )
        self._run_emergency_and_confession_matrix(
            conn,
            phone=PHONE_G3,
            space="space-g6-stop-all",
            member_a="member-6sa-a",
            member_b="member-6sa-b",
            email_a="member-6sa-a@example.edu",
            email_b="member-6sa-b@example.edu",
            command="STOP ALL",
            cid="cid-g6-stop-all",
        )

    def test_6b_inbound_emergency_texts_with_stop_words_stay_held_reports_zero_consent_mutation(self) -> None:
        conn = self._app_conn_for(T1)
        self._seed_contact(conn, T1, "member-6b-a", "sms", PHONE_G2, opted_out=False)
        self._seed_contact(conn, T1, "member-6b-b", "sms", PHONE_G2, opted_out=False)
        self._seed_contact(conn, T1, "member-6b-a", "email", "member-6b-a@example.edu", opted_out=False)
        self._seed_contact(conn, T1, "member-6b-b", "email", "member-6b-b@example.edu", opted_out=False)

        before_contacts = self._live_contacts(conn, T1, ["member-6b-a", "member-6b-b"])
        before_count = self._all_contacts_count(conn, T1, ["member-6b-a", "member-6b-b"])

        emergency_bodies = (
            ("cid-g6b-1", "STOP fire in the basement"),
            ("cid-g6b-2", "STOP ALL\nthere is smoke in room 12"),
            ("cid-g6b-3", "911 STOP"),
            ("cid-g6b-4", "911 STOP ALL"),
            ("cid-g6b-5", "STOP someone is bleeding in the stairwell"),
        )
        for cid, body in emergency_bodies:
            with self.subTest(body=body):
                resp = self._post_sms(PHONE_G2, body, carrier_message_id=cid)
                self.assertEqual(resp.status_code, 200, resp.text)
                data = resp.json()
                self.assertIn(data["disposition"], ("admitted", "queued"))
                self.assertIs(data["emergency_redirect"], True)
                self.assertIn("911", data["reply"])
                self.assertNotIn("DRAFT", data["reply"])

        # Zero consent mutation in member_contacts or channel_suppressions.
        self.assertEqual(self._live_contacts(conn, T1, ["member-6b-a", "member-6b-b"]), before_contacts)
        self.assertEqual(self._all_contacts_count(conn, T1, ["member-6b-a", "member-6b-b"]), before_count)
        self.assertEqual(
            self._live_suppressions(
                conn, T1, [PHONE_G2, "member-6b-a@example.edu", "member-6b-b@example.edu"]
            ),
            {},
        )
        # All 5 texts landed as reports (or overflow) with emergency overlay engaged on admitted cards.
        with conn.cursor() as cur:
            cur.execute(
                "SELECT (SELECT count(*) FROM spine.reports WHERE tenant_id = %s AND reporter_ref = %s) "
                "+ (SELECT count(*) FROM spine.intake_overflow WHERE tenant_id = %s "
                "AND payload->>'reporter_ref' = %s)",
                (T1, PHONE_G2, T1, PHONE_G2),
            )
            self.assertEqual(cur.fetchone()[0], len(emergency_bodies))
            cur.execute(
                "SELECT DISTINCT c.overlay FROM spine.reports r "
                "JOIN spine.cards c ON c.tenant_id = r.tenant_id AND c.card_id = r.card_id "
                "WHERE r.tenant_id = %s AND r.reporter_ref = %s",
                (T1, PHONE_G2),
            )
            overlays = [row[0] for row in cur.fetchall()]
            self.assertTrue(overlays)
            self.assertEqual(overlays, ["engaged"])


if __name__ == "__main__":
    unittest.main()
