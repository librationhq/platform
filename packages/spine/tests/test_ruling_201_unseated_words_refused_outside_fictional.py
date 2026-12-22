"""Ruling 201 (2026-10-01) — Unseated DRAFT words refused outside a fictional campus across six member doors.

Ruling 201 ("One document; nothing waits"): until the founder seats a person-facing sentence,
it renders only on a fictional campus (`spine.tenants.synthetic = true`) under a DRAFT mark;
on a real campus (`synthetic = false`) the surface refuses to render it and its unseated
capability stays off, while life-safety emergency guidance is never withheld.

Scope (partial cross-door witness — NOT whole-ruling / NOT whole-product closure for Ruling 201):
  Witnessed here (six live member-facing surfaces):
    1. `POST /api/reports` (report branch: calm + emergency intake, `receipt` gated on `synthetic`)
    2. `GET /r/{receipt}` & `POST /r/{receipt}` (report receipts, refusing unseated drafts/appeals)
    3. `GET /ask`, `POST /ask`, `GET /ask/{token}`, `POST /ask/report` (record-request door)
    4. `GET /n/{token}` (notice-page branch: live signed notice + correction-withheld notice)
    5. `POST /webhooks/sms/inbound` (Spanish emergency bilingual draft + `STOP ALL` draft)
    6. `member_sign_in.lane` (one-time code lane enclosure)

  Explicitly out of scope of this module (live Python sub-doors & pre-existing `main` limits):
    * Live Python sub-doors not driven here: `POST /api/reports` with JSON `appeal` (`app.py::_appeal`),
      `GET /r/{appeal_receipt}` (`receipt_door.APPEAL_DOMAIN`), and `GET /n/{token}` + `POST /n/{token}/{word}`
      ride-back verification branch (`ride_back.page` / `ride_back.answer`).
    * Pre-existing `main`-branch limits (unmodified by this test-only change): active defect `#1121`
      (`ask_door._unavailable` 503 rendering unseated drafts on `synthetic = false` when DB reads fail),
      `ride_back._html` shell chrome (`receipt_door.refused_page`, `receipt_door.unavailable_page`, and
      `ask_door.not_here` emitting the single shell footer `ride_back.DRAFT_MARK` regardless of `synthetic`),
      unbuilt `/m/code` HTTP routes and `member_code.CODE_MESSAGE` carrying no inline `"DRAFT"` string in SMS
      bytes, `packages/spine/notify/templates.py::render_body`, and `web/src/ReportPage.tsx` (Ruling 201 /
      Ruling 325 rows 23–25).

Kill table (every claim paired with the exact sabotage that turns it red):
  * K1 (`Ruling201OfflineContract::test_unseated_draft_markers_are_explicit_across_member_surfaces`):
    Drop `"DRAFT"` from `receipt_door.NOT_SEATED`, `ride_back.DRAFT_MARK`, `member_code.__doc__`,
    or remove `NOT_SEATED` from `receipt_door._drafted`, `receipt_door._form`, `ask_door._d`,
    or `app.SMS_STOP_ALL_REPLY`.
  * K2 (`Ruling201OfflineContract::test_notice_page_said_html_withholds_all_drafts_when_not_fictional`):
    Drop the `if not said.fictional:` guard or `if said.fictional:` label/correction checks in
    `packages/spine/api/app.py::_said_html` so `NOTICE_DRAFTS` or `NOT_SEATED` renders on a real campus.
  * K3 (`Ruling201OfflineContract::test_every_fictional_phone_in_this_witness_is_dialable_e164`):
    Introduce a non-dialable short phone or non-fictional number into `FICTIONAL_PHONES`.
  * K4 (`Ruling201RealCampusRefusalLivePgWitness::test_1_report_door_keeps_intake_and_emergency_redirect_while_withholding_receipt_outside_fictional`):
    Remove `if synthetic:` before `receipt_door.token(...)` in `app.py::create_report` (leaks receipt
    on `synthetic = false`) or gate `emergency_redirect` on `synthetic` (withholds life-safety guidance).
  * K5 (`Ruling201RealCampusRefusalLivePgWitness::test_2_receipt_door_get_and_post_refuse_unseated_drafts_outside_fictional`):
    Remove `AND t.synthetic` in `receipt_door._STATUS` or `appeal._proved` so `GET /r/{receipt}` renders
    `DRAFTS` / `NOT_SEATED` or `POST /r/{receipt}` creates a `spine.appeals` row on `synthetic = false`,
    or break `POST /r/{receipt}` unconditionally on `synthetic = true`.
  * K6 (`Ruling201RealCampusRefusalLivePgWitness::test_3_ask_door_refuses_all_four_routes_and_writes_nothing_outside_fictional`):
    Bypass `record_requests.fictional(conn, tenant_id)` on `GET /ask`, `POST /ask`, `GET /ask/{token}`,
    or `POST /ask/report` so `ASK_DRAFTS`, `NOT_SEATED`, `DEFLECTION_SAYS`, or a DB row lands on
    `synthetic = false`, or break `POST /ask/report` unconditionally on `synthetic = true`.
  * K7 (`Ruling201RealCampusRefusalLivePgWitness::test_4_notice_page_withholds_unseated_notice_drafts_outside_fictional`):
    Force `fictional = True` in `app.py::_notice_words` so `GET /n/{token}` renders `NOTICE_DRAFTS`
    (`label` or `corrected`) or `NOT_SEATED` on `synthetic = false`.
  * K8 (`Ruling201RealCampusRefusalLivePgWitness::test_5_sms_inbound_withholds_spanish_and_stop_all_drafts_outside_fictional`):
    Drop `ride_back._fictional` on Spanish emergency replies or drop `synthetic` in `app.py::_sms_stop_all`
    so `SMS_ES_*`, `SMS_STOP_ALL_DRAFT`, or `NOT_SEATED` leaks on `synthetic = false`, or suppress the
    English emergency redirect or `#2322` seated SMS STOP fallback for `STOP ALL` on `synthetic = false`.
  * K9 (`Ruling201RealCampusRefusalLivePgWitness::test_6_member_sign_in_lane_refuses_outside_fictional_and_sends_zero_sms`):
    Drop `if not fictional(conn, tenant_id): return {"enclosure": "not_fictional"}` in
    `member_sign_in.lane` so `member_code.CODE_MESSAGE` is sent to the SMS seam on `synthetic = false`.

All data, campuses, emails (`@example.edu`), and dialable E.164 phone numbers (`201-555-01xx`) are fictional.
"""
from __future__ import annotations

