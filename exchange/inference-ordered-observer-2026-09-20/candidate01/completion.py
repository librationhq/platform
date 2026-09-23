"""Protected owned completion values; constructors are not qualification authority."""
from dataclasses import dataclass, asdict
import json
import math
from uuid import UUID
from inference_terminal_counts import estimate_missing

import qualification_candidates as values
from inference_attempt_store import SettlementFacts
from packages.spine.understand.client import WireObservation
from packages.spine.understand.pass_basis import PassHandle
from packages.spine.understand.prompts import CapturedInputs
from packages.spine.understand.runs import Prompt
from packages.spine.understand.contracts import Abstained, CLAIM_TYPES

# Exact predecessor ownership function and bound; no whole pipeline import.
_MAX_OWNED_OUTPUT_BYTES = 8 * 1024 * 1024


def _own_output(step: str, output) -> tuple[str, bytes | None]:
    kind = "abstained" if isinstance(output, Abstained) else "json"
    value = (output.model_dump(mode="json")
             if kind == "abstained" or type(output) is CLAIM_TYPES.get(step) else output)
    try:
        encoded = json.dumps(value, ensure_ascii=True, allow_nan=False,
                             separators=(",", ":")).encode("ascii")
    except (ValueError, TypeError, RecursionError, OverflowError):
        return "invalid", None
    if len(encoded) > _MAX_OWNED_OUTPUT_BYTES:
        return "invalid", None
    return kind, encoded


class CompletionUnavailable(ValueError):
    pass


def _require(value):
    if not value:
        raise CompletionUnavailable('Owned stage completion is unavailable.')


@dataclass(frozen=True, slots=True, repr=False)
class OwnedStageCompletion:
    tenant_id: UUID
    scope_id: UUID
    attempt_id: UUID
    dispatch_id: UUID
    request_id: UUID
    settlement_id: UUID
    pass_handle: PassHandle
    captured: CapturedInputs
    manifest: values.BackendManifestCandidate
    prompt: Prompt
    started_at: float
    done_at: float
    output_kind: str
    output_bytes: bytes | None
    facts: SettlementFacts
    observation: WireObservation | None

    def __post_init__(self):
        _require(all(type(v) is UUID for v in (self.tenant_id,self.scope_id,self.attempt_id,
                    self.dispatch_id,self.request_id,self.settlement_id)))
        _require(type(self.pass_handle) is PassHandle and type(self.captured) is CapturedInputs
                 and type(self.manifest) is values.BackendManifestCandidate and type(self.prompt) is Prompt)
        self.pass_handle.__post_init__();self.captured.__post_init__();self.manifest.__post_init__()
        _require(self.tenant_id==self.pass_handle.tenant_id==self.captured.tenant_id
                 and self.pass_handle.card_id==self.captured.card_id and self.manifest.scope.stage=='u1')
        _require(all(type(v) is str for v in self.prompt))
        _require(all(type(v) is float and math.isfinite(v) and v>=0 for v in (self.started_at,self.done_at))
                 and self.done_at>=self.started_at)
        _require(type(self.output_kind) is str and self.output_kind in ('json','abstained','invalid')
                 and (self.output_bytes is None or (type(self.output_bytes) is bytes
                       and 1<=len(self.output_bytes)<=_MAX_OWNED_OUTPUT_BYTES)))
        _require((self.output_kind=='invalid')==(self.output_bytes is None))
        _require(type(self.facts) is SettlementFacts)
        self.facts.__post_init__()
        _require(self.observation is None or type(self.observation) is WireObservation)
        if self.observation is not None:
            self.observation.__post_init__();wire=self.observation.facts
            _require((self.facts.terminal_seen,self.facts.refusal_signals,self.facts.cleanup_error_code)==
                     (wire.terminal_seen,wire.refusal_signals,wire.cleanup_error_code))
            _require((self.facts.tokens_in,self.facts.tokens_out)==(wire.tokens_in,wire.tokens_out))
        _require(self.facts.latency_ms is None or self.facts.latency_ms==int((self.done_at-self.started_at)*1000))
        if self.facts.outcome in ('completed_valid','model_declined_valid'):
            _require(self.output_bytes is not None and
                     self.done_at < self.started_at+self.manifest.scope.settings.hard_timeout_seconds)

    def decode(self):
        self.__post_init__()
        _require(self.output_bytes is not None)
        try:
            return json.loads(self.output_bytes)
        except (ValueError,RecursionError):
            raise CompletionUnavailable('Owned stage completion is unavailable.') from None


