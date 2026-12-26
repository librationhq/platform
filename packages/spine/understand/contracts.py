"""§5.1's eight steps as TYPES — the injection firewall, by architecture.

The law this file is: "No U-step has tools; **no U-step output reaches
the action plane except through the typed decision layer (E5.2 — this is
the injection firewall, by architecture)**." A firewall made of prompt
instructions is a wish; a firewall made of types is a wall. So every
model call in this pipeline lands in one of these shapes or it lands
nowhere.

THREE LAWS ARE ENCODED HERE, not merely honoured:

1. **CLAIMS, NOT FACTS** (E6.1: "everything here is a *claim* until
   corroborated or ratified"). Nothing in this module is named as a
   finding, a decision, or a recipient. `U8` in particular carries a
   radius HYPOTHESIS — §5.1's table says in its own words "a claim for
   §5.5's deterministic engine — **never a recipient list**" — so there
   is no field here that could hold one.

2. **ABSTENTION IS A MEMBER, not an error.** §5.1: a timeout or a
   `stop_reason: refusal` "⇒ the step yields `abstained` and the card
   routes to **triage_review** with everything gathered so far shown to
   the operator *as claims* — the system degrades to a good inbox,
   never to silence." A pipeline that can only succeed or raise has no
   way to say "I don't know", and the operator gets silence instead of
   a partial card. So `Abstained` is a first-class member of every
   step's output union, carrying WHY.

3. **`extra="forbid"` EVERYWHERE, and that is the firewall's teeth.** A
   model that returns a field nobody asked for is not producing a
   richer answer; it is producing an unvalidated one. Forbidding extras
   means such a response fails validation and the step ABSTAINS —
   loudly, into the operator's inbox — rather than the extra field
   riding into the action plane inside an otherwise-valid object.

WHAT IS NOT HERE, deliberately: no prompts, no model client, no
thresholds. Thresholds are Registry values proposed at eval-set birth
(§5.1), and a type file that hardcodes one would make a judgment the
Registry owns.
"""
from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, PrivateAttr, field_validator

from packages.spine.pii import addresses_a_person

#: every step's schema forbids extras — see law 3 above.
#:
#: **AND FROZEN SINCE 2026-08-21 (the re-door's c9f0232 F6).** A sealed claim
#: is the unerasable record of what the model said; the ROUTE — `_gated`,
#: `_needs_an_operator`, the abstention `causes` — is computed from the SAME
#: objects AFTER the seal, and `pipeline._round_prompts` was handing those
#: live objects to a caller-supplied prompt builder. A builder that set
#: `claims["u1"].campus_relevant = True` moved the route while the sealed row
#: kept saying the opposite: the card goes to `continue` and the record says
#: it should have gone to a human. `frozen=True` refuses the assignment at
#: the model, for every claim, every abstention and both candidate rows —
#: nothing in `packages/` mutates one, so this costs the product nothing and
#: makes the intent law rather than etiquette. The builder is ALSO handed a
#: deep copy now (`pipeline._round_prompts`); the two are belt and braces,
#: because `frozen` refuses REBINDING and a list field's contents are a
#: different reach.
_STRICT = ConfigDict(extra="forbid", frozen=True)

STEPS = ("u1", "u2", "u3", "u4", "u5", "u6", "u7", "u8")


class EvaluatedFields:
    """Which fields of a claim the step that produced it evaluated (#800).

    The runner evaluates every field of a result it returns, its defaults
    included, and records that here. A claim validated from a record, or a
    receipt's typed view, carries none, so a field its record omitted stays
    unobserved. The record travels with the claim through copies and
    pickling, never through JSON or validation input. It is an annotation,
    not part of the claim's value: any two compare equal, so claims still
    compare, hash and serialize by their fields alone.
    """

    __slots__ = ("names",)

    def __init__(self, names=()):
        object.__setattr__(self, "names", frozenset(names))

    def __setattr__(self, name, value):
        raise AttributeError("EvaluatedFields is immutable")

    def __eq__(self, other):
        return True if isinstance(other, EvaluatedFields) else NotImplemented

    def __hash__(self):
        return 0

    def __reduce__(self):
        return EvaluatedFields, (tuple(sorted(self.names)),)

    def __repr__(self):
        return f"EvaluatedFields({sorted(self.names)!r})"