import hashlib
import html
import json
import os
import pathlib
import re
import secrets
import sys
import unittest
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine import pii  # noqa: E402
from packages.spine.notify.twilio_shape import is_dialable_fictional_number  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests._approver_seed import seed_approver_cur  # noqa: E402

#: Fixed clock passed into notice drafting and membership fixture rows.
NOW = datetime(2026, 8, 6, 14, 0, tzinfo=timezone.utc)

#: Isolated non-fictional campus (`synthetic = false`) vs seeded fictional control (`synthetic = true`).
REAL_TENANT = "00000000-0000-4000-8000-000000000201"
RELEASE = "ruling-201-graph/v1"
SPACE_ID = "space-r201-cedar"
CODE_SPACE_ID = "space-r201-code-door"
APPROVER = "dean-rivera"
SESSION_SECRET = "ruling-201-witness-session-secret"

#: Dialable fictional E.164 numbers (`201-555-01xx`), one per role/surface.
PHONE_NOTICE_REAL = "+12015550171"
PHONE_NOTICE_FICTIONAL = "+12015550172"
PHONE_SMS_ES_REAL = "+12015550173"
PHONE_SMS_STOP_ALL_REAL = "+12015550174"
PHONE_SMS_ES_FICTIONAL = "+12015550175"
PHONE_SMS_STOP_ALL_FICTIONAL = "+12015550176"
PHONE_CODE_REAL = "+12015550177"
PHONE_CODE_FICTIONAL = "+12015550178"

FICTIONAL_PHONES = (
    PHONE_NOTICE_REAL,
    PHONE_NOTICE_FICTIONAL,
    PHONE_SMS_ES_REAL,
    PHONE_SMS_STOP_ALL_REAL,
    PHONE_SMS_ES_FICTIONAL,
    PHONE_SMS_STOP_ALL_FICTIONAL,
    PHONE_CODE_REAL,
    PHONE_CODE_FICTIONAL,
)

_ENV_KEYS = (
    "SPINE_DATABASE_URL",
    "SPINE_TENANT_ID",
    "SPINE_SESSION_SECRET",
    "SPINE_PAGE_BASE_URL",
)


class _VirtualClock:
    """Deterministic virtual clock for `SendBudget` (never wall clock)."""

    def __init__(self, start: float = 1000.0):
        self.t = start

    def __call__(self) -> float:
        return self.t


class _RecordingSmsAdapter:
    """In-process fake SMS seam (`wire = "fake"`, never real network)."""

    wire = "fake"

    def __init__(self):
        self.sent: list[tuple[str, str, str]] = []

    def send(self, *, endpoint: str, body: str, client_ref: str) -> str:
        self.sent.append((endpoint, body, client_ref))
        return f"SM-{client_ref[:8]}"


