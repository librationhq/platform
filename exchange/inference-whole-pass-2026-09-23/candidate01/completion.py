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
from packages.spine.understand.runs import Prompt, parse_response
from packages.spine.pii import addresses_a_person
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
    dependency_run_ids: tuple[UUID, ...] = ()

    def __post_init__(self):
        _require(all(type(v) is UUID for v in (self.tenant_id,self.scope_id,self.attempt_id,
                    self.dispatch_id,self.request_id,self.settlement_id)))
        _require(type(self.pass_handle) is PassHandle and type(self.captured) is CapturedInputs
                 and type(self.manifest) is values.BackendManifestCandidate and type(self.prompt) is Prompt)
        self.pass_handle.__post_init__();self.captured.__post_init__();self.manifest.__post_init__()
        _require(self.tenant_id==self.pass_handle.tenant_id==self.captured.tenant_id
                 and self.pass_handle.card_id==self.captured.card_id and self.manifest.scope.stage in ('u1','u2','u3','u4','u6','u7','u8'))
        _require(type(self.dependency_run_ids) is tuple and all(type(v) is UUID for v in self.dependency_run_ids)
                 and tuple(sorted(set(self.dependency_run_ids),key=str))==self.dependency_run_ids)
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
                         pass_handle,captured,manifest,prompt,started_at,done_at,output_kind,output_bytes,facts,observation,dependency_run_ids=()):
    """Called once by real composition before settlement; never from a receipt."""
    kind,encoded=output_kind,output_bytes
    if facts.outcome not in ('completed_valid','model_declined_valid'):
        kind,encoded='invalid',None
    return OwnedStageCompletion(tenant_id,scope_id,attempt_id,dispatch_id,request_id,settlement_id,
        pass_handle,captured,manifest,prompt,started_at,done_at,kind,encoded,facts,observation,dependency_run_ids)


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


def _the_graph_release_must_be_the_one_in_force(step, output, in_force):
    """F-8's one line at the U3 seam, and it closes an UNVERIFIED ECHO.

    `U3Resolution.graph_release_ref` exists because §5.1 says *"resolution
    records the graph version used"* — and until now nothing compared it to
    anything. The committed golden case echoed
    `synthetic-campus-ontology/v0` (the ONTOLOGY id) while the graph
    release in force was `meridian-ridge-graph/v0`, and every gate was
    green: an unerasable row recording which graph a resolution was made
    against, recording the wrong one.

    **THE REFUSAL SHAPE IS THE NEIGHBOURS', NOT A NEW ONE.**
    `parse_response` already refuses a U2 leaf outside the ratified release
    with `invalid_output`, and `_no_question_when_they_may_be_in_danger`
    refused a U6 answer the same way until council 6 ruling 1 inverted it
    (`A46-RAT 2026-08-20` — the sibling now records a fact instead). Both
    were verdicts ON THE ANSWER — not facts about the wire, the runner or
    the budget — and both are excluded BY NAME from §5.1a(iv)'s outage
    set, which is right here too: a model naming the wrong release is not
    a provider outage and must not floor an LEP card.

    **THE ECHOED VALUE IS NOT REPEATED INTO `detail`**, for the reason
    `parse_response` gives when it refuses an invented leaf: those are
    model-authored bytes and this module has nowhere shreddable to keep
    them. The release IN FORCE is ours and is named instead, which is the
    half an operator actually needs.

    **`in_force is None` SKIPS, and that is not a hole.** An unseeded
    campus has no graph to verify against; `spend.py`'s law for a missing
    ceiling row is the same one — *"the absence of a rule is not a rule"*
    — and the campus list U3 was shown was empty, so the pass reaches an
    operator through §5.1's ambiguity gate anyway.
    """
    if step != "u3" or isinstance(output, Abstained) or in_force is None:
        return output
    if output.graph_release_ref == in_force:
        return output
    return Abstained(
        cause="invalid_output", failure_kind="graph_release_mismatch",
        detail="U3 named a graph release that is not the one in force "
               f"({in_force!r}); a resolved entity is only meaningful "
               "against the release it was resolved in")


