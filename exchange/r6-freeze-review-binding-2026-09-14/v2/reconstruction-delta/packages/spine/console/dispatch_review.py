"""Exact dispatch review preconditions; the existing stores still own every act.

The caller owns the transaction through verification and the business write.
No review lifetime, new authority, durable receipt or event literal is minted.
"""
import hashlib
import hmac
import json

from packages.spine.assign.store import (
    _refuse_a_terminal_card, _require_operator_exists, _refuse_the_missing_ack)
from packages.spine.tenancy import assert_session_tenant

_DOMAIN = b'libration/dispatch-review/v1\0'
REVIEW_REFUSED = (
    'This dispatch review cannot be used for this action. '
    'This attempt did not record the action. Review it again before confirming.')
HISTORY_REFUSED = (
    "this assignment is not the card's live one — it was reassigned or already "
    'closed; act on the row the lane shows')
OWN_ACK_REFUSED = (
    "an acknowledgment is the assignee's own act — "
    'this assignment belongs to another seat')
_ALREADY_ASSIGNED = (
    "this card already carries an assignment: §5.4's sub-machine "
    "hands each card's work to one seat at a time, so re-assigning "
    "is `reassign`'s own ruled act — a named human with a typed "
    'reason (the 4AM council, 2026-08-29) — not a write that quietly wins')
_ASSIGNMENT_FIELDS = (
    'assignment_id', 'card_id', 'state', 'assignee_ref', 'assigned_by',
    'assigned_at', 'ack_deadline', 'acknowledged_at', 'acknowledged_by',
    'escalated_at', 'updated_at')
_CARD_FIELDS = ('card_id', 'base', 'resolve', 'protect', 'overlay',
                'prior_terminal', 'stale_pending')
_PAGE_FIELDS = ('page_id', 'subject_kind', 'subject_id', 'card_id',
                'contact_ref', 'channel', 'sent_at', 'ack_deadline',
                'stale_sealed_at', 'acked_at', 'acked_by')


def _record(fields, row):
    return {name: value.isoformat() if hasattr(value, 'isoformat')
            else str(value) if name.endswith('_id') and value is not None
            else value for name, value in zip(fields, row)}


def _resolve_after(cur, tenant_id, card):
    """The existing acknowledge() catch-up, including its source distinction.

    The card's UPDATE lock blocks new work orders through their FK. Existing
    work-order transitions either lock the card first (record_poll) or finish
    without a card lock; sharing these rows therefore introduces no upgrade.
    Closure staging has no card FK and is atomic with its work-order move.
    """
    if card['base'] != 'active' or card['resolve'] != 'owner_assigned':
        return card['resolve'], None
    cur.execute('SELECT wo_id, state, created_at FROM spine.work_orders '
                'WHERE tenant_id = %s AND card_id = %s '
                'ORDER BY created_at DESC, wo_id FOR SHARE',
                (tenant_id, card['card_id']))
    rows = cur.fetchall()
    # The store orders by created_at only. An ambiguous latest row cannot
    # honestly promise one specific resulting state in the review.
    if len(rows) > 1 and rows[0][2] == rows[1][2]:
        raise ValueError(REVIEW_REFUSED)
    if not rows:
        return 'acknowledged', None
    wo_id, state, created_at = rows[0]
    closed_by = None
    if state == 'closed':
        cur.execute("SELECT payload->'_actor'->>'ref' "
                    'FROM spine.event_staging WHERE tenant_id = %s AND card_id = %s '
                    "AND literal = 'workorder.closed' "
                    "AND (payload->>'wo_id')::uuid = %s "
                    'ORDER BY created_at DESC, staging_seq DESC LIMIT 1 FOR SHARE',
                    (tenant_id, card['card_id'], wo_id))
        sealed = cur.fetchone()
        closed_by = sealed[0] if sealed else None
    result = ('work_done' if closed_by == 'workorder.record_poll' else
              'in_progress' if state == 'status_synced' else 'acknowledged')
    return result, {'wo_id': str(wo_id), 'state': state,
                    'created_at': created_at.isoformat(), 'closed_by': closed_by}


