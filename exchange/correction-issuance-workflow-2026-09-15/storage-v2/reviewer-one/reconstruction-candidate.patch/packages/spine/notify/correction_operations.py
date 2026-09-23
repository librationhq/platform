"""Internal durable issuance association; this module grants no record access.

Callers own one READ COMMITTED transaction, current record authorization and
the operation lock. No result here is a public response or historical content
permission. Raw correction input stays solely in the existing staging store.
"""
from uuid import UUID

from psycopg.pq import TransactionStatus

from packages.spine.correction_origin import FIELDS, source_context
from packages.spine.tenancy import assert_session_tenant

COLUMNS = ('tenant_id', 'operation_id', 'operator_id', 'card_id', 'staging_id',
           'issued_by', 'created_at', *FIELDS)


def _transaction(cur, tenant_id):
    if cur.connection.info.transaction_status != TransactionStatus.INTRANS:
        raise ValueError('Correction operations require an owned transaction.')
    assert_session_tenant(cur, tenant_id)
    cur.execute("SELECT current_setting('transaction_isolation')")
    if cur.fetchone()[0] != 'read committed':
        raise ValueError('Correction operations require READ COMMITTED.')


def lock_operation(cur, *, tenant_id, operation_id):
    """Serialize the absent key too; exact UUID identity, not public spelling.

    Acquire this before source/actor/parent locks. An existing record means
    recovery of that operation; unavailable evidence never means issue again.
    """
    _transaction(cur, tenant_id)
    tenant, operation = str(UUID(str(tenant_id))), str(UUID(str(operation_id)))
    cur.execute('SELECT pg_advisory_xact_lock(hashtextextended(%s,0))',
                (f'correction-operation:v1:{tenant}:{operation}',))
    cur.execute(f'SELECT {",".join(COLUMNS)} FROM spine.correction_issuance_operations '
                'WHERE tenant_id=%s AND operation_id=%s', (tenant, operation))
    row = cur.fetchone()
    return dict(zip(COLUMNS, row)) if row else None


def capture_source(cur, *, tenant_id, card_id, notice_id):
    """Capture only the current actual relation, or explicit unavailability.

    The caller must authorize this source before calling and reauthorize after
    all waits. Take this known notice lock before staging/actor/parent locks.
    It protects the pointer while source_context validates the immutable
    signed artifact and actual snapshot. It does not infer a past approval.
    """
    _transaction(cur, tenant_id)
    captured = dict.fromkeys(FIELDS)
    if notice_id is None:
        return captured
    notice_id = str(UUID(str(notice_id)))
    captured['source_notice_id'] = notice_id
    cur.execute('SELECT audience_idx,approval_id,harm_correction FROM spine.notices '
                'WHERE tenant_id=%s AND card_id=%s AND notice_id=%s FOR SHARE',
                (tenant_id, card_id, notice_id))
    notice = cur.fetchone()
    if notice is None:
        raise ValueError('The correction source notice is unavailable on this card.')
    if notice[1] is None:
        return captured
    try:
        snapshot, context = source_context(cur, tenant_id=tenant_id, card_id=card_id,
                                           approval_id=notice[1])
    except ValueError:
        return captured
    cur.execute('SELECT 1 FROM spine.audiences WHERE tenant_id=%s AND card_id=%s '
                'AND audience_idx=%s', (tenant_id, card_id, notice[0]))
    if cur.fetchone() is None or context[3] != notice[2]:
        return captured
    return dict(source_notice_id=notice_id, source_approval_id=str(notice[1]),
                source_snapshot_id=snapshot, source_audience_idx=notice[0])


def record_operation(cur, *, tenant_id, operation_id, operator_id, staged, captured):
    """Associate the producer's actual returned row in the caller's transaction.

    This is a persistence primitive, not review/final authorization. The caller
    must compare the complete prepared input with the actual staged payload
    before using this primitive and must propagate failures to outer rollback.
    """
    _transaction(cur, tenant_id)
    if UUID(str(staged.tenant_id)) != UUID(str(tenant_id)) or set(captured) != set(FIELDS):
        raise ValueError('The correction operation does not match its actual source.')
    actor = staged.binding.actor
    if not isinstance(actor, dict) or set(actor) != {'type', 'ref'} or actor['type'] != 'human':
        raise ValueError('The correction operation requires its actual human author.')
    expected = (UUID(str(tenant_id)), UUID(str(operation_id)), UUID(str(operator_id)),
                UUID(str(staged.binding.card_id)), UUID(str(staged.binding.staging_id)), actor['ref'])
    values = (*expected, *(captured[key] for key in FIELDS))
    names = (*COLUMNS[:6], *FIELDS)
    cur.execute(f'INSERT INTO spine.correction_issuance_operations ({",".join(names)}) '
                f'VALUES ({",".join(["%s"]*len(names))}) RETURNING {",".join(COLUMNS)}', values)
    row = cur.fetchone()
    wanted = tuple(UUID(str(captured[key])) if captured[key] is not None else None for key in FIELDS[:3])
    if row is None or row[:6] != expected or row[7:] != (*wanted, captured[FIELDS[3]]):
        raise ValueError('The correction operation did not return its exact association.')
    return dict(zip(COLUMNS, row))
