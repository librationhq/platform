"""Same-attempt fictional result recording; production qualification is absent.

Caller owns admission/COMMIT. No provider, retry, health write, role adoption,
raw identity storage or reconstruction of an executed call from database rows.
"""
from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

import psycopg
from psycopg.types.json import Jsonb
import qualification_candidates as values
import qualification_store as registry
import inference_attempt_store as attempts
from inference_stage_completion import (OwnedStageCompletion, CompletionUnavailable,
    identity_projection, metering_projection, parse_captured_response)
from inference_dispatch_composition import require_fictional_source_observation, require_fictional_source_observations
from packages.spine.understand.pass_basis import PassHandle, _metadata
from packages.spine.understand.runs import (record_step, record_owned_step, parse_response, prompt_hash,
    _withhold_prose, LITERALS)
from packages.spine.understand.contracts import Abstained, CLAIM_TYPES

_COLUMNS = ('tenant_id','attempt_id','acceptance_id','run_id','staging_id','settlement_id',
    'dispatch_id','request_id','scope_id','card_id','pass_id','step','configuration_epoch',
    'authorization_epoch','candidate_generation','routing_revision','literal',
    'qualification_status','evidence_kind','recorded_at','result_kind')


@dataclass(frozen=True, slots=True, repr=False)
class FictionalStageResult:
    """Historical identity only. Returned INSERTs are pending outer COMMIT."""
    tenant_id: UUID
    attempt_id: UUID
    acceptance_id: UUID
    run_id: UUID
    staging_id: UUID
    settlement_id: UUID
    dispatch_id: UUID
    request_id: UUID
    scope_id: UUID
    card_id: UUID
    pass_id: UUID
    step: str
    configuration_epoch: int
    authorization_epoch: int
    candidate_generation: int
    routing_revision: int
    literal: str
    qualification_status: str
    evidence_kind: str
    recorded_at: datetime
    result_kind: str


class StageAcceptanceUnavailable(ValueError):
    """Fixed reason and exact IDs; absence/uncertainty never permits another call."""
    def __init__(self, reason, *, attempt_id, acceptance_id, run_id, staging_id):
        self.reason = reason
        self.attempt_id, self.acceptance_id = attempt_id, acceptance_id
        self.run_id, self.staging_id = run_id, staging_id
        super().__init__('Fictional stage result is unavailable; reconcile exact identities.')


def record_stage_result(*args, **kwargs):
    raise registry.ProductionQualificationUnavailable('Production accepted-result verification is unavailable.')


def _require(value):
    if not value:
        raise CompletionUnavailable('Fictional stage result binding is unavailable.')


def _read(conn, tenant, attempt):
    row = conn.execute('SELECT '+','.join(_COLUMNS)+' FROM spine.inference_stage_results '
        'WHERE tenant_id=%s AND attempt_id=%s', (tenant,attempt)).fetchone()
    return None if row is None else FictionalStageResult(*row)


def read_fictional_stage_result(conn, *, tenant_id, attempt_id, acceptance_id, run_id, staging_id):
    """Historical exact-ID read, even after withdrawal; never current-use permission.

    No raw-staging read: lawful publication/cleanup does not erase this receipt.
    """
    _require(all(type(v) is UUID for v in (tenant_id,attempt_id,acceptance_id,run_id,staging_id)))
    attempts._enter(conn,tenant_id)
    attempts._read(conn,tenant_id,attempt_id)  # actual bound synthetic scope, no issuer privilege
    result = _read(conn,tenant_id,attempt_id)
    if result is not None:
        _require((result.acceptance_id,result.run_id,result.staging_id)==(acceptance_id,run_id,staging_id))
    return result


