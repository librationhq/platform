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

from pydantic import BaseModel, ConfigDict, Field

#: every step's schema forbids extras — see law 3 above.
_STRICT = ConfigDict(extra="forbid")

STEPS = ("u1", "u2", "u3", "u4", "u5", "u6", "u7", "u8")


class Abstained(BaseModel):
    """A step declining to answer. A first-class outcome, never an error.

    `cause` is not decoration: §5.1 routes on it. `breaker_open` means
    the provider health state opened the circuit AHEAD of per-step
    timeouts, so the step was never attempted; `first_progress` means no
    first token arrived inside the Registry-seeded budget and the call
    was aborted to keep the ≤5s promise; `hard_timeout` is the 30s
    backstop, which §5.1 says is "never the detection mechanism" — if it
    is ever the common cause, the breaker is not doing its job.
    """

    model_config = _STRICT

    abstained: Literal[True] = True
    cause: Literal["refusal", "first_progress", "hard_timeout",
                   "breaker_open", "invalid_output", "low_confidence"]
    detail: str | None = None


class _Claim(BaseModel):
    """Common shape: every step says how sure it is and why.

    `rationale` is required on every claim because an operator reading
    a card in `triage_review` is reading CLAIMS, and a claim with no
    reasoning is an assertion wearing a confidence score.
    """

    model_config = _STRICT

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


class U3Resolution(_Claim):
    """Ranked candidate graph entities, or `no_match`. NEVER a guess.

    §5.1: "Ambiguity above threshold → operator disambiguation task;
    **never a guessed entity**. Resolution records the graph version
    used." So the graph release is part of the claim, not ambient.
    """

    graph_release_ref: str = Field(min_length=1)
    candidates: list[str] = Field(default_factory=list)
    no_match: bool = False


class U4Urgency(_Claim):
    """Bounded urgency + safety-adjacent flag + TRV-1 refinement."""

    urgency: Literal["routine", "elevated", "urgent", "critical"]
    safety_adjacent: bool
    #: TRV-1: U4 may RAISE U1's determination, never lower it. The rule
    #: itself is `reconcile_person_implicating` below — a bool here
    #: cannot enforce a direction on its own.
    person_implicating: bool


class U5Duplicates(_Claim):
    """Ranked duplicate candidates with per-candidate evidence.

    Merge is operator-ratified in v1 (§5.1), so nothing here merges.
    """

    candidates: list[str] = Field(default_factory=list)


class U6MissingInfo(_Claim):
    """What is missing, and a DRAFTED clarify question.

    §5.1: "drafted ≠ sent". The clarify send is its own send class with
    its own lock, operator-approved in v1 — so this type carries a
    draft and has no field that could mark it sent.
    """

    missing: list[str] = Field(default_factory=list)
    drafted_question: str | None = None


class U7PacketDraft(_Claim):
    """The Work-Order Packet fields, drafted. Operator may edit."""

    issue_description: str = Field(min_length=1)
    location_or_asset: str | None = None
    responsible_team: str | None = None
    priority: str | None = None
    duplicate_links: list[str] = Field(default_factory=list)
    missing_information: list[str] = Field(default_factory=list)
    recommended_first_action: str | None = None
    policy_flags: list[str] = Field(default_factory=list)


class U8ImpactHypothesis(_Claim):
    """A radius HYPOTHESIS for §5.5's deterministic engine.

    §5.1's own words: "**A claim for §5.5's deterministic engine —
    never a recipient list.**" `suggested_groups` are GROUP HINTS —
    categories of people, never people — and `extra="forbid"` is what
    stops a model from smuggling a `recipients` field in beside them.
    """

    affected_entities: list[str] = Field(default_factory=list)
    suggested_groups: list[str] = Field(default_factory=list)


#: step → the claim type that step may produce. A step's output is
#: always `that type | Abstained`.
CLAIM_TYPES: dict[str, type[_Claim]] = {
    "u1": U1Relevance, "u2": U2Classification, "u3": U3Resolution,
    "u4": U4Urgency, "u5": U5Duplicates, "u6": U6MissingInfo,
    "u7": U7PacketDraft, "u8": U8ImpactHypothesis,
}


def reconcile_person_implicating(u1: U1Relevance | Abstained,
                                 u4: U4Urgency | Abstained) -> bool:
    """TRV-1: **U4 may RAISE U1's determination, never LOWER it.**

    Written as a function rather than trusted to callers because the
    direction is the whole law. `person_implicating` decides whether
    the reporter shield elevates (TCR-1), and a later step quietly
    clearing an earlier step's flag would un-shield a person who had
    already been judged to need it — the one direction that costs
    someone something.

    An abstaining step contributes nothing rather than false: a step
    that did not answer must never be read as having answered "no".
    """
    return bool(
        (isinstance(u1, U1Relevance) and u1.person_implicating)
        or (isinstance(u4, U4Urgency) and u4.person_implicating))
