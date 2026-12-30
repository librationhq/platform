"""Independent live-PG18 witness test for #637 and #486 through the on-call desk.

Clean public main baseline: 74ccd741 (tree fdf5314a).
Isolated PG18 worker ID: SPINE_TEST_WORKER=5847 (port 11348).

Exercises all four scenarios end to end against live PostgreSQL 18 under direct
unprivileged `spine_app` login (`current_user='spine_app'`,
`session_user='spine_app'`, `rolsuper=False`, `rolbypassrls=False`,
`FORCE ROW LEVEL SECURITY` enforced), real FastAPI HTTP doors, real
`worker.beat`, in-process `LocalFakeReceiver` / `LocalFakeMail` (`wire="fake"`),
and authorized on-call desk HTTP reads (`/api/console/queue`,
`/api/console/emergency-handoffs`, `/api/console/dispatch`):

  1. Baseline Control: two separate carrier references on the same fictional
     phone (calm `ref_1` then fresh SOS `ref_2`), verified across HTTP reply,
     DB state, `worker.beat` + `LocalFakeReceiver` (1 local page, 0
     `LocalFakeMail`), all three authorized on-call desk reads, and subsequent
     repeats of `ref_2`, `ref_1`, and `ref_2` inside the retention window
     before ack timeout (preserving replies and that single duty with zero
     duplicate cards, handoffs, or pages).
  2. (A) Exact Retry Guarantees: identical carrier reference + identical
     message across `carrier_message_id` / `MessageSid` / `message_sid`
     aliases, real PG18 concurrent retry serialization (`pg_advisory_xact_lock`),
     consent retry + delayed stale `STOP` after newer `START`, and
     data-minimization / retention schedule limits on
     `intake_meta.carrier_message_receipts`.
  3. (B) Verified Different Message Reusing the Same Carrier Reference
     (Counterfactual):
       - B1: Calm report (`ref_1`) then fresh SOS reusing `ref_1` (same phone)
       - B2: Urgent-A (`ref_u`) then different Urgent-B reusing `ref_u` (same phone)
       - B3: Different sender reusing `ref_x` (Sender 1 `STOP` then Sender 2 `SOS`)
       - B4: Calm report (`ref_c`) then `STOP` consent reusing `ref_c` (same phone)
     Verifies across immediate HTTP response, `spine.reports`, `spine.cards`,
     `spine.emergency_handoffs`, `spine.pages`, `spine.page_delivery_attempts`,
     `intake_meta.carrier_message_receipts`, `worker.beat` beat 1 and beat 2,
     `LocalFakeReceiver` / `LocalFakeMail`, and authorized on-call desk reads.
  4. (C) Indeterminate / Unverifiable Reference:
       - (i) Absent/omitted and explicit `null` carrier reference
       - (ii) Invalid/empty/whitespace/overlong/control/bidi/non-string/
         duplicate-alias carrier reference validation boundary (plus 256-char
         valid ceiling)
       - (iii) Expired (un-swept) and swept (`sweep_expired_carrier_receipts`)
         idempotency row past retention TTL
       - (iv) Legacy/unfingerprinted recorded outcome row (exact 10-column
         `0167` schema with zero message digest or sender comparison basis)

Strictly fictional data only (Meridian Ridge synthetic campus clones,
`@example.edu`, dialable fictional NANP area-201 `555-0100`..`555-0199`
numbers, in-process fakes with `wire="fake"`, zero live destinations).
"""
from __future__ import annotations

import os

# Must be set BEFORE importing any `packages.spine` module so `db_util` binds
# container `spine-intake-test-pg-5847` on port 5501 + 5847 = 11348.
os.environ.setdefault("SPINE_TEST_WORKER", "5847")

import contextlib  # noqa: E402
import json  # noqa: E402
import pathlib  # noqa: E402
import sys  # noqa: E402
import threading  # noqa: E402
import unittest  # noqa: E402
from datetime import datetime, timezone  # noqa: E402
from unittest.mock import patch  # noqa: E402
from uuid import uuid4  # noqa: E402

REPO = pathlib.Path(__file__).resolve().parents[3]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

import psycopg  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from packages.spine import page_delivery, worker  # noqa: E402
from packages.spine.api import app as api  # noqa: E402
from packages.spine.intake import carrier_idempotency  # noqa: E402
from packages.spine.notify.provider import SendRefused  # noqa: E402
from packages.spine.notify.twilio_shape import is_dialable_fictional_number  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

SEED_TENANT = db_util.TENANT
APP_PW = "fictional-sweep-637-486-app-pw"
SESSION_SECRET = "fictional-sweep-637-486-session-secret"
OP_PW = "fictional-meridian-oncall-pw"
DESK_HANDLE = "oncall-desk"
PRIMARY_HANDLE = "oncall-primary"
NOW = datetime(2026, 12, 30, 6, 0, 0, tzinfo=timezone.utc)

# Dialable fictional NANP numbers (area 201, 555-0100..0199, no separators).
PHONE_CTRL = "+12015550111"
PHONE_A_ALIAS = "+12015550112"
PHONE_A_CONC = "+12015550113"
PHONE_A_CONSENT = "+12015550114"
PHONE_A_POLICY = "+12015550115"
PHONE_B1 = "+12015550121"
PHONE_B2 = "+12015550122"
PHONE_B3_S1 = "+12015550123"
PHONE_B3_S2 = "+12015550124"
PHONE_B3_S3 = "+12015550126"
PHONE_B3_S4 = "+12015550127"
PHONE_B4 = "+12015550125"
PHONE_C_ABSENT = "+12015550131"
PHONE_C_VALID = "+12015550132"
PHONE_C_TTL = "+12015550133"
PHONE_C_UNFP = "+12015550134"
PHONE_RLS_A = "+12015550135"
PHONE_RLS_B = "+12015550136"

ROSTER_EP_CTRL = "+12015550191"
ROSTER_EP_A = "+12015550192"
ROSTER_EP_B = "+12015550193"
ROSTER_EP_C = "+12015550194"


class LocalFakeReceiver:
    """In-process SMS receiver fake (`wire="fake"`, fictional endpoints only)."""

    wire = "fake"
    fictional_only = True

    def __init__(self) -> None:
        self.sent: list[dict[str, str]] = []

    def send(self, *, endpoint: str, body: str, client_ref: str) -> str:
        if not is_dialable_fictional_number(endpoint):
            raise SendRefused("endpoint outside dialable fictional register")
        self.sent.append(
            {"endpoint": endpoint, "body": body, "client_ref": client_ref}
        )
        return f"SM-{client_ref[:8]}"


class LocalFakeMail:
    """In-process email receiver fake (`wire="fake"`, fictional domains only)."""

    wire = "fake"
    fictional_only = True

    def __init__(self) -> None:
        self.sent: list[dict[str, str]] = []

    def send(
        self, *, endpoint: str, subject: str, body: str, client_ref: str
    ) -> str:
        if not endpoint.lower().endswith("@example.edu"):
            raise SendRefused("email outside fictional domain")
        self.sent.append(
            {
                "endpoint": endpoint,
                "subject": subject,
                "body": body,
                "client_ref": client_ref,
            }
        )
        return f"EM-{client_ref[:8]}"


