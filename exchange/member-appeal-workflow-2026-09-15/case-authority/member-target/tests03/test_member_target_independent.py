"""Independent PostgreSQL ownership contracts; prepared, not run on import.

The real resolver, member admission, tenant ownership and selected SQL guards
are required. Fixtures use real receipt/overflow/report transfers. Event rows
are explicitly LOCAL METADATA FIXTURES, not canonical or TSA-qualified proof.
No HTTP producer, provider, protected store, role grant or full appeal is tested.
"""
from __future__ import annotations

from dataclasses import FrozenInstanceError, asdict, dataclass, field, fields
from datetime import timedelta
import hashlib
import json
import secrets
import threading
import time
import unittest
from urllib.parse import parse_qsl, urlparse
from uuid import UUID, uuid4

import psycopg
from psycopg.pq import TransactionStatus
from fastapi import HTTPException

import member_opening_target as targets
from packages.spine.api import member_session
from packages.spine.tenancy import assert_tenant_transaction, tenant_transaction


_CONFIG = None
_DEFAULT = object()
AUTH_REFUSAL = "A current member session is required."
TARGET_REFUSAL = "This opening target is unavailable."
RAW_SENTINEL = "Fictional fixture narrative must not leave this resolver."


def configure(*, admin_dsn, app_dsn):
    global _CONFIG
    for dsn, user in ((admin_dsn, "postgres"), (app_dsn, "member_target_candidate")):
        value = urlparse(dsn)
        if (value.scheme not in {"postgres", "postgresql"}
                or value.hostname != "127.0.0.1" or value.port != 9839
                or value.username != user or value.path != "/postgres"
                or value.fragment
                or any(k != "connect_timeout" or v != "3"
                       for k, v in parse_qsl(value.query, keep_blank_values=True))):
            raise ValueError("Use only root's worker 4338/9839 and named local roles.")
        if user == "member_target_candidate" and value.password != "fictional-member-target":
            raise ValueError("Use the explicitly fictional candidate password.")
    _CONFIG = admin_dsn, app_dsn


@dataclass(frozen=True)
class MemberFixture:
    tenant: str
    member: UUID
    session: UUID
    token: str = field(repr=False)


@dataclass(frozen=True)
class ReportFixture:
    report: UUID
    receipt: UUID | None
    origin: UUID
    submitting_session: UUID
    accepted_at: object


@dataclass(frozen=True)
class NoticeFixture:
    notice: UUID
    card: UUID
    delivery: UUID | None


class RollbackFixture(Exception):
    pass


class DatabaseJob:
    """The thread owns creation, use, transaction context and connection close."""
    def __init__(self, connect, dsn, operation):
        self.ready, self.done = threading.Event(), threading.Event()
        self.connection = self.pid = self.result = self.error = None

        def run():
            try:
                self.connection = connect(dsn)
                self.pid = self.connection.info.backend_pid
                self.ready.set()
                self.result = operation(self.connection)
            except BaseException as exc:
                self.error = exc
            finally:
                self.ready.set()
                if self.connection is not None:
                    self.connection.close()
                self.done.set()

        self.thread = threading.Thread(target=run, name="fictional-member-target", daemon=False)
        self.thread.start()


