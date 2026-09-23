"""Bounded fictional publication, independent of RAM terminal reconciliation.

Durable observation-minus-publication rows remain the only work list. The local
cursor schedules fair visits; it neither consumes evidence nor authorizes any
card transition, health sample, wire call, human notification or delivery claim.
"""
from dataclasses import dataclass, field
import threading
import time
from uuid import UUID

import psycopg
import inference_attention_evidence as evidence
import inference_attempt_store as attempts
from inference_dispatch_composition import _DeadlineConnection, _remaining
from packages.spine.tenancy import tenant_transaction

SWEEP_SECONDS = 5.0
PAGE_SIZE = 32


@dataclass(slots=True, repr=False)
class PublicationRecovery:
    _lock: object = field(default_factory=threading.Lock, init=False, repr=False)
    _binding: tuple[UUID, UUID] | None = field(default=None, init=False)
    _after: evidence.ObservationCursor | None = field(default=None, init=False)
    _upper: evidence.ObservationCursor | None = field(default=None, init=False)
    _connection: object = field(default=None, init=False, repr=False)
    _cleanup_error: str | None = field(default=None, init=False)


def _kind(exc):
    value = type(exc).__name__
    return value if len(value) <= 80 and value.isascii() and value.replace('_', '').isalnum() else 'Exception'


def _refused(exc):
    return (isinstance(exc, (evidence.EvidenceUnavailable, attempts.AttemptUnavailable))
        or isinstance(exc, psycopg.Error) and exc.sqlstate in ('PIQ01', '42501'))


def _close_owned(state, *, primary=None):
    conn = state._connection
    if conn is None:
        return
    try:
        conn.close()
        if not conn.closed:
            raise RuntimeError('Owned publication connection closure is unconfirmed.')
    except BaseException as exc:
        state._cleanup_error = _kind(exc)
        # Preserve the first actual process-control object through cleanup.
        if primary is None or isinstance(primary, Exception):
            raise
    finally:
        if conn.closed:
            state._connection = None


def _owned(state, *, dsn, tenant_id, deadline, operation, visiting=None):
    _remaining(deadline)
    if state._connection is not None:
        raise RuntimeError('Owned publication cleanup is unresolved.')
    primary = None
    try:
        state._connection = _DeadlineConnection.open(dsn, deadline)
        with tenant_transaction(state._connection, tenant_id=str(tenant_id)):
            result = operation(state._connection)
        _remaining(deadline)
        return result
    except BaseException as exc:
        primary = exc
        raise
    finally:
        # The first owner attempt began after the deadline check above. Advance
        # even after a refusal/unknown write; never to an unvisited page tail.
        if visiting is not None:
            state._after = visiting
        _close_owned(state, primary=primary)


def _visit(state, key, *, dsn, tenant_id, deadline):
    def read(conn):
        return evidence.read_fictional_publication(conn, tenant_id=tenant_id,
            observation_id=key.observation_id)

    def write(conn):
        return evidence.publish_fictional_observation(conn, tenant_id=tenant_id,
            observation_id=key.observation_id)

    def issue(status, phase, exc):
        return {'observation_id': str(key.observation_id), 'status': status,
                'phase': phase, 'error_kind': _kind(exc)}

    try:
        existing = _owned(state, dsn=dsn, tenant_id=tenant_id, deadline=deadline,
            operation=read, visiting=key)
    except Exception as exc:
        return issue('refused' if _refused(exc) else 'unavailable', 'read', exc)
    if existing is not None:
        return {'observation_id': str(key.observation_id), 'status': 'already_published'}
    try:
        _owned(state, dsn=dsn, tenant_id=tenant_id, deadline=deadline, operation=write)
        return {'observation_id': str(key.observation_id), 'status': 'published'}
    except Exception as exc:
        # Never replace an unknown publication with another identity. A fresh
        # same-ID read may establish an already committed association.
        failure = issue('refused' if _refused(exc) else 'publication_unconfirmed', 'write', exc)
    if state._connection is not None or time.monotonic() >= deadline:
        return failure
    try:
        existing = _owned(state, dsn=dsn, tenant_id=tenant_id, deadline=deadline, operation=read)
    except Exception as exc:
        return issue('publication_unconfirmed', 'final_read', exc)
    if existing is not None:
        return {'observation_id': str(key.observation_id), 'status': 'confirmed_after_uncertainty'}
    return failure


