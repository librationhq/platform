"""Owned bounded terminal accounting; no price, permission or provider truth grant."""
from dataclasses import dataclass, asdict
from uuid import UUID

from inference_terminal_counts import estimate_missing
from inference_attempt_store import SettlementFacts
from packages.spine.understand.client import WireObservation
from packages.spine.understand.runs import Prompt, prompt_hash

MAX_INT = (1 << 63) - 1


class TerminalMeterUnavailable(ValueError):
    pass


def require(value):
    if not value:
        raise TerminalMeterUnavailable('Terminal metering basis is unavailable.')


def integer(value, optional=False):
    require((optional and value is None) or (type(value) is int and 0 <= value <= MAX_INT))


@dataclass(frozen=True, slots=True, repr=False)
class TerminalSnapshot:
    """Actual producer-owned facts. Constructor is not hostile-Python authority.

    No raw prompt/output or untrusted identity text is retained. The digest is
    the existing run prompt commitment, with its existing privacy limitation.
    A missing prompt prevents stage projection, not terminal history/health.
    """
    tenant_id: UUID
    attempt_id: UUID
    settlement_id: UUID
    dispatch_id: UUID
    request_id: UUID
    acceptance_id: UUID
    run_id: UUID
    staging_id: UUID
    facts: SettlementFacts
    prompt_digest: bytes | None
    prompt_chars: int | None
    answer_chars: int | None
    identity: object
    requested_echo: str
    invalid_usage_fields: tuple[str,...] = ()
    overflow_usage_fields: tuple[str,...] = ()
    observation: WireObservation | None = None
    runner_diagnostic: str | None = None

    def __post_init__(self):
        from inference_stage_completion import IdentityProjection
        require(all(type(v) is UUID for v in (self.tenant_id,self.attempt_id,self.settlement_id,
            self.dispatch_id,self.request_id,self.acceptance_id,self.run_id,self.staging_id)))
        require(type(self.facts) is SettlementFacts); self.facts.__post_init__()
        require(self.prompt_digest is None or (type(self.prompt_digest) is bytes and len(self.prompt_digest)==32))
        integer(self.prompt_chars, True); integer(self.answer_chars, True)
        require((self.prompt_digest is None)==(self.prompt_chars is None))
        require(type(self.identity) is IdentityProjection); self.identity.__post_init__()
        require(type(self.requested_echo) is str and self.requested_echo in
            ('not_observed','incomplete','conflicting','mismatch','consistent_unverified'))

        require(self.runner_diagnostic is None or (self.facts.outcome=='invalid_output'
            and self.runner_diagnostic in ('graph_release_mismatch','entity_addresses_a_person',
                                           'unknown_entity','recipient_list_in_a_claim')))
        for flags in (self.invalid_usage_fields,self.overflow_usage_fields):
            require(type(flags) is tuple and flags in ((),('tokens_in',),('tokens_out',),('tokens_in','tokens_out')))
        if self.observation is not None:
            require(type(self.observation) is WireObservation)
            self.observation.__post_init__()
            require(self.observation.cursor is not None
                    and self.observation.cursor.request_id == self.request_id
                    and self.observation.facts.exit_code != 'in_progress')
            wire = self.observation.facts
            require((wire.tokens_in, wire.tokens_out, wire.refusal_signals, wire.terminal_seen,
                     wire.cleanup_error_code) ==
                    (self.facts.tokens_in, self.facts.tokens_out, self.facts.refusal_signals,
                     self.facts.terminal_seen, self.facts.cleanup_error_code))

    def observer_wire(self):
        self.__post_init__()
        if self.observation is None:
            return None
        # Never asdict(WireObservation): its identity strings are protected
        # transient wire values, not lawful receipt metadata.
        return {'cursor': self.observation.cursor.wire(),
                'facts': asdict(self.observation.facts)}

    def metering(self):
        self.__post_init__()
        f=self.facts
        if not f.transport_started:
            require(f.tokens_in is None and f.tokens_out is None
                and self.answer_chars in (None,0) and not self.invalid_usage_fields and not self.overflow_usage_fields
                and self.identity.identity_count==0 and self.identity.invalid_identity_count==0
                and self.identity.empty_identity_count==0 and not self.identity.identity_overflow)
            incoming,outgoing,si,so=None,None,'not_called','not_called'
        else:
            incoming,si=estimate_missing(reported=f.tokens_in,source=f.tokens_in_source,
                characters=self.prompt_chars,input_side=True)
            outgoing,so=estimate_missing(reported=f.tokens_out,source=f.tokens_out_source,
                characters=self.answer_chars,input_side=False)
        return dict(version=1,estimator='observed_char_floor_v1',prompt_chars=self.prompt_chars,
            answer_chars=self.answer_chars,tokens_in=incoming,tokens_in_source=si,
            tokens_out=outgoing,tokens_out_source=so,
            status='unresolved' if 'unresolved' in (si,so) else ('not_called' if not f.transport_started else 'resolved'),
            latency_ms=f.latency_ms,tokens_estimated='estimated' in (si,so),
            invalid_usage_fields=list(self.invalid_usage_fields),overflow_usage_fields=list(self.overflow_usage_fields))


def capture_terminal(*, tenant_id,attempt_id,settlement_id,dispatch_id,request_id,
                     acceptance_id,run_id,staging_id,facts,prompt,observation,requested_model_id,runner_diagnostic=None):
    """Called once before settlement from actual coordinator-owned values."""
    from inference_stage_completion import IdentityProjection
    require(type(facts) is SettlementFacts); facts.__post_init__()
    require(prompt is None or (type(prompt) is Prompt and all(type(v) is str for v in prompt)))
    require(observation is None or type(observation) is WireObservation)
    require(type(requested_model_id) is str)
    if observation is not None:
        observation.__post_init__(); w=observation.facts
        if not facts.transport_started:
            require(w.frame_count==0 and w.stream_bytes==0 and w.answer_chars==0 and w.http_status is None)
        require((facts.tokens_in,facts.tokens_out,facts.refusal_signals,facts.terminal_seen,facts.cleanup_error_code)==
            (w.tokens_in,w.tokens_out,w.refusal_signals,w.terminal_seen,w.cleanup_error_code))
        ident=IdentityProjection(True,any(i.kind=='model' for i in observation.identities),
            any(i.kind=='system_fingerprint' for i in observation.identities),w.identity_count,
            w.empty_identity_count,w.invalid_identity_count,w.identity_overflow,w.conflicting_identity_kinds)
        models={i.value for i in observation.identities if i.kind=='model'}
        echo=('conflicting' if w.conflicting_identity_kinds else 'incomplete' if
            w.invalid_identity_count or w.identity_overflow or not models else
            'consistent_unverified' if models=={requested_model_id} else 'mismatch')
        chars=w.answer_chars
    else:
        ident=IdentityProjection(False,False,False,0,0,0,False,())
        echo='not_observed'
        # No transport entry establishes zero received. An absent snapshot
        # after transport does not establish that no answer bytes arrived.
        chars=0 if not facts.transport_started else None
    return TerminalSnapshot(tenant_id,attempt_id,settlement_id,dispatch_id,request_id,
        acceptance_id,run_id,staging_id,facts,None if prompt is None else prompt_hash(prompt),
        None if prompt is None else len(prompt.system)+len(prompt.user),chars,ident,echo,
        () if observation is None else observation.facts.invalid_usage_fields,
        () if observation is None else observation.facts.overflow_usage_fields, observation, runner_diagnostic)