def locked_dispatch_review(cur, *, tenant_id, target_id, act, actor,
                           proposal, review_key, reauthorize):
    """Lock target first, then directory rows in UUID order, then campus.

    Assignment operations take the card's strongest lock first, before the
    exact named and current assignment rows. All existing assignment stores
    acquire the card first; internal APIs and their CAS remain unchanged.
    """
    assert_session_tenant(cur, tenant_id)
    target = dict(page=None, card=None, assignment=None, assignee=None,
                  resolve_after=None)
    hidden = {}
    if act == 'page_ack':
        cur.execute(f"SELECT {', '.join(_PAGE_FIELDS)} FROM spine.pages "
                    'WHERE tenant_id = %s AND page_id = %s FOR UPDATE',
                    (tenant_id, target_id))
        row = cur.fetchone()
        if row is None:
            raise LookupError('page')
        target['page'] = _record(_PAGE_FIELDS, row)
        if target['page']['acked_at'] is not None:
            raise ValueError(
                f'no UNACKED page {target_id!r} in this campus — it may '
                'be already acknowledged, or not exist. Nothing was written')
    else:
        card_id = target_id
        if act != 'assign':
            cur.execute('SELECT card_id FROM spine.assignment_states '
                        'WHERE tenant_id = %s AND assignment_id = %s',
                        (tenant_id, target_id))
            initial = cur.fetchone()
            if initial is None:
                raise LookupError('assignment')
            card_id = str(initial[0])
        cur.execute(f"SELECT {', '.join(_CARD_FIELDS)} FROM spine.cards "
                    'WHERE tenant_id = %s AND card_id = %s FOR UPDATE',
                    (tenant_id, card_id))
        card = cur.fetchone()
        if card is None:
            raise LookupError('card' if act == 'assign' else 'assignment')
        target['card'] = _record(_CARD_FIELDS, card)
        _refuse_a_terminal_card(cur, tenant_id, card_id, act, lock='FOR UPDATE')
        cur.execute(f"SELECT {', '.join(_ASSIGNMENT_FIELDS)} "
                    'FROM spine.assignment_states WHERE tenant_id = %s AND card_id = %s '
                    'ORDER BY assignment_id FOR UPDATE', (tenant_id, card_id))
        rows = [_record(_ASSIGNMENT_FIELDS, row) for row in cur.fetchall()]
        active = [row for row in rows if row['state'] != 'reassigned']
        hidden['active_assignments'] = active
        if act == 'assign':
            if any(row['state'] in ('assigned', 'assignee_acknowledged') for row in active):
                raise ValueError(_ALREADY_ASSIGNED)
            if len(active) > 1:
                raise ValueError(REVIEW_REFUSED)
            target['assignment'] = active[0] if active else None
        else:
            named = next((row for row in rows if row['assignment_id'] == target_id), None)
            if named is None:
                raise ValueError(REVIEW_REFUSED)
            target['assignment'] = named
            if named['state'] == 'reassigned':
                raise ValueError(HISTORY_REFUSED)
            if act == 'assignment_ack' and named['assignee_ref'] != actor['handle']:
                raise PermissionError(OWN_ACK_REFUSED)
            if named['state'] != 'assigned':
                if act == 'reassign' and named['state'] == 'assignee_acknowledged':
                    raise ValueError(
                        "this assignment was ACKNOWLEDGED — the assignee said 'I have it' "
                        'and the work clock is running. Taking work off a person who is '
                        'working it is a different decision than redirecting an unanswered '
                        'hand-off, and this edge does not make it')
                _refuse_the_missing_ack(cur, tenant_id, card_id, act)
            if len(active) != 1 or active[0]['assignment_id'] != target_id:
                raise ValueError(REVIEW_REFUSED)
        if target['assignment'] is not None:
            target['assignment'] = {
                key: target['assignment'][key] for key in
                ('assignment_id', 'card_id', 'assignee_ref', 'assigned_at', 'ack_deadline', 'state')}
        if act == 'assignment_ack':
            target['resolve_after'], hidden['work_order'] = _resolve_after(
                cur, tenant_id, target['card'])
        else:
            target['resolve_after'] = target['card']['resolve']

    # Lock even a disabled actor row before the callback: reauthentication
    # then gives the session guard's flat 401 after every possible wait.
    proposed_ref = proposal.get('assignee_ref')
    cur.execute('SELECT operator_id, handle, display_name, active '
                'FROM spine.operators WHERE tenant_id = %s '
                'AND (operator_id = %s OR handle = %s) '
                'ORDER BY operator_id FOR SHARE',
                (tenant_id, actor['operator_id'], proposed_ref))
    seats = cur.fetchall()
    cur.execute('SELECT display_name FROM spine.tenants WHERE tenant_id = %s FOR SHARE',
                (tenant_id,))
    campus = cur.fetchone()
    fresh_actor, review_key = reauthorize()
    current = next((row for row in seats if str(row[0]) == actor['operator_id']), None)
    if current is None or campus is None or not current[3]:
        raise ValueError(REVIEW_REFUSED)
    locked_actor = dict(operator_id=str(current[0]), handle=current[1],
        display_name=current[2], tenant_id=tenant_id,
        seat=f'{campus[0]} · {current[2]}')
    if actor != locked_actor or fresh_actor != locked_actor:
        raise ValueError(REVIEW_REFUSED)
    if proposed_ref is not None:
        _require_operator_exists(cur, tenant_id, proposed_ref)
        proposed = next((row for row in seats if row[1] == proposed_ref), None)
        if proposed is None or not proposed[3]:
            raise ValueError(REVIEW_REFUSED)
        target['assignee'] = dict(handle=proposed[1], active=proposed[3])
        hidden['assignee_operator_id'] = str(proposed[0])
    if not isinstance(review_key, bytes) or not review_key:
        raise ValueError('A dispatch review requires its server binding key.')
    review = dict(act=act, target=target, actor=locked_actor, proposal=proposal)
    canonical = json.dumps(dict(review=review, hidden=hidden), sort_keys=True,
        separators=(',', ':'), ensure_ascii=True, allow_nan=False).encode()
    return dict(review, commitment=hmac.new(review_key, _DOMAIN + canonical,
                                            hashlib.sha256).hexdigest())


def verify_dispatch_review(current, commitment):
    if (not isinstance(commitment, str) or len(commitment) != 64
            or any(c not in '0123456789abcdef' for c in commitment)
            or not hmac.compare_digest(current['commitment'], commitment)):
        raise ValueError(REVIEW_REFUSED)
