"""One queued web submission's receipt and write-once display claim (R160).

The API authenticates the queue-domain capability before calling this module.
All reads also require this tenant's fictional campus. Queue locks precede card
locks, as at drain. A recorded display claim is not a human contact or handoff.
"""
from dataclasses import dataclass
from datetime import datetime, timezone
import json

from packages.spine.intake.tripwire import tripwire_hit


class Unavailable(Exception):
    pass


class NoGuidance(Exception):
    pass


@dataclass(frozen=True)
class Receipt:
    kind: str
    queued: bool
    report_id: str | None
    appeal_id: str | None
    shown_at: datetime | None
    emergency: bool
    watch: bool
    observed_at: datetime | None = None
    unverified_claim: bool = False


def lookup(conn, *, tenant_id: str, overflow_id, lock=False) -> Receipt | None:
    # Classify uncertified history in SQL before typed timestamp conversion.
    # Old values stay in the database; claim presence remains explicit below.
    row = conn.execute(
        'SELECT q.web_receipt_kind,q.drained_at,q.payload,q.web_receipt_report_id,'
        'q.web_receipt_appeal_id,CASE WHEN q.web_guidance_observed_at IS NOT NULL '
        'THEN q.web_guidance_shown_at END,q.web_guidance_observed_at,'
        '(q.web_guidance_shown_at IS NOT NULL AND q.web_guidance_observed_at IS NULL) '
        'FROM spine.intake_overflow q JOIN spine.tenants t ON t.tenant_id=q.tenant_id '
        'AND t.synthetic WHERE q.tenant_id=%s AND q.overflow_id=%s'
        + (' FOR UPDATE OF q' if lock else ''), (tenant_id, overflow_id)).fetchone()
    if row is None or row[0] not in ('report', 'appeal'):
        return None
    kind, drained, payload, report, appeal, shown, observed, unverified = row
    if drained is None:
        if (not isinstance(payload, dict) or payload.get('source_channel') != 'member_web'
                or ('appeal' in payload) != (kind == 'appeal')
                or not isinstance(payload.get('content_text'), str)):
            return None
        return Receipt(kind, True, None, None, shown,
                       tripwire_hit(payload['content_text']), True, observed, unverified)
    if kind == 'report' and report is not None:
        state = conn.execute(
            'SELECT c.base,c.overlay FROM spine.reports r JOIN spine.cards c '
            'ON c.tenant_id=r.tenant_id AND c.card_id=r.card_id '
            "WHERE r.tenant_id=%s AND r.report_id=%s AND r.source_channel='member_web'",
            (tenant_id, report)).fetchone()
    elif kind == 'appeal' and appeal is not None:
        state = conn.execute(
            'SELECT c.base,c.overlay FROM spine.appeals a JOIN spine.cards c '
            'ON c.tenant_id=a.tenant_id AND c.card_id=a.card_id '
            'WHERE a.tenant_id=%s AND a.appeal_id=%s AND (%s::uuid IS NULL OR EXISTS('
            'SELECT 1 FROM spine.reports r WHERE r.tenant_id=a.tenant_id '
            'AND r.card_id=a.card_id AND r.report_id=%s))',
            (tenant_id, appeal, report, report)).fetchone()
    else:
        # Quarantine or self-asserted collapse supplies no new read authority.
        return None
    if state is None or state[0] == 'merged':
        return None
    terminal = state[0] in ('resolved', 'closed_unverified', 'closed_not_campus')
    return Receipt(kind, False, str(report) if report else None,
                   str(appeal) if appeal else None, shown,
                   not terminal and state[1] in ('engaged', 'contact_attempted'),
                   not terminal, observed, unverified)