_NOT_EVALUATED = EvaluatedFields()


def _restore_claim(self, state) -> None:
    """Restore a pickled claim. One pickled before claims carried
    `EvaluatedFields` has no private state; it gets the default, so it
    compares equal to the same claim made now and establishes only the
    fields set on it."""
    BaseModel.__setstate__(self, state)
    if self.__pydantic_private__ is None:
        object.__setattr__(self, "__pydantic_private__", {"_evaluated_fields": _NOT_EVALUATED})


def evaluated_fields(claim) -> frozenset[str]:
    """The fields the producing step evaluated; empty unless `claim` is, or copies, a runner result."""
    evaluated = (getattr(claim, "__pydantic_private__", None) or {}).get("_evaluated_fields")
    return evaluated.names if isinstance(evaluated, EvaluatedFields) else frozenset()


class Abstained(BaseModel):
    """A step declining to answer. A first-class outcome, never an error.

    `cause` is not decoration: §5.1 routes on it. `breaker_open` means
    the provider health state opened the circuit AHEAD of per-step
    timeouts, so the step was never attempted; `first_progress` means no
    first token arrived inside the Registry-seeded budget and the call
    was aborted to keep the ≤5s promise; `hard_timeout` is the 30s
    backstop, which §5.1 says is "never the detection mechanism" — if it
    is ever the common cause, the breaker is not doing its job.

    **`not_dispatched` EXISTS BECAUSE A DOOR CAUGHT THIS ROW LYING.**
    The causes above are all claims about the WIRE — the provider was
    asked and did not answer well enough. When the runner's own thread
    pool was saturated, a step that never left the process was sealed as
    `first_progress` with a latency of 4003ms and a real pinned model
    id, in a table where UPDATE raises. Four cards against a provider
    answering in 50ms produced eight such rows. So the local failure has
    its own cause, it never feeds the breaker (a provider cannot be
    blamed for a queue it never saw), and the seam is now explicit: the
    causes above are about something that happened on the wire, this one
    is about us.

    **AND `refusal` MEANS THE MODEL DECLINED — NOTHING ELSE.** It
    carried every transport failure too (connection refused, 401, 429,
    500, DNS), and one literal meaning two things is not a naming
    problem here: §5.1a(iii) floors a REFUSAL into the protected triage
    lane because "safety refusals correlate with exactly the most
    alarming content", and a door measured what the conflation then did
    — six unrelated cards, one connection error each, no outage at all,
    floored AHEAD OF AN UNDERSTOOD GAS-LEAK CARD, which went from first
    in the queue to last of seven. A dead provider says nothing whatever
    about a report's content. `transport_error` is the wire's failure
    and carries no such inference.

    The Anthropic (`stop_reason == "refusal"`) and OpenAI-compatible
    (`delta.refusal`, `message.refusal`, `finish_reason` in
    `{"content_filter", "refusal"}`) providers convert their trusted
    native refusal signals to this typed result only after transport
    completes. A row sealed by a provider that did not read that signal
    records the same wire as `invalid_output`, because its empty text is
    off contract. A model's refusal JSON remains rejected.

    **`spend_ceiling` IS A BUDGET, NOT A WIRE FACT.** Every cause above is
    about a step that was attempted, or the provider's health, or the
    runner's own thread pool. `spend_ceiling` is none of those: the model
    was NOT called because this tenant's calendar-month spend has reached
    the ratified ceiling (0080, slate I). It is deliberately its own word
    and not `breaker_open`, because a human triaging a budget-stopped card
    — "raise the ceiling, or wait for the month to reset" — must tell it
    from an unhealthy provider, the exact conflation the `not_dispatched`
    and `refusal` doors were built to forbid. It carries NO §5.1a floor: a
    budget stop is an operational task, never a signal about a report's
    content, so the card lands in ordinary triage at its own submit-time
    rank, never ahead of a real incident. The word and the $200/mo ceiling were RATIFIED by the founder (card 7,
    2026-08-08); the per-MTok rates remain per-route facts from published
    vendor prices.
    """

    model_config = _STRICT
    _evaluated_fields: EvaluatedFields = PrivateAttr(default=_NOT_EVALUATED)
    __setstate__ = _restore_claim

    abstained: Literal[True] = True
    cause: Literal["refusal", "transport_error", "first_progress",
                   "hard_timeout", "breaker_open", "invalid_output",
                   "low_confidence", "not_dispatched", "spend_ceiling",
                   # THE TENTH WORD, FOUNDER-MINTED 2026-08-26 (D-135):
                   # the CARD's landing promise came due (AC-5's 5s,
                   # BUDGETS["card_landing_seconds"]) and the pass
                   # abandoned the wait. Not the wire's failure and not
                   # a step budget — the card's own law. Never feeds
                   # the breaker.
                   "card_deadline"]
    detail: str | None = None
    #: **A MACHINE TOKEN THAT REACHES THE ROW.** `detail` is in
    #: `runs._PROSE_FIELDS` and is WITHHELD before the INSERT — rightly,
    #: since it can carry a model's words — so a door measured the named
    #: 529, the silent hangup, the oversized stream and the PRE-CURE row
    #: sealing byte-identical. The cure that was supposed to tell them
    #: apart stopped one layer short of the table it was about.
    #:
    #: This field is closed vocabulary by construction: the vendor's own
    #: error `type` (`overloaded_error`), or a word this repo chose. It
    #: never carries member content or a model's prose, which is why it
    #: may survive where `detail` may not — and it is bounded so a
    #: hostile provider cannot write an essay into an unerasable row.
    failure_kind: str | None = Field(default=None, max_length=64)


