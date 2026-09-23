"""Disabled fictional captured finalization/custody preparation.

Only the existing runtime's exclusive pass/recovery owner calls these functions.
The immutable conclusion and queue basis remain the only durable evidence.
This module creates no provider call, background worker or cancellation power.
"""
from dataclasses import dataclass
from datetime import datetime
import json
import math
import threading
import time
from uuid import UUID, uuid4

from psycopg import pq
from inference_dispatch_composition import _DeadlineConnection
import inference_attention_evidence as evidence
import inference_budget_disposition as budget
from inference_stage_acceptance import require_current_fictional_results
from appeal_security_fence import enter_security_admission
from packages.spine.tenancy import tenant_transaction
from packages.spine.understand import pass_basis
from packages.spine.understand.spend import AccountingUnavailable


class FinalizationUnavailable(ValueError):
    """Outcome/custody unavailable, never a model cause or retry permission."""


def _require(value):
    if not value:
        raise FinalizationUnavailable('Captured finalization is unresolved.')


@dataclass(frozen=True, slots=True, repr=False)
class Request:
    kind: str
    route: str = 'triage_review'
    gated: bool = False
    run_refs: tuple = ()
    build_failed: str | None = None
    clarify_responder_only: bool = False
    served_mismatch: tuple = ()

    def __post_init__(self):
        _require(self.kind in ('budget', 'ordinary') and self.route in ('continue', 'triage_review'))
        _require(type(self.gated) is bool and type(self.clarify_responder_only) is bool)
        _require(type(self.run_refs) is tuple and len(self.run_refs) <= 8
            and all(type(k) is str and k in pass_basis.STEPS and type(v) is UUID for k,v in self.run_refs)
            and self.run_refs == tuple(sorted(dict(self.run_refs).items())))
        _require(self.build_failed is None or type(self.build_failed) is str)
        _require(type(self.served_mismatch) is tuple and len(self.served_mismatch) <= 8
            and all(type(v) is str and v in pass_basis.STEPS for v in self.served_mismatch))
        if self.kind == 'budget':
            _require(not self.run_refs and self.route == 'triage_review' and not self.gated
                and self.build_failed is None and not self.clarify_responder_only and not self.served_mismatch)


@dataclass(repr=False)
class FinalizationOwner:
    handle: pass_basis.PassHandle
    scope_id: UUID
    conclusion_id: UUID
    request: Request
    landing_deadline: float
    landing_seconds: float
    visibility_connection: object = None
    visibility_active_thread: int | None = None
    visibility_status: str = 'not_due'
    visibility_error: str | None = None
    connection: object = None
    writer_birth: tuple | None = None
    active_thread: int | None = None
    phase: str = 'registered'
    status: str = 'unconfirmed'
    error_kind: str | None = None
    intent: tuple | None = None
    basis: evidence.QueueBasis | None = None
    pending: pass_basis.PendingConclusion | None = None
    budget_result: object = None
    owner_exit_acknowledged: bool = False
    previous_conclusion_id: UUID | None = None
    effect_applied: bool = False
    accounting_error: object = None
    # A cleanup/probe connection is also ours. Its uncertain close must not be
    # forgotten merely because the original writer outcome has become known.


def _birth(conn):
    row = conn.execute('SELECT pid,datid,usesysid,backend_start FROM pg_catalog.pg_stat_activity '
        'WHERE pid=pg_catalog.pg_backend_pid()').fetchone()
    _require(row is not None and all(type(v) is int and v > 0 for v in row[:3])
        and type(row[3]) is datetime and row[3].utcoffset() is not None)
    return tuple(row)


def _preferred(primary, secondary):
    return secondary if primary is None or (isinstance(primary, Exception)
        and not isinstance(secondary, Exception)) else primary


def _close_slot(owner, field, primary=None):
    conn = getattr(owner, field)
    if conn is None:
        return
    selected = primary
    error_field = 'visibility_error' if field == 'visibility_connection' else 'error_kind'
    try:
        conn.close()
    except BaseException as exc:
        setattr(owner, error_field, type(exc).__name__)
        selected = _preferred(selected, exc)
    # Status observation is a separate cleanup boundary. Never let it replace
    # the first control, and never clear custody from a failed observation.
    closed = False
    try:
        closed = conn.closed
        _require(closed)
    except BaseException as exc:
        setattr(owner, error_field, type(exc).__name__)
        selected = _preferred(selected, exc)
    if closed:
        setattr(owner, field, None)
    if selected is not None and selected is not primary:
        raise selected