def _usable(completion):
    _require(type(completion) is OwnedStageCompletion)
    completion.__post_init__()
    facts, wire = completion.facts, completion.observation
    _require(facts.outcome in ('completed_valid','model_declined_valid') and completion.output_bytes is not None
        and completion.done_at < completion.started_at+completion.manifest.scope.settings.hard_timeout_seconds
        and wire is not None and wire.facts.exit_code=='complete' and not wire.facts.refusal_signals
        and wire.facts.cleanup_error_code is None)
    projection = identity_projection(completion)
    _require(not projection.identity_overflow and not projection.invalid_identity_count
        and not projection.conflicting_identity_kinds and projection.model_echo_present)
    # An explicitly fictional echo-equality check, never identity attestation.
    _require({v.value for v in wire.identities if v.kind=='model'}=={completion.manifest.requested_model_id})
    parsed = parse_captured_response(completion.manifest.scope.stage,completion.decode(),completion.captured)
    declined = type(parsed) is Abstained
    _require((not declined and facts.outcome=='completed_valid' and completion.output_kind=='json')
        or (declined and parsed.cause=='low_confidence' and facts.outcome=='model_declined_valid'
            and completion.output_kind=='abstained'))
    body, withheld = _withhold_prose(parsed.model_dump(mode='json'))
    if withheld:
        body['_prose_withheld'] = withheld
    return projection, metering_projection(completion), body, LITERALS[declined]


def _same_history(conn, completion, result, projection, meter, body, literal):
    _require(result.result_kind=='usable')
    _require((result.settlement_id,result.dispatch_id,result.request_id,result.scope_id,result.card_id,
        result.pass_id,result.step,result.literal,result.qualification_status,result.evidence_kind)==
        (completion.settlement_id,completion.dispatch_id,completion.request_id,completion.scope_id,
         completion.pass_handle.card_id,completion.pass_handle.pass_id,completion.manifest.scope.stage,literal,'not_assessed','fictional-unverified'))
    row = conn.execute('SELECT identity_observation=%s::jsonb AND metering=%s::jsonb '
        'FROM spine.inference_stage_results WHERE tenant_id=%s AND attempt_id=%s',
        (Jsonb(projection.wire()),Jsonb(meter),completion.tenant_id,completion.attempt_id)).fetchone()
    _require(row==(True,))
    row = conn.execute('SELECT output=%s::jsonb,prompt_hash FROM spine.ai_runs WHERE tenant_id=%s AND run_id=%s',
        (Jsonb(body),completion.tenant_id,result.run_id)).fetchone()
    _require(row is not None and row[0] is True and bytes(row[1])==prompt_hash(completion.prompt))
    retained = conn.execute('SELECT p.generation,p.capture_id,p.basis,c.manifest_bytes '
        'FROM spine.inference_attempts a JOIN spine.understanding_passes p ON '
        'p.tenant_id=a.tenant_id AND p.card_id=a.card_id AND p.pass_id=a.pass_id '
        'JOIN spine.inference_configurations c ON c.scope_id=a.scope_id AND c.configuration_id=a.configuration_id '
        'WHERE a.tenant_id=%s AND a.attempt_id=%s',(completion.tenant_id,completion.attempt_id)).fetchone()
    _require(retained is not None and retained[:3]==(completion.pass_handle.generation,
        completion.captured.capture_id,_metadata(completion.captured))
        and bytes(retained[3])==values.manifest_bytes(completion.manifest))


