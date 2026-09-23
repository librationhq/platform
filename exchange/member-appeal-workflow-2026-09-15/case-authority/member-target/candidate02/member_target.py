"""Prospective member opening-target admission, inside the caller's transaction.

This resolves standing to name one's own target, not protected content, operator
powers, appeal writes or a reusable permission capability. The frozen result is
relationship evidence at admission. A containing-savepoint rollback discards
the admission; reacquire after rollback or substantial intervening work. Neither
wall-clock expiry nor future work is authorized by retaining the Python value.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Literal
from uuid import UUID

from packages.spine.api import member_session
from packages.spine.tenancy import assert_tenant_transaction


class TargetUnavailable(ValueError):
    def __init__(self):
        super().__init__("This opening target is unavailable.")


def _uuid(value):
    if not isinstance(value, (str, UUID)):
        raise ValueError("Use a UUID object reference.")
    return UUID(str(value))


@dataclass(frozen=True, slots=True)
class UnanchoredTarget:
    """No object reference, existing record or previous delivery is required."""


@dataclass(frozen=True, slots=True)
class ReportTarget:
    report_id: UUID

    def __post_init__(self):
        object.__setattr__(self, "report_id", _uuid(self.report_id))


@dataclass(frozen=True, slots=True)
class OriginCardTarget:
    report_id: UUID
    card_id: UUID

    def __post_init__(self):
        object.__setattr__(self, "report_id", _uuid(self.report_id))
        object.__setattr__(self, "card_id", _uuid(self.card_id))


@dataclass(frozen=True, slots=True)
class DispositionTarget:
    report_id: UUID
    event_id: UUID

    def __post_init__(self):
        object.__setattr__(self, "report_id", _uuid(self.report_id))
        object.__setattr__(self, "event_id", _uuid(self.event_id))


@dataclass(frozen=True, slots=True)
class NoticeTarget:
    notice_id: UUID

    def __post_init__(self):
        object.__setattr__(self, "notice_id", _uuid(self.notice_id))


@dataclass(frozen=True, slots=True)
class ReportRelationship:
    report_id: UUID
    receipt_id: UUID
    original_card_id: UUID
    submitting_session_id: UUID
    accepted_at: datetime


@dataclass(frozen=True, slots=True)
class DispositionRelationship:
    """Local immutable event reference; no hash recomputation or TSA verdict."""
    event_id: UUID
    sequence: int
    event_row_hash: bytes
    recorded_at: datetime
    code: Literal["not_campus"] = "not_campus"


@dataclass(frozen=True, slots=True)
class NoticeRelationship:
    notice_id: UUID
    notice_card_id: UUID
    delivery_id: UUID
    notice_created_at: datetime
    qualification: Literal["synthetic-local-member-record/v1"] = "synthetic-local-member-record/v1"


@dataclass(frozen=True, slots=True)
class ResolvedOpeningTarget:
    tenant_id: UUID
    member_id: UUID
    session_id: UUID
    kind: Literal["unanchored", "report", "origin_card", "disposition", "notice"]
    report: ReportRelationship | None = None
    disposition: DispositionRelationship | None = None
    notice: NoticeRelationship | None = None
    existing_anchor_card_id: UUID | None = None


# Exact ownership/receipt predicates from member_record._REPORTS, without its
# pagination, latest-disposition projection, content rendering or audit writes.
# The retained submitting session is an identity witness, not the credential:
# its normal expiry/logout must not erase ownership of the submitted report.
# The selected session schema forbids ordinary DELETE/rekey. This read retains
# a table AccessShare lock against concurrent TRUNCATE, without blocking logout
# on a historical session or adding a second session-row lock order.
_OWN_REPORT = """
SELECT r.report_id,i.receipt_id,r.origin_card_id,s.session_id,i.accepted_at
FROM spine.reports r
JOIN spine.intake_receipts i ON i.tenant_id=r.tenant_id AND i.receipt_id=r.intake_receipt_id
  AND i.source_kind='report' AND i.source_id=r.report_id AND i.report_id=r.report_id
  AND i.original_card_id=r.origin_card_id AND i.comparison_available