def _close(owner, primary=None):
    _close_slot(owner, 'connection', primary)


def _open(owner, dsn, deadline, *, writer=False):
    _require(owner.connection is None)
    owner.connection = _DeadlineConnection.open(dsn, deadline)
    if writer:
        owner.writer_birth = _birth(owner.connection)
    return owner.connection


def _acknowledged(conn):
    # Do not inspect Transaction.status: psycopg assigns it before the command.
    # A normal tenant-owner return plus a live libpq idle ReadyForQuery state
    # is required. Exceptions or a bad/closed connection are always unknown.
    _require(not conn.closed and conn.pgconn.status == pq.ConnStatus.OK
        and conn.info.transaction_status == pq.TransactionStatus.IDLE)


def _payload(basis, request, route):
    value = {'steps_degraded': list(basis.steps_degraded),
        'gated_at_u1': request.gated if basis.evidenced_gated_at_u1 is None else basis.evidenced_gated_at_u1,
        'needs_operator': route == 'triage_review',
        '_actor': {'type': 'system_job', 'ref': 'understand.pipeline'}}
    if basis.causes:
        value['cause'] = list(basis.causes)
    if request.build_failed:
        value['build_failed'] = request.build_failed
    if request.clarify_responder_only:
        value['clarify_responder_only'] = True
    if request.served_mismatch:
        value['model_served_mismatch'] = sorted(set(request.served_mismatch))
    return value


def _effect(conn, owner):
    h = owner.handle
    if not pass_basis.assert_current_effect(conn, pass_handle=h):
        return False
    row = conn.execute('SELECT base FROM spine.cards WHERE tenant_id=%s AND card_id=%s',
        (h.tenant_id, h.card_id)).fetchone()
    if row is None or row[0] not in ('understanding', 'triage_review'):
        return False
    if owner.intent[2] == 'triage_review' and row[0] == 'understanding':
        changed = conn.execute("UPDATE spine.cards SET base='triage_review' WHERE tenant_id=%s "
            "AND card_id=%s AND base='understanding' RETURNING card_id",
            (h.tenant_id, h.card_id)).fetchone()
        _require(changed == (h.card_id,))
    return True


def _body(conn, owner, *, recovering=False):
    h, r = owner.handle, owner.request
    if r.kind == 'budget':
        # SQL checks an exact committed record before current policy. No live
        # policy call is allowed when reconciling an uncertain previous owner.
        try:
            stopped = budget.record_fictional_budget_stop(conn, pass_handle=h,
                scope_id=owner.scope_id, conclusion_id=owner.conclusion_id)
        except AccountingUnavailable as exc:
            # This typed Python result follows the exact SQL no-write branch;
            # it is not a transport/SQL/COMMIT classification. Preserve the
            # original observation and create only the existing error landing,
            # under a new identity, within this same still-healthy owner.
            owner.accounting_error = exc
            owner.previous_conclusion_id = owner.conclusion_id
            owner.conclusion_id = uuid4()
            r = owner.request = Request('ordinary', build_failed='AccountingUnavailable')
            basis = evidence.read_fictional_pass_queue_basis(conn, pass_handle=h, scope_id=owner.scope_id)
        else:
            owner.budget_result = stopped
            if type(stopped) is budget.BudgetNotStopped:
                if not recovering:
                    return
                # This fresh owner follows proven prior noncommit (or a known
                # never-entered first body). No inference is resumed. Abandon
                # its unused budget ID before the ordinary factual conclusion.
                owner.previous_conclusion_id = owner.conclusion_id
                owner.conclusion_id = uuid4()
                owner.budget_result = None
                r = owner.request = Request('ordinary', build_failed='PassReconciliationRequired')
                basis = evidence.read_fictional_pass_queue_basis(conn, pass_handle=h, scope_id=owner.scope_id)
            else:
                _require(type(stopped) is budget.PendingBudgetStop)
                basis = stopped.basis
    else:
        # Complete global qualification/routing ownership precedes queue locks.
        if r.route == 'continue':
            require_current_fictional_results(conn, pass_handle=h,
                run_refs=dict(r.run_refs), scope_id=owner.scope_id, next_step='effect')
        basis = evidence.read_fictional_pass_queue_basis(conn, pass_handle=h, scope_id=owner.scope_id)
    owner.basis = basis
    refs = dict(basis.runs)
    route = ('triage_review' if r.route == 'triage_review' or basis.causes or basis.steps_degraded
        or basis.unresolved_attempt_ids or basis.evidenced_gated_at_u1 is True else 'continue')
    if route == 'continue':
        _require(tuple(sorted(refs.items())) == r.run_refs and not basis.causes
            and not basis.steps_degraded and not basis.unresolved_attempt_ids
            and basis.evidenced_gated_at_u1 is False)
    payload = _payload(basis, r, route)
    literal = ('understand.pipeline_degraded' if r.kind == 'budget' or basis.causes or basis.steps_degraded
        or basis.unresolved_attempt_ids or r.build_failed else 'understand.pipeline_completed')
    intent = (literal, json.dumps(payload, sort_keys=True, separators=(',', ':')),
        route, tuple(sorted(refs.items())))
    _require(owner.intent is None or owner.intent == intent)
    owner.intent = intent  # before the first ordinary conclusion SQL
    pending = pass_basis.finish_pass(conn, pass_handle=h, run_refs=refs,
        literal=literal, payload=payload, route=route, conclusion_id=owner.conclusion_id)
    if route == 'continue':
        _require(pending.current and pending.source_status == 'current')
    retained = evidence.retain_fictional_pass_queue_basis(conn, pass_handle=h,
        scope_id=owner.scope_id, conclusion_id=owner.conclusion_id)
    _require(retained.basis == basis and retained.recorded_gated_at_u1 == payload['gated_at_u1'])
    owner.effect_applied = _effect(conn, owner)  # same owner; no human/terminal transition
    owner.pending = pending


