"""Fictional durable attempt/owned-health mechanics, never dispatch permission.

All operations use the caller's actual short tenant owner. No connection,
commit, savepoint retry, provider, key, raw output or signature verdict here.
Production qualification, accepted-run association and wire authorization are
not implemented. An immutable observation or constructor grants no authority.
"""
from dataclasses import dataclass, fields
from datetime import datetime
import re
from uuid import UUID

from psycopg.types.json import Jsonb
import qualification_candidates as values
import qualification_store as registry
from appeal_security_fence import enter_security_admission
from packages.spine.tenancy import assert_tenant_transaction
from packages.spine.understand.pass_basis import PassHandle, assert_current_effect
from inference_attempt_protocol import BREAKER, ROUNDS, STEPS_WITHOUT_AN_INPUT
from packages.spine.understand.client import ERROR_CODES, CLEANUP_ERROR_CODES, REFUSAL_SIGNALS

_MAX_INT = (1 << 63) - 1
_STAGES = frozenset(f'u{i}' for i in range(1,9))
_OUTCOMES = frozenset(('completed_valid','model_declined_valid','refusal','transport_error',
    'truncated','invalid_output','first_progress','hard_timeout','not_dispatched',
    'qualification_unavailable','local_failure'))
_REASONS = frozenset(('withdrawn','expired','changed_configuration','missing_binding',
                     'superseded_pass','dependency_unavailable','production_unavailable'))
_COLUMNS = ('tenant_id','attempt_id','scope_id','card_id','pass_id','pass_generation','step',
    'configuration_id','configuration_epoch','qualification_id','authorization_epoch','candidate_generation',
    'routing_revision','routing_id','effective_manifest_commitment','provider','dependency_run_ids',
    'qualification_status','qualification_reason','admitted_at')


class AttemptUnavailable(ValueError):
    """Bounded local refusal; no provider-health or safety classification."""


def _require(condition):
    if not condition:
        raise AttemptUnavailable('Fictional attempt is unavailable.')


def admit_attempt(*args, **kwargs):
    raise registry.ProductionQualificationUnavailable('Production attempt admission is not implemented.')


def revalidate_attempt(*args, **kwargs):
    raise registry.ProductionQualificationUnavailable('Production attempt current-use is not implemented.')


def _uuid(*items):
    _require(all(type(v) is UUID for v in items))


def _integer(value, *, optional=False):
    _require((optional and value is None) or (type(value) is int and 0<=value<=_MAX_INT))


def _protocol(conn):
    """Fail closed on source/schema drift, not a second configurable policy."""
    expected=conn.execute('SELECT spine.inference_health_protocol()').fetchone()[0]
    _require(type(BREAKER) is dict and set(BREAKER)==set(expected))
    _require(all(type(v) in (int,float) and v==expected[k] for k,v in BREAKER.items()))
    _require(type(BREAKER['window']) is int and type(BREAKER['min_samples']) is int)
    _require(max(1,BREAKER['window'])==10 and min(BREAKER['min_samples'],max(1,BREAKER['window']))==4)
    _require(ROUNDS==(('u1',),('u2','u3','u4','u5'),('u6','u7','u8'))
             and STEPS_WITHOUT_AN_INPUT==frozenset({'u5'}))


def _enter(conn, tenant_id):
    _uuid(tenant_id)
    with conn.cursor() as cur:
        assert_tenant_transaction(cur,str(tenant_id))
    enter_security_admission(conn,tenant_id=tenant_id)


@dataclass(frozen=True,slots=True,repr=False)
class AttemptAdmission:
    tenant_id: UUID
    attempt_id: UUID
    scope_id: UUID
    card_id: UUID
    pass_id: UUID
    pass_generation: int
    step: str
    configuration_id: UUID
    configuration_epoch: int
    qualification_id: UUID
    authorization_epoch: int
    candidate_generation: int
    routing_revision: int
    routing_id: int
    effective_manifest_commitment: str
    provider: str
    dependency_run_ids: tuple[UUID,...]
    qualification_status: str
    qualification_reason: str
    admitted_at: datetime


@dataclass(frozen=True,slots=True,repr=False)
class HealthAdmission:
    tenant_id: UUID
    attempt_id: UUID
    decision: str
    probe_nonce: UUID | None
    acquired_at: datetime | None
    recorded_at: datetime


@dataclass(frozen=True,slots=True,repr=False)
class ProbeRelease:
    tenant_id: UUID
    attempt_id: UUID
    probe_nonce: UUID
    released_current: bool
    recorded_at: datetime


