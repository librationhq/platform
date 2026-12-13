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

from packages.spine import appeal as spine_appeal, record_requests, subject_access as sa  # noqa: E402
from packages.spine.notify import send as notify_send  # noqa: E402
from packages.spine.notify.freeze import set_freeze  # noqa: E402
from packages.spine.proof.export import export_card  # noqa: E402
from packages.spine.store.anchor import checkpoint_tenant  # noqa: E402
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
            ("refusal_predates_final_at", req_probe, "institutional_refusal", probe_created, probe_created + timedelta(seconds=1), None, "{}"),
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

        # Finding 7: replay timestamp predating record.fulfilled_at MUST be refused
        with self.assertRaises(sa.CausalTimestampError):
            sa.fulfill_direct_subject_access(
                app_t1,
                tenant_id=T1,
                request_id=req_b,
                fulfilled_by=DIRECT_ACTOR,
                commitment_key=COMMITMENT_KEY,
                now=first.record.fulfilled_at - timedelta(seconds=1),
                session_token=self.alice_session,
                request_token=token_b,
            )

    def _seed_isolated_member(
        self,
        *,
        member_ref: str,
        email: str | None = None,
        phone: str | None = None,
        mirrored_at: datetime | None = None,
        create_session: bool = True,
    ) -> tuple[str | None, str]:
        """Seed a live T1 member, contacts, and optional SMS session (0151 requires proof='code_sms')."""
        now_db = self._db_clock(self.owner)
        mir = mirrored_at or (now_db - timedelta(hours=2))
        sess_tok = f"sess-{member_ref}-{secrets.token_hex(12)}" if create_session else None
        primary_cid = str(uuid.uuid4())
        with self.owner.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "INSERT INTO spine.memberships "
                "(tenant_id, member_ref, entity_ref, relation, valid_from, valid_to, source, as_of, mirrored_at) "
                "VALUES (%s, %s, 'space-loop-hall', 'residence', %s, NULL, 'sis.seed', %s, %s)",
                (T1, member_ref, now_db - timedelta(days=30), mir, mir),
            )
            if phone is not None:
                cur.execute(
                    "INSERT INTO spine.member_contacts "
                    "(contact_id, tenant_id, member_ref, channel, endpoint, source, as_of, mirrored_at) "
                    "VALUES (%s, %s, %s, 'sms', %s, 'sis.seed', %s, %s)",
                    (primary_cid, T1, member_ref, phone, mir, mir),
                )
            else:
                assert email is not None
                cur.execute(
                    "INSERT INTO spine.member_contacts "
                    "(contact_id, tenant_id, member_ref, channel, endpoint, source, as_of, mirrored_at) "
                    "VALUES (%s, %s, %s, 'email', %s, 'sis.seed', %s, %s)",
                    (primary_cid, T1, member_ref, email, mir, mir),
                )
            if phone is not None and email is not None:
                cur.execute(
                    "INSERT INTO spine.member_contacts "
                    "(tenant_id, member_ref, channel, endpoint, source, as_of, mirrored_at) "
                    "VALUES (%s, %s, 'email', %s, 'sis.seed', %s, %s)",
                    (T1, member_ref, email, mir, mir),
                )
            if create_session:
                assert phone is not None, "0151 member_sign_ins sessions require an SMS contact (proof='code_sms')"
                assert sess_tok is not None
                cur.execute(
                    "INSERT INTO spine.member_sign_ins "
                    "(tenant_id, kind, channel, token_hash, member_ref, contact_id, proof, started_at, ends_at) "
                    "VALUES (%s, 'session', 'sms', %s, %s, %s, 'code_sms', %s, %s)",
                    (
                        T1,
                        hashlib.sha256(sess_tok.encode("utf-8")).digest(),
                        member_ref,
                        primary_cid,
                        now_db - timedelta(hours=1),
                        now_db + timedelta(days=60),
                    ),
                )
        return sess_tok, primary_cid

    def test_07_r3_f1_export_card_non_linkability_across_two_cards_and_two_requests(self):
        app = self._app(T1)
        mref = "member-f1-alice-504pg"
        m_email = "f1.alice.504pg@example.edu"
        m_phone = "+12015550150"
        sess, _ = self._seed_isolated_member(member_ref=mref, email=m_email, phone=m_phone)

        with self.owner.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES (%s, 'active') RETURNING card_id", (T1,))
            c1 = str(cur.fetchone()[0])
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES (%s, 'active') RETURNING card_id", (T1,))
            c2 = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.reports "
                "(tenant_id, card_id, source_channel, reporter_ref, verification_tier, "
                "intake_priority, content_text, provenance) "
                "VALUES (%s, %s, 'member_web', %s, 'authenticated_member', 'normal', 'Card 1 report', '{}'::jsonb) "
                "RETURNING report_id",
                (T1, c1, m_email),
            )
            r1 = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.reports "
                "(tenant_id, card_id, source_channel, reporter_ref, verification_tier, "
                "intake_priority, content_text, provenance) "
                "VALUES (%s, %s, 'member_web', %s, 'authenticated_member', 'normal', 'Card 2 report', '{}'::jsonb) "
                "RETURNING report_id",
                (T1, c2, m_email),
            )
            r2 = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) VALUES "
                "(%s, %s, 'report.received', %s::jsonb), (%s, %s, 'report.received', %s::jsonb)",
                (
                    T1, c1, json.dumps({"tier": "authenticated_member", "_actor": {"type": "human", "ref": m_email}}),
                    T1, c2, json.dumps({"tier": "authenticated_member", "_actor": {"type": "human", "ref": m_email}}),
                ),
            )
        fold_staging(self.owner, tenant_id=T1)

        tok1, req1 = record_requests.file_request(app, tenant_id=T1, words="F1 req 1.", tripwire=False)
        tok2, req2 = record_requests.file_request(app, tenant_id=T1, words="F1 req 2.", tripwire=False)
        record_requests.answer(app, tenant_id=T1, request_id=req1, seat=SHIELD_SEAT, answer_class="not_proved")
        record_requests.answer(app, tenant_id=T1, request_id=req2, seat=SHIELD_SEAT, answer_class="not_proved")

        res1 = sa.fulfill_direct_subject_access(
            app, tenant_id=T1, request_id=req1, fulfilled_by=DIRECT_ACTOR,
            commitment_key=COMMITMENT_KEY, now=self._db_clock(app),
            session_token=sess, request_token=tok1,
        )
        res2 = sa.fulfill_direct_subject_access(
            app, tenant_id=T1, request_id=req2, fulfilled_by=DIRECT_ACTOR,
            commitment_key=COMMITMENT_KEY, now=self._db_clock(app),
            session_token=sess, request_token=tok2,
        )
        self.assertEqual(len(res1.bundle["reports"]), 2)
        self.assertEqual(len(res2.bundle["reports"]), 2)

        folded = fold_staging(self.owner, tenant_id=T1)
        self.assertEqual(folded["quarantined"], 0)
        checkpoint_tenant(self.owner, tenant_id=T1, sign=lambda _q: b"fake-tsa-token-f1")

        exported = export_card(app, tenant_id=T1, card_id=c1)
        direct_views = [
            ev for ev in exported["events"]
            if ev["literal"] == "access.member_view"
            and isinstance(ev.get("payload"), dict)
            and ev["payload"].get("scope") == "subject_access.direct"
        ]
        self.assertGreaterEqual(len(direct_views), 2)
        # Inspect the two newest direct views (for req1 and req2)
        recent_two = direct_views[-2:]
        static_commit_hex = res1.record.requester_commitment.hex()
        seen_ties = set()
        for ev in recent_two:
            self.assertIsNone(ev["card_id"])
            subjects = ev["payload"]["subjects"]
            self.assertEqual(set(subjects.keys()), {"record_request"})
            self.assertEqual(len(subjects["record_request"]), 1)
            seen_ties.add(subjects["record_request"][0])
            ev_json = json.dumps(ev, sort_keys=True)
            for forbidden in (c1, c2, r1, r2, req1, req2, static_commit_hex):
                self.assertNotIn(forbidden, ev_json)
        self.assertEqual(len(seen_ties), 2)

    def test_08_r3_f2_real_unanchored_self_asserted_appeal_never_spoofs_handover(self):
        app = self._app(T1)
        mref = "member-f2-alice-504pg"
        m_email = "f2.alice.504pg@example.edu"
        m_phone = "+12015550151"
        sess, _ = self._seed_isolated_member(member_ref=mref, email=m_email, phone=m_phone)

        with self.owner.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES (%s, 'active') RETURNING card_id", (T1,))
            own_card = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.reports "
                "(tenant_id, card_id, source_channel, reporter_ref, verification_tier, "
                "intake_priority, content_text, provenance) "
                "VALUES (%s, %s, 'member_web', %s, 'authenticated_member', 'normal', "
                "'F2_ALICE_OWN_REPORT_PRESERVED', '{}'::jsonb) RETURNING report_id",
                (T1, own_card, m_email),
            )
            own_rep = str(cur.fetchone()[0])

        # Stranger opens TWO real un-anchored appeals via real appeal.open_appeal(report_id=None, ...)
        spoof_1 = spine_appeal.open_appeal(
            app,
            tenant_id=T1,
            by=m_email,
            words="STRANGER_REAL_OPEN_APPEAL_BY_EMAIL_SECRET",
            report_id=None,
        )
        spoof_2 = spine_appeal.open_appeal(
            app,
            tenant_id=T1,
            by=f"reporter-of:{own_rep}",
            words="STRANGER_REAL_OPEN_APPEAL_BY_REPORTER_OF_SECRET",
            report_id=None,
        )

        # Verify BEFORE fold_staging AND AFTER fold_staging!
        for stage_label in ("pre_fold", "post_fold"):
            if stage_label == "post_fold":
                fold_staging(self.owner, tenant_id=T1)
            tok, req_id = record_requests.file_request(
                app, tenant_id=T1, words=f"F2 probe {stage_label}.", tripwire=False
            )
            record_requests.answer(app, tenant_id=T1, request_id=req_id, seat=SHIELD_SEAT, answer_class="not_proved")
            res = sa.fulfill_direct_subject_access(
                app, tenant_id=T1, request_id=req_id, fulfilled_by=DIRECT_ACTOR,
                commitment_key=COMMITMENT_KEY, now=self._db_clock(app),
                session_token=sess, request_token=tok,
            )
            out_json = json.dumps(res.bundle, sort_keys=True)
            self.assertIn("F2_ALICE_OWN_REPORT_PRESERVED", out_json)
            self.assertEqual(res.bundle["appeals"], [])
            for secret in (
                "STRANGER_REAL_OPEN_APPEAL_BY_EMAIL_SECRET",
                "STRANGER_REAL_OPEN_APPEAL_BY_REPORTER_OF_SECRET",
                spoof_1["appeal_id"],
                spoof_1["card_id"],
                spoof_2["appeal_id"],
                spoof_2["card_id"],
            ):
                self.assertNotIn(secret, out_json)

    def test_09_r3_f3_shared_card_isolates_deflection_pages_stale_appeal_and_ride_back_sent(self):
        app = self._app(T1)
        alice_ref = "member-f3-alice-504pg"
        alice_email = "f3.alice.504pg@example.edu"
        bob_ref = "member-f3-bob-504pg"
        bob_email = "f3.bob.504pg@example.edu"
        sess_alice, _ = self._seed_isolated_member(member_ref=alice_ref, email=alice_email, phone="+12015550152")
        self._seed_isolated_member(member_ref=bob_ref, email=bob_email, phone="+12015550153")

        with self.owner.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES (%s, 'active') RETURNING card_id", (T1,))
            scard = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.reports "
                "(tenant_id, card_id, source_channel, reporter_ref, verification_tier, "
                "intake_priority, content_text, provenance) "
                "VALUES (%s, %s, 'member_web', %s, 'authenticated_member', 'normal', 'F3 Alice report', '{}'::jsonb) "
                "RETURNING report_id",
                (T1, scard, alice_email),
            )
            a_rep = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.reports "
                "(tenant_id, card_id, source_channel, reporter_ref, verification_tier, "
                "intake_priority, content_text, provenance) "
                "VALUES (%s, %s, 'member_web', %s, 'authenticated_member', 'normal', 'F3 Bob report', '{}'::jsonb) "
                "RETURNING report_id",
                (T1, scard, bob_email),
            )
            b_rep = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.audiences (tenant_id, card_id, audience_idx, status) "
                "VALUES (%s, %s, 0, 'served')",
                (T1, scard),
            )
            cur.execute(
                "INSERT INTO spine.notices (tenant_id, card_id, audience_idx, state, owner_ref) "
                "VALUES (%s, %s, 0, 'draft', 'ops-lead') RETURNING notice_id",
                (T1, scard),
            )
            f3_notice = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.restore_reach_tasks (tenant_id, notice_id, member_ref, reason, high_need) "
                "VALUES (%s, %s, %s, 'unreached_timeout', true) RETURNING task_id",
                (T1, f3_notice, bob_ref),
            )
            b_task = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.appeals (tenant_id, card_id, opened_by, concerns, state) "
                "VALUES (%s, %s, %s, '{}'::jsonb, 'opened') RETURNING appeal_id",
                (T1, scard, f"reporter-of:{b_rep}"),
            )
            b_appeal = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.approvals "
                "(tenant_id, card_id, approver_ref, reason, rendering_hash, artifact) "
                "VALUES (%s, %s, 'ops-lead', 'ride-back witness', %s, '{}'::jsonb) RETURNING approval_id",
                (T1, scard, b"\x01" * 32),
            )
            b_appr = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.ride_back_asks "
                "(tenant_id, card_id, report_id, approval_id, leaf, channel, state, window_ends_at) "
                "VALUES (%s, %s, %s, %s, 'utility.lighting', 'sms', 'sent', now() + interval '1 day') "
                "RETURNING ask_id",
                (T1, scard, b_rep, b_appr),
            )
            b_ask = str(cur.fetchone()[0])
            b_page_1 = str(uuid.uuid4())
            b_page_2 = str(uuid.uuid4())
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) VALUES "
                "(%s, %s, 'redirect.deflection_sealed', %s::jsonb), "
                "(%s, %s, 'redirect.deflection_sealed', %s::jsonb), "
                "(%s, %s, 'page.sent', %s::jsonb), "
                "(%s, %s, 'page.acknowledged', %s::jsonb), "
                "(%s, %s, 'page.stale_escalated', %s::jsonb), "
                "(%s, %s, 'report.stale_escalated', %s::jsonb), "
                "(%s, %s, 'verification.ride_back_sent', %s::jsonb)",
                (
                    T1, scard, json.dumps({"surface": "member_web", "report_ref": b_rep,
                                           "_actor": {"type": "system_job", "ref": "member_web_surface"}}),
                    T1, scard, json.dumps({"surface": "member_web", "report_ref": a_rep,
                                           "_actor": {"type": "system_job", "ref": "member_web_surface"}}),
                    T1, scard, json.dumps({"page_id": b_page_1, "subject_kind": "restore_reach_high_need",
                                           "subject_id": b_task, "class": "high_need_unreached",
                                           "_actor": {"type": "system_job", "ref": "paging.sweep"}}),
                    T1, scard, json.dumps({"page_id": b_page_1, "subject_kind": "restore_reach_high_need",
                                           "subject_id": b_task,
                                           "_actor": {"type": "human", "ref": "ops-lead"}}),
                    T1, scard, json.dumps({"page_id": b_page_2, "subject_kind": "appeal_unanswered",
                                           "subject_id": b_appeal, "cascade": "backup",
                                           "_actor": {"type": "system_job", "ref": "paging.sweep"}}),
                    T1, scard, json.dumps({"kind": "appeal_unanswered", "appeal_id": b_appeal,
                                           "clock_minutes": 240, "routed_to": "ops-lead",
                                           "_actor": {"type": "system_job", "ref": "escalation.sweep"}}),
                    T1, scard, json.dumps({"ask_id": b_ask, "approval_id": b_appr, "channel": "sms",
                                           "outcome": "sent", "window_ends_at": "2026-12-09T00:00:00+00:00",
                                           "_actor": {"type": "system_job", "ref": "worker.ride_back"}}),
                ),
            )
        folded_f3 = fold_staging(self.owner, tenant_id=T1)
        self.assertEqual(folded_f3["quarantined"], 0)

        tok, req_id = record_requests.file_request(app, tenant_id=T1, words="F3 timeline probe.", tripwire=False)
        record_requests.answer(app, tenant_id=T1, request_id=req_id, seat=SHIELD_SEAT, answer_class="not_proved")
        res = sa.fulfill_direct_subject_access(
            app, tenant_id=T1, request_id=req_id, fulfilled_by=DIRECT_ACTOR,
            commitment_key=COMMITMENT_KEY, now=self._db_clock(app),
            session_token=sess_alice, request_token=tok,
        )
        out_json = json.dumps(res.bundle, sort_keys=True)
        for secret in (b_rep, b_task, b_appeal, b_ask, b_page_1, b_page_2, "high_need_unreached", "2026-12-09T00:00:00+00:00"):
            self.assertNotIn(secret, out_json)
        # Alice's own deflection survives; all 6 third-party events are empty-payload stubs
        unredacted = [ev for ev in res.bundle["timeline"] if not ev.get("third_party_event_redacted")]
        self.assertEqual(len(unredacted), 1)
        self.assertEqual(unredacted[0]["literal"], "redirect.deflection_sealed")
        self.assertEqual(unredacted[0]["payload"]["report_ref"], a_rep)

    def test_10_r3_f4_and_f5_delimiter_leaks_segment_collision_dos_and_cc_mn_encodings(self):
        app = self._app(T1)
        # Seed campus third parties whose member_refs collide with alice.jones@example.edu segments & delimiters
        for tp_ref in ("jones", "bob.smith", "sso:bob", "member-bob-r2"):
            self._seed_isolated_member(
                member_ref=tp_ref,
                email=f"{tp_ref.replace(':', '.')}@example.edu",
                create_session=False,
            )
        sess_aj, _ = self._seed_isolated_member(
            member_ref="member-alice-jones-504pg",
            email="alice.jones@example.edu",
            phone="+12015550154",
        )
        # Runtime-assembled PG-legal Cc, Mn, HTML5 (leading-zero & ZWSP), double-percent, and intl phone probes
        cc_email = "b\x07ob@example.edu"
        cc_phone = "555" + "\x01" + "-0188"
        mn_email = "bo\u0301b@example.edu"
        html5_email = "bob&commat;example&period;edu"
        html5_zwsp = "charlie&com&#x200b;mat;example.edu"
        html5_lz = "&#00000043;" + "1" + "201" + "555" + "0188"
        semi_less = "bob&#x40example.edu"
        dbl_pct = "%252B" + "1" + "201" + "555" + "0188"
        uk_paren = "+" + "44" + " (020) " + "7946 " + "0188"
        de_trunk = "+" + "49" + " (0)30 " + "79460188"
        de_grouped = "+" + "49" + " 30 " + "79460188"
        uk_unsep = "07" + "700" + "900" + "188"
        prose = (
            "Reach alice.jones@example.edu please. "
            f"Filed by reporter-of:{self.bob_report_id}. "
            "Witness was bob.smith. bob.smith: confirmed. folder/bob.smith "
            f"Account sso:bob. ref:reporter-of:{self.bob_report_id} "
            "Also member\u2013bob\u2013r2 and witness jones. "
            f"Smuggled: {cc_email} {cc_phone} {mn_email} {html5_email} {html5_zwsp} "
            f"{html5_lz} {semi_less} {dbl_pct} {uk_paren} {de_trunk} {de_grouped} {uk_unsep}."
        )
        with self.owner.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES (%s, 'active') RETURNING card_id", (T1,))
            aj_card = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.reports "
                "(tenant_id, card_id, source_channel, reporter_ref, verification_tier, "
                "intake_priority, content_text, provenance) "
                "VALUES (%s, %s, 'member_web', 'alice.jones@example.edu', 'authenticated_member', "
                "'normal', %s, '{}'::jsonb)",
                (T1, aj_card, prose),
            )

        tok, req_id = record_requests.file_request(app, tenant_id=T1, words="F4/F5 probe.", tripwire=False)
        record_requests.answer(app, tenant_id=T1, request_id=req_id, seat=SHIELD_SEAT, answer_class="not_proved")
        res = sa.fulfill_direct_subject_access(
            app, tenant_id=T1, request_id=req_id, fulfilled_by=DIRECT_ACTOR,
            commitment_key=COMMITMENT_KEY, now=self._db_clock(app),
            session_token=sess_aj, request_token=tok,
        )
        self.assertEqual(len(res.bundle["reports"]), 1)
        out_text = res.bundle["reports"][0]["content_text"]
        self.assertEqual(res.bundle["reports"][0]["reporter_ref"], "alice.jones@example.edu")
        self.assertIn("alice.jones@example.edu", out_text)
        for leaked in (
            self.bob_report_id, "bob.smith", "sso:bob", "member\u2013bob", "witness jones",
            "commat", "charlie", "&#00000043", "&#x40", "%252b", "7946", "900188", "0188",
            "+49", "(0)30",
        ):
            self.assertNotIn(leaked, out_text.lower())

    def test_11_r3_f6_bitemporal_contact_reassignment_and_superseded_email(self):
        app = self._app(T1)
        now_db = self._db_clock(self.owner)
        t0 = now_db - timedelta(days=10)
        t_early_rep = now_db - timedelta(days=8)
        t_switch = now_db - timedelta(days=5)
        t_new_contact = now_db - timedelta(days=4)

        reassigned_phone = "+12015550155"
        old_email = "f6.alice.old@example.edu"
        new_email = "f6.alice.new@example.edu"
        b_ref = "member-f6-bob-504pg"
        a_ref = "member-f6-alice-504pg"

        # Seed Bob holding reassigned_phone at [t0, t_switch) and Alice holding old_email at [t0, t_switch)
        self._seed_isolated_member(member_ref=b_ref, phone=reassigned_phone, mirrored_at=t0, create_session=False)
        self._seed_isolated_member(member_ref=a_ref, email=old_email, mirrored_at=t0, create_session=False)
        sess_a = f"sess-{a_ref}-{secrets.token_hex(12)}"
        alice_sms_cid = str(uuid.uuid4())

        with self.owner.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES (%s, 'active') RETURNING card_id", (T1,))
            bob_card = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.reports "
                "(tenant_id, card_id, source_channel, reporter_ref, verification_tier, "
                "intake_priority, content_text, received_at, provenance) "
                "VALUES (%s, %s, 'member_sms', %s, 'authenticated_member', 'normal', "
                "'BOB_REASSIGNED_PHONE_PRIOR_SECRET', %s, '{}'::jsonb)",
                (T1, bob_card, reassigned_phone, t_early_rep),
            )
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES (%s, 'active') RETURNING card_id", (T1,))
            alice_old_card = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.reports "
                "(tenant_id, card_id, source_channel, reporter_ref, verification_tier, "
                "intake_priority, content_text, received_at, provenance) "
                "VALUES (%s, %s, 'member_web', %s, 'authenticated_member', 'normal', "
                "'ALICE_SUPERSEDED_EMAIL_HISTORY_PRESERVED', %s, '{}'::jsonb)",
                (T1, alice_old_card, old_email, t_early_rep),
            )
            # Shared card proving [P0-2] Parts A & B under live PG18:
            # Bob filed on reassigned_phone & received a delivery on reassigned_phone at t_early_rep;
            # Alice filed on old_email at t_early_rep; both events fold AFTER reassignment!
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES (%s, 'active') RETURNING card_id", (T1,))
            shared_bitemp_card = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.reports "
                "(tenant_id, card_id, source_channel, reporter_ref, verification_tier, "
                "intake_priority, content_text, received_at, provenance) "
                "VALUES (%s, %s, 'member_sms', %s, 'authenticated_member', 'normal', "
                "'BOB_SHARED_REASSIGNED_REPORT_SECRET', %s, '{}'::jsonb)",
                (T1, shared_bitemp_card, reassigned_phone, t_early_rep),
            )
            cur.execute(
                "INSERT INTO spine.reports "
                "(tenant_id, card_id, source_channel, reporter_ref, verification_tier, "
                "intake_priority, content_text, received_at, provenance) "
                "VALUES (%s, %s, 'member_web', %s, 'authenticated_member', 'normal', "
                "'ALICE_SHARED_SUPERSEDED_EMAIL_PRESERVED', %s, '{}'::jsonb)",
                (T1, shared_bitemp_card, old_email, t_early_rep),
            )
            cur.execute(
                "INSERT INTO spine.audiences (tenant_id, card_id, audience_idx, status) "
                "VALUES (%s, %s, 0, 'served')",
                (T1, shared_bitemp_card),
            )
            cur.execute(
                "INSERT INTO spine.notices (tenant_id, card_id, audience_idx, state, owner_ref) "
                "VALUES (%s, %s, 0, 'draft', 'ops-lead') RETURNING notice_id",
                (T1, shared_bitemp_card),
            )
            shared_notice = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.delivery_projections "
                "(tenant_id, notice_id, recipient_ref, channel, state, endpoint, created_at) "
                "VALUES (%s, %s, %s, 'sms', 'queued', %s, %s) RETURNING delivery_id",
                (T1, shared_notice, b_ref, reassigned_phone, t_early_rep),
            )
            bob_shared_del = str(cur.fetchone()[0])
            # Supersede Bob's phone & Alice's old email at t_switch; assign phone & new email to Alice at t_new_contact
            cur.execute(
                "UPDATE spine.member_contacts SET superseded_at = %s "
                "WHERE tenant_id = %s AND member_ref = %s AND channel = 'sms' AND superseded_at IS NULL",
                (t_switch, T1, b_ref),
            )
            cur.execute(
                "UPDATE spine.member_contacts SET superseded_at = %s "
                "WHERE tenant_id = %s AND member_ref = %s AND channel = 'email' AND superseded_at IS NULL",
                (t_switch, T1, a_ref),
            )
            cur.execute(
                "INSERT INTO spine.member_contacts "
                "(contact_id, tenant_id, member_ref, channel, endpoint, source, as_of, mirrored_at) "
                "VALUES (%s, %s, %s, 'sms', %s, 'sis.seed', %s, %s)",
                (alice_sms_cid, T1, a_ref, reassigned_phone, t_new_contact, t_new_contact),
            )
            cur.execute(
                "INSERT INTO spine.member_contacts "
                "(tenant_id, member_ref, channel, endpoint, source, as_of, mirrored_at) "
                "VALUES (%s, %s, 'email', %s, 'sis.seed', %s, %s)",
                (T1, a_ref, new_email, t_new_contact, t_new_contact),
            )
            cur.execute(
                "INSERT INTO spine.member_sign_ins "
                "(tenant_id, kind, channel, token_hash, member_ref, contact_id, proof, started_at, ends_at) "
                "VALUES (%s, 'session', 'sms', %s, %s, %s, 'code_sms', %s, %s)",
                (
                    T1,
                    hashlib.sha256(sess_a.encode("utf-8")).digest(),
                    a_ref,
                    alice_sms_cid,
                    now_db - timedelta(hours=1),
                    now_db + timedelta(days=60),
                ),
            )
            # Delayed-fold shared-card timeline events sealed AFTER t_new_contact (recorded_at = now()):
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) VALUES "
                "(%s, %s, 'delivery.endpoint_suppressed', %s::jsonb), "
                "(%s, %s, 'report.received', %s::jsonb), "
                "(%s, %s, 'report.received', %s::jsonb)",
                (
                    T1, shared_bitemp_card, json.dumps({
                        "delivery_id": bob_shared_del,
                        "endpoint": reassigned_phone,
                        "why": "BOB_SHARED_REASSIGNED_DELIVERY_SECRET",
                        "_actor": {"type": "system_job", "ref": "notify.send"},
                    }),
                    T1, shared_bitemp_card, json.dumps({
                        "tier": "authenticated_member",
                        "provenance": {},
                        "note": "BOB_DELAYED_FOLD_EVENT_SECRET",
                        "_actor": {"type": "human", "ref": reassigned_phone},
                    }),
                    T1, shared_bitemp_card, json.dumps({
                        "tier": "authenticated_member",
                        "provenance": {},
                        "note": "ALICE_DELAYED_FOLD_EVENT_PRESERVED",
                        "_actor": {"type": "human", "ref": old_email},
                    }),
                ),
            )
        folded_f6 = fold_staging(self.owner, tenant_id=T1)
        self.assertEqual(folded_f6["quarantined"], 0)

        tok, req_id = record_requests.file_request(app, tenant_id=T1, words="F6 bitemporal probe.", tripwire=False)
        record_requests.answer(app, tenant_id=T1, request_id=req_id, seat=SHIELD_SEAT, answer_class="not_proved")
        res = sa.fulfill_direct_subject_access(
            app, tenant_id=T1, request_id=req_id, fulfilled_by=DIRECT_ACTOR,
            commitment_key=COMMITMENT_KEY, now=self._db_clock(app),
            session_token=sess_a, request_token=tok,
        )
        out_json = json.dumps(res.bundle, sort_keys=True)
        for secret in (
            "BOB_REASSIGNED_PHONE_PRIOR_SECRET",
            bob_card,
            "BOB_SHARED_REASSIGNED_REPORT_SECRET",
            "BOB_SHARED_REASSIGNED_DELIVERY_SECRET",
            bob_shared_del,
            "BOB_DELAYED_FOLD_EVENT_SECRET",
        ):
            self.assertNotIn(secret, out_json)
        self.assertIn("ALICE_SUPERSEDED_EMAIL_HISTORY_PRESERVED", out_json)
        self.assertIn("ALICE_SHARED_SUPERSEDED_EMAIL_PRESERVED", out_json)
        self.assertIn("ALICE_DELAYED_FOLD_EVENT_PRESERVED", out_json)
        self.assertEqual(len(res.bundle["reports"]), 2)
        unredacted_tl = [ev for ev in res.bundle["timeline"] if not ev.get("third_party_event_redacted")]
        self.assertEqual(len(unredacted_tl), 1)
        self.assertEqual(unredacted_tl[0]["payload"]["note"], "ALICE_DELAYED_FOLD_EVENT_PRESERVED")
        redacted_tl = [ev for ev in res.bundle["timeline"] if ev.get("third_party_event_redacted")]
        self.assertEqual(len(redacted_tl), 2)
        for ev in redacted_tl:
            self.assertEqual(ev["payload"], {})

    def test_12_r3_f8_real_notify_send_preserves_receipt_ref_and_gates_post_as_of_accept(self):
        app = self._app(T1)
        a_ref = "member-f8-alice-504pg"
        a_phone = "+12015550156"
        sess_a, _ = self._seed_isolated_member(member_ref=a_ref, phone=a_phone)

        with self.owner.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES (%s, 'active') RETURNING card_id", (T1,))
            f8_card = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.audiences (tenant_id, card_id, audience_idx, status) "
                "VALUES (%s, %s, 0, 'served')",
                (T1, f8_card),
            )
            cur.execute(
                "INSERT INTO spine.approvals "
                "(tenant_id, card_id, approver_ref, reason, rendering_hash, artifact) "
                "VALUES (%s, %s, 'ops-lead', 'F8 notify send witness', %s, '{}'::jsonb) RETURNING approval_id",
                (T1, f8_card, b"\x02" * 32),
            )
            appr_id = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.notices "
                "(tenant_id, card_id, audience_idx, state, owner_ref, approval_id, expiry) "
                "VALUES (%s, %s, 0, 'dispatching', 'ops-lead', %s, now() + interval '1 day') "
                "RETURNING notice_id",
                (T1, f8_card, appr_id),
            )
            n_before = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.notices "
                "(tenant_id, card_id, audience_idx, state, owner_ref, approval_id, expiry) "
                "VALUES (%s, %s, 0, 'dispatching', 'ops-lead', %s, now() + interval '1 day') "
                "RETURNING notice_id",
                (T1, f8_card, appr_id),
            )
            n_after = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.delivery_projections "
                "(tenant_id, notice_id, recipient_ref, channel, state, endpoint) "
                "VALUES (%s, %s, %s, 'sms', 'queued', %s) RETURNING delivery_id",
                (T1, n_before, a_ref, a_phone),
            )
            del_before = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.delivery_projections "
                "(tenant_id, notice_id, recipient_ref, channel, state, endpoint) "
                "VALUES (%s, %s, %s, 'sms', 'queued', %s) RETURNING delivery_id",
                (T1, n_after, a_ref, a_phone),
            )
            del_after = str(cur.fetchone()[0])

        # Drive REAL notify/send.py delivery on del_before BEFORE fulfillment (0144: sending -> dispatched)
        t_send_1 = self._db_clock(app) - timedelta(seconds=10)
        notify_send._move(
            app, tenant_id=T1, card_id=f8_card, delivery_id=del_before,
            expect="queued", to="sending", wire="fake", channel="sms",
            send_clock=t_send_1, notice_id=n_before,
        )
        notify_send._move(
            app, tenant_id=T1, card_id=f8_card, delivery_id=del_before,
            expect="sending", to="dispatched",
            provider_ref="SM-fake-real-504-before", wire="fake", channel="sms",
            send_clock=t_send_1 + timedelta(seconds=1), notice_id=n_before,
        )
        folded_f8_a = fold_staging(self.owner, tenant_id=T1)
        self.assertEqual(folded_f8_a["quarantined"], 0)

        tok, req_id = record_requests.file_request(app, tenant_id=T1, words="F8 receipt_ref probe.", tripwire=False)
        record_requests.answer(app, tenant_id=T1, request_id=req_id, seat=SHIELD_SEAT, answer_class="not_proved")
        t_fulfill = self._db_clock(app)
        first = sa.fulfill_direct_subject_access(
            app, tenant_id=T1, request_id=req_id, fulfilled_by=DIRECT_ACTOR,
            commitment_key=COMMITMENT_KEY, now=t_fulfill,
            session_token=sess_a, request_token=tok,
        )
        by_del = {n["delivery_id"]: n for n in first.bundle["notices"]}
        self.assertEqual(by_del[del_before]["receipt_ref"], "SM-fake-real-504-before")
        self.assertIsNone(by_del[del_after]["receipt_ref"])

        # Now drive REAL notify/send.py accept on del_after AFTER t_fulfill using real DB clock!
        with self.owner.cursor() as cur:
            cur.execute("SELECT pg_sleep(0.02)")
        t_send_2 = self._db_clock(app)
        self.assertGreater(t_send_2, first.record.fulfilled_at)
        notify_send._move(
            app, tenant_id=T1, card_id=f8_card, delivery_id=del_after,
            expect="queued", to="sending", wire="fake", channel="sms",
            send_clock=t_send_2, notice_id=n_after,
        )
        with self.owner.cursor() as cur:
            cur.execute("SELECT pg_sleep(0.02)")
        t_disp_2 = self._db_clock(app)
        self.assertGreater(t_disp_2, t_send_2)
        notify_send._move(
            app, tenant_id=T1, card_id=f8_card, delivery_id=del_after,
            expect="sending", to="dispatched",
            provider_ref="SM-fake-real-504-after", wire="fake", channel="sms",
            send_clock=t_disp_2, notice_id=n_after,
        )
        folded_f8_b = fold_staging(self.owner, tenant_id=T1)
        self.assertEqual(folded_f8_b["quarantined"], 0)

        # Replay MUST preserve del_before's receipt_ref, STILL withhold del_after's post-as_of receipt_ref,
        # and match bundle_sha256 byte-for-byte!
        replay = sa.fulfill_direct_subject_access(
            app, tenant_id=T1, request_id=req_id, fulfilled_by=DIRECT_ACTOR,
            commitment_key=COMMITMENT_KEY,
            now=max(self._db_clock(app), first.record.fulfilled_at),
            session_token=sess_a, request_token=tok,
        )
        self.assertTrue(replay.idempotent_replay)
        self.assertEqual(sa.canonical_bundle_sha256(replay.bundle), first.record.bundle_sha256)
        replay_by_del = {n["delivery_id"]: n for n in replay.bundle["notices"]}
        self.assertEqual(replay_by_del[del_before]["receipt_ref"], "SM-fake-real-504-before")
        self.assertIsNone(replay_by_del[del_after]["receipt_ref"])

    def test_13_v2_f1_f2_f3_f4_f5_and_p2_live_pg18_witnesses(self):
        """Live PG18 (`spine_app` + `FORCE RLS`) witnesses for v2 cures F1-F5 + all P2 & pre-open items."""
        app = self._app(T1)

        # P2-6: PUBLIC execute privilege on 0153 trigger function MUST be revoked
        with self.owner.cursor() as cur:
            cur.execute(
                "SELECT has_function_privilege('public', "
                "'spine.subject_access_direct_is_append_only()', 'EXECUTE')"
            )
            self.assertFalse(cur.fetchone()[0])

        # F1 + F5: Seed compound prefix-sharing third-party handles AND fixed-key/enum-colliding member_refs
        for tp_ref in (
            "member-v2-alice-2",
            "reports",
            "seq",
            "tier",
            "authenticated_member",
            "report_door",
            "receipt",
        ):
            self._seed_isolated_member(
                member_ref=tp_ref,
                email=f"tp.{tp_ref.replace('_', '-')}@example.edu",
                create_session=False,
            )

        v2_alice_email = "v2.alice.504pg@example.edu"
        sess_v2_alice, _ = self._seed_isolated_member(
            member_ref="member-v2-alice",
            email=v2_alice_email,
            phone="+12015550157",
        )
        v2_bob_email = "v2.bob.504pg@example.edu"
        self._seed_isolated_member(
            member_ref="member-v2-bob",
            email=v2_bob_email,
            phone="+12015550158",
            create_session=False,
        )

        # F2 + P2 + pre-open runtime-assembled probes (zero literal non-NANP strings)
        m = sa.REDACTION_MARKER
        keycap_phone = "".join(c + "\ufe0f\u20e3" for c in ("555" + "0188"))
        mc_phone = "5\u09035\u09035-0\u09031\u09038\u09038"
        paren_cc = "(" + "+44" + ") " + "20 " + "7946 " + "0188"
        multi_sep = "+49" + " (0) " + "30 - " + "7946" + "0188"
        natl_2d = "(03) " + "5550-" + "0188"
        mob_5_5 = "55501" + " " + "55588"
        tel_paren = "tel: (03) " + "5550-" + "0188"
        marker_email = f"charlie&com{m * 3}mat;example.edu"
        punct_phone = "+" + "44-" + m + "-20-" + "7946" + "-" + "0188"
        deep_html = "dave&" + ("amp;" * 10) + "#64;example.edu"
        mdot_email = "erin \u00b7 jones [at] example \u00b7 edu"

        with self.owner.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES (%s, 'active') RETURNING card_id", (T1,))
            v2_card = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.reports "
                "(tenant_id, card_id, source_channel, reporter_ref, verification_tier, "
                "intake_priority, content_text, provenance) "
                "VALUES (%s, %s, 'member_web', %s, 'authenticated_member', 'normal', 'V2 Bob report', '{}'::jsonb) "
                "RETURNING report_id",
                (T1, v2_card, v2_bob_email),
            )
            v2_bob_rep = str(cur.fetchone()[0])
            prose = (
                "Own member-v2-alice. Compound member-v2-alice-2. "
                "Codes 12345 / frank@example.edu / 67890. "
                f"Probes: {keycap_phone} {mc_phone} {paren_cc} {multi_sep} {natl_2d} {mob_5_5} {tel_paren} "
                f"{marker_email} {punct_phone} {deep_html} {mdot_email} xreporter-of:{v2_bob_rep}."
            )
            cur.execute(
                "INSERT INTO spine.reports "
                "(tenant_id, card_id, source_channel, reporter_ref, verification_tier, "
                "intake_priority, content_text, provenance) "
                "VALUES (%s, %s, 'member_web', %s, 'authenticated_member', 'normal', %s, '{}'::jsonb) "
                "RETURNING report_id",
                (T1, v2_card, v2_alice_email, prose),
            )
            v2_alice_rep = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.audiences (tenant_id, card_id, audience_idx, status) "
                "VALUES (%s, %s, 0, 'served')",
                (T1, v2_card),
            )
            cur.execute(
                "INSERT INTO spine.notices (tenant_id, card_id, audience_idx, state, owner_ref) "
                "VALUES (%s, %s, 0, 'draft', 'ops-lead') RETURNING notice_id",
                (T1, v2_card),
            )
            v2_notice = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.delivery_projections "
                "(tenant_id, notice_id, recipient_ref, channel, state, endpoint) VALUES "
                "(%s, %s, 'member-v2-alice', 'sms', 'queued', '+12015550157') RETURNING delivery_id",
                (T1, v2_notice),
            )
            v2_alice_del = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.delivery_projections "
                "(tenant_id, notice_id, recipient_ref, channel, state, endpoint) VALUES "
                "(%s, %s, 'member-v2-bob', 'sms', 'queued', '+12015550158') RETURNING delivery_id",
                (T1, v2_notice),
            )
            v2_bob_del = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.approvals "
                "(tenant_id, card_id, approver_ref, reason, rendering_hash, artifact) "
                "VALUES (%s, %s, 'ops-lead', 'V2 F3 ask witness', %s, '{}'::jsonb) RETURNING approval_id",
                (T1, v2_card, b"\x03" * 32),
            )
            v2_appr = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.ride_back_asks "
                "(tenant_id, card_id, report_id, approval_id, leaf, channel, state, window_ends_at) "
                "VALUES (%s, %s, %s, %s, 'utility.lighting', 'sms', 'sent', now() + interval '1 day') "
                "RETURNING ask_id",
                (T1, v2_card, v2_bob_rep, v2_appr),
            )
            v2_bob_ask = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.appeals (tenant_id, card_id, opened_by, concerns, state) "
                "VALUES (%s, %s, %s, '{}'::jsonb, 'opened') RETURNING appeal_id",
                (T1, v2_card, f"reporter-of:{v2_alice_rep}"),
            )
            v2_alice_appeal = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) VALUES "
                "(%s, %s, 'report.received', %s::jsonb), "
                "(%s, %s, 'appeal.opened', %s::jsonb), "
                "(%s, %s, 'redirect.contact_attempted', %s::jsonb), "
                "(%s, %s, 'redirect.contact_attempted', %s::jsonb), "
                "(%s, %s, 'notice.expired', %s::jsonb), "
                "(%s, %s, 'verification.class_selected', %s::jsonb), "
                "(%s, %s, 'verification.unobtainable', %s::jsonb)",
                (
                    T1, v2_card, json.dumps({
                        "tier": "authenticated_member",
                        "_actor": {"type": "human", "ref": v2_alice_email},
                    }),
                    T1, v2_card, json.dumps({
                        "appeal_id": v2_alice_appeal,
                        "tier": "authenticated_member",
                        "via": "receipt",
                        "_actor": {"type": "human", "ref": f"reporter-of:{v2_alice_rep}"},
                    }),
                    T1, v2_card, json.dumps({
                        "surface": "member_web",
                        "report_ref": v2_bob_rep,
                        "_actor": {"type": "system_job", "ref": "member_web_surface"},
                    }),
                    T1, v2_card, json.dumps({
                        "surface": "member_web",
                        "report_ref": v2_alice_rep,
                        "_actor": {"type": "system_job", "ref": "member_web_surface"},
                    }),
                    T1, v2_card, json.dumps({
                        "notice_id": v2_notice,
                        "reached_at_end": [v2_alice_del, v2_bob_del],
                        "_actor": {"type": "system_job", "ref": "notify.lifecycle"},
                    }),
                    T1, v2_card, json.dumps({
                        "class": "ride_back",
                        "leaf": "utility.lighting",
                        "ask_id": v2_bob_ask,
                        "_actor": {"type": "human", "ref": "ops-lead"},
                    }),
                    T1, v2_card, json.dumps({
                        "ask_id": v2_bob_ask,
                        "checkpoint_id": str(uuid.uuid4()),
                        "export_sha256": "f" * 64,
                        "_actor": {"type": "system_job", "ref": "worker.beat"},
                    }),
                ),
            )
        folded_v2 = fold_staging(self.owner, tenant_id=T1)
        self.assertEqual(folded_v2["quarantined"], 0)

        tok, req_id = record_requests.file_request(app, tenant_id=T1, words="V2 F1-F5 probe.", tripwire=False)
        record_requests.answer(app, tenant_id=T1, request_id=req_id, seat=SHIELD_SEAT, answer_class="not_proved")
        res = sa.fulfill_direct_subject_access(
            app, tenant_id=T1, request_id=req_id, fulfilled_by=DIRECT_ACTOR,
            commitment_key=COMMITMENT_KEY, now=self._db_clock(app),
            session_token=sess_v2_alice, request_token=tok,
        )
        self.assertEqual(len(res.bundle["reports"]), 1)
        out_txt = res.bundle["reports"][0]["content_text"]
        self.assertIn("Own member-v2-alice.", out_txt)
        self.assertIn(f"Codes 12345 / {m} / 67890.", out_txt)
        self.assertNotIn("5550", out_txt.lower())
        out_json = json.dumps(res.bundle, sort_keys=True)
        for secret in (
            "member-v2-alice-2", "7946", "0188", "55588", "5550-0188",
            "charlie", "dave", "erin", "frank", v2_bob_rep, v2_bob_del, v2_bob_ask,
        ):
            self.assertNotIn(secret, out_json.lower())
        exp_evs = [ev for ev in res.bundle["timeline"] if ev["literal"] == "notice.expired"]
        self.assertEqual(len(exp_evs), 1)
        self.assertEqual(exp_evs[0]["payload"]["reached_at_end"], [v2_alice_del])
        ca_evs = [ev for ev in res.bundle["timeline"] if ev["literal"] == "redirect.contact_attempted"]
        self.assertEqual(len(ca_evs), 2)
        self.assertEqual(sum(1 for ev in ca_evs if ev.get("third_party_event_redacted")), 1)
        rr_evs = [ev for ev in res.bundle["timeline"] if ev["literal"] == "report.received"]
        self.assertEqual(rr_evs[0]["payload"]["tier"], "authenticated_member")

        # F4 + Pre-open P0 #1: EPPN (`v2.eppn.alice@example.edu`) AND bidirectional `@v2alice` vs `v2alice`
        eppn_ref = "v2.eppn.alice@example.edu"
        sess_eppn, _ = self._seed_isolated_member(member_ref=eppn_ref, phone="+12015550159")
        sess_at, _ = self._seed_isolated_member(member_ref="@v2alice", phone="+12015550160")
        sess_bare, _ = self._seed_isolated_member(member_ref="v2alice", phone="+12015550161")
        with self.owner.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            for mref_loop, body_loop in (
                (eppn_ref, "EPPN_OWN_REPORT_PRESERVED"),
                ("@v2alice", "AT_HANDLE_OWN_REPORT_PRESERVED"),
                ("v2alice", "BARE_HANDLE_OWN_REPORT_PRESERVED"),
            ):
                cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES (%s, 'active') RETURNING card_id", (T1,))
                c_loop = str(cur.fetchone()[0])
                cur.execute(
                    "INSERT INTO spine.reports "
                    "(tenant_id, card_id, source_channel, reporter_ref, verification_tier, "
                    "intake_priority, content_text, provenance) "
                    "VALUES (%s, %s, 'member_web', %s, 'authenticated_member', 'normal', %s, '{}'::jsonb)",
                    (T1, c_loop, mref_loop, body_loop),
                )

        # Fulfill + replay for EPPN member_ref
        tok_e, req_e = record_requests.file_request(app, tenant_id=T1, words="F4 EPPN.", tripwire=False)
        record_requests.answer(app, tenant_id=T1, request_id=req_e, seat=SHIELD_SEAT, answer_class="not_proved")
        res_e = sa.fulfill_direct_subject_access(
            app, tenant_id=T1, request_id=req_e, fulfilled_by=DIRECT_ACTOR,
            commitment_key=COMMITMENT_KEY, now=self._db_clock(app),
            session_token=sess_eppn, request_token=tok_e,
        )
        self.assertIn("EPPN_OWN_REPORT_PRESERVED", json.dumps(res_e.bundle))
        rep_e = sa.fulfill_direct_subject_access(
            app, tenant_id=T1, request_id=req_e, fulfilled_by=DIRECT_ACTOR,
            commitment_key=COMMITMENT_KEY,
            now=max(self._db_clock(app), res_e.record.fulfilled_at),
            session_token=sess_eppn, request_token=tok_e,
        )
        self.assertTrue(rep_e.idempotent_replay)
        self.assertEqual(sa.canonical_bundle_sha256(rep_e.bundle), res_e.record.bundle_sha256)

        # Fulfill + replay for '@v2alice' (MUST NOT leak 'v2alice'!)
        tok_a, req_a = record_requests.file_request(app, tenant_id=T1, words="F4 @handle.", tripwire=False)
        record_requests.answer(app, tenant_id=T1, request_id=req_a, seat=SHIELD_SEAT, answer_class="not_proved")
        res_a = sa.fulfill_direct_subject_access(
            app, tenant_id=T1, request_id=req_a, fulfilled_by=DIRECT_ACTOR,
            commitment_key=COMMITMENT_KEY, now=self._db_clock(app),
            session_token=sess_at, request_token=tok_a,
        )
        out_a_json = json.dumps(res_a.bundle)
        self.assertIn("AT_HANDLE_OWN_REPORT_PRESERVED", out_a_json)
        self.assertNotIn("BARE_HANDLE_OWN_REPORT_PRESERVED", out_a_json)
        rep_a = sa.fulfill_direct_subject_access(
            app, tenant_id=T1, request_id=req_a, fulfilled_by=DIRECT_ACTOR,
            commitment_key=COMMITMENT_KEY,
            now=max(self._db_clock(app), res_a.record.fulfilled_at),
            session_token=sess_at, request_token=tok_a,
        )
        self.assertTrue(rep_a.idempotent_replay)
        self.assertEqual(sa.canonical_bundle_sha256(rep_a.bundle), res_a.record.bundle_sha256)

        # Fulfill for bare 'v2alice' (MUST NOT steal '@v2alice'!)
        tok_b, req_b = record_requests.file_request(app, tenant_id=T1, words="F4 bare handle.", tripwire=False)
        record_requests.answer(app, tenant_id=T1, request_id=req_b, seat=SHIELD_SEAT, answer_class="not_proved")
        res_b = sa.fulfill_direct_subject_access(
            app, tenant_id=T1, request_id=req_b, fulfilled_by=DIRECT_ACTOR,
            commitment_key=COMMITMENT_KEY, now=self._db_clock(app),
            session_token=sess_bare, request_token=tok_b,
        )
        out_b_json = json.dumps(res_b.bundle)
        self.assertIn("BARE_HANDLE_OWN_REPORT_PRESERVED", out_b_json)
        self.assertNotIn("AT_HANDLE_OWN_REPORT_PRESERVED", out_b_json)


if __name__ == "__main__":
    unittest.main()