def _write(owner, *, dsn, deadline, recovering=False):
    _require(owner.active_thread is None and not owner.owner_exit_acknowledged)
    owner.active_thread = threading.get_ident()
    primary = None
    try:
        conn = _open(owner, dsn, deadline, writer=True)
        owner.phase = 'owner_entering'
        with tenant_transaction(conn, tenant_id=str(owner.handle.tenant_id)):
            try:
                enter_security_admission(conn, tenant_id=owner.handle.tenant_id)
                owner.phase = 'body_entered'
                _body(conn, owner, recovering=recovering)
                owner.phase = 'owner_exit_started'  # not a claim that COMMIT was sent
            except BaseException as exc:
                primary = _preferred(primary, exc)  # before actual rollback/owner exit
                raise
        _acknowledged(conn)
        owner.owner_exit_acknowledged = True
        owner.phase = 'owner_exit_acknowledged'
        owner.status = 'not_stopped' if type(owner.budget_result) is budget.BudgetNotStopped else 'committed'
    except BaseException as exc:
        primary = _preferred(primary, exc)
        owner.error_kind = type(exc).__name__
    finally:
        try:
            _close(owner, primary)
        except BaseException as exc:
            primary = _preferred(primary, exc)
        finally:
            owner.active_thread = None
        if primary is not None:
            raise primary


def begin(runtime, *, handle, conclusion_id, request, landing_deadline, landing_seconds):
    _require(type(handle) is pass_basis.PassHandle and type(conclusion_id) is UUID
        and type(request) is Request and type(landing_deadline) in (int, float)
        and math.isfinite(landing_deadline) and type(landing_seconds) in (int, float)
        and math.isfinite(landing_seconds) and landing_seconds > 0)
    with runtime._owner.lock:
        _require(runtime._owner.active and handle.pass_id not in runtime._owner.finalizations)
        owner = FinalizationOwner(handle, runtime.scope_id, conclusion_id, request,
            float(landing_deadline), float(landing_seconds))
        runtime._owner.finalizations[handle.pass_id] = owner
        return owner