class Ruling201OfflineContract(unittest.TestCase):
    """Zero-DB checks pinning the unseated DRAFT markers, `_said_html` gating, and dialable phone hygiene."""

    def test_unseated_draft_markers_are_explicit_across_member_surfaces(self):
        """K1: every unseated member-word surface carries explicit DRAFT marking."""
        from packages.spine import member_sign_in, ride_back
        from packages.spine.api import app as api_app
        from packages.spine.api import ask_door, member_code, receipt_door

        self.assertIn("DRAFT", receipt_door.NOT_SEATED)
        self.assertIn(receipt_door.NOT_SEATED, receipt_door._drafted("Sample status sentence."))
        receipt_form = receipt_door._form()
        self.assertIn(receipt_door.NOT_SEATED, receipt_form)
        self.assertIn(receipt_door.CONTEST_LABEL, receipt_form)

        self.assertIn("DRAFT", ride_back.DRAFT_MARK)
        rendered_shell = ride_back._html("Status", "<p>Body</p>")
        self.assertIn(ride_back.DRAFT_MARK, rendered_shell)
        self.assertIn("DRAFT", rendered_shell)

        self.assertIn(receipt_door.NOT_SEATED, ask_door._d("N-5"))
        self.assertIn(receipt_door.NOT_SEATED, api_app.SMS_STOP_ALL_REPLY)
        self.assertIn(api_app.SMS_STOP_ALL_DRAFT, api_app.SMS_STOP_ALL_REPLY)

        # `member_code.CODE_MESSAGE` carries NO inline `"DRAFT"` text in its SMS bytes (declared limit);
        # its module docstring marks it DRAFT and synthetic-campus-only, enforced by `member_sign_in.lane`.
        self.assertNotIn("DRAFT", member_code.CODE_MESSAGE)
        self.assertIn("DRAFT", member_code.__doc__ or "")
        self.assertIn("synthetic campus", (member_code.__doc__ or "").lower())
        self.assertIn("{code}", member_code.CODE_MESSAGE)
        self.assertIn("{minutes}", member_code.CODE_MESSAGE)
        interpolated = member_sign_in._body("12345678")
        self.assertIn("12345678", interpolated)
        self.assertIn(str(member_sign_in.CODE_MINUTES), interpolated)

    def test_notice_page_said_html_withholds_all_drafts_when_not_fictional(self):
        """K2: `_said_html` withholds all `NOTICE_DRAFTS` and `NOT_SEATED` when `fictional=False`."""
        from packages.spine.api import app as api_app
        from packages.spine.api import receipt_door

        sample = "Campus notice about Cedar Hall."

        # Shown words: fictional includes label + NOT_SEATED; non-fictional keeps words, drops drafts.
        fictional_shown = api_app._said_html(api_app._Said(words=sample, fictional=True))
        self.assertIn(sample, fictional_shown)
        self.assertIn(api_app.NOTICE_DRAFTS["label"], fictional_shown)
        self.assertIn(receipt_door.NOT_SEATED, fictional_shown)

        real_shown = api_app._said_html(api_app._Said(words=sample, fictional=False))
        self.assertIn(sample, real_shown)
        for text in api_app.NOTICE_DRAFTS.values():
            self.assertNotIn(text, html.unescape(real_shown))
        self.assertNotIn(receipt_door.NOT_SEATED, real_shown)
        self.assertNotIn("DRAFT", real_shown)

        # Correction notice: fictional appends `what_changed` + NOT_SEATED; non-fictional omits it.
        fictional_corr = api_app._said_html(
            api_app._Said(words=sample, fictional=True, correction=True)
        )
        self.assertIn(api_app.NOTICE_DRAFTS["what_changed"], fictional_corr)
        self.assertIn(receipt_door.NOT_SEATED, fictional_corr)

        real_corr = api_app._said_html(
            api_app._Said(words=sample, fictional=False, correction=True)
        )
        self.assertIn(sample, real_corr)
        self.assertNotIn(api_app.NOTICE_DRAFTS["what_changed"], real_corr)
        self.assertNotIn("DRAFT", real_corr)

        # Withheld words (`corrected` and `cannot`): fictional renders DRAFT; non-fictional renders "".
        for reason in ("corrected", "cannot"):
            fictional_withheld = api_app._said_html(
                api_app._Said(withheld=reason, fictional=True)
            )
            self.assertIn(api_app.NOTICE_DRAFTS[reason], html.unescape(fictional_withheld))
            self.assertIn(receipt_door.NOT_SEATED, fictional_withheld)

            real_withheld = api_app._said_html(
                api_app._Said(withheld=reason, fictional=False)
            )
            self.assertEqual(real_withheld, "")

    def test_every_fictional_phone_in_this_witness_is_dialable_e164(self):
        """K3: every phone constant used by this witness is a unique dialable 201-555-01xx E.164 number."""
        self.assertGreaterEqual(len(FICTIONAL_PHONES), 8)
        self.assertEqual(len(set(FICTIONAL_PHONES)), len(FICTIONAL_PHONES))
        for phone in FICTIONAL_PHONES:
            with self.subTest(phone=phone):
                self.assertEqual(len(phone), 12, phone)
                self.assertEqual(phone[:5], "+1" + "201", phone)
                self.assertEqual(phone[5:10], "555" + "01", phone)
                self.assertTrue(is_dialable_fictional_number(phone), phone)
                self.assertEqual(pii.non_fictional_pii(phone), [], phone)


