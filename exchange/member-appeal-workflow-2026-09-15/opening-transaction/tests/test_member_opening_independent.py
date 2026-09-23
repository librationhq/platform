"""Independent structural opening contracts; no execution on import.

Real selected identity/target/responsibility/schema, fictional local data only.
No endpoint, protected-reference validation, burst policy or proof qualification.
Source helpers selectively adapted from frozen member-target tests03; no old
test module or R3 Python/fold is imported. Event fixtures are local metadata.
"""
from __future__ import annotations

from dataclasses import FrozenInstanceError, asdict, dataclass, field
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
from psycopg import sql
from psycopg.types.json import Jsonb
from psycopg.pq import TransactionStatus
from fastapi import HTTPException

import appeal_member_targets as targets
import appeal_responsibility as responsibility
import member_opening_candidate as opening
from packages.spine.api import member_session
from packages.spine.tenancy import assert_tenant_transaction, tenant_transaction


_CONFIG = None
_DEFAULT = object()
AUTH_REFUSAL = "A current member session is required."
TARGET_REFUSAL = "This opening target is unavailable."
RAW_SENTINEL = "Fictional fixture narrative must not leave this resolver."


def configure(*, admin_dsn, app_dsn):
    global _CONFIG
    for dsn, user in ((admin_dsn, "postgres"), (app_dsn, "member_opening_candidate")):
        value = urlparse(dsn)
        if (value.scheme not in {"postgres", "postgresql"}
                or value.hostname != "127.0.0.1" or value.port != 9841
                or value.username != user or value.path != "/postgres"
                or value.fragment
                or any(k != "connect_timeout" or v != "3"
                       for k, v in parse_qsl(value.query, keep_blank_values=True))):
            raise ValueError("Use only root's worker 4340/9841 and named local roles.")
        if user == "member_opening_candidate" and value.password != "fictional-member-opening":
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

        self.thread = threading.Thread(target=run, name="fictional-member-opening", daemon=False)
        self.thread.start()


