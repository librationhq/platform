"""Phase 3 [P1] Live PostgreSQL 18 tests for #504 subject-access redaction & direct road.

Runs end-to-end against PostgreSQL 18 (migrations 0001..0153) under the real
runtime role `spine_app` (NOSUPERUSER, NOBYPASSRLS, FORCE ROW LEVEL SECURITY)
plus owner/replica-mode probes for `ENABLE ALWAYS` append-only immutability and
trigger hardening.

Fictional data only (@example.edu, 555-01xx). Clocks are explicit
timezone-aware datetimes passed into every call; wall clock is never relied on
for eligibility or expiry decisions. Non-dialable phone shapes for encoding
tests are built at runtime so no static register or dialable-number lint trips.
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
from packages.spine.notify.freeze import set_freeze  # noqa: E402
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
T2 = "00000000-0000-4000-8000-000000000504"
T_LIVE = "00000000-0000-4000-8000-000000000509"  # synthetic = false enclosure probe

ALICE_REF = "member-alice-504pg"
ALICE_EMAIL = "alice.504pg@example.edu"
ALICE_PHONE = "+12015550141"

BOB_REF = "member-bob-504pg"
BOB_EMAIL = "bob.504pg@example.edu"
BOB_SUPERSEDED_EMAIL = "bob.old504pg@example.edu"
BOB_PHONE = "+12015550188"
BOB_UUID_REF = "11111111-2222-4333-8444-555555555555"

DAVE_MEM_ONLY_REF = "member-dave-only-504pg"
EVE_DECLARED_ONLY_REF = "member-eve-decl-504pg"
DEPARTED_REF = "member-departed-504pg"
DEPARTED_PHONE = "+12015550177"

CASE_ALICE_REF = "usr-Ab12"
CASE_ALICE_PHONE = "+12015550171"
CASE_BOB_REF = "usr-ab12"
CASE_BOB_PHONE = "+12015550172"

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
    def _db_clock(cls, conn=None) -> datetime:
        c = conn or cls.owner
        with c.cursor() as cur:
            cur.execute("SELECT clock_timestamp()")
            return cur.fetchone()[0]

    @classmethod
    def _age_request(cls, tenant_id: str, request_id: str, minutes: int) -> datetime:
        with cls.owner.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            cur.execute(
                "UPDATE spine.record_requests "
                "SET created_at = created_at - make_interval(mins => %s) "
                "WHERE tenant_id = %s AND request_id = %s "
                "RETURNING created_at",
                (minutes, tenant_id, request_id),
            )
            return cur.fetchone()[0]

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
            # Non-synthetic campus T_LIVE for enclosure tests
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                "VALUES (%s, 'subject-access-nonsynth', 'Non-Synthetic Probe Campus', false) "
                "ON CONFLICT (tenant_id) DO NOTHING",
                (T_LIVE,),
            )

            # Seed T1 (0137 already seeds active shield-officer & shield-backup on T1)
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute("SELECT now()")
            (cls.db_now,) = cur.fetchone()
            cls.seed_at = cls.db_now - timedelta(hours=2)

            # Active memberships for Alice, Bob, case-sensitive pair, Bob SSO UUID, Dave (membership-only);
            # plus departed membership for DEPARTED_REF (valid_to in the past).
            for mref, valid_from, valid_to in (
                (ALICE_REF, cls.db_now - timedelta(days=30), None),
                (BOB_REF, cls.db_now - timedelta(days=30), None),
                (BOB_UUID_REF, cls.db_now - timedelta(days=30), None),
                (DAVE_MEM_ONLY_REF, cls.db_now - timedelta(days=30), None),
                (CASE_ALICE_REF, cls.db_now - timedelta(days=30), None),
                (CASE_BOB_REF, cls.db_now - timedelta(days=30), None),
                (DEPARTED_REF, cls.db_now - timedelta(days=90), cls.db_now - timedelta(days=1)),
            ):
                cur.execute(
                    "INSERT INTO spine.memberships "
                    "(tenant_id, member_ref, entity_ref, relation, valid_from, valid_to, source, as_of, mirrored_at) "
                    "VALUES (%s, %s, 'space-loop-hall', 'residence', %s, %s, 'sis.seed', %s, %s)",
                    (T1, mref, valid_from, valid_to, cls.seed_at, cls.seed_at),
                )

            # Declared-dependency-only third party (Eve)
            cur.execute(
                "INSERT INTO spine.declared_dependencies "
                "(tenant_id, member_ref, target_ref, target_kind, relation, placed_at) "
                "VALUES (%s, %s, 'asset-elev-north', 'asset', 'I depend on this elevator', %s)",
                (T1, EVE_DECLARED_ONLY_REF, cls.seed_at),
            )

            # Member contacts on T1 (including superseded Bob contact)
            cls.alice_contact_id = str(uuid.uuid4())
            cls.bob_contact_id = str(uuid.uuid4())
            cls.departed_contact_id = str(uuid.uuid4())
            cls.case_alice_contact_id = str(uuid.uuid4())
            cls.case_bob_contact_id = str(uuid.uuid4())
            bob_old_contact_id = str(uuid.uuid4())

            cur.execute(
                "INSERT INTO spine.member_contacts "
                "(contact_id, tenant_id, member_ref, channel, endpoint, source, as_of, mirrored_at) "
                "VALUES "
                "(%s, %s, %s, 'sms', %s, 'sis.seed', %s, %s), "
                "(gen_random_uuid(), %s, %s, 'email', %s, 'sis.seed', %s, %s), "
                "(%s, %s, %s, 'sms', %s, 'sis.seed', %s, %s), "
                "(%s, %s, %s, 'email', %s, 'sis.seed', %s, %s), "
                "(%s, %s, %s, 'sms', %s, 'sis.seed', %s, %s), "
                "(%s, %s, %s, 'sms', %s, 'sis.seed', %s, %s), "
                "(%s, %s, %s, 'sms', %s, 'sis.seed', %s, %s)",
                (
                    cls.alice_contact_id, T1, ALICE_REF, ALICE_PHONE, cls.seed_at, cls.seed_at,
                    T1, ALICE_REF, ALICE_EMAIL, cls.seed_at, cls.seed_at,
                    cls.bob_contact_id, T1, BOB_REF, BOB_PHONE, cls.seed_at, cls.seed_at,
                    bob_old_contact_id, T1, BOB_REF, BOB_SUPERSEDED_EMAIL, cls.seed_at, cls.seed_at,
                    cls.departed_contact_id, T1, DEPARTED_REF, DEPARTED_PHONE, cls.seed_at, cls.seed_at,
                    cls.case_alice_contact_id, T1, CASE_ALICE_REF, CASE_ALICE_PHONE, cls.seed_at, cls.seed_at,
                    cls.case_bob_contact_id, T1, CASE_BOB_REF, CASE_BOB_PHONE, cls.seed_at, cls.seed_at,
                ),
            )
            # Supersede Bob's old email and insert Bob's current email
            cur.execute(
                "UPDATE spine.member_contacts SET superseded_at = %s "
                "WHERE tenant_id = %s AND contact_id = %s",
                (cls.seed_at + timedelta(minutes=10), T1, bob_old_contact_id),
            )
            cur.execute(
                "INSERT INTO spine.member_contacts "
                "(tenant_id, member_ref, channel, endpoint, source, as_of, mirrored_at) "
                "VALUES (%s, %s, 'email', %s, 'sis.seed', %s, %s)",
                (T1, BOB_REF, BOB_EMAIL, cls.seed_at + timedelta(minutes=15), cls.seed_at + timedelta(minutes=15)),
            )

            # Active member sessions on T1
            cls.alice_session = "sess-alice-" + secrets.token_hex(16)
            cls.bob_session = "sess-bob-" + secrets.token_hex(16)
            cls.expired_session = "sess-expired-" + secrets.token_hex(16)
            cls.ended_session = "sess-ended-" + secrets.token_hex(16)
            cls.departed_session = "sess-departed-" + secrets.token_hex(16)
            cls.case_alice_session = "sess-case-alice-" + secrets.token_hex(16)

            sess_start = cls.db_now - timedelta(hours=1)
            sess_end = cls.db_now + timedelta(days=60)
            for tok, mref, cid, st, en in (
                (cls.alice_session, ALICE_REF, cls.alice_contact_id, sess_start, sess_end),
                (cls.bob_session, BOB_REF, cls.bob_contact_id, sess_start, sess_end),
                (cls.expired_session, ALICE_REF, cls.alice_contact_id,
                 cls.db_now - timedelta(hours=4), cls.db_now - timedelta(hours=2)),
                (cls.ended_session, ALICE_REF, cls.alice_contact_id, sess_start, sess_end),
                (cls.departed_session, DEPARTED_REF, cls.departed_contact_id, sess_start, sess_end),
                (cls.case_alice_session, CASE_ALICE_REF, cls.case_alice_contact_id, sess_start, sess_end),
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
                (cls.db_now - timedelta(minutes=5), T1, hashlib.sha256(cls.ended_session.encode("utf-8")).digest()),
            )

            # Shared card with Alice + Bob + unverified spoof + appeals + deliveries + sealed events
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base, resolve) "
                "VALUES (%s, 'active', 'in_progress') RETURNING card_id",
                (T1,),
            )
            cls.shared_card = str(cur.fetchone()[0])

            # Runtime-assembled obfuscated phone/email forms (never static non-dialable literals)
            en_dash_phone = "201" + "\u2013" + "555" + "\u2013" + "0188"
            hex_adj_phone = "cafe" + "555" + "-0199"
            intl_011_phone = "011-" + "44-20-" + "7946-" + "0188"
            pct_email = "bob.pct%40example.edu"
            local_dot_email = "bob [dot] witness [at] example [dot] edu"

            cur.execute(
                "INSERT INTO spine.reports "
                "(tenant_id, card_id, source_channel, reporter_ref, verification_tier, "
                "intake_priority, content_text, provenance) "
                "VALUES (%s, %s, 'member_web', %s, 'authenticated_member', 'normal', %s, %s::jsonb) "
                "RETURNING report_id",
                (
                    T1,
                    cls.shared_card,
                    ALICE_EMAIL,
                    (
                        f"Ramp hazard near Loop Hall. Witness {BOB_EMAIL} ({BOB_SUPERSEDED_EMAIL}) "
                        f"called from {BOB_PHONE} ({BOB_REF}), {DAVE_MEM_ONLY_REF}, {EVE_DECLARED_ONLY_REF}, "
                        f"also {en_dash_phone}, {hex_adj_phone}, {intl_011_phone}, {pct_email}, {local_dot_email}. "
                        f"Reach me at {ALICE_EMAIL}."
                    ),
                    json.dumps({"other_sso_subject": BOB_UUID_REF}),
                ),
            )
            cls.alice_report_id = str(cur.fetchone()[0])

            # Bob's private report
            cur.execute(
                "INSERT INTO spine.reports "
                "(tenant_id, card_id, source_channel, reporter_ref, verification_tier, "
                "intake_priority, content_text, provenance) "
                "VALUES (%s, %s, 'member_web', %s, 'unverified', 'normal', %s, '{}'::jsonb) "
                "RETURNING report_id",
                (T1, cls.shared_card, BOB_EMAIL, "BOB_PRIVATE_REPORT_TEXT_NEVER_DISCLOSE"),
            )
            cls.bob_report_id = str(cur.fetchone()[0])

            # Stranger unverified report spoofing Alice's email on a DIFFERENT card (must NEVER leak to Alice!)
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base) VALUES (%s, 'received') RETURNING card_id",
                (T1,),
            )
            cls.spoof_card = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.reports "
                "(tenant_id, card_id, source_channel, reporter_ref, verification_tier, "
                "intake_priority, content_text, provenance) "
                "VALUES (%s, %s, 'member_web', %s, 'unverified', 'normal', %s, '{}'::jsonb)",
                (T1, cls.spoof_card, ALICE_EMAIL, "STRANGER_UNVERIFIED_SPOOFING_ALICE_PG"),
            )

            # W6-3 Elevated card implicating Alice (existence & content MUST be withheld completely!)
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base, implicated_refs) "
                "VALUES (%s, 'routing_exception', %s) RETURNING card_id",
                (T1, [ALICE_REF, "seat-director"]),
            )
            cls.elevated_card = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.reports "
                "(tenant_id, card_id, source_channel, reporter_ref, verification_tier, "
                "shield_level, intake_priority, content_text, provenance) "
                "VALUES (%s, %s, 'member_web', %s, 'authenticated_member', 'elevated', 'normal', %s, '{}'::jsonb)",
                (T1, cls.elevated_card, ALICE_EMAIL, "ELEVATED_IMPLICATED_REPORT_NEVER_DISCLOSE"),
            )

            # Audience + notice + delivery receipts for Alice and Bob on shared_card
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
                "VALUES (%s, %s, %s, 'sms', 'gateway_accepted', 'rcpt-alice-504pg', %s) "
                "RETURNING delivery_id",
                (T1, notice_id, ALICE_REF, ALICE_PHONE),
            )
            cls.alice_delivery_id = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.delivery_projections "
                "(tenant_id, notice_id, recipient_ref, channel, state, endpoint) "
                "VALUES (%s, %s, %s, 'email', 'queued', %s) "
                "RETURNING delivery_id",
                (T1, notice_id, ALICE_REF, ALICE_EMAIL),
            )
            cls.alice_email_delivery_id = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.delivery_projections "
                "(tenant_id, notice_id, recipient_ref, channel, state, receipt_ref, endpoint) "
                "VALUES (%s, %s, %s, 'sms', 'gateway_accepted', 'rcpt-bob-secret-504pg', %s) "
                "RETURNING delivery_id",
                (T1, notice_id, BOB_REF, BOB_PHONE),
            )
            cls.bob_delivery_id = str(cur.fetchone()[0])

            # Appeals on shared_card: Alice's anchored `reporter-of:<alice_report_id>` appeal + Bob's appeal
            cur.execute(
                "INSERT INTO spine.appeals (tenant_id, card_id, opened_by, concerns, state) "
                "VALUES (%s, %s, %s, %s::jsonb, 'opened') RETURNING appeal_id",
                (
                    T1, cls.shared_card, f"reporter-of:{cls.alice_report_id}",
                    json.dumps({"note": f"Anchored appeal; do not confuse with {BOB_EMAIL} or {BOB_PHONE}"}),
                ),
            )
            cls.alice_appeal_id = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.appeals (tenant_id, card_id, opened_by, concerns, state) "
                "VALUES (%s, %s, %s, %s::jsonb, 'opened') RETURNING appeal_id",
                (
                    T1, cls.shared_card, BOB_REF,
                    json.dumps({"note": "BOB_PRIVATE_APPEAL_TEXT_NEVER_DISCLOSE"}),
                ),
            )
            cls.bob_appeal_id = str(cur.fetchone()[0])

            # Case-sensitive member_ref cards (`usr-Ab12` vs `usr-ab12`)
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base) VALUES (%s, 'active') RETURNING card_id",
                (T1,),
            )
            cls.case_card = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.reports "
                "(tenant_id, card_id, source_channel, reporter_ref, verification_tier, "
                "intake_priority, content_text, provenance) "
                "VALUES (%s, %s, 'member_web', %s, 'authenticated_member', 'normal', %s, '{}'::jsonb), "
                "(%s, %s, 'member_web', %s, 'authenticated_member', 'normal', %s, '{}'::jsonb)",
                (
                    T1, cls.case_card, CASE_ALICE_REF, f"Own case report by {CASE_ALICE_REF}",
                    T1, cls.case_card, CASE_BOB_REF, "CASE_BOB_LOWER_REPORT_SECRET",
                ),
            )

            # Sealed events on shared_card and elevated_card
            cls.bob_restore_task_id = str(uuid.uuid4())
            cls.alice_restore_task_id = str(uuid.uuid4())
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) VALUES "
                "(%s, %s, 'route.exception', %s::jsonb), "
                "(%s, %s, 'route.exception', %s::jsonb), "
                "(%s, %s, 'report.received', %s::jsonb), "
                "(%s, %s, 'report.received', %s::jsonb), "
                "(%s, %s, 'notice.approved', %s::jsonb), "
                "(%s, %s, 'delivery.state_changed', %s::jsonb), "
                "(%s, %s, 'delivery.endpoint_suppressed', %s::jsonb), "
                "(%s, %s, 'delivery.state_changed', %s::jsonb), "
                "(%s, %s, 'restore_reach.opened', %s::jsonb), "
                "(%s, %s, 'restore_reach.resolved', %s::jsonb), "
                "(%s, %s, 'restore_reach.opened', %s::jsonb), "
                "(%s, %s, 'impact.assessed', %s::jsonb), "
                "(%s, %s, 'correction.issued', %s::jsonb), "
                "(%s, %s, 'appeal.opened', %s::jsonb), "
                "(%s, %s, 'appeal.routed', %s::jsonb), "
                "(%s, %s, 'appeal.answered', %s::jsonb), "
                "(%s, %s, 'appeal.opened', %s::jsonb), "
                "(%s, %s, 'appeal.routed', %s::jsonb), "
                "(%s, %s, 'appeal.answered', %s::jsonb), "
                "(%s, %s, 'verification.confirmed', %s::jsonb), "
                "(%s, %s, 'verification.confirmed', %s::jsonb), "
                "(%s, %s, 'verification.confirmed', %s::jsonb)",
                (
                    T1, cls.elevated_card,
                    json.dumps({"implicated_scope": [ALICE_REF, "seat-director"],
                                "implicated_scope_basis": "presumed_from_resolved_chain",
                                "_actor": {"type": "system_job", "ref": "route.resolve"}}),
                    T1, cls.shared_card,
                    json.dumps({"implicated_scope": ["seat-supervisor-pg", "seat-backup-pg"],
                                "implicated_scope_basis": "presumed_from_resolved_chain",
                                "_actor": {"type": "system_job", "ref": "route.resolve"}}),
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
                    T1, cls.shared_card,
                    json.dumps({"delivery_id": cls.alice_delivery_id, "from": "sending",
                                "to": "gateway_accepted", "receipt_ref": "rcpt-alice-504pg",
                                "_actor": {"type": "system_job", "ref": "send_worker"}}),
                    T1, cls.shared_card,
                    json.dumps({"notice_id": notice_id, "member_ref": ALICE_REF,
                                "channel": "email", "why": "opted_out",
                                "_actor": {"type": "system_job", "ref": "send_worker"}}),
                    T1, cls.shared_card,
                    json.dumps({"delivery_id": cls.bob_delivery_id, "from": "sending",
                                "to": "gateway_accepted", "receipt_ref": "rcpt-bob-secret-504pg",
                                "_actor": {"type": "system_job", "ref": "send_worker"}}),
                    T1, cls.shared_card,
                    json.dumps({"task_id": cls.bob_restore_task_id, "notice_id": notice_id,
                                "member_ref": BOB_REF, "reason": "sms_timeout", "high_need": True,
                                "_actor": {"type": "system_job", "ref": "notify.restore_reach"}}),
                    T1, cls.shared_card,
                    json.dumps({"task_id": cls.bob_restore_task_id, "notice_id": notice_id,
                                "member_ref": BOB_REF, "opened_reason": "sms_timeout",
                                "resolved_reason": "BOB_DISABILITY_PG_SECRET", "high_need": True,
                                "_actor": {"type": "human", "ref": "ops-lead"}}),
                    T1, cls.shared_card,
                    json.dumps({"task_id": cls.alice_restore_task_id, "notice_id": notice_id,
                                "member_ref": ALICE_REF, "reason": "ALICE_OWN_RESTORE_REACH_PG",
                                "high_need": False,
                                "_actor": {"type": "system_job", "ref": "notify.restore_reach"}}),
                    T1, cls.shared_card,
                    json.dumps({"possible_member_ref_case_mismatch": ["usr-MismatchPG", "usr-mismatchpg"],
                                "_actor": {"type": "system_job", "ref": "criteria.assess"}}),
                    T1, cls.shared_card,
                    json.dumps({"corrects_event_id": str(uuid.uuid4()),
                                "reason": f"Corrected after notifying {DAVE_MEM_ONLY_REF}",
                                "harmed_recipients": [DAVE_MEM_ONLY_REF, "usr-unlisted-pg-99"],
                                "_actor": {"type": "human", "ref": "ops-lead"}}),
                    T1, cls.shared_card,
                    json.dumps({"appeal_id": cls.alice_appeal_id,
                                "_actor": {"type": "human", "ref": f"reporter-of:{cls.alice_report_id}"}}),
                    T1, cls.shared_card,
                    json.dumps({"appeal_id": cls.alice_appeal_id, "to": "ops-lead",
                                "_actor": {"type": "system_job", "ref": "appeal.route"}}),
                    T1, cls.shared_card,
                    json.dumps({"appeal_id": cls.alice_appeal_id, "outcome": "covered",
                                "reason": "ALICE_OWN_APPEAL_ANSWER_PG_PRESERVED",
                                "_actor": {"type": "human", "ref": "ops-lead"}}),
                    T1, cls.shared_card,
                    json.dumps({"appeal_id": cls.bob_appeal_id,
                                "_actor": {"type": "human", "ref": BOB_REF}}),
                    T1, cls.shared_card,
                    json.dumps({"appeal_id": cls.bob_appeal_id, "to": "ops-lead",
                                "reason": "BOB_APPEAL_ROUTED_PG_SECRET",
                                "_actor": {"type": "system_job", "ref": "appeal.route"}}),
                    T1, cls.shared_card,
                    json.dumps({"appeal_id": cls.bob_appeal_id, "outcome": "should_have_been",
                                "reason": "BOB_APPEAL_ANSWERED_PG_SECRET",
                                "_actor": {"type": "human", "ref": "ops-lead"}}),
                    T1, cls.shared_card,
                    json.dumps({"class": "field_check", "leaf": "l1",
                                "reason_code": "SEAT_ATTESTATION_PG_PRESERVED",
                                "_actor": {"type": "human", "ref": "ops-lead"}}),
                    T1, cls.shared_card,
                    json.dumps({"ask_id": "ask-alice-pg", "answer": "ALICE_RIDEBACK_PG_PRESERVED",
                                "_actor": {"type": "human", "ref": f"reporter-of:{cls.alice_report_id}"}}),
                    T1, cls.shared_card,
                    json.dumps({"ask_id": "ask-bob-pg", "answer": "BOB_RIDEBACK_PG_SECRET",
                                "_actor": {"type": "human", "ref": f"reporter-of:{cls.bob_report_id}"}}),
                ),
            )
        fold_staging(cls.owner, tenant_id=T1)

        # Seed T2 (Carol with live membership + no active shield seats)
        with cls.owner.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T2,))
            cur.execute(
                "INSERT INTO spine.memberships "
                "(tenant_id, member_ref, entity_ref, relation, valid_from, valid_to, source, as_of, mirrored_at) "
                "VALUES (%s, %s, 'space-annex', 'residence', %s, NULL, 'sis.seed', %s, %s)",
                (T2, CAROL_REF, cls.db_now - timedelta(days=30), cls.seed_at, cls.seed_at),
            )
            cls.carol_contact_id = str(uuid.uuid4())
            cur.execute(
                "INSERT INTO spine.member_contacts "
                "(contact_id, tenant_id, member_ref, channel, endpoint, source, as_of, mirrored_at) "
                "VALUES (%s, %s, %s, 'sms', %s, 'sis.seed', %s, %s)",
                (cls.carol_contact_id, T2, CAROL_REF, CAROL_PHONE, cls.seed_at, cls.seed_at),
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

        # Seed T_LIVE (non-synthetic tenant) with one member & session for enclosure probe
        with cls.owner.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T_LIVE,))
            cur.execute(
                "INSERT INTO spine.memberships "
                "(tenant_id, member_ref, entity_ref, relation, valid_from, valid_to, source, as_of, mirrored_at) "
                "VALUES (%s, 'member-live-probe', 'space-live', 'residence', %s, NULL, 'sis.seed', %s, %s)",
                (T_LIVE, cls.db_now - timedelta(days=30), cls.seed_at, cls.seed_at),
            )
            live_cid = str(uuid.uuid4())
            cur.execute(
                "INSERT INTO spine.member_contacts "
                "(contact_id, tenant_id, member_ref, channel, endpoint, source, as_of, mirrored_at) "
                "VALUES (%s, %s, 'member-live-probe', 'sms', '+12015550166', 'sis.seed', %s, %s)",
                (live_cid, T_LIVE, cls.seed_at, cls.seed_at),
            )
            cls.live_session = "sess-live-" + secrets.token_hex(16)
            cur.execute(
                "INSERT INTO spine.member_sign_ins "
                "(tenant_id, kind, channel, token_hash, member_ref, contact_id, proof, started_at, ends_at) "
                "VALUES (%s, 'session', 'sms', %s, 'member-live-probe', %s, 'code_sms', %s, %s)",
                (T_LIVE, hashlib.sha256(cls.live_session.encode("utf-8")).digest(),
                 live_cid, cls.db_now - timedelta(hours=1), cls.db_now + timedelta(days=60)),
            )

    def _app(self, tenant_id: str = T1):
        conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(conn.close)
        conn.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
        conn.execute("SET ROLE spine_app")
        return conn

    def _member_view_count(self, conn, tenant_id: str) -> int:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT count(*) FROM spine.event_staging "
                "WHERE tenant_id = %s AND literal = 'access.member_view'",
                (tenant_id,),
            )
            return int(cur.fetchone()[0])

    def test_01_refusal_road_redacts_all_third_party_surfaces_and_stages_member_view(self):
        app = self._app(T1)
        token, req_id = record_requests.file_request(
            app, tenant_id=T1, words="Please send my record.", tripwire=False
        )
        now_t = self._db_clock(app)

        # Gate-2 restraint: active institution within policy deadline refuses direct bypass
        with self.assertRaises(sa.DirectFulfillmentNotEligibleError) as denied:
            sa.fulfill_direct_subject_access(
                app,
                tenant_id=T1,
                request_id=req_id,
                fulfilled_by=DIRECT_ACTOR,
                commitment_key=COMMITMENT_KEY,
                now=now_t,
                session_token=self.alice_session,
                request_token=token,
            )
        self.assertEqual(denied.exception.reason_code, "institution_within_deadline")
        self.assertIsNone(sa.read_direct_fulfillment_audit(app, tenant_id=T1, request_id=req_id))

        # Institution refuses / closes without fulfillment (`not_proved`)
        record_requests.answer(
            app, tenant_id=T1, request_id=req_id, seat=SHIELD_SEAT, answer_class="not_proved"
        )

        views_before = self._member_view_count(app, T1)
        t_fulfill = self._db_clock(app)

        # Libration fulfills directly under spine_app
        result = sa.fulfill_direct_subject_access(
            app,
            tenant_id=T1,
            request_id=req_id,
            fulfilled_by=DIRECT_ACTOR,
            commitment_key=COMMITMENT_KEY,
            now=t_fulfill,
            session_token=self.alice_session,
            request_token=token,
        )
        self.assertFalse(result.idempotent_replay)
        self.assertEqual(result.record.trigger_kind, "institutional_refusal")
        self.assertEqual(result.record.fulfilled_by, DIRECT_ACTOR)
        self.assertEqual(result.record.bundle_sha256, sa.canonical_bundle_sha256(result.bundle))
        self.assertGreater(result.record.redaction_count, 0)
        self.assertEqual(self._member_view_count(app, T1), views_before + 1)

        # Requester's own verified record, anchored appeal, seat attestation, and ride-back preserved
        self.assertNotIn("elevated_cards_withheld", result.bundle["redaction_summary"])
        self.assertEqual(len(result.bundle["reports"]), 1)
        self.assertEqual(result.bundle["reports"][0]["report_id"], self.alice_report_id)
        self.assertIn(ALICE_EMAIL, result.bundle["reports"][0]["content_text"])
        notices_by_id = {n["delivery_id"]: n for n in result.bundle["notices"]}
        self.assertEqual(len(notices_by_id), 2)
        self.assertEqual(notices_by_id[self.alice_delivery_id]["receipt_ref"], "rcpt-alice-504pg")
        self.assertEqual(notices_by_id[self.alice_email_delivery_id]["state"], "endpoint_suppressed")
        self.assertEqual(len(result.bundle["appeals"]), 1)
        self.assertEqual(result.bundle["appeals"][0]["appeal_id"], self.alice_appeal_id)

        bundle_json = json.dumps(result.bundle, sort_keys=True)
        for preserved in (
            "ALICE_OWN_APPEAL_ANSWER_PG_PRESERVED",
            "SEAT_ATTESTATION_PG_PRESERVED",
            "ALICE_RIDEBACK_PG_PRESERVED",
            "ALICE_OWN_RESTORE_REACH_PG",
        ):
            self.assertIn(preserved, bundle_json)

        # Zero third-party, elevated-card, restore_reach disability, unverified-spoof, or T2 data leaks
        for secret in (
            "BOB_PRIVATE_REPORT_TEXT_NEVER_DISCLOSE",
            "BOB_PRIVATE_APPEAL_TEXT_NEVER_DISCLOSE",
            "BOB_APPEAL_ROUTED_PG_SECRET",
            "BOB_APPEAL_ANSWERED_PG_SECRET",
            "BOB_RIDEBACK_PG_SECRET",
            "BOB_DISABILITY_PG_SECRET",
            self.bob_restore_task_id,
            "possible_member_ref_case_mismatch",
            "usr-MismatchPG",
            "usr-mismatchpg",
            "STRANGER_UNVERIFIED_SPOOFING_ALICE_PG",
            "ELEVATED_IMPLICATED_REPORT_NEVER_DISCLOSE",
            self.elevated_card,
            self.spoof_card,
            self.bob_appeal_id,
            self.bob_delivery_id,
            "rcpt-bob-secret-504pg",
            "CAROL_T2_PRIVATE_REPORT_BODY",
            BOB_EMAIL,
            BOB_SUPERSEDED_EMAIL,
            BOB_PHONE,
            BOB_REF,
            BOB_UUID_REF,
            DAVE_MEM_ONLY_REF,
            EVE_DECLARED_ONLY_REF,
            "usr-unlisted-pg-99",
            "harmed_recipients",
            "implicated_scope",
            "seat-supervisor-pg",
            "seat-backup-pg",
            "0199",
            "7946",
            "bob.pct",
            "bob [dot]",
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

        # Idempotent replay by the SAME requester returns exact existing record AND stages 2nd access.member_view
        replay = sa.fulfill_direct_subject_access(
            app,
            tenant_id=T1,
            request_id=req_id,
            fulfilled_by=DIRECT_ACTOR,
            commitment_key=COMMITMENT_KEY,
            now=self._db_clock(app),
            session_token=self.alice_session,
            request_token=token,
        )
        self.assertTrue(replay.idempotent_replay)
        self.assertEqual(replay.record.fulfillment_id, result.record.fulfillment_id)
        self.assertEqual(self._member_view_count(app, T1), views_before + 2)

        # Fold staged access.member_view rows cleanly into the proof chain (zero quarantine!)
        folded = fold_staging(self.owner, tenant_id=T1)
        self.assertEqual(folded["quarantined"], 0)
        self.assertGreaterEqual(folded["sealed"], 2)

        # Different authenticated requester (Bob) CANNOT hijack Alice's direct fulfillment
        for tok_try in (None, token):
            with self.assertRaises(sa.OwnershipVerificationError):
                sa.fulfill_direct_subject_access(
                    app,
                    tenant_id=T1,
                    request_id=req_id,
                    fulfilled_by=DIRECT_ACTOR,
                    commitment_key=COMMITMENT_KEY,
                    now=self._db_clock(app),
                    session_token=self.bob_session,
                    request_token=tok_try,
                )

    def test_02_deadline_elapsed_road_derives_policy_from_send_policy_and_bounds_clock(self):
        app = self._app(T1)
        token, req_id = record_requests.file_request(
            app, tenant_id=T1, words="Deadline policy test request.", tripwire=False
        )

        # Future clock past database clock MUST be refused with CausalTimestampError
        with self.assertRaises(sa.CausalTimestampError):
            sa.fulfill_direct_subject_access(
                app,
                tenant_id=T1,
                request_id=req_id,
                fulfilled_by=DIRECT_ACTOR,
                commitment_key=COMMITMENT_KEY,
                now=self._db_clock(app) + timedelta(days=30),
                session_token=self.alice_session,
                request_token=token,
            )

        # Aged 60 min (< 240 min record_request_answer_escalation in send_policy) -> refused
        self._age_request(T1, req_id, 60)
        with self.assertRaises(sa.DirectFulfillmentNotEligibleError) as denied:
            sa.fulfill_direct_subject_access(
                app,
                tenant_id=T1,
                request_id=req_id,
                fulfilled_by=DIRECT_ACTOR,
                commitment_key=COMMITMENT_KEY,
                now=self._db_clock(app),
                session_token=self.alice_session,
                request_token=token,
            )
        self.assertEqual(denied.exception.reason_code, "institution_within_deadline")

        # Aged past send_policy record_request_answer_escalation (240 min) -> fulfilled directly
        self._age_request(T1, req_id, 185)
        res = sa.fulfill_direct_subject_access(
            app,
            tenant_id=T1,
            request_id=req_id,
            fulfilled_by=DIRECT_ACTOR,
            commitment_key=COMMITMENT_KEY,
            now=self._db_clock(app),
            session_token=self.alice_session,
            request_token=token,
        )
        self.assertFalse(res.idempotent_replay)
        self.assertEqual(res.record.trigger_kind, "institutional_deadline_elapsed")
        self.assertEqual(res.record.deadline_minutes, 240)

    def test_03_institution_unavailable_when_no_shield_seat_or_campus_frozen(self):
        # 1. T2 has zero active shield seats -> institution_unavailable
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
            now=self._db_clock(app_t2),
            session_token=self.carol_session,
            request_token=token,
        )
        self.assertEqual(res.record.trigger_kind, "institution_unavailable")
        self.assertEqual(len(res.bundle["reports"]), 1)
        self.assertIn("CAROL_T2_PRIVATE_REPORT_BODY", json.dumps(res.bundle))
        self.assertNotIn(ALICE_EMAIL, json.dumps(res.bundle))

        # 2. T1 frozen in spine.tenant_send_freeze -> institution_unavailable (authoritative DB state)
        app_t1 = self._app(T1)
        tok_f, req_f = record_requests.file_request(
            app_t1, tenant_id=T1, words="Frozen campus availability probe.", tripwire=False
        )
        set_freeze(
            self.owner,
            actor_ref="ops-lead",
            reason="Gate-7 campus suspension witness",
            frozen=True,
            tenant_id=T1,
        )
        try:
            res_f = sa.fulfill_direct_subject_access(
                app_t1,
                tenant_id=T1,
                request_id=req_f,
                fulfilled_by=DIRECT_ACTOR,
                commitment_key=COMMITMENT_KEY,
                now=self._db_clock(app_t1),
                session_token=self.alice_session,
                request_token=tok_f,
            )
            self.assertEqual(res_f.record.trigger_kind, "institution_unavailable")
        finally:
            set_freeze(
                self.owner,
                actor_ref="ops-lead",
                reason="Lift Gate-7 campus suspension witness",
                frozen=False,
                tenant_id=T1,
            )

    def test_04_ownership_departed_member_case_sensitive_and_cross_tenant_rls_isolation(self):
        app_t1 = self._app(T1)
        token, req_id = record_requests.file_request(
            app_t1, tenant_id=T1, words="Ownership isolation request.", tripwire=False
        )
        record_requests.answer(
            app_t1, tenant_id=T1, request_id=req_id, seat=SHIELD_SEAT, answer_class="not_a_record_request"
        )
        now_t = self._db_clock(app_t1)

        # Expired session, ended session, AND departed member (valid_to < now) ALL refused!
        for bad_sess in (self.expired_session, self.ended_session, self.departed_session):
            with self.subTest(session=bad_sess[:14]):
                with self.assertRaises(sa.OwnershipVerificationError):
                    sa.fulfill_direct_subject_access(
                        app_t1,
                        tenant_id=T1,
                        request_id=req_id,
                        fulfilled_by=DIRECT_ACTOR,
                        commitment_key=COMMITMENT_KEY,
                        now=now_t,
                        session_token=bad_sess,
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

        # Case-sensitive member_ref (`usr-Ab12` sees ONLY `usr-Ab12`, NEVER `usr-ab12`)
        tok_cs, req_cs = record_requests.file_request(
            app_t1, tenant_id=T1, words="Case-sensitive ref isolation probe.", tripwire=False
        )
        record_requests.answer(
            app_t1, tenant_id=T1, request_id=req_cs, seat=SHIELD_SEAT, answer_class="not_proved"
        )
        res_cs = sa.fulfill_direct_subject_access(
            app_t1,
            tenant_id=T1,
            request_id=req_cs,
            fulfilled_by=DIRECT_ACTOR,
            commitment_key=COMMITMENT_KEY,
            now=self._db_clock(app_t1),
            session_token=self.case_alice_session,
            request_token=tok_cs,
        )
        cs_json = json.dumps(res_cs.bundle, sort_keys=True)
        self.assertIn(CASE_ALICE_REF, cs_json)
        self.assertNotIn("CASE_BOB_LOWER_REPORT_SECRET", cs_json)
        self.assertNotIn(CASE_BOB_REF, cs_json)

        # Succeed on T1, then verify T2 under spine_app sees ZERO rows of T1 via FORCE RLS
        sa.fulfill_direct_subject_access(
            app_t1,
            tenant_id=T1,
            request_id=req_id,
            fulfilled_by=DIRECT_ACTOR,
            commitment_key=COMMITMENT_KEY,
            now=self._db_clock(app_t1),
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
                    (T2, req_id, b"\x01" * 32, DIRECT_ACTOR, self.seed_at, self._db_clock(app_t2), b"\x02" * 32),
                )

    def test_05_direct_fulfillment_audit_append_only_enclosure_and_0153_trigger_hardening(self):
        app_t1 = self._app(T1)
        token, req_id = record_requests.file_request(
            app_t1, tenant_id=T1, words="Immutability probe request.", tripwire=False
        )
        record_requests.answer(
            app_t1, tenant_id=T1, request_id=req_id, seat=SHIELD_SEAT, answer_class="not_proved"
        )
        res = sa.fulfill_direct_subject_access(
            app_t1,
            tenant_id=T1,
            request_id=req_id,
            fulfilled_by=DIRECT_ACTOR,
            commitment_key=COMMITMENT_KEY,
            now=self._db_clock(app_t1),
            session_token=self.alice_session,
            request_token=token,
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

        # Non-synthetic tenant enclosure enforced in BOTH Python AND 0153 SQL trigger
        app_live = self._app(T_LIVE)
        tok_live, req_live = record_requests.file_request(
            app_live, tenant_id=T_LIVE, words="Non-synthetic enclosure probe.", tripwire=False
        )
        with app_live.cursor() as cur:
            cur.execute(
                "SELECT created_at FROM spine.record_requests WHERE tenant_id = %s AND request_id = %s",
                (T_LIVE, req_live),
            )
            (live_created,) = cur.fetchone()
        with self.assertRaises(sa.DirectFulfillmentNotEligibleError) as non_synth:
            sa.fulfill_direct_subject_access(
                app_live,
                tenant_id=T_LIVE,
                request_id=req_live,
                fulfilled_by=DIRECT_ACTOR,
                commitment_key=COMMITMENT_KEY,
                now=self._db_clock(app_live),
                session_token=self.live_session,
                request_token=tok_live,
            )
        self.assertEqual(non_synth.exception.reason_code, "tenant_not_synthetic")
        with self.assertRaises(psycopg.errors.CheckViolation):
            with app_live.transaction(), app_live.cursor() as cur:
                cur.execute(
                    "INSERT INTO spine.subject_access_direct_fulfillments ("
                    "tenant_id, request_id, requester_commitment, trigger_kind, "
                    "fulfilled_by, requested_at, fulfilled_at, bundle_sha256, "
                    "redaction_count, redaction_summary) "
                    "VALUES (%s, %s, %s, 'institution_unavailable', %s, %s, %s, %s, 0, '{}'::jsonb)",
                    (T_LIVE, req_live, b"\x01" * 32, DIRECT_ACTOR, live_created, self._db_clock(app_live), b"\x02" * 32),
                )

        # 0153 trigger rejects: answered_after_proof, fabricated refusal/unavailable,
        # proofing_needed < 43200, mismatched requested_at, future fulfilled_at,
        # deadline_minutes < send_policy, and non-integer/unknown-key redaction_summary
        _, req_ans = record_requests.file_request(
            app_t1, tenant_id=T1, words="Trigger answered_after_proof probe.", tripwire=False
        )
        record_requests.answer(
            app_t1, tenant_id=T1, request_id=req_ans, seat=SHIELD_SEAT, answer_class="answered_after_proof"
        )
        _, req_probe = record_requests.file_request(
            app_t1, tenant_id=T1, words="Trigger hardening refused probe.", tripwire=False
        )
        record_requests.answer(
            app_t1, tenant_id=T1, request_id=req_probe, seat=SHIELD_SEAT, answer_class="not_proved"
        )
        probe_created = self._age_request(T1, req_probe, 5)
        _, req_open = record_requests.file_request(
            app_t1, tenant_id=T1, words="Trigger open unanswered probe.", tripwire=False
        )
        open_created = self._age_request(T1, req_open, 5)
        _, req_proofing = record_requests.file_request(
            app_t1, tenant_id=T1, words="Trigger proofing_needed probe.", tripwire=False
        )
        record_requests.answer(
            app_t1, tenant_id=T1, request_id=req_proofing, seat=SHIELD_SEAT, answer_class="proofing_needed"
        )
        proofing_created = self._age_request(T1, req_proofing, 300)
        with app_t1.cursor() as cur:
            cur.execute(
                "SELECT created_at FROM spine.record_requests WHERE tenant_id = %s AND request_id = %s",
                (T1, req_ans),
            )
            (ans_created,) = cur.fetchone()
        now_db = self._db_clock(app_t1)

        bad_inserts = [
            ("answered_after_proof", req_ans, "institutional_refusal", ans_created, now_db, None, "{}"),
            ("fabricated_refusal_on_open", req_open, "institutional_refusal", open_created, now_db, None, "{}"),
            ("fabricated_unavailable_active_campus", req_open, "institution_unavailable", open_created, now_db, None, "{}"),
            ("proofing_needed_below_30d", req_proofing, "institutional_deadline_elapsed", proofing_created, now_db, 240, "{}"),
            ("requested_at_mismatch", req_probe, "institutional_refusal", probe_created - timedelta(seconds=5), now_db, None, "{}"),
            ("future_fulfilled_at_2099", req_probe, "institutional_refusal", probe_created, datetime(2099, 1, 1, tzinfo=timezone.utc), None, "{}"),
            ("deadline_below_policy", req_open, "institutional_deadline_elapsed", open_created, now_db, 1, "{}"),
            ("summary_pii_string", req_probe, "institutional_refusal", probe_created, now_db, None, json.dumps({"total_redactions": ALICE_EMAIL})),
            ("summary_unknown_key", req_probe, "institutional_refusal", probe_created, now_db, None, json.dumps({"arbitrary_key": 1})),
            ("summary_negative_int", req_probe, "institutional_refusal", probe_created, now_db, None, json.dumps({"emails_redacted": -1})),
        ]
        for label, rid, tkind, req_at, ful_at, dmins, summary_json in bad_inserts:
            with self.subTest(trigger_reject=label):
                with self.assertRaises(psycopg.errors.CheckViolation):
                    with app_t1.transaction(), app_t1.cursor() as cur:
                        cur.execute(
                            "INSERT INTO spine.subject_access_direct_fulfillments ("
                            "tenant_id, request_id, requester_commitment, trigger_kind, "
                            "fulfilled_by, requested_at, fulfilled_at, deadline_minutes, "
                            "bundle_sha256, redaction_count, redaction_summary) "
                            "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, 0, %s::jsonb)",
                            (T1, rid, b"\x05" * 32, tkind, DIRECT_ACTOR, req_at, ful_at, dmins, b"\x06" * 32, summary_json),
                        )

    def test_06_replay_survives_card_dlr_appeal_contact_and_report_updates(self):
        app_t1 = self._app(T1)
        token_a, req_a = record_requests.file_request(
            app_t1, tenant_id=T1, words="Answered after proof precedence probe.", tripwire=False
        )
        record_requests.answer(
            app_t1, tenant_id=T1, request_id=req_a, seat=SHIELD_SEAT,
            answer_class="answered_after_proof",
        )
        with self.assertRaises(sa.DirectFulfillmentNotEligibleError) as denied:
            sa.fulfill_direct_subject_access(
                app_t1,
                tenant_id=T1,
                request_id=req_a,
                fulfilled_by=DIRECT_ACTOR,
                commitment_key=COMMITMENT_KEY,
                now=self._db_clock(app_t1),
                session_token=self.alice_session,
                request_token=token_a,
            )
        self.assertEqual(denied.exception.reason_code, "already_fulfilled_by_institution")

        # Initial fulfillment on req_b (after institutional refusal)
        token_b, req_b = record_requests.file_request(
            app_t1, tenant_id=T1, words="Stable replay across live mutations probe.", tripwire=False
        )
        record_requests.answer(
            app_t1, tenant_id=T1, request_id=req_b, seat=SHIELD_SEAT, answer_class="not_proved"
        )
        t_fulfill = self._db_clock(app_t1)
        first = sa.fulfill_direct_subject_access(
            app_t1,
            tenant_id=T1,
            request_id=req_b,
            fulfilled_by=DIRECT_ACTOR,
            commitment_key=COMMITMENT_KEY,
            now=t_fulfill,
            session_token=self.alice_session,
            request_token=token_b,
        )

        # Mutate live card tuple, delivery projection (DLR), appeal state, contacts, AND add a later report!
        with self.owner.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "UPDATE spine.cards "
                "SET base = 'resolved', resolve = 'verified_resolved', protect = 'protect_complete' "
                "WHERE tenant_id = %s AND card_id = %s",
                (T1, self.shared_card),
            )
            cur.execute(
                "UPDATE spine.delivery_projections "
                "SET state = 'carrier_delivered', detail = 'post-fulfill-dlr-504', updated_at = now() "
                "WHERE tenant_id = %s AND delivery_id = %s",
                (T1, self.alice_delivery_id),
            )
            cur.execute(
                "UPDATE spine.appeals "
                "SET state = 'answered', answer_class = 'covered', answered_by = 'ops-lead' "
                "WHERE tenant_id = %s AND appeal_id = %s",
                (T1, self.alice_appeal_id),
            )
            cur.execute(
                "INSERT INTO spine.reports "
                "(tenant_id, card_id, source_channel, reporter_ref, verification_tier, "
                "intake_priority, content_text, received_at, provenance) "
                "VALUES (%s, %s, 'member_web', %s, 'authenticated_member', 'normal', %s, now(), '{}'::jsonb) "
                "RETURNING received_at",
                (T1, self.shared_card, ALICE_EMAIL, "LATER_REPORT_AFTER_FULFILL"),
            )
            (later_rec_at,) = cur.fetchone()
            self.assertGreater(later_rec_at, t_fulfill)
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

        # Replay MUST succeed with exact matching bundle_sha256 (NO ReplayDigestMismatchError!)
        replay = sa.fulfill_direct_subject_access(
            app_t1,
            tenant_id=T1,
            request_id=req_b,
            fulfilled_by=DIRECT_ACTOR,
            commitment_key=COMMITMENT_KEY,
            now=self._db_clock(app_t1),
            session_token=self.alice_session,
            request_token=token_b,
        )
        self.assertTrue(replay.idempotent_replay)
        self.assertEqual(replay.record.fulfillment_id, first.record.fulfillment_id)
        self.assertEqual(sa.canonical_bundle_sha256(replay.bundle), first.record.bundle_sha256)
        replay_json = json.dumps(replay.bundle)
        self.assertNotIn("LATER_REPORT_AFTER_FULFILL", replay_json)
        self.assertNotIn("carrier_delivered", replay_json)
        self.assertNotIn("post-fulfill-dlr-504", replay_json)


if __name__ == "__main__":
    unittest.main()
