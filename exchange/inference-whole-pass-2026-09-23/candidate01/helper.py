"""Historical terminal accounting and nonpositive projection, no dispatch grant."""
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
import json
from uuid import UUID
from psycopg.types.json import Jsonb

import inference_attempt_store as attempts
import qualification_store as registry
from inference_terminal_values import TerminalSnapshot, TerminalMeterUnavailable, require, integer
from inference_terminal_metadata import RecordedRunMetadata
from inference_stage_completion import IdentityProjection
from packages.spine.understand.pass_basis import PassHandle
from packages.spine.understand.contracts import Abstained
from packages.spine.understand.runs import record_owned_step

_COLUMNS=('tenant_id','attempt_id','settlement_id','acceptance_id','run_id','staging_id','dispatch_id',
          'request_id','logical_run_at','prompt_hash','source_refs','identity_observation::text','requested_echo','metering::text',
          'observer_version','observer_snapshot::text','runner_diagnostic')


@dataclass(frozen=True, slots=True, repr=False)
class TerminalRecord:
    """Historical record; not current qualification, spend completeness or price."""
    tenant_id: UUID
    attempt_id: UUID
    settlement_id: UUID
    acceptance_id: UUID
    run_id: UUID
    staging_id: UUID
    dispatch_id: UUID
    request_id: UUID
    logical_run_at: datetime
    prompt_digest: bytes | None
    source_refs: tuple[str,...]
    identity: IdentityProjection
    requested_echo: str
    # JSON stored as immutable bytes here; callers decode a fresh value.
    metering_bytes: bytes
    observer_version: int = 1
    observer_bytes: bytes | None = None
    runner_diagnostic: str | None = None

    def metering(self):
        return json.loads(self.metering_bytes)

    def observer(self):
        return None if self.observer_bytes is None else json.loads(self.observer_bytes)

    def metadata(self):
        require(self.prompt_digest is not None)
        return RecordedRunMetadata(self.prompt_digest,self.logical_run_at,self.source_refs)


def _integer_json(raw, names):
    """Lossless owned decoding of this schema's admitted integral numerics.

    Read JSON text before the driver can round an int64-scale decimal to float.
    Stored representation and PostgreSQL's numeric exact-retry equality stay put.
    """
    body = json.loads(raw, parse_float=Decimal)
    for name in names:
        value = body[name]
        if type(value) is Decimal:
            require(value.is_finite() and value == value.to_integral_value()
                    and 0 <= value <= (1 << 63) - 1)
            value = int(value)
        integer(value, optional=True)
        body[name] = value
    return body