class MemberOpeningContract(unittest.TestCase):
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
        ).fetchone(), ("member_opening_candidate", False, False))
        self.identity = self.new_member()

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
                (tenant, "fixture-opening-" + UUID(tenant).hex, "Fictional opening campus", synthetic))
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

    def append(self, conn, *, identity=None, request=None, target=None,
               concern_ref="fictional:opaque-unvalidated", token=_DEFAULT):
        identity = identity or self.identity
        return opening.append_member_opening(
            conn, tenant_id=identity.tenant, token=identity.token if token is _DEFAULT else token,
            request_id=uuid4() if request is None else request,
            target=targets.UnanchoredTarget() if target is None else target,
            concern_ref=concern_ref)

    def owned(self, conn=None, **kwargs):
        conn = conn or self.app
        identity = kwargs.get("identity") or self.identity
        with tenant_transaction(conn, tenant_id=identity.tenant):
            return self.append(conn, **kwargs)

    def counts(self, *, conn=None, tenant=None):
        conn, tenant = conn or self.observer, tenant or self.identity.tenant
        return tuple(conn.execute(sql.SQL("SELECT count(*) FROM spine.{} WHERE tenant_id=%s").format(
            sql.Identifier(table)), (tenant,)).fetchone()[0] for table in (
                "appeals", "event_staging", "appeal_responsibility_revisions", "member_appeal_openings"))

    def assert_unit(self, result, *, identity=None, anchor=None):
        identity = identity or self.identity
        self.assertIsInstance(result, opening.OpeningResult)
        self.assertEqual((result.tenant_id, result.member_id), (UUID(identity.tenant), identity.member))
        self.assertEqual((result.structural_record_status, result.proof_status,
                          result.protected_reference_validation, result.public_acceptance,
                          result.producer_completion),
                         ("recorded", "not_evaluated", "not_evaluated", False, False))
        duty = result.initial_answer
        self.assertEqual((duty.revision, duty.waiting_since, duty.origin_staging_id,
                          duty.revision_staging_id, duty.phase, duty.outstanding, duty.proof_status),
                         (1, result.created_at, result.opening_staging_id,
                          result.opening_staging_id, "awaiting_action", True, "not_evaluated"))
        self.assertEqual((duty.owner_operator_id, duty.clock_policy_ref, duty.due_at,
                          duty.route_policy_ref, duty.recorded_by_operator_id, duty.action_staging_id),
                         (None,) * 6)
        self.assertEqual(len(duty.revision_source_digest), 32)
        self.assertGreaterEqual(duty.recorded_at, result.created_at)
        parent = self.observer.execute(
            "SELECT card_id,opened_by,concerns,state,routed_to,answer_class,answered_by,created_at "
            "FROM spine.appeals WHERE tenant_id=%s AND appeal_id=%s",
            (identity.tenant, result.appeal_id)).fetchone()
        self.assertEqual(parent, (anchor, str(identity.member),
            {"concern_ref": "fictional:opaque-unvalidated", "reference_validation": "not_evaluated"},
            "opened", None, None, None, result.created_at))
        staged = self.observer.execute(
            "SELECT card_id,literal,payload,folded FROM spine.event_staging "
            "WHERE tenant_id=%s AND staging_id=%s",
            (identity.tenant, result.opening_staging_id)).fetchone()
        self.assertEqual((staged[0], staged[1], staged[3]), (anchor, "appeal.opened", False))
        self.assertEqual(staged[2]["by"], str(identity.member))
        self.assertEqual(staged[2]["_actor"], {"type": "human", "ref": str(identity.member)})
        self.assertEqual(staged[2]["appeal_id"], str(result.appeal_id))
        self.assertEqual(staged[2]["concerns"], parent[2])
        if anchor is None:
            self.assertEqual(staged[2]["scope"], {"appeal_id": str(result.appeal_id)})
        self.assertNotIn(RAW_SENTINEL, json.dumps(asdict(result), default=str))
        self.assertNotIn(identity.token, repr(result))

    def assert_auth(self, call):
        with self.assertRaises(HTTPException) as caught:
            call()
        self.assertEqual((caught.exception.status_code, caught.exception.detail), (401, AUTH_REFUSAL))

    def assert_sql_refusal(self, conn, statement, params=(), *, code):
        with self.assertRaises(psycopg.Error) as caught:
            with conn.transaction():
                conn.execute(statement, params)
        self.assertEqual(caught.exception.sqlstate, code)

    def revoke(self, conn, identity=None):
        identity = identity or self.identity
        with tenant_transaction(conn, tenant_id=identity.tenant):
            return conn.execute("UPDATE spine.member_sessions SET revoked_at=clock_timestamp() "
                                "WHERE tenant_id=%s AND session_id=%s AND revoked_at IS NULL",
                                (identity.tenant, identity.session)).rowcount

    def wait_expired(self, identities):
        deadline, throttle = time.monotonic() + 7, threading.Event()
        while time.monotonic() < deadline:
            if all(self.observer.execute(
                "SELECT expires_at<=clock_timestamp() FROM spine.member_sessions "
                "WHERE tenant_id=%s AND session_id=%s", (item.tenant, item.session)).fetchone()[0]
                   for item in identities):
                return
            throttle.wait(.02)
        self.fail("The real database session deadline was not observed.")

    def assert_relation_wait(self, job, relation, mode):
        self.assertTrue(self.observer.execute(
            "SELECT EXISTS(SELECT 1 FROM pg_locks WHERE pid=%s AND locktype='relation' "
            "AND relation=%s::regclass AND mode=%s AND NOT granted)",
            (job.pid, relation, mode)).fetchone()[0])

    def test_unanchored_atomic_unit_is_unassigned_and_honest(self):
        request = uuid4()
        result = self.owned(request=request)
        self.assert_unit(result)
        self.assertEqual(result.request_id, request)
        self.assertFalse(result.replayed)
        target = result.resolved_target
        self.assertEqual((target.kind, target.report, target.disposition, target.notice,
                          target.existing_anchor_card_id), ("unanchored", None, None, None, None))
        self.assertEqual(target.session_id, self.identity.session)
        self.assertEqual(self.counts(), (1, 1, 1, 1))
        self.assertEqual(self.observer.execute(
            "SELECT count(*) FROM spine.events WHERE tenant_id=%s", (self.identity.tenant,)).fetchone()[0], 0)
        for value, attribute, replacement in ((result, "appeal_id", uuid4()),
                (result.initial_answer, "outstanding", False), (target, "member_id", uuid4())):
            with self.subTest(immutable=attribute), self.assertRaises(FrozenInstanceError):
                setattr(value, attribute, replacement)

    def test_all_linked_kinds_preserve_original_facts_without_card_substitution(self):
        self.report = self.new_report()
        old_disposition, seq, digest, recorded = self.metadata_event()
        newer_disposition = self.metadata_event()[0]
        notice = self.new_notice()
        with tenant_transaction(self.admin, tenant_id=self.identity.tenant):
            merged_card = self.card(self.admin, self.identity.tenant)
            self.admin.execute("UPDATE spine.reports SET card_id=%s WHERE tenant_id=%s AND report_id=%s",
                               (merged_card, self.identity.tenant, self.report.report))
        kinds = [("report", targets.ReportTarget(self.report.report), None),
                 ("origin_card", targets.OriginCardTarget(self.report.report, self.report.origin), self.report.origin),
                 ("disposition", targets.DispositionTarget(self.report.report, old_disposition), None),
                 ("notice", targets.NoticeTarget(notice.notice), None)]
        for kind, target, anchor in kinds:
            with self.subTest(kind=kind):
                result = self.owned(target=target)
                self.assert_unit(result, anchor=anchor)
                self.assertEqual(result.resolved_target.kind, kind)
                self.assertEqual(result.resolved_target.existing_anchor_card_id, anchor)
                if kind != "notice":
                    relation = result.resolved_target.report
                    self.assertEqual((relation.report_id, relation.receipt_id, relation.original_card_id,
                                      relation.submitting_session_id, relation.accepted_at),
                                     (self.report.report, self.report.receipt, self.report.origin,
                                      self.identity.session, self.report.accepted_at))
                if kind == "disposition":
                    d = result.resolved_target.disposition
                    self.assertEqual((d.event_id, d.sequence, d.event_row_hash, d.recorded_at, d.code),
                                     (old_disposition, seq, digest, recorded, "not_campus"))
                    self.assertNotEqual(d.event_id, newer_disposition)
                if kind == "notice":
                    n = result.resolved_target.notice
                    self.assertEqual((n.notice_id, n.notice_card_id, n.delivery_id, n.qualification),
                        (notice.notice, notice.card, notice.delivery, "synthetic-local-member-record/v1"))
        self.assertEqual(self.counts(), (4, 4, 4, 4))
        self.assertEqual(self.app.execute(
            "SELECT has_column_privilege(current_user,'spine.reports','content_text','SELECT'),"
            "has_column_privilege(current_user,'spine.approvals','artifact','SELECT')"
        ).fetchone(), (False, False))
        with self.assertRaises(targets.TargetUnavailable):
            self.owned(target=targets.OriginCardTarget(self.report.report, merged_card))
        self.assertEqual(self.counts(), (4, 4, 4, 4))

    def test_report_standing_survives_missing_origin_without_fabricating_anchor(self):
        report = self.new_report()
        with tenant_transaction(self.admin, tenant_id=self.identity.tenant):
            current = self.card(self.admin, self.identity.tenant)
            self.admin.execute("UPDATE spine.reports SET card_id=%s WHERE tenant_id=%s AND report_id=%s",
                               (current, self.identity.tenant, report.report))
            self.admin.execute("DELETE FROM spine.cards WHERE tenant_id=%s AND card_id=%s",
                               (self.identity.tenant, report.origin))
        result = self.owned(target=targets.ReportTarget(report.report))
        self.assert_unit(result)
        self.assertEqual(result.resolved_target.report.original_card_id, report.origin)
        self.assertIsNone(result.resolved_target.existing_anchor_card_id)
        with self.assertRaises(targets.TargetUnavailable):
            self.owned(target=targets.OriginCardTarget(report.report, report.origin))
        self.assert_unit(self.owned())
        self.assertEqual(self.counts(), (2, 2, 2, 2))

    def test_current_identity_and_target_refusals_leave_no_partial_opening(self):
        other = self.new_member(tenant=self.identity.tenant)
        foreign = self.new_member()
        invalid = [uuid4(), self.new_report(other).report, self.new_report(foreign).report,
                   self.new_report(receipt=False).report]
        for report_id in invalid:
            with self.subTest(unavailable=report_id):
                with self.assertRaises(targets.TargetUnavailable) as caught:
                    self.owned(target=targets.ReportTarget(report_id))
                self.assertEqual(str(caught.exception), TARGET_REFUSAL)
                self.assertEqual(self.counts(), (0, 0, 0, 0))
        for token in (None, "", "forged", "A" * 43):
            with self.subTest(token_type=type(token).__name__):
                self.assert_auth(lambda: self.owned(token=token))
        for bad in ("", "space forbidden", "x" * 201, "fictional:\u00e9", None, {"member_id": str(other.member)}):
            with self.subTest(reference_type=type(bad).__name__), self.assertRaises(ValueError):
                self.owned(concern_ref=bad)
        with self.assertRaises(ValueError):
            self.owned(request=True)
        with self.assertRaises(ValueError):
            self.owned(target={"member_id": str(other.member), "kind": "unanchored"})
        self.assertEqual(self.counts(), (0, 0, 0, 0))

    def test_replay_uses_durable_member_and_original_association_after_source_cleanup(self):
        report = self.new_report()
        request, target = uuid4(), targets.ReportTarget(report.report)
        original = self.owned(request=request, target=target)
        current = self.new_session(self.identity)
        self.assertEqual(self.revoke(self.admin), 1)
        with tenant_transaction(self.admin, tenant_id=self.identity.tenant):
            self.admin.execute("UPDATE spine.reports SET content_text='Changed fictional narrative' "
                               "WHERE tenant_id=%s AND report_id=%s", (self.identity.tenant, report.report))
            self.admin.execute("DELETE FROM spine.event_staging WHERE tenant_id=%s AND staging_id=%s",
                               (self.identity.tenant, original.opening_staging_id))
        self.assertFalse(self.observer.execute("SELECT comparison_available FROM spine.intake_receipts "
            "WHERE tenant_id=%s AND receipt_id=%s", (self.identity.tenant, report.receipt)).fetchone()[0])
        replay = self.owned(request=request, target=target, identity=current)
        self.assertTrue(replay.replayed)
        self.assertEqual(asdict(replay) | {"replayed": False}, asdict(original))
        self.assertEqual(replay.resolved_target.session_id, self.identity.session)
        self.assertEqual(self.counts(), (1, 0, 1, 1))
        with self.assertRaises(targets.TargetUnavailable):
            self.owned(target=target, identity=current)
        self.assert_auth(lambda: self.owned(request=request, target=target))
        for changed in ({"target": targets.UnanchoredTarget()}, {"concern_ref": "fictional:other"}):
            kwargs = dict(request=request, target=target, identity=current)
            kwargs.update(changed)
            with self.subTest(changed=tuple(changed)), self.assertRaises(opening.OpeningConflict) as caught:
                self.owned(**kwargs)
            self.assertEqual(str(caught.exception), "This opening request was already used differently.")
        self.assertEqual(self.counts(), (1, 0, 1, 1))

    def test_new_session_ownership_survives_old_submit_logout_and_key_is_member_scoped(self):
        report = self.new_report()
        current = self.new_session(self.identity)
        self.assertEqual(self.revoke(self.admin), 1)
        request = uuid4()
        result = self.owned(identity=current, request=request, target=targets.ReportTarget(report.report))
        self.assert_unit(result, identity=current)
        self.assertEqual((result.resolved_target.session_id,
                          result.resolved_target.report.submitting_session_id),
                         (current.session, self.identity.session))
        second_member = self.new_member(tenant=self.identity.tenant)
        second = self.owned(identity=second_member, request=request)
        self.assertNotEqual(result.appeal_id, second.appeal_id)
        self.assert_unit(second, identity=second_member)
        self.assertEqual(self.counts(), (2, 2, 2, 2))

    def test_replay_returns_initial_duty_even_after_real_responsibility_route(self):
        request = uuid4()
        original = self.owned(request=request)
        operator, stage = uuid4(), uuid4()
        with tenant_transaction(self.admin, tenant_id=self.identity.tenant):
            self.admin.execute("INSERT INTO spine.operators(tenant_id,operator_id,handle,display_name,password_hash) "
                "VALUES(%s,%s,%s,'Fictional metadata owner',crypt('fictional-only',gen_salt('bf')))",
                (self.identity.tenant, operator, "fictional-opening-" + operator.hex))
            duty = responsibility.Duty(owner_operator_id=str(operator), route_policy_ref="fictional:unverified-route")
            metadata = responsibility.transition_metadata(kind="routed", expected_revisions={"answer": 1},
                                                         duties={"answer": duty})
            payload = {"appeal_id": str(original.appeal_id), "to": str(operator), "responsibility": metadata,
                       "_actor": {"type": "system_job", "ref": "fictional-structural-fixture"},
                       "scope": {"appeal_id": str(original.appeal_id)}}
            self.admin.execute("INSERT INTO spine.event_staging(tenant_id,staging_id,literal,payload) "
                               "VALUES(%s,%s,'appeal.routed',%s)",
                               (self.identity.tenant, stage, Jsonb(payload)))
            responsibility.append_responsibility_transition(self.admin, tenant_id=self.identity.tenant,
                appeal_id=str(original.appeal_id), revision_staging_id=str(stage), kind="routed",
                expected_revisions={"answer": 1}, duties={"answer": duty})
        replay = self.owned(request=request)
        self.assertEqual(replay.initial_answer, original.initial_answer)
        self.assertIsNone(replay.initial_answer.owner_operator_id)
        self.assertEqual(self.observer.execute("SELECT revision,owner_operator_id FROM "
            "spine.appeal_responsibility_revisions WHERE tenant_id=%s AND appeal_id=%s ORDER BY revision",
            (self.identity.tenant, original.appeal_id)).fetchall(), [(1, None), (2, operator)])
        self.assertEqual(self.counts(), (1, 2, 2, 1))

    def test_concurrent_same_and_changed_commands_serialize_without_duplicate_history(self):
        for changed in (None, "target", "concern_ref"):
            with self.subTest(changed=changed):
                request = uuid4()
                kwargs = {"request": request, "identity": self.new_session(self.identity)}
                if changed == "target":
                    report = self.new_report()
                    kwargs["target"] = targets.ReportTarget(report.report)
                elif changed == "concern_ref":
                    kwargs["concern_ref"] = "fictional:changed"
                before = self.counts()
                with tenant_transaction(self.app, tenant_id=self.identity.tenant):
                    original = self.append(self.app, request=request)
                    job = self.start(lambda conn: self.owned(conn, **kwargs), app=True)
                    self.wait_blocked(job, self.app)
                    self.assertTrue(self.observer.execute(
                        "SELECT EXISTS(SELECT 1 FROM pg_locks WHERE pid=%s AND locktype='advisory' AND NOT granted)",
                        (job.pid,)).fetchone()[0])
                retry = self.finish(job, exception=opening.OpeningConflict if changed else None)
                if changed is None:
                    self.assertEqual(retry.appeal_id, original.appeal_id)
                    self.assertTrue(retry.replayed)
                self.assertEqual(self.counts(), tuple(value + 1 for value in before))

    def test_cookie_expiry_at_request_fence_precedes_exact_replay_and_conflict(self):
        request = uuid4()
        sessions = [self.new_session(self.identity, lifetime=5) for _ in range(2)]
        with tenant_transaction(self.app, tenant_id=self.identity.tenant):
            original = self.append(self.app, request=request)
            exact = self.start(lambda conn: self.owned(conn, request=request, identity=sessions[0]), app=True)
            changed = self.start(lambda conn: self.owned(conn, request=request, identity=sessions[1],
                                                        concern_ref="fictional:changed"), app=True)
            self.wait_blocked(exact, self.app)
            self.wait_blocked(changed, self.app)
            self.wait_expired(sessions)
        self.finish(exact, exception=HTTPException)
        self.finish(changed, exception=HTTPException)
        self.assertEqual(self.counts(), (1, 1, 1, 1))
        self.assert_unit(original)

    def test_cookie_expiry_after_downstream_staging_wait_rolls_back_whole_unit(self):
        current = self.new_session(self.identity, lifetime=5)
        with tenant_transaction(self.admin, tenant_id=self.identity.tenant):
            self.admin.execute("LOCK TABLE spine.event_staging IN ACCESS EXCLUSIVE MODE")
            job = self.start(lambda conn: self.owned(conn, identity=current), app=True)
            self.wait_blocked(job, self.admin)
            self.assert_relation_wait(job, "spine.event_staging", "RowExclusiveLock")
            self.wait_expired([current])
        self.finish(job, exception=HTTPException)
        self.assertEqual(self.counts(), (0, 0, 0, 0))
        self.assert_unit(self.owned())

    def test_revocation_first_refuses_and_opening_first_holds_admission_until_commit(self):
        with tenant_transaction(self.admin, tenant_id=self.identity.tenant):
            self.admin.execute("UPDATE spine.member_sessions SET revoked_at=clock_timestamp() "
                               "WHERE tenant_id=%s AND session_id=%s",
                               (self.identity.tenant, self.identity.session))
            loser = self.start(lambda conn: self.owned(conn), app=True)
            self.wait_blocked(loser, self.admin)
        self.finish(loser, exception=HTTPException)
        self.assertEqual(self.counts(), (0, 0, 0, 0))
        current, request = self.new_session(self.identity), uuid4()
        with tenant_transaction(self.app, tenant_id=self.identity.tenant):
            admitted = self.append(self.app, identity=current, request=request)
            revoker = self.start(lambda conn: self.revoke(conn, current))
            self.wait_blocked(revoker, self.app)
            self.assertEqual(self.counts(), (0, 0, 0, 0))
        self.assertEqual(self.finish(revoker), 1)
        self.assert_unit(admitted, identity=current)
        self.assert_auth(lambda: self.owned(identity=current, request=request))
        newer = self.new_session(current)
        self.assertEqual(self.owned(identity=newer, request=request).appeal_id, admitted.appeal_id)

    def test_outer_rollback_never_commits_and_containing_rollback_requires_readmission(self):
        with self.assertRaises(RollbackFixture):
            with tenant_transaction(self.app, tenant_id=self.identity.tenant):
                self.append(self.app)
                self.assertEqual(self.app.info.transaction_status, TransactionStatus.INTRANS)
                self.assertEqual(self.counts(conn=self.app), (1, 1, 1, 1))
                self.assertEqual(self.counts(), (0, 0, 0, 0))
                raise RollbackFixture()
        self.assertEqual(self.counts(), (0, 0, 0, 0))
        with tenant_transaction(self.app, tenant_id=self.identity.tenant):
            with self.assertRaises(RollbackFixture):
                with self.app.transaction():
                    self.append(self.app)
                    raise RollbackFixture()
            self.assertEqual(self.counts(conn=self.app), (0, 0, 0, 0))
            # The containing rollback releases admission locks. Revocation can
            # finish before this still-live outer transaction tries again.
            job = self.start(lambda conn: self.revoke(conn))
            self.assertEqual(self.finish(job), 1)
            self.assert_auth(lambda: self.append(self.app))
            self.assertEqual(self.app.info.transaction_status, TransactionStatus.INTRANS)
        self.assertEqual(self.counts(), (0, 0, 0, 0))

    def test_each_actual_write_boundary_failure_leaves_no_partial_unit_when_caught(self):
        tables = ("appeals", "event_staging", "appeal_responsibility_revisions", "member_appeal_openings")
        for table in tables:
            with self.subTest(failing_table=table):
                constraint = "fictional_opening_fault_" + uuid4().hex
                # Real CHECK rejection, all existing trigger/authorization and
                # dependency implementations remain installed and unchanged.
                self.admin.execute(sql.SQL("ALTER TABLE spine.{} ADD CONSTRAINT {} "
                    "CHECK(tenant_id <> {}::uuid) NOT VALID").format(
                    sql.Identifier(table), sql.Identifier(constraint), sql.Literal(self.identity.tenant)))
                try:
                    with tenant_transaction(self.app, tenant_id=self.identity.tenant):
                        with self.assertRaises(psycopg.Error) as caught:
                            self.append(self.app)
                        self.assertEqual(caught.exception.sqlstate, "23514")
                        self.assertEqual(caught.exception.diag.constraint_name, constraint)
                        self.assertEqual(self.app.info.transaction_status, TransactionStatus.INTRANS)
                        self.assertEqual(self.counts(conn=self.app), (0, 0, 0, 0))
                        self.assertEqual(self.app.execute("SELECT 1").fetchone(), (1,))
                    # Caller caught the actual DB failure and committed its
                    # surviving outer transaction; every unit row stays absent.
                    self.assertEqual(self.counts(), (0, 0, 0, 0))
                finally:
                    self.admin.execute(sql.SQL("ALTER TABLE spine.{} DROP CONSTRAINT {}").format(
                        sql.Identifier(table), sql.Identifier(constraint)))
        self.assert_unit(self.owned())

    def test_immutable_association_guards_and_rls_are_actual_database_boundaries(self):
        result = self.owned()
        foreign = self.new_member()
        other = self.owned(identity=foreign)
        with tenant_transaction(self.app, tenant_id=self.identity.tenant):
            self.assertEqual(self.app.execute("SELECT appeal_id FROM spine.member_appeal_openings").fetchall(),
                             [(result.appeal_id,)])
            self.assertEqual(self.app.execute("SELECT appeal_id FROM spine.member_appeal_openings "
                "WHERE appeal_id=%s", (other.appeal_id,)).fetchall(), [])
        with tenant_transaction(self.admin, tenant_id=self.identity.tenant):
            self.assertEqual(self.admin.execute("SELECT relrowsecurity,relforcerowsecurity FROM pg_class "
                "WHERE oid='spine.member_appeal_openings'::regclass").fetchone(), (True, True))
            for statement, params in (
                ("UPDATE spine.member_appeal_openings SET concern_ref='fictional:rewrite' WHERE appeal_id=%s", (result.appeal_id,)),
                ("DELETE FROM spine.member_appeal_openings WHERE appeal_id=%s", (result.appeal_id,)),
                ("TRUNCATE spine.member_appeal_openings", ())):
                with self.subTest(statement=statement.split()[0]):
                    self.assert_sql_refusal(self.admin, statement, params, code="P0001")
            self.assertEqual(self.admin.execute("SELECT tgenabled FROM pg_trigger WHERE "
                "tgrelid='spine.member_appeal_openings'::regclass AND NOT tgisinternal ORDER BY tgname").fetchall(),
                [("A",), ("A",)])
        self.assertEqual(self.counts(), (1, 1, 1, 1))
        self.assertEqual(self.counts(tenant=foreign.tenant), (1, 1, 1, 1))

    def test_inherited_spine_app_has_no_opening_store_rights_and_fixture_has_no_mutation_grant(self):
        self.assert_unit(self.owned())
        for privilege in ("SELECT", "INSERT", "UPDATE", "DELETE", "TRUNCATE", "REFERENCES", "TRIGGER"):
            with self.subTest(privilege=privilege):
                self.assertFalse(self.admin.execute(
                    "SELECT has_table_privilege('spine_app','spine.member_appeal_openings',%s)",
                    (privilege,)).fetchone()[0])
        with tenant_transaction(self.admin, tenant_id=self.identity.tenant):
            self.admin.execute("SET LOCAL ROLE spine_app")
            for statement in ("SELECT * FROM spine.member_appeal_openings",
                              "INSERT INTO spine.member_appeal_openings DEFAULT VALUES",
                              "UPDATE spine.member_appeal_openings SET concern_ref='fictional:overwrite'",
                              "DELETE FROM spine.member_appeal_openings"):
                with self.subTest(statement=statement.split()[0]):
                    self.assert_sql_refusal(self.admin, statement, code="42501")
        with tenant_transaction(self.app, tenant_id=self.identity.tenant):
            for statement in ("UPDATE spine.member_appeal_openings SET concern_ref='fictional:overwrite'",
                              "DELETE FROM spine.member_appeal_openings", "TRUNCATE spine.member_appeal_openings"):
                with self.subTest(fixture_denial=statement.split()[0]):
                    self.assert_sql_refusal(self.app, statement, code="42501")
        self.assertEqual(self.counts(), (1, 1, 1, 1))

    def test_owned_transaction_requirement_is_real_and_does_not_adopt_caller_state(self):
        with self.assertRaises(ValueError):
            self.append(self.app)
        with self.app.transaction():
            self.app.execute("SELECT set_config('app.tenant_id',%s,true)", (self.identity.tenant,))
            with self.assertRaises(ValueError):
                self.append(self.app)
        foreign = self.new_member()
        with tenant_transaction(self.app, tenant_id=foreign.tenant):
            with self.assertRaises(ValueError):
                self.append(self.app)
        self.assertEqual(self.counts(), (0, 0, 0, 0))