class Ruling201RealCampusRefusalLivePgWitness(unittest.TestCase):
    """Live PostgreSQL 18 witness proving unseated DRAFT refusal across all six member doors."""

    maxDiff = None

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()

        prior_env = {k: os.environ.get(k) for k in _ENV_KEYS}

        def _restore_env():
            for key, value in prior_env.items():
                if value is None:
                    os.environ.pop(key, None)
                else:
                    os.environ[key] = value

        cls.addClassCleanup(_restore_env)
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = db_util.TENANT
        os.environ["SPINE_SESSION_SECRET"] = SESSION_SECRET
        os.environ["SPINE_PAGE_BASE_URL"] = "https://notice.example.edu"

        import psycopg
        from fastapi.testclient import TestClient

        from packages.spine.api import app as api_app

        cls.psycopg = psycopg
        cls.api = api_app
        cls.client = TestClient(api_app.app)
        cls.addClassCleanup(cls.client.close)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)

        # Ensure both the isolated non-fictional campus (`synthetic = false`) and the
        # seeded fictional control campus (`synthetic = true`) have a timezone and graph space.
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (REAL_TENANT,))
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic, timezone) "
                "VALUES (%s, 'ruling-201-nonfictional', 'Alderbrook College', false, 'UTC') "
                "ON CONFLICT (tenant_id) DO NOTHING",
                (REAL_TENANT,),
            )
            seed_approver_cur(cur, REAL_TENANT, APPROVER)
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (db_util.TENANT,))
            cur.execute(
                "UPDATE spine.tenants SET synthetic = true, timezone = COALESCE(timezone, 'UTC') "
                "WHERE tenant_id = %s",
                (db_util.TENANT,),
            )
            cur.execute("SELECT release_id FROM spine.ontology_types WHERE kind = 'edge' LIMIT 1")
            ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, ratified_at, note) "
                "VALUES (%s, 'graph', 'founder (ruling 201)', '2026-10-01', 'ruling 201 witness') "
                "ON CONFLICT (release_id) DO NOTHING",
                (RELEASE,),
            )
            for tenant_id in (REAL_TENANT, db_util.TENANT):
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
                cur.execute(
                    "INSERT INTO spine.graph_releases (tenant_id, release_id, ontology_release, "
                    "compiled_from) VALUES (%s, %s, %s, %s) ON CONFLICT DO NOTHING",
                    (
                        tenant_id,
                        RELEASE,
                        ontology,
                        '{"source":"synthetic fixture","ingestion_run":"r201"}',
                    ),
                )
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, ontology_release, "
                    "node_id, node_type, label, epistemic_class, provenance) "
                    "VALUES (%s, %s, %s, %s, 'space', 'Cedar Hall', 'asserted_fact', "
                    "'{\"source_document\":\"plan.pdf\"}') ON CONFLICT DO NOTHING",
                    (tenant_id, RELEASE, ontology, SPACE_ID),
                )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (db_util.TENANT,))

    def _use_tenant(self, tenant_id: str) -> None:
        """Switch both HTTP env and DB session tenant, restoring fictional control at cleanup."""
        os.environ["SPINE_TENANT_ID"] = tenant_id
        self.client.cookies.clear()
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))

        def _restore():
            os.environ["SPINE_TENANT_ID"] = db_util.TENANT
            self.client.cookies.clear()
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (db_util.TENANT,))

        self.addCleanup(_restore)

    def _assert_no_receipt_drafts(self, body: str) -> None:
        from packages.spine import ride_back
        from packages.spine.api import receipt_door

        unescaped = html.unescape(body)
        self.assertNotIn(receipt_door.NOT_SEATED, unescaped)
        # `ride_back._html` adds the single shell footer `DRAFT, not locked`; no other DRAFT text may appear.
        self.assertEqual(unescaped.count(ride_back.DRAFT_MARK), 1)
        self.assertNotIn("DRAFT", unescaped.replace(ride_back.DRAFT_MARK, ""))
        forbidden = (
            *receipt_door.DRAFTS.values(),
            receipt_door.NO_NEED_TO_REPORT_AGAIN,
            receipt_door.ANYONE_WITH_THE_LINK,
            receipt_door.CONTEST_LABEL,
            receipt_door.CONTEST_BUTTON,
        )
        for text in forbidden:
            self.assertNotIn(text, unescaped)

    def _assert_no_ask_drafts(self, body: str) -> None:
        from packages.spine import ride_back
        from packages.spine.api import ask_door, receipt_door

        unescaped = html.unescape(body)
        self.assertNotIn(receipt_door.NOT_SEATED, unescaped)
        self.assertEqual(unescaped.count(ride_back.DRAFT_MARK), 1)
        self.assertNotIn("DRAFT", unescaped.replace(ride_back.DRAFT_MARK, ""))
        forbidden = (
            *ask_door.ASK_DRAFTS.values(),
            ask_door.CONTROL,
            ask_door.REPORT_SENT,
            ask_door.REPORT_QUEUED,
            ask_door.RECEIPT_SAID,
            ask_door.RECEIPT_LABEL,
            *receipt_door.DEFLECTION_SAYS,
        )
        for text in forbidden:
            self.assertNotIn(text, unescaped)

    def _seed_sent_notice(self, tenant_id: str, member_ref: str, phone: str) -> tuple[str, str, str, str]:
        """Draft, approve, and dispatch one urgent notice on `tenant_id`; return (card, notice, token, words)."""
        from packages.spine.notify.compose import record_approval
        from packages.spine.notify.draft import assess_and_draft
        from packages.spine.notify.send import run_send

        self._use_tenant(tenant_id)
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base) VALUES (%s, 'triaged') RETURNING card_id",
                (tenant_id,),
            )
            card_id = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.memberships (tenant_id, member_ref, entity_ref, relation, "
                "valid_from, source, as_of, mirrored_at) "
                "VALUES (%s, %s, %s, 'residence', %s, 'sis.housing', %s, %s)",
                (
                    tenant_id,
                    member_ref,
                    SPACE_ID,
                    NOW - timedelta(days=30),
                    NOW - timedelta(hours=1),
                    NOW,
                ),
            )
            cur.execute(
                "INSERT INTO spine.member_contacts (tenant_id, member_ref, channel, endpoint, "
                "source, as_of, mirrored_at) "
                "VALUES (%s, %s, 'sms', %s, 'sis.contacts', %s, %s)",
                (tenant_id, member_ref, phone, NOW - timedelta(hours=1), NOW),
            )
        drafted = assess_and_draft(
            self.conn,
            tenant_id=tenant_id,
            card_id=card_id,
            entities=[SPACE_ID],
            owner_ref="ops-lead",
            now=NOW,
            urgency="urgent",
        )
        notice_id = drafted["notice_id"]
        self.assertIsNotNone(notice_id, "fixture did not draft a notice")
        record_approval(
            self.conn,
            tenant_id=tenant_id,
            notice_id=notice_id,
            approver_ref=APPROVER,
            reason="Cedar Hall notice required for Ruling 201 witness",
        )
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.outbox (tenant_id, side_effect_type, payload_ref) "
                "VALUES (%s, 'notice.dispatch', %s) RETURNING outbox_id",
                (tenant_id, json.dumps({"notice_id": notice_id})),
            )
            outbox_id = str(cur.fetchone()[0])
            # Read the database's own clock once so `expiry = send_clock + 7 days` stays strictly
            # ahead of PostgreSQL `clock_timestamp()` (`NOTICE_OPEN_FOR_HANDOFF`) and `/n/{token}`.
            cur.execute("SELECT now()")
            send_clock = cur.fetchone()[0]
        adapter = _RecordingSmsAdapter()
        run_send(
            self.conn,
            tenant_id=tenant_id,
            outbox_id=outbox_id,
            claimant=f"w-r201-{member_ref}",
            adapter=adapter,
            send_clock=send_clock,
        )
        self.assertEqual(len(adapter.sent), 1, "fixture did not dispatch SMS")
        signed_words = adapter.sent[0][1].rsplit("\n", 1)[0]
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT page_token::text FROM spine.delivery_projections "
                "WHERE tenant_id = %s AND notice_id = %s AND recipient_ref = %s",
                (tenant_id, notice_id, member_ref),
            )
            token = cur.fetchone()[0]
        return card_id, notice_id, token, signed_words

    # ── Surface 1: POST /api/reports ─────────────────────────────────────────
    def test_1_report_door_keeps_intake_and_emergency_redirect_while_withholding_receipt_outside_fictional(self):
        """K4: calm & emergency reports land on `synthetic = false` (emergency_redirect fires) with receipt=None."""
        from packages.spine.api import receipt_door

        self._use_tenant(REAL_TENANT)
        calm_real = self.client.post(
            "/api/reports",
            json={
                "reporter_ref": "r201-calm@example.edu",
                "content_text": "A hallway light in Cedar Hall is flickering.",
            },
        )
        self.assertEqual(calm_real.status_code, 200, calm_real.text)
        calm_body = calm_real.json()
        self.assertEqual(calm_body["disposition"], "admitted")
        self.assertIsNotNone(calm_body["report_id"])
        self.assertIsNotNone(calm_body["card_id"])
        self.assertIs(calm_body["emergency_redirect"], False)
        self.assertIsNone(calm_body["receipt"], "unseated receipt capability leaked on real campus")

        emerg_real = self.client.post(
            "/api/reports",
            json={
                "reporter_ref": "r201-emerg@example.edu",
                "content_text": "There is smoke in the Cedar Hall stairwell right now.",
            },
        )
        self.assertEqual(emerg_real.status_code, 200, emerg_real.text)
        emerg_body = emerg_real.json()
        self.assertEqual(emerg_body["disposition"], "admitted")
        self.assertIs(emerg_body["emergency_redirect"], True, "life-safety redirect withheld on real campus")
        self.assertIsNone(emerg_body["receipt"], "unseated receipt leaked on real-campus emergency")
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT overlay FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
                (REAL_TENANT, emerg_body["card_id"]),
            )
            self.assertEqual(cur.fetchone()[0], "engaged")

        # Control on fictional campus: receipt is returned.
        self._use_tenant(db_util.TENANT)
        calm_fict = self.client.post(
            "/api/reports",
            json={
                "reporter_ref": "r201-fictional@example.edu",
                "content_text": "A hallway light in Meridian Hall is flickering.",
            },
        )
        self.assertEqual(calm_fict.status_code, 200, calm_fict.text)
        fict_body = calm_fict.json()
        self.assertEqual(fict_body["disposition"], "admitted")
        self.assertIsNotNone(fict_body["receipt"])
        self.assertEqual(
            receipt_door.read(fict_body["receipt"], db_util.TENANT),
            fict_body["report_id"],
        )

    # ── Surface 2: GET /r/{receipt} & POST /r/{receipt} ──────────────────────
    def test_2_receipt_door_get_and_post_refuse_unseated_drafts_outside_fictional(self):
        """K5: valid minted receipt on `synthetic = false` returns 404 on GET & POST with zero drafts/appeals."""
        from packages.spine import ride_back
        from packages.spine.api import receipt_door

        self._use_tenant(REAL_TENANT)
        filed = self.client.post(
            "/api/reports",
            json={
                "reporter_ref": "r201-receipt@example.edu",
                "content_text": "The Cedar Hall east ramp handrail is loose.",
            },
        )
        self.assertEqual(filed.status_code, 200, filed.text)
        report_id = filed.json()["report_id"]
        self.assertIsNone(filed.json()["receipt"])

        # Mint a cryptographically valid receipt for this real-campus report directly.
        minted = receipt_door.token(REAL_TENANT, report_id)
        self.assertEqual(receipt_door.read(minted, REAL_TENANT), report_id)

        got = self.client.get(f"/r/{minted}")
        self.assertEqual(got.status_code, 404)
        self.assertEqual(got.text, receipt_door.refused_page())
        self.assertIn(ride_back.SAFETY, got.text)
        self._assert_no_receipt_drafts(got.text)

        posted = self.client.post(
            f"/r/{minted}",
            content=b"why=This+report+was+handled+wrongly",
            headers={"content-type": "application/x-www-form-urlencoded"},
        )
        self.assertEqual(posted.status_code, 404)
        self.assertEqual(posted.text, receipt_door.refused_page())
        self._assert_no_receipt_drafts(posted.text)

        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.appeals WHERE tenant_id = %s", (REAL_TENANT,))
            self.assertEqual(cur.fetchone()[0], 0, "POST /r/{receipt} wrote an appeal on real campus")

        # Control on fictional campus: GET and POST /r/{receipt} succeed (200) with NOT_SEATED and an appeal row.
        from packages.spine import appeal

        self._use_tenant(db_util.TENANT)
        fict = self.client.post(
            "/api/reports",
            json={
                "reporter_ref": "r201-receipt-fict@example.edu",
                "content_text": "The Meridian Hall west ramp handrail is loose.",
            },
        )
        self.assertEqual(fict.status_code, 200, fict.text)
        fict_body = fict.json()
        fict_receipt = fict_body["receipt"]
        fict_report_id = fict_body["report_id"]
        self.assertIsNotNone(fict_receipt)
        fict_get = self.client.get(f"/r/{fict_receipt}")
        self.assertEqual(fict_get.status_code, 200)
        self.assertIn(receipt_door.NOT_SEATED, fict_get.text)
        self.assertIn(receipt_door.DRAFTS["received"], fict_get.text)

        fict_post = self.client.post(
            f"/r/{fict_receipt}",
            content=b"why=This+fictional+report+was+handled+wrongly",
            headers={"content-type": "application/x-www-form-urlencoded"},
        )
        self.assertEqual(fict_post.status_code, 200, fict_post.text)
        self.assertIn(receipt_door.NOT_SEATED, fict_post.text)
        self.assertIn(appeal.UNHELD, fict_post.text)
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT count(*) FROM spine.appeals "
                "WHERE tenant_id = %s AND concerns->>'report_id' = %s",
                (db_util.TENANT, fict_report_id),
            )
            self.assertEqual(
                cur.fetchone()[0],
                1,
                "fictional POST /r/{receipt} did not create a live spine.appeals row",
            )

    # ── Surface 3: GET/POST /ask, GET /ask/{token}, POST /ask/report ─────────
    def test_3_ask_door_refuses_all_four_routes_and_writes_nothing_outside_fictional(self):
        """K6: every `/ask` route answers 404 with safety line alone and zero DB rows on `synthetic = false`."""
        from packages.spine import record_requests, ride_back
        from packages.spine.api import ask_door, receipt_door

        self._use_tenant(REAL_TENANT)
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.record_requests WHERE tenant_id = %s", (REAL_TENANT,))
            self.assertEqual(cur.fetchone()[0], 0)
            cur.execute("SELECT count(*) FROM spine.reports WHERE tenant_id = %s", (REAL_TENANT,))
            reports_before = cur.fetchone()[0]

        expected_page = ask_door.not_here().body.decode("utf-8")
        self.assertIn(ride_back.SAFETY, expected_page)
        self._assert_no_ask_drafts(expected_page)

        valid_shape_token, _ = record_requests.new_token()
        probes = (
            ("GET", "/ask", None),
            ("POST", "/ask", b"words=What+does+the+campus+hold+about+me%3F"),
            ("POST", "/ask", b"words=There+is+smoke+in+Cedar+Hall+what+do+you+hold%3F"),
            ("GET", f"/ask/{valid_shape_token}", None),
            ("GET", "/ask/short", None),
            ("POST", "/ask/report", b"words=There+is+smoke+in+Cedar+Hall"),
        )
        for method, path, body in probes:
            with self.subTest(method=method, path=path):
                headers = (
                    {}
                    if body is None
                    else {"content-type": "application/x-www-form-urlencoded"}
                )
                resp = self.client.request(
                    method, path, content=body, headers=headers, follow_redirects=False
                )
                self.assertEqual(resp.status_code, 404)
                self.assertEqual(resp.text, expected_page)
                self._assert_no_ask_drafts(resp.text)

        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.record_requests WHERE tenant_id = %s", (REAL_TENANT,))
            self.assertEqual(cur.fetchone()[0], 0, "POST /ask wrote a record_requests row on real campus")
            cur.execute("SELECT count(*) FROM spine.reports WHERE tenant_id = %s", (REAL_TENANT,))
            self.assertEqual(cur.fetchone()[0], reports_before, "POST /ask/report wrote a report on real campus")

        # Control on fictional campus: GET /ask and POST /ask succeed with NOT_SEATED.
        self._use_tenant(db_util.TENANT)
        ask_get = self.client.get("/ask")
        self.assertEqual(ask_get.status_code, 200)
        self.assertIn(receipt_door.NOT_SEATED, ask_get.text)
        self.assertIn(ask_door.ASK_DRAFTS["N-5"], ask_get.text)

        ask_post = self.client.post(
            "/ask",
            content=b"words=What+records+does+the+fictional+campus+hold+for+me%3F",
            headers={"content-type": "application/x-www-form-urlencoded"},
        )
        self.assertEqual(ask_post.status_code, 200)
        self.assertIn(receipt_door.NOT_SEATED, ask_post.text)
        self.assertIn(ask_door.ASK_DRAFTS["N-9"], ask_post.text)
        match = re.search(r'href="(/ask/[A-Za-z0-9_-]{43})"', ask_post.text)
        self.assertIsNotNone(match, "fictional POST /ask did not render /ask/{token} link")
        ask_read = self.client.get(match.group(1))
        self.assertEqual(ask_read.status_code, 200)
        self.assertIn(receipt_door.NOT_SEATED, ask_read.text)

        ask_report = self.client.post(
            "/ask/report",
            content=b"words=There+is+smoke+in+Meridian+Hall+now",
            headers={"content-type": "application/x-www-form-urlencoded"},
        )
        self.assertEqual(ask_report.status_code, 200, ask_report.text)
        self.assertIn(receipt_door.NOT_SEATED, ask_report.text)
        self.assertIn(ask_door.REPORT_SENT, ask_report.text)
        self.assertIn(ask_door.RECEIPT_SAID, ask_report.text)
        self.assertIsNotNone(
            re.search(r'href="/r/[A-Za-z0-9_-]{43}"', ask_report.text),
            "fictional POST /ask/report did not render a /r/{receipt} link",
        )

    # ── Surface 4: GET /n/{token} (notice page) ──────────────────────────────
    def test_4_notice_page_withholds_unseated_notice_drafts_outside_fictional(self):
        """K7: `GET /n/{token}` withholds all `NOTICE_DRAFTS` and `DRAFT` on `synthetic = false`."""
        from packages.spine.api import receipt_door

        real_card, real_notice, real_token, real_words = self._seed_sent_notice(
            REAL_TENANT, "r201-res-real", PHONE_NOTICE_REAL
        )
        fict_card, fict_notice, fict_token, fict_words = self._seed_sent_notice(
            db_util.TENANT, "r201-res-fict", PHONE_NOTICE_FICTIONAL
        )

        # 4a. Active signed notice: real campus shows approved words, zero NOTICE_DRAFTS, zero DRAFT.
        self._use_tenant(REAL_TENANT)
        real_resp = self.client.get(f"/n/{real_token}")
        self.assertEqual(real_resp.status_code, 200, real_resp.text)
        self.assertIn(html.escape(real_words, quote=True), real_resp.text)
        for text in self.api.NOTICE_DRAFTS.values():
            self.assertNotIn(text, html.unescape(real_resp.text))
        self.assertNotIn(receipt_door.NOT_SEATED, real_resp.text)
        self.assertNotIn("DRAFT", real_resp.text)

        # Control on fictional campus: renders label draft + NOT_SEATED.
        self._use_tenant(db_util.TENANT)
        fict_resp = self.client.get(f"/n/{fict_token}")
        self.assertEqual(fict_resp.status_code, 200, fict_resp.text)
        self.assertIn(html.escape(fict_words, quote=True), fict_resp.text)
        self.assertIn(self.api.NOTICE_DRAFTS["label"], fict_resp.text)
        self.assertIn(receipt_door.NOT_SEATED, fict_resp.text)

        # 4b. Withheld notice (correction naming notice): real campus emits zero NOTICE_DRAFTS / zero DRAFT;
        # fictional campus emits NOTICE_DRAFTS["corrected"] + NOT_SEATED.
        for tenant_id, card_id, notice_id in (
            (REAL_TENANT, real_card, real_notice),
            (db_util.TENANT, fict_card, fict_notice),
        ):
            self._use_tenant(tenant_id)
            with self.conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) "
                    "VALUES (%s, %s, 'correction.issued', %s)",
                    (
                        tenant_id,
                        card_id,
                        json.dumps(
                            {
                                "corrects_notice_id": notice_id,
                                "reason": "ruling 201 withholding witness",
                                "harmed_recipients": [],
                                "_actor": {"type": "human", "ref": APPROVER},
                            }
                        ),
                    ),
                )

        self._use_tenant(REAL_TENANT)
        real_withheld = self.client.get(f"/n/{real_token}")
        self.assertEqual(real_withheld.status_code, 200, real_withheld.text)
        self.assertNotIn(real_words, html.unescape(real_withheld.text))
        for text in self.api.NOTICE_DRAFTS.values():
            self.assertNotIn(text, html.unescape(real_withheld.text))
        self.assertNotIn(receipt_door.NOT_SEATED, real_withheld.text)
        self.assertNotIn("DRAFT", real_withheld.text)

        self._use_tenant(db_util.TENANT)
        fict_withheld = self.client.get(f"/n/{fict_token}")
        self.assertEqual(fict_withheld.status_code, 200, fict_withheld.text)
        self.assertNotIn(fict_words, html.unescape(fict_withheld.text))
        self.assertIn(self.api.NOTICE_DRAFTS["corrected"], html.unescape(fict_withheld.text))
        self.assertIn(receipt_door.NOT_SEATED, fict_withheld.text)

    # ── Surface 5: POST /webhooks/sms/inbound (Spanish + STOP ALL) ───────────
    def test_5_sms_inbound_withholds_spanish_and_stop_all_drafts_outside_fictional(self):
        """K8: on `synthetic = false`, Spanish emergency gets English redirect alone; STOP ALL emits no DRAFT."""
        from packages.spine.api import receipt_door

        spanish_danger = "Huele a humo en el pasillo de Cedar Hall"

        # Seed matched members on both campuses for STOP ALL verification.
        for tenant_id, ref, phone, email in (
            (REAL_TENANT, "r201-sms-real", PHONE_SMS_STOP_ALL_REAL, "r201-real@example.edu"),
            (db_util.TENANT, "r201-sms-fict", PHONE_SMS_STOP_ALL_FICTIONAL, "r201-fict@example.edu"),
        ):
            self._use_tenant(tenant_id)
            with self.conn.cursor() as cur:
                for channel, endpoint in (("sms", phone), ("email", email)):
                    cur.execute(
                        "INSERT INTO spine.member_contacts (tenant_id, member_ref, channel, endpoint, "
                        "source, as_of, mirrored_at) VALUES (%s, %s, %s, %s, 'sis.contacts', %s, %s)",
                        (tenant_id, ref, channel, endpoint, NOW - timedelta(hours=1), NOW),
                    )

        # Non-fictional campus: Spanish tripwire keeps English redirect, zero Spanish/DRAFT.
        self._use_tenant(REAL_TENANT)
        es_real = self.client.post(
            "/webhooks/sms/inbound",
            json={"from_number": PHONE_SMS_ES_REAL, "body": spanish_danger},
        )
        self.assertEqual(es_real.status_code, 200, es_real.text)
        es_real_body = es_real.json()
        self.assertEqual(es_real_body["disposition"], "admitted")
        self.assertIs(es_real_body["emergency_redirect"], True)
        self.assertEqual(
            es_real_body["reply"],
            self.api.SMS_EMERGENCY_REDIRECT + " Your report was received.",
        )
        self.assertNotIn(self.api.SMS_ES_REDIRECT, es_real_body["reply"])
        self.assertNotIn(self.api.SMS_ES_RECEIVED, es_real_body["reply"])
        self.assertNotIn(self.api.SMS_ES_QUEUED, es_real_body["reply"])
        self.assertNotIn(receipt_door.NOT_SEATED, es_real_body["reply"])
        self.assertNotIn("DRAFT", es_real_body["reply"])

        # Non-fictional campus (#2322): unseated STOP_ALL DRAFT and email stop stay off
        # (Ruling 201), while seated SMS STOP records the SMS opt-out and files 0 reports.
        sa_real = self.client.post(
            "/webhooks/sms/inbound",
            json={"from_number": PHONE_SMS_STOP_ALL_REAL, "body": "STOP ALL"},
        )
        self.assertEqual(sa_real.status_code, 200, sa_real.text)
        sa_real_body = sa_real.json()
        self.assertEqual(
            sa_real_body,
            {
                "reply": self.api.SMS_STOP_REPLY,
                "disposition": "consent",
                "emergency_redirect": False,
            },
        )
        self.assertNotIn(self.api.SMS_STOP_ALL_DRAFT, sa_real_body["reply"])
        self.assertNotIn(receipt_door.NOT_SEATED, sa_real_body["reply"])
        self.assertNotIn("DRAFT", sa_real_body["reply"])
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT channel, opted_out FROM spine.member_contacts "
                "WHERE tenant_id = %s AND member_ref = 'r201-sms-real' AND superseded_at IS NULL "
                "ORDER BY channel",
                (REAL_TENANT,),
            )
            self.assertEqual(cur.fetchall(), [("email", False), ("sms", True)])
            cur.execute(
                "SELECT suppressed, source FROM spine.channel_suppressions "
                "WHERE tenant_id = %s AND endpoint = %s AND superseded_at IS NULL",
                (REAL_TENANT, PHONE_SMS_STOP_ALL_REAL),
            )
            self.assertEqual(cur.fetchall(), [(True, "sms_stop")])
            cur.execute(
                "SELECT (SELECT count(*) FROM spine.reports "
                "        WHERE tenant_id = %s AND reporter_ref = %s) "
                "     + (SELECT count(*) FROM spine.intake_overflow "
                "        WHERE tenant_id = %s AND payload->>'reporter_ref' = %s)",
                (REAL_TENANT, PHONE_SMS_STOP_ALL_REAL, REAL_TENANT, PHONE_SMS_STOP_ALL_REAL),
            )
            self.assertEqual(
                cur.fetchone()[0],
                0,
                "STOP ALL on real campus must not file an incident report (#2322)",
            )

        # Control on fictional campus: both Spanish tripwire and STOP ALL carry NOT_SEATED.
        self._use_tenant(db_util.TENANT)
        es_fict = self.client.post(
            "/webhooks/sms/inbound",
            json={"from_number": PHONE_SMS_ES_FICTIONAL, "body": spanish_danger},
        )
        self.assertEqual(es_fict.status_code, 200, es_fict.text)
        es_fict_body = es_fict.json()
        self.assertIs(es_fict_body["emergency_redirect"], True)
        self.assertIn(self.api.SMS_EMERGENCY_REDIRECT, es_fict_body["reply"])
        self.assertIn(self.api.SMS_ES_REDIRECT, es_fict_body["reply"])
        self.assertIn(receipt_door.NOT_SEATED, es_fict_body["reply"])

        sa_fict = self.client.post(
            "/webhooks/sms/inbound",
            json={"from_number": PHONE_SMS_STOP_ALL_FICTIONAL, "body": "STOP ALL"},
        )
        self.assertEqual(sa_fict.status_code, 200, sa_fict.text)
        self.assertEqual(
            sa_fict.json(),
            {
                "reply": self.api.SMS_STOP_ALL_REPLY,
                "disposition": "consent",
                "emergency_redirect": False,
            },
        )

    # ── Surface 6: member_sign_in.lane (one-time code door) ──────────────────
    def test_6_member_sign_in_lane_refuses_outside_fictional_and_sends_zero_sms(self):
        """K9: `member_sign_in.lane` returns `{'enclosure': 'not_fictional'}` and sends zero SMS on real campus."""
        from packages.spine import member_sign_in
        from packages.spine.api import member_code
        from packages.spine.notify.budget import SendBudget

        def _seed_member_and_queue(tenant_id: str, ref: str, phone: str) -> bytes:
            self._use_tenant(tenant_id)
            with self.conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO spine.memberships (tenant_id, member_ref, entity_ref, relation, "
                    "valid_from, source, as_of) "
                    "VALUES (%s, %s, %s, 'residence', now() - interval '30 days', 'sis.housing', "
                    "now() - interval '1 hour')",
                    (tenant_id, ref, CODE_SPACE_ID),
                )
                cur.execute(
                    "INSERT INTO spine.member_contacts (tenant_id, member_ref, channel, endpoint, "
                    "source, as_of, mirrored_at) "
                    "VALUES (%s, %s, 'sms', %s, 'sis.contacts', now() - interval '1 hour', now())",
                    (tenant_id, ref, phone),
                )
            challenge = secrets.token_bytes(32)
            member_sign_in.request(
                self.conn,
                tenant_id=tenant_id,
                challenge_hash=hashlib.sha256(challenge).digest(),
                endpoint=phone,
            )
            return member_sign_in.handle_mac(SESSION_SECRET.encode("utf-8"), tenant_id, phone)

        # Non-fictional campus: enclosure refuses, queued row stays untouched, zero SMS sent.
        real_mac = _seed_member_and_queue(REAL_TENANT, "r201-code-real", PHONE_CODE_REAL)
        real_adapter = _RecordingSmsAdapter()
        real_out = member_sign_in.lane(
            self.conn,
            tenant_id=REAL_TENANT,
            adapter=real_adapter,
            budget=SendBudget(member_sign_in.MEMBER_CODE_BUDGET_SECONDS, clock=_VirtualClock()),
        )
        self.assertEqual(real_out, {"enclosure": "not_fictional"})
        self.assertEqual(real_adapter.sent, [], "CODE_MESSAGE left the box on a non-fictional campus")
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT state, outcome, contact_ids IS NULL, code_mac IS NOT NULL "
                "FROM spine.member_sign_ins WHERE tenant_id = %s AND handle_mac = %s",
                (REAL_TENANT, real_mac),
            )
            self.assertEqual(cur.fetchall(), [("queued", None, False, False)])

        # Control on fictional campus: lane sends one SMS carrying CODE_MESSAGE and marks row done/sent.
        fict_mac = _seed_member_and_queue(db_util.TENANT, "r201-code-fict", PHONE_CODE_FICTIONAL)
        fict_adapter = _RecordingSmsAdapter()
        fict_out = member_sign_in.lane(
            self.conn,
            tenant_id=db_util.TENANT,
            adapter=fict_adapter,
            budget=SendBudget(member_sign_in.MEMBER_CODE_BUDGET_SECONDS, clock=_VirtualClock()),
        )
        self.assertEqual(fict_out, {"sent": 1})
        self.assertEqual(len(fict_adapter.sent), 1)
        endpoint, body, _client_ref = fict_adapter.sent[0]
        self.assertEqual(endpoint, PHONE_CODE_FICTIONAL)
        code_match = re.search(r"code is ([0-9]{8})\.", body)
        self.assertIsNotNone(code_match, body)
        expected_body = (
            member_code.CODE_MESSAGE.replace("{code}", code_match.group(1)).replace(
                "{minutes}", str(member_sign_in.CODE_MINUTES)
            )
        )
        self.assertEqual(body, expected_body)
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT state, outcome, contact_ids IS NULL, code_mac IS NOT NULL "
                "FROM spine.member_sign_ins WHERE tenant_id = %s AND handle_mac = %s",
                (db_util.TENANT, fict_mac),
            )
            self.assertEqual(cur.fetchall(), [("done", "sent", True, True)])


if __name__ == "__main__":
    unittest.main()