def _carry_report_display(conn, *, tenant_id: str, report_id: str, shown_at: datetime) -> None:
    """Carry the first database-recorded queue display claim (R173).

An already advanced human/card state is preserved. The exact UTC timestamp
comes from the immutable queue column, never client input or drain time. It
is a browser claim, not human perception/contact or an appeal handoff.
"""
    row = conn.execute(
        'SELECT c.card_id,c.base,c.overlay FROM spine.reports r JOIN spine.cards c '
        'ON c.tenant_id=r.tenant_id AND c.card_id=r.card_id '
        "WHERE r.tenant_id=%s AND r.report_id=%s AND r.source_channel='member_web' "
        'FOR UPDATE OF c', (tenant_id, report_id)).fetchone()
    if row is None or row[1] in ('resolved', 'closed_unverified', 'closed_not_campus', 'merged'):
        return
    card, _, overlay = row
    if overlay != 'engaged':
        return
    payload = {'surface': 'member_web', 'report_ref': report_id,
               'rendered_at': shown_at.astimezone(timezone.utc).isoformat(
                   timespec='microseconds').replace('+00:00', 'Z'),
               '_actor': {'type': 'system_job', 'ref': 'member_web_surface'}}
    existing = conn.execute(
        'SELECT literal,payload FROM spine.event_staging WHERE tenant_id=%s '
        "AND card_id=%s AND literal IN ('redirect.deflection_sealed','redirect.contact_attempted')",
        (tenant_id, card)).fetchall()
    # No late fabricated predecessor, duplicate pair or unrelated old seal.
    if existing and existing != [('redirect.deflection_sealed', payload)]:
        return
    if not existing:
        conn.execute('INSERT INTO spine.event_staging(tenant_id,card_id,literal,payload) '
                     "VALUES(%s,%s,'redirect.deflection_sealed',%s)",
                     (tenant_id, card, json.dumps(payload)))
    conn.execute("UPDATE spine.cards SET overlay='contact_attempted' "
                 "WHERE tenant_id=%s AND card_id=%s AND overlay='engaged'", (tenant_id, card))
    conn.execute('INSERT INTO spine.event_staging(tenant_id,card_id,literal,payload) '
                 "VALUES(%s,%s,'redirect.contact_attempted',%s)",
                 (tenant_id, card, json.dumps(payload)))


def acknowledge(conn, *, tenant_id: str, overflow_id) -> dict:
    with conn.transaction():
        state = lookup(conn, tenant_id=tenant_id, overflow_id=overflow_id, lock=True)
        if state is None or state.unverified_claim:
            # Unknown is not unclaimed. Preserve its stored value and refuse
            # certification without asking the adapter to decode that value.
            raise Unavailable()
        shown = state.shown_at
        already = shown is not None
        if already and state.observed_at != shown:
            # An incumbent claim has no recoverable DB observation. Keep it,
            # but do not relabel it as trusted or synthesize a new predecessor.
            raise Unavailable()
        if not already and not state.emergency:
            raise NoGuidance()
        if not already:
            shown, observed = conn.execute('UPDATE spine.intake_overflow SET web_guidance_shown_at=clock_timestamp() '
                         'WHERE tenant_id=%s AND overflow_id=%s AND web_guidance_shown_at IS NULL '
                         'RETURNING web_guidance_shown_at,web_guidance_observed_at',
                         (tenant_id, overflow_id)).fetchone()
            if shown is None or observed != shown:
                raise Unavailable()
        if not state.queued and state.kind == 'report' and state.report_id is not None:
            _carry_report_display(conn, tenant_id=tenant_id, report_id=state.report_id, shown_at=shown)
    return {'recorded': True, 'already_recorded': already}


def transferred(conn, *, tenant_id: str, overflow_id, out: dict) -> None:
    """Called under the drain's outer queue lock, before terminal scrubbing.

Failure rolls back the transfer. It must not be caught as poisoned intake.
An unanchored collapsed appeal cannot give a self-asserted identity somebody
else's old receipt. Its queue record therefore gains no readable binding.
"""
    row = conn.execute('SELECT web_receipt_kind,CASE WHEN web_guidance_observed_at IS NOT NULL '
                       'THEN web_guidance_shown_at END,web_guidance_observed_at '
                       'FROM spine.intake_overflow WHERE tenant_id=%s AND overflow_id=%s '
                       'AND drained_at IS NULL FOR UPDATE', (tenant_id, overflow_id)).fetchone()
    if row is None:
        raise RuntimeError('queue transfer lost its active row')
    kind, shown, observed = row
    if kind is None:
        return
    report, appeal = out.get('report_id'), out.get('appeal_id')
    if kind == 'report' and (report is None or appeal is not None):
        raise RuntimeError('queue report transfer has no exact report')
    if kind == 'appeal' and appeal is None:
        raise RuntimeError('queue appeal transfer has no exact appeal')
    if kind == 'appeal' and report is None and out.get('collapsed'):
        appeal = None
    conn.execute('UPDATE spine.intake_overflow SET web_receipt_report_id=%s,'
                 'web_receipt_appeal_id=%s WHERE tenant_id=%s AND overflow_id=%s',
                 (report, appeal, tenant_id, overflow_id))
    # Unknown legacy claims do not block intake or gain a fabricated seal.
    if shown is not None and observed == shown and kind == 'report':
        _carry_report_display(conn, tenant_id=tenant_id, report_id=str(report), shown_at=shown)