@dataclass(frozen=True,slots=True,repr=False)
class SettlementFacts:
    """Trusted runner facts, not a successful model/authorization constructor.

    call_started observes entry to the real call, not transport/request/receipt.
    completed_valid/model_declined_valid require actual schema/answer validation;
    a wire terminal flag or cleanup exception alone cannot establish that value.
    """
    outcome: str
    call_started: bool
    transport_started: bool
    request_write_attempted: bool
    terminal_seen: bool
    refusal_signals: tuple[str,...]
    error_code: str | None
    cleanup_error_code: str | None
    tokens_in: int | None
    tokens_in_source: str
    tokens_out: int | None
    tokens_out_source: str
    latency_ms: int | None
    observed_at_ms: int
    qualification_at_acceptance: str = 'not_assessed'
    qualification_reason: str | None = None

    def __post_init__(self):
        _require(type(self.outcome) is str and self.outcome in _OUTCOMES)
        for name in ('call_started','transport_started','request_write_attempted','terminal_seen'):
            _require(type(getattr(self,name)) is bool)
        _require(not self.transport_started or self.call_started)
        _require(not self.request_write_attempted or self.transport_started)
        _require(not self.terminal_seen or self.request_write_attempted)
        for name in ('tokens_in','tokens_out','latency_ms'):
            _integer(getattr(self,name),optional=True)
        _integer(self.observed_at_ms)
        for name in ('tokens_in','tokens_out'):
            source=getattr(self,name+'_source')
            _require(type(source) is str and source in ('unknown','reported','estimated'))
            _require((getattr(self,name) is None)==(source=='unknown'))
        _require(type(self.refusal_signals) is tuple and len(self.refusal_signals)<=3
            and all(type(s) is str and s in REFUSAL_SIGNALS for s in self.refusal_signals)
            and tuple(sorted(set(self.refusal_signals)))==self.refusal_signals)
        _require(self.error_code is None or (type(self.error_code) is str and self.error_code in ERROR_CODES))
        _require(self.cleanup_error_code is None or (type(self.cleanup_error_code) is str
                                                    and self.cleanup_error_code in CLEANUP_ERROR_CODES))
        _require(type(self.qualification_at_acceptance) is str
                 and self.qualification_at_acceptance in ('not_assessed','unavailable'))
        if self.qualification_at_acceptance=='not_assessed':
            _require(self.qualification_reason is None)
        else:
            _require(type(self.qualification_reason) is str and self.qualification_reason in _REASONS)
        if not self.transport_started:
            _require(not self.refusal_signals and self.outcome not in
                     ('completed_valid','model_declined_valid','refusal','transport_error','truncated','invalid_output'))
        if not self.call_started:
            _require(self.outcome in ('not_dispatched','qualification_unavailable','local_failure')
                     and self.latency_ms is None and not self.refusal_signals
                     and self.tokens_in is None and self.tokens_out is None)
        else:
            _require(self.latency_ms is not None and self.outcome!='not_dispatched')
        if self.outcome=='qualification_unavailable':
            _require(not self.call_started and self.qualification_at_acceptance=='unavailable')
        if self.outcome in ('completed_valid','model_declined_valid'):
            _require(self.terminal_seen and not self.refusal_signals and self.error_code is None)
        if self.outcome=='refusal':
            _require(bool(self.refusal_signals))
        if self.outcome in ('local_failure','not_dispatched','qualification_unavailable'):
            _require(self.error_code is None or self.error_code in
                     CLEANUP_ERROR_CODES|{'request_encoding','callback_error'})
        if self.outcome=='transport_error':
            _require(self.error_code not in CLEANUP_ERROR_CODES|{'request_encoding','callback_error'})

    def wire(self):
        self.__post_init__()
        return {f.name:(list(getattr(self,f.name)) if f.name=='refusal_signals' else getattr(self,f.name))
                for f in fields(self)}


@dataclass(frozen=True,slots=True,repr=False)
class SettlementReceipt:
    tenant_id: UUID
    attempt_id: UUID
    settlement_id: UUID
    facts: SettlementFacts
    health_sample: bool | None
    recorded_at: datetime


@dataclass(frozen=True,slots=True,repr=False)
class AttemptRecord:
    admission: AttemptAdmission
    health: HealthAdmission | None
    release: ProbeRelease | None
    settlement: SettlementReceipt | None