class Sweep637486SmsOnCallLivePgTest(unittest.TestCase):
    """Live PG18 + direct `spine_app` + `worker.beat` + on-call desk witnesses."""

    @classmethod
    def setUpClass(cls) -> None:
        assert db_util.WORKER == 5847, (
            f"expected SPINE_TEST_WORKER=5847, got {db_util.WORKER}"
        )
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.admin = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.admin.close)
        with cls.admin.cursor() as cur:
            cur.execute(
                f"ALTER ROLE spine_app LOGIN PASSWORD '{APP_PW}'"
            )
        cls.addClassCleanup(cls._revoke_app_login)
        cls.app_dsn = (
            f"postgresql://spine_app:{APP_PW}@127.0.0.1:{db_util.PORT}/postgres"
        )

    @classmethod
    def _revoke_app_login(cls) -> None:
        with cls.admin.cursor() as cur:
            cur.execute("ALTER ROLE spine_app NOLOGIN PASSWORD NULL")

    def _app_conn(self, tenant_id: str | None) -> psycopg.Connection:
        """Open a direct unprivileged `spine_app` connection and assert role posture."""
        conn = psycopg.connect(self.app_dsn, autocommit=True)
        self.addCleanup(conn.close)
        with conn.cursor() as cur:
            cur.execute(
                "SELECT current_user, session_user, r.rolsuper, r.rolbypassrls "
                "FROM pg_roles r WHERE r.rolname = current_user"
            )
            who = cur.fetchone()
            self.assertEqual(who, ("spine_app", "spine_app", False, False))
            if tenant_id is not None:
                cur.execute(
                    "SELECT set_config('app.tenant_id', %s, false)", (tenant_id,)
                )
        return conn

    def _new_fictional_campus(self, label: str) -> str:
        """Provision a fresh isolated synthetic Meridian Ridge campus clone."""
        tenant_id = str(uuid4())
        suffix = uuid4().hex[:10]
        slug = f"meridian-ridge-{label}-{suffix}"
        with self.admin.cursor() as cur:
            cur.execute(
                "SELECT set_config('app.tenant_id', %s, false)", (tenant_id,)
            )
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                "VALUES (%s, %s, %s, true)",
                (tenant_id, slug, f"Meridian Ridge {label} (fictional)"),
            )
            # Copy immutable migration-seeded graph rows from Meridian Ridge seed.
            for table in ("graph_releases", "graph_nodes", "graph_edges"):
                cols = [
                    row[0]
                    for row in cur.execute(
                        "SELECT a.attname FROM pg_attribute a "
                        "JOIN pg_class c ON c.oid = a.attrelid "
                        "WHERE c.relnamespace = 'spine'::regnamespace "
                        "  AND c.relname = %s AND a.attnum > 0 "
                        "  AND NOT a.attisdropped AND a.attgenerated = '' "
                        "ORDER BY a.attnum",
                        (table,),
                    ).fetchall()
                ]
                col_list = ", ".join(f'"{c}"' for c in cols)
                select_list = ", ".join(
                    "%s::uuid" if c == "tenant_id" else f'g."{c}"' for c in cols
                )
                cur.execute(
                    f"INSERT INTO spine.{table} ({col_list}) "
                    f"SELECT {select_list} FROM spine.{table} g "
                    f"WHERE g.tenant_id = %s",
                    (tenant_id, SEED_TENANT),
                )
                self.assertGreater(cur.rowcount, 0, table)
            for handle, display in (
                (DESK_HANDLE, "Meridian On-Call Desk (fictional)"),
                (PRIMARY_HANDLE, "Meridian On-Call Primary (fictional)"),
            ):
                cur.execute(
                    "INSERT INTO spine.operators "
                    "(tenant_id, handle, display_name, password_hash, active) "
                    "VALUES (%s, %s, %s, crypt(%s, gen_salt('bf')), true)",
                    (tenant_id, handle, display, OP_PW),
                )
        return tenant_id

    @contextlib.contextmanager
    def _campus_runtime(self, tenant_id: str, *, roster_endpoint: str | None = None):
        """Bind `SPINE_DATABASE_URL` to direct `spine_app` login + `TestClient`,
        authenticate the on-call desk seat, and optionally configure the on-call
        roster via `PUT /api/console/oncall/roster`."""
        env_patch = patch.dict(
            os.environ,
            {
                "SPINE_DATABASE_URL": self.app_dsn,
                "SPINE_TENANT_ID": tenant_id,
                "SPINE_SESSION_SECRET": SESSION_SECRET,
            },
        )
        with env_patch:
            client = TestClient(api.app, raise_server_exceptions=False)
            try:
                app_conn = self._app_conn(tenant_id)
                login = client.post(
                    "/api/console/session/login",
                    json={"handle": DESK_HANDLE, "password": OP_PW},
                )
                self.assertEqual(login.status_code, 200, login.text)
                who = client.get("/api/console/session/whoami")
                self.assertEqual(who.status_code, 200, who.text)
                self.assertEqual(who.json()["handle"], DESK_HANDLE)
                if roster_endpoint is not None:
                    put_roster = client.put(
                        "/api/console/oncall/roster",
                        json={
                            "primary_ref": PRIMARY_HANDLE,
                            "primary_endpoint": roster_endpoint,
                        },
                    )
                    self.assertEqual(put_roster.status_code, 200, put_roster.text)
                yield client, app_conn
            finally:
                client.close()

    def _post_sms(
        self,
        client: TestClient,
        *,
        from_number: str,
        body: str,
        ref_field: str | None = "carrier_message_id",
        ref_value: object = None,
        extra: dict[str, object] | None = None,
    ):
        payload: dict[str, object] = {"from_number": from_number, "body": body}
        if ref_field is not None and ref_value is not None:
            payload[ref_field] = ref_value
        if extra:
            payload.update(extra)
        return client.post("/webhooks/sms/inbound", json=payload)

    def _run_beat(
        self,
        app_conn: psycopg.Connection,
        tenant_id: str,
        receiver: LocalFakeReceiver,
        mailer: LocalFakeMail,
    ) -> dict:
        out = worker.beat(
            app_conn,
            tenant_id=tenant_id,
            adapter=receiver,
            email_adapter=mailer,
            now=NOW,
            claimant="sweep-637-486-worker",
        )
        self.assertEqual(out["errors"], {}, out["errors"])
        return out

    def _read_oncall_desk(self, client: TestClient) -> dict[str, dict]:
        q = client.get("/api/console/queue")
        self.assertEqual(q.status_code, 200, q.text)
        h = client.get("/api/console/emergency-handoffs")
        self.assertEqual(h.status_code, 200, h.text)
        d = client.get("/api/console/dispatch")
        self.assertEqual(d.status_code, 200, d.text)
        return {
            "queue": q.json(),
            "emergency_handoffs": h.json(),
            "dispatch": d.json(),
        }

    def _db_counts(self, app_conn: psycopg.Connection, tenant_id: str) -> dict[str, int]:
        with app_conn.cursor() as cur:
            return {
                "reports": cur.execute(
                    "SELECT count(*) FROM spine.reports WHERE tenant_id = %s",
                    (tenant_id,),
                ).fetchone()[0],
                "cards": cur.execute(
                    "SELECT count(*) FROM spine.cards WHERE tenant_id = %s",
                    (tenant_id,),
                ).fetchone()[0],
                "engaged_cards": cur.execute(
                    "SELECT count(*) FROM spine.cards "
                    "WHERE tenant_id = %s AND overlay = 'engaged'",
                    (tenant_id,),
                ).fetchone()[0],
                "emergency_handoffs": cur.execute(
                    "SELECT count(*) FROM spine.emergency_handoffs "
                    "WHERE tenant_id = %s",
                    (tenant_id,),
                ).fetchone()[0],
                "pages": cur.execute(
                    "SELECT count(*) FROM spine.pages WHERE tenant_id = %s",
                    (tenant_id,),
                ).fetchone()[0],
                "page_attempts": cur.execute(
                    "SELECT count(*) FROM spine.page_delivery_attempts "
                    "WHERE tenant_id = %s",
                    (tenant_id,),
                ).fetchone()[0],
                "carrier_receipts": cur.execute(
                    "SELECT count(*) FROM intake_meta.carrier_message_receipts "
                    "WHERE tenant_id = %s",
                    (tenant_id,),
                ).fetchone()[0],
            }

    # ── 0. Direct spine_app posture, FORCE RLS, and 0167 schema/guards ───

    def test_00_direct_spine_app_login_force_rls_and_0167_schema(self) -> None:
        tenant_a = self._new_fictional_campus("rls-a")
        tenant_b = self._new_fictional_campus("rls-b")

        conn_a = self._app_conn(tenant_a)
        with conn_a.cursor() as cur:
            # Verify FORCE ROW LEVEL SECURITY on all investigated tables.
            checked_tables = (
                ("intake_meta", "carrier_message_receipts"),
                ("spine", "reports"),
                ("spine", "cards"),
                ("spine", "emergency_handoffs"),
                ("spine", "pages"),
                ("spine", "page_delivery_attempts"),
                ("spine", "retention_policies"),
                ("spine", "member_contacts"),
            )
            for schema, table in checked_tables:
                rls = cur.execute(
                    "SELECT c.relrowsecurity, c.relforcerowsecurity "
                    "FROM pg_class c "
                    "JOIN pg_namespace n ON n.oid = c.relnamespace "
                    "WHERE n.nspname = %s AND c.relname = %s",
                    (schema, table),
                ).fetchone()
                self.assertEqual(
                    rls, (True, True), f"FORCE RLS missing on {schema}.{table}"
                )

            # Inspect exact columns of intake_meta.carrier_message_receipts.
            cols = [
                row[0]
                for row in cur.execute(
                    "SELECT a.attname FROM pg_attribute a "
                    "JOIN pg_class c ON c.oid = a.attrelid "
                    "JOIN pg_namespace n ON n.oid = c.relnamespace "
                    "WHERE n.nspname = 'intake_meta' "
                    "  AND c.relname = 'carrier_message_receipts' "
                    "  AND a.attnum > 0 AND NOT a.attisdropped "
                    "ORDER BY a.attnum"
                ).fetchall()
            ]
            self.assertEqual(
                cols,
                [
                    "tenant_id",
                    "channel",
                    "carrier_message_id",
                    "status_code",
                    "disposition",
                    "reply_text",
                    "emergency_redirect",
                    "received_at",
                    "expires_at",
                    "policy_ref",
                ],
            )
            pk_def = cur.execute(
                "SELECT pg_get_constraintdef(con.oid) "
                "FROM pg_constraint con "
                "JOIN pg_class c ON c.oid = con.conrelid "
                "JOIN pg_namespace n ON n.oid = c.relnamespace "
                "WHERE n.nspname = 'intake_meta' "
                "  AND c.relname = 'carrier_message_receipts' "
                "  AND con.contype = 'p'"
            ).fetchone()[0]
            self.assertEqual(
                pk_def,
                "PRIMARY KEY (tenant_id, channel, carrier_message_id)",
            )

        # Write a receipt on Campus A via the live webhook under spine_app.
        shared_ref = "SM-rls-shared-001"
        with self._campus_runtime(tenant_a) as (client_a, _):
            r_a = self._post_sms(
                client_a,
                from_number=PHONE_RLS_A,
                body="Meridian Ridge campus A porch lamp is dim.",
                ref_value=shared_ref,
            )
            self.assertEqual(r_a.status_code, 200, r_a.text)
            self.assertFalse(r_a.json()["emergency_redirect"])

        # Campus B under spine_app sees 0 rows from Campus A (FORCE RLS) and
        # admits an SOS carrying the exact same carrier_message_id cleanly.
        conn_b = self._app_conn(tenant_b)
        with conn_b.cursor() as cur:
            self.assertEqual(
                cur.execute(
                    "SELECT count(*) FROM intake_meta.carrier_message_receipts"
                ).fetchone()[0],
                0,
            )
        with self._campus_runtime(tenant_b) as (client_b, _):
            r_b = self._post_sms(
                client_b,
                from_number=PHONE_RLS_B,
                body="SOS smoke in Meridian Ridge campus B hallway",
                ref_value=shared_ref,
            )
            self.assertEqual(r_b.status_code, 200, r_b.text)
            self.assertTrue(r_b.json()["emergency_redirect"])

        # Non-superuser spine_app cannot UPDATE or DELETE an active row or
        # INSERT a pre-expired row (0167 ENABLE ALWAYS trigger guard).
        with conn_a.cursor() as cur:
            with self.assertRaises(psycopg.errors.CheckViolation):
                cur.execute(
                    "UPDATE intake_meta.carrier_message_receipts "
                    "SET emergency_redirect = true "
                    "WHERE tenant_id = %s AND carrier_message_id = %s",
                    (tenant_a, shared_ref),
                )
            with self.assertRaises(psycopg.errors.CheckViolation):
                cur.execute(
                    "DELETE FROM intake_meta.carrier_message_receipts "
                    "WHERE tenant_id = %s AND carrier_message_id = %s",
                    (tenant_a, shared_ref),
                )
            with self.assertRaises(psycopg.errors.CheckViolation):
                cur.execute(
                    "INSERT INTO intake_meta.carrier_message_receipts "
                    "(tenant_id, channel, carrier_message_id, status_code, "
                    "disposition, reply_text, emergency_redirect, received_at, expires_at) "
                    "VALUES (%s, 'member_sms', 'SM-pre-expired', 200, 'admitted', "
                    "'Your report was received.', false, "
                    "clock_timestamp() - interval '2 hours', "
                    "clock_timestamp() - interval '1 hour')",
                    (tenant_a,),
                )

    # ── 1. Baseline Control: two separate carrier references ─────────────

    def test_01_baseline_control_two_separate_refs_and_window_repeats(self) -> None:
        tenant = self._new_fictional_campus("baseline")
        receiver = LocalFakeReceiver()
        mailer = LocalFakeMail()
        calm_ref = "SM-ctrl-calm-001"
        sos_ref = "SM-ctrl-sos-002"
        calm_body = "The stairwell light in Meridian Ridge Hall B is flickering."
        sos_body = "SOS — smoke filling Meridian Ridge North Lab corridor"

        with self._campus_runtime(tenant, roster_endpoint=ROSTER_EP_CTRL) as (
            client,
            app_conn,
        ):
            r_calm = self._post_sms(
                client, from_number=PHONE_CTRL, body=calm_body, ref_value=calm_ref
            )
            self.assertEqual(r_calm.status_code, 200, r_calm.text)
            calm_json = r_calm.json()
            self.assertEqual(
                calm_json,
                {
                    "reply": "Your report was received. " + api.SMS_SAFETY_LINE,
                    "disposition": "admitted",
                    "emergency_redirect": False,
                },
            )

            r_sos = self._post_sms(
                client, from_number=PHONE_CTRL, body=sos_body, ref_value=sos_ref
            )
            self.assertEqual(r_sos.status_code, 200, r_sos.text)
            sos_json = r_sos.json()
            self.assertEqual(
                sos_json,
                {
                    "reply": api.SMS_EMERGENCY_REDIRECT
                    + " Your report was received.",
                    "disposition": "admitted",
                    "emergency_redirect": True,
                },
            )

            # Beat 1 discovers the SMS-only engaged card, records 1 seam page,
            # and delivers 1 local fake SMS page (0 LocalFakeMail).
            beat1 = self._run_beat(app_conn, tenant, receiver, mailer)
            self.assertEqual(beat1["emergency_handoff"]["discovered"], 1)
            self.assertEqual(beat1["emergency_handoff"]["pages"]["sent"], 1)
            self.assertEqual(beat1["page_delivery"]["sent"], 1)
            self.assertEqual(beat1["page_delivery"]["accepted"], 1)
            self.assertEqual(len(receiver.sent), 1)
            self.assertEqual(len(mailer.sent), 0)

            counts_b1 = self._db_counts(app_conn, tenant)
            self.assertEqual(
                counts_b1,
                {
                    "reports": 2,
                    "cards": 2,
                    "engaged_cards": 1,
                    "emergency_handoffs": 1,
                    "pages": 1,
                    "page_attempts": 1,
                    "carrier_receipts": 2,
                },
            )

            # Verify authorized on-call desk visibility across all 3 endpoints.
            desk1 = self._read_oncall_desk(client)
            q_rows = desk1["queue"]["rows"]
            self.assertEqual(len(q_rows), 2)
            self.assertEqual(q_rows[0]["intake_priority"], "tripwire_lexicon")
            self.assertEqual(q_rows[0]["overlay"], "engaged")
            sos_card_id = q_rows[0]["card_id"]
            self.assertEqual(q_rows[1]["intake_priority"], "normal")
            self.assertEqual(q_rows[1]["overlay"], "none")

            eh_items = desk1["emergency_handoffs"]["items"]
            self.assertEqual(len(eh_items), 1)
            self.assertEqual(eh_items[0]["card_id"], sos_card_id)
            self.assertEqual(eh_items[0]["phase"], "manual_required")
            self.assertEqual(eh_items[0]["manual_reason"], "no_compatible_predecessor")
            self.assertEqual(eh_items[0]["origin_basis"], "discovery_only")
            self.assertEqual(eh_items[0]["page_status"], "recorded_seam")
            page_id = eh_items[0]["page_id"]
            self.assertIsNotNone(page_id)

            disp_pages = desk1["dispatch"]["pages"]
            self.assertEqual(len(disp_pages), 1)
            self.assertEqual(disp_pages[0]["page_id"], page_id)
            self.assertEqual(disp_pages[0]["subject_kind"], "emergency_handoff")
            self.assertEqual(disp_pages[0]["card_id"], sos_card_id)
            self.assertEqual(len(disp_pages[0]["attempts"]), 1)
            self.assertEqual(disp_pages[0]["attempts"][0]["slot"], "primary")
            self.assertEqual(disp_pages[0]["attempts"][0]["try_no"], 1)
            self.assertEqual(disp_pages[0]["attempts"][0]["state"], "accepted")
            self.assertEqual(
                disp_pages[0]["attempts"][0]["seat_ref"], PRIMARY_HANDLE
            )

            # Page body contains only page_id (zero reporter phone / message text).
            self.assertEqual(receiver.sent[0]["endpoint"], ROSTER_EP_CTRL)
            self.assertEqual(
                receiver.sent[0]["body"],
                page_delivery.PAGE_BODY.format(page_id=page_id),
            )
            self.assertNotIn(PHONE_CTRL, receiver.sent[0]["body"])
            self.assertNotIn("smoke", receiver.sent[0]["body"].lower())

            # Repeat SOS (ref_2), calm (ref_1), and SOS (ref_2) inside window
            # before ack timeout: replies preserved, single duty preserved,
            # zero duplicate cards/handoffs/pages.
            rep_sos_1 = self._post_sms(
                client, from_number=PHONE_CTRL, body=sos_body, ref_value=sos_ref
            )
            rep_calm = self._post_sms(
                client, from_number=PHONE_CTRL, body=calm_body, ref_value=calm_ref
            )
            rep_sos_2 = self._post_sms(
                client, from_number=PHONE_CTRL, body=sos_body, ref_value=sos_ref
            )
            self.assertEqual(rep_sos_1.status_code, 200)
            self.assertEqual(rep_calm.status_code, 200)
            self.assertEqual(rep_sos_2.status_code, 200)
            self.assertEqual(rep_sos_1.json(), sos_json)
            self.assertEqual(rep_calm.json(), calm_json)
            self.assertEqual(rep_sos_2.json(), sos_json)

            beat2 = self._run_beat(app_conn, tenant, receiver, mailer)
            self.assertEqual(beat2["emergency_handoff"]["discovered"], 0)
            self.assertEqual(beat2["emergency_handoff"]["pages"]["sent"], 0)
            self.assertEqual(beat2["page_delivery"]["sent"], 0)
            self.assertEqual(self._db_counts(app_conn, tenant), counts_b1)
            self.assertEqual(len(receiver.sent), 1)
            self.assertEqual(len(mailer.sent), 0)

            desk2 = self._read_oncall_desk(client)
            self.assertEqual(len(desk2["queue"]["rows"]), 2)
            self.assertEqual(
                [i["episode_id"] for i in desk2["emergency_handoffs"]["items"]],
                [eh_items[0]["episode_id"]],
            )
            self.assertEqual(
                [p["page_id"] for p in desk2["dispatch"]["pages"]], [page_id]
            )

    # ── 2. (A) Exact Retry Guarantees ────────────────────────────────────

    def test_02_scenario_A_exact_retry_aliases_concurrency_consent_and_minimization(
        self,
    ) -> None:
        tenant = self._new_fictional_campus("exact-retry")
        receiver = LocalFakeReceiver()
        mailer = LocalFakeMail()

        # Seed a fictional member SMS contact for consent retry verification.
        with self.admin.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant,))
            cur.execute(
                "INSERT INTO spine.member_contacts "
                "(tenant_id, member_ref, channel, endpoint, source, as_of, mirrored_at, opted_out) "
                "VALUES (%s, 'meridian-member-a@example.edu', 'sms', %s, "
                "'roster_sync', now(), now(), false)",
                (tenant, PHONE_A_CONSENT),
            )

        with self._campus_runtime(tenant, roster_endpoint=ROSTER_EP_A) as (
            client,
            app_conn,
        ):
            # (A1) Exact retry across all 3 JSON field aliases.
            alias_ref = "SM-exact-alias-001"
            alias_body = "SOS fire alarm sounding in Meridian Ridge Annex 2"
            r1 = self._post_sms(
                client,
                from_number=PHONE_A_ALIAS,
                body=alias_body,
                ref_field="carrier_message_id",
                ref_value=alias_ref,
            )
            r2 = self._post_sms(
                client,
                from_number=PHONE_A_ALIAS,
                body=alias_body,
                ref_field="MessageSid",
                ref_value=alias_ref,
            )
            r3 = self._post_sms(
                client,
                from_number=PHONE_A_ALIAS,
                body=alias_body,
                ref_field="message_sid",
                ref_value=alias_ref,
            )
            for resp in (r1, r2, r3):
                self.assertEqual(resp.status_code, 200, resp.text)
            self.assertEqual(r1.json(), r2.json())
            self.assertEqual(r1.json(), r3.json())
            self.assertTrue(r1.json()["emergency_redirect"])

            beat1 = self._run_beat(app_conn, tenant, receiver, mailer)
            self.assertEqual(beat1["emergency_handoff"]["discovered"], 1)
            self.assertEqual(beat1["page_delivery"]["sent"], 1)
            self.assertEqual(len(receiver.sent), 1)
            self.assertEqual(len(mailer.sent), 0)

            # (A2) Live PG18 concurrent retry race (4 simultaneous workers on
            # identical carrier_message_id serialized via pg_advisory_xact_lock).
            conc_ref = "SM-exact-concurrent-002"
            conc_body = "SOS power arc and sparks in Meridian Ridge basement panel"
            barrier = threading.Barrier(4)
            results: list[tuple[int, dict]] = []
            errors: list[BaseException] = []
            mu = threading.Lock()

            def _worker() -> None:
                try:
                    c = TestClient(api.app, raise_server_exceptions=False)
                    try:
                        barrier.wait(timeout=15)
                        res = c.post(
                            "/webhooks/sms/inbound",
                            json={
                                "from_number": PHONE_A_CONC,
                                "body": conc_body,
                                "carrier_message_id": conc_ref,
                            },
                        )
                        with mu:
                            results.append((res.status_code, res.json()))
                    finally:
                        c.close()
                except BaseException as exc:  # noqa: BLE001
                    with mu:
                        errors.append(exc)

            threads = [threading.Thread(target=_worker) for _ in range(4)]
            for t in threads:
                t.start()
            for t in threads:
                t.join(timeout=30)
            self.assertEqual(errors, [])
            self.assertEqual(len(results), 4)
            for status, data in results:
                self.assertEqual(status, 200)
                self.assertEqual(data, results[0][1])
                self.assertTrue(data["emergency_redirect"])

            beat2 = self._run_beat(app_conn, tenant, receiver, mailer)
            self.assertEqual(beat2["emergency_handoff"]["discovered"], 1)
            self.assertEqual(beat2["page_delivery"]["sent"], 1)
            self.assertEqual(len(receiver.sent), 2)
            self.assertEqual(len(mailer.sent), 0)

            # Confirm strictly 2 reports, 2 cards, 2 handoffs, 2 pages total,
            # and verify authorized on-call desk shows both single duties.
            self.assertEqual(
                self._db_counts(app_conn, tenant),
                {
                    "reports": 2,
                    "cards": 2,
                    "engaged_cards": 2,
                    "emergency_handoffs": 2,
                    "pages": 2,
                    "page_attempts": 2,
                    "carrier_receipts": 2,
                },
            )
            desk_a = self._read_oncall_desk(client)
            self.assertEqual(len(desk_a["queue"]["rows"]), 2)
            self.assertEqual(len(desk_a["emergency_handoffs"]["items"]), 2)
            self.assertEqual(len(desk_a["dispatch"]["pages"]), 2)
            self.assertTrue(
                all(len(p["attempts"]) == 1 for p in desk_a["dispatch"]["pages"])
            )

            # (A3) Consent exact retry + delayed stale STOP after newer START.
            stop_ref = "SM-exact-stop-003"
            start_ref = "SM-exact-start-004"
            r_stop_1 = self._post_sms(
                client, from_number=PHONE_A_CONSENT, body="STOP", ref_value=stop_ref
            )
            self.assertEqual(r_stop_1.status_code, 200)
            self.assertEqual(r_stop_1.json()["disposition"], "consent")
            self.assertEqual(r_stop_1.json()["reply"], api.SMS_STOP_REPLY)

            # Exact retry of STOP via MessageSid.
            r_stop_2 = self._post_sms(
                client,
                from_number=PHONE_A_CONSENT,
                body="STOP",
                ref_field="MessageSid",
                ref_value=stop_ref,
            )
            self.assertEqual(r_stop_2.json(), r_stop_1.json())

            # Newer distinct START opts the member back in.
            r_start = self._post_sms(
                client, from_number=PHONE_A_CONSENT, body="START", ref_value=start_ref
            )
            self.assertEqual(r_start.status_code, 200)
            self.assertEqual(r_start.json()["reply"], api.SMS_START_REPLY)

            # Delayed stale retry of original STOP must replay recorded reply
            # WITHOUT clobbering the newer START opt-in.
            r_stop_stale = self._post_sms(
                client,
                from_number=PHONE_A_CONSENT,
                body="STOP",
                ref_field="message_sid",
                ref_value=stop_ref,
            )
            self.assertEqual(r_stop_stale.json(), r_stop_1.json())
            with app_conn.cursor() as cur:
                live_opted_out = cur.execute(
                    "SELECT opted_out FROM spine.member_contacts "
                    "WHERE tenant_id = %s AND channel = 'sms' AND endpoint = %s "
                    "  AND superseded_at IS NULL",
                    (tenant, PHONE_A_CONSENT),
                ).fetchone()[0]
                live_suppressed = cur.execute(
                    "SELECT suppressed FROM spine.channel_suppressions "
                    "WHERE tenant_id = %s AND channel = 'sms' AND endpoint = %s "
                    "  AND superseded_at IS NULL",
                    (tenant, PHONE_A_CONSENT),
                ).fetchone()[0]
            self.assertFalse(live_opted_out)
            self.assertFalse(live_suppressed)

            # (A4) Data minimization & retention schedule limits.
            with app_conn.cursor() as cur:
                rows = cur.execute(
                    "SELECT carrier_message_id, disposition, reply_text, "
                    "emergency_redirect, "
                    "round(extract(epoch FROM (expires_at - received_at)))::int, "
                    "policy_ref "
                    "FROM intake_meta.carrier_message_receipts "
                    "WHERE tenant_id = %s ORDER BY carrier_message_id",
                    (tenant,),
                ).fetchall()
            self.assertEqual(len(rows), 4)
            dump = json.dumps(rows)
            for forbidden in (
                PHONE_A_ALIAS,
                PHONE_A_CONC,
                PHONE_A_CONSENT,
                PHONE_A_ALIAS[-7:],
                PHONE_A_CONC[-7:],
                PHONE_A_CONSENT[-7:],
                "meridian-member-a@example.edu",
                "Annex 2",
                "basement panel",
            ):
                self.assertNotIn(forbidden, dump)
            for _cid, _disp, _reply, _redir, ttl_secs, pol_ref in rows:
                self.assertEqual(ttl_secs, carrier_idempotency.DEFAULT_RETENTION_SECONDS)
                self.assertIsNone(pol_ref)

            # Active approved retention policy for `report_content` governs
            # `expires_at` and records `policy_ref`.
            with app_conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO spine.retention_policies "
                    "(tenant_id, data_class, policy_ref, retention_seconds, established_by) "
                    "VALUES (%s, 'report_content', 'meridian-policy-3600s', 3600, %s)",
                    (tenant, DESK_HANDLE),
                )
            pol_ref_id = "SM-exact-policy-005"
            r_pol = self._post_sms(
                client,
                from_number=PHONE_A_POLICY,
                body="Meridian Ridge east gate hinge squeaks.",
                ref_value=pol_ref_id,
            )
            self.assertEqual(r_pol.status_code, 200, r_pol.text)
            with app_conn.cursor() as cur:
                pol_ttl, pol_name = cur.execute(
                    "SELECT round(extract(epoch FROM (expires_at - received_at)))::int, "
                    "policy_ref FROM intake_meta.carrier_message_receipts "
                    "WHERE tenant_id = %s AND carrier_message_id = %s",
                    (tenant, pol_ref_id),
                ).fetchone()
            self.assertEqual((pol_ttl, pol_name), (3600, "meridian-policy-3600s"))

    # ── 3. (B) Verified Different Message Reusing Same Reference ─────────

    def test_03_scenario_B_verified_different_message_reusing_same_ref(self) -> None:
        # Sub-case B1 (Primary counterfactual): Calm report (ref_1) followed by
        # fresh SOS reusing ref_1 on the SAME fictional phone.
        t_b1 = self._new_fictional_campus("reuse-b1")
        rx_b1 = LocalFakeReceiver()
        mail_b1 = LocalFakeMail()
        ref_b1 = "SM-reuse-calm-sos-001"
        calm_text = "The hallway water fountain in Meridian Ridge east wing drips."
        sos_text = "SOS — fire and heavy smoke outside Meridian Ridge east lab 204"

        with self._campus_runtime(t_b1, roster_endpoint=ROSTER_EP_B) as (
            client,
            app_conn,
        ):
            r_calm = self._post_sms(
                client, from_number=PHONE_B1, body=calm_text, ref_value=ref_b1
            )
            self.assertEqual(r_calm.status_code, 200, r_calm.text)
            calm_reply = r_calm.json()
            self.assertEqual(
                calm_reply,
                {
                    "reply": "Your report was received. " + api.SMS_SAFETY_LINE,
                    "disposition": "admitted",
                    "emergency_redirect": False,
                },
            )

            # Fresh SOS reusing ref_1 (and again via Twilio MessageSid alias).
            r_sos_reused = self._post_sms(
                client, from_number=PHONE_B1, body=sos_text, ref_value=ref_b1
            )
            r_sos_reused_alias = self._post_sms(
                client,
                from_number=PHONE_B1,
                body=sos_text,
                ref_field="MessageSid",
                ref_value=ref_b1,
            )
            self.assertEqual(r_sos_reused.status_code, 200)
            self.assertEqual(r_sos_reused_alias.status_code, 200)
            # CONFIRMED DEFECT: SOS is silently swallowed and replayed as the
            # calm reply (emergency_redirect=False, no SMS_EMERGENCY_REDIRECT).
            self.assertEqual(r_sos_reused.json(), calm_reply)
            self.assertEqual(r_sos_reused_alias.json(), calm_reply)
            self.assertFalse(r_sos_reused.json()["emergency_redirect"])
            self.assertNotIn(
                "do not wait for this channel", r_sos_reused.json()["reply"]
            )

            # Beat 1 and Beat 2 produce ZERO discovery, ZERO duty, ZERO page.
            b1 = self._run_beat(app_conn, t_b1, rx_b1, mail_b1)
            b2 = self._run_beat(app_conn, t_b1, rx_b1, mail_b1)
            for beat_out in (b1, b2):
                self.assertEqual(beat_out["emergency_handoff"]["discovered"], 0)
                self.assertEqual(beat_out["emergency_handoff"]["pages"]["sent"], 0)
                self.assertEqual(beat_out["page_delivery"]["sent"], 0)

            self.assertEqual(
                self._db_counts(app_conn, t_b1),
                {
                    "reports": 1,
                    "cards": 1,
                    "engaged_cards": 0,
                    "emergency_handoffs": 0,
                    "pages": 0,
                    "page_attempts": 0,
                    "carrier_receipts": 1,
                },
            )
            self.assertEqual(rx_b1.sent, [])
            self.assertEqual(mail_b1.sent, [])

            # Verify stored report text is strictly the calm text; SOS vanished.
            with app_conn.cursor() as cur:
                stored_texts = [
                    r[0]
                    for r in cur.execute(
                        "SELECT content_text FROM spine.reports "
                        "WHERE tenant_id = %s",
                        (t_b1,),
                    ).fetchall()
                ]
            self.assertEqual(stored_texts, [calm_text])

            # Authorized on-call desk sees NO emergency card, NO duty, NO page.
            desk_b1 = self._read_oncall_desk(client)
            self.assertEqual(len(desk_b1["queue"]["rows"]), 1)
            self.assertEqual(desk_b1["queue"]["rows"][0]["intake_priority"], "normal")
            self.assertEqual(desk_b1["queue"]["rows"][0]["overlay"], "none")
            self.assertEqual(desk_b1["emergency_handoffs"]["items"], [])
            self.assertEqual(desk_b1["dispatch"]["pages"], [])

        # Sub-case B2: Urgent-A (ref_u) then DIFFERENT Urgent-B reusing ref_u
        # on the same fictional phone.
        t_b2 = self._new_fictional_campus("reuse-b2")
        rx_b2 = LocalFakeReceiver()
        mail_b2 = LocalFakeMail()
        ref_b2 = "SM-reuse-urgent-ab-002"
        urgent_a = "SOS fire alarm and smoke in Meridian Ridge west stairwell"
        urgent_b = "911 chemical spill and unconscious person in Meridian Ridge south annex"

        with self._campus_runtime(t_b2, roster_endpoint=ROSTER_EP_B) as (
            client,
            app_conn,
        ):
            r_ua = self._post_sms(
                client, from_number=PHONE_B2, body=urgent_a, ref_value=ref_b2
            )
            self.assertEqual(r_ua.status_code, 200)
            self.assertTrue(r_ua.json()["emergency_redirect"])
            self._run_beat(app_conn, t_b2, rx_b2, mail_b2)
            self.assertEqual(len(rx_b2.sent), 1)

            r_ub = self._post_sms(
                client, from_number=PHONE_B2, body=urgent_b, ref_value=ref_b2
            )
            self.assertEqual(r_ub.status_code, 200)
            # Replays Urgent-A's HTTP 200 reply falsely confirming receipt of Urgent-B.
            self.assertEqual(r_ub.json(), r_ua.json())

            b2_after = self._run_beat(app_conn, t_b2, rx_b2, mail_b2)
            self.assertEqual(b2_after["emergency_handoff"]["discovered"], 0)
            self.assertEqual(b2_after["page_delivery"]["sent"], 0)
            self.assertEqual(len(rx_b2.sent), 1)
            self.assertEqual(len(mail_b2.sent), 0)
            self.assertEqual(
                self._db_counts(app_conn, t_b2),
                {
                    "reports": 1,
                    "cards": 1,
                    "engaged_cards": 1,
                    "emergency_handoffs": 1,
                    "pages": 1,
                    "page_attempts": 1,
                    "carrier_receipts": 1,
                },
            )
            with app_conn.cursor() as cur:
                stored_b2 = [
                    r[0]
                    for r in cur.execute(
                        "SELECT content_text FROM spine.reports "
                        "WHERE tenant_id = %s",
                        (t_b2,),
                    ).fetchall()
                ]
            self.assertEqual(stored_b2, [urgent_a])
            desk_b2 = self._read_oncall_desk(client)
            self.assertEqual(len(desk_b2["queue"]["rows"]), 1)
            self.assertEqual(len(desk_b2["emergency_handoffs"]["items"]), 1)
            self.assertEqual(len(desk_b2["dispatch"]["pages"]), 1)

        # Sub-case B3: Different sender reusing ref_x (Sender 1 sends STOP,
        # Sender 2 sends fresh SOS reusing ref_x).
        t_b3 = self._new_fictional_campus("reuse-b3")
        rx_b3 = LocalFakeReceiver()
        mail_b3 = LocalFakeMail()
        ref_b3 = "SM-reuse-cross-sender-003"

        with self._campus_runtime(t_b3, roster_endpoint=ROSTER_EP_B) as (
            client,
            app_conn,
        ):
            r_s1 = self._post_sms(
                client, from_number=PHONE_B3_S1, body="STOP", ref_value=ref_b3
            )
            self.assertEqual(r_s1.status_code, 200)
            self.assertEqual(r_s1.json()["disposition"], "consent")

            r_s2 = self._post_sms(
                client,
                from_number=PHONE_B3_S2,
                body="SOS intruder locked in Meridian Ridge library basement",
                ref_value=ref_b3,
            )
            self.assertEqual(r_s2.status_code, 200)
            # Sender 2's SOS receives Sender 1's STOP consent reply and is dropped.
            self.assertEqual(r_s2.json(), r_s1.json())
            self.assertEqual(r_s2.json()["disposition"], "consent")
            self.assertFalse(r_s2.json()["emergency_redirect"])

            self._run_beat(app_conn, t_b3, rx_b3, mail_b3)
            self._run_beat(app_conn, t_b3, rx_b3, mail_b3)
            self.assertEqual(
                self._db_counts(app_conn, t_b3),
                {
                    "reports": 0,
                    "cards": 0,
                    "engaged_cards": 0,
                    "emergency_handoffs": 0,
                    "pages": 0,
                    "page_attempts": 0,
                    "carrier_receipts": 1,
                },
            )
            self.assertEqual(rx_b3.sent, [])
            self.assertEqual(mail_b3.sent, [])
            desk_b3 = self._read_oncall_desk(client)
            self.assertEqual(desk_b3["queue"]["rows"], [])
            self.assertEqual(desk_b3["emergency_handoffs"]["items"], [])
            self.assertEqual(desk_b3["dispatch"]["pages"], [])

            # Sub-case B3b: Different sender calm -> SOS reusing same ref.
            ref_b3b = "SM-reuse-cross-sender-calm-003b"
            r_s3 = self._post_sms(
                client,
                from_number=PHONE_B3_S3,
                body="Meridian Ridge east awning latch is loose.",
                ref_value=ref_b3b,
            )
            self.assertEqual(r_s3.status_code, 200)
            self.assertFalse(r_s3.json()["emergency_redirect"])
            r_s4 = self._post_sms(
                client,
                from_number=PHONE_B3_S4,
                body="SOS medical emergency in Meridian Ridge gym",
                ref_value=ref_b3b,
            )
            self.assertEqual(r_s4.status_code, 200)
            self.assertEqual(r_s4.json(), r_s3.json())
            self.assertFalse(r_s4.json()["emergency_redirect"])
            self._run_beat(app_conn, t_b3, rx_b3, mail_b3)
            self.assertEqual(self._db_counts(app_conn, t_b3)["engaged_cards"], 0)
            self.assertEqual(self._db_counts(app_conn, t_b3)["emergency_handoffs"], 0)
            self.assertEqual(self._db_counts(app_conn, t_b3)["pages"], 0)
            self.assertEqual(rx_b3.sent, [])
            self.assertEqual(mail_b3.sent, [])

        # Sub-case B4: Calm report then STOP consent reusing same ref on same
        # phone swallows the TCPA opt-out too.
        t_b4 = self._new_fictional_campus("reuse-b4")
        ref_b4 = "SM-reuse-calm-stop-004"
        with self.admin.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (t_b4,))
            cur.execute(
                "INSERT INTO spine.member_contacts "
                "(tenant_id, member_ref, channel, endpoint, source, as_of, mirrored_at, opted_out) "
                "VALUES (%s, 'meridian-member-b4@example.edu', 'sms', %s, "
                "'roster_sync', now(), now(), false)",
                (t_b4, PHONE_B4),
            )

        with self._campus_runtime(t_b4) as (client, app_conn):
            r_c = self._post_sms(
                client,
                from_number=PHONE_B4,
                body="Meridian Ridge bike rack bolts are loose.",
                ref_value=ref_b4,
            )
            self.assertEqual(r_c.status_code, 200)
            self.assertEqual(r_c.json()["disposition"], "admitted")

            r_stop_swallowed = self._post_sms(
                client, from_number=PHONE_B4, body="STOP", ref_value=ref_b4
            )
            self.assertEqual(r_stop_swallowed.status_code, 200)
            self.assertEqual(r_stop_swallowed.json(), r_c.json())
            with app_conn.cursor() as cur:
                still_opted_in = cur.execute(
                    "SELECT opted_out FROM spine.member_contacts "
                    "WHERE tenant_id = %s AND channel = 'sms' AND endpoint = %s "
                    "  AND superseded_at IS NULL",
                    (t_b4, PHONE_B4),
                ).fetchone()[0]
                supp_count = cur.execute(
                    "SELECT count(*) FROM spine.channel_suppressions "
                    "WHERE tenant_id = %s AND channel = 'sms' AND endpoint = %s",
                    (t_b4, PHONE_B4),
                ).fetchone()[0]
            self.assertFalse(still_opted_in)
            self.assertEqual(supp_count, 0)

    # ── 4. (C) Indeterminate / Unverifiable References ───────────────────

    def test_04_scenario_C_indeterminate_and_unverifiable_references(self) -> None:
        # (C)(i) Absent / omitted and explicit null carrier reference.
        t_ci = self._new_fictional_campus("indet-absent")
        rx_ci = LocalFakeReceiver()
        mail_ci = LocalFakeMail()
        with self._campus_runtime(t_ci, roster_endpoint=ROSTER_EP_C) as (
            client,
            app_conn,
        ):
            r_calm_idless = self._post_sms(
                client,
                from_number=PHONE_C_ABSENT,
                body="Meridian Ridge walkway sign is tilted.",
                ref_field=None,
            )
            r_sos_idless_1 = self._post_sms(
                client,
                from_number=PHONE_C_ABSENT,
                body="SOS smoke in Meridian Ridge Hall C",
                ref_field=None,
            )
            r_sos_idless_null = client.post(
                "/webhooks/sms/inbound",
                json={
                    "from_number": PHONE_C_ABSENT,
                    "body": "SOS smoke in Meridian Ridge Hall C",
                    "carrier_message_id": None,
                },
            )
            self.assertEqual(r_calm_idless.status_code, 200)
            self.assertEqual(r_sos_idless_1.status_code, 200)
            self.assertEqual(r_sos_idless_null.status_code, 200)
            self.assertTrue(r_sos_idless_1.json()["emergency_redirect"])
            self.assertTrue(r_sos_idless_null.json()["emergency_redirect"])

            beat_ci = self._run_beat(app_conn, t_ci, rx_ci, mail_ci)
            self.assertEqual(beat_ci["emergency_handoff"]["discovered"], 2)
            self.assertEqual(beat_ci["page_delivery"]["sent"], 2)
            self.assertEqual(len(rx_ci.sent), 2)
            self.assertEqual(len(mail_ci.sent), 0)
            self.assertEqual(
                self._db_counts(app_conn, t_ci),
                {
                    "reports": 3,
                    "cards": 3,
                    "engaged_cards": 2,
                    "emergency_handoffs": 2,
                    "pages": 2,
                    "page_attempts": 2,
                    "carrier_receipts": 0,
                },
            )
            desk_ci = self._read_oncall_desk(client)
            self.assertEqual(len(desk_ci["queue"]["rows"]), 3)
            self.assertEqual(len(desk_ci["emergency_handoffs"]["items"]), 2)
            self.assertEqual(len(desk_ci["dispatch"]["pages"]), 2)
            # Identical calm id-less repeats hit damper identical_tolerance=2:
            # 2nd admitted, 3rd burst-collapsed to overflow ('queued').
            r_calm_2 = self._post_sms(
                client,
                from_number=PHONE_C_ABSENT,
                body="Meridian Ridge walkway sign is tilted.",
                ref_field=None,
            )
            r_calm_3 = self._post_sms(
                client,
                from_number=PHONE_C_ABSENT,
                body="Meridian Ridge walkway sign is tilted.",
                ref_field=None,
            )
            self.assertEqual(r_calm_2.json()["disposition"], "admitted")
            self.assertEqual(r_calm_3.json()["disposition"], "queued")

        # (C)(ii) Invalid / empty / overlong / control / bidi / duplicate-alias
        # validation boundary (refused HTTP 400 with zero DB writes).
        t_cii = self._new_fictional_campus("indet-invalid")
        rx_cii = LocalFakeReceiver()
        mail_cii = LocalFakeMail()
        with self._campus_runtime(t_cii, roster_endpoint=ROSTER_EP_C) as (
            client,
            app_conn,
        ):
            invalid_payloads = [
                {"from_number": PHONE_C_VALID, "body": "SOS", "carrier_message_id": ""},
                {"from_number": PHONE_C_VALID, "body": "SOS", "carrier_message_id": "   "},
                {"from_number": PHONE_C_VALID, "body": "SOS", "carrier_message_id": " SM-pad "},
                {"from_number": PHONE_C_VALID, "body": "SOS", "carrier_message_id": "M" * 257},
                {"from_number": PHONE_C_VALID, "body": "SOS", "carrier_message_id": "SM\n123"},
                {"from_number": PHONE_C_VALID, "body": "SOS", "carrier_message_id": "SM\x00123"},
                {"from_number": PHONE_C_VALID, "body": "SOS", "carrier_message_id": "SM\u202e123"},
                {"from_number": PHONE_C_VALID, "body": "SOS", "carrier_message_id": 12345},
                {
                    "from_number": PHONE_C_VALID,
                    "body": "SOS",
                    "carrier_message_id": "SM-dup-alias",
                    "MessageSid": "SM-dup-alias",
                },
                {"from_number": PHONE_C_VALID, "body": "STOP", "carrier_message_id": ""},
            ]
            for bad in invalid_payloads:
                res = client.post("/webhooks/sms/inbound", json=bad)
                self.assertEqual(res.status_code, 400, (bad, res.text))
                self.assertEqual(res.json(), {"detail": "Invalid inbound message."})

            self._run_beat(app_conn, t_cii, rx_cii, mail_cii)
            self.assertEqual(
                self._db_counts(app_conn, t_cii),
                {
                    "reports": 0,
                    "cards": 0,
                    "engaged_cards": 0,
                    "emergency_handoffs": 0,
                    "pages": 0,
                    "page_attempts": 0,
                    "carrier_receipts": 0,
                },
            )
            self.assertEqual(rx_cii.sent, [])
            with app_conn.cursor() as cur:
                self.assertEqual(
                    cur.execute(
                        "SELECT count(*) FROM spine.channel_suppressions "
                        "WHERE tenant_id = %s",
                        (t_cii,),
                    ).fetchone()[0],
                    0,
                )

            # Exact 256-character boundary IS accepted (200) and recorded.
            max_ref = "M" * 256
            r_max = self._post_sms(
                client,
                from_number=PHONE_C_VALID,
                body="Meridian Ridge boundary check calm message.",
                ref_value=max_ref,
            )
            self.assertEqual(r_max.status_code, 200, r_max.text)
            self.assertEqual(self._db_counts(app_conn, t_cii)["carrier_receipts"], 1)

        # (C)(iii) Expired (un-swept) and swept idempotency rows past TTL.
        t_ciii = self._new_fictional_campus("indet-ttl")
        rx_ciii = LocalFakeReceiver()
        mail_ciii = LocalFakeMail()
        ref_exp_unswept = "SM-ttl-unswept-001"
        ref_exp_swept = "SM-ttl-swept-002"

        with self._campus_runtime(t_ciii, roster_endpoint=ROSTER_EP_C) as (
            client,
            app_conn,
        ):
            # First calm report records an active receipt for ref_exp_unswept.
            r_calm_exp = self._post_sms(
                client,
                from_number=PHONE_C_TTL,
                body="Meridian Ridge lobby clock is five minutes slow.",
                ref_value=ref_exp_unswept,
            )
            self.assertEqual(r_calm_exp.status_code, 200)
            self.assertFalse(r_calm_exp.json()["emergency_redirect"])

            # Superuser fixture setup ages the receipt past TTL (triggers stay
            # ENABLE ALWAYS; zero trigger bypass).
            with self.admin.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (t_ciii,))
                cur.execute(
                    "UPDATE intake_meta.carrier_message_receipts "
                    "SET received_at = pg_catalog.clock_timestamp() - interval '25 hours', "
                    "    expires_at  = pg_catalog.clock_timestamp() - interval '1 hour' "
                    "WHERE tenant_id = %s AND carrier_message_id = %s",
                    (t_ciii, ref_exp_unswept),
                )

            # (iii-a) Expired but NOT yet swept: reusing ref_exp_unswept with an
            # SOS admits fresh, replaces the expired receipt atomically, and
            # reaches the on-call desk + LocalFakeReceiver!
            r_sos_after_ttl = self._post_sms(
                client,
                from_number=PHONE_C_TTL,
                body="SOS trapped in Meridian Ridge north elevator",
                ref_value=ref_exp_unswept,
            )
            self.assertEqual(r_sos_after_ttl.status_code, 200)
            self.assertTrue(r_sos_after_ttl.json()["emergency_redirect"])

            b_exp1 = self._run_beat(app_conn, t_ciii, rx_ciii, mail_ciii)
            self.assertEqual(b_exp1["emergency_handoff"]["discovered"], 1)
            self.assertEqual(b_exp1["page_delivery"]["sent"], 1)
            self.assertEqual(len(rx_ciii.sent), 1)
            self.assertEqual(len(mail_ciii.sent), 0)
            with app_conn.cursor() as cur:
                replaced_redir, is_active = cur.execute(
                    "SELECT emergency_redirect, expires_at > pg_catalog.clock_timestamp() "
                    "FROM intake_meta.carrier_message_receipts "
                    "WHERE tenant_id = %s AND carrier_message_id = %s",
                    (t_ciii, ref_exp_unswept),
                ).fetchone()
            self.assertEqual((replaced_redir, is_active), (True, True))
            desk_exp1 = self._read_oncall_desk(client)
            self.assertEqual(len(desk_exp1["queue"]["rows"]), 2)
            self.assertEqual(len(desk_exp1["emergency_handoffs"]["items"]), 1)
            self.assertEqual(len(desk_exp1["dispatch"]["pages"]), 1)

            # (iii-b) Expired AND swept via sweep_expired_carrier_receipts (as
            # spine_app): even an exact SOS retry admits fresh after purge.
            r_sos_2a = self._post_sms(
                client,
                from_number=PHONE_C_TTL,
                body="SOS smoke in Meridian Ridge south stair",
                ref_value=ref_exp_swept,
            )
            self.assertEqual(r_sos_2a.status_code, 200)
            self._run_beat(app_conn, t_ciii, rx_ciii, mail_ciii)
            self.assertEqual(len(rx_ciii.sent), 2)

            with self.admin.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (t_ciii,))
                cur.execute(
                    "UPDATE intake_meta.carrier_message_receipts "
                    "SET received_at = pg_catalog.clock_timestamp() - interval '25 hours', "
                    "    expires_at  = pg_catalog.clock_timestamp() - interval '1 hour' "
                    "WHERE tenant_id = %s AND carrier_message_id = %s",
                    (t_ciii, ref_exp_swept),
                )

            swept = carrier_idempotency.sweep_expired_carrier_receipts(
                app_conn, tenant_id=t_ciii
            )
            self.assertEqual(swept, 1)
            # Active receipt (ref_exp_unswept) stayed intact; expired one purged.
            self.assertEqual(self._db_counts(app_conn, t_ciii)["carrier_receipts"], 1)

            # Exact repeat of SOS on ref_exp_swept after purge is admitted fresh
            # (creates a 3rd engaged card, 3rd handoff, 3rd page, 3rd fake send).
            r_sos_2b = self._post_sms(
                client,
                from_number=PHONE_C_TTL,
                body="SOS smoke in Meridian Ridge south stair",
                ref_value=ref_exp_swept,
            )
            self.assertEqual(r_sos_2b.status_code, 200)
            self.assertTrue(r_sos_2b.json()["emergency_redirect"])
            b_exp3 = self._run_beat(app_conn, t_ciii, rx_ciii, mail_ciii)
            self.assertEqual(b_exp3["emergency_handoff"]["discovered"], 1)
            self.assertEqual(b_exp3["page_delivery"]["sent"], 1)
            self.assertEqual(len(rx_ciii.sent), 3)
            self.assertEqual(len(mail_ciii.sent), 0)

        # (C)(iv) Legacy / unfingerprinted recorded outcome row (today's exact
        # 0167 schema holds zero message digest/comparison basis).
        t_civ = self._new_fictional_campus("indet-unfp")
        rx_civ = LocalFakeReceiver()
        mail_civ = LocalFakeMail()
        ref_unfp = "SM-unfingerprinted-001"

        with self._campus_runtime(t_civ, roster_endpoint=ROSTER_EP_C) as (
            client,
            app_conn,
        ):
            r_first = self._post_sms(
                client,
                from_number=PHONE_C_UNFP,
                body="Meridian Ridge courtyard bench needs paint.",
                ref_value=ref_unfp,
            )
            self.assertEqual(r_first.status_code, 200)
            self.assertFalse(r_first.json()["emergency_redirect"])

            # Inspect the exact persisted row via to_jsonb: ONLY the 10 0167
            # columns exist — zero message digest, sender hash, or report link.
            with app_conn.cursor() as cur:
                row_obj = cur.execute(
                    "SELECT to_jsonb(r) FROM intake_meta.carrier_message_receipts r "
                    "WHERE r.tenant_id = %s AND r.carrier_message_id = %s",
                    (t_civ, ref_unfp),
                ).fetchone()[0]
            self.assertEqual(
                set(row_obj.keys()),
                {
                    "tenant_id",
                    "channel",
                    "carrier_message_id",
                    "status_code",
                    "disposition",
                    "reply_text",
                    "emergency_redirect",
                    "received_at",
                    "expires_at",
                    "policy_ref",
                },
            )
            self.assertEqual(row_obj["status_code"], 200)
            self.assertEqual(row_obj["disposition"], "admitted")
            self.assertIs(row_obj["emergency_redirect"], False)

            # Active unfingerprinted row cannot be swept while unexpired.
            self.assertEqual(
                carrier_idempotency.sweep_expired_carrier_receipts(
                    app_conn, tenant_id=t_civ
                ),
                0,
            )

            # With zero digest/comparison basis stored, an incoming SOS reusing
            # the active unfingerprinted row is blindly replayed as calm.
            r_sos_on_unfp = self._post_sms(
                client,
                from_number=PHONE_C_UNFP,
                body="SOS active fire in Meridian Ridge studio 3",
                ref_value=ref_unfp,
            )
            self.assertEqual(r_sos_on_unfp.status_code, 200)
            self.assertEqual(r_sos_on_unfp.json(), r_first.json())
            self.assertFalse(r_sos_on_unfp.json()["emergency_redirect"])

            self._run_beat(app_conn, t_civ, rx_civ, mail_civ)
            self.assertEqual(self._db_counts(app_conn, t_civ)["engaged_cards"], 0)
            self.assertEqual(self._db_counts(app_conn, t_civ)["emergency_handoffs"], 0)
            self.assertEqual(self._db_counts(app_conn, t_civ)["pages"], 0)
            self.assertEqual(rx_civ.sent, [])
            self.assertEqual(mail_civ.sent, [])
            desk_civ = self._read_oncall_desk(client)
            self.assertEqual(desk_civ["emergency_handoffs"]["items"], [])
            self.assertEqual(desk_civ["dispatch"]["pages"], [])


if __name__ == "__main__":
    unittest.main()