class MemberTargetContract(unittest.TestCase):
    def setUp(self):
        if _CONFIG is None:
            raise RuntimeError("Use the separately reviewed finite PostgreSQL harness.")
        self.admin_dsn, self.app_dsn = _CONFIG
        self.jobs = []
        for name, dsn in (("admin", self.admin_dsn), ("observer", self.admin_dsn),
                          ("app", self.app_dsn)):
            conn = self.connect(dsn)
            setattr(self, name, conn)
            self.addCleanup(conn.close)
        self.addCleanup(self.cleanup_jobs)
        self.assertEqual(self.app.execute(
            "SELECT current_user,rolsuper,rolbypassrls FROM pg_roles WHERE rolname=current_user"
        ).fetchone(), ("member_target_candidate", False, False))
        self.identity = self.new_member()
        self.report = self.new_report()

    @staticmethod
    def connect(dsn):
        conn = psycopg.connect(dsn, autocommit=True, connect_timeout=3)
        try:
            conn.execute("SET statement_timeout='16s'")
            conn.execute("SET lock_timeout='13s'")
            return conn
        except BaseException:
            conn.close()
            raise

    def cleanup_jobs(self):
        alive = []
        for job in self.jobs:
            job.thread.join(timeout=2)
            if job.thread.is_alive() and job.connection is not None:
                try:
                    job.connection.cancel()
                except psycopg.Error:
                    pass
                job.thread.join(timeout=3)
            if job.thread.is_alive():
                alive.append(job.pid)
        self.assertEqual(alive, [], "Owned database threads did not finish after cancellation.")

    def start(self, operation, *, app=False):
        job = DatabaseJob(self.connect, self.app_dsn if app else self.admin_dsn, operation)
        self.jobs.append(job)
        self.assertTrue(job.ready.wait(timeout=3))
        self.assertIsNotNone(job.pid, "Connection failed before obtaining its owned backend.")
        return job

    def finish(self, job, *, exception=None):
        self.assertTrue(job.done.wait(timeout=4), "Operation did not finish after blocker release.")
        job.thread.join(timeout=1)
        if exception is not None:
            self.assertIsInstance(job.error, exception)
            if exception is HTTPException:
                self.assertEqual((job.error.status_code, job.error.detail), (401, AUTH_REFUSAL))
            elif exception is targets.TargetUnavailable:
                self.assertEqual(str(job.error), TARGET_REFUSAL)
        elif job.error is not None:
            raise job.error
        return job.result

    def wait_blocked(self, job, blocker):
        deadline, throttle = time.monotonic() + 3, threading.Event()
        while time.monotonic() < deadline:
            if self.observer.execute("SELECT %s=ANY(pg_blocking_pids(%s))",
                                     (blocker.info.backend_pid, job.pid)).fetchone()[0]:
                return
            self.assertFalse(job.done.is_set(), "Required PostgreSQL lock wait was not observed.")
            throttle.wait(.02)
        self.fail("PostgreSQL did not identify the required blocker.")

    def new_tenant(self, *, synthetic=True):
        tenant = str(uuid4())
        with tenant_transaction(self.admin, tenant_id=tenant):
            self.admin.execute(
                "INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic) VALUES(%s,%s,%s,%s)",
                (tenant, "fixture-target-" + UUID(tenant).hex, "Fictional target campus", synthetic))
        return tenant

    def new_member(self, *, tenant=None, namespace="synthetic-local", active=True):
        tenant = tenant or self.new_tenant()
        member = uuid4()
        with tenant_transaction(self.admin, tenant_id=tenant):
            self.admin.execute(
                "INSERT INTO spine.members(tenant_id,member_id,identity_namespace,subject,handle,"
                "display_name,active) VALUES(%s,%s,%s,%s,%s,'Fictional Member',%s)",
                (tenant, member, namespace, "fixture:" + member.hex, "fixture-" + member.hex, active))
        return self.new_session(tenant=tenant, member=member)

    def new_session(self, identity=None, *, tenant=None, member=None, lifetime=3600):
        if identity is not None:
            tenant, member = identity.tenant, identity.member
        token = secrets.token_urlsafe(32)
        with tenant_transaction(self.admin, tenant_id=tenant):
            session = self.admin.execute(
                "INSERT INTO spine.member_sessions(tenant_id,member_id,token_digest,expires_at) "
                "VALUES(%s,%s,%s,clock_timestamp()+(%s*interval '1 second')) RETURNING session_id",
                (tenant, member, member_session._digest(token), lifetime)).fetchone()[0]
        return MemberFixture(tenant, member, session, token)

    def card(self, conn, tenant):
        return conn.execute("INSERT INTO spine.cards(tenant_id) VALUES(%s) RETURNING card_id",
                            (tenant,)).fetchone()[0]

    def new_report(self, identity=None, *, receipt=True, source="member_web",
                   tier="authenticated_member", provenance=None, reporter=_DEFAULT,
                   accepted_offset=0):
        identity = identity or self.identity
        with tenant_transaction(self.admin, tenant_id=identity.tenant):
            card = self.card(self.admin, identity.tenant)
            now = self.admin.execute("SELECT clock_timestamp()").fetchone()[0]
            prov = {"source": "member_web", "chain": "direct", "time": now.isoformat(),
                    "report_session_scope": f"{identity.tenant}/{identity.session}"}
            if provenance is not None:
                prov = provenance
            reporter = str(identity.member) if reporter is _DEFAULT else reporter
            payload = {"source_channel": source, "reporter_ref": reporter, "verification_tier": tier,
                       "content_text": RAW_SENTINEL, "occurred_at": None, "provenance": prov}
            rid = overflow = None
            accepted = now + timedelta(seconds=accepted_offset)
            if receipt:
                rid = self.admin.execute(
                    "INSERT INTO spine.intake_receipts(tenant_id,source_channel,input_format,"
                    "normalizer_version,decision_generation,accepted_at,affirmative_request,"
                    "lexical_hit,lexicon_version,attention_priority) "
                    "VALUES(%s,%s,'r3-intake-input/v1','fictional-resolver-fixture/v1',"
                    "'r3-receipt-entry/v1',%s,false,false,'fictional-resolver-fixture/v1','normal') "
                    "RETURNING receipt_id",
                    (identity.tenant, source, accepted)).fetchone()[0]
                overflow = self.admin.execute(
                    "INSERT INTO spine.intake_overflow(tenant_id,payload,priority,intake_receipt_id,"
                    "admission_pending) VALUES(%s,%s,'normal',%s,true) RETURNING overflow_id",
                    (identity.tenant, json.dumps(payload), rid)).fetchone()[0]
            report = self.admin.execute(
                "INSERT INTO spine.reports(tenant_id,card_id,source_channel,reporter_ref,"
                "verification_tier,content_text,provenance,intake_receipt_id,source_overflow_id,intake_priority) "
                "VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s,'normal') RETURNING report_id",
                (identity.tenant, card, source, reporter, tier, RAW_SENTINEL,
                 json.dumps(prov), rid, overflow)).fetchone()[0]
            if receipt:
                self.admin.execute("DELETE FROM spine.intake_overflow WHERE tenant_id=%s AND overflow_id=%s",
                                   (identity.tenant, overflow))
        return ReportFixture(report, rid, card, identity.session, accepted)

    def new_notice(self, identity=None, *, state="rejected", recipient=_DEFAULT, future=False):
        identity = identity or self.identity
        recipient = str(identity.member) if recipient is _DEFAULT else recipient
        with tenant_transaction(self.admin, tenant_id=identity.tenant):
            card = self.card(self.admin, identity.tenant)
            self.admin.execute("INSERT INTO spine.audiences(tenant_id,card_id,audience_idx) VALUES(%s,%s,0)",
                               (identity.tenant, card))
            notice = self.admin.execute(
                "INSERT INTO spine.notices(tenant_id,card_id,audience_idx,state,owner_ref,created_at) "
                "VALUES(%s,%s,0,%s,'fictional-owner',clock_timestamp()+(%s*interval '1 day')) "
                "RETURNING notice_id",
                (identity.tenant, card, state, 1 if future else 0)).fetchone()[0]
            delivery = None
            if recipient is not None:
                delivery = self.admin.execute(
                    "INSERT INTO spine.delivery_projections(tenant_id,notice_id,recipient_ref,channel,state) "
                    "VALUES(%s,%s,%s,'sms','endpoint_suppressed') RETURNING delivery_id",
                    (identity.tenant, notice, recipient)).fetchone()[0]
        return NoticeFixture(notice, card, delivery)

    def metadata_event(self, *, card=None, literal="report.dispositioned", actor_type="human",
                       disposition="not_campus", identity=None):
        identity = identity or self.identity
        card = card or self.report.origin
        event = uuid4()
        payload = {"disposition": disposition, "reason": RAW_SENTINEL}
        # Deliberately not canonical proof bytes: the resolver returns a local
        # immutable reference and explicitly performs no chain/TSA verification.
        canonical = ("LOCAL METADATA FIXTURE " + str(event)).encode()
        digest = hashlib.sha256(canonical).digest()
        with tenant_transaction(self.admin, tenant_id=identity.tenant):
            seq = self.admin.execute("SELECT coalesce(max(seq),0)+1 FROM spine.events WHERE tenant_id=%s",
                                     (identity.tenant,)).fetchone()[0]
            recorded = self.admin.execute(
                "INSERT INTO spine.events(event_id,tenant_id,seq,card_id,literal,actor_type,actor_ref,"
                "payload,canonical_bytes,row_hash) VALUES(%s,%s,%s,%s,%s,%s,'fictional-fixture',%s,%s,%s) "
                "RETURNING recorded_at",
                (event, identity.tenant, seq, card, literal, actor_type,
                 json.dumps(payload), canonical, digest)).fetchone()[0]
        return event, seq, digest, recorded

    def resolve(self, conn, target=None, identity=None, *, token=_DEFAULT, tenant=None):
        identity = identity or self.identity
        return targets.resolve_member_opening_target(
            conn, tenant_id=tenant or identity.tenant,
            token=identity.token if token is _DEFAULT else token,
            target=targets.ReportTarget(self.report.report) if target is None else target)

    def owned_resolve(self, conn, target=None, identity=None, *, token=_DEFAULT):
        identity = identity or self.identity
        with tenant_transaction(conn, tenant_id=identity.tenant):
            return self.resolve(conn, target, identity, token=token)

    def unavailable(self, call):
        with self.assertRaises(targets.TargetUnavailable) as caught:
            call()
        self.assertEqual(str(caught.exception), TARGET_REFUSAL)

    def unauthenticated(self, call):
        with self.assertRaises(HTTPException) as caught:
            call()
        self.assertEqual((caught.exception.status_code, caught.exception.detail), (401, AUTH_REFUSAL))

    def identity_matches(self, result, identity=None):
        identity = identity or self.identity
        self.assertIsInstance(result, targets.ResolvedOpeningTarget)
        self.assertEqual((result.tenant_id, result.member_id, result.session_id),
                         (UUID(identity.tenant), identity.member, identity.session))

    def revoke(self, conn, identity=None):
        identity = identity or self.identity
        with tenant_transaction(conn, tenant_id=identity.tenant):
            return conn.execute("UPDATE spine.member_sessions SET revoked_at=clock_timestamp() "
                                "WHERE tenant_id=%s AND session_id=%s AND revoked_at IS NULL",
                                (identity.tenant, identity.session)).rowcount

    def change_report_content(self, conn):
        with tenant_transaction(conn, tenant_id=self.identity.tenant):
            return conn.execute("UPDATE spine.reports SET content_text=%s WHERE tenant_id=%s AND report_id=%s",
                                ("Different fictional fixture text", self.identity.tenant,
                                 self.report.report)).rowcount

    def lock_receipt(self, conn):
        conn.execute("SELECT receipt_id FROM spine.intake_receipts WHERE tenant_id=%s AND receipt_id=%s FOR UPDATE",
                     (self.identity.tenant, self.report.receipt)).fetchone()

    def test_unanchored_requires_current_member_but_no_object_or_prior_delivery(self):
        member = self.new_member(tenant=self.identity.tenant)
        result = self.owned_resolve(self.app, targets.UnanchoredTarget(), member)
        self.identity_matches(result, member)
        self.assertEqual((result.kind, result.report, result.disposition, result.notice,
                          result.existing_anchor_card_id), ("unanchored", None, None, None, None))
        for token in (None, "", "forged", "A" * 43):
            with self.subTest(token_shape=type(token).__name__):
                self.unauthenticated(lambda: self.owned_resolve(
                    self.app, targets.UnanchoredTarget(), member, token=token))
        self.revoke(self.admin, member)
        self.unauthenticated(lambda: self.owned_resolve(self.app, targets.UnanchoredTarget(), member))

    def test_closed_immutable_relationship_projection_reads_no_raw_text_or_grants(self):
        result = self.owned_resolve(self.app)
        self.identity_matches(result)
        self.assertEqual(result.kind, "report")
        self.assertEqual(asdict(result.report), {
            "report_id": self.report.report, "receipt_id": self.report.receipt,
            "original_card_id": self.report.origin, "submitting_session_id": self.identity.session,
            "accepted_at": self.report.accepted_at})
        self.assertEqual({f.name for f in fields(result)}, {
            "tenant_id", "member_id", "session_id", "kind", "report", "disposition",
            "notice", "existing_anchor_card_id"})
        self.assertIsNone(result.existing_anchor_card_id)
        self.assertNotIn(RAW_SENTINEL, repr(result))
        with self.assertRaises(FrozenInstanceError):
            result.member_id = uuid4()
        with self.assertRaises(FrozenInstanceError):
            result.report.receipt_id = uuid4()
        self.assertEqual(self.app.execute(
            "SELECT has_column_privilege(current_user,'spine.reports','content_text','SELECT'),"
            "has_column_privilege(current_user,'spine.events','actor_ref','SELECT'),"
            "has_column_privilege(current_user,'spine.approvals','artifact','SELECT')"
        ).fetchone(), (False, False, False))

    def test_logged_out_submitting_session_preserves_ownership_for_current_session(self):
        old = self.identity
        current = self.new_session(old)
        self.assertEqual(self.revoke(self.admin, old), 1)
        result = self.owned_resolve(self.app, identity=current)
        self.identity_matches(result, current)
        self.assertEqual(result.report.submitting_session_id, old.session)
        self.unauthenticated(lambda: self.owned_resolve(self.app, identity=old))

    def test_foreign_absent_and_unproven_reports_share_one_target_refusal(self):
        other = self.new_member(tenant=self.identity.tenant)
        foreign = self.new_member()
        scope = f"{self.identity.tenant}/{self.identity.session}"
        bad = [
            uuid4(), self.new_report(other).report, self.new_report(foreign).report,
            self.new_report(receipt=False).report,
            self.new_report(source="operator_console").report,
            self.new_report(tier="unverified").report,
            self.new_report(provenance={"source": "member_web", "chain": "relay",
                                        "report_session_scope": scope}).report,
            self.new_report(provenance={"source": "member_web", "chain": "direct"}).report,
            self.new_report(provenance={"source": "member_web", "chain": "direct",
                                        "report_session_scope": f"{other.tenant}/{other.session}"}).report,
            self.new_report(accepted_offset=86400).report,
        ]
        for report_id in bad:
            with self.subTest(report_id=report_id):
                self.unavailable(lambda: self.owned_resolve(self.app, targets.ReportTarget(report_id)))
        self.identity_matches(self.owned_resolve(self.app))

    def test_original_card_is_not_replaced_by_current_merged_membership(self):
        with tenant_transaction(self.admin, tenant_id=self.identity.tenant):
            moved = self.card(self.admin, self.identity.tenant)
            self.admin.execute("UPDATE spine.reports SET card_id=%s WHERE tenant_id=%s AND report_id=%s",
                               (moved, self.identity.tenant, self.report.report))
        result = self.owned_resolve(self.app)
        self.assertEqual(result.report.original_card_id, self.report.origin)
        self.assertIsNone(result.existing_anchor_card_id)
        origin = self.owned_resolve(self.app, targets.OriginCardTarget(self.report.report, self.report.origin))
        self.assertEqual((origin.kind, origin.existing_anchor_card_id), ("origin_card", self.report.origin))
        self.unavailable(lambda: self.owned_resolve(self.app, targets.OriginCardTarget(self.report.report, moved)))

    def test_exact_older_disposition_event_survives_newer_event_without_substitution(self):
        first = self.metadata_event()
        later = self.metadata_event()
        result = self.owned_resolve(self.app, targets.DispositionTarget(self.report.report, first[0]))
        self.assertEqual((result.kind, result.disposition.event_id, result.disposition.sequence,
                          result.disposition.event_row_hash, result.disposition.recorded_at,
                          result.disposition.code),
                         ("disposition", *first, "not_campus"))
        self.assertNotEqual(result.disposition.event_id, later[0])
        self.assertIsNone(result.existing_anchor_card_id)
        wrong = [uuid4(), self.metadata_event(literal="report.received")[0],
                 self.metadata_event(actor_type="system_job")[0],
                 self.metadata_event(disposition="unrecognized_fixture_code")[0]]
        another = self.new_report()
        wrong.append(self.metadata_event(card=another.origin)[0])
        for event_id in wrong:
            with self.subTest(event_id=event_id):
                self.unavailable(lambda: self.owned_resolve(
                    self.app, targets.DispositionTarget(self.report.report, event_id)))

    def test_synthetic_own_notice_is_appealable_even_without_guidance_artifact(self):
        notice = self.new_notice()
        result = self.owned_resolve(self.app, targets.NoticeTarget(notice.notice))
        self.assertEqual((result.kind, result.notice.notice_id, result.notice.notice_card_id,
                          result.notice.delivery_id, result.notice.qualification),
                         ("notice", notice.notice, notice.card, notice.delivery,
                          "synthetic-local-member-record/v1"))
        self.assertIsNone(result.report)
        self.assertIsNone(result.existing_anchor_card_id)
        self.assertNotIn(RAW_SENTINEL, repr(result))
        with self.assertRaises(FrozenInstanceError):
            result.notice.delivery_id = uuid4()

    def test_notice_visibility_requires_own_association_current_scope_and_eligible_state(self):
        other = self.new_member(tenant=self.identity.tenant)
        bad = [uuid4(), self.new_notice(recipient=None).notice,
               self.new_notice(recipient=str(other.member)).notice,
               self.new_notice(state="draft").notice,
               self.new_notice(state="pending_approval").notice,
               self.new_notice(future=True).notice]
        for notice_id in bad:
            with self.subTest(notice_id=notice_id):
                self.unavailable(lambda: self.owned_resolve(self.app, targets.NoticeTarget(notice_id)))
        for identity in (self.new_member(tenant=self.new_tenant(synthetic=False)),
                         self.new_member(namespace="fictional-other-namespace")):
            notice = self.new_notice(identity)
            self.unavailable(lambda: self.owned_resolve(self.app, targets.NoticeTarget(notice.notice), identity))
            self.identity_matches(self.owned_resolve(self.app, targets.UnanchoredTarget(), identity), identity)

    def test_typed_targets_normalize_uuids_and_do_not_accept_body_actor_fields(self):
        value = targets.ReportTarget("{" + str(self.report.report).upper() + "}")
        self.assertEqual(value.report_id, self.report.report)
        for raw in (None, 1, True, "not-a-uuid"):
            with self.subTest(raw_type=type(raw).__name__):
                with self.assertRaises(ValueError):
                    targets.ReportTarget(raw)
        with self.assertRaises(TypeError):
            targets.ReportTarget(self.report.report, member_id=self.identity.member)
        with self.assertRaises(FrozenInstanceError):
            value.report_id = uuid4()
        with tenant_transaction(self.app, tenant_id=self.identity.tenant):
            with self.assertRaises(ValueError):
                self.resolve(self.app, {"report_id": str(self.report.report)})

    def test_owner_required_and_no_implicit_commit_of_callers_transaction(self):
        with self.assertRaises(ValueError):
            self.resolve(self.app)
        with self.app.transaction():
            self.app.execute("SELECT set_config('app.tenant_id',%s,true)", (self.identity.tenant,))
            with self.assertRaises(ValueError):
                self.resolve(self.app)
        lock_key = uuid4().int % (2**62)
        with self.assertRaises(RollbackFixture):
            with tenant_transaction(self.app, tenant_id=self.identity.tenant):
                self.app.execute("SELECT pg_advisory_xact_lock(%s)", (lock_key,))
                self.identity_matches(self.resolve(self.app))
                self.assertEqual(self.app.info.transaction_status, TransactionStatus.INTRANS)
                self.assertFalse(self.observer.execute("SELECT pg_try_advisory_xact_lock(%s)",
                                                       (lock_key,)).fetchone()[0])
                with self.app.cursor() as cur:
                    assert_tenant_transaction(cur, self.identity.tenant)
                raise RollbackFixture()
        self.assertEqual(self.app.info.transaction_status, TransactionStatus.IDLE)
        self.assertTrue(self.observer.execute("SELECT pg_try_advisory_xact_lock(%s)", (lock_key,)).fetchone()[0])

    def test_receipt_cleanup_before_wait_is_observed_and_not_accepted_from_old_snapshot(self):
        with tenant_transaction(self.admin, tenant_id=self.identity.tenant):
            self.admin.execute("UPDATE spine.reports SET content_text=%s WHERE tenant_id=%s AND report_id=%s",
                               ("Prior fictional cleanup", self.identity.tenant, self.report.report))
            job = self.start(lambda conn: self.owned_resolve(conn), app=True)
            self.wait_blocked(job, self.admin)
        self.finish(job, exception=targets.TargetUnavailable)
        self.identity_matches(self.owned_resolve(self.app, targets.UnanchoredTarget()))

    def test_receipt_fence_survives_savepoint_release_without_report_lock_inversion(self):
        with tenant_transaction(self.app, tenant_id=self.identity.tenant):
            with self.app.transaction():
                self.identity_matches(self.resolve(self.app))
            job = self.start(self.change_report_content)
            self.wait_blocked(job, self.app)
            # Writer holds its report row while waiting in the receipt trigger.
            # A second admission must not acquire that report row in reverse order.
            self.identity_matches(self.resolve(self.app))
        self.assertEqual(self.finish(job), 1)
        self.unavailable(lambda: self.owned_resolve(self.app))

    def test_missing_original_card_does_not_destroy_report_or_unanchored_standing(self):
        with tenant_transaction(self.admin, tenant_id=self.identity.tenant):
            moved = self.card(self.admin, self.identity.tenant)
            self.admin.execute("UPDATE spine.reports SET card_id=%s WHERE tenant_id=%s AND report_id=%s",
                               (moved, self.identity.tenant, self.report.report))
        def remove(conn):
            with tenant_transaction(conn, tenant_id=self.identity.tenant):
                return conn.execute("DELETE FROM spine.cards WHERE tenant_id=%s AND card_id=%s",
                                    (self.identity.tenant, self.report.origin)).rowcount
        with tenant_transaction(self.app, tenant_id=self.identity.tenant):
            self.assertEqual(self.resolve(self.app, targets.OriginCardTarget(
                self.report.report, self.report.origin)).existing_anchor_card_id, self.report.origin)
            job = self.start(remove)
            self.wait_blocked(job, self.app)
        self.assertEqual(self.finish(job), 1)
        self.unavailable(lambda: self.owned_resolve(
            self.app, targets.OriginCardTarget(self.report.report, self.report.origin)))
        result = self.owned_resolve(self.app)
        self.assertEqual(result.report.original_card_id, self.report.origin)
        self.assertIsNone(result.existing_anchor_card_id)
        self.assertEqual(self.owned_resolve(self.app, targets.UnanchoredTarget()).kind, "unanchored")

    def test_notice_qualification_change_before_wait_refuses_after_tenant_lock(self):
        notice = self.new_notice()
        with tenant_transaction(self.admin, tenant_id=self.identity.tenant):
            self.admin.execute("UPDATE spine.tenants SET synthetic=false WHERE tenant_id=%s",
                               (self.identity.tenant,))
            job = self.start(lambda conn: self.owned_resolve(conn, targets.NoticeTarget(notice.notice)), app=True)
            self.wait_blocked(job, self.admin)
        self.finish(job, exception=targets.TargetUnavailable)
        self.assertEqual(self.owned_resolve(self.app, targets.UnanchoredTarget()).kind, "unanchored")

    def test_current_session_revocation_before_identity_wait_refuses(self):
        with tenant_transaction(self.admin, tenant_id=self.identity.tenant):
            self.admin.execute("UPDATE spine.member_sessions SET revoked_at=clock_timestamp() "
                               "WHERE tenant_id=%s AND session_id=%s",
                               (self.identity.tenant, self.identity.session))
            job = self.start(lambda conn: self.owned_resolve(conn), app=True)
            self.wait_blocked(job, self.admin)
        self.finish(job, exception=HTTPException)

    def test_later_revocation_waits_for_complete_local_target_admission(self):
        with tenant_transaction(self.app, tenant_id=self.identity.tenant):
            self.identity_matches(self.resolve(self.app))
            job = self.start(self.revoke)
            self.wait_blocked(job, self.app)
            self.identity_matches(self.resolve(self.app))
        self.assertEqual(self.finish(job), 1)
        self.unauthenticated(lambda: self.owned_resolve(self.app))

    def test_expiry_during_receipt_wait_is_rechecked_after_all_target_waits(self):
        short = self.new_session(self.identity, lifetime=5)
        with tenant_transaction(self.admin, tenant_id=self.identity.tenant):
            self.lock_receipt(self.admin)
            job = self.start(lambda conn: self.owned_resolve(conn, identity=short), app=True)
            self.wait_blocked(job, self.admin)
            def still_live():
                return self.observer.execute("SELECT expires_at>clock_timestamp() FROM spine.member_sessions "
                                             "WHERE tenant_id=%s AND session_id=%s",
                                             (short.tenant, short.session)).fetchone()[0]
            self.assertTrue(still_live(), "Session expired before the required target-lock wait.")
            deadline, throttle = time.monotonic() + 7, threading.Event()
            while still_live():
                self.assertLess(time.monotonic(), deadline, "Database clock did not reach expiry.")
                throttle.wait(.02)
            self.wait_blocked(job, self.admin)
        self.finish(job, exception=HTTPException)

    def test_containing_savepoint_rollback_requires_new_identity_admission(self):
        with tenant_transaction(self.app, tenant_id=self.identity.tenant):
            with self.assertRaises(RollbackFixture):
                with self.app.transaction():
                    retained = self.resolve(self.app)
                    self.identity_matches(retained)
                    raise RollbackFixture()
            with self.app.cursor() as cur:
                assert_tenant_transaction(cur, self.identity.tenant)
            self.assertEqual(self.finish(self.start(self.revoke)), 1)
            self.unauthenticated(lambda: self.resolve(self.app))
            # The old Python value is not a capability: fresh admission refused.
            self.assertEqual(retained.member_id, self.identity.member)

    def test_lock_timeout_remains_backend_failure_and_other_member_can_progress(self):
        other = self.new_member(tenant=self.identity.tenant)
        other_report = self.new_report(other)
        with tenant_transaction(self.admin, tenant_id=self.identity.tenant):
            self.lock_receipt(self.admin)
            with tenant_transaction(self.app, tenant_id=self.identity.tenant):
                with self.assertRaises(psycopg.Error) as caught:
                    with self.app.transaction():
                        self.app.execute("SET LOCAL lock_timeout='100ms'")
                        self.resolve(self.app)
                self.assertEqual(caught.exception.sqlstate, "55P03")
                self.assertEqual(self.app.info.transaction_status, TransactionStatus.INTRANS)
            job = self.start(lambda conn: self.owned_resolve(
                conn, targets.ReportTarget(other_report.report), other), app=True)
            self.identity_matches(self.finish(job), other)
        self.identity_matches(self.owned_resolve(self.app))


    def test_notice_becoming_ineligible_during_notice_wait_is_refused(self):
        notice = self.new_notice()
        with tenant_transaction(self.admin, tenant_id=self.identity.tenant):
            self.assertEqual(self.admin.execute(
                "UPDATE spine.notices SET state='draft' WHERE tenant_id=%s AND notice_id=%s",
                (self.identity.tenant, notice.notice)).rowcount, 1)
            job = self.start(lambda conn: self.owned_resolve(
                conn, targets.NoticeTarget(notice.notice)), app=True)
            # The first snapshot still sees rejected; the notice SHARE lock
            # must wait for this actual, uncommitted eligibility change.
            self.wait_blocked(job, self.admin)
        self.finish(job, exception=targets.TargetUnavailable)
        self.unavailable(lambda: self.owned_resolve(self.app, targets.NoticeTarget(notice.notice)))
        self.identity_matches(self.owned_resolve(self.app, targets.UnanchoredTarget()))

    def test_delivery_wait_keeps_exact_association_when_an_earlier_channel_appears(self):
        notice = self.new_notice()
        other = self.new_member(tenant=self.identity.tenant)
        earlier_delivery = UUID(int=notice.delivery.int - 1)
        with tenant_transaction(self.admin, tenant_id=self.identity.tenant):
            # The selected schema forbids recipient changes. Preserve and
            # assert that actual guard; do not disable it to create a race.
            with self.assertRaises(psycopg.Error) as caught:
                with self.admin.transaction():
                    self.admin.execute(
                        "UPDATE spine.delivery_projections SET recipient_ref=%s "
                        "WHERE tenant_id=%s AND delivery_id=%s",
                        (str(other.member), self.identity.tenant, notice.delivery))
            self.assertEqual(caught.exception.sqlstate, "P0001")
            self.assertIn("all history, not fields", str(caught.exception))
            self.assertEqual(self.admin.execute(
                "SELECT recipient_ref FROM spine.delivery_projections "
                "WHERE tenant_id=%s AND delivery_id=%s FOR UPDATE",
                (self.identity.tenant, notice.delivery)).fetchone(), (str(self.identity.member),))
            job = self.start(lambda conn: self.owned_resolve(
                conn, targets.NoticeTarget(notice.notice)), app=True)
            self.wait_blocked(job, self.admin)
            # An additional channel is lawful. Commit it on another owned
            # connection while the resolver still waits for its selected SMS
            # row. A fresh unconstrained ORDER BY would prefer this lower ID.
            with tenant_transaction(self.observer, tenant_id=self.identity.tenant):
                self.observer.execute(
                    "INSERT INTO spine.delivery_projections(delivery_id,tenant_id,notice_id,"
                    "recipient_ref,channel,state) VALUES(%s,%s,%s,%s,'email','endpoint_suppressed')",
                    (earlier_delivery, self.identity.tenant, notice.notice, str(self.identity.member)))
            self.assertEqual(self.observer.execute(
                "SELECT delivery_id FROM spine.delivery_projections WHERE tenant_id=%s "
                "AND notice_id=%s AND recipient_ref=%s ORDER BY delivery_id",
                (self.identity.tenant, notice.notice, str(self.identity.member))).fetchall(),
                [(earlier_delivery,), (notice.delivery,)])
            self.wait_blocked(job, self.admin)
        result = self.finish(job)
        self.identity_matches(result)
        self.assertEqual(result.notice.delivery_id, notice.delivery)
        # The alternative is genuinely eligible for a *new* admission; it did
        # not retroactively replace the association already selected above.
        fresh = self.owned_resolve(self.app, targets.NoticeTarget(notice.notice))
        self.assertEqual(fresh.notice.delivery_id, earlier_delivery)