def _admission(row):
    _require(row is not None)
    row=list(row); row[16]=tuple(row[16])
    return AttemptAdmission(*row)


def _settlement(row):
    if row is None:
        return None
    raw=dict(row[3]);raw['refusal_signals']=tuple(raw['refusal_signals'])
    return SettlementReceipt(*row[:3],SettlementFacts(**raw),*row[4:])


def _read(conn,tenant_id,attempt_id):
    row=conn.execute('SELECT '+','.join(_COLUMNS)+' FROM spine.inference_attempts '
                     'WHERE tenant_id=%s AND attempt_id=%s',(tenant_id,attempt_id)).fetchone()
    attempt=_admission(row)
    conn.execute('SELECT spine.assert_fictional_attempt_scope(%s,%s)',(tenant_id,attempt.scope_id))
    return attempt


def _same_current(attempt,current):
    _require((attempt.scope_id,attempt.step,attempt.configuration_id,attempt.configuration_epoch,
              attempt.qualification_id,attempt.authorization_epoch,attempt.candidate_generation,
              attempt.routing_revision,attempt.routing_id,attempt.effective_manifest_commitment,attempt.provider)==
             (current.scope_id,current.stage,current.configuration_id,current.configuration_epoch,
              current.qualification.qualification_id,current.authorization_epoch,current.candidate_generation,
              current.routing_revision,current.routing_id,values.manifest_commitment(current.manifest),
              current.manifest.requested_provider))


def _current(conn,tenant_id,attempt_id):
    # Discover immutable IDs without row locks, then actual sorted global locks
    # before card/pass/attempt. Caller must unwind the entire owner on NOWAIT.
    attempt=_read(conn,tenant_id,attempt_id)
    conn.execute('SELECT spine.check_fictional_pass_inputs(%s,%s,%s,%s,%s,%s,%s::uuid[],NULL)',
        (tenant_id,attempt.scope_id,attempt.card_id,attempt.pass_id,attempt.pass_generation,
         attempt.step,list(attempt.dependency_run_ids)))
    current,=registry.read_fictional_current_locked(conn,tenant_id=tenant_id,
                                scope_id=attempt.scope_id,stages=(attempt.step,))
    _same_current(attempt,current)
    row=conn.execute('SELECT a.* FROM spine.lock_fictional_attempt(%s,%s,true) a',
                     (tenant_id,attempt_id)).fetchone()
    locked=_admission(row)
    _require(locked==attempt)
    _require(conn.execute('SELECT 1 FROM spine.inference_attempt_settlements WHERE tenant_id=%s AND attempt_id=%s '
        'UNION ALL SELECT 1 FROM spine.inference_attempt_probe_releases WHERE tenant_id=%s AND attempt_id=%s',
        (tenant_id,attempt_id,tenant_id,attempt_id)).fetchone() is None)
    return attempt


def admit_fictional_attempt(conn, *, tenant_id, scope_id, card_id, pass_id, step, attempt_id,
                             expected_manifest_commitment, dependency_run_ids=()):
    _uuid(tenant_id,scope_id,card_id,pass_id,attempt_id)
    _require(type(step) is str and step in _STAGES and step not in STEPS_WITHOUT_AN_INPUT)
    _require(type(expected_manifest_commitment) is str
             and re.fullmatch('[0-9a-f]{64}',expected_manifest_commitment) is not None)
    _require(type(dependency_run_ids) is tuple and len(dependency_run_ids)<=8
             and all(type(v) is UUID for v in dependency_run_ids)
             and tuple(sorted(set(dependency_run_ids),key=str))==dependency_run_ids)
    _enter(conn,tenant_id);_protocol(conn)
    conn.execute('SELECT spine.assert_fictional_attempt_scope(%s,%s)',(tenant_id,scope_id))
    generation=conn.execute('SELECT generation FROM spine.understanding_passes '
        'WHERE tenant_id=%s AND card_id=%s AND pass_id=%s',(tenant_id,card_id,pass_id)).fetchone()
    _require(generation is not None)
    conn.execute('SELECT spine.check_fictional_pass_inputs(%s,%s,%s,%s,%s,%s,%s::uuid[],NULL)',
        (tenant_id,scope_id,card_id,pass_id,generation[0],step,list(dependency_run_ids)))
    current,=registry.read_fictional_current_locked(conn,tenant_id=tenant_id,scope_id=scope_id,stages=(step,))
    _require(values.manifest_commitment(current.manifest)==expected_manifest_commitment)
    generation=conn.execute('SELECT generation FROM spine.understanding_passes '
        'WHERE tenant_id=%s AND card_id=%s AND pass_id=%s',(tenant_id,card_id,pass_id)).fetchone()
    _require(generation is not None)
    handle=PassHandle(tenant_id,card_id,pass_id,generation[0])
    _require(assert_current_effect(conn,pass_handle=handle))
    args=(tenant_id,attempt_id,scope_id,card_id,pass_id,handle.generation,step,
          current.configuration_id,current.configuration_epoch,current.qualification.qualification_id,
          current.authorization_epoch,current.candidate_generation,current.routing_revision,current.routing_id,
          expected_manifest_commitment,current.manifest.requested_provider,list(dependency_run_ids))
    conn.execute('INSERT INTO spine.inference_attempts('+','.join(_COLUMNS[:17])+') '
                 'VALUES('+','.join(['%s']*17)+') ON CONFLICT DO NOTHING',args)
    attempt=_read(conn,tenant_id,attempt_id)
    _require((attempt.tenant_id,attempt.attempt_id,attempt.scope_id,attempt.card_id,attempt.pass_id,
              attempt.pass_generation,attempt.step,attempt.dependency_run_ids)==
             (tenant_id,attempt_id,scope_id,card_id,pass_id,handle.generation,step,dependency_run_ids))
    _same_current(attempt,current)
    return attempt


