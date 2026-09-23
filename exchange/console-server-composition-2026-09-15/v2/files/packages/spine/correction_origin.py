"""Captured same-card correction origin; no inferred historical or merge mapping."""
from uuid import UUID

from packages.spine.approval_lock import lock_lineage
from packages.spine.reasons import has_visible_character
from packages.spine.terminal_holds import lock_hold_cards
from packages.spine.tenancy import assert_session_tenant

FORMAT = 'notice-rendering-artifact/correction-origin-v1'
FIELDS = ('source_notice_id', 'source_approval_id', 'source_snapshot_id', 'source_audience_idx')
COLUMNS = ','.join('correction_' + name for name in FIELDS)


def origin(values):
    """Canonical typed values, with no boolean/index or JSON string coercion."""
    if not isinstance(values, dict) or set(values) != set(FIELDS):
        raise ValueError('A correction requires its complete captured source origin.')
    result = {}
    for key in FIELDS[:3]:
        value = values[key]
        if not isinstance(value, (str, UUID)):
            raise ValueError('A correction source identity must be a UUID.')
        try:
            result[key] = str(UUID(str(value)))
        except ValueError:
            raise ValueError('A correction source identity must be a UUID.') from None
    index = values[FIELDS[3]]
    if type(index) is not int or not -(2**31) <= index < 2**31:
        raise ValueError('A correction source index must be a signed SQL integer.')
    result[FIELDS[3]] = index
    return result


def lock_lineages(cur, tenant_id, card_id):
    for corrective in (False, True):
        lock_lineage(cur, tenant_id=tenant_id, card_id=card_id,
                     harm_correction=corrective)


def locked_source(cur, *, tenant_id, card_id, notice_id):
    """Supported order: both lineages, source notice, source audience, parent.

    A caller must not enter holding a contested child/parent out of this order.
    Direct SQL that prelocks those rows in another order can still deadlock.
    """
    assert_session_tenant(cur, tenant_id)
    lock_lineages(cur, tenant_id, card_id)
    cur.execute('SELECT audience_idx,approval_id,state,harm_correction '
                'FROM spine.notices WHERE tenant_id=%s AND card_id=%s AND notice_id=%s '
                'FOR UPDATE', (tenant_id, card_id, notice_id))
    notice = cur.fetchone()
    if notice is None:
        raise ValueError('The correction source notice is unavailable on this card.')
    cur.execute('SELECT status,discharged_by,discharge_reason FROM spine.audiences '
                'WHERE tenant_id=%s AND card_id=%s AND audience_idx=%s FOR UPDATE',
                (tenant_id, card_id, notice[0]))
    audience = cur.fetchone()
    if audience is None:
        raise ValueError('The correction source obligation is unavailable on this card.')
    try:
        parent = lock_hold_cards(cur, tenant_id=tenant_id, card_ids=[card_id])[str(UUID(str(card_id)))]
    except LookupError:
        raise ValueError('The correction card is unavailable.') from None
    return notice, audience, parent


def source_context(cur, *, tenant_id, card_id, approval_id):
    cur.execute('SELECT artifact,rendering_hash FROM spine.approvals WHERE tenant_id=%s '
                'AND card_id=%s AND approval_id=%s', (tenant_id, card_id, approval_id))
    row = cur.fetchone()
    if row is None or not isinstance(row[0], dict):
        raise ValueError('The correction source approval is unavailable.')
    from packages.spine.notify.compose import artifact_hash
    try:
        matches = artifact_hash(row[0]) == bytes(row[1])
    except (ValueError, TypeError, KeyError, AttributeError):
        matches = False
    if not matches:
        raise ValueError('The correction source artifact does not match its approved hash.')
    value = row[0].get('snapshot_id')
    if not isinstance(value, str):
        raise ValueError('The correction source approval has no typed snapshot identity.')
    try:
        snapshot_id = str(UUID(value))
    except ValueError:
        raise ValueError('The correction source approval has no typed snapshot identity.') from None
    cur.execute('SELECT graph_release_ref,criteria_version,threshold_versions,harm_correction '
                'FROM spine.impact_snapshots WHERE tenant_id=%s AND card_id=%s AND snapshot_id=%s',
                (tenant_id, card_id, snapshot_id))
    context = cur.fetchone()
    if context is None:
        raise ValueError('The correction source snapshot is unavailable on this card.')
    return snapshot_id, context


def read_captured(cur, *, tenant_id, card_id, snapshot_id):
    cur.execute(f'SELECT {COLUMNS},graph_release_ref,criteria_version,threshold_versions '
                'FROM spine.impact_snapshots WHERE tenant_id=%s AND card_id=%s '
                'AND snapshot_id=%s AND harm_correction', (tenant_id, card_id, snapshot_id))
    row = cur.fetchone()
    if row is None or any(value is None for value in row[:4]):
        raise ValueError('This correction snapshot has no complete captured origin. '
                         'Create a fresh correction assessment against its exact source notice.')
    return origin(dict(zip(FIELDS, row[:4]))), row[4:]