def record_fictional_stage_result(conn, *, completion, acceptance_id, run_id, staging_id):
    """One caller-owned unit; unwind the whole owner on any failure/NOWAIT.

    The fixed IDs and owned snapshot survive unknown COMMIT. Historical exact
    reconciliation never reruns inference, resamples health or authorizes use.
    This function deliberately does not COMMIT and cannot decide its outcome.
    """
    attempt_id = completion.attempt_id if type(completion) is OwnedStageCompletion else None
    ids = dict(attempt_id=attempt_id,acceptance_id=acceptance_id,run_id=run_id,staging_id=staging_id)
    try:
        _require(all(type(v) is UUID for v in ids.values()))
        projection,meter,body,literal = _usable(completion)
        tenant, handle = completion.tenant_id,completion.pass_handle
        attempts._enter(conn,tenant)
        record = attempts.read_fictional_attempt(conn,tenant_id=tenant,attempt_id=attempt_id)
        a, settled = record.admission,record.settlement
        _require((a.scope_id,a.card_id,a.pass_id,a.pass_generation,a.step,a.dependency_run_ids)==
            (completion.scope_id,handle.card_id,handle.pass_id,handle.generation,completion.manifest.scope.stage,completion.dependency_run_ids))
        _require(settled is not None and settled.settlement_id==completion.settlement_id
                 and settled.facts==completion.facts)
        prior = read_fictional_stage_result(conn,tenant_id=tenant,attempt_id=attempt_id,
            acceptance_id=acceptance_id,run_id=run_id,staging_id=staging_id)
        if prior is not None:
            _same_history(conn,completion,prior,projection,meter,body,literal)
            return prior
        # Actual current heads before card/pass/attempt; no shared-to-X upgrade.
        dependency_map=dict(conn.execute('SELECT step,run_id FROM spine.ai_runs WHERE tenant_id=%s '
            'AND card_id=%s AND understanding_pass_id=%s AND run_id=ANY(%s::uuid[])',
            (tenant,handle.card_id,handle.pass_id,list(a.dependency_run_ids))).fetchall())
        require_current_fictional_results(conn,pass_handle=handle,run_refs=dependency_map,
            scope_id=a.scope_id,next_step=a.step)
        current, = registry.read_fictional_current_locked(conn,tenant_id=tenant,
            scope_id=a.scope_id,stages=(a.step,))
        attempts._same_current(a,current)
        _require(current.manifest==completion.manifest)
        conn.execute('SELECT spine.lock_fictional_attempt(%s,%s,true)',(tenant,attempt_id))
        retained = conn.execute('SELECT generation,capture_id,basis FROM spine.understanding_passes '
            'WHERE tenant_id=%s AND card_id=%s AND pass_id=%s',(tenant,handle.card_id,handle.pass_id)).fetchone()
        _require(retained==(handle.generation,completion.captured.capture_id,_metadata(completion.captured)))
        require_fictional_source_observation(conn,tenant_id=tenant,attempt_id=attempt_id,
            pass_handle=handle,capture_id=completion.captured.capture_id,dependency_run_ids=a.dependency_run_ids)
        # Another same-attempt owner may have committed while card/attempt locks
        # were awaited. Never allocate a new identity or write a duplicate pair.
        prior = _read(conn,tenant,attempt_id)
        if prior is not None:
            _require((prior.acceptance_id,prior.run_id,prior.staging_id)==(acceptance_id,run_id,staging_id))
            _same_history(conn,completion,prior,projection,meter,body,literal)
            return prior
        from inference_terminal_store import read_fictional_terminal
        reserved=read_fictional_terminal(conn,tenant_id=tenant,attempt_id=attempt_id,
            settlement_id=completion.settlement_id,acceptance_id=acceptance_id,run_id=run_id,staging_id=staging_id)
        if reserved is not None:
            _require(reserved.prompt_digest==prompt_hash(completion.prompt)
                     and reserved.source_refs==completion.captured.source_refs)
        refs = list(completion.captured.source_refs)
        args=dict(tenant_id=str(tenant),card_id=str(handle.card_id),step=a.step,
            leaves=dict(completion.captured.taxonomy_leaves),
            model_id=completion.manifest.requested_model_id,model_version=completion.manifest.requested_model_version,
            response=completion.decode(),
            tokens_in=meter['tokens_in'],tokens_out=meter['tokens_out'],tokens_estimated=meter['tokens_estimated'],
            latency_ms=meter['latency_ms'],provider=completion.manifest.requested_provider,
            pass_handle=handle,run_id=run_id,staging_id=staging_id,result_acceptance_id=acceptance_id,
            identity_observation=projection)
        if reserved is None:
            actual_run,_=record_step(conn,prompt=completion.prompt,
                                    input_refs=refs+(['taxonomy:'+completion.captured.taxonomy_release] if a.step=='u2' else []),source_refs=refs,
                                    model_served=None,**args)
        else:
            actual_run,_=record_owned_step(conn,metadata=reserved.metadata(),**args)
        _require(actual_run==str(run_id))
        conn.execute('SELECT spine.store_fictional_stage_result(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)',
            (tenant,attempt_id,completion.settlement_id,completion.dispatch_id,completion.request_id,
             acceptance_id,run_id,staging_id,literal,Jsonb(projection.wire()),Jsonb(meter)))
        result = _read(conn,tenant,attempt_id)
        _require(result is not None)
        return result
    except (CompletionUnavailable,registry.QualificationUnavailable,attempts.AttemptUnavailable):
        raise StageAcceptanceUnavailable('binding_unavailable',**ids) from None
    except Exception:
        # Includes driver uncertainty and concrete source refusal. Caller must
        # unwind, then reconcile using a fresh owner; never retry this unit here.
        raise StageAcceptanceUnavailable('recording_unconfirmed',**ids) from None