#: **THE ONLY CAUSE A MODEL MAY RETURN.** Law 2 above says abstention is
#: "a first-class member of every step's output union" — and until this
#: constant existed that was true of the RUNNER only: `parse_response`
#: validated against `CLAIM_TYPES[step]` alone, so a model that emitted
#: `{"abstained": true, …}` FAILED validation and sealed `invalid_output`.
#: Five of the eight steps (U4·U5·U6·U7·U8) had no other channel either —
#: U1 has `campus_relevant: false`, U2 has the release's `unknown`, U3 has
#: `no_match`, and the rest had to answer under total doubt. A schema that
#: forbids "I don't know" is the opposite of the honest-AI principle, and
#: no prompt can teach an abstention the contract cannot express.
#:
#: **EVERY OTHER CAUSE IS A FACT ABOUT THE WIRE, THE RUNNER, OR THE
#: BUDGET, AND A MODEL MUST NOT ASSERT ONE INTO AN UNERASABLE ROW.**
#: `breaker_open`/`not_dispatched`/`spend_ceiling`/`card_deadline` are OUR state;
#: `transport_error`/`first_progress`/`hard_timeout` are the wire's;
#: `invalid_output` is a verdict ON the model, not one FOR it. `refusal`
#: stays the client's to read from a `stop_reason` (see `Abstained`):
#: §5.1a(iii) floors a refusal into the protected triage lane, so a
#: self-reported one would let a report sort itself ahead of a gas leak.
#: `low_confidence` was minted for exactly this meaning and had no
#: producer anywhere in the repo until now.
MODEL_DECLINABLE_CAUSES = frozenset({"low_confidence"})


