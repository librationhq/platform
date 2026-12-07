"""Phase 3 [P1] Live PostgreSQL 18 tests for #504 subject-access redaction & direct road.

Runs end-to-end against PostgreSQL 18 (migrations 0001..0153) under the real
runtime role `spine_app` (NOSUPERUSER, NOBYPASSRLS, FORCE ROW LEVEL SECURITY)
plus owner/replica-mode probes for `ENABLE ALWAYS` append-only immutability.

Fictional data only (@example.edu, 555-01xx). Clocks are explicit
timezone-aware datetimes passed into every call; wall clock is never relied on
for eligibility or expiry decisions.
"""
from __future__ import annotations

import hashlib
import json
import pathlib
import secrets
import sys
import unittest
import uuid
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import record_requests, subject_access as sa  # noqa: E402
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
T2 = "00000000-0000-4000-8000-000000000504"

ALICE_REF = "member-alice-504pg"
ALICE_EMAIL = "alice.504pg@example.edu"
ALICE_PHONE = "+12015550141"

BOB_REF = "member-bob-504pg"
BOB_EMAIL = "bob.504pg@example.edu"
BOB_PHONE = "+12015550188"

CAROL_REF = "member-carol-504pg"
CAROL_EMAIL = "carol.504pg@example.edu"
CAROL_PHONE = "+12015550189"

SHIELD_SEAT = "shield-officer"  # 0137's seeded active fictional shield seat on T1
DIRECT_ACTOR = "libration-direct:ombuds-504"
COMMITMENT_KEY = b"0123456789abcdef0123456789abcdef"


class SubjectAccessDirectRoadPgTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.owner = psycopg.connect(db_util.DSN, autocommit=True)
        cls._seed_tenants_and_scene()

    @classmethod
    def tearDownClass(cls):
        cls.owner.close()
        db_util.stop_db()

    @classmethod
    def _seed_tenants_and_scene(cls):
        with cls.owner.cursor() as cur:
            # Second fictional campus T2 (no active shield seats)
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                "VALUES (%s, 'subject-access-t2', 'Fictional Annex Campus', true) "
                "ON CONFLICT (tenant_id) DO NOTHING",
                (T2,),
            )

            # Seed T1 (0137 already seeds active shield-officer & shield-backup on T1)
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute("SELECT now()")
            (cls.db_now,) = cur.fetchone()

            # Member contacts for Alice and Bob on T1
            cls.alice_contact_id = str(uuid.uuid4())
            cls.bob_contact_id = str(uuid.uuid4())
            cur.execute(
                "INSERT INTO spine.member_contacts "
                "(contact_id, tenant_id, member_ref, channel, endpoint, source, as_of, mirrored_at) "
                "VALUES "
                "(%s, %s, %s, 'sms', %s, 'sis.seed', %s, %s), "
                "(gen_random_uuid(), %s, %s, 'email', %s, 'sis.seed', %s, %s), "
                "(%s, %s, %s, 'sms', %s, 'sis.seed', %s, %s), "
                "(gen_random_uuid(), %s, %s, 'email', %s, 'sis.seed', %s, %s)",
                (
                    cls.alice_contact_id, T1, ALICE_REF, ALICE_PHONE, cls.db_now, cls.db_now,
                    T1, ALICE_REF, ALICE_EMAIL, cls.db_now, cls.db_now,
                    cls.bob_contact_id, T1, BOB_REF, BOB_PHONE, cls.db_now, cls.db_now,
                    T1, BOB_REF, BOB_EMAIL, cls.db_now, cls.db_now,
                ),
            )

            # Active member sessions for Alice and Bob (valid for 60 days around db_now)
            cls.alice_session = "sess-alice-" + secrets.token_hex(16)
            cls.bob_session = "sess-bob-" + secrets.token_hex(16)
            cls.expired_session = "sess-expired-" + secrets.token_hex(16)
            cls.ended_session = "sess-ended-" + secrets.token_hex(16)

            sess_start = cls.db_now - timedelta(hours=1)
            sess_end = cls.db_now + timedelta(days=60)
            for tok, mref, cid, st, en in (
                (cls.alice_session, ALICE_REF, cls.alice_contact_id, sess_start, sess_end),
                (cls.bob_session, BOB_REF, cls.bob_contact_id, sess_start, sess_end),
                (cls.expired_session, ALICE_REF, cls.alice_contact_id,
                 cls.db_now - timedelta(hours=4), cls.db_now - timedelta(hours=2)),
                (cls.ended_session, ALICE_REF, cls.alice_contact_id, sess_start, sess_end),
            ):
                cur.execute(
                    "INSERT INTO spine.member_sign_ins "
                    "(tenant_id, kind, channel, token_hash, member_ref, contact_id, proof, started_at, ends_at) "
                    "VALUES (%s, 'session', 'sms', %s, %s, %s, 'code_sms', %s, %s)",
                    (T1, hashlib.sha256(tok.encode("utf-8")).digest(), mref, cid, st, en),
                )
            cur.execute(
                "UPDATE spine.member_sign_ins SET ended_at = %s, ended_why = 'signed_out' "
                "WHERE tenant_id = %s AND token_hash = %s",
                (cls.db_now, T1, hashlib.sha256(cls.ended_session.encode("utf-8")).digest()),
            )

            # Shared card with Alice's + Bob's reports, notices/deliveries, appeals, and sealed events
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base, resolve) "
                "VALUES (%s, 'active', 'in_progress') RETURNING card_id",
                (T1,),
            )
            cls.shared_card = str(cur.fetchone()[0])

            cur.execute(
                "INSERT INTO spine.reports "
                "(tenant_id, card_id, source_channel, reporter_ref, verification_tier, "
                "intake_priority, content_text, provenance) "
                "VALUES (%s, %s, 'member_web', %s, 'authenticated_member', 'normal', %s, '{}'::jsonb) "
                "RETURNING report_id",
                (
                    T1,
                    cls.shared_card,
                    ALICE_EMAIL,
                    f"Ramp hazard near Loop Hall. Witness {BOB_EMAIL} called from {BOB_PHONE} ({BOB_REF}). "
                    f"Reach me at {ALICE_EMAIL}.",
                ),
            )
            cls.alice_report_id = str(cur.fetchone()[0])

            cur.execute(
                "INSERT INTO spine.reports "
                "(tenant_id, card_id, source_channel, reporter_ref, verification_tier, "
                "intake_priority, content_text, provenance) "
                "VALUES (%s, %s, 'member_web', %s, 'unverified', 'normal', %s, '{}'::jsonb) "
                "RETURNING report_id",
                (T1, cls.shared_card, BOB_EMAIL, "BOB_PRIVATE_REPORT_TEXT_NEVER_DISCLOSE"),
            )
            cls.bob_report_id = str(cur.fetchone()[0])

            # Audience + notice + delivery receipts for Alice and Bob
            cur.execute(
                "INSERT INTO spine.audiences (tenant_id, card_id, audience_idx, status) "
                "VALUES (%s, %s, 0, 'served')",
                (T1, cls.shared_card),
            )
            cur.execute(
                "INSERT INTO spine.notices (tenant_id, card_id, audience_idx, state, owner_ref) "
                "VALUES (%s, %s, 0, 'draft', 'seat-safety-ops') RETURNING notice_id",
                (T1, cls.shared_card),
            )
            notice_id = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.delivery_projections "
                "(tenant_id, notice_id, recipient_ref, channel, state, receipt_ref, endpoint) "
                "VALUES "
                "(%s, %s, %s, 'sms', 'gateway_accepted', 'rcpt-alice-504pg', %s), "
                "(%s, %s, %s, 'sms', 'gateway_accepted', 'rcpt-bob-secret-504pg', %s)",
                (
                    T1, notice_id, ALICE_REF, ALICE_PHONE,
                    T1, notice_id, BOB_REF, BOB_PHONE,
                ),
            )

            # Appeals for Alice and Bob on the shared card
            cur.execute(
                "INSERT INTO spine.appeals (tenant_id, card_id, opened_by, concerns, state) "
                "VALUES "
                "(%s, %s, %s, %s::jsonb, 'opened'), "
                "(%s, %s, %s, %s::jsonb, 'opened')",
                (
                    T1, cls.shared_card, ALICE_REF,
                    json.dumps({"note": f"Do not confuse with {BOB_EMAIL} or {BOB_PHONE}"}),
                    T1, cls.shared_card, BOB_REF,
                    json.dumps({"note": "BOB_PRIVATE_APPEAL_TEXT_NEVER_DISCLOSE"}),
                ),
            )

            # Sealed events on the shared card (Alice's report, Bob's report, operator note)
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) VALUES "
                "(%s, %s, 'report.received', %s::jsonb), "
                "(%s, %s, 'report.received', %s::jsonb), "
                "(%s, %s, 'notice.approved', %s::jsonb)",
                (
                    T1, cls.shared_card,
                    json.dumps({"channel": "member_web", "tier": "authenticated_member",
                                "_actor": {"type": "human", "ref": ALICE_EMAIL}}),
                    T1, cls.shared_card,
                    json.dumps({"channel": "member_web", "reporter_ref": BOB_EMAIL,
                                "note": f"Witness {BOB_REF} at {BOB_PHONE}",
                                "_actor": {"type": "human", "ref": f"reporter-of:{cls.bob_report_id}"}}),
                    T1, cls.shared_card,
                    json.dumps({"notice_id": notice_id, "approval_id": str(uuid.uuid4()),
                                "operator_note": f"Spoke with {BOB_EMAIL}",
                                "_actor": {"type": "human", "ref": "ops-lead"}}),
                ),
            )
        fold_staging(cls.owner, tenant_id=T1)

        # Seed T2 (Carol + no active shield seats)
        with cls.owner.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T2,))
            cls.carol_contact_id = str(uuid.uuid4())
            cur.execute(
                "INSERT INTO spine.member_contacts "
                "(contact_id, tenant_id, member_ref, channel, endpoint, source, as_of, mirrored_at) "
                "VALUES (%s, %s, %s, 'sms', %s, 'sis.seed', %s, %s)",
                (cls.carol_contact_id, T2, CAROL_REF, CAROL_PHONE, cls.db_now, cls.db_now),
            )
            cls.carol_session = "sess-carol-" + secrets.token_hex(16)
            cur.execute(
                "INSERT INTO spine.member_sign_ins "
                "(tenant_id, kind, channel, token_hash, member_ref, contact_id, proof, started_at, ends_at) "
                "VALUES (%s, 'session', 'sms', %s, %s, %s, 'code_sms', %s, %s)",
                (T2, hashlib.sha256(cls.carol_session.encode("utf-8")).digest(),
                 CAROL_REF, cls.carol_contact_id,
                 cls.db_now - timedelta(hours=1), cls.db_now + timedelta(days=60)),
            )
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base) VALUES (%s, 'received') RETURNING card_id",
                (T2,),
            )
            t2_card = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.reports "
                "(tenant_id, card_id, source_channel, reporter_ref, verification_tier, "
                "intake_priority, content_text, provenance) "
                "VALUES (%s, %s, 'member_web', %s, 'authenticated_member', 'normal', %s, '{}'::jsonb)",
                (T2, t2_card, CAROL_PHONE, "CAROL_T2_PRIVATE_REPORT_BODY"),
            )

    def _app(self, tenant_id: str = T1):
        conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(conn.close)
        conn.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
        conn.execute("SET ROLE spine_app")
        return conn

    def test_01_refusal_road_redacts_third_party_data_and_is_idempotent_under_spine_app(self):
        app = self._app(T1)
        token, req_id = record_requests.file_request(
            app, tenant_id=T1, words="Please send my record.", tripwire=False
        )
        now_within = self.db_now + timedelta(hours=2)

        # Gate-2 restraint: active institution within deadline refuses direct bypass
        with self.assertRaises(sa.DirectFulfillmentNotEligibleError) as denied:
            sa.fulfill_direct_subject_access(
                app,
                tenant_id=T1,
                request_id=req_id,
                fulfilled_by=DIRECT_ACTOR,
                commitment_key=COMMITMENT_KEY,
                now=now_within,
                session_token=self.alice_session,
                request_token=token,
            )
        self.assertEqual(denied.exception.reason_code, "institution_within_deadline")
        self.assertIsNone(sa.read_direct_fulfillment_audit(app, tenant_id=T1, request_id=req_id))

        # Institution refuses / closes without fulfillment (`not_proved`)
        record_requests.answer(
            app, tenant_id=T1, request_id=req_id, seat=SHIELD_SEAT, answer_class="not_proved"
        )

        # Libration fulfills directly under spine_app
        result = sa.fulfill_direct_subject_access(
            app,
            tenant_id=T1,
            request_id=req_id,
            fulfilled_by=DIRECT_ACTOR,
            commitment_key=COMMITMENT_KEY,
            now=now_within,
            session_token=self.alice_session,
            request_token=token,
        )
        self.assertFalse(result.idempotent_replay)
        self.assertEqual(result.record.trigger_kind, "institutional_refusal")
        self.assertEqual(result.record.fulfilled_by, DIRECT_ACTOR)
        self.assertEqual(result.record.bundle_sha256, sa.canonical_bundle_sha256(result.bundle))
        self.assertGreater(result.record.redaction_count, 0)

        # Requester's own record & proof receipts preserved
        self.assertEqual(len(result.bundle["reports"]), 1)
        self.assertEqual(result.bundle["reports"][0]["report_id"], self.alice_report_id)
        self.assertIn(ALICE_EMAIL, result.bundle["reports"][0]["content_text"])
        self.assertEqual(len(result.bundle["notices"]), 1)
        self.assertEqual(result.bundle["notices"][0]["receipt_ref"], "rcpt-alice-504pg")
        self.assertEqual(len(result.bundle["appeals"]), 1)
        self.assertGreaterEqual(len(result.bundle["timeline"]), 3)

        # Zero third-party data or T2 data leaks into handover bundle
        bundle_json = json.dumps(result.bundle, sort_keys=True)
        for secret in (
            "BOB_PRIVATE_REPORT_TEXT_NEVER_DISCLOSE",
            "BOB_PRIVATE_APPEAL_TEXT_NEVER_DISCLOSE",
            "rcpt-bob-secret-504pg",
            "CAROL_T2_PRIVATE_REPORT_BODY",
            BOB_EMAIL,
            BOB_PHONE,
            BOB_REF,
            CAROL_EMAIL,
            CAROL_PHONE,
            CAROL_REF,
            f"reporter-of:{self.bob_report_id}",
        ):
            self.assertNotIn(secret, bundle_json)

        # Audit row contains zero PII
        audit = sa.read_direct_fulfillment_audit(app, tenant_id=T1, request_id=req_id)
        self.assertIsNotNone(audit)
        audit_text = json.dumps(audit.redaction_summary, sort_keys=True) + audit.fulfilled_by
        for pii_val in (ALICE_EMAIL, ALICE_PHONE, ALICE_REF, BOB_EMAIL, BOB_PHONE, BOB_REF):
            self.assertNotIn(pii_val, audit_text)

        # Idempotent replay by the SAME requester returns the exact existing record
        replay = sa.fulfill_direct_subject_access(
            app,
            tenant_id=T1,
            request_id=req_id,
            fulfilled_by=DIRECT_ACTOR,
            commitment_key=COMMITMENT_KEY,
            now=now_within + timedelta(minutes=5),
            session_token=self.alice_session,
            request_token=token,
        )
        self.assertTrue(replay.idempotent_replay)
        self.assertEqual(replay.record.fulfillment_id, result.record.fulfillment_id)

        # Different authenticated requester (Bob) CANNOT hijack Alice's direct fulfillment
        # neither without request_token nor even if he obtained Alice's request_token!
        with self.assertRaises(sa.OwnershipVerificationError):
            sa.fulfill_direct_subject_access(
                app,
                tenant_id=T1,
                request_id=req_id,
                fulfilled_by=DIRECT_ACTOR,
                commitment_key=COMMITMENT_KEY,
                now=now_within + timedelta(minutes=6),
                session_token=self.bob_session,
                request_token=None,
            )
        with self.assertRaises(sa.OwnershipVerificationError):
            sa.fulfill_direct_subject_access(
                app,
                tenant_id=T1,
                request_id=req_id,
                fulfilled_by=DIRECT_ACTOR,
                commitment_key=COMMITMENT_KEY,
                now=now_within + timedelta(minutes=6),
                session_token=self.bob_session,
                request_token=token,
            )

        # Shared-card third-party timeline event (Bob's report.received) has payload stripped
        tp_events = [e for e in result.bundle["timeline"] if e.get("third_party_event_redacted")]
        self.assertGreaterEqual(len(tp_events), 1)
        for ev in tp_events:
            self.assertEqual(ev["payload"], {})
            self.assertNotIn("recorded_at", ev)
            self.assertEqual(ev["actor_ref"], sa.REDACTION_MARKER)
            self.assertTrue(ev["row_hash"])
            self.assertIn("prev_hash", ev)

    def test_02_deadline_elapsed_road_enforces_explicit_clock_under_spine_app(self):
        app = self._app(T1)
        token, req_id = record_requests.file_request(
            app, tenant_id=T1, words="Deadline test request.", tripwire=False
        )
        with app.cursor() as cur:
            cur.execute(
                "SELECT created_at FROM spine.record_requests WHERE tenant_id = %s AND request_id = %s",
                (T1, req_id),
            )
            (created_at,) = cur.fetchone()

        # Before statutory deadline -> refused
        with self.assertRaises(sa.DirectFulfillmentNotEligibleError):
            sa.fulfill_direct_subject_access(
                app,
                tenant_id=T1,
                request_id=req_id,
                fulfilled_by=DIRECT_ACTOR,
                commitment_key=COMMITMENT_KEY,
                now=created_at + timedelta(days=10),
                session_token=self.alice_session,
                request_token=token,
            )

        # Past statutory 30-day deadline -> fulfilled directly
        res = sa.fulfill_direct_subject_access(
            app,
            tenant_id=T1,
            request_id=req_id,
            fulfilled_by=DIRECT_ACTOR,
            commitment_key=COMMITMENT_KEY,
            now=created_at + timedelta(days=30, minutes=1),
            session_token=self.alice_session,
            request_token=token,
        )
        self.assertFalse(res.idempotent_replay)
        self.assertEqual(res.record.trigger_kind, "institutional_deadline_elapsed")
        self.assertEqual(res.record.deadline_minutes, sa.DEFAULT_STATUTORY_DEADLINE_MINUTES)

    def test_03_institution_unavailable_when_no_shield_seat_on_t2_under_spine_app(self):
        app_t2 = self._app(T2)
        token, req_id = record_requests.file_request(
            app_t2, tenant_id=T2, words="T2 request with no shield seat.", tripwire=False
        )
        res = sa.fulfill_direct_subject_access(
            app_t2,
            tenant_id=T2,
            request_id=req_id,
            fulfilled_by=DIRECT_ACTOR,
            commitment_key=COMMITMENT_KEY,
            now=self.db_now + timedelta(minutes=5),
            session_token=self.carol_session,
            request_token=token,
        )
        self.assertEqual(res.record.trigger_kind, "institution_unavailable")
        self.assertEqual(len(res.bundle["reports"]), 1)
        self.assertIn("CAROL_T2_PRIVATE_REPORT_BODY", json.dumps(res.bundle))
        self.assertNotIn(ALICE_EMAIL, json.dumps(res.bundle))

    def test_04_ownership_expired_ended_sessions_and_cross_tenant_rls_isolation(self):
        app_t1 = self._app(T1)
        token, req_id = record_requests.file_request(
            app_t1, tenant_id=T1, words="Ownership isolation request.", tripwire=False
        )
        record_requests.answer(
            app_t1, tenant_id=T1, request_id=req_id, seat=SHIELD_SEAT, answer_class="not_a_record_request"
        )
        now_t = self.db_now + timedelta(hours=1)

        # Expired session refused
        with self.assertRaises(sa.OwnershipVerificationError):
            sa.fulfill_direct_subject_access(
                app_t1,
                tenant_id=T1,
                request_id=req_id,
                fulfilled_by=DIRECT_ACTOR,
                commitment_key=COMMITMENT_KEY,
                now=now_t,
                session_token=self.expired_session,
                request_token=token,
            )

        # Ended (signed-out) session refused
        with self.assertRaises(sa.OwnershipVerificationError):
            sa.fulfill_direct_subject_access(
                app_t1,
                tenant_id=T1,
                request_id=req_id,
                fulfilled_by=DIRECT_ACTOR,
                commitment_key=COMMITMENT_KEY,
                now=now_t,
                session_token=self.ended_session,
                request_token=token,
            )

        # Wrong request token refused
        wrong_token, _other_id = record_requests.new_token()
        with self.assertRaises(sa.OwnershipVerificationError):
            sa.fulfill_direct_subject_access(
                app_t1,
                tenant_id=T1,
                request_id=req_id,
                fulfilled_by=DIRECT_ACTOR,
                commitment_key=COMMITMENT_KEY,
                now=now_t,
                session_token=self.alice_session,
                request_token=wrong_token,
            )

        # Succeed on T1 first, then verify T2 under spine_app sees ZERO rows of T1 via FORCE RLS
        sa.fulfill_direct_subject_access(
            app_t1,
            tenant_id=T1,
            request_id=req_id,
            fulfilled_by=DIRECT_ACTOR,
            commitment_key=COMMITMENT_KEY,
            now=now_t,
            session_token=self.alice_session,
            request_token=token,
        )
        app_t2 = self._app(T2)
        with app_t2.cursor() as cur:
            cur.execute(
                "SELECT count(*) FROM spine.subject_access_direct_fulfillments WHERE request_id = %s",
                (req_id,),
            )
            self.assertEqual(cur.fetchone()[0], 0)

        # Cross-tenant session mismatch refused loudly by assert_session_tenant
        with self.assertRaises(ValueError):
            sa.read_direct_fulfillment_audit(app_t2, tenant_id=T1, request_id=req_id)

        # Cross-tenant composite FK refused by PostgreSQL
        with self.assertRaises(psycopg.errors.ForeignKeyViolation):
            with app_t2.transaction(), app_t2.cursor() as cur:
                cur.execute(
                    "INSERT INTO spine.subject_access_direct_fulfillments ("
                    "tenant_id, request_id, requester_commitment, trigger_kind, "
                    "fulfilled_by, requested_at, fulfilled_at, bundle_sha256, "
                    "redaction_count, redaction_summary) "
                    "VALUES (%s, %s, %s, 'institutional_refusal', %s, %s, %s, %s, 0, '{}'::jsonb)",
                    (T2, req_id, b"\x01" * 32, DIRECT_ACTOR, self.db_now, now_t, b"\x02" * 32),
                )

    def test_05_direct_fulfillment_audit_is_append_only_even_in_replica_mode(self):
        app_t1 = self._app(T1)
        token, req_id = record_requests.file_request(
            app_t1, tenant_id=T1, words="Immutability probe request.", tripwire=False
        )
        res = sa.fulfill_direct_subject_access(
            app_t1,
            tenant_id=T1,
            request_id=req_id,
            fulfilled_by=DIRECT_ACTOR,
            commitment_key=COMMITMENT_KEY,
            now=self.db_now + timedelta(hours=1),
            session_token=self.alice_session,
            request_token=token,
            institution_refused=True,
        )
        fid = res.record.fulfillment_id

        # spine_app cannot UPDATE or DELETE
        with self.assertRaises(psycopg.Error):
            app_t1.execute(
                "UPDATE spine.subject_access_direct_fulfillments "
                "SET redaction_count = 999 WHERE tenant_id = %s AND fulfillment_id = %s",
                (T1, fid),
            )
        with self.assertRaises(psycopg.Error):
            app_t1.execute(
                "DELETE FROM spine.subject_access_direct_fulfillments "
                "WHERE tenant_id = %s AND fulfillment_id = %s",
                (T1, fid),
            )

        # Owner in session_replication_role = 'replica' STILL cannot UPDATE, DELETE, or TRUNCATE
        with self.owner.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        for stmt, params in (
            ("UPDATE spine.subject_access_direct_fulfillments SET redaction_count = 0 "
             "WHERE tenant_id = %s AND fulfillment_id = %s", (T1, fid)),
            ("DELETE FROM spine.subject_access_direct_fulfillments "
             "WHERE tenant_id = %s AND fulfillment_id = %s", (T1, fid)),
            ("TRUNCATE spine.subject_access_direct_fulfillments", ()),
        ):
            with self.subTest(stmt=stmt[:30]):
                with self.assertRaises(psycopg.errors.CheckViolation):
                    with self.owner.transaction(), self.owner.cursor() as cur:
                        cur.execute("SET LOCAL session_replication_role = 'replica'")
                        cur.execute(stmt, params)

        # Backdated insert predating request creation refused by DB trigger
        _, req2_id = record_requests.file_request(
            app_t1, tenant_id=T1, words="Backdate probe request.", tripwire=False
        )
        with self.assertRaises(psycopg.errors.CheckViolation):
            with app_t1.transaction(), app_t1.cursor() as cur:
                cur.execute(
                    "INSERT INTO spine.subject_access_direct_fulfillments ("
                    "tenant_id, request_id, requester_commitment, trigger_kind, "
                    "fulfilled_by, requested_at, fulfilled_at, bundle_sha256, "
                    "redaction_count, redaction_summary) "
                    "VALUES (%s, %s, %s, 'institutional_refusal', %s, %s, %s, %s, 0, '{}'::jsonb)",
                    (
                        T1, req2_id, b"\x03" * 32, DIRECT_ACTOR,
                        self.db_now - timedelta(days=2),
                        self.db_now - timedelta(days=1),
                        b"\x04" * 32,
                    ),
                )

        # DB CHECK subject_access_deadline_elapsed_bound refuses premature deadline claim
        _, req3_id = record_requests.file_request(
            app_t1, tenant_id=T1, words="Premature deadline DB CHECK probe.", tripwire=False
        )
        with app_t1.cursor() as cur:
            cur.execute(
                "SELECT created_at FROM spine.record_requests WHERE tenant_id = %s AND request_id = %s",
                (T1, req3_id),
            )
            (req3_created,) = cur.fetchone()
        with self.assertRaises(psycopg.errors.CheckViolation):
            with app_t1.transaction(), app_t1.cursor() as cur:
                cur.execute(
                    "INSERT INTO spine.subject_access_direct_fulfillments ("
                    "tenant_id, request_id, requester_commitment, trigger_kind, "
                    "fulfilled_by, requested_at, fulfilled_at, deadline_minutes, "
                    "bundle_sha256, redaction_count, redaction_summary) "
                    "VALUES (%s, %s, %s, 'institutional_deadline_elapsed', %s, %s, %s, 60, %s, 0, '{}'::jsonb)",
                    (
                        T1, req3_id, b"\x05" * 32, DIRECT_ACTOR,
                        req3_created, req3_created + timedelta(minutes=30),
                        b"\x06" * 32,
                    ),
                )

    def test_06_replay_survives_new_contact_and_later_reports_and_answered_after_proof_blocks(self):
        app_t1 = self._app(T1)
        token_a, req_a = record_requests.file_request(
            app_t1, tenant_id=T1, words="Answered after proof precedence probe.", tripwire=False
        )
        record_requests.answer(
            app_t1, tenant_id=T1, request_id=req_a, seat=SHIELD_SEAT,
            answer_class="answered_after_proof",
        )
        # Even with institution_refused=True, answered_after_proof takes precedence
        with self.assertRaises(sa.DirectFulfillmentNotEligibleError) as denied:
            sa.fulfill_direct_subject_access(
                app_t1,
                tenant_id=T1,
                request_id=req_a,
                fulfilled_by=DIRECT_ACTOR,
                commitment_key=COMMITMENT_KEY,
                now=self.db_now + timedelta(days=40),
                session_token=self.alice_session,
                request_token=token_a,
                institution_refused=True,
            )
        self.assertEqual(denied.exception.reason_code, "already_fulfilled_by_institution")

        # Replay stability across contact addition AND post-fulfillment reports (`as_of`)
        token_b, req_b = record_requests.file_request(
            app_t1, tenant_id=T1, words="Stable replay probe.", tripwire=False
        )
        with self.owner.cursor() as cur:
            cur.execute("SELECT now()")
            (t_fulfill,) = cur.fetchone()
        first = sa.fulfill_direct_subject_access(
            app_t1,
            tenant_id=T1,
            request_id=req_b,
            fulfilled_by=DIRECT_ACTOR,
            commitment_key=COMMITMENT_KEY,
            now=t_fulfill,
            session_token=self.alice_session,
            request_token=token_b,
            institution_refused=True,
        )
        # Insert a later report AFTER t_fulfill AND supersede/add a new email contact for Alice
        # (superseded_at/mirrored_at use real DB now() > t_fulfill so the future-supersession trigger accepts them)
        with self.owner.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "INSERT INTO spine.reports "
                "(tenant_id, card_id, source_channel, reporter_ref, verification_tier, "
                "intake_priority, content_text, received_at, provenance) "
                "VALUES (%s, %s, 'member_web', %s, 'authenticated_member', 'normal', %s, %s, '{}'::jsonb)",
                (T1, self.shared_card, ALICE_EMAIL, "LATER_REPORT_AFTER_FULFILL",
                 t_fulfill + timedelta(minutes=10)),
            )
            cur.execute(
                "UPDATE spine.member_contacts SET superseded_at = now() "
                "WHERE tenant_id = %s AND member_ref = %s AND channel = 'email' AND superseded_at IS NULL "
                "RETURNING superseded_at",
                (T1, ALICE_REF),
            )
            (sup_at,) = cur.fetchone()
            self.assertGreater(sup_at, t_fulfill)
            cur.execute(
                "INSERT INTO spine.member_contacts "
                "(tenant_id, member_ref, channel, endpoint, source, as_of, mirrored_at) "
                "VALUES (%s, %s, 'email', 'aaa.new504@example.edu', 'sis.seed', now(), now())",
                (T1, ALICE_REF),
            )

        # Even AFTER Alice's email contact is updated AND a later report arrives,
        # her stable member_ref commitment matches and as_of replay reproduces exact bundle_sha256!
        replay = sa.fulfill_direct_subject_access(
            app_t1,
            tenant_id=T1,
            request_id=req_b,
            fulfilled_by=DIRECT_ACTOR,
            commitment_key=COMMITMENT_KEY,
            now=t_fulfill + timedelta(minutes=20),
            session_token=self.alice_session,
            request_token=token_b,
            institution_refused=True,
        )
        self.assertTrue(replay.idempotent_replay)
        self.assertEqual(replay.record.fulfillment_id, first.record.fulfillment_id)
        self.assertEqual(sa.canonical_bundle_sha256(replay.bundle), first.record.bundle_sha256)
        self.assertNotIn("LATER_REPORT_AFTER_FULFILL", json.dumps(replay.bundle))


if __name__ == "__main__":
    unittest.main()