def require_current_fictional_results(conn, *, pass_handle, run_refs, scope_id=None,
                                     next_step=None, claims=None, conclusion_id=None):
    """Exact same-owner prior claims, absent outcomes and structural U5.

    Usable answers/valid declines need current qualification; nonpositive rows
    are immutable absence only. Never reconstruct withheld prose from history.
    A conclusion ID authorizes only the exact final use check, never transport.
    """
    _require(type(pass_handle) is PassHandle);pass_handle.__post_init__()
    _require(type(run_refs) is dict and all(type(k) is str and type(v) is UUID for k,v in run_refs.items())
             and len(set(run_refs.values()))==len(run_refs))
    tenant,card=pass_handle.tenant_id,pass_handle.card_id
    attempts._enter(conn,tenant)
    rows=conn.execute('SELECT r.step,r.run_id,r.result_acceptance_id,x.attempt_id,x.result_kind,x.scope_id '
        'FROM spine.ai_runs r LEFT JOIN spine.inference_stage_results x ON '
        'x.tenant_id=r.tenant_id AND x.run_id=r.run_id AND x.acceptance_id=r.result_acceptance_id '
        'WHERE r.tenant_id=%s AND r.card_id=%s AND r.understanding_pass_id=%s '
        'AND r.run_id=ANY(%s::uuid[]) ORDER BY r.step',
        (tenant,card,pass_handle.pass_id,list(run_refs.values()))).fetchall()
    _require({r[0]:r[1] for r in rows}==run_refs and len(rows)==len(run_refs))
    if scope_id is None:
        scopes={r[5] for r in rows if r[0]!='u5'}
        _require(len(scopes)==1);scope_id=scopes.pop()
    _require(type(scope_id) is UUID)
    if next_step is None:
        next_step='u2' if set(run_refs)=={'u1'} else 'effect'
    _require(next_step in ('u1','u2','u3','u4','u6','u7','u8','effect'))
    qualified=tuple(r[0] for r in rows if r[4]=='usable')
    # The immutable associations discover the same COMPLETE sorted head set as
    # the SQL guard. Own it before any per-stage read or card/pass lock. This
    # preserves typed withdrawal/expiry and changed-epoch rejections without
    # weakening the later SQL guard or its fresh validity check after lock waits.
    lock_stages=sorted(set(qualified) | ({next_step} if next_step!='effect' else set()))
    if lock_stages:
        conn.execute('SELECT spine.lock_fictional_inference_current(%s,%s::text[])',
            (scope_id,lock_stages))
    current=({v.stage:v for v in registry.read_fictional_current_locked(conn,
        tenant_id=tenant,scope_id=scope_id,stages=qualified)} if qualified else {})
    called=[row for row in rows if row[0]!='u5']
    attempt_ids=[row[3] for row in called]
    _require(all(kind in ('usable','nonpositive') and stored_scope==scope_id
                 and type(attempt_id) is UUID for _,_,_,attempt_id,kind,stored_scope in called)
             and len(set(attempt_ids))==len(attempt_ids))
    admissions={}
    if attempt_ids:
        # One same-owner bounded metadata read. No current authority is cached;
        # the canonical registry, SQL guard and live source checks still run.
        admission_rows=conn.execute('SELECT '+','.join(attempts._COLUMNS)+
            ' FROM spine.inference_attempts WHERE tenant_id=%s AND attempt_id=ANY(%s::uuid[])',
            (tenant,attempt_ids)).fetchall()
        admissions={a.attempt_id:a for a in map(attempts._admission,admission_rows)}
        _require(len(admission_rows)==len(attempt_ids) and set(admissions)==set(attempt_ids))
        for step,run,accept,attempt_id,kind,stored_scope in called:
            a=admissions[attempt_id]
            _require((a.tenant_id,a.scope_id,a.card_id,a.pass_id,a.pass_generation,a.step)==
                (tenant,scope_id,card,pass_handle.pass_id,pass_handle.generation,step))
        # All admissions now have this exact scope; preserve its ordinary-role
        # predicate once rather than reissuing the same assertion for every row.
        conn.execute('SELECT spine.assert_fictional_attempt_scope(%s,%s)',(tenant,scope_id))
        for step,run,accept,attempt_id,kind,stored_scope in called:
            if kind=='usable':
                attempts._same_current(admissions[attempt_id],current[step])
    try:
        conn.execute('SELECT spine.check_fictional_pass_inputs(%s,%s,%s,%s,%s,%s,%s::uuid[],%s)',
            (tenant,scope_id,card,pass_handle.pass_id,pass_handle.generation,next_step,
             list(run_refs.values()),conclusion_id))
    except psycopg.Error as exc:
        if exc.sqlstate=='PPI01':
            raise CompletionUnavailable('Fictional stage result binding is unavailable.') from None
        if exc.sqlstate=='PQL01':
            raise registry.QualificationUnavailable('Fictional qualification is unavailable.') from None
        raise
    capture=conn.execute('SELECT capture_id FROM spine.understanding_passes WHERE tenant_id=%s '
        'AND card_id=%s AND pass_id=%s',(tenant,card,pass_handle.pass_id)).fetchone()
    _require(capture is not None)
    usable_dependencies={attempt_id:admissions[attempt_id].dependency_run_ids
        for step,run,accept,attempt_id,kind,stored_scope in called if kind=='usable'}
    if usable_dependencies:
        require_fictional_source_observations(conn,tenant_id=tenant,pass_handle=pass_handle,
            capture_id=capture[0],dependencies=usable_dependencies)
    for step,run,accept,attempt_id,kind,stored_scope in called:
        if kind=='usable':
            try:
                conn.execute('SELECT spine.assert_fictional_attempt_time(a) FROM spine.inference_attempts a '
                    'WHERE tenant_id=%s AND attempt_id=%s',(tenant,attempt_id))
            except psycopg.Error as exc:
                if exc.sqlstate=='PQL01':
                    raise registry.QualificationUnavailable('Fictional qualification is unavailable.') from None
                raise
    results=[]
    if attempt_ids:
        result_rows=conn.execute('SELECT '+','.join(_COLUMNS)+
            ' FROM spine.inference_stage_results WHERE tenant_id=%s AND attempt_id=ANY(%s::uuid[])',
            (tenant,attempt_ids)).fetchall()
        by_attempt={r.attempt_id:r for r in map(lambda row:FictionalStageResult(*row),result_rows)}
        _require(len(result_rows)==len(attempt_ids) and set(by_attempt)==set(attempt_ids))
        for step,run,accept,attempt_id,kind,stored_scope in called:
            result=by_attempt[attempt_id]
            _require((result.tenant_id,result.attempt_id,result.acceptance_id,result.run_id,
                result.scope_id,result.card_id,result.pass_id,result.step,result.result_kind)==
                (tenant,attempt_id,accept,run,scope_id,card,pass_handle.pass_id,step,kind))
            results.append(result)  # Retain the original discovery's stage order.
    if claims is not None:
        _require(type(claims) is dict and set(claims)==set(run_refs))
        expected={}
        for step,run in run_refs.items():
            value=claims[step]
            _require(type(value) is Abstained or type(value) is CLAIM_TYPES.get(step))
            body,withheld=_withhold_prose(value.model_dump(mode='json'))
            if withheld:body['_prose_withheld']=withheld
            expected[str(run)]=body
        if expected:
            # PostgreSQL JSONB equality preserves the existing comparison,
            # including numeric semantics; Python never compares decoded JSON.
            matches=conn.execute('SELECT r.run_id,r.output=e.value FROM '
                'jsonb_each(%s::jsonb) e JOIN spine.ai_runs r ON r.run_id=e.key::uuid '
                'WHERE r.tenant_id=%s AND r.card_id=%s AND r.understanding_pass_id=%s',
                (Jsonb(expected),tenant,card,pass_handle.pass_id)).fetchall()
            _require(len(matches)==len(expected) and {str(run) for run,_ in matches}==set(expected)
                     and all(equal is True for _,equal in matches))
    return tuple(results)