def _convert(row):
    if row is None:
        return None
    values = list(row)
    ident = _integer_json(values[11], ('version', 'identity_count',
        'empty_identity_count', 'invalid_identity_count'))
    ident.pop('version'); ident.pop('raw_identity')
    ident['conflicting_identity_kinds'] = tuple(ident['conflicting_identity_kinds'])
    values[9] = None if values[9] is None else bytes(values[9])
    values[10] = tuple(values[10])
    values[11] = IdentityProjection(**ident)
    meter = _integer_json(values[13], ('version', 'prompt_chars', 'answer_chars',
        'tokens_in', 'tokens_out', 'latency_ms'))
    values[13] = json.dumps(meter, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()
    # Format1 has no observer; format2 SQL already requires integer JSON facts
    # and cursor representations. Decode its text without driver float conversion.
    values[15] = (None if values[15] is None else json.dumps(json.loads(values[15]),
        sort_keys=True, separators=(',', ':'), allow_nan=False).encode())
    return TerminalRecord(*values)


def _read(conn,tenant_id,attempt_id):
    return _convert(conn.execute('SELECT '+','.join(_COLUMNS)+' FROM spine.inference_terminal_meters '
        'WHERE tenant_id=%s AND attempt_id=%s',(tenant_id,attempt_id)).fetchone())


def discover_fictional_terminal(conn, *, tenant_id,attempt_id):
    """Restart discovery by the actual retained attempt ID, never dispatch/retry.

    Returns the stored original fixed identities for exact subsequent operations.
    No terminal row means unknown/unsettled, not proof of no transport or charge.
    """
    require(type(tenant_id) is UUID and type(attempt_id) is UUID)
    attempts._enter(conn,tenant_id);attempts._read(conn,tenant_id,attempt_id)
    return _read(conn,tenant_id,attempt_id)


def read_fictional_terminal(conn, *, tenant_id,attempt_id,settlement_id,acceptance_id,run_id,staging_id):
    """Read exact historical IDs after withdrawal, never infer retry from absence.

    None plus an existing legacy settlement means unknown legacy basis; it is
    never permission to attach a guessed estimate or replay the request.
    """
    require(all(type(v) is UUID for v in (tenant_id,attempt_id,settlement_id,acceptance_id,run_id,staging_id)))
    attempts._enter(conn,tenant_id);attempts._read(conn,tenant_id,attempt_id)
    result=_read(conn,tenant_id,attempt_id)
    if result is not None:
        require((result.settlement_id,result.acceptance_id,result.run_id,result.staging_id)==
                (settlement_id,acceptance_id,run_id,staging_id))
    return result


def settle_fictional_terminal(conn, *, snapshot):
    require(type(snapshot) is TerminalSnapshot);snapshot.__post_init__()
    attempts._enter(conn,snapshot.tenant_id);attempts._protocol(conn)
    s=snapshot
    prior = conn.execute('SELECT observer_version FROM spine.inference_terminal_meters '
        'WHERE tenant_id=%s AND attempt_id=%s', (s.tenant_id, s.attempt_id)).fetchone()
    arguments = (s.tenant_id,s.attempt_id,s.settlement_id,s.dispatch_id,s.request_id,s.acceptance_id,s.run_id,s.staging_id,
                 s.prompt_digest,Jsonb(s.identity.wire()),s.requested_echo,Jsonb(s.metering()),Jsonb(s.facts.wire()))
    if prior == (1,):
        # Historical retry only: the original SQL compares every ID/fact/meter.
        # No absent row creates a new unsequenced terminal through this helper.
        require(s.observation is None and s.runner_diagnostic is None)
        conn.execute('SELECT spine.store_fictional_terminal_meter(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)', arguments)
    elif s.runner_diagnostic is not None:
        conn.execute('SELECT spine.store_fictional_diagnosed_terminal(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)',
                     (*arguments,Jsonb(s.observer_wire()),s.runner_diagnostic))
    else:
        conn.execute('SELECT spine.store_fictional_ordered_terminal(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)',
                     (*arguments, Jsonb(s.observer_wire())))
    return read_fictional_terminal(conn,tenant_id=s.tenant_id,attempt_id=s.attempt_id,settlement_id=s.settlement_id,
        acceptance_id=s.acceptance_id,run_id=s.run_id,staging_id=s.staging_id)


def settle_terminal(*args, **kwargs):
    raise registry.ProductionQualificationUnavailable('Production terminal protocol is not activated.')


def project_fictional_nonpositive(conn, *, tenant_id,attempt_id,settlement_id,acceptance_id,run_id,staging_id):
    """Recover actual historical failure/refusal or measured unavailable binding.

    One real parser/minimizer and the existing reciprocal run/event association.
    Caller must unwind a failed owner and reconcile exact IDs, never rerun a call.
    Local-only failures and irrecoverable projection data raise a local prerequisite
    error for worker human triage, not an invented model/provider/spend cause.
    """
    meter=read_fictional_terminal(conn,tenant_id=tenant_id,attempt_id=attempt_id,settlement_id=settlement_id,
        acceptance_id=acceptance_id,run_id=run_id,staging_id=staging_id)
    require(meter is not None)
    prior=conn.execute('SELECT acceptance_id,run_id,staging_id,result_kind FROM spine.inference_stage_results '
        'WHERE tenant_id=%s AND attempt_id=%s',(tenant_id,attempt_id)).fetchone()
    if prior is not None:
        require(prior==(acceptance_id,run_id,staging_id,'nonpositive'))
        return meter  # historical exact-ID success; no new qualification or health sample
    counts=meter.metering(); require(counts['status']!='unresolved')
    # Derives actual cause before any attempt/card wait. Current binding uses
    # existing sorted global NOWAIT locks; ordinary observation stays historical.
    cause,reason=conn.execute('SELECT * FROM spine.fictional_terminal_disposition(%s,%s)',
        (tenant_id,attempt_id)).fetchone()
    a=attempts._admission(conn.execute('SELECT a.* FROM spine.lock_fictional_attempt(%s,%s,false) a',
        (tenant_id,attempt_id)).fetchone())
    # A concurrent same-attempt projector may have committed while we waited.
    prior=conn.execute('SELECT acceptance_id,run_id,staging_id,result_kind FROM spine.inference_stage_results '
        'WHERE tenant_id=%s AND attempt_id=%s',(tenant_id,attempt_id)).fetchone()
    if prior is not None:
        require(prior==(acceptance_id,run_id,staging_id,'nonpositive'));return meter
    facts=attempts.read_fictional_attempt(conn,tenant_id=tenant_id,attempt_id=attempt_id).settlement.facts
    failure=meter.runner_diagnostic or ('truncated' if facts.outcome=='truncated' else facts.error_code)
    requested=conn.execute("SELECT convert_from(manifest_bytes,'UTF8')::jsonb->'body' FROM spine.inference_configurations "
        'WHERE scope_id=%s AND configuration_id=%s',(a.scope_id,a.configuration_id)).fetchone()[0]
    handle=PassHandle(tenant_id,a.card_id,a.pass_id,a.pass_generation)
    record_owned_step(conn,metadata=meter.metadata(),tenant_id=str(tenant_id),card_id=str(a.card_id),step=a.step,
        model_id=requested['requested_model_id'],model_version=requested['requested_model_version'],
        response=Abstained(cause=cause,failure_kind=failure),tokens_in=counts['tokens_in'],tokens_out=counts['tokens_out'],
        tokens_estimated=counts['tokens_estimated'],latency_ms=counts['latency_ms'],provider=a.provider,
        pass_handle=handle,run_id=run_id,staging_id=staging_id,result_acceptance_id=acceptance_id,
        identity_observation=meter.identity)
    conn.execute('SELECT spine.store_fictional_nonpositive_result(%s,%s)',(tenant_id,attempt_id))
    return meter