JOIN spine.member_sessions s ON s.tenant_id=r.tenant_id AND s.member_id=%(member_id)s::uuid
  AND r.provenance->>'report_session_scope'=s.tenant_id::text || '/' || s.session_id::text
WHERE r.tenant_id=%(tenant_id)s AND r.report_id=%(report_id)s
  AND r.reporter_ref=%(member_id)s::text
  AND i.accepted_at<=clock_timestamp()
  AND r.source_channel='member_web' AND r.verification_tier='authenticated_member'
  AND r.provenance->>'source'='member_web' AND r.provenance->>'chain'='direct'
"""


# Same notice association and synthetic qualification as member_record._notices.
# Guidance validity is deliberately separate: an owned visible notice remains
# appealable when its outward text cannot be disclosed. No artifact/body is read.
_OWN_NOTICE = """
SELECT n.notice_id,n.card_id,d.delivery_id,n.created_at
FROM spine.notices n
JOIN spine.delivery_projections d ON d.tenant_id=n.tenant_id AND d.notice_id=n.notice_id
  AND d.recipient_ref=%(member_id)s
JOIN spine.tenants t ON t.tenant_id=n.tenant_id AND t.synthetic
JOIN spine.members m ON m.tenant_id=t.tenant_id AND m.member_id=%(member_id)s::uuid
  AND m.identity_namespace='synthetic-local'
WHERE n.tenant_id=%(tenant_id)s AND n.notice_id=%(notice_id)s
  AND n.state NOT IN ('draft','pending_approval','approved')
  AND n.created_at<=clock_timestamp()
  AND (%(delivery_id)s::uuid IS NULL OR d.delivery_id=%(delivery_id)s::uuid)
