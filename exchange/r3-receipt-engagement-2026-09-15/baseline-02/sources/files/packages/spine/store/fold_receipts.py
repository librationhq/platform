"""Internal exact DB provenance, not an access grant or exported cryptographic proof.

Callers obtain the binding from their authenticated, scoped operation record,
not browser-supplied identifiers. No HTTP resolver is provided. In particular,
nullable card identity never supplies permission to read a pre-card subject.
"""
from dataclasses import dataclass
import json
from uuid import UUID

from packages.spine.tenancy import assert_session_tenant


@dataclass(frozen=True)
class FoldBinding:
    staging_id: str
    card_id: str | None
    literal: str
    actor: dict | None


class FoldOutcomeWriteFailed(RuntimeError):
    """Receipt failure aborts the batch; it is not poison source content."""


def record_outcome(cur, *, tenant_id, staging_id, event_id=None, quarantine_id=None):
    try:
        cur.execute(
            'INSERT INTO spine.event_staging_outcomes '
            '(tenant_id,staging_id,event_id,quarantine_id) VALUES (%s,%s,%s,%s)',
            (tenant_id, staging_id, event_id, quarantine_id))
    except Exception as exc:
        raise FoldOutcomeWriteFailed('The exact fold outcome could not be recorded') from exc


def resolve_fold_receipt(conn, *, tenant_id: str, binding: FoldBinding) -> dict:
    """Return only an exactly bound readable outcome, otherwise unavailable.

    Existing tenant/RLS visibility is necessary, not a replacement for the
    caller's current operator/record authorization. Missing, mismatched, hidden
    and historically unassociated rows have the same response. No payload,
    actor, reason or private source reference is returned.
    """
    unavailable = {'status': 'unavailable'}
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        try:
            staging_id = UUID(str(binding.staging_id))
            card_id = None if binding.card_id is None else UUID(str(binding.card_id))
            actor = json.dumps(binding.actor, allow_nan=False)
        except (ValueError, TypeError, AttributeError):
            return unavailable
        # One snapshot, rooted in the supplied opaque identity. A retained exact
        # outcome may survive cleanup of its raw staging row. Quarantine evidence
        # can become unavailable; this never means the operation had no effects.
        cur.execute(
            "WITH ref AS (SELECT %s::uuid tenant_id,%s::uuid staging_id) "
            "SELECT o.staging_id,o.event_id,o.quarantine_id, "
            " e.event_id IS NOT NULL AND e.card_id IS NOT DISTINCT FROM %s::uuid "
            "   AND e.literal=%s AND jsonb_build_object('type',e.actor_type,'ref',e.actor_ref)=%s::jsonb "
            "   AND (e.card_id IS NULL OR EXISTS (SELECT 1 FROM spine.cards c "
            "        WHERE c.tenant_id=e.tenant_id AND c.card_id=e.card_id)), "
            " q.quarantine_id IS NOT NULL AND q.fold_binding_available "
            "   AND q.staging_row->>'card_id' IS NOT DISTINCT FROM %s::text "
            "   AND q.staging_row->>'literal'=%s "
            "   AND COALESCE(q.staging_row->'payload'->'_actor','null'::jsonb)=%s::jsonb "
            "   AND (q.staging_row->>'card_id' IS NULL OR EXISTS (SELECT 1 FROM spine.cards c "
            "        WHERE c.tenant_id=q.tenant_id AND c.card_id::text=q.staging_row->>'card_id')), "
            " s.staging_id IS NOT NULL AND NOT s.folded "
            "   AND s.card_id IS NOT DISTINCT FROM %s::uuid AND s.literal=%s "
            "   AND COALESCE(s.payload->'_actor','null'::jsonb)=%s::jsonb "
            "   AND (s.card_id IS NULL OR EXISTS (SELECT 1 FROM spine.cards c "
            "        WHERE c.tenant_id=s.tenant_id AND c.card_id=s.card_id)) "
            "FROM ref LEFT JOIN spine.event_staging s "
            " ON s.tenant_id=ref.tenant_id AND s.staging_id=ref.staging_id "
            "LEFT JOIN spine.event_staging_outcomes o "
            " ON o.tenant_id=ref.tenant_id AND o.staging_id=ref.staging_id "
            "LEFT JOIN spine.events e ON e.tenant_id=o.tenant_id "
            " AND e.fold_staging_id=o.staging_id AND e.event_id=o.event_id "
            "LEFT JOIN spine.staging_quarantine q ON q.tenant_id=o.tenant_id "
            " AND q.fold_staging_id=o.staging_id AND q.quarantine_id=o.quarantine_id",
            (tenant_id, staging_id, card_id, binding.literal,
             json.dumps(binding.actor or {'type':'system_job','ref':'unattributed'},allow_nan=False),
             str(card_id) if card_id is not None else None,binding.literal,actor,
             card_id,binding.literal,actor))
        row = cur.fetchone()
    if row is None:
        return unavailable
    outcome,event,quarantine,sealed_match,quarantine_match,pending_match = row
    if outcome is None:
        return {'status':'pending'} if pending_match else unavailable
    if event is not None and quarantine is None and sealed_match:
        return {'status':'sealed','event_id':str(event)}
    if quarantine is not None and event is None and quarantine_match:
        return {'status':'quarantined','quarantine_id':str(quarantine)}
    return unavailable