class _Claim(BaseModel):
    """Common shape: every step says how sure it is and why.

    `rationale` is required on every claim because an operator reading
    a card in `triage_review` is reading CLAIMS, and a claim with no
    reasoning is an assertion wearing a confidence score.
    """

    model_config = _STRICT
    _evaluated_fields: EvaluatedFields = PrivateAttr(default=_NOT_EVALUATED)
    __setstate__ = _restore_claim

    rationale: str = Field(min_length=1)
    confidence: float = Field(ge=0.0, le=1.0)


class U1Relevance(_Claim):
    """Relevance & emergency screen. Gates the whole DAG.

    NOTE what is absent: no disposition. §5.1 makes `not_campus`
    "operator-ratified in v1 (the AI proposes; a human owns the
    verdict)" — so this type can propose `campus_relevant=False` and
    cannot dispose of anything. Rejection is a verdict too (Goal §4.2),
    and verdicts belong to people.

    `emergency_like` is recall-biased toward 911 by §5.1a's floor, which
    runs BENEATH this model call and cannot be talked out of firing.
    """

    campus_relevant: bool
    emergency_like: bool
    category_hint: str | None = None
    #: TRV-1 — the E6.4-typed accusation-bearing/conduct-describing
    #: determination the TCR-1 predicate consumes.
    person_implicating: bool


class U2Classification(_Claim):
    """Issue type from the ratified taxonomy, or `unknown`.

    The leaf is carried as a string and validated against the RATIFIED
    RELEASE at the boundary, not against a list frozen into this file:
    the taxonomy is data (0005 seeds 36 routing leaves + a non-routing
    `unknown`), and a type that hardcoded it would be a second source of
    truth for a vocabulary the release already owns.
    """

    leaf: str = Field(min_length=1)


class EntityCandidate(BaseModel):
    """A ranked graph-entity candidate. NEVER a guess (§5.1)."""

    model_config = _STRICT

    entity_ref: str = Field(min_length=1)
    rank: int = Field(ge=1)
    score: float = Field(ge=0.0, le=1.0)


class U3Resolution(_Claim):
    """Ranked candidate graph entities, or `no_match`. NEVER a guess.

    §5.1: "Ambiguity above threshold → operator disambiguation task;
    **never a guessed entity**. Resolution records the graph version
    used." So the graph release is part of the claim, not ambient.
    """

    graph_release_ref: str = Field(min_length=1)
    #: RANKED, with a per-candidate score: §5.1's gate is "ambiguity
    #: above threshold → operator disambiguation", which is a function
    #: of the top-1/top-2 gap and cannot be computed from the claim's
    #: single confidence. Bare strings made that gate uncomputable.
    candidates: list[EntityCandidate] = Field(default_factory=list)
    no_match: bool = False


class U4Urgency(_Claim):
    """Bounded urgency + safety-adjacent flag + TRV-1 refinement."""

    urgency: Literal["routine", "elevated", "urgent", "critical"]
    safety_adjacent: bool
    #: TRV-1: U4 may RAISE U1's determination, never lower it. The rule
    #: itself is `reconcile_person_implicating` below — a bool here
    #: cannot enforce a direction on its own.
    person_implicating: bool


class DuplicateCandidate(BaseModel):
    """One candidate: its REFERENCE and its EVIDENCE, kept apart.

    W6-3/W7-5 require the reference (id + hash) and the paraphrased
    evidence to render to DIFFERENT roles. One list of bare strings
    cannot carry that split, and whoever wired it would have had to
    cram prose into the id — after which the non-cleared render could
    not be produced without parsing a string back apart.
    """

    model_config = _STRICT

    card_ref: str = Field(min_length=1)
    rank: int = Field(ge=1)
    evidence: str = Field(min_length=1)


class U5Duplicates(_Claim):
    """Ranked duplicate candidates with per-candidate evidence.

    Merge is operator-ratified in v1 (§5.1), so nothing here merges.
    """

    candidates: list[DuplicateCandidate] = Field(default_factory=list)