def sweep_fictional_publications(state, *, persistence_dsn, tenant_id, scope_id):
    """One finite sweep; each database unit owns only its own connection.

    Snapshot/end statuses describe this bounded scan, never enduring zero debt.
    There is no injected clock/connection/function seam and no background worker.
    """
    started = time.monotonic()
    deadline = started + SWEEP_SECONDS
    result = {'status': 'unavailable', 'visited': 0, 'confirmed': 0,
              'wrapped': False, 'items': [], 'cleanup': 'confirmed'}
    if type(state) is not PublicationRecovery or type(tenant_id) is not UUID or type(scope_id) is not UUID:
        result['status'] = 'configuration_refused'
        return result
    if not state._lock.acquire(blocking=False):
        result['status'] = 'busy'
        result['cleanup'] = 'owned_by_active_sweep'
        return result
    try:
        if state._binding is not None and state._binding != (tenant_id, scope_id):
            result['status'] = 'configuration_refused'
            return result
        state._binding = (tenant_id, scope_id)
        state._cleanup_error = None
        # Only this state owns this connection. Retry mandatory local close
        # before any new database owner; never touch another sweep's connection.
        try:
            _close_owned(state)
        except Exception as exc:
            result.update(status='cleanup_unconfirmed', error_kind=_kind(exc))
            return result

        def upper(conn):
            return evidence.upper_unpublished_fictional_observation(conn,
                tenant_id=tenant_id, scope_id=scope_id)

        def page(conn):
            return evidence.page_unpublished_fictional_observations(conn,
                tenant_id=tenant_id, scope_id=scope_id, after=state._after,
                upper=state._upper, limit=PAGE_SIZE)

        def reset_cycle():
            state._after = None
            state._upper = None

        # An interrupted final item may already have advanced to the upper
        # bound. Retrying its exact cleanup above precedes beginning any cycle.
        if state._upper is not None and state._after is not None and state._after >= state._upper:
            reset_cycle()
            result['wrapped'] = True

        # At most two page scans, one nonempty page and 32 visits. Capture the
        # actual upper key once per finite cycle, under its own scope owner.
        # Empty continuation can reset and start one fresh cycle in this same
        # budget. Higher arrivals never extend the old upper key.
        for scan in range(2):
            if time.monotonic() >= deadline:
                result['status'] = 'budget_exhausted'
                return result
            try:
                if state._upper is None:
                    state._upper = _owned(state, dsn=persistence_dsn, tenant_id=tenant_id,
                        deadline=deadline, operation=upper)
                    if state._upper is None:
                        reset_cycle()
                        result['status'] = 'empty_at_scan'
                        return result
                keys = _owned(state, dsn=persistence_dsn, tenant_id=tenant_id,
                    deadline=deadline, operation=page)
            except Exception as exc:
                result.update(status='scan_unavailable', error_kind=_kind(exc))
                return result
            if keys:
                break
            reset_cycle()
            result['wrapped'] = True
        if not keys:
            result['status'] = 'empty_at_scan'
            return result
        for key in keys:
            if time.monotonic() >= deadline:
                result['status'] = 'budget_exhausted'
                return result
            item = _visit(state, key, dsn=persistence_dsn, tenant_id=tenant_id, deadline=deadline)
            if state._after is not key:
                # No first owner attempt started: the deadline expired before
                # its entry, so this key and all later ones remain unvisited.
                result['status'] = 'budget_exhausted'
                return result
            result['items'].append(item)
            result['visited'] += 1
            result['confirmed'] += int(item['status'] in
                ('already_published', 'published', 'confirmed_after_uncertainty'))
            if state._connection is not None:
                result['status'] = 'cleanup_unconfirmed'
                return result
        if len(keys) < PAGE_SIZE or state._after >= state._upper:
            reset_cycle()
            result['status'] = 'page_end_observed'
        else:
            result['status'] = 'page_limit'
        return result
    finally:
        # All operation owners attempted their own close before returning or
        # propagating a control. A retained exact connection remains private.
        if state._connection is not None or state._cleanup_error is not None:
            result['cleanup'] = 'unconfirmed'
        result['elapsed_seconds'] = time.monotonic() - started
        state._lock.release()


def cleanup_fictional_publications(state, *, primary=None):
    """Close only this inactive state's retained connection; start no work.

    An existing caller control stays primary through _close_owned. The caller
    still owns propagation of that original object (normally a bare raise).
    A new process control propagates; ordinary close failure is safe status.
    This is a fresh custody observation, never a publication/debt conclusion.
    """
    if type(state) is not PublicationRecovery or (primary is not None and not isinstance(primary, BaseException)):
        return {'status': 'configuration_refused', 'cleanup': 'unavailable'}
    if not state._lock.acquire(blocking=False):
        return {'status': 'busy', 'cleanup': 'owned_by_active_sweep'}
    try:
        state._cleanup_error = None
        try:
            _close_owned(state, primary=primary)
        except Exception:
            # _close_owned recorded only its bounded class and retained the
            # exact connection unless the actual closed property confirmed it.
            pass
        retained = state._connection is not None
        failed = retained or state._cleanup_error is not None
        result = {'status': 'cleanup_unconfirmed' if failed else 'cleanup_confirmed',
                  'cleanup': 'unconfirmed' if failed else 'confirmed',
                  'connection_retained': retained}
        if state._cleanup_error is not None:
            result['error_kind'] = state._cleanup_error
        return result
    finally:
        state._lock.release()