def _withdrawal_matches(cur, tenant_id, card_id, notice_id, approval_id):
    # Fold moves the staged event to events in one transaction. Read both in
    # one snapshot; neither a null pointer nor a matching count is provenance.
    cur.execute("SELECT payload,actor_type,actor_ref FROM spine.events WHERE tenant_id=%s AND card_id=%s "
                "AND literal='notice.withdrawn' UNION ALL SELECT payload,payload#>>'{_actor,type}', "
                "payload#>>'{_actor,ref}' FROM spine.event_staging "
                "WHERE tenant_id=%s AND card_id=%s AND literal='notice.withdrawn'",
                (tenant_id, card_id, tenant_id, card_id))
    candidates = []
    for payload, actor_type, actor_ref in cur.fetchall():
        if not isinstance(payload, dict) or payload.get('from_state') != 'approved':
            continue
        try:
            same_notice = UUID(str(payload.get('notice_id'))) == UUID(str(notice_id))
        except (ValueError, TypeError):
            continue
        if not same_notice:
            continue
        if (actor_type != 'human' or not isinstance(actor_ref, str)
                or not has_visible_character(actor_ref) or payload.get('actor_ref') != actor_ref
                or not isinstance(payload.get('reason'), str)
                or not has_visible_character(payload['reason'])):
            return False
        try:
            candidates.append(UUID(str(payload.get('superseded_approval_id'))))
        except (ValueError, TypeError):
            return False
    return bool(candidates) and all(value == UUID(str(approval_id)) for value in candidates)


def validate_captured(cur, *, tenant_id, card_id, captured, context, notice):
    if notice[0] != captured['source_audience_idx']:
        raise ValueError('The correction source obligation mapping changed.')
    snapshot_id, source = source_context(cur, tenant_id=tenant_id, card_id=card_id,
                                        approval_id=captured['source_approval_id'])
    if snapshot_id != captured['source_snapshot_id'] or tuple(context) != source[:3]:
        raise ValueError('The correction snapshot does not match its captured source context.')
    if notice[3] != source[3]:
        raise ValueError('The correction source lineage changed.')
    if notice[1] is not None:
        if UUID(str(notice[1])) != UUID(captured['source_approval_id']):
            raise ValueError('The correction source now carries a different approval.')
    elif notice[2] != 'withdrawn' or not _withdrawal_matches(cur, tenant_id, card_id,
            captured['source_notice_id'], captured['source_approval_id']):
        raise ValueError('The captured source approval has no matching approved-side withdrawal.')


def artifact_origin(value):
    if not isinstance(value, dict) or set(value) != set(FIELDS) | {'anchor_card_id', 'anchor_audience_idx'}:
        raise ValueError('A correction artifact requires its exact origin and target anchor.')
    result = origin({key: value[key] for key in FIELDS})
    anchor = origin({**result, 'source_notice_id': value['anchor_card_id'],
                     'source_audience_idx': value['anchor_audience_idx']})
    return {**result, 'anchor_card_id': anchor['source_notice_id'],
            'anchor_audience_idx': anchor['source_audience_idx']}


def validate_event(cur, *, tenant_id, card_id, event_id, captured, snapshot_id, actor, reason):
    cur.execute('SELECT literal,actor_type,actor_ref,payload FROM spine.events '
                'WHERE tenant_id=%s AND card_id=%s AND event_id=%s', (tenant_id, card_id, event_id))
    row = cur.fetchone()
    if row is None or row[:3] != ('correction.issued', 'human', actor) or not isinstance(row[3], dict):
        raise ValueError('The confession does not match its sealed correcting human.')
    payload = row[3]
    if payload.get('reason') != reason:
        raise ValueError('The confession reason differs from its sealed correction.')
    try:
        matches = UUID(str(payload.get('corrects_notice_id'))) == UUID(captured['source_notice_id'])
    except (ValueError, TypeError):
        matches = False
    harmed = payload.get('harmed_recipients')
    if not matches or not isinstance(harmed, list) or not harmed or any(not isinstance(p, str) for p in harmed):
        raise ValueError('The confession does not match its sealed source and harmed set.')
    from packages.spine.notify.send import _signed_audience
    cur.execute('SELECT inclusion_traces FROM spine.impact_snapshots '
                'WHERE tenant_id=%s AND card_id=%s AND snapshot_id=%s', (tenant_id, card_id, snapshot_id))
    people, _, _ = _signed_audience(cur, tenant_id=tenant_id, traces=cur.fetchone()[0])
    if set(people) != set(harmed):
        raise ValueError('The confession snapshot differs from the sealed correction harmed set.')
