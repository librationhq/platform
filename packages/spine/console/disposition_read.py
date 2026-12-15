"""Selected-card late disposition facts, never a readiness verdict.

G-1 is larger than the model holds. This read creates no intention, pause,
lease, proof or terminal. All generations remain visible. Reasons, recipient
identities, contact details and tokens stay out of this projection. Named
operator claims are facts, never delivery receipts or future ratification.
"""
from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict

from packages.spine.console.holds import CardHolds, read_holds
from packages.spine.notify.correction import DISPATCHED
from packages.spine.reasons import require_canonical_uuid
from packages.spine.tenancy import assert_session_tenant


class Fact(BaseModel):
    model_config = ConfigDict(extra="forbid")


class DeliveryCount(Fact):
    channel: str
    state: str
    count: int


class NoticeFact(Fact):
    notice_id: str
    state: str
    harm_correction: bool
    deliveries: list[DeliveryCount]


class AudienceFact(Fact):
    audience_idx: int
    status: str
    discharged_by: str | None
    discharge_reason_recorded: bool
    dispatch_class: Literal["lifecycle_dispatched", "delivery_recorded",
                            "no_dispatch_recorded", "unknown"]
    final_update: Literal["unavailable", "not_evaluated"]
    notices: list[NoticeFact]


class WorkOrderFact(Fact):
    wo_id: str
    state: str
    created_at: datetime
    local_close_causes: list[str]
    abandoned: bool
    foreign_provenance: Literal["unknown"] = "unknown"


class LastInchFact(Fact):
    task_id: str
    notice_id: str
    high_need: bool
    opened_at: datetime
    resolved_at: datetime | None
    resolved_by: str | None
    evidence: Literal["open", "human_claim"]


class UnavailableCapabilities(Fact):
    finalizer: Literal["unavailable"] = "unavailable"
    reporter_return: Literal["unavailable"] = "unavailable"
    # ruling 252 (door 5050's A10; maker 4976): ~~"unavailable"~~ — the
    # reporter appeals through the report door, by her receipt (MB-1's;
    # corrected in place 2026-10-12, the appeals' round 6, door 5063's A3,
    # from "her receipt's token") or by the un-anchored question
    # (`packages/spine/appeal.py`). Through the API: no page offers a late
    # contest (`/r/{receipt}` carries no form; the founder's, item 38).
    appeal: Literal["report_door"] = "report_door"
    acceptance_transfer: Literal["unavailable"] = "unavailable"
    late_proof: Literal["not_evaluated"] = "not_evaluated"
    same_human_evaluation: Literal["not_evaluated"] = "not_evaluated"


class DispositionFacts(Fact):
    card_id: str
    base: str
    applicable: bool
    holds: CardHolds
    audiences: list[AudienceFact]
    work_orders: list[WorkOrderFact]
    last_inch: list[LastInchFact]
    capabilities: UnavailableCapabilities


