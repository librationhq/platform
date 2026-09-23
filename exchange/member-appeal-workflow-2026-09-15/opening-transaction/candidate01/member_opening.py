"""Private structural member opening; no public/protected-content acceptance.

concern_ref is an opaque trusted-storage input, NOT validated by this component.
No protected body is read, copied or hashed. This unit supplies neither the
still-required shared-store contract nor the governed expiring burst damper.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
import hashlib
import re
from uuid import UUID, uuid4

from psycopg.types.json import Jsonb

import appeal_member_targets as targets
import appeal_responsibility as responsibility
from packages.spine.api import member_session
from packages.spine.tenancy import assert_tenant_transaction


class OpeningConflict(ValueError):
    def __init__(self):
        super().__init__("This opening request was already used differently.")


class OpeningStateError(ValueError):
    def __init__(self):
        super().__init__("The retained opening metadata is inconsistent.")


@dataclass(frozen=True, slots=True)
class InitialAnswerDuty:
    revision: int
    waiting_since: datetime
    origin_staging_id: UUID
    revision_staging_id: UUID
    revision_source_digest: bytes
    recorded_at: datetime
    owner_operator_id: None = None
    clock_policy_ref: None = None
    due_at: None = None
    route_policy_ref: None = None
    phase: str = "awaiting_action"
    recorded_by_operator_id: None = None
    action_staging_id: None = None
    outstanding: bool = True
    proof_status: str = "not_evaluated"


@dataclass(frozen=True, slots=True)
class OpeningResult:
    tenant_id: UUID
    member_id: UUID
    request_id: UUID
    appeal_id: UUID
    opening_staging_id: UUID
    created_at: datetime
    resolved_target: targets.ResolvedOpeningTarget
    initial_answer: InitialAnswerDuty
    replayed: bool
    structural_record_status: str = "recorded"
    proof_status: str = "not_evaluated"
    protected_reference_validation: str = "not_evaluated"
    public_acceptance: bool = False
    producer_completion: bool = False


_REF = re.compile(r"[!-~]{1,200}")
_COLUMNS = (
    "tenant_id", "member_id", "request_id", "appeal_id", "opening_session_id",
    "opening_staging_id", "created_at", "concern_ref", "target_kind", "anchor_card_id",
    "report_id", "receipt_id", "original_card_id", "submitting_session_id", "report_accepted_at",
    "disposition_event_id", "disposition_sequence", "disposition_row_hash", "disposition_recorded_at",
    "disposition_code", "notice_id", "notice_card_id", "notice_delivery_id", "notice_created_at",
    "notice_qualification",
)


def _uuid(value):
    if not isinstance(value, (str, UUID)):
        raise ValueError("Use a UUID reference.")
    return UUID(str(value))


def _request_target(target):
    if type(target) is targets.UnanchoredTarget:
        return ("unanchored",)
    if type(target) is targets.ReportTarget:
        return ("report", target.report_id)
    if type(target) is targets.OriginCardTarget:
        return ("origin_card", target.report_id, target.card_id)
    if type(target) is targets.DispositionTarget:
        return ("disposition", target.report_id, target.event_id)
    if type(target) is targets.NoticeTarget:
        return ("notice", target.notice_id)
    raise ValueError("Use a supported opening target.")


def _stored_target(row):
    kind = row["target_kind"]
    if kind == "unanchored":
        return (kind,)
    if kind == "report":
        return (kind, row["report_id"])
    if kind == "origin_card":
        return (kind, row["report_id"], row["original_card_id"])
    if kind == "disposition":
        return (kind, row["report_id"], row["disposition_event_id"])
    if kind == "notice":
        return (kind, row["notice_id"])
    raise OpeningStateError()


def _request_lock(cur, tenant_id, member_id, request_id):
    # The only hashed input is three opaque UUIDs, not body/reference content.
    # A 64-bit collision only serializes unrelated keys: the full typed PK
    # decides replay. Transaction ownership bounds the advisory lock lifetime.
    digest = hashlib.sha256(b"libration:member-opening-request:v1\0" +
                            tenant_id.bytes + member_id.bytes + request_id.bytes).digest()
    key = int.from_bytes(digest[:8], "big", signed=True)
    cur.execute("SELECT pg_advisory_xact_lock(%s)", (key,))


def _load(cur, tenant_id, member_id, request_id):
    # Immutable association; no row lock/upgrade or source re-resolution.
    cur.execute("SELECT " + ",".join(_COLUMNS) + " FROM spine.member_appeal_openings "
                "WHERE tenant_id=%s AND member_id=%s AND request_id=%s",
                (tenant_id, member_id, request_id))
    row = cur.fetchone()
    return None if row is None else dict(zip(_COLUMNS, row))


def _result(cur, row, *, replayed):
    report = disposition = notice = None
    if row["report_id"] is not None:
        report = targets.ReportRelationship(*(row[name] for name in (
            "report_id", "receipt_id", "original_card_id", "submitting_session_id", "report_accepted_at")))
    if row["disposition_event_id"] is not None:
        disposition = targets.DispositionRelationship(
            row["disposition_event_id"], row["disposition_sequence"], bytes(row["disposition_row_hash"]),
            row["disposition_recorded_at"], row["disposition_code"])
    if row["notice_id"] is not None:
        notice = targets.NoticeRelationship(*(row[name] for name in (
            "notice_id", "notice_card_id", "notice_delivery_id", "notice_created_at", "notice_qualification")))
    resolved = targets.ResolvedOpeningTarget(
        row["tenant_id"], row["member_id"], row["opening_session_id"], row["target_kind"],
        report, disposition, notice, row["anchor_card_id"])
    # Return the ORIGINAL initial duty, not a later routed/answered projection.
    cur.execute("SELECT revision,waiting_since,origin_staging_id,revision_staging_id,"
                "revision_source_digest,recorded_at,owner_operator_id,clock_policy_ref,due_at,"
                "route_policy_ref,phase,recorded_by_operator_id,action_staging_id "
                "FROM spine.appeal_responsibility_revisions "
                "WHERE tenant_id=%s AND appeal_id=%s AND duty_kind='answer' AND revision=1",
                (row["tenant_id"], row["appeal_id"]))
    duty = cur.fetchone()
    if (duty is None or duty[1] != row["created_at"] or
            duty[2:4] != (row["opening_staging_id"], row["opening_staging_id"]) or
            duty[6:] != (None, None, None, None, "awaiting_action", None, None)):
        raise OpeningStateError()
    initial = InitialAnswerDuty(duty[0], duty[1], duty[2], duty[3], bytes(duty[4]), duty[5])
    return OpeningResult(row["tenant_id"], row["member_id"], row["request_id"], row["appeal_id"],
                         row["opening_staging_id"], row["created_at"], resolved, initial, replayed)


def _insert_association(cur, *, resolved, request_id, appeal_id, staging_id, created_at, concern_ref):
    row = dict.fromkeys(_COLUMNS)
    row.update(tenant_id=resolved.tenant_id, member_id=resolved.member_id, request_id=request_id,
               appeal_id=appeal_id, opening_session_id=resolved.session_id, opening_staging_id=staging_id,
               created_at=created_at, concern_ref=concern_ref, target_kind=resolved.kind,
               anchor_card_id=resolved.existing_anchor_card_id)
    if resolved.report is not None:
        r = resolved.report
        row.update(report_id=r.report_id, receipt_id=r.receipt_id, original_card_id=r.original_card_id,
                   submitting_session_id=r.submitting_session_id, report_accepted_at=r.accepted_at)
    if resolved.disposition is not None:
        d = resolved.disposition
        row.update(disposition_event_id=d.event_id, disposition_sequence=d.sequence,
                   disposition_row_hash=d.event_row_hash, disposition_recorded_at=d.recorded_at,
                   disposition_code=d.code)
    if resolved.notice is not None:
        n = resolved.notice
        row.update(notice_id=n.notice_id, notice_card_id=n.notice_card_id,
                   notice_delivery_id=n.delivery_id, notice_created_at=n.notice_created_at,
                   notice_qualification=n.qualification)
    cur.execute("INSERT INTO spine.member_appeal_openings (" + ",".join(_COLUMNS) + ") VALUES (" +
                ",".join(["%s"] * len(_COLUMNS)) + ")", tuple(row[name] for name in _COLUMNS))
    return row


def append_member_opening(conn, *, tenant_id, token, request_id, target, concern_ref) -> OpeningResult:
    """Atomically record a PRIVATE structural opening inside an owned unit.

    Only the raw current bearer and typed target are accepted. request_id is
    scoped to durable member identity, surviving session rotation. Replay never
    re-admits changed sources or claims current target visibility. Reusing its
    key for a different target/ref conflicts. A containing-savepoint/outer
    rollback discards this result; the function never commits its caller.
    concern_ref is bounded but unvalidated; public acceptance remains false.
    """
    tenant_id = _uuid(tenant_id)
    with conn.cursor() as cur:
        assert_tenant_transaction(cur, str(tenant_id))
    try:
        # All admissions/locks/writes belong to this rollback boundary.
        with conn.transaction(), conn.cursor() as cur:
            identity = member_session.member_for_action(conn, tenant_id=str(tenant_id), token=token)
            request_id = _uuid(request_id)
            requested = _request_target(target)
            if not isinstance(concern_ref, str) or _REF.fullmatch(concern_ref) is None:
                raise ValueError("Use a bounded opaque concern reference, not content.")
            _request_lock(cur, tenant_id, identity.member_id, request_id)
            member_session.member_for_action(conn, tenant_id=str(tenant_id), token=token)
            existing = _load(cur, tenant_id, identity.member_id, request_id)
            if existing is not None:
                if _stored_target(existing) != requested or existing["concern_ref"] != concern_ref:
                    # Error precedence is current credentials even after waits.
                    member_session.member_for_action(conn, tenant_id=str(tenant_id), token=token)
                    raise OpeningConflict()
                result = _result(cur, existing, replayed=True)
            else:
                resolved = targets.resolve_member_opening_target(
                    conn, tenant_id=str(tenant_id), token=token, target=target)
                appeal_id, staging_id = uuid4(), uuid4()
                concerns = {"concern_ref": concern_ref, "reference_validation": "not_evaluated"}
                duty = responsibility.Duty()
                metadata = responsibility.transition_metadata(
                    kind="opened", expected_revisions={"answer": 0}, duties={"answer": duty})
                cur.execute("INSERT INTO spine.appeals (tenant_id,appeal_id,card_id,opened_by,concerns,created_at) "
                            "VALUES (%s,%s,%s,%s,%s,clock_timestamp()) RETURNING created_at",
                            (tenant_id, appeal_id, resolved.existing_anchor_card_id,
                             str(identity.member_id), Jsonb(concerns)))
                created_at = cur.fetchone()[0]
                payload = {"appeal_id": str(appeal_id), "by": str(identity.member_id),
                           "concerns": concerns, "responsibility": metadata,
                           "_actor": {"type": "human", "ref": str(identity.member_id)}}
                if resolved.existing_anchor_card_id is None:
                    payload["scope"] = {"appeal_id": str(appeal_id)}
                cur.execute("INSERT INTO spine.event_staging "
                            "(tenant_id,staging_id,card_id,literal,payload,created_at) "
                            "VALUES (%s,%s,%s,'appeal.opened',%s,clock_timestamp())",
                            (tenant_id, staging_id, resolved.existing_anchor_card_id, Jsonb(payload)))
                responsibility.append_responsibility_transition(
                    conn, tenant_id=str(tenant_id), appeal_id=str(appeal_id), revision_staging_id=str(staging_id),
                    kind="opened", expected_revisions={"answer": 0}, duties={"answer": duty})
                row = _insert_association(cur, resolved=resolved, request_id=request_id, appeal_id=appeal_id,
                                          staging_id=staging_id, created_at=created_at, concern_ref=concern_ref)
                result = _result(cur, row, replayed=False)
            # The LAST read: covers relation/unique/FK/advisory/trigger waits,
            # including immutable replay queries and every newly written row.
            member_session.member_for_action(conn, tenant_id=str(tenant_id), token=token)
            return result
    except (OpeningConflict, OpeningStateError, targets.TargetUnavailable,
            responsibility.ResponsibilityConflict, responsibility.ResponsibilitySourceError):
        # Logical refusals can also follow waits. Roll back this entire local
        # unit first, then re-admit credentials before preserving the refusal.
        # Database failures remain database failures, never flattened to 401.
        member_session.member_for_action(conn, tenant_id=str(tenant_id), token=token)
        raise