class U6MissingInfo(_Claim):
    """What is missing, and a DRAFTED clarify question.

    §5.1: "drafted ≠ sent". The clarify send is its own send class with
    its own lock, operator-approved in v1 — so this type carries a
    draft and has no field that could mark it sent.
    """

    missing: list[str] = Field(default_factory=list)
    drafted_question: str | None = None


class U7PacketDraft(_Claim):
    """The Work-Order Packet — **all TWELVE of D-047's fields**.

    D-047 §1 committed "Goal §4.4's twelve packet fields → §5.1 U7
    (verbatim-faithful, ALL TWELVE, in order)". The first version
    carried eight, and the two encoded laws then collided: with
    `extra="forbid"`, a model that answered the LAW was rejected and
    the step ABSTAINED. A schema that refuses the correct answer is not
    a strict schema, it is a wrong one.
    """

    issue_description: str = Field(min_length=1)
    location_or_asset: str | None = None
    submitted_proof: list[str] = Field(default_factory=list)
    source_and_timestamp: str | None = None
    #: **STRUCK. A HUMAN FILLS THESE TWO** — founder ruling C5-4,
    #: `A40-PROMPT-RAT 2026-08-14`: *"Both stay null — a human fills
    #: them."* They were merely OPTIONAL, which is not the same law: a
    #: model could fill either, and both SURVIVE THE SEAL (they are not
    #: in `runs._PROSE_FIELDS`) into a row that forbids repair. See
    #: `_the_struck_fields_are_a_humans` below for the enforcement.
    responsible_team: str | None = None
    priority: str | None = None
    duplicate_links: list[str] = Field(default_factory=list)
    missing_information: list[str] = Field(default_factory=list)
    affected: list[str] = Field(default_factory=list)
    recommended_first_action: str | None = None
    policy_flags: list[str] = Field(default_factory=list)
    proof_trail_from_intake: list[str] = Field(default_factory=list)

    @field_validator("responsible_team", "priority")
    @classmethod
    def _the_struck_fields_are_a_humans(cls, v, info):
        """C5-4 ENFORCED, not merely asked for in a prompt.

        The ruling struck both fields to `null`, and the sheet that
        carried it left them `str | None` — *optional*, which is a
        request. A prompt that says "answer null" is a wish; a model
        that answers anyway wrote into `spine.ai_runs`, and BOTH of
        these are among the four U7 fields that SURVIVE the seal into a
        row where UPDATE raises.

        Each has its own reason and neither is a style preference.
        `responsible_team` is a ROUTING answer and §5.2 is one sentence:
        *"AI never routes — it classified; the graph routes."* A model's
        team name in the permanent record sits beside the graph's real
        one, unattributable and unrepairable. `priority` HAS NO RATIFIED
        VOCABULARY anywhere in the release (the urgency enum is U4's and
        is a different question), so any word here is a vocabulary a
        machine minted into a permanent row.

        **THE VERDICT IS `invalid_output`, DECLARED RATHER THAN
        INVENTED.** A ValidationError from this raise reaches
        `runs.parse_response`, which returns
        `Abstained(cause="invalid_output")` — and that is the honest
        word for what happened: this is a verdict ON the model ("it
        answered, just badly"), not a fact about the wire, the runner or
        the budget. It is excluded BY NAME from §5.1a(iv)'s outage set,
        which is right — a model filling a struck field is not an
        outage and must not floor an LEP card ahead of a real one. A
        NEW cause word would have been a ratified-vocabulary act, and
        the four existing verdicts that are not `invalid_output` are all
        claims about something other than the answer.

        **AND IT ABSTAINS THE WHOLE STEP, which is the house law here,
        not a severity choice.** `extra="forbid"` already loses an
        entire claim for one unasked-for key, and `_groups_are_not_
        people` two types down already abstains U8 whole for one bad
        group string. Nulling the field and keeping the rest would be
        this machine silently rewriting a model's answer, which is the
        one thing the record may never do.
        """
        if v is not None:
            raise ValueError(
                f"{info.field_name} is struck: a human fills it (C5-4, "
                "A40-PROMPT-RAT 2026-08-14). §5.2 — the AI never routes, "
                "and `priority` has no ratified vocabulary; both survive "
                "into a row that can never be repaired")
        return v