def read_disposition_facts(conn, *, tenant_id: str,
                           card_id: str) -> DispositionFacts:
    """One repeatable, read-only snapshot; any failed query fails the read.

    The generic reader supplies canonical card identity, session-tenant
    assertion and the existing model-derived holds. No empty fallback and
    no card lock: this is not a reservation. Non-active cards still report
    their history with applicable=False, never an invitation to act.
    """
    with conn.transaction():
        with conn.cursor() as cur:
            cur.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY")
            assert_session_tenant(cur, tenant_id)
            try:
                tenant_id = require_canonical_uuid(
                    tenant_id, field="tenant_id"
                )
            except ValueError:
                raise ValueError(
                    "tenant_id must be a valid UUID "
                    "(hyphenated, 32-hex, or braced)"
                ) from None
            try:
                wanted = require_canonical_uuid(card_id, field="card_id")
            except ValueError:
                raise LookupError("card_not_found") from None
        try:
            holds = read_holds(conn, tenant_id=tenant_id, card_id=wanted)
        except LookupError:
            raise LookupError("card_not_found") from None
        wanted = holds.card_id
        with conn.cursor() as cur:
            cur.execute("SELECT base FROM spine.cards WHERE tenant_id=%s AND card_id=%s",
                        (tenant_id, wanted))
            base = cur.fetchone()[0]
            cur.execute(
                "SELECT n.notice_id,n.audience_idx,n.state,n.harm_correction "
                "FROM spine.notices n WHERE n.tenant_id=%s AND n.card_id=%s "
                "ORDER BY n.created_at,n.notice_id", (tenant_id, wanted))
            notices = cur.fetchall()
            cur.execute(
                "SELECT d.notice_id,d.channel,d.state,count(*) "
                "FROM spine.delivery_projections d JOIN spine.notices n "
                "ON n.tenant_id=d.tenant_id AND n.notice_id=d.notice_id "
                "WHERE n.tenant_id=%s AND n.card_id=%s "
                "GROUP BY d.notice_id,d.channel,d.state ORDER BY d.notice_id,d.channel,d.state",
                (tenant_id, wanted))
            deliveries: dict[str, list[DeliveryCount]] = {}
            for notice, channel, state, count in cur.fetchall():
                deliveries.setdefault(str(notice), []).append(
                    DeliveryCount(channel=channel, state=state, count=count))
            by_slot: dict[int, list[NoticeFact]] = {}
            for notice, idx, state, harm in notices:
                by_slot.setdefault(idx, []).append(NoticeFact(
                    notice_id=str(notice), state=state, harm_correction=harm,
                    deliveries=deliveries.get(str(notice), [])))
            cur.execute(
                "SELECT audience_idx,status,discharged_by,discharge_reason IS NOT NULL "
                "FROM spine.audiences WHERE tenant_id=%s AND card_id=%s ORDER BY audience_idx",
                (tenant_id, wanted))
            audiences = []
            for idx, status, human, reason_recorded in cur.fetchall():
                history = by_slot.get(idx, [])
                # A delivery row is not success, and absent rows do not prove
                # nobody was contacted. Keep the actual states beside this
                # classification; suppressed/ambiguous/ESP are never reach.
                dispatched = any(n.state in DISPATCHED for n in history)
                classification = ("lifecycle_dispatched" if dispatched else
                                  "delivery_recorded" if any(n.deliveries for n in history) else
                                  "unknown" if status == "served" else "no_dispatch_recorded")
                audiences.append(AudienceFact(
                    audience_idx=idx, status=status, discharged_by=human,
                    discharge_reason_recorded=reason_recorded,
                    dispatch_class=classification,
                    final_update=("unavailable" if status == "served" or
                                  classification != "no_dispatch_recorded" else "not_evaluated"),
                    notices=history))
            # A cause is in the act, not in work_orders.state. Staging facts
            # are not advertised as seals. UNION removes the folded duplicate.
            cur.execute(
                "SELECT payload->>'wo_id',payload->>'cause' FROM spine.event_staging "
                "WHERE tenant_id=%s AND card_id=%s AND literal='workorder.closed' "
                "UNION SELECT payload->>'wo_id',payload->>'cause' FROM spine.events "
                "WHERE tenant_id=%s AND card_id=%s AND literal='workorder.closed'",
                (tenant_id, wanted, tenant_id, wanted))
            causes: dict[str, set[str]] = {}
            for order, cause in cur.fetchall():
                if cause is not None:
                    causes.setdefault(order, set()).add(cause)
            cur.execute(
                "SELECT wo_id,state,created_at,abandoned FROM spine.work_orders "
                "WHERE tenant_id=%s AND card_id=%s ORDER BY created_at,wo_id",
                (tenant_id, wanted))
            orders = [WorkOrderFact(wo_id=str(w), state=s, created_at=t,
                       abandoned=a, local_close_causes=sorted(causes.get(str(w), set())))
                      for w, s, t, a in cur.fetchall()]
            cur.execute(
                "SELECT r.task_id,r.notice_id,r.high_need,r.opened_at,r.resolved_at,r.resolved_by "
                "FROM spine.restore_reach_tasks r JOIN spine.notices n "
                "ON n.tenant_id=r.tenant_id AND n.notice_id=r.notice_id "
                "WHERE n.tenant_id=%s AND n.card_id=%s ORDER BY r.opened_at,r.task_id",
                (tenant_id, wanted))
            tasks = [LastInchFact(task_id=str(t), notice_id=str(n), high_need=h,
                     opened_at=o, resolved_at=r, resolved_by=human,
                     evidence="human_claim" if r is not None else "open")
                     for t, n, h, o, r, human in cur.fetchall()]
        return DispositionFacts(card_id=wanted, base=base, applicable=base == "active",
                                holds=holds, audiences=audiences, work_orders=orders,
                                last_inch=tasks, capabilities=UnavailableCapabilities())