def checkpoint_visibility(owner, *, dsn, deadline):
    """One separate short owner; never touches the uncertain writer resource."""
    _require(owner.active_thread is None and owner.visibility_active_thread is None)
    owner.visibility_active_thread = threading.get_ident()
    primary = None
    try:
        _close_slot(owner, 'visibility_connection')
        if time.monotonic() < owner.landing_deadline:
            owner.visibility_status = 'not_due'
            return False
        if time.monotonic() >= deadline:
            if owner.visibility_status not in ('visible', 'excluded'):
                owner.visibility_status = 'deferred'
            return owner.visibility_status == 'visible'
        from packages.spine.understand.pipeline import _land_the_card_owned, _PassState
        conn = owner.visibility_connection = _DeadlineConnection.open(dsn, deadline)
        owner.visibility_status = 'unconfirmed'
        with tenant_transaction(conn, tenant_id=str(owner.handle.tenant_id)):
            try:
                enter_security_admission(conn, tenant_id=owner.handle.tenant_id)
                visible = _land_the_card_owned(conn, str(owner.handle.tenant_id),
                    str(owner.handle.card_id), owner.landing_seconds,
                    state=_PassState(capture_requested=True, handle=owner.handle))
            except BaseException as exc:
                primary = _preferred(primary, exc)
                raise
        _acknowledged(conn)
        owner.visibility_status = 'visible' if visible else 'excluded'
        owner.visibility_error = None
    except BaseException as exc:
        primary = _preferred(primary, exc)
        owner.visibility_error = type(exc).__name__
    finally:
        try:
            _close_slot(owner, 'visibility_connection', primary)
        except BaseException as exc:
            primary = _preferred(primary, exc)
        finally:
            owner.visibility_active_thread = None
        if primary is not None:
            raise primary
    return owner.visibility_status == 'visible'


def _retirable(owner):
    return (owner.active_thread is None and owner.connection is None
        and owner.visibility_active_thread is None and owner.visibility_connection is None
        and owner.status in ('committed', 'not_stopped')
        and (time.monotonic() < owner.landing_deadline
             or owner.visibility_status in ('visible', 'excluded')))


def execute(owner, *, dsn):
    """One shared five-second live opportunity, including raw visibility."""
    deadline = time.monotonic()+5.0
    primary = None
    try:
        # Due visibility gets first opportunity, without borrowing writer custody.
        checkpoint_visibility(owner, dsn=dsn, deadline=deadline)
        first = min(deadline, owner.landing_deadline) if time.monotonic() < owner.landing_deadline else deadline
        _write(owner, dsn=dsn, deadline=first)
    except BaseException as exc:
        primary = _preferred(primary, exc)
    finally:
        try:
            checkpoint_visibility(owner, dsn=dsn, deadline=deadline)
        except BaseException as exc:
            primary = _preferred(primary, exc)
    if owner.accounting_error is not None and (primary is None or isinstance(primary, Exception)):
        primary = owner.accounting_error
    if primary is not None:
        raise primary
    return owner.pending


def retire(runtime, owner):
    _require(_retirable(owner))
    with runtime._owner.lock:
        _require(runtime._owner.finalizations.get(owner.handle.pass_id) is owner)
        del runtime._owner.finalizations[owner.handle.pass_id]


def _read_exact(conn, owner):
    h, r = owner.handle, owner.request
    if r.kind == 'budget':
        result = budget.read_fictional_budget_stop(conn, pass_handle=h,
            scope_id=owner.scope_id, conclusion_id=owner.conclusion_id)
        if result is None:
            return False
        if type(owner.budget_result) is budget.PendingBudgetStop:
            _require(result.observed_at == owner.budget_result.observed_at
                and result.observation == owner.budget_result.observation
                and result.basis == owner.budget_result.basis
                and result.source_created_at == owner.budget_result.source_created_at)
        owner.budget_result = result
        owner.basis = result.basis
        return True
    retained = evidence.read_retained_queue_basis(conn, pass_handle=h,
        scope_id=owner.scope_id, conclusion_id=owner.conclusion_id)
    row = conn.execute('SELECT staging_id,literal,run_refs,route FROM spine.understanding_pass_conclusions '
        'WHERE tenant_id=%s AND card_id=%s AND pass_id=%s',
        (h.tenant_id, h.card_id, h.pass_id)).fetchone()
    if row is None and retained is None:
        return False
    _require(row is not None and retained is not None and owner.intent is not None)
    literal, encoded, route, refs = owner.intent
    _require(row == (owner.conclusion_id, literal, {k:str(v) for k,v in refs}, route)
        and retained.basis == owner.basis
        and retained.recorded_gated_at_u1 == json.loads(encoded)['gated_at_u1']
        and pass_basis._same_existing_payload(conn, h, owner.conclusion_id, literal, json.loads(encoded)))
    return True