ORDER BY d.delivery_id LIMIT 1
"""


def _report(cur, *, tenant_id, member_id, report_id):
    params = {"tenant_id": tenant_id, "member_id": member_id, "report_id": report_id}
    cur.execute(_OWN_REPORT, params)
    located = cur.fetchone()
    if located is None:
        raise TargetUnavailable()
    receipt_id = located[1]
    # The selected keep_intake_source trigger obtains this receipt FOR UPDATE
    # on every report UPDATE/DELETE. Lock the writer fence, then use a fresh
    # snapshot. Do not wait on a report row while holding its receipt: a report
    # updater can already hold that row while waiting in its receipt trigger.
    cur.execute("SELECT receipt_id FROM spine.intake_receipts "
                "WHERE tenant_id=%s AND receipt_id=%s FOR SHARE", (tenant_id, receipt_id))
    if cur.fetchone() is None:
        raise TargetUnavailable()
    cur.execute(_OWN_REPORT, params)
    current = cur.fetchone()
    if current is None or current[1] != receipt_id:
        raise TargetUnavailable()
    return ReportRelationship(*current)


def _notice(cur, *, tenant_id, member_id, notice_id):
    params = {"tenant_id": tenant_id, "member_id": member_id, "notice_id": notice_id,
              "delivery_id": None}
    # Member identity/namespace is already SHARE-locked by member_for_action.
    # Fence synthetic qualification, then the notice and one actual own
    # delivery. These row locks block changes regardless of writer API.
    cur.execute("SELECT synthetic FROM spine.tenants WHERE tenant_id=%s FOR SHARE", (tenant_id,))
    if cur.fetchone() != (True,):
        raise TargetUnavailable()
    cur.execute(_OWN_NOTICE, params)
    located = cur.fetchone()
    if located is None:
        raise TargetUnavailable()
    delivery_id = located[2]
    cur.execute("SELECT notice_id FROM spine.notices WHERE tenant_id=%s AND notice_id=%s FOR SHARE",
                (tenant_id, notice_id))
    if cur.fetchone() is None:
        raise TargetUnavailable()
    cur.execute("SELECT delivery_id FROM spine.delivery_projections "
                "WHERE tenant_id=%s AND delivery_id=%s FOR SHARE", (tenant_id, delivery_id))
    if cur.fetchone() is None:
        raise TargetUnavailable()
    # Do not substitute another row after waiting: retain the exact fenced
    # association. New channels do not revoke this independently valid one.
    cur.execute(_OWN_NOTICE, {**params, "delivery_id": delivery_id})
    current = cur.fetchone()
    if current is None:
        raise TargetUnavailable()
    return NoticeRelationship(*current)


def resolve_member_opening_target(conn, *, tenant_id: str, token: str | None,
                                  target: UnanchoredTarget | ReportTarget | OriginCardTarget |
                                          DispositionTarget | NoticeTarget) -> ResolvedOpeningTarget:
    """Resolve one target from the current bearer, with no writes or commit.

    Missing/foreign/unowned targets share TargetUnavailable. Authentication
    retains the existing uniform HTTP 401; ownership/database failures are not
    converted to credential or target refusal. Caller supplies trusted tenant
    configuration and owns the entire transaction and eventual HTTP mapping.

    Original/notice card IDs are relationship metadata, not an implied appeals
    FK or a general card-read grant. Only OriginCardTarget separately checks
    and fences an existing original card; other kinds leave the optional anchor
    empty. A later producer must choose its valid nullable anchor independently.
    """
    tenant_id = str(_uuid(tenant_id))
    with conn.cursor() as cur:
        assert_tenant_transaction(cur, tenant_id)
    if type(target) not in {UnanchoredTarget, ReportTarget, OriginCardTarget, DispositionTarget, NoticeTarget}:
        raise ValueError("Use a supported opening target.")
    identity = member_session.member_for_action(conn, tenant_id=tenant_id, token=token)
    member_id = str(identity.member_id)
    kind, report, disposition, notice, anchor = "unanchored", None, None, None, None
    with conn.cursor() as cur:
        if type(target) in {ReportTarget, OriginCardTarget, DispositionTarget}:
            report = _report(cur, tenant_id=tenant_id, member_id=member_id, report_id=target.report_id)
            kind = "report"
            if type(target) is OriginCardTarget:
                if target.card_id != report.original_card_id:
                    raise TargetUnavailable()
                # Same receipt-before-card order as the selected source writer.
                # Never substitute the report's potentially merged current card.
                cur.execute("SELECT card_id FROM spine.cards WHERE tenant_id=%s AND card_id=%s FOR SHARE",
                            (tenant_id, report.original_card_id))
                row = cur.fetchone()
                if row is None:
                    raise TargetUnavailable()
                kind, anchor = "origin_card", row[0]
            elif type(target) is DispositionTarget:
                # The producer's known disposition is card-scoped, not report-
                # scoped. Its binding is this owned report's immutable origin.
                # Select exactly the requested immutable event, never latest.
                # Read no reason, actor reference or raw event payload.
                # 0002's ENABLE ALWAYS insert-only trigger forbids event
                # UPDATE/DELETE/TRUNCATE. The stored hash is not verified here.
                cur.execute("SELECT event_id,seq,row_hash,recorded_at FROM spine.events "
                            "WHERE tenant_id=%s AND event_id=%s AND card_id=%s "
                            "AND literal='report.dispositioned' AND actor_type='human' "
                            "AND payload->>'disposition'='not_campus'",
                            (tenant_id, target.event_id, report.original_card_id))
                row = cur.fetchone()
                if row is None:
                    raise TargetUnavailable()
                disposition = DispositionRelationship(row[0], row[1], bytes(row[2]), row[3])
                kind = "disposition"
        elif type(target) is NoticeTarget:
            notice = _notice(cur, tenant_id=tenant_id, member_id=member_id, notice_id=target.notice_id)
            kind = "notice"
    # All target waits precede the final expiry check. Identity SHARE locks
    # already fence revocation/disablement; the clock itself cannot be locked.
    current = member_session.member_for_action(conn, tenant_id=tenant_id, token=token)
    if (current.tenant_id, current.member_id, current.session_id) != (
            identity.tenant_id, identity.member_id, identity.session_id):
        raise TargetUnavailable()
    return ResolvedOpeningTarget(current.tenant_id, current.member_id, current.session_id,
                                 kind, report, disposition, notice, anchor)
