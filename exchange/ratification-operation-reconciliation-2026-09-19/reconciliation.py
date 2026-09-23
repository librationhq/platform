"""Protected internal exact-operation read; never permission to read or restage.

The caller must authenticate and authorize this operator/card now, enter the
clean typed owner and security admission BEFORE identity/authority/card locks,
and keep those current authority locks until its enclosing unit completes.
This module checks the mechanical owner/fence and takes card/source read locks;
it cannot establish a role, shield clearance, confirmation or authorization.
"""
from appeal_security_fence import enter_security_admission, SourceFenceStateError
from packages.spine.tenancy import assert_tenant_transaction
from packages.spine.store.fold_receipts import FoldBinding, resolve_fold_receipt
from ratification_review_binding import authenticate_operation, verify_record, BindingRefused


def _raw_parts(payload):
    """Separate only a validated transport actor; preserve the complete body."""
    if type(payload) is not dict:
        raise BindingRefused('Ratification binding refused.')
    actor = payload.get('_actor')
    if (type(actor) is not dict or set(actor) != {'type', 'ref'}
            or type(actor['type']) is not str or actor['type'] != 'human'
            or type(actor['ref']) is not str):
        raise BindingRefused('Ratification binding refused.')
    return actor, {key: value for key, value in payload.items() if key != '_actor'}


def reconcile_operation(conn, *, envelope, context, proposal, review_key):
    """Read one authenticated operation inside the caller's current authority.

    Invalid envelope/request correspondence raises BindingRefused before data
    reads. Missing/unprovable evidence returns only ``unavailable``. Exact
    pending/sealed/quarantined receipts retain the existing resolver's shape.
    ``absent`` means this tenant's positively covered coherent absence only,
    while this owner holds admission. It is not global UUID availability, a
    grant, fresh-review validation, other-history eligibility, permission to
    insert, or no-effects proof.
    The caller must never replace an uncertain operation with a new identity.

    No write, nested commit, chain-state lock, source discharge or policy occurs.
    SQL/owner failures propagate; they must not masquerade as absence.
    """
    binding = authenticate_operation(envelope, context=context, proposal=proposal,
                                     review_key=review_key)
    tenant, card, operation = binding.tenant_id, binding.card_id, binding.operation_id
    unavailable = {'status': 'unavailable'}
    with conn.cursor() as cur:
        assert_tenant_transaction(cur, str(tenant))
        cur.execute('SELECT spine.case_source_fence_mode(%s::uuid)', (tenant,))
        if cur.fetchone()[0] != 'admission':
            raise SourceFenceStateError('Reconciliation requires prior security admission.')
    # Check mode first: never silently enter X after a caller's identity locks.
    # Reentry performs the real lock operation; a marker is not lock evidence.
    enter_security_admission(conn, tenant_id=tenant)
    with conn.cursor() as cur:
        cur.execute('SELECT card_id FROM spine.cards WHERE tenant_id=%s AND card_id=%s '
                    'FOR UPDATE', (tenant, card))
        if cur.fetchone() is None:
            return unavailable
        # Metadata before content. This lock freezes pending publication/edit/
        # deletion. READ COMMITTED returns current row values after a wait.
        cur.execute('SELECT staging_id,card_id,literal,folded FROM spine.event_staging '
                    'WHERE tenant_id=%s AND staging_id=%s FOR SHARE', (tenant, operation))
        raw = cur.fetchone()
        # A fresh statement follows any raw-row wait. Outcomes/witnesses are
        # immutable. X keeps coverage stable and excludes supported new claims.
        cur.execute(
            'SELECT f.ratification_capture_complete,w.staging_id,w.card_id,w.literal,'
            'o.staging_id,o.event_id,o.quarantine_id,s.staging_id '
            'FROM spine.case_security_fences f '
            'LEFT JOIN spine.ratification_staging_sources w '
            'ON w.tenant_id=f.tenant_id AND w.staging_id=%s '
            'LEFT JOIN spine.event_staging_outcomes o '
            'ON o.tenant_id=f.tenant_id AND o.staging_id=%s '
            'LEFT JOIN spine.event_staging s '
            'ON s.tenant_id=f.tenant_id AND s.staging_id=%s '
            'WHERE f.tenant_id=%s', (operation, operation, operation, tenant))
        observed = cur.fetchone()
        if observed is None:
            return unavailable
        covered, witness, witness_card, witness_literal, outcome, event, quarantine, raw_now = observed
        if witness is None:
            if covered is True and raw is None and raw_now is None and outcome is None:
                return {'status': 'absent'}
            return unavailable
        if witness != operation or witness_card != card or witness_literal != binding.literal:
            return unavailable
        if quarantine is not None:
            # Same raw -> quarantine order as the publisher. A deletion/edit
            # already in progress finishes first; unavailable remains truthful.
            cur.execute('SELECT quarantine_id FROM spine.staging_quarantine '
                        'WHERE tenant_id=%s AND quarantine_id=%s AND fold_staging_id=%s '
                        'FOR SHARE', (tenant, quarantine, operation))
            if cur.fetchone() is None:
                return unavailable
        receipt = resolve_fold_receipt(conn, tenant_id=str(tenant), binding=FoldBinding(
            staging_id=str(operation), card_id=str(card), literal=binding.literal,
            actor={'type': 'human', 'ref': binding.actor_ref}))
        status = receipt['status']
        if status == 'pending':
            if raw is None or raw != (operation, card, binding.literal, False) or outcome is not None:
                return unavailable
            cur.execute('SELECT payload FROM spine.event_staging '
                        'WHERE tenant_id=%s AND staging_id=%s', (tenant, operation))
            record = cur.fetchone()
            if record is None:
                return unavailable
            raw_payload = record[0]
        elif status == 'sealed':
            if event is None or quarantine is not None or receipt.get('event_id') != str(event):
                return unavailable
            cur.execute('SELECT card_id,literal,actor_type,actor_ref,payload '
                        'FROM spine.events WHERE tenant_id=%s AND event_id=%s '
                        'AND fold_staging_id=%s', (tenant, event, operation))
            record = cur.fetchone()
            if record is None:
                return unavailable
            actual_card, literal, actor_type, actor_ref, body = record
        elif status == 'quarantined':
            if quarantine is None or event is not None or receipt.get('quarantine_id') != str(quarantine):
                return unavailable
            cur.execute('SELECT staging_row,fold_binding_available FROM spine.staging_quarantine '
                        'WHERE tenant_id=%s AND quarantine_id=%s AND fold_staging_id=%s',
                        (tenant, quarantine, operation))
            record = cur.fetchone()
            if record is None or record[1] is not True:
                return unavailable
            source = record[0]
            if (type(source) is not dict or set(source) != {'staging_id','card_id','literal','payload'}
                    or source['staging_id'] != str(operation) or source['card_id'] != str(card)
                    or source['literal'] != binding.literal):
                return unavailable
            raw_payload = source['payload']
        else:
            return unavailable
        try:
            if status in ('pending', 'quarantined'):
                actor, body = _raw_parts(raw_payload)
                actual_card, literal = card, binding.literal
                actor_type, actor_ref = actor['type'], actor['ref']
            verify_record(envelope, context=context, proposal=proposal,
                staging_id=operation, tenant_id=tenant, card_id=actual_card, literal=literal,
                actor_type=actor_type, actor_ref=actor_ref, payload=body, review_key=review_key)
        except BindingRefused:
            return unavailable
        return receipt