def own_stage_completion(*, tenant_id,scope_id,attempt_id,dispatch_id,request_id,settlement_id,
                         pass_handle,captured,manifest,prompt,started_at,done_at,output_kind,output_bytes,facts,observation):
    """Called once by real composition before settlement; never from a receipt."""
    kind,encoded=output_kind,output_bytes
    if facts.outcome not in ('completed_valid','model_declined_valid'):
        kind,encoded='invalid',None
    return OwnedStageCompletion(tenant_id,scope_id,attempt_id,dispatch_id,request_id,settlement_id,
        pass_handle,captured,manifest,prompt,started_at,done_at,kind,encoded,facts,observation)


@dataclass(frozen=True, slots=True, repr=False)
class IdentityProjection:
    observation_present: bool
    model_echo_present: bool
    fingerprint_echo_present: bool
    identity_count: int
    empty_identity_count: int
    invalid_identity_count: int
    identity_overflow: bool
    conflicting_identity_kinds: tuple[str,...]

    def __post_init__(self):
        _require(all(type(v) is bool for v in (self.observation_present,self.model_echo_present,
                  self.fingerprint_echo_present,self.identity_overflow)))
        _require(type(self.identity_count) is int and 0<=self.identity_count<=32)
        _require(all(type(v) is int and 0<=v<2**63 for v in
                     (self.empty_identity_count,self.invalid_identity_count)))
        _require(type(self.conflicting_identity_kinds) is tuple
                 and self.conflicting_identity_kinds==tuple(sorted(set(self.conflicting_identity_kinds)))
                 and all(v in ('model','system_fingerprint') for v in self.conflicting_identity_kinds))

    def wire(self):
        self.__post_init__()
        result=asdict(self);result['conflicting_identity_kinds']=list(self.conflicting_identity_kinds)
        return {'version':1,'raw_identity':'omitted',**result}


def identity_projection(completion):
    """Closed metadata only. The untrusted identity strings remain transient."""
    _require(type(completion) is OwnedStageCompletion);completion.__post_init__()
    observed=completion.observation
    facts=None if observed is None else observed.facts
    identities=() if observed is None else observed.identities
    return IdentityProjection(observed is not None, any(v.kind=='model' for v in identities),
        any(v.kind=='system_fingerprint' for v in identities),0 if facts is None else facts.identity_count,
        0 if facts is None else facts.empty_identity_count,0 if facts is None else facts.invalid_identity_count,
        False if facts is None else facts.identity_overflow,
        () if facts is None else facts.conflicting_identity_kinds)


def metering_projection(completion):
    """The existing estimator, only for each missing reported counterpart."""
    _require(type(completion) is OwnedStageCompletion);completion.__post_init__()
    facts=completion.facts;wire=None if completion.observation is None else completion.observation.facts
    incoming,outgoing=facts.tokens_in,facts.tokens_out
    si,so=facts.tokens_in_source,facts.tokens_out_source
    if facts.call_started:
        incoming,si=estimate_missing(reported=incoming,source=si,
            characters=len(completion.prompt.system)+len(completion.prompt.user),input_side=True)
        outgoing,so=estimate_missing(reported=outgoing,source=so,
            characters=0 if wire is None else wire.answer_chars,input_side=False)
    _require(all(v is None or (type(v) is int and 0<=v<2**63) for v in (incoming,outgoing)))
    return {'tokens_in':incoming,'tokens_out':outgoing,'tokens_in_source':si,'tokens_out_source':so,
            'latency_ms':facts.latency_ms,'tokens_estimated':si=='estimated' or so=='estimated'}