def is_not_a_group(name: str) -> bool:
    """A way to reach a person, or a name that reads like an identifier
    (a digit beside a hyphen, which U8's ratified turn rejects)."""
    return addresses_a_person(name) or (
        any(c.isdigit() for c in name) and "-" in name)


class U8ImpactHypothesis(_Claim):
    """A radius HYPOTHESIS for §5.5's deterministic engine.

    §5.1's own words: "**A claim for §5.5's deterministic engine —
    never a recipient list.**" `suggested_groups` are GROUP HINTS —
    categories of people, never people — and `extra="forbid"` is what
    stops a model from smuggling a `recipients` field in beside them.
    """

    affected_entities: list[str] = Field(default_factory=list)
    #: NAMED AS THE LAW NAMES IT. The first version called this
    #: `suggested_groups` — not for clarity, but because my own test
    #: asserted no field name contained "recipient", so the law's own
    #: wording would have failed it. Renaming the code to satisfy a weak
    #: test is the tail wagging the dog twice over.
    suggested_recipient_groups: list[str] = Field(default_factory=list)

    @field_validator("suggested_recipient_groups")
    @classmethod
    def _groups_are_not_people(cls, v: list[str]) -> list[str]:
        """§5.1: "never a recipient list" — enforced, not asserted.

        A field-name check proved nothing: the old test passed while
        `suggested_groups=["j.okonkwo@example.edu", "+1-555-0142"]`
        validated cleanly. GROUPS are categories of people; a thing that
        can be delivered to is a recipient, and §5.5's deterministic
        engine — not this claim — decides who receives anything.
        """
        for g in v:
            if is_not_a_group(g):
                raise ValueError(
                    f"{g!r} addresses a person, not a group — §5.5 "
                    "resolves recipients, never a U-step claim")
        return v


#: step → the claim type that step may produce. A step's output is
#: always `that type | Abstained`.
CLAIM_TYPES: dict[str, type[_Claim]] = {
    "u1": U1Relevance, "u2": U2Classification, "u3": U3Resolution,
    "u4": U4Urgency, "u5": U5Duplicates, "u6": U6MissingInfo,
    "u7": U7PacketDraft, "u8": U8ImpactHypothesis,
}


def person_implicating(*outputs) -> bool | None:
    """TRV-1: **any step may RAISE; no step may LOWER.** `None` = nobody
    answered.

    Written as a variadic reader of `person_implicating` rather than a
    two-argument function, because the first version's signature
    advertised an asymmetry its body did not have: `or` is symmetric, so
    passing U4 where U1 was expected changed nothing about the logic and
    everything about the annotation — while `isinstance` silently
    reported "not person-implicating" for BOTH arguments swapped. An
    order-free reader cannot be called wrongly.

    **THE `None` IS THE WHOLE P0.** The first version returned `bool`,
    so an all-abstained pipeline — §5.1: breaker open ⇒ U-steps are
    "skipped immediately" — returned exactly what "every step said no"
    returns. Model provider down therefore meant the reporter shield
    silently STOPPED ELEVATING, in the window §5.1a calls most
    dangerous. Worse, my own test asserted that answer was correct:
    the test pinned the bug as law.

    `None` means NO MACHINE DETERMINATION EXISTS. TRV-2 supplies it
    from the triage operator's ratified claims, and §5.0's rule for
    genuine ambiguity is that elevation fails SAFE. A caller must
    therefore treat `None` as "ask a human", never as "no".
    """
    seen = [getattr(o, "person_implicating", None) for o in outputs]
    answered = [v for v in seen if v is not None]
    if not answered:
        return None
    return any(answered)