def _an_identifier_must_be_on_the_list(step, output, on_the_list):
    """F-3's one line at the U8 AND U3 seams — the SECOND unverified echo.

    His ratified U8 text (A40-PROMPT-RAT 2026-08-15) is unambiguous:
    *"affected_entities — identifiers from the campus list given to you
    above, copied exactly … **Never an identifier that is not on the
    list.**"* `U8ImpactHypothesis.affected_entities` is a bare
    `list[str]`, so until this seam existed the ruling was a WISH: a
    model could seal `bldg-phantom` into `spine.ai_runs` — a row that
    forbids repair — with every gate green.

    **U3 CARRIES THE SAME WOUND UNDER WORDS EVEN PLAINER, AND IT IS
    GRAVER — SO IT IS THE SAME FUNCTION, NOT A SECOND ONE.** His U3 text,
    ratified in the same sitting: *"'entity_ref' copied CHARACTER FOR
    CHARACTER from the list … **NEVER INVENT AN IDENTIFIER.** If the
    report names something that is not on the list … that thing does not
    exist for you … A wrong identifier here sends real people the wrong
    instructions about the wrong place."* `EntityCandidate.entity_ref` is
    a bare `str(min_length=1)`, and F-8 verified U3's RELEASE while
    leaving U3's ENTITIES unchecked one field over. **THE ASYMMETRY RUNS
    THE WRONG WAY:** U8's radius is bounded (nothing routes on it), but
    `walk.py` hands U3's TOP-RANKED `entity_ref` straight to
    `route_card`, where — `corpus_harness.phantom_entities` measured this
    and said it in these words — a phantom "matches NO edge, finds NO
    people … a routing exception or an empty audience". Silence, on the
    step that decides who is told. One law, one home: the two steps
    differ only in WHICH FIELD holds the ids, and a second function would
    be a second place for the law to drift from itself.

    **THE 17 WITNESSES THAT STOOD ON PLACES THAT DO NOT EXIST.** This arm
    was built, driven and BACKED OUT once under E19.7, because it turns
    **17 existing tests across `test_pipeline`, `test_taxonomy`,
    `test_provider` and `test_walk_front`** red: their shared fixtures
    resolved U3 to ids migration 0032 never seeded —
    `asset-elev-aspen-2`, `building:aspen-hall`, `building:aspen-annex`,
    and the bare placeholders `a` and `b` in two rank-ordering witnesses
    (the seeded pair is `bldg-aspen` / `bldg-cedar`; the seeded lift is
    `asset-elev-aspen-3`). `test_walk_front`'s own docstring called its
    fixture *"MATCHED to the seeded campus"*; it was not, and every gate
    was green over it for weeks. That is the corpus campaign's cured
    defect — *"the three phantom node ids → 0032's real nodes, and NOT
    hygiene"* — living on OUTSIDE `corpus/`, which is exactly where its
    guards could not look. The dedicated pass that followed repaired the
    fixtures to seeded ids and touched NO assertion: all 17 failures were
    `route`/`degraded`/`causes` verdicts, and not one assertion had ever
    pinned a phantom id — so nothing was loosened, deleted or skipped,
    which is what E19.7 was holding the line for. Two of the repairs were
    load-bearing in the other direction: `near_tie` and
    `answers_but_declines` need U3 to ANSWER and decline to resolve, and
    a phantom pair makes it ABSTAIN instead — green for the wrong reason,
    witnessing nothing.

    **THE LIST IS THE ONE THE MODEL WAS SHOWN, NOT "THE DATABASE".** The
    comparison is against `prompts.campus_list` read for the same release
    `run_pipeline` already holds for F-8, which is the same module and the
    same reader that pastes those ids into U3's slot and U8's list — so
    the ids the model is given and the ids the seam demands back can never
    be two different answers (F-8's own rule, applied one step over). It is
    also the quarantine-filtered `graph.nodes` VIEW rather than the base
    table, so a quarantined node the model was never shown cannot be
    smuggled back in as lawful.

    **U3's RELEASE IS CHECKED FIRST, AND THE ORDER IS LOAD-BEARING.**
    `_the_graph_release_must_be_the_one_in_force` runs one line above, so
    a U3 that resolved against the WRONG release abstains under
    `graph_release_mismatch` and never reaches this test. That is the
    honest word for it: ids checked against a list built from a release
    the model was not answering in would be a membership verdict on the
    wrong campus.

    **AND THERE IS NO `is None` SKIP HERE, WHICH IS THE ONE PLACE THIS
    PARTS FROM F-8.** F-8 skips an unseeded campus because a missing
    release gives it *nothing to compare against*. This has something: an
    EMPTY list is a real answer, the model was shown it, and his text's
    rule against it is exact — nothing is on an empty list, so the honest
    reply is `[]`. Skipping would leave the phantom hole wide open on
    precisely the campus least able to notice.

    **SHAPE DECIDES FIRST; MEMBERSHIP DECIDES THE REST — AND THE ORDER
    WAS THE OTHER WAY ROUND, WHICH WAS A HOLE** (the re-door's b47667c
    F1, LIVE on main until 0111). This paragraph used to read *"an
    address or a telephone number is refused by the membership test alone
    — neither is on any campus list"*, and that sentence was FALSE.
    `graph_nodes.node_id`'s only law was `^[!-~]{1,64}$` (0045), so
    `mallory.witness@example.edu` and `+1-555-0142` were LAWFUL node ids;
    releases are DOCUMENT-DERIVED (0032's provenance is a facilities-plan
    PDF), so one arriving in a release is not a fantasy. Seeded in the
    release in force, such an id renders into the U3/U8 prompts, the
    model echoes it back as rank 1, **membership PASSES**, and the shape
    test — running over `unknown` only — never looked at it. The pass
    sealed `route='continue'` and a way to reach a person reached
    `route_card` as a claim in a table that forbids repair.

    So the shape is asked FIRST and of EVERY ref the model handed back.
    **Membership cannot launder a person.** What it costs is a lawful
    node id that happens to look like an address, and after 0111 the
    graph refuses to hold one: its CHECK refuses `@`, the phone shape
    family, `555-01xx` and the dialling schemes (`tel:` `sms:` `mailto:`
    `callto:`) at the source. The two laws are written to agree, and
    the agreement is not assumed here: this seam refuses the shape
    whatever the graph holds, so a release that predates 0111 — or any
    shape the CHECK's regexes miss that `pii.addresses_a_person` names —
    is caught at the answer even when it was lawful at the source. The
    WORD still matters —
    `unknown_entity` reads as a resolution miss, and a record that files
    §5.1's *"never a recipient list"* under "typo" is how nobody learns
    the door is open.

    **THE FICTIONAL EXEMPTION IS DELIBERATELY NOT APPLIED**, and that is
    why this reads `pii.addresses_a_person` (the shape — `PHONE`, the
    `tel:`/`sms:` schemes and the register's own seven-digit form) rather
    than `pii.non_fictional_pii` (the shape MINUS the register).
    `@example.edu`
    and `555-01xx` are the only person-shapes this system may hold, so
    they are the only ones its own corpus and its own model runs can
    produce; a check that exempted them would be a check that can never
    fire. `_groups_are_not_people` refuses the fictional register on the
    sibling field for the same reason — its own witness is
    `j.okonkwo@example.edu`. `affected_entities` cannot borrow the REST of
    that validator: its digit-and-hyphen clause exists because a GROUP
    must never read like an identifier, and here an identifier is the
    lawful content — `asset-elev-aspen-3` is the answer, not the offence.
    On U3 the same word carries further: `entity_ref` is one step from
    `route_card`, so an address there is a way to reach a person sitting
    in the field that decides who is reached.

    **AND IT CANNOT LIVE IN THE CONTRACT, FOR TWO MEASURED REASONS.**
    `contracts.py` is db-blind — it never sees a campus list — so the
    membership half is not expressible there at all (`_no_question_when_
    they_may_be_in_danger` gives the same reason for the same seam). And
    `parse_response` collapses EVERY `ValidationError` to
    `Abstained(cause="invalid_output", detail="N field(s) off contract")`
    with **`failure_kind=None`** — so a validator raise seals a law-
    refusal as an anonymous schema failure, which is the exact thing
    `failure_kind` was minted to prevent ("what keeps the unerasable row
    from reading like an ordinary schema failure"). One home, two named
    kinds, both written where a kind can be written at all.

    The refusal shape is the neighbours': `invalid_output` +
    `failure_kind`, a verdict ON THE ANSWER — excluded BY NAME from
    §5.1a(iv)'s outage set, which is right here too: a model naming a
    place that does not exist is not a provider outage and must not floor
    an LEP card.

    **AND THE CAVEAT ON THAT SENTENCE, STATED RATHER THAN LEFT TO BE
    DISCOVERED** (the re-door's b47667c F3). `invalid_output` is excluded
    from the outage set BY CAUSE — `card_triage_signals` (0018) matches
    causes, and this is not one of them — but the abstention still COUNTS
    in `steps_degraded`, and that count has its own §5.1a(iv) floor at
    FOUR. So three transport failures plus one phantom-id refusal do
    floor an LEP card, on a pass where only three steps met a provider.
    **The count is left alone deliberately, and the maker names why**:
    the two directions are not symmetric. Over-counting floors a card —
    it reaches a NAMED HUMAN sooner, which is the direction §5.1a fails
    toward on purpose. Under-counting would leave a card whose model
    answered four steps badly sitting in the automatic lane, and a pass
    with four refused steps IS a degraded pass whatever refused them. The
    `steps_degraded` list is also SEALED into the pipeline event, so
    thinning it would change what an unerasable row says about a pass
    that really did degrade. The honest cure for a false floor is the
    floor's own reading, and that is 0018's to make, not this seam's.

    **The offending ids are NOT echoed into `detail`** —
    model-authored bytes, and this module has nowhere shreddable to keep
    them (`parse_response`'s rule for an invented leaf). The SIZE of the
    list we showed is ours and is named instead, which is the half an
    operator actually needs: `0` says the campus was never seeded, and
    any other number says the model was shown a list and went outside it.
    """
    if step not in ("u3", "u8") or isinstance(output, Abstained):
        return output
    refs = ([c.entity_ref for c in output.candidates] if step == "u3"
            else output.affected_entities)
    # **THE SHAPE TEST RUNS OVER EVERY REF, NOT OVER THE REFUSED ONES.**
    # It read `unknown` alone, on the premise one line up that an address
    # is refused by membership anyway — and that premise was FALSE:
    # `graph_nodes.node_id`'s only law was `^[!-~]{1,64}$` (0045), so
    # `mallory.witness@example.edu` was a LAWFUL node id, and a release is
    # document-derived (0032's provenance is a facilities-plan PDF). Seed
    # one, have the model echo it back, and membership PASSED — the shape
    # half never ran, the pass sealed `route='continue'`, and a way to
    # reach a person rode into `route_card` as a CLAIM. **MEMBERSHIP
    # CANNOT LAUNDER A PERSON**, so the shape is asked first and of
    # everything. 0111 refuses these ids at the graph's own source; this
    # is the same law where the model's answer arrives.
    person = [e for e in refs if addresses_a_person(e)]
    if person:
        return Abstained(
            cause="invalid_output", failure_kind="entity_addresses_a_person",
            detail=f"{step.upper()} named {len(set(person))} identifier(s) "
                   "shaped like a way to REACH A PERSON — an address, a "
                   "telephone number or a dialling URI. §5.1: a U-step "
                   "claim is never a recipient list, and `entity_ref` is "
                   "one step from `route_card`; being ON the campus list "
                   "does not make one lawful")
    unknown = [e for e in refs if e not in on_the_list]
    if not unknown:
        return output
    return Abstained(
        cause="invalid_output",
        failure_kind="unknown_entity",
        # `len(set(...))` and not `len(...)`: a model that echoed one
        # phantom three times put "3 identifiers" into a row that can
        # never be repaired, and an operator reads that as three places
        # (f89d4c7 F-3).
        detail=f"{step.upper()} named {len(set(unknown))} identifier(s) that "
               f"are not on the campus list it was shown ({len(on_the_list)} "
               "places and things); an entity this campus does not have "
               "resolves to no edge and no people")


def parse_captured_response(step, response, captured):
    output = parse_response(step, response, dict(captured.taxonomy_leaves))
    output = _the_graph_release_must_be_the_one_in_force(step, output, captured.graph_release)
    return _an_identifier_must_be_on_the_list(step, output, {node for node,_ in captured.graph_nodes})