def _reconcile_outcome(owner, *, dsn, deadline):
    """Historical exact read; fresh write only after actual prior-owner proof."""
    _require(owner.active_thread is None)
    if owner.owner_exit_acknowledged and owner.status == 'committed':
        _close(owner)
        return owner.status == 'committed'  # no current repricing of an acknowledged owner
    if owner.writer_birth is None and owner.phase == 'registered' and owner.intent is None:
        _close(owner)
        _write(owner, dsn=dsn, deadline=deadline, recovering=True)
        return owner.status == 'committed'
    primary = None
    owner.active_thread = threading.get_ident()
    absent = False
    try:
        _close(owner)
        _require(owner.writer_birth is not None)
        conn = _open(owner, dsn, deadline)
        observer = _birth(conn)
        old = owner.writer_birth
        _require(observer[1:3] == old[1:3])
        row = conn.execute('SELECT pid,datid,usesysid,backend_start FROM pg_catalog.pg_stat_activity '
            'WHERE pid=%s', (old[0],)).fetchone()
        if row is not None:
            _require(all(v is not None for v in row))
            if tuple(row) == old:
                owner.status = 'writer_not_drained'
                return False
            _require(type(row[3]) is datetime and row[3].utcoffset() is not None and row[3] != old[3])
        with tenant_transaction(conn, tenant_id=str(owner.handle.tenant_id)):
            try:
                enter_security_admission(conn, tenant_id=owner.handle.tenant_id)
                if _read_exact(conn, owner):
                    owner.status = 'committed'
                else:
                    absent = True
            except BaseException as exc:
                primary = _preferred(primary, exc)  # preserve exact-read body control before rollback
                raise
        _acknowledged(conn)
    except BaseException as exc:
        primary = _preferred(primary, exc)
        owner.error_kind = type(exc).__name__
    finally:
        try:
            _close(owner, primary)
        except BaseException as exc:
            primary = _preferred(primary, exc)
        finally:
            owner.active_thread = None
        if primary is not None:
            raise primary
    if not absent:
        return owner.status == 'committed'
    # Actual old-backend disappearance plus a completed fresh locked absence.
    # A new identity is a fresh decision, never a replay of the absent payload.
    owner.previous_conclusion_id = owner.conclusion_id
    owner.conclusion_id = uuid4()
    owner.intent = owner.basis = owner.pending = owner.budget_result = None
    owner.writer_birth = None
    owner.owner_exit_acknowledged = False
    owner.effect_applied = False
    owner.phase = 'registered'
    owner.status = 'unconfirmed'
    _write(owner, dsn=dsn, deadline=deadline, recovering=True)
    return owner.status == 'committed'


def reconcile(owner, *, dsn, deadline):
    """Use the caller's shared finalization/visibility recovery opportunity."""
    _require(owner.active_thread is None)
    primary = None
    try:
        try:
            checkpoint_visibility(owner, dsn=dsn, deadline=deadline)
        except BaseException as exc:
            primary = _preferred(primary, exc)
        # Give inactive original custody its cleanup opportunity even if the
        # visibility wait exhausted this visit. Otherwise its own lock could
        # suppress visibility forever. Close alone is still no outcome proof.
        try:
            _close(owner, primary)
        except BaseException as exc:
            primary = _preferred(primary, exc)
        if primary is None or isinstance(primary, Exception):
            if time.monotonic() < deadline:
                try:
                    _reconcile_outcome(owner, dsn=dsn, deadline=deadline)
                except BaseException as exc:
                    primary = _preferred(primary, exc)
    finally:
        try:
            checkpoint_visibility(owner, dsn=dsn, deadline=deadline)
        except BaseException as exc:
            primary = _preferred(primary, exc)
    if primary is not None:
        raise primary
    return owner.status == 'committed' and _retirable(owner)


def status(owner):
    return dict(card_id=str(owner.handle.card_id), attempt_id=None, observation_id=None,
        conclusion_id=str(owner.conclusion_id), status='finalization_'+owner.status,
        connection_cleanup_pending=owner.connection is not None, error=owner.error_kind,
        visibility_status=owner.visibility_status, visibility_error=owner.visibility_error,
        visibility_cleanup_pending=owner.visibility_connection is not None)