def read_fictional_attempt(conn, *, tenant_id, attempt_id):
    """Exact historical reconciliation; absence never authorizes another call."""
    _uuid(tenant_id,attempt_id);_enter(conn,tenant_id)
    attempt=_read(conn,tenant_id,attempt_id)
    health=conn.execute('SELECT * FROM spine.inference_attempt_health_admissions '
                        'WHERE tenant_id=%s AND attempt_id=%s',(tenant_id,attempt_id)).fetchone()
    release=conn.execute('SELECT * FROM spine.inference_attempt_probe_releases '
                        'WHERE tenant_id=%s AND attempt_id=%s',(tenant_id,attempt_id)).fetchone()
    settled=conn.execute('SELECT * FROM spine.inference_attempt_settlements '
                        'WHERE tenant_id=%s AND attempt_id=%s',(tenant_id,attempt_id)).fetchone()
    return AttemptRecord(attempt,None if health is None else HealthAdmission(*health),
                         None if release is None else ProbeRelease(*release),_settlement(settled))


def revalidate_fictional_attempt(conn, *, tenant_id, attempt_id):
    _uuid(tenant_id,attempt_id);_enter(conn,tenant_id);_protocol(conn)
    attempt=_current(conn,tenant_id,attempt_id)
    # The ordinary runner has no UPDATE privilege on global provider health.
    # This fixed definer locks only the actual attempt's provider and resamples
    # expiry after any wait; it does not return a reusable dispatch permission.
    conn.execute('SELECT spine.revalidate_fictional_attempt_health(%s,%s)',(tenant_id,attempt_id))
    return attempt


def admit_fictional_health(conn, *, tenant_id, attempt_id):
    _uuid(tenant_id,attempt_id);_enter(conn,tenant_id);_protocol(conn)
    _current(conn,tenant_id,attempt_id)
    row=conn.execute('SELECT h.* FROM spine.admit_fictional_attempt_health(%s,%s) h',
                     (tenant_id,attempt_id)).fetchone()
    return HealthAdmission(*row)


def release_owned_probe(conn, *, tenant_id, attempt_id):
    """Historical ownership only, no current qualification or new sample."""
    _uuid(tenant_id,attempt_id);_enter(conn,tenant_id);_protocol(conn)
    row=conn.execute('SELECT r.* FROM spine.release_fictional_attempt_probe(%s,%s) r',
                     (tenant_id,attempt_id)).fetchone()
    return ProbeRelease(*row)


def settle_fictional_attempt(conn, *, tenant_id, attempt_id, settlement_id, facts):
    _uuid(tenant_id,attempt_id,settlement_id)
    _require(type(facts) is SettlementFacts)
    encoded=facts.wire()
    _enter(conn,tenant_id);_protocol(conn)
    row=conn.execute('SELECT s.* FROM spine.settle_fictional_inference_attempt(%s,%s,%s,%s) s',
                     (tenant_id,attempt_id,settlement_id,Jsonb(encoded))).fetchone()
    return _settlement(row)
