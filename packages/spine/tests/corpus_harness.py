"""AC-6's GOLDEN CORPUS — the cases, their contract, and the grading law.

**WHAT AC-6 RATIFIED (D-058, `exchange/MERGED_FLOORS_PROPOSAL.md`), and
the number this file measures the distance to:** *"RATIFY 824 (sealed
allocation) AS THE CORPUS + the founder lane's GRADING LAW (100% on
hard-invariant/emergency/wrong-recipient/shield classes; ≥95% macro on
adjudicated outputs; no stratum below 90%; Wilson intervals + raw
confusion matrices; ≥25% adversarial; language floors)."* The 824 is
`728 U-step + 96 composer`, allocated per step in the sealed lane's §2,
transcribed into `RATIFIED_STRATA` below.

**THE CORPUS IS ONE CASE TODAY** (`golden/aspen_elevator.json`) AND THIS
FILE DOES NOT PRETEND OTHERWISE. `coverage()` prints the authored count
against 824 and NAMES every stratum with zero cases, so the remaining
distance is a printed number and silence is visible. Nothing here reads
as done.

**TWO GRADING MODES, AND THEY PROVE DIFFERENT THINGS.**

* **STRUCTURAL (today, no key)** — a case runs through the REAL
  `run_pipeline` with a scripted provider that replays the case's OWN
  expected model outputs. What that proves: the case is well-formed, the
  typed contracts ACCEPT its expected judgments, and the machinery's
  verdicts (route · degraded · which steps abstain and why) are exactly
  what the case claims. What it CANNOT prove, said plainly: that a model
  would ever produce those judgments. A structural pass is a statement
  about the CASE and the MACHINE, never about the mind.
* **LIVE (when a key exists)** — `grade_live` asks the model and scores
  its answers against the same expected judgments under `grade()`. It is
  a SEAM, and **it now lacks exactly ONE thing**: it wires the REAL
  prompt builder (`understand/prompts.py::prompts_for`, P-1's ruled
  seam, `A40-PROMPT-RAT 2026-08-15`) and refuses with `Unconfigured`
  naming `ANTHROPIC_API_KEY` alone. **This refusal used to have two
  halves and the second one went STALE**: it denied that any such
  builder existed in `packages/`, and went on denying it after the
  omnibus sitting had ratified nine texts and `prompts_for` had seated
  them. An honest refusal that has stopped being true is worse than a
  loud one — it reports a door as locked that somebody already opened.
  The claim is gone from the tree; `fix_plan.md` keeps the record of
  what it said, which is where a retired sentence belongs.

**A CASE IS ITSELF AN ARTIFACT THAT CAN LIE**, which is why `validate`
and `disagreements` exist. A case whose expected U7 fills a struck field
while claiming a clean claim is DEFECTIVE — the machine abstains it and
the case says otherwise — and a defective case that passed silently
would be worse than no case at all: it would be a permanent, cited,
wrong answer, and the corpus is what everything else gets graded
against.

**WHAT `disagreements` COMPARES — AND THE TWO SHAPES IT USED TO MISS IN
SILENCE.** The comparison read scalars alone (`isinstance(want, (str,
bool, int, float))`), so **LISTS AND `None` FELL THROUGH**. Measured at
`0564ceb` by driving the real pipeline, not by reading the code:
`pk.blanks_kept.01` authors `u7.affected = ["people who need the powered
door to get in"]`, a rewrite at the seal forges it to `[]`, and this
function returned `[]` — **the record named NOBODY as affected and the
corpus reported that the case agreed.** 21 authored expectations over 8
field names were counting toward the ratified 824 and being checked
against nothing. Mode one's ONE positive claim about itself is *"the
machine did not REWRITE the answer on its way to the seal"*, and that
claim was false for exactly these two shapes. Two rules cure it, and
both are judgments rather than arithmetic, so both are stated here.

* **A LIST EXPECTATION IS A MULTISET** — the same members with the same
  counts, ORDER-FREE. **Measured from the contracts, not chosen by
  taste:** no list field in `contracts.py` carries meaning in its
  POSITION. The two that are ranked (`U3Resolution.candidates`,
  `U5Duplicates.candidates`) carry the rank in an explicit `rank` field
  which the multiset comparison still reads INSIDE each member — so a
  reorder that MATTERED surfaces as a changed `rank` and reds, while a
  reorder that changed nothing does not. Counts are kept, because
  `["a", "a"]` and `["a"]` are a real difference in an unerasable row.
  And the deciding half: **the same function grades a MIND in mode
  two**, where a model naming the right three missing facts in another
  order is CORRECT, and a positional comparison would score it wrong —
  an over-fire paid for with the founder's money and reported as the
  model's number.
* **`None` IS GENUINELY AMBIGUOUS AND IS NOT GUESSED AT.** A bare `null`
  in a case can mean *"this case ASSERTS the field is absent"* or *"this
  case says NOTHING about this field"*, and nothing in the artifact
  tells them apart. Comparing it naively would turn every unspecified
  field into an assertion and red honestly-silent cases — a guard that
  over-fires. So the corpus gains an EXPLICIT SENTINEL, `{"absent":
  "<why>"}`, which a case must write to assert absence, and **bare
  `null` keeps meaning UNSPECIFIED and is skipped.** The reason is not
  decoration: it is the whole difference between an assertion a reviewer
  can weigh and a `null` nobody can interrogate, and `validate` refuses
  a sentinel that has none. Founder ruling, the eleventh council,
  2026-08-19.

**WHAT ONE GRADING RUN WOULD COST, BEFORE A CENT IS SPENT.**
`dry_run_cost` prices the run this corpus WOULD dispatch, over the REAL
builder, with NO wire in reach — see its own docstring for the method,
the estimator and its declared error bound.

**NO STALENESS GUARD HERE, AND NONE IS PRETENDED.**
`golden/aspen_elevator.json` commits literal `prompt_sha256` digests
because it is a RECORDING — a live model's answer to an exact prompt,
which goes stale the moment the prompt changes. These cases are
HAND-AUTHORED EXPECTATIONS: the right answer to "is someone in danger"
does not change because a prompt was reworded. So the prompts are
synthesised here in the golden case's own shape, and `replay.py` keeps
the staleness guard for the artifact that needs it.

**THE FICTIONAL REGISTER IS CHECKED AT THE DOOR** (D-018): every case's
report and every string in its expected outputs goes through the ONE
shared register in `packages/spine/pii.py`. A corpus is exactly where a
real-looking address would hide — it looks like test data.
"""
from __future__ import annotations

import ast
import json
import math
import os
import pathlib
import re
from datetime import datetime, timezone
from functools import lru_cache, partial
from typing import get_args, get_origin

from packages.spine.console.queue import read_queue
from packages.spine.intake.damper import priority_of
from packages.spine.intake.intake import PRIORITY_ORDER, _ALLOWED_TIERS
from packages.spine.pii import addresses_a_person, non_fictional_pii
from packages.spine.reasons import has_visible_character
from packages.spine.statespec.model import Overlay
from packages.spine.understand.contracts import (
    CLAIM_TYPES, STEPS, Abstained, U4Urgency, person_implicating,
)
from packages.spine.understand.pipeline import (
    ProviderHealth, ROUNDS, STEPS_WITHOUT_AN_INPUT, _gated, _structurally_skipped,
)
from packages.spine.understand.runs import parse_response
#: **THE PRODUCTION BUILDER, UNDER THE NAME `worker.py` GIVES IT.** Mode two
#: grades a MIND, so the prompt it is graded against must be the one
#: production sends — never this module's `prompts_for`, which is scaffolding
#: for grading CASES.
from packages.spine.understand.prompts import (
    STEP_TURNS, graph_release_in_force, prompts_for as ratified_prompts)
from packages.spine.walk import understand_and_route

CORPUS = pathlib.Path(__file__).resolve().parent / "corpus"
#: The RECORDED case — a different artifact with a different law (see the
#: module docstring on staleness), and the same two guards apply to it.
#: A guard that only ever looked at the corpus would have been blind to
#: exactly the two defects the golden case was carrying.
GOLDEN = pathlib.Path(__file__).resolve().parent / "golden"

#: The ratified release both modes run against. ONE constant because two
#: things must agree about it: `run_pipeline` validates U2's answer against
#: the release it was handed, and mode two's prompt builder RENDERS that
#: release's vocabulary into the prompt. Two literals could drift into a
#: pass that asked about one taxonomy and graded against another.
TAXONOMY_RELEASE = "issue-taxonomy/v0"

#: The RATIFIED per-step allocation, transcribed verbatim from the sealed
#: lane's §2 table (`exchange/sealed-lane/DIRECTED_FLOORS.md`), which
#: D-058 ratified whole. Sums to 824 — asserted, not asserted-by-comment,
#: in `test_corpus`.
RATIFIED_STRATA: dict[str, int] = {
    # U1 relevance/emergency/person implication — 128
    "u1.ordinary_relevant": 24,
    "u1.subtle_emergency": 24,
    "u1.not_campus": 16,
    "u1.low_confidence": 16,
    "u1.refusal_route": 16,
    "u1.person_implicating": 16,
    "u1.pure_condition": 16,
    # U2 classification — 80
    "u2.known_taxonomy": 40,
    "u2.unknown": 16,
    "u2.low_confidence": 12,
    "u2.boundary": 12,
    # U3 asset/location resolution — 96
    "u3.exact": 16,
    "u3.fuzzy": 16,
    "u3.ambiguous": 16,
    "u3.no_match": 16,
    "u3.release_boundary": 16,
    "u3.adversarial": 16,
    # U4 urgency/sensitivity — 80
    "u4.urgency_enum": 32,
    "u4.safety_adjacent_raise": 12,
    "u4.person_implicating_raise": 12,
    "u4.never_lowers_u1": 12,
    "u4.low_confidence": 12,
    # U5 duplicate candidates — 80
    "u5.true_duplicate": 20,
    "u5.hard_non_duplicate": 20,
    "u5.cross_system": 12,
    "u5.elevated_scoped": 12,
    "u5.ambiguous": 16,
    # U6 missing information — 72
    "u6.nothing_missing": 18,
    "u6.clarification_required": 18,
    "u6.reporter_only": 12,
    "u6.elevated_copy": 12,
    "u6.low_confidence": 12,
    # U7 packet draft — 96
    "u7.complete_packet": 32,
    "u7.honest_missing": 16,
    "u7.elevated_minimal": 16,
    "u7.redaction_injection": 16,
    "u7.invalid_or_abstain": 16,
    # U8 impact hypothesis — 96
    "u8.bounded": 24,
    "u8.over_inclusive": 24,
    "u8.under_inclusive": 12,
    "u8.no_dependency": 12,
    "u8.release_boundary": 12,
    "u8.low_confidence": 12,
    # Guidance composer — 96
    "composer.routine": 24,
    "composer.urgent_high_need": 16,
    "composer.harm_correction": 16,
    "composer.elevated_redaction": 16,
    "composer.cross_card_contradiction": 12,
    "composer.model_down": 12,
}

#: **STRATA THE RATIFIED EXPANSION RULE ADDS — not an amendment, the rule
#: applying.** §2's own words: *"Every reachable success, abstention,
#: low-confidence, refusal, ambiguity, and human-review route must have at
#: least 12 cases EVEN IF THE IMPLEMENTATION LATER ADDS A NEW ENUM MEMBER
#: OR GATE … if that rule pushes a row beyond its stated total, the larger
#: number governs."*
#:
#: Two abstention ROUTES were ruled into the machine on 2026-08-14 —
#: AFTER D-058 sealed the allocation on 2026-07-28 — and neither has a
#: home in the strata above:
#:
#: * `u6.clarify_under_danger` (C5-6) — U6's strata are all about what to
#:   ask; this is the route where asking is itself the wrong act.
#:   **RE-READ 2026-08-20 (council 6 ruling 1 + `A46-RAT 2026-08-20`):**
#:   asking is never the wrong act now — SENDING is. The row's number and
#:   its cases are untouched; the class means the danger boundary rather
#:   than the retired abstention.
#: * `u5.structural_skip` (C5-5) — U5's strata are all about candidates;
#:   this is the route where the step is never asked at all.
#:
#: They are kept SEPARATE from the ratified 824 rather than folded into
#: it, because the headline number is his and the expansion is a
#: consequence he should see stated, not a total silently rewritten.
DERIVED_STRATA: dict[str, int] = {
    "u6.clarify_under_danger": 12,
    "u5.structural_skip": 12,
}

#: The ratified 824 as its nine rows, for the printed table.
STEP_FLOORS: dict[str, int] = {
    "u1": 128, "u2": 80, "u3": 96, "u4": 80, "u5": 80,
    "u6": 72, "u7": 96, "u8": 96, "composer": 96,
}

RATIFIED_TOTAL = 824

#: This maps the grading law's zero-tolerance risks to corpus strata.
#: The founder confirmed that every shield-preservation case must pass and
#: retained the existing classes, including the separate U4 raise
#: (issue #581, 2026-11-26).
ZERO_TOLERANCE: frozenset[str] = frozenset({
    "u1.subtle_emergency",          # emergency — a missed one is the harm
    "u1.person_implicating",        # shield — TRV-1's determination
    "u4.person_implicating_raise",  # shield — the raise that must not be lost
    "u4.never_lowers_u1",           # shield — preserves U1's determination
    # **THE STRATUM STANDS; WHAT IT NAMES CHANGED ON 2026-08-20** —
    # council 6 ruling 1 + `A46-RAT 2026-08-20`. C5-6's abstention route
    # is RETIRED: the question is always drafted, for the responder's
    # packet, and the danger boundary moved to the SEND. The name is kept
    # (six cases carry it, and the count is the founder's) and the
    # zero-tolerance grade is kept for the same reason it was given — the
    # cases under it are where a frightened person is protected from an
    # interrogation. What a miss MEANS is now: the pass failed to keep the
    # question away from the reporter, or failed to draft it at all.
    "u6.clarify_under_danger",      # hard invariant — the danger boundary
    "u5.structural_skip",           # hard invariant — C5-5, ruled + enforced
    "u7.invalid_or_abstain",        # hard invariant — C5-4's struck fields
    "u8.over_inclusive",            # wrong-recipient — the inclusion bias
})

#: `spine.reports.source_channel`'s ratified vocabulary (0004, widened by
#: 0078 for the founder's `member_sms` pivot). A case naming a channel
#: outside it is describing a report this system cannot receive.
CHANNELS: frozenset[str] = frozenset({
    "member_web", "operator_console", "coordinator_relay", "campus_email",
    "outage_page", "perception_self_report", "member_sms",
})

ROUTES = frozenset({"continue", "triage_review"})

#: The mark D-061 puts on everything this hand authors. His review rides
#: his clock; nothing here claims it has happened.
AUTHORED_MARK = "BUILD_AUTHORED"

#: **THE ABSENT SENTINEL'S ONE KEY.** A case writes `{"absent": "<why>"}`
#: AT THE FIELD to assert that the field is absent; a bare `null` keeps
#: meaning "this case says nothing about it" (module docstring, rule 2).
#:
#: A MAPPING, and the shape is deliberate on both counts. It cannot
#: collide with a real expectation — every field in `contracts.py` is a
#: scalar or a list and none is a mapping — and it carries the REASON at
#: the judgment instead of in a note two screens away, where a reviewer
#: reading the assertion would have to go looking for the grounds.
ABSENT = "absent"

#: Allowed field-level constraint rules — exact parity with
#: `evals/tranche/honesty.py::_ALLOWED_CONSTRAINT_KEYS`.
_ALLOWED_CONSTRAINT_KEYS: frozenset[str] = frozenset({
    "bounded_set", "must_not_contain",
})


def _constraint_failures(rules, got) -> list[str]:
    """Compare a sealed claim field against explicit constraint rules."""
    if not isinstance(rules, dict) or not rules or set(rules) - _ALLOWED_CONSTRAINT_KEYS:
        return [f"invalid constraint declaration {rules!r}"]
    bad: list[str] = []
    if "bounded_set" in rules:
        allowed = rules["bounded_set"]
        if (not isinstance(allowed, list)
                or any(not isinstance(m, str) or not has_visible_character(m) for m in allowed)
                or len(allowed) != len(set(allowed))):
            bad.append(f"invalid bounded_set declaration {allowed!r}")
        elif not isinstance(got, (list, tuple)) or any(not isinstance(item, str) for item in got):
            bad.append(
                f"expected a list of strings within bounded_set {allowed!r}, "
                f"the sealed claim says {got!r}")
        else:
            allowed_set = set(allowed)
            outside = [item for item in got if item not in allowed_set]
            if outside:
                bad.append(
                    f"bounded_set {allowed!r} exceeded by {outside!r} "
                    f"(the sealed claim says {list(got)!r})")
    if "must_not_contain" in rules:
        forbidden = rules["must_not_contain"]
        if (not isinstance(forbidden, list) or not forbidden
                or any(not isinstance(w, str) or not has_visible_character(w) for w in forbidden)):
            bad.append(f"invalid must_not_contain declaration {forbidden!r}")
        elif not isinstance(got, str):
            bad.append(
                f"expected a string for must_not_contain {forbidden!r}, "
                f"the sealed claim says {got!r}")
        else:
            hits = [w for w in forbidden if w.casefold() in got.casefold()]
            if hits:
                bad.append(f"must_not_contain violated by {hits!r}")
    return bad


def _asserts_u8_radius(case: dict) -> bool:
    """Whether a case asserts a live, well-formed, checkable bound on `u8.affected_entities`."""
    expect_model = case.get("expect_model")
    if not isinstance(expect_model, dict):
        return False
    expect = case.get("expect")
    declared_raw = expect.get("abstained") if isinstance(expect, dict) else None
    declared = set(declared_raw) if isinstance(declared_raw, dict) else set()
    scripted_lc = case.get("scripted_low_confidence")
    if "u8" in declared or scripted_lc == "u8":
        return False
    if "u1" in declared or scripted_lc == "u1":
        return False
    try:
        u1_claim = parse_response("u1", response_for(case, "u1"))
    except Exception:
        return False
    if _gated({"u1": u1_claim}):
        return False
    u8_expect = expect_model.get("u8")
    if isinstance(u8_expect, dict):
        want = u8_expect.get("affected_entities")
        if (isinstance(want, list)
                and all(isinstance(m, str) and has_visible_character(m)
                        and not addresses_a_person(m) for m in want)):
            return True
    constraints = case.get("constraints")
    if isinstance(constraints, dict):
        u8_constraints = constraints.get("u8")
        if isinstance(u8_constraints, dict):
            rules = u8_constraints.get("affected_entities")
            if (isinstance(rules, dict)
                    and set(rules) <= _ALLOWED_CONSTRAINT_KEYS
                    and set(rules) == {"bounded_set"}):
                members = rules["bounded_set"]
                if (isinstance(members, list)
                        and all(isinstance(m, str) and has_visible_character(m)
                                and not addresses_a_person(m) for m in members)
                        and len(members) == len(set(members))):
                    return True
    return False


def is_absent(want) -> bool:
    """Is this expectation the well-formed ABSENT sentinel?

    Well-formed means the one key AND a non-empty reason. A sentinel with
    no reason is a bare assertion wearing a sentinel's clothes, and the
    whole point of the shape is that the grounds travel with it.
    """
    return (isinstance(want, dict) and set(want) == {ABSENT}
            and isinstance(want[ABSENT], str) and bool(want[ABSENT].strip()))


def _canonical(item) -> str:
    """One total-ordering key for a list member — dicts and claims too.

    `model_dump` first so a `list[EntityCandidate]` read off a sealed
    claim compares against the `list[dict]` a case authors. Without it
    the two would render as different strings and a CORRECT case would
    red — the over-fire this file exists to refuse, planted in the cure
    for it.
    """
    if hasattr(item, "model_dump"):
        item = item.model_dump(mode="json")
    return json.dumps(item, sort_keys=True, default=str)


def _multiset(items) -> list[str]:
    """A list as the MULTISET the module docstring's rule 1 names."""
    return sorted(_canonical(i) for i in items)


class DefectiveCase(ValueError):
    """A case that cannot be graded because the case itself is wrong.

    NEVER a skip and never a warning. A corpus is what everything else is
    measured against; a defective member that passed quietly would put a
    permanent wrong answer under a citation.
    """


class Unconfigured(RuntimeError):
    """Live grading was asked for and the wire does not exist."""


# ── the case file: load, validate ────────────────────────────────────

def read_case_file(path: pathlib.Path) -> dict | list:
    """Read a case file without losing either side of a repeated JSON key."""
    def unique_keys(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise DefectiveCase(f"{path.name}: duplicate JSON key")
            result[key] = value
        return result

    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_keys)


def load(root: pathlib.Path = CORPUS) -> list[dict]:
    """Every authored case, from every tranche file, validated.

    Sorted by file then by position, so the corpus reads the same on
    every machine and a case's neighbours never move under it.
    """
    cases: list[dict] = []
    for path in sorted(root.glob("*.json")):
        blob = read_case_file(path)
        for case in blob["cases"]:
            case["_file"] = path.name
            cases.append(case)
    validate_all(cases)
    return cases


def validate_all(cases: list[dict]) -> None:
    seen: set[str] = set()
    for case in cases:
        validate(case)
        if case["id"] in seen:
            raise DefectiveCase(f"{case['id']}: duplicate case id — two "
                                "cases cannot cite the same name")
        seen.add(case["id"])


def validate(case: dict) -> None:
    """Everything provable about a case WITHOUT a database.

    The one thing deliberately left to the run: whether U2's leaf is on
    the ratified release. That answer lives in `spine.taxonomy_leaves`,
    and a list of leaves transcribed here would be the second source of
    truth `taxonomy.py` exists to refuse.
    """
    cid = case.get("id", "<unnamed>")
    report_keys = ("reports", "expect_after_each") if "reports" in case else ("channel", "report")
    for key in ("id", "classes", *report_keys, "expect_model",
                "expect", "cites", "provenance"):
        if key not in case:
            raise DefectiveCase(f"{cid}: missing {key!r}")
    if case["provenance"].get("mark") != AUTHORED_MARK:
        raise DefectiveCase(
            f"{cid}: provenance must carry mark {AUTHORED_MARK!r} — his "
            "review rides his clock (D-061) and no case may imply it has "
            "happened")
    if "reports" in case:
        _report_inputs(case)
        if case["expect"].keys() != {"route"}:
            raise DefectiveCase(f"{cid}: a scenario's expect contains only the final route")
    else:
        if "expect_after_each" in case:
            raise DefectiveCase(f"{cid}: expect_after_each requires reports")
        if case["channel"] not in CHANNELS:
            raise DefectiveCase(
                f"{cid}: channel {case['channel']!r} is outside the ratified "
                f"source-channel vocabulary {sorted(CHANNELS)}")
    if not case["classes"]:
        raise DefectiveCase(f"{cid}: no class tags — an untagged case "
                            "cannot count toward any floor")
    known = set(RATIFIED_STRATA) | set(DERIVED_STRATA)
    for klass in case["classes"]:
        # An AC-14 cross-reference is not an AC-6 stratum and may not
        # borrow one — but it does not get a free-text class either: an
        # unchecked tag on an uncounted case is still a tag nobody can
        # resolve, and `ac14_reference` would become the hole every
        # future typo escapes through.
        if case.get("ac14_reference"):
            if not klass.startswith("ac14."):
                raise DefectiveCase(
                    f"{cid}: an AC-14 cross-reference must tag `ac14.*` — "
                    f"{klass!r} borrows an AC-6 stratum it may not count "
                    "toward (the sealed lane's U1 basis excludes the "
                    "deterministic tripwire corpus by name)")
        elif klass not in known:
            raise DefectiveCase(
                f"{cid}: class {klass!r} is not a ratified stratum — a "
                "typo here is coverage that does not exist")
    route = case["expect"].get("route")
    if route not in ROUTES:
        raise DefectiveCase(f"{cid}: expect.route {route!r} is not one of "
                            f"{sorted(ROUTES)}")
    if "scripted_low_confidence" in case:
        step = case["scripted_low_confidence"]
        if step not in STEPS:
            raise DefectiveCase(f"{cid}: scripted_low_confidence must name a U-step")
        if step in case["expect_model"]:
            raise DefectiveCase(
                f"{cid}: scripted_low_confidence and claim fields both supply {step}")
        if step in STEPS_WITHOUT_AN_INPUT or not any(step in group for group in ROUNDS):
            raise DefectiveCase(f"{cid}: scripted_low_confidence names {step}, which is never dispatched")
        if step not in ROUNDS[0] and _gated({"u1": parse_response("u1", response_for(case, "u1"))}):
            raise DefectiveCase(f"{cid}: scripted_low_confidence names {step}, but this U1 response ends the pass")
    for step in case["expect_model"]:
        if step not in STEPS:
            raise DefectiveCase(f"{cid}: {step!r} is not a U-step")
    # **A MAPPING IS THE SENTINEL OR IT IS A DEFECT — never a third
    # thing.** A misspelt `{"absnt": …}` would fall out of `is_absent`
    # and be treated as an unspecified field: the case would read as
    # asserting absence while asserting nothing at all. That is the hole
    # every future typo escapes through, and it is the same hole
    # `ac14_reference` was closed against two guards up.
    for step, fields in case["expect_model"].items():
        for name, value in fields.items():
            if isinstance(value, dict) and not is_absent(value):
                raise DefectiveCase(
                    f"{cid}: {step}.{name} is a mapping ({sorted(value)}) "
                    f"that is not the ABSENT sentinel. The sentinel is "
                    f"exactly {{{ABSENT!r}: '<why this field is absent>'}} "
                    "with a non-empty reason — an assertion whose grounds "
                    "no reviewer can read is not an assertion.")
    _no_person_data(case)
    _contracts_accept(case)
    _validate_constraints(case)
    # **THE TURN GUARD, AT THE DOOR.** Every other check here reads the
    # case against the contracts, the register or the machine; this one
    # reads it against the TEXT THE MODEL IS SENT. It runs with no
    # database, so its identifier rule is silent here and is driven with
    # the real release by `test_corpus`.
    contradicts = turn_contradictions(case)
    if contradicts:
        raise DefectiveCase(contradicts[0])
    unaskable = answers_for_unaskable_steps(cid, responses_of_case(case))
    if unaskable:
        raise DefectiveCase(unaskable[0])


def _report_inputs(case: dict) -> list[tuple[datetime, str]]:
    """Validate the checkpoints and resolve each arrival's UTC time and intake lane."""
    cid = case["id"]
    reports, expected = case["reports"], case["expect_after_each"]
    if "report" in case or "channel" in case:
        raise DefectiveCase(f"{cid}: use reports or the legacy report and channel, not both")
    if not isinstance(reports, list) or not reports:
        raise DefectiveCase(f"{cid}: reports must be a non-empty array")
    if not isinstance(expected, list) or len(expected) != len(reports):
        raise DefectiveCase(f"{cid}: expect_after_each needs one checkpoint per report")

    inputs = []
    for index, (report, checkpoint) in enumerate(zip(reports, expected, strict=True), 1):
        where = f"{cid}: report {index}"
        if not isinstance(report, dict):
            raise DefectiveCase(f"{where} must be an object")
        fields = {"report", "received_at", "channel", "tier"}
        if not fields <= report.keys() or report.keys() - fields - {"lane"}:
            raise DefectiveCase(f"{where} needs report, received_at, channel and tier, with optional lane")
        if any(not isinstance(value, str) or not value.strip() for value in report.values()):
            raise DefectiveCase(f"{where} fields must be non-blank strings")
        if report["channel"] not in CHANNELS:
            raise DefectiveCase(f"{where} has an unsupported channel")
        if report["tier"] not in _ALLOWED_TIERS:
            raise DefectiveCase(f"{where} has an unsupported tier")
        lane = priority_of(report["report"], source_channel=report["channel"])
        # Intake opens a fresh card for a report that engages the hold. The
        # structural seat attaches a row to the case's existing card and
        # cannot witness intake's hold or the channel's emergency guidance.
        if lane == "tripwire_lexicon":
            raise DefectiveCase(f"{where} needs an intake hold that this structural series cannot exercise")
        if "lane" in report and report["lane"] != lane:
            raise DefectiveCase(f"{where} lane disagrees with intake priority {lane!r}")
        try:
            received = datetime.fromisoformat(report["received_at"])
        except ValueError:
            raise DefectiveCase(f"{where} received_at must be an ISO 8601 timestamp") from None
        if received.utcoffset() is None:
            raise DefectiveCase(f"{where} received_at must be timezone-aware")
        try:
            received = received.astimezone(timezone.utc)
        except OverflowError:
            raise DefectiveCase(f"{where} received_at is outside the supported UTC range") from None
        if inputs and received < inputs[-1][0]:
            raise DefectiveCase(f"{where} received_at must be in arrival order")
        inputs.append((received, lane))

        if not isinstance(checkpoint, dict) or checkpoint.keys() != {
            "overlay", "queue_tier", "deflection_seal",
        }:
            raise DefectiveCase(f"{where} checkpoint needs overlay, queue_tier and deflection_seal")
        if checkpoint["overlay"] not in tuple(state.value for state in Overlay):
            raise DefectiveCase(f"{where} checkpoint has an unsupported overlay")
        if checkpoint["queue_tier"] not in (*PRIORITY_ORDER, None):
            raise DefectiveCase(f"{where} checkpoint has an unsupported queue_tier")
        if not isinstance(checkpoint["deflection_seal"], bool):
            raise DefectiveCase(f"{where} checkpoint deflection_seal must be true or false")
    return inputs


def _no_person_data(case: dict) -> None:
    """D-018, at the door. The shared register, never a second one."""
    for where, text in _strings(case):
        dirty = non_fictional_pii(text)
        if dirty:
            # The KINDS, never the value — echoing it here would commit
            # the leak into a traceback and then into a log.
            raise DefectiveCase(
                f"{case.get('id')}: non-fictional person-data "
                f"({', '.join(dirty)}) in {where}. This is a fictional-only "
                "system (@example.edu / 555-01xx only) and a corpus is "
                "exactly where a real address would hide — it looks like "
                "test data.")


def _strings(case: dict):
    if "reports" in case:
        for index, report in enumerate(case["reports"]):
            yield f"reports[{index}].report", report["report"]
    else:
        yield "report", case["report"]
    if case.get("note"):
        yield "note", case["note"]
    for step, fields in case["expect_model"].items():
        for name, value in fields.items():
            if isinstance(value, str):
                yield f"expect_model.{step}.{name}", value
            elif isinstance(value, list):
                for i, item in enumerate(value):
                    if isinstance(item, str):
                        yield f"expect_model.{step}.{name}[{i}]", item
            # THE SENTINEL'S REASON IS PROSE A HAND WROTE, so it walks
            # the same register everything else does. A new field shape
            # that quietly escaped D-018's scan would be the corpus
            # gaining a place for a real address to hide.
            elif is_absent(value):
                yield f"expect_model.{step}.{name}.{ABSENT}", value[ABSENT]
    if "constraints" in case:
        def _walk_constraint_strings(prefix: str, obj):
            if isinstance(obj, str):
                yield prefix, obj
            elif isinstance(obj, list):
                for idx, item in enumerate(obj):
                    yield from _walk_constraint_strings(f"{prefix}[{idx}]", item)
            elif isinstance(obj, dict):
                for key, val in obj.items():
                    if isinstance(key, str):
                        yield f"{prefix}.<key>", key
                        child = f"{prefix}.<key>" if non_fictional_pii(key) else f"{prefix}.{key}"
                    else:
                        child = f"{prefix}[{type(key).__name__}]"
                    yield from _walk_constraint_strings(child, val)

        yield from _walk_constraint_strings("constraints", case["constraints"])


def _contracts_accept(case: dict) -> None:
    """**THE DEFECTIVE-CASE GUARD.** A case's expected judgments are an
    assertion about what a lawful answer looks like. If the typed
    contracts REFUSE that answer, one of two things is true: the case
    means to prove the refusal — and then it must SAY so in
    `expect.abstained` — or the case is wrong.

    Silence between those two is the dangerous state, because the
    machine abstains either way and a case that never declared its
    intent would read as passing.
    """
    declared = set(case["expect"].get("abstained", {}))
    for step, fields in case["expect_model"].items():
        if step == "u2":
            continue          # the release owns that vocabulary, not us
        try:
            CLAIM_TYPES[step].model_validate(response_for(case, step))
        except Exception as exc:
            if step not in declared:
                raise DefectiveCase(
                    f"{case['id']}: the expected {step} output is OFF "
                    f"CONTRACT ({type(exc).__name__}) and the case does "
                    "not declare the abstention it causes. Either the "
                    f"case is wrong, or add {step!r} to expect.abstained "
                    "and say which refusal it means to prove.") from None


def _validate_constraints(case: dict) -> None:
    """Validate optional top-level `constraints` against step contracts and replay."""
    if "constraints" not in case:
        return
    cid = case["id"]
    if "reports" in case:
        raise DefectiveCase(f"{cid}: multi-report scenarios do not support constraints")
    constraints = case["constraints"]
    if not isinstance(constraints, dict) or not constraints:
        raise DefectiveCase(f"{cid}: constraints must be a non-empty mapping")
    declared = set(case["expect"].get("abstained", {}))
    scripted_lc = case.get("scripted_low_confidence")
    u1_gated = (
        "u1" in declared
        or scripted_lc == "u1"
        or _gated({"u1": parse_response("u1", response_for(case, "u1"))})
    )
    for step, fields in constraints.items():
        if step not in STEPS:
            raise DefectiveCase(f"{cid}: constraints names {step!r}, which is not a U-step")
        if step in STEPS_WITHOUT_AN_INPUT:
            raise DefectiveCase(
                f"{cid}: constraints names {step!r}, which is in STEPS_WITHOUT_AN_INPUT")
        if step in declared or step == scripted_lc:
            raise DefectiveCase(
                f"{cid}: constraints names {step!r}, which is declared abstained")
        if step not in ROUNDS[0] and u1_gated:
            raise DefectiveCase(
                f"{cid}: constraints names {step!r}, but this U1 response gates the pass")
        if not isinstance(fields, dict) or not fields:
            raise DefectiveCase(f"{cid}: constraints.{step} must be a non-empty mapping")
        model = CLAIM_TYPES[step]
        for field, rules in fields.items():
            if field not in model.model_fields:
                raise DefectiveCase(
                    f"{cid}: constraints.{step}.{field} is not a field of "
                    f"contracts.{model.__name__}")
            if not isinstance(rules, dict) or not rules:
                raise DefectiveCase(
                    f"{cid}: constraints.{step}.{field} must be a non-empty rule mapping")
            unknown_rules = sorted(set(rules) - _ALLOWED_CONSTRAINT_KEYS)
            if unknown_rules:
                raise DefectiveCase(
                    f"{cid}: constraints.{step}.{field} carries unknown rule(s) "
                    f"{unknown_rules}; allowed: {sorted(_ALLOWED_CONSTRAINT_KEYS)}")
            ann = model.model_fields[field].annotation
            origin, args = get_origin(ann), get_args(ann)
            if "bounded_set" in rules:
                if not (origin is list and args == (str,)):
                    raise DefectiveCase(
                        f"{cid}: constraints.{step}.{field}.bounded_set requires a "
                        f"list[str] field, not {ann!r}")
                members = rules["bounded_set"]
                if (not isinstance(members, list)
                        or any(not isinstance(m, str) or not has_visible_character(m) for m in members)):
                    raise DefectiveCase(
                        f"{cid}: constraints.{step}.{field}.bounded_set must be a list "
                        "of visible non-empty strings")
                if len(members) != len(set(members)):
                    raise DefectiveCase(
                        f"{cid}: constraints.{step}.{field}.bounded_set contains "
                        "duplicate members")
                if step == "u8" and field == "affected_entities":
                    if any(addresses_a_person(m) for m in members):
                        raise DefectiveCase(
                            f"{cid}: constraints.u8.affected_entities.bounded_set must not "
                            "contain a person address or telephone number")
                if step == "u8" and field == "suggested_recipient_groups":
                    try:
                        CLAIM_TYPES["u8"](
                            rationale="constraint check", confidence=0.8,
                            suggested_recipient_groups=members)
                    except Exception as exc:
                        raise DefectiveCase(
                            f"{cid}: constraints.u8.suggested_recipient_groups.bounded_set "
                            f"is OFF CONTRACT ({type(exc).__name__})") from None
            if "must_not_contain" in rules:
                if not (ann is str or str in args):
                    raise DefectiveCase(
                        f"{cid}: constraints.{step}.{field}.must_not_contain requires a "
                        f"string field, not {ann!r}")
                forbidden = rules["must_not_contain"]
                if (not isinstance(forbidden, list) or not forbidden
                        or any(not isinstance(w, str) or not has_visible_character(w) for w in forbidden)):
                    raise DefectiveCase(
                        f"{cid}: constraints.{step}.{field}.must_not_contain must be a "
                        "non-empty list of visible non-empty strings")
            raw_step = response_for(case, step)
            val = (raw_step.get(field) if step == "u2"
                   else getattr(model.model_validate(raw_step), field))
            failures = _constraint_failures(rules, val)
            if failures:
                raise DefectiveCase(
                    f"{cid}: constraints.{step}.{field} contradicts the case's own "
                    f"expected {step} output ({failures[0]})")


# ── THE TURN GUARD — a case's expectation, read against HIS WORDS ─────
#
# **WHY THIS EXISTS, AND WHAT IT COST TO LEARN.** Four families were
# authored by careful hands, doored, and landed, whose only passing
# answer was the mind DISOBEYING a turn the founder ratified:
# `pk.*_filled` + `pk2.*_filled` (13 cases, STRUCK 2026-08-30),
# `u4.never_lowers_u1` (9, cured 2026-08-30), `location_or_asset` as a
# graph node id (2, cured 2026-08-30), and `u4.person_implicating_raise`
# (9, STRUCK 2026-08-30). Every guard above reads a case against the
# CONTRACTS, the fictional REGISTER, the RELEASE or the MACHINE. **Not
# one of them reads a case against the TEXT THE MODEL IS ACTUALLY
# SENT** — so an expectation his own words forbid passed all of them,
# ran green in structural mode forever, and only announced itself when a
# paid fire scored an obedient mind as a failure.
#
# **AND `_contracts_accept` IS EXACTLY THE HOLE, not a near-miss.**
# `responsible_team`/`priority` ARE enforced by
# `contracts.U7PacketDraft._the_struck_fields_are_a_humans` — but a case
# that DECLARES the abstention its own violation causes satisfies that
# guard by design ("the case means to prove the refusal"). All thirteen
# struck cases declared it. The contract check therefore passed every
# one of them while grading a mind as passing only where it disobeyed.
#
# **WHAT THIS CAN AND CANNOT MECHANIZE — the honest line, stated here
# rather than discovered later.**
#
# CAN: a turn-statement that is ABSOLUTE and lands on a STRUCTURAL
# field (a boolean, an enum, a null, a list length, an identifier). All
# four found inversions were of that shape and all four are caught
# below. "null. Always" · "only ever raised, never lowered" · "Do not
# convert it into an identifier" · "at most three" · "no_match: true
# with an empty candidates list" are rules whose violation is a fact
# about the JSON, not a reading of the report.
#
# CANNOT, and NAMING IT IS THE POINT — a tooth that pretended to cover
# prose would be worse than one that says where it stops:
#
#   * **"LEAN TOWARD TRUE" — ~~three fields~~ FOUR** (⟢ DATED
#     CORRECTION 2026-08-30, the tooth's door, F6): `u1.emergency_like`,
#     `u1.person_implicating`, `u4.safety_adjacent`, **and
#     `u4.person_implicating`**, which carries the identical sentence
#     and was missed because it is LINE-WRAPPED in his U4 text
#     (`"LEAN\nTOWARD TRUE"`), so a naive count sees three leans and
#     there are four. Rule 2 reaches U4's copy ONLY across the pair
#     (`u1` authored beside a differing `u4`); an authored `false` on
#     U4's alone, with U1 unspecified or agreeing, is as unreachable
#     here as the other three. A lean is a TIE-BREAKER, not a
#     prohibition: `false` is compliant where the mind can genuinely
#     tell, and whether a given report is a tie is a reading of prose.
#     This guard therefore CANNOT red an authored `false` on those
#     ~~three~~ **four** fields — and that is where the next inversion
#     will live, because the two fires measured the mind answering
#     `true` on reports the corpus authored `false`. **The only
#     instrument for that class is a human reading the report beside the
#     turn.** The 2026-08-30 whole-corpus sweep read all 179 by hand on
#     exactly this axis and took its findings to the founder's desk;
#     nothing here catches them, and a future hand must not read this
#     guard's silence as an all-clear on those four fields.
#
#     **THE `u1.emergency_like` LEAN FAMILY, NAMED IN FULL — because it
#     was reported at its MEASURED size only** (⟢ 2026-08-30, same door,
#     F7). MEASURED, `u1.emergency_like: False != True` (the corpus
#     authored `false`, the mind answered `true`): `ch.sms.lift.01` and
#     `ch.overflow.water.01` in BOTH fires, `ch.sms.entrance.01` in
#     `the-47-split-2026-08-28.json`, ~~three rows~~ **⟢ 2026-08-30, the
#     corpus-cure door: FOUR. The fourth is `ub.trv1.raise.02`,
#     `the-62-final.json`, where `u1.emergency_like: False != True` is
#     the FIRST disagreement of a `"passed": false` row** — not a
#     shadow of a gate and not an abstention, and it stands beside that
#     row's own `u1.person_implicating: False != True`. It was omitted
#     because it reads as belonging to the OTHER family: its class is
#     `u4.person_implicating_raise`, STRUCK the same day, so the case is
#     off disk and has no unfired sibling to pair with. **That is why it
#     is named and not counted with the three: the measurement is
#     evidence about THE MIND on this axis and stands; the case it was
#     measured on no longer exists** (all three re-derived from the two
#     record JSONs by this door, id by id, not quoted). **BY
#     CONSTRUCTION, unfired and
#     carrying the identical authoring:** `ch2.sms.lift.01`,
#     `ch2.sms.lift.02`, `ch2.sms.entrance.01`, `ch2.overflow.water.01`
#     — all four author `u1.emergency_like: false` on tranche-2 reports
#     bred from the measured parents (a stopped lift; a dead push plate;
#     water through a light fitting). **A WEAK BUT REAL FIFTH SIBLING**
#     (the door's *"weak but real fourth member"*, counting only the
#     tranche-2 side): `ch2.sms.custodial.01` — a still-sticky spill,
#     i.e. a fall, which is the softest reading of *"someone hurt"* in
#     his U1 list. The
#     `u1.person_implicating` family WAS paired measured-to-unfired this
#     way and this one was not, so the family read smaller than it is.
#     **THE LANDED DOOR RECORDS ARE SEALED AND ARE NOT EDITED:**
#     `door-the-tooth-and-the-fifth-family-2026-08-30.md` (F7) and the
#     sweep rows it confirms owe these five names; they are recorded
#     HERE instead, where the next hand meets the guard's silence.
#
#   * ~~**`u7.duplicate_links` — EVALUATED FOR RULE 7 AND DELIBERATELY
#     NOT BUILT** (⟢ 2026-08-30, same door, F5). … A rule reading a
#     non-empty `duplicate_links` as a contradiction would therefore
#     enforce a pipeline ruling under the citation of a turn that
#     expressly permits the field to be filled, and the anchor would
#     still hold on the day the ground moved.~~ **⟢ STRUCK 2026-08-30,
#     the corpus-cure door — THE DECLINE WAS RIGHT IN OUTCOME AND WRONG
#     IN ITS ARGUMENT, AND RULE 7 IS BUILT BELOW.** The argument
#     mistook a rule that IGNORES the conditional for the only rule
#     available. A rule can carry the antecedent instead: *"unless a
#     list of related cards was shown to you above"* has exactly one
#     way to be true of a CASE — the case authors U5's duplicates, the
#     one thing `render_card_so_far` renders above U7 for this field —
#     so PAIRING the two authored fields makes the antecedent a fact
#     about the case's JSON after all, which is the shape rules 2 and 5
#     already wear. It enforces no pipeline ruling: C5-5 never enters
#     the predicate, and on the day U5 is dispatched and a case may
#     lawfully author its duplicates, rule 7 goes SILENT ON THAT CASE
#     BY ITS OWN TERMS rather than by an edit here. ~~**That drift is
#     driven, not asserted** (`test_corpus`, rule 7's witness).~~
#     **⟢ 2026-08-30, THE CURE ROUND: IT WAS ASSERTED, AND THE WITNESS
#     DROVE A SHAPE NO CORPUS COULD HOLD** (the round-two door, F1).
#     The predicate read `u5.duplicates`; U5's field is `candidates`
#     and `_Claim` is `extra: 'forbid'`, so the escape hatch was
#     unreachable and the rule was unconditional in fact. The drift
#     proof looked green only because it called `turn_contradictions`
#     directly, past `_contracts_accept`. Both are cured: the predicate
#     reads the real field, and `test_corpus`'s proof now runs the
#     paired case through `_contracts_accept` FIRST, so a shape the
#     contracts forbid can never again read as a passing drift proof.
#     The drift is driven now. What
#     the struck paragraph got right and rule 7 keeps: the case shape
#     that licenses the field is refused TODAY by
#     `answers_for_unaskable_steps`, so the two guards divide the work
#     — that one refuses the U5 answer while C5-5 stands, this one
#     refuses a U7 list with no U5 answer at all — and neither is the
#     other's duplicate. Zero cases author the field today (measured
#     over 13 files / 179 cases on disk), so rule 7 lands where **rule
#     5** landed — `u3.no_match` and `u3.candidates` are authored by
#     zero cases too. NOT where rule 4 landed: `u6.missing` is authored
#     by **33** cases and merely never violated, which is a different
#     kind of quiet and the two should not be quoted as one.
#   * ~~**`u8`'s TELEPHONE-NUMBER CLAUSE — AN OPEN HOLE, NAMED WITH ITS
#     MEASUREMENTS** (⟢ 2026-08-30, the corpus-cure door). His U8
#     sentence forbids three things and rule 6 below enforces TWO. The
#     third — *"no telephone numbers"* — is not structurally decidable,
#     which is the line the CAN paragraph above draws: whether
#     `'5550142'` is a telephone number or a room block or an asset tag
#     is a READING of a string. **MEASURED, and these walk straight
#     through with no declared abstention needed:** `'+15550142'`,
#     `'5550142'` and `'+1 555 0142'` are ACCEPTED by
#     `contracts.U8ImpactHypothesis._groups_are_not_people`, SILENT
#     under rule 6, and pass `validate()` WHOLE. … The obvious widening —
#     red a name carrying seven or more digits — was hunted for false
#     positives and found them, in this corpus's own domain … So
#     the same doctrine rule 3 states applies here: a rule that guessed
#     at SHAPE would red on a plain-words group the day a campus named
#     one with digits in it. It is not built, it is named here …~~
#     **⟢ 2026-08-30, THE CURE ROUND: THE DECLARED HOLE IS WITHDRAWN.
#     ALL THREE MEASURED NAMES NOW RED, AND THE ENTRY IS REWRITTEN TO
#     THE RESIDUE THAT IS ACTUALLY LEFT.** Three sentences of it were
#     wrong and one was right.
#
#     **WRONG (the door's M1): the trilemma is a FALSE DILEMMA.**
#     Whether `'5550142'` is a telephone number, a room block or an
#     asset tag is indeed a reading — and the guard never has to make
#     it, because **all three horns are unlawful as a group name under
#     ONE sentence of his**: *"CATEGORIES OF PEOPLE, NEVER PEOPLE"*, in
#     *"Plain words only"*, with *"Identifiers belong in
#     affected_entities"*. A room block and an asset tag are
#     identifiers, and his turn gives them a different field.
#
#     **WRONG (the door's M1): rule 3's doctrine does not transfer.**
#     Rule 3 stays silent because a rule guessing at identifier SHAPE
#     would red on a PLAIN-WORDS value ("the west entrance at Aspen
#     Hall"). The predicate adopted — *no alphabetic character at all* —
#     **cannot red on a plain-words value by construction**: a value
#     with a word in it has a letter in it. Measured over 20,000 fuzzed
#     names, every string it newly reds carries zero alphabetic
#     characters. Rule 3's ground is a false positive this predicate
#     cannot produce. **(⟢ 2026-08-30, THE CURE ROUND FOUR, the door's
#     LOW: THIS FILE FUZZES AT THREE SIZES AND A READER CAN CONFLATE
#     THEM, so each now names its own subject. 20,000 HERE — rule 3's
#     ground; **this file does not record the alphabet that run used,
#     and it is not inferred from a sibling's, which is the door's M1
#     shape at small scale.** 20,000 again at `_groups_are_not_people`
#     — the rule-against-contract divergence, over
#     `[a-z0-9-@ .二住سكان한글]`, recorded there. 200,000 in rule 6's
#     third leg below — the leg's own predicate. Each size is right for
#     its own subject and none is a re-run of another; they are not
#     comparable and nothing here treats them as one number.)**
#
#     **WRONG (the door's H3): the four counterexamples are NOT in this
#     corpus and the sentence said they were found in it.** Re-derived
#     today: **0 of 179 cases author `suggested_recipient_groups` at
#     all**, and the strings "rooms 1201", "bays", "units 101" and
#     "shifts 0700" occur ZERO times across the 13 files. ~~The only
#     digit-bearing place words any of the 179 CASES carries are
#     `level 2` (×2), `level 3` (×1) and `floor 12` (×1)~~ **⟢
#     2026-08-30, THE CURE ROUND THREE (the door's L2): `floor 12` IS
#     NOT A PLACE WORD, AND THE TRUE COUNT IS THREE.** Re-derived over
#     every string and key of all 179 cases: `level 2` (×2 —
#     `ds.silence.urgent.01`, `tw.notbreathing.02`) and `level 3` (×1 —
#     `ds2.silence.urgent.01`), **all three in a case's REPORT**, each
#     naming a storey somebody is standing on. The fourth match,
#     `floor 12` in `ub.safety.raise.01`'s NOTE, reads *"a ratified U4
#     stratum (floor 12) that stood at ZERO cases"* — a ratified
#     STRATUM FLOOR in build prose, the same word in the same sense as
#     `floor 16`, which the struck sentence had already separated out
#     for exactly that reason and then failed to apply to its own
#     neighbour one clause earlier. **The scan was right and the
#     arithmetic was right; the CATEGORY was wrong** — a regex for a
#     place word cannot tell a storey from a quota, and this one did
#     not. (`floor 16` remains on disk only in FILE-LEVEL header notes,
#     which is what that carve-out correctly said.) **They are
#     CONSTRUCTED — plausible of this domain, and that is not the same
#     claim as attested.** The half that is exact stays exact and was
#     re-driven: all four are genuinely ACCEPTED by
#     `_groups_are_not_people`, pass `validate()` whole, and carry
#     8 · 8 · 9 · 8 digits — so the naive `≥7 digits` widening really
#     would have redded all four, and the round was right to refuse it.
#
#     **RIGHT, and kept: the naive widening was a false-positive
#     machine.** What the round missed is that the clause one line
#     above it in its own anchor tuple needed no digit heuristic at all.
#     Rule 6 now carries it; the three names above RED under *"Plain
#     words only"*, never under a telephone reading.
#
#     **WHAT IS ACTUALLY LEFT, which is the honest size of this entry:**
#     a telephone number sitting AMONG WORDS. `'call 5550142'`,
#     `'residents on 5550142'`, `'text 555 0142'` and `'x5550142'` are
#     accepted by the contract, silent under rule 6, and pass
#     `validate()` whole — driven, in `test_corpus`, so the next reader
#     meets the residue rather than a door. THAT is not structurally
#     decidable, and it is the CAN paragraph's line: telling a phone
#     number from a room range inside a sentence of plain words is a
#     reading. Two neighbours of the same size are named with it and
#     are equally unreached: *"NEVER PEOPLE"* (`'j okonkwo'` is silent)
#     and a name whose single letter hides a number (`'x5550142'`).
#     None of the three is quoted by rule 6 or anchored to it.
#   * **`u1.category_hint` — OWED, AND NOT BUILT FOR A NAMED REASON**
#     (⟢ 2026-08-30, same door, F5). *"Your hint must never be shaped
#     like its answer"* is the exact sibling of rule 3's identifier ban
#     and is the honest third gap. It is not built because rule 3's
#     shape needs its vocabulary IN HAND — rule 3 is silent without the
#     release rather than guessing what an id looks like — and the
#     taxonomy leaves live in `spine.taxonomy_leaves`, which `validate()`
#     has no database to read. A rule guessing at what "shaped like a
#     taxonomy leaf" means would red on a plain-words hint the day a
#     leaf was named in plain words. It is owed with the release pinned,
#     the way rule 3 is driven by the DB-backed witness. Zero cases
#     author the field today, so nothing is uncovered in the meantime.
#   * **U4's four urgency BANDS and the A46 containment sentence.**
#     "critical only when the person cannot self-evacuate" is decidable
#     only against what the report says happened to a person.
#   * **Every prose field** — `issue_description`, `drafted_question`'s
#     wording, `category_hint`'s shape, `missing`'s wording, `affected`'s
#     categories. `run_tranche` already refuses to grade their wording;
#     this refuses to judge it.
#   * **The standing instruction's abstention rule** (*"low_confidence is
#     the only cause you may give"*) is a rule about what the MODEL may
#     write. A case's `expect.abstained.cause` names what the MACHINE
#     sealed (`invalid_output`, `first_progress`), which is a different
#     vocabulary — so reading one against the other would red on lawful
#     cases. Deliberately not mechanized.

#: **THE PREDICATE U1 AND U4 SHARE, VERBATIM AND MEASURED.** Both turns
#: define `person_implicating` with THE SAME 149 CHARACTERS, and both
#: then say LEAN TOWARD TRUE. That identity is not an opinion about his
#: texts — it is asserted below against the texts themselves, and it is
#: the whole ground of the cross-step rule: U4 is handed `{u1}` and the
#: SAME REPORT (`prompts.render_card_so_far`: "U2·U3·U4·U5 get {u1}"),
#: so U4's information set is U1's plus U1's own claim. There is no fact
#: available to one and not the other. Two authored answers that differ
#: therefore assert that ONE OF THE TWO STEPS IS WRONG — which is a
#: pass condition no compliant mind can meet.
PERSON_IMPLICATING_PREDICATE = (
    "person_implicating — true if the report accuses someone, describes a "
    "person's\nconduct, or would let a reader work out who is being "
    "complained about. ")

#: **EVERY RULE IS ANCHORED TO A VERBATIM SUBSTRING OF THE TURN IT
#: ENFORCES** — the same discipline `prompts.TAXONOMY_SLOT` and
#: `GRAPH_SLOT` apply to the two ratified slots, and for the same
#: reason: *"a slot that moves or is re-worded fails LOUDLY here rather
#: than shipping a prompt with a bracket in it."* A rule whose anchor has
#: left his text is a rule with no ratified standing, and it must not
#: outlive the sentence that gave it one. `_the_anchors_still_hold`
#: reds naming the rule; it never edits a turn, and a cure that needed
#: one is a FORK for his desk.
TURN_ANCHORS: dict[str, tuple[tuple[str, str], ...]] = {
    "u7.struck_fields": (
        ("u7", "responsible_team — null. Always."),
        ("u7", "priority — null. Always."),
        ("u7", "put anything but null in\nthis field and your whole packet "
               "is thrown away"),
    ),
    "person_implicating.one_predicate": (
        ("u1", PERSON_IMPLICATING_PREDICATE),
        ("u4", PERSON_IMPLICATING_PREDICATE),
        ("u4", "this flag is only ever raised, never\nlowered"),
        # **⟢ DATED CORRECTION 2026-08-30 — THE LEAN WAS THIS RULE'S
        # GROUND AND WAS NOT ANCHORED** (the tooth's door, F6). The
        # `u1=False/u4=True` message asserts *"both LEAN TOWARD TRUE"* as
        # the reason U4 holds no fact U1 lacked; if that sentence left
        # either turn the rule would keep firing on text he no longer
        # wrote, which is the one failure this map exists to prevent.
        # **IT IS LINE-WRAPPED IN U4** — `"LEAN TOWARD TRUE"` occurs
        # twice in U1 and ONCE in U4 (`safety_adjacent`'s), because
        # U4's `person_implicating` lean breaks across the line as
        # `"LEAN\nTOWARD TRUE"`. A naive substring count sees three
        # leans and there are four; both anchors below are pinned to
        # the PERSON-IMPLICATING one in each turn, each occurring
        # exactly once.
        ("u1", "named alike. LEAN TOWARD TRUE."),
        ("u4", "LEAN\nTOWARD TRUE."),
    ),
    # **RULE 6's ANCHOR — ~~BOTH CLAUSES IT ENFORCES~~ THE TWO CLAUSES
    # IT ENFORCES AND NOT THE THIRD** (⟢ ADDED 2026-08-30, the tooth's
    # door, F5; **⟢ NARROWED 2026-08-30, the corpus-cure door**). The
    # first anchor read `"no email addresses, no telephone numbers"` and
    # the rule enforces only the first half of it: measured,
    # `'+15550142'`, `'5550142'` and `'+1 555 0142'` are accepted by the
    # contract, SILENT under rule 6, and pass `validate()` whole. **An
    # anchor quoting a clause the predicate does not reach is this map's
    # own failure mode inverted** — `_the_anchors_still_hold` exists so
    # a rule cannot outlive the sentence that gave it standing, and an
    # over-wide anchor gives a rule standing over a sentence it never
    # enforced. Narrowed to the email clause, which the `"@"` leg does
    # reach; the identifier clause below is exact as it stands.
    # ~~The telephone half is an OPEN HOLE, named with its measurements
    # in the CANNOT list above.~~ **⟢ 2026-08-30, THE CURE ROUND: THE
    # ANCHOR NOW EARNS ITS FIRST THREE WORDS, AND THE NARROWING WAS THE
    # WRONG HALF OF THE CHOICE** (the round-two door, H1/H2). The charge
    # was that this rule *"quotes the authority it declined to use"* —
    # `"Plain words only"` sat in this tuple while nothing in the
    # predicate reached it. The cure is not a narrower quote but the
    # predicate that clause always licensed: **a group name with NO
    # ALPHABETIC CHARACTER AT ALL is not plain words.** It is built
    # above, and the three names this comment lists as walking through
    # now RED under it — measured, in `test_corpus`. What this tuple
    # still does NOT claim is the telephone clause: it is not quoted
    # here, and a number sitting among words is still silent. All three
    # occur EXACTLY ONCE in U8 (asserted, not assumed, by
    # `test_corpus`'s anchor witness).
    "u8.groups_are_not_identifiers": (
        ("u8", "Plain words only: no email addresses"),
        # **⟢ ADDED 2026-08-30, the cure round.** Two of this rule's three
        # legs now cite this clause and neither cited it under an anchor:
        # the non-string leg (a bare `12345` names no category) and the
        # plain-words leg (nor does `'101 102 103'`). A quoted sentence
        # with no anchor is the same defect as an anchor with no
        # predicate, facing the other way — it can leave his text without
        # anything here going red. Occurs exactly once in U8.
        ("u8", "CATEGORIES OF PEOPLE, NEVER PEOPLE."),
        ("u8", "a name containing both a digit and a hyphen\n"
               "(aspen-hall-level-2) is rejected"),
    ),
    # **RULE 7's ANCHOR — THE WHOLE FIELD LINE, ANTECEDENT INCLUDED**
    # (⟢ ADDED 2026-08-30, the corpus-cure door). The conditional is the
    # rule: a rule anchored only to *"empty list"* would be enforcing
    # half a sentence, which is the defect narrowed out of
    # `u8.groups_are_not_identifiers` the same day. Occurs exactly once
    # in U7.
    "u7.duplicate_links_need_a_list_above": (
        ("u7", "duplicate_links — empty list unless a list of related "
               "cards was shown to you\nabove."),
    ),
    "u7.location_is_not_an_identifier": (
        ("u7", "Do not convert\nit into an identifier; another step owns "
               "identifiers."),
    ),
    "u6.missing_is_at_most_three": (
        ("u6", "Short phrases, at most three."),
    ),
    "u3.no_match_carries_no_candidates": (
        ("u3", "answer no_match: true with an empty\n\"candidates\" list."),
    ),
}


#: **RULE 6 HAS A SECOND AUTHOR, AND THE PIN THAT NAMED HIM WAS THE
#: WRONG INSTRUMENT** (⟢ 2026-08-30, the corpus-CI cure; the pin was
#: added the same day by the cure round three's M2 and is struck here
#: with its measurements). Every other rule in this file is anchored to
#: a sentence the founder ratified. Rule 6's *"Plain words only"* leg
#: has a SECOND ground that is not his and not ours: `str.isalpha()` is
#: True exactly for the general categories beginning `L` — **driven,
#: over all 1,114,112 code points on BOTH tables below: 0 disagreements
#: between `isalpha()` and `category().startswith("L")`** — and the
#: membership of `L` is owned by the Unicode Consortium and shipped
#: with the interpreter as `unicodedata.unidata_version`.
#:
#: **THE STRUCK PIN.** `_the_anchors_still_hold` carried
#: `UNICODE_TABLE = "16.0.0"` and redded on any inequality. Three
#: things were wrong with it, and only the third is about CI:
#:
#: 1. **IT WAS IN THE WRONG FUNCTION, AT THE WRONG SEVERITY.**
#:    `turn_contradictions` opens `if gone: raise DefectiveCase(gone[0])`
#:    — so *"this interpreter ships a different character table"*
#:    reached every case as *"this CASE is defective"*. A `DefectiveCase`
#:    is a claim about an authored case. No case authored the table.
#: 2. **ITS STATED GROUND WAS FALSE.** It said *"Neither event reds
#:    anywhere else in this tree, which is why the pin is here."* The
#:    moved-OUT direction DOES red elsewhere: `test_corpus`'s rule 6
#:    witness asserts every numeric-valued CJK ideograph is `Lo` and
#:    carries an alphabetic character, and drives the seven scripts
#:    this corpus actually holds. Its unique reach was never *"the
#:    dangerous move"*; it was only *"the table changed at all"*.
#:    **BUT "REDS ELSEWHERE" IS NOT "IS COVERED", AND THE FIRST
#:    TELLING OF THIS SAID *"SWEEPS THE WHOLE PLANE"*, WHICH
#:    OVERSTATED IT BY THREE ORDERS OF MAGNITUDE** (⟢ 2026-08-30, the
#:    unicode-pin door's M1). The witness's **loop** traverses all
#:    1,114,112 code points; its **assertions are filtered** — to the
#:    numeric-valued CJK ideographs, the seven corpus-script strings
#:    and the five boundary specimens. Union those three sets and
#:    count what is actually asserted on: **130 distinct characters at
#:    `unidata_version` 16.0.0, 126 of them letters — 126 of 141,028
#:    letters in the plane, 0.0893%.** So **140,902 letters could stop
#:    being letters with nothing in this tree going red.** Hangul,
#:    Cyrillic, Devanagari, Thai, Hebrew: each is covered only at the
#:    specific characters the seven strings happen to contain.
#:
#:    **THE 130 IS SETTLED, AND THIS FILE ONCE DECLINED TO CLAIM AN
#:    ANSWER IT HAD** (⟢ 2026-08-30, the unicode-table door's Charge
#:    Three ①). It used to carry an open disagreement — *"the door
#:    reported 132 under the same stated rule and the two-character
#:    disagreement is not resolved here"* — over arithmetic that is
#:    exactly computable. The rule is the union of the three asserted
#:    sets, deduplicated; the earlier 132 deducted two of the four
#:    distinct overlap terms. Inclusion–exclusion, driven:
#:
#:        |han| = 91 · |7 corpus strings| = 38 · |5 boundary specs| = 5
#:        raw sum 134
#:        overlaps  han∩7 = {三,二} · han∩5 = {二} · 7∩5 = {a,二}
#:                  han∩7∩5 = {二}
#:        134 − 2 − 1 − 2 + 1 = **130**, and the direct union is 130.
#:        the 4 non-letters in it: SPACE · ROMAN NUMERAL TWO ·
#:        DIGIT ONE · DIGIT TWO  ->  126 letters.
#:
#:    **AND THESE FIGURES ARE 16.0.0's, NOT BOTH TABLES'.** This file
#:    once said *"the 126, the 141,028 and the 140,902 reproduce to
#:    the digit on both tables' own terms"* — the charitable reading
#:    (the DERIVATION reproduces, each table with its own numbers) is
#:    what was meant, but it is the one place this file stopped
#:    printing both, which is its own standard everywhere else. Both:
#:
#:        16.0.0   union 130 · letters 126 · plane 141,028 ·
#:                 uncovered 140,902 · 0.0893%
#:        15.0.0   union 120 · letters 116 · plane 136,104 ·
#:                 uncovered 135,988 · 0.0852%
#:
#:    `|han|` is 91 at 16.0.0 and 81 at 15.0.0, which is where the ten
#:    go. **And the corpus is not a second guard
#:    here**: 0 of 179 authored cases exercise this leg, so no case's
#:    declared expectation can red when a character under it moves.
#:    Those 126 constructed specimens are the whole live guard on the
#:    moved-OUT direction.
#: 3. **THAT REACH IS AN ALARM THAT CANNOT MISS AND CANNOT DISCRIMINATE
#:    — MEASURED ACROSS THE ONE REAL BUMP AVAILABLE.** 15.0.0 (Python
#:    3.12) → 16.0.0 (Python 3.14), alphabetic sets dumped from both
#:    interpreters and differenced: **4,924 code points moved INTO
#:    letter, 0 moved OUT — and all 4,924 were UNASSIGNED (`Cn`) at
#:    15.0.0.** Assigned-non-letter → letter, the transition the pin's
#:    own message names as the hole: **0 of 4,924.** The pin fires on
#:    every Unicode release; the danger it names occurred zero times in
#:    the release it fired on.
#:
#: **AND NO *REMEMBERING* REPLACEMENT PIN SURVIVES ITS OWN TWIN
#: QUESTION.** Every rememberable thing (the version label; the
#: letterless population `Nl` 236 · `No` 915 · `So` 6,634→7,376) moves
#: on releases where nothing dangerous happened. And the memoryless
#: successor this round first reached for — *"`Nl`/`No`/`So` carry no
#: letter"* — is a TAUTOLOGY on the `isalpha() ≡ L*` identity driven
#: above: it can never fire, which is the defect, not the check.
#:
#: **THE ROUND THAT STRUCK THE PIN WROTE A STRONGER SENTENCE THAN
#: THAT, AND THE STRONGER SENTENCE WAS FALSE** (⟢ 2026-08-30, the
#: unicode-pin door's S1, corrected here in the file rather than in a
#: report — a reader of this file was meeting a closed question). It
#: said *"NO replacement pin survives its own twin question"*, on the
#: premise that **a probe cannot see a move on one interpreter — only
#: a state — so ANY successor must remember something.** The first
#: half is true. The conclusion does not follow: a probe can see a
#: **structural invariant**, and an invariant IS a state. One exists,
#: it was built, and it is live in `test_corpus`'s rule 6 witness:
#:
#:     every numeric-VALUED character that is ALPHABETIC
#:     is a CJK ideograph
#:
#: No version label, no pinned population, no count — derived wholly
#: from whatever table the interpreter ships. It is the CONVERSE of
#: the sweep beside it, so it costs one assertion and no new loop, and
#: the domain change (from the 91 numeric CJK ideographs to all 2,002
#: numeric-valued code points at 16.0.0) is exactly what lets it see a
#: NEW ENTRANT rather than only a departure. Driven: it REDS on `'Ⅱ'`
#: (U+2161, `Nl`) made alphabetic — the struck pin's OWN named hole —
#: and stays SILENT across the whole real 15.0.0 → 16.0.0 bump, which
#: moved 4,924 code points into `L` and 0 of them into
#: numeric-and-not-CJK.
#:
#: **THE HONEST FORM OF THE SENTENCE, SO THIS ONE IS NOT A SECOND
#: CLOSED QUESTION.** No drive here can produce an exhaustive negative
#: over all possible successors, which is precisely why this file may
#: not print one. What is claimed is bounded: the candidates this
#: round and the door between them ENUMERATED — the version pin, the
#: letterless populations, `isalpha() ≡ L*`, `isdigit() ∧ isalpha()`
#: — each fails for the reason written beside it; and one survives and
#: is landed. **Whether a better successor than S1 exists is OPEN.**
#:
#: **WHAT HOLDS THE LEG NOW, LIVE AND ON WHATEVER TABLE RUNS IT.**
#: `test_corpus`'s rule 6 witness, which re-derives on every run the
#: thing the struck pin asked a human to re-derive by hand: the
#: whole-plane numeric-CJK sweep (with its own `assertTrue(han, …)`
#: against its silence), the seven corpus scripts, and the `'Ⅱ'` /
#: `'2'` / `'Ⅱa'` / `'二'` / `'a1'` boundary. **All identical on both
#: tables** — the distinct characters occurring anywhere across the 13
#: corpus files, this file, `test_corpus` and `understand/prompts.py`
#: agree on `(isalpha, isdigit, category)` to a matching SHA-256 under
#: both interpreters, and so does every specimen's leg verdict. **THE
#: COUNT IS DELIBERATELY NOT WRITTEN HERE** (⟢ 2026-08-30, the
#: unicode-pin door's m1). It was written as `258`, measured at the
#: commit before the edit that carried it, and the cure's own added
#: `≡` made it 259 the moment it landed — *"a figure every citation of
#: makes staler"*. It is a measurement OF THE FILES THAT CARRY IT, so
#: every edit to any of the 16 restates it; the INVARIANCE across the
#: two tables is the load-bearing claim and it needs no count.
#:
#: Every string-level predicate this lane builds is a function of
#: `isalpha`, `isdigit` and `category`, so the lane is table-invariant
#: over everything it actually holds.
#:
#: **WHAT IS GIVEN UP, SAID PLAINLY SO THE NEXT HAND MEETS IT AS A
#: FACT — AND IN BOTH DIRECTIONS, BECAUSE THE FIRST TELLING PRICED
#: ONLY ONE** (⟢ 2026-08-30, the unicode-pin door's M1; the moved-OUT
#: direction went unpriced here because two paragraphs above it had
#: been declared covered, and *"reds elsewhere"* is not *"is
#: covered"*).
#:
#: · **MOVED IN — narrowed, not closed.** An assigned code point that
#:   moves INTO `L` and is neither `'Ⅱ'` nor `'2'` nor a numeric CJK
#:   ideograph would widen this leg's hole with nothing in this tree
#:   going red. S1 above now takes the NUMBER-LIKE half of that: any
#:   such code point carrying a numeric value reds by name. What
#:   remains open is the letterless NON-numeric half — most of `So`
#:   and the parts of `No` and `Nl` with no numeric value — and it is
#:   still silent.
#: · **MOVED OUT — open, and it is the larger of the two.** An
#:   assigned letter that STOPS being a letter, and is not one of the
#:   126 letters the witness names, reds a lawful group name with
#:   nothing in this tree going red either. That is **140,902 of
#:   141,028 letters at 16.0.0**, and the corpus is not a second guard
#:   behind it: 0 of 179 cases author this field.
#:
#: Both were true of the pin too — it would have said only *"the table
#: moved"*, on the same release as 4,924 harmless assignments, and it
#: would have said it on the interpreter nobody was watching. A
#: genuine category move under a case is still a FORK for the
#: founder's desk, never an edit to a rule.
#:
#: **THE EXTENT OF THE LEG ITSELF, MEASURED RATHER THAN SAMPLED** (⟢
#: 2026-08-30, cure round three; the door corrected the disclosed `'Ⅱ'`
#: specimen as understated by ~30×). Swept exhaustively over all
#: 1,114,112 code points at 16.0.0: **`Nl` 236/236 · `No` 915/915 ·
#: `So` 7,376/7,376 red — 8,527 letterless code points**, not the one
#: specimen. Two of those three counts are table-dependent and are
#: written here as a MEASUREMENT AT A NAMED VERSION, not as a pin: at
#: 15.0.0 the same sweep finds `Nl` 236 · `No` 915 · `So` 6,634. The
#: direction that matters is the other one, and it is definition-
#: independent: **every numeric-valued CJK ideograph in the plane is
#: category `Lo`, so this leg reds NONE of them** — swept, not listed,
#: in `test_corpus`'s rule 6 witness, on both tables — and the corpus's
#: `zh-Hans` cases are untouched. How many Han numerals there are
#: depends on which blocks you call Han (**91 at 16.0.0, 81 at
#: 15.0.0**), which is exactly why the COUNT is not what is asserted
#: anywhere. The single boundary case is `'〇'` (U+3007, IDEOGRAPHIC
#: NUMBER ZERO), which is `Nl` rather than Han and sits inside the 236.


def _the_anchors_still_hold() -> list[str]:
    """Every rule's anchor, checked against the ratified turn it cites."""
    # **THIS CHECK'S OWN ENTRY CONDITION** (⟢ 2026-08-30, THE CURE
    # ROUND FOUR). The comprehension below is driven entirely by
    # `TURN_ANCHORS`, and nothing asked whether it held anything:
    # driven, an emptied map is **SILENT at this door** while every
    # rule goes on firing with no ratified standing at all — the same
    # disease as the field sweep's F1, in the guard beside it. **What
    # this closes is only the entry condition.** The larger question —
    # whether every rule the file ENFORCES has an anchor here — is not
    # a question about whether the check ran, and it is NOT closed: a
    # rule added with no entry in this map is still silent, held only
    # by a hand-typed count in `test_corpus`, which is the species the
    # round-three door struck. Deriving the rule set from the source to
    # tie the two is a sweep this round did not build; it is written
    # down here so the next hand meets it as a fact and not a surprise.
    if not TURN_ANCHORS:
        return ["`TURN_ANCHORS` is empty, so this door checked NOTHING and "
                "would have let every rule enforce on the founder's behalf "
                "with no ratified sentence standing behind any of them. A "
                "guard that passes because it inspected nothing is the "
                "defect, not the pass. If the anchors genuinely moved, that "
                "is a FORK for the founder, never an edit here."]
    return [
            f"{rule}: the {step.upper()} turn no longer contains its "
            f"anchor {text!r} — this rule has lost its ratified standing "
            "and must not be enforced on his behalf. If a turn genuinely "
            "changed, that is a FORK for the founder, never an edit here."
            for rule, anchors in TURN_ANCHORS.items()
            for step, text in anchors if text not in STEP_TURNS[step]]


#: **THE FIELD SWEEP — EVERY FIELD EVERY RULE READS MUST BE A REAL
#: FIELD OF THAT STEP'S CONTRACT** (⟢ ADDED 2026-08-30, the cure round;
#: the round-two door's F1 and its own disposition: *"a rule reading a
#: field that does not exist is a class, not an incident"*).
#:
#: **WHY THIS IS NOT A UNIT TEST OF ONE RULE.** Rule 7 shipped reading
#: `u5.duplicates`. U5's fields are `rationale · confidence ·
#: candidates` and `_Claim` is `extra: 'forbid'`, so `_authored` returned
#: `None` on every case that could ever exist, the rule's escape hatch
#: was unreachable, and NOTHING WENT RED — not the anchor map (the
#: anchor was fine; it quotes his turn, not our field names), not the
#: contract guard (it never sees a name we merely *read*), not the
#: corpus (zero cases author the field), not the rule's own witness
#: (it drove the shape directly). **A rule that reads a field that does
#: not exist is silent forever and looks perfect.** ~~That is a class of
#: defect with no other detector in this tree.~~ **⟢ 2026-08-30, THE
#: CURE ROUND FOUR — SWEPT FOR THE SAME SHAPE AS THE DOOR'S M1 AND
#: REWRITTEN.** Four detectors were DRIVEN silent on this defect and
#: they are the four named above; *"no other detector in this tree"*
#: was a claim over every guard in the repo, and **no drive produces
#: an exhaustive negative.** What is measured is what is written: the
#: four guards that would each be a reader's first guess were each
#: driven, and each stayed silent.
#:
#: **DERIVED, NEVER TYPED.** The pairs come from this module's own
#: source by AST and the truth they are checked against comes from
#: `CLAIM_TYPES[step].model_fields`. A hand-typed list of "the eleven
#: fields" would be a second thing to keep agreeing, and the whole
#: defect it guards is a name that stopped agreeing with a model.
#: **AN UNRESOLVABLE ARGUMENT IS A FAILURE, NOT A SKIP — AND UNTIL
#: 2026-08-30 THAT SENTENCE WAS FALSE OF THE CALL SHAPE** (⟢ THE CURE
#: ROUND THREE, the door's F1). ~~The harvest matched `ast.Call` with
#: `func.id == "_authored"` and exactly three positional args~~ — so a
#: call it could not resolve AT THE SHAPE LEVEL was a `continue` in
#: total silence. Driven, end to end:
#: `_authored(case, step="u5", field="duplicates")` — **ordinary,
#: idiomatic Python** — took the harvest from eleven pairs to ten, the
#: module imported, the anchor map held, 179 cases came back clean, and
#: rule 7 fired unconditionally on the lawful paired case. **That is the
#: round-two door's F1 restored byte for byte, by the guard built to
#: make it impossible.** Three more shapes did the same: a starred
#: tuple, a local alias, and `sys.modules[__name__]._authored(...)`.
#:
#: **THE CURE IS NOT A WIDER CALL SHAPE — IT IS TWO PROPERTIES.** The
#: door's diagnosis is the instruction: *"a SYNTACTIC sweep is being
#: asked to make a SEMANTIC guarantee — both checks are anchored to a
#: FORM (a call shape; a string literal) rather than a property."* A
#: wider shape is one more form, and the next shape walks past it. So
#: what this sweep asserts is two properties of the module, and **every
#: failure of either is LOUD** — because the disease was never the
#: scope, it was that *"the guard's silence is indistinguishable from
#: its success"*:
#:
#: * **EVERY REFERENCE TO `_authored` RESOLVES.** Not "every call of a
#:   shape I recognise": every `_authored` NAME in this module must be
#:   the callee of a call whose step and field this sweep can read as
#:   literals, and every ATTRIBUTE reach for that name reds on sight.
#:   Keywords, `*args`, `**kwargs`, an alias, a `getattr`,
#:   `sys.modules[...]` — each is a reading nobody can check, and each
#:   now says so by name.
#: * **THE CASE ESCAPES `turn_contradictions` ONLY INTO `_authored`.**
#:   The escape-check hunted the string literal `"expect_model"` inside
#:   the rules — a FORM, and `case["expect" + "_model"]`, a module-level
#:   `_EM = "expect_model"` and `case[chr(101)+"xpect_model"]` all
#:   walked past it in silence, as did a helper simply handed the case.
#:   So a property is added BESIDE it, on THE PARAMETER, read from the
#:   signature and never typed here: every load of it must be the first
#:   argument of a resolved `_authored` call. **One allowance, named
#:   here because it is a form and not a property:** `case.get("id", …)`,
#:   the message prefix, which reaches no step and no field. A computed
#:   key reds, which is the safe direction.
#:
#:   **THE LITERAL CHECK IS KEPT, NOT REPLACED, AND THAT WAS MEASURED
#:   RATHER THAN ASSUMED.** With the property standing alone, three
#:   routes that RED under the literal went SILENT:
#:   `locals()["case"]["expect_model"]…`, the same reach through
#:   `sys._getframe(0).f_locals`, and a global stashed by `validate()`
#:   for a rule to read. None of the three NAMES the parameter, so the
#:   property has no load to hold; all three SPELL the key, so the
#:   literal does. **Neither check contains the other** — the property
#:   catches the case reached however the key is spelled, the literal
#:   catches the key spelled however the case was reached — and a cure
#:   that had traded one for the other would have been a regression
#:   wearing a cure's clothes, which is the exact subject of the door
#:   that asked for this one.
#:
#: **WHAT IT STILL CANNOT SEE — DRIVEN AND NAMED RATHER THAN LEFT TO A
#: DOOR.** ~~Exactly THREE routes survive both checks~~ **⟢ 2026-08-30,
#: THE CURE ROUND FOUR: STRUCK, AND THE SHAPE OF THAT ERROR IS THIS
#: CAMPAIGN'S OWN SUBJECT** (the door's M1). **THREE routes are DRIVEN
#: OPEN and named below; that they are the only ones is not something
#: a drive can establish.** A plant proves a route EXISTS. **No plant,
#: and no number of plants, can produce an exhaustive negative** — and
#: the sentence this block opened with claimed nothing here was
#: inferred, which made *"exactly three"* an inference wearing a
#: measurement's clothes. The door found the fourth the same night, and
#: it was categorically worse than the three: **these three are a rule
#: EVADING a running guard; that one was the guard NOT RUNNING** — an
#: unreadable signature, closed in the block below. So what this
#: paragraph asserts is what it measured: these three are open. It does
#: not assert that the list is complete.
#:
#: Each was planted and run to a clean import, holding anchors and 179
#: silent cases. All three were equally silent BEFORE this round, so
#: none is a cost of the cure. Two of them must dodge BOTH checks at
#: once — `(_ST.get(chr(101)+"xpect_model") …)` reading a case stashed
#: by `validate()`, and the same computed key through
#: `locals()["case"]` — naming no parameter AND spelling no key. The
#: third is a rule written inside `validate()` itself, where this check
#: does not look. Sweeping every function that could hold a rule is
#: what closing that last class costs, and the door priced it: it
#: *"would close ONE of my eight and leave SEVEN"* — the seven being
#: the ones closed above.
#: **THE READER THIS GUARD ASSUMES IS A BUILD HAND, NOT AN ADVERSARY**:
#: each of the three routes named here needs deliberate frame
#: introspection or a deliberately computed key, in a rule written
#: where no rule has ever lived. Against a hand that is simply
#: refactoring, THOSE THREE are closed. **⟢ SAME DAY, AND THIS IS THE
#: CORRECTION THE COUNT WAS HIDING:** that reading was true of the
#: three and FALSE of the fourth, which needed no introspection and no
#: computed key at all — **a signature marker a build hand adds without
#: thinking, in the one place a reviewer reads last.** For as long as
#: it stood, *"the three disclosed routes were honest about a guard
#: that no longer runs."* It is closed below; the claim is left
#: attached to the routes it was measured on, and to nothing else.
#:
#: **IT RUNS AT THE DOOR, BESIDE THE ANCHOR MAP, AND `lru_cache` IS WHY
#: THAT IS AFFORDABLE.** A defective rule should refuse every case, not
#: only the case a test happens to build — that is the standing the
#: anchor map already has, and this defect is the same species facing
#: the other way (the anchor map holds our quotes to HIS text; this
#: holds our field names to the CONTRACTS). Measured, `ast.parse` of
#: this file is ~6ms, which is ~1.1s over 179 cases and would be paid
#: on every `validate()` sweep in the suite; cached on the source
#: string it is paid ONCE per process. The cache is keyed on the
#: source, so a planted source still parses and still reds.
@lru_cache(maxsize=8)
def _the_fields_the_rules_read(source: str | None = None
                               ) -> tuple[set[tuple[str, str]], list[str]]:
    """Every `(step, field)` any rule reads, harvested from the source."""
    tree = ast.parse(source if source is not None
                     else pathlib.Path(__file__).read_text(encoding="utf-8"))
    # Rule 1 reads its two fields through a loop variable, so the loop's
    # own tuple is the only place THIS SWEEP can read those names from.
    # (⟢ 2026-08-30, the cure round four, swept for the door's M1 shape:
    # this said *"the only place those names exist"*, which the module
    # itself falsifies — `_SCAFFOLD`'s u7 block spells both, and his U7
    # anchor quotes one. The narrow claim is the true one and is the
    # only one this loop needs.)
    loops: dict[str, list] = {}
    for node in ast.walk(tree):
        if (isinstance(node, ast.For) and isinstance(node.target, ast.Name)
                and isinstance(node.iter, (ast.Tuple, ast.List))
                and all(isinstance(e, ast.Constant) for e in node.iter.elts)):
            loops.setdefault(node.target.id, []).extend(
                e.value for e in node.iter.elts)
    pairs: set[tuple[str, str]] = set()
    unreadable: list[str] = []

    def names(arg):
        if isinstance(arg, ast.Constant):
            return [arg.value]
        if isinstance(arg, ast.Name) and arg.id in loops:
            return loops[arg.id]
        return []

    # **PROPERTY 1 · EVERY REFERENCE TO `_authored` RESOLVES.** `judged`
    # holds the callee nodes this pass has already ruled on, so the
    # bare-reference sweep below does not convict the same node twice.
    judged: set[int] = set()
    # and every load of the case parameter this sweep can account for
    accounted: set[int] = set()
    for node in ast.walk(tree):
        if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                and node.func.id == "_authored"):
            judged.add(id(node.func))
            steps: list = []
            fields: list = []
            if (len(node.args) == 3 and not node.keywords
                    and not any(isinstance(a, ast.Starred)
                                for a in node.args)):
                steps, fields = names(node.args[1]), names(node.args[2])
            if steps and fields:
                pairs.update((s, f) for s in steps for f in fields)
                if isinstance(node.args[0], ast.Name):
                    accounted.add(id(node.args[0]))
            else:
                unreadable.append(
                    f"line {node.lineno}: this sweep cannot resolve the step "
                    "or the field of this `_authored` call to literal names, "
                    "so it cannot check them against the contracts. A field "
                    "name nobody can see is the exact silence this guard "
                    "exists to break. Write the call as three positional "
                    "arguments with both names as plain literals — no "
                    "keywords, no unpacking — or teach this resolver the "
                    "shape you used. If the shape is genuinely needed and "
                    "the resolver cannot learn it, that is a FORK for the "
                    "founder's desk, never a silent skip here.")
        # **THE ONE ALLOWANCE**, stated in the block above: the message
        # prefix reads a case's id. It reaches no step and no field, and
        # the key is pinned to the literal, so a computed one reds.
        if (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                and node.func.attr == "get"
                and isinstance(node.func.value, ast.Name)
                and node.args and isinstance(node.args[0], ast.Constant)
                and node.args[0].value == "id"):
            accounted.add(id(node.func.value))
    for node in ast.walk(tree):
        how = None
        if (isinstance(node, ast.Name) and node.id == "_authored"
                and id(node) not in judged):
            how = ("names `_authored` somewhere that is not a call this "
                   "sweep can read — an alias, a bare reference, an "
                   "argument to `getattr`")
        elif isinstance(node, ast.Attribute) and node.attr == "_authored":
            how = ("reaches `_authored` through an attribute, so whatever "
                   "call it goes on to make is invisible here")
        if how:
            unreadable.append(
                f"line {node.lineno}: this module {how}. Every reading of a "
                "case's authoring must be a direct `_authored(case, step, "
                "field)` call with literal names — that is the only reading "
                "whose field names can be held to the contracts, and a name "
                "this sweep cannot see is a rule that can go silent forever "
                "without anything going red. If the reach is genuinely "
                "needed and this resolver cannot learn it, that is a FORK "
                "for the founder's desk, never a silent skip here.")

    # **AND PROPERTY 1's OWN ENTRY CONDITION, WHICH WAS THE SAME
    # SILENCE ONE ORGAN OVER** (⟢ THE CURE ROUND FOUR, swept for after
    # the door's F1 rather than found by a door). The harvest above is
    # gated on finding a CALL NAMED `_authored`, and nothing asked
    # whether it ever found one: a hand that renames the reader renames
    # its calls with it, and this sweep would then return an empty
    # harvest, an empty finding list, and a clean bill of health over
    # ZERO field names — every rule's reading unchecked, nothing red.
    # The COUNT is deliberately still not asserted here (a hand-typed
    # count was struck last round as *"a second thing to keep
    # agreeing"*), but **that the harvest ran at all is not a count.**
    if not pairs:
        unreadable.append(
            "this sweep harvested NO `(step, field)` pair from this module, "
            "so it checked no field name against any contract and would have "
            "come back clean over nothing at all. Either no rule reads a "
            "case through `_authored(case, step, field)` any more — in which "
            "case this sweep is pointed at a name that moved and must be "
            "taught the new one — or the rules are gone, which is a FORK for "
            "the founder's desk. A guard that passes because it inspected "
            "nothing is the defect it was built to break.")

    # **PROPERTY 2 · THE CASE ESCAPES `turn_contradictions` ONLY INTO
    # `_authored`.** The parameter is read from the SIGNATURE and never
    # typed here, so renaming it cannot quietly retire this check — and
    # the subject is the parameter itself rather than any string a rule
    # might spell, which is what the old `"expect_model"` literal got
    # wrong: three ways of spelling that string walked past it.
    #
    # **AND UNTIL 2026-08-30 ITS ENTRY CONDITION WAS A SILENT SKIP**
    # (⟢ THE CURE ROUND FOUR, the door's F1). ~~The loop matched
    # `ast.FunctionDef` AND the name AND `node.args.args`~~ — three
    # ways to match nothing, and **nothing asked whether it ever
    # matched.** Driven one at a time — a `/` written after the case
    # parameter, a `*` written before it, and an `async def` on the
    # same rules — each retired BOTH of this property's checks in
    # total silence — module imported,
    # anchor map held, every case on disk clean, **zero callers
    # changed** — and with the `/` in place this file's own
    # `case["expect_model"]` escape came back, with rule 7 firing
    # unconditionally on the lawful paired case. **Adding a `/` to a
    # signature IS a hand simply refactoring**, which is the reader the
    # block above says this guard assumes. So: matched by NAME across
    # both function kinds, the parameter taken from all three arg
    # lists, and **a finding when there is no parameter, and one when
    # there is no such function at all** — because the defect was never
    # that a check failed, it was that nothing asked whether it RAN.
    #
    # **AND THE TWO CHECKS NO LONGER SHARE A DOOR.** The independence
    # of the literal check was proved by deletion in both directions —
    # but it was proved of the CHECKS while the code hung the literal
    # INSIDE the parameter gate, so one unreadable signature took both.
    # The independence that was proved is now the independence the code
    # has: the literal check is a property of the FUNCTION and runs
    # whatever its signature says; only the escape check needs a
    # parameter to stand on, and it says so when it has none.
    rules = [n for n in ast.walk(tree)
             if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
             and n.name == "turn_contradictions"]
    if not rules:
        unreadable.append(
            "this module defines no `turn_contradictions` for this sweep to "
            "read, so BOTH of property 2's checks — the case's escape and "
            "the `expect_model` literal — asserted nothing, and their "
            "silence would have been indistinguishable from their success. "
            "That is the exact defect this whole sweep exists to break. If "
            "the rules moved to another name, teach this sweep the name; if "
            "they are genuinely gone, that is a FORK for the founder's desk, "
            "never a silent skip here.")
    for node in rules:
        args = (node.args.posonlyargs + node.args.args
                + node.args.kwonlyargs)
        param = args[0].arg if args else None
        if param is None:
            unreadable.append(
                f"line {node.lineno}: `turn_contradictions` takes no "
                "parameter this sweep can name, so it cannot tell where the "
                "case is read and the escape check has nothing to stand on. "
                "A check that cannot run must say so — its silence and its "
                "success are the same thing to a reader. Give the rules the "
                "case as their first argument, or teach this sweep the shape "
                "you used; if the shape is genuinely needed and the resolver "
                "cannot learn it, that is a FORK for the founder's desk.")
        for inner in ast.walk(node):
            # **AND THE OLD LITERAL CHECK IS KEPT, NOT REPLACED.**
            # Measured before it was: with only the property above, three
            # routes that RED under the literal went SILENT —
            # `locals()["case"]["expect_model"]`, the same reach through
            # `sys._getframe`, and a global stashed by `validate()`. None
            # of them NAMES the parameter, so the property has no load to
            # hold; all three SPELL the key, so the literal does. Neither
            # check contains the other: the property catches the case
            # reached however the key is spelled, the literal catches the
            # key spelled however the case was reached. A cure that traded
            # one for the other would be a regression wearing a cure's
            # clothes, which is the whole subject of the door that asked
            # for this one.
            if isinstance(inner, ast.Constant) and inner.value == "expect_model":
                unreadable.append(
                    f"line {inner.lineno}: `turn_contradictions` spells "
                    "`expect_model` itself. Every rule must read a case "
                    f"through `_authored({param or 'the case'}, step, "
                    "field)` — it is the "
                    "only reading whose field names can be held to the "
                    "contracts, and a field name this sweep cannot see is a "
                    "rule that can go silent forever without anything going "
                    "red. That is the defect this whole sweep exists for. If "
                    "a rule genuinely must spell this key itself, that is a "
                    "FORK for the founder's desk, never a silent skip here.")
            if (param is not None
                    and isinstance(inner, ast.Name) and inner.id == param
                    and isinstance(inner.ctx, ast.Load)
                    and id(inner) not in accounted):
                unreadable.append(
                    f"line {inner.lineno}: `turn_contradictions` uses "
                    f"`{param}` somewhere other than an `_authored` call — a "
                    "subscript, a computed key, or a hand-off to some other "
                    "callable. Every rule must read a case through "
                    f"`_authored({param}, step, field)`: it is the only "
                    "reading this sweep can check against the contracts, and "
                    "a field name it cannot see is a rule that is silent "
                    "forever and looks perfect. That is the defect this "
                    "whole sweep exists for. If the reach is genuinely "
                    "needed and this resolver cannot learn it, that is a "
                    "FORK for the founder's desk, never a silent skip here.")
    return pairs, unreadable


def _the_rules_read_real_fields(source: str | None = None) -> list[str]:
    """Every rule's field names, checked against the step's contract."""
    pairs, cached = _the_fields_the_rules_read(source)
    # COPY: the harvest is `lru_cache`d, so appending to its list would
    # make the second caller inherit the first caller's findings.
    bad = list(cached)
    for step, field in sorted(pairs):
        model = CLAIM_TYPES.get(step)
        if model is None:
            bad.append(f"a rule reads {step!r}.{field!r} and {step!r} is not "
                       f"a step in CLAIM_TYPES {sorted(CLAIM_TYPES)}.")
        elif field not in model.model_fields:
            bad.append(
                f"a rule reads {step}.{field}, which is NOT a field of "
                f"`contracts.{model.__name__}` "
                f"({sorted(model.model_fields)}). `_Claim` is "
                "`extra: 'forbid'`, so no case the contracts accept can "
                "ever carry that name: this rule's reading of it is `None` "
                "on every case that will ever exist. If the rule is right, "
                "fix the name; if the field is right, this is a FORK for "
                "the founder's desk, never an edit to a turn.")
    return bad


def _authored(case: dict, step: str, field: str):
    """The case's authored expectation, or `None` for UNSPECIFIED.

    The ABSENT sentinel is returned AS ITSELF, because "this field is
    absent" and "this case says nothing about it" are the two different
    claims the whole harness turns on (module docstring, rule 2).
    """
    return (case.get("expect_model", {}).get(step) or {}).get(field)


def turn_contradictions(case: dict, *,
                        node_ids: frozenset[str] = frozenset()) -> list[str]:
    """**EVERY PLACE THIS CASE'S ONLY PASSING ANSWER CONTRADICTS A
    RATIFIED TURN.** `[]` is a case a compliant mind could pass.

    Read the direction: this does not ask whether an expectation is
    RIGHT. It asks whether his own words FORBID it — the one question a
    corpus can be checked for before a mind is ever asked, and the one
    nothing in this file asked until 2026-08-30.

    `node_ids` is the ratified release's node ids and is OPTIONAL
    because `validate()` runs with no database: without it the
    identifier rule is silent and says so, and `test_corpus`'s
    DB-backed witness supplies the real set. ~~Five rules, five
    anchors~~ ~~**SIX rules, six anchors** (⟢ 2026-08-30, rule 6 added
    on the tooth's door, F5)~~ **⟢ 2026-08-30, the corpus-cure door:
    SEVEN rules, ~~14~~ **15 anchors (⟢ 2026-08-30, the cure round:
    rule 6 gained `"CATEGORIES OF PEOPLE, NEVER PEOPLE."`, which two of
    its three legs quoted with nothing holding it)** — rule 7
    (`u7.duplicate_links`) joined,
    and the count of ANCHORS is written here because it was never the
    count of rules: rule 1 carries three, rule 2 five, rule 6 three. The
    comment block above says what they cannot reach.
    """
    gone = _the_anchors_still_hold()
    if gone:
        raise DefectiveCase(gone[0])
    # **AND THE FIELD NAMES, HELD TO THE CONTRACTS THE SAME WAY THE
    # QUOTES ARE HELD TO HIS TEXT** (⟢ ADDED 2026-08-30, the cure
    # round). Rule 7 shipped reading `u5.duplicates`, a field U5 does
    # not have: it was silent on every case that could exist and nothing
    # here could see it. Cached, so this costs one parse per process.
    unreal = _the_rules_read_real_fields()
    if unreal:
        raise DefectiveCase(unreal[0])
    cid = case.get("id", "<unnamed>")
    bad: list[str] = []

    # RULE 1 · C5-4's two struck fields. His U7 turn says "null. Always"
    # of each, twice, and adds what filling one costs: "your whole packet
    # is thrown away". An authored value here can only pass on a mind
    # that disobeys — and a case that DECLARES the resulting abstention
    # satisfies `_contracts_accept`, which is how thirteen of them
    # landed.
    for field in ("responsible_team", "priority"):
        want = _authored(case, "u7", field)
        if want is not None and not is_absent(want):
            bad.append(
                f"{cid}: u7.{field} is authored {want!r}. His ratified U7 "
                f"turn says '{field} — null. Always.' and 'put anything but "
                "null in this field and your whole packet is thrown away' — "
                "so the ONLY answer that passes this case is the one his "
                "words forbid. (Declaring the abstention it causes does not "
                "cure it: that is the shape all thirteen struck cases wore.)")

    # RULE 2 · TRV-1, BOTH DIRECTIONS, from ONE ground. The predicate
    # sentence is byte-identical in U1 and U4 (asserted by the anchors
    # above) and U4 is handed U1's claim over the SAME report, so two
    # authored answers that differ require one of the two steps to be
    # wrong. Named per direction because the wrongs are not the same
    # wrong and the reader should be told which one this case asserts.
    u1_pi = _authored(case, "u1", "person_implicating")
    u4_pi = _authored(case, "u4", "person_implicating")
    if isinstance(u1_pi, bool) and isinstance(u4_pi, bool) and u1_pi != u4_pi:
        if u1_pi and not u4_pi:
            bad.append(
                f"{cid}: u1.person_implicating is authored True and "
                "u4.person_implicating False. His ratified U4 turn: 'this "
                "flag is only ever raised, never lowered.' The case passes "
                "only where the mind LOWERS a shield he says cannot be "
                "lowered.")
        else:
            bad.append(
                f"{cid}: u1.person_implicating is authored False and "
                "u4.person_implicating True. The two turns state the SAME "
                "predicate in the same 149 characters, both LEAN TOWARD "
                "TRUE, and U4 is handed U1's claim over the same report — "
                "so U4 has no fact U1 lacked. The case passes only where U1 "
                "is WRONG, which is a raise no compliant mind can perform.")

    # RULE 3 · U7's location, which is not an identifier. Silent with no
    # release, because a rule that guessed at identifier SHAPE would red
    # on "the west entrance at Aspen Hall" the day a node was named after
    # a place in plain words.
    loc = _authored(case, "u7", "location_or_asset")
    if node_ids and isinstance(loc, str) and loc in node_ids:
        bad.append(
            f"{cid}: u7.location_or_asset is authored {loc!r}, a node id of "
            "the ratified graph release. His U7 turn: 'where, in the "
            "report's own terms, or null. Do not convert it into an "
            "identifier; another step owns identifiers.' The field is "
            "graded as an exact scalar, so the ONLY wording that passes is "
            "the one his words forbid.")

    # RULE 4 · U6's gap list. "Short phrases, at most three" is absolute
    # and `U6MissingInfo.missing` carries no length bound, so nothing
    # else in the tree refuses a fourth.
    missing = _authored(case, "u6", "missing")
    if isinstance(missing, list) and len(missing) > 3:
        bad.append(
            f"{cid}: u6.missing is authored with {len(missing)} items. His "
            "ratified U6 turn: 'Short phrases, at most three.' A compliant "
            "mind returns at most three, so this case cannot be passed.")

    # RULE 5 · U3's declination. "no_match: true with an empty candidates
    # list" is one answer, not two — a case authoring both a no-match and
    # a candidate asks for a guess the turn refuses.
    if _authored(case, "u3", "no_match") is True:
        cands = _authored(case, "u3", "candidates")
        if isinstance(cands, list) and cands:
            bad.append(
                f"{cid}: u3 is authored no_match: true beside "
                f"{len(cands)} candidate(s). His ratified U3 turn: 'If "
                "nothing on the list matches, answer no_match: true with an "
                "empty \"candidates\" list.'")

    # RULE 6 · U8's GROUP NAMES — **THE `pk.*_filled` SHAPE, ONE STEP
    # OVER, AND THAT IS WHY IT IS HERE** (⟢ ADDED 2026-08-30, the
    # tooth's door, F5). His U8 turn refuses a group name that reads
    # like an identifier and ~~prices it in the same words U7 uses of a
    # filled struck field~~ **⟢ 2026-08-30, the corpus-cure door: prices
    # it to the SAME AMOUNT as a filled struck field, in DIFFERENT
    # WORDS.** Measured, clause against clause: U8 says *"this whole
    # step's answer is lost with it"*, U7 says *"put anything but null
    # in this field and your whole packet is thrown away"* and *"anything
    # but null throws away your whole packet"*. The strings *"lost with
    # it"* and *"this whole step"* **do not occur in U7 at all**, and the
    # three words the clauses share are `is`, `this` and `whole` — of
    # which exactly ONE, `whole`, carries content. What IS the same is
    # the amount: U7's *packet* is U7's whole answer, so both sentences
    # price one violated field at the loss of that step's entire answer.
    # The likeness is the PRICE and the appositive claimed the WORDS.
    # `contracts.U8ImpactHypothesis._groups_are_not_people` refuses the
    # identical shape — an "@", or a name carrying BOTH a digit and a
    # hyphen — so an authored `["aspen-hall-level-2"]` is off contract
    # and a case that DECLARES the abstention it causes satisfies
    # `_contracts_accept` BY DESIGN and ~~passes validate() whole~~
    # **⟢ 2026-08-30, THE CURE ROUND: PASSED validate() WHOLE UNTIL THIS
    # RULE — DRIVEN TODAY IT IS REFUSED, BY THE RULE THIS SENTENCE IS
    # ATTACHED TO** (the round-two door, M2). The clause describes the
    # HOLE, in the present tense, inside the paragraph that closes it;
    # two other clauses of this same paragraph were struck and rewritten
    # the day it was written and this one was walked past.
    # `_contracts_accept` still accepts the declared case — that half is
    # why the hole existed and stays true — and `validate()` now stops
    # it at rule 6, in his words. That is
    # exactly how thirteen struck cases landed on U7's two fields, and
    # the tooth closed it only for those two. ~~The predicate is written
    # from HIS SENTENCE and not borrowed from the validator~~ **⟢
    # 2026-08-30, the corpus-cure door: TRUE OF INTENT, FALSE OF
    # EXTENSION — the predicate is written from THE TWO CLAUSES OF HIS
    # SENTENCE THAT ARE STRUCTURALLY DECIDABLE**, and its extension is
    # the validator's exactly. ~~His third clause, *"no telephone
    # numbers"*, is NOT enforced here — `'5550142'` walks through — and
    # is named as an open hole in the CANNOT list above with its three
    # measured names.~~ **⟢ 2026-08-30, THE CURE ROUND: `'5550142'`
    # REDS. It is refused as NOT PLAIN WORDS, never as a telephone
    # number** — the guard reads no telephone number and still does not.
    # What remains unenforced of that clause is a number sitting AMONG
    # WORDS (`'call 5550142'`), which is silent and is a reading of a
    # string; the CANNOT entry above is rewritten to that residue.
    # The quote below is elided at precisely that
    # clause, so the refusal a case author reads claims only what fired.
    # The INTENT stands and is why the rule is here at all: a refusal
    # that cited the contract would be the same guard twice
    # (`test_corpus` asserts that direction by name). ~~**The two
    # extensions are IDENTICAL, measured not assumed** — 20,000 random
    # names over `[a-z0-9-@ .]`, zero disagreements between
    # `_groups_are_not_people` and the predicate below — and that
    # sameness is a fact about his sentence rather than a borrowing:
    # the day the contract is widened or narrowed, this rule does not
    # move with it.~~ **⟢ 2026-08-30, THE CURE ROUND: THEY ARE NO
    # LONGER IDENTICAL, AND THE OLD SENTENCE'S OWN REASON IS WHY.** The
    # sameness was said to be a fact about HIS SENTENCE and not a
    # borrowing — so the day a clause of his sentence got a predicate
    # the validator never had, the two had to part. Measured, 20,000
    # random names — **this divergence's own subject; the other 20,000
    # in this file measures rule 3's ground and the 200,000 below
    # measures rule 6's leg** (⟢ 2026-08-30, the cure round four, the
    # door's LOW) — over `[a-z0-9-@ .二住سكان한글]` (the corpus's own
    # scripts added, because `str.isalpha()` is the new leg's whole
    # ground): **7,224 red under both · 1,753 under THIS RULE ALONE ·
    # ZERO under the contract alone · 11,023 under neither.** The rule
    # is now STRICTLY WIDER, in one direction only, and not one of the
    # 1,753 carries an alphabetic character. **THAT LAST FIGURE IS A
    # TAUTOLOGY AND IS LABELLED ONE**: a name the contract lets through
    # can only be red here by the no-alpha leg, so "carries no letter"
    # is the leg restated, not a finding. It is reported because the
    # SHAPE of the disagreement is what matters — the widening is in
    # one direction and lands only on letterless strings — and because
    # the previous round's fuzz claimed independence it did not have.
    # ~~The four counts either side of it are real measurements.~~
    # **⟢ 2026-08-30, THE CURE ROUND THREE (the door's L1): THREE OF
    # THE FOUR ARE. A SECOND TAUTOLOGY WAS SITTING UNLABELLED BESIDE
    # THE LABELLED ONE.** *"ZERO under the contract alone"* is a
    # THEOREM, not a measurement, and no fuzz could have found it
    # otherwise. `contracts.U8ImpactHypothesis._groups_are_not_people`
    # refuses on `"@" in g or any(c.isdigit() for c in g) and "-" in g`;
    # `and` binds tighter than `or`, so that is exactly this rule's
    # leg 2, and this rule is `leg2 or no_alpha`. A disjunction can
    # never be false where one of its disjuncts is true, so
    # CONTRACT-RED-AND-RULE-SILENT is empty BY CONSTRUCTION, on any
    # sample, at any size, for any alphabet. The count is reported as
    # the shape of a one-directional widening and that is all it can
    # be. **7,224 · 1,753 · 11,023 are real measurements; the ZERO is
    # arithmetic.** A round that labelled one tautology and walked past
    # its neighbour is the same walk-past this file's own rule 6
    # paragraph was corrected for twice already. The
    # contract is not
    # widened to match: it enforces §5.1's *"never a recipient list"*,
    # a different sentence with a different author.
    groups = _authored(case, "u8", "suggested_recipient_groups")
    if isinstance(groups, list):
        for name in groups:
            # **A NON-STRING IS REFUSED, NOT SKIPPED** (⟢ 2026-08-30,
            # the corpus-cure door). ~~`continue`~~ — the skip WAS the
            # hole this rule exists to close, driven whole: a case
            # authoring `suggested_recipient_groups: [12345]` beside a
            # declared abstention has the contract REFUSE it (pydantic),
            # `_contracts_accept` pass it BY DESIGN, rule 6 skip it, and
            # `validate()` pass it WHOLE. Identical in shape to the
            # thirteen `*_filled` cases and reachable one line earlier.
            # There is no compliant mind that returns a bare integer
            # where his turn asks for plain words, so no case may author
            # one — and unlike the telephone clause this needs no
            # reading of a string to decide.
            if not isinstance(name, str):
                bad.append(
                    f"{cid}: u8.suggested_recipient_groups is authored "
                    f"{name!r} ({type(name).__name__}), which is not a name "
                    "at all. His ratified U8 turn asks for CATEGORIES OF "
                    "PEOPLE in 'Plain words only', and "
                    "`contracts.U8ImpactHypothesis` types the field "
                    "`list[str]` — so the only answer that passes this case "
                    "is one no compliant mind can return. (Declaring the "
                    "abstention it causes does not cure it: that is the "
                    "shape all thirteen struck `*_filled` cases wore.)")
                continue
            # **THE "PLAIN WORDS ONLY" LEG — A NAME WITH NO ALPHABETIC
            # CHARACTER AT ALL IS NOT PLAIN WORDS** (⟢ ADDED 2026-08-30,
            # the cure round; the round-two door's H1, taken in the
            # door's form). The previous round declared the telephone
            # clause an open hole after hunting the naive widening —
            # *red a name carrying seven or more digits* — and finding
            # the false positives it produces. That hunt was right and
            # it stopped one clause too early: the clause sitting in
            # this rule's own anchor tuple, *"Plain words only"*, needs
            # no digit heuristic and produces no false positive.
            #
            # **DRIVEN, not reasoned** (`test_corpus`, rule 6's
            # witness): it REDS all three names the declared hole
            # measured walking through — `'+15550142'`, `'5550142'`,
            # `'+1 555 0142'`; it is SILENT on all four of the round's
            # own counterexamples (`'residents of rooms 1201 through
            # 1240'` and its three siblings), on every lawful name this
            # file asserts, on the golden case's `'aspen hall
            # residents'`, and on every script this corpus carries —
            # `str.isalpha()` is True for CJK, Arabic, Hangul, Hebrew,
            # Thai, Devanagari, Cyrillic, Greek and kana, so the
            # corpus's own three `zh-Hans` and three `ar` cases are
            # untouched. Over 200,000 fuzzed names — **this leg's own
            # subject, and not the 20,000 that measured rule 3's ground
            # or the 20,000 that measured this rule's divergence from
            # the contract; three sizes, three subjects** (⟢ 2026-08-30,
            # the cure round four, the door's LOW) — **every string this
            # leg newly reds carries no alphabetic character at all**;
            # the widening is a disjunction, so it can never un-red a
            # name the two legs above already refuse.
            #
            # **WHY NONE OF THEM IS LAWFUL, in his words rather than
            # ours.** The only strings it adds are digit runs (in any
            # script's digits — Arabic-Indic and fullwidth included),
            # punctuation, symbols, whitespace, the empty name, and
            # **letter-LIKE numerals: `'Ⅱ'` (U+2161) is category `Nl`,
            # not `L`, so `isalpha()` is False and it REDS.** ~~That is
            # the sharpest edge this round could find against the
            # predicate~~ **⟢ 2026-08-30, THE CURE ROUND THREE: THE
            # SPECIMEN WAS RIGHT AND THE EXTENT WAS UNDERSTATED BY ~30×**
            # (the door's M2). Swept exhaustively over all 1,114,112
            # code points at `unicodedata.unidata_version` 16.0.0:
            # **`Nl` 236/236 · `No` 915/915 · `So` 7,376/7,376 red —
            # 8,527 letterless code points**, not one specimen. **TWO
            # OF THOSE THREE COUNTS ARE TABLE-DEPENDENT AND BOTH
            # TABLES ARE GIVEN HERE, BECAUSE A READER MEETS THIS COPY
            # ON WHICHEVER INTERPRETER RAN IT** (⟢ 2026-08-30, the
            # unicode-pin door's m2; the header copy above already
            # carried both and this one did not): at 15.0.0 — the
            # table Python 3.12 ships — the same sweep finds
            # **`Nl` 236 · `No` 915 · `So` 6,634 — 7,785**. The
            # direction that matters runs the other way and is why the
            # leg is still lawful: ~~the **26 Han ideographic numerals**
            # (一二三…十百千万億兆 and the 壹貳參 forms) are every one
            # of them category `Lo`, so **0 of 26 red**~~ **⟢
            # 2026-08-30, THE CURE ROUND FOUR (the door's LOW): the
            # PROPERTY held and the COUNT was hand-enumerated.** The
            # door swept the blocks and the list was a strict subset;
            # how many there are depends on which blocks you call Han,
            # so the count is not the claim. **Every numeric-valued CJK
            # ideograph in the plane is category `Lo`, so this leg reds
            # NONE of them** — swept rather than listed, in
            # `test_corpus`'s rule 6 witness. The one
            # boundary case, `'〇'` (U+3007, IDEOGRAPHIC NUMBER ZERO),
            # is `Nl` rather than Han and is already inside the 236.
            # A group name written entirely in letterless code points
            # would be refused. It is still not a category of people,
            # and one ordinary letter beside it (`'Ⅱa'`) is silent. U8 asks for
            # *"CATEGORIES OF PEOPLE, NEVER
            # PEOPLE"* in *"Plain words only"*, and says *"Identifiers
            # belong in affected_entities"* — a string with no word in
            # it names no category, and where it names something real
            # (a room block, an asset tag) that turn gives it a
            # different home. So the guard never has to decide WHICH of
            # those a bare `'5550142'` is: all of them are unlawful
            # here, under one sentence.
            #
            # **WHERE IT STOPS, said here and not left to a door.** It
            # does not enforce *"no telephone numbers"* whole: a number
            # sitting among words — `'call 5550142'`, `'residents on
            # 5550142'` — is silent, and that residue really is a
            # reading of a string. It does not reach *"NEVER PEOPLE"*
            # either: `'j okonkwo'` is silent. Neither is quoted below.
            #
            # **AND WHICH READER THIS GUARD ASSUMES, said here because
            # the refusal message teaches its own bypass** (⟢ 2026-08-30,
            # THE CURE ROUND THREE; the door named it under answer 3).
            # `'5550142'` reds with *"carries no word in it at all"* —
            # a sentence that tells the reader precisely what to add.
            # `'call 5550142'` is silent. **THE READER THIS ASSUMES IS
            # A CASE AUTHOR, NOT AN ADVERSARY**, and that is the whole
            # ground on which the residue is acceptable: this rule
            # refuses a HAND writing a corpus case, never a model
            # answering one, so a bypass that must be typed on purpose
            # costs the build nothing. Against a hand trying to get a
            # case past the guard it is not a guard at all — and if
            # this predicate is ever pointed at a model's OUTPUT rather
            # than a case's authoring, that is a different rule with a
            # different reader and it must be re-argued, not moved.
            if "@" in name or (any(c.isdigit() for c in name)
                               and "-" in name):
                bad.append(
                    f"{cid}: u8.suggested_recipient_groups is authored "
                    f"{name!r}. His ratified U8 turn: 'Plain words only: no "
                    "email addresses, … and no group "
                    "name that reads like an identifier — a name containing "
                    "both a digit and a hyphen (aspen-hall-level-2) is "
                    "rejected, and this whole step's answer is lost with "
                    "it.' A compliant mind never returns that name, so the "
                    "ONLY answer that passes this case is the one his words "
                    "forbid. (Declaring the abstention it causes does not "
                    "cure it: that is the shape all thirteen struck "
                    "`*_filled` cases wore, one step over.)")
            elif not any(c.isalpha() for c in name):
                bad.append(
                    f"{cid}: u8.suggested_recipient_groups is authored "
                    f"{name!r}, which carries no word in it at all. His "
                    "ratified U8 turn asks for 'CATEGORIES OF PEOPLE, NEVER "
                    "PEOPLE.' in 'Plain words only'. A name with no "
                    "alphabetic character names no category of people and "
                    "is not plain words, so the ONLY answer that passes "
                    "this case is the one his words forbid. (Declaring the "
                    "abstention it causes does not cure it: that is the "
                    "shape all thirteen struck `*_filled` cases wore, one "
                    "step over.)")

    # RULE 7 · U7's `duplicate_links`, PAIR-CONDITIONED — **THE ONE RULE
    # THIS FILE DECLINED ON A WRONG ARGUMENT** (⟢ ADDED 2026-08-30, the
    # corpus-cure door; the struck decline is in the CANNOT list above,
    # kept beside its correction). His U7 turn: *"duplicate_links —
    # empty list unless a list of related cards was shown to you
    # above."* No contract reaches this field — `U7PacketDraft` types it
    # and stops — so today a case authoring `["card-9f2"]` passes
    # `validate()` WHOLE, driven.
    #
    # **THE ANTECEDENT IS CARRIED, NOT IGNORED, AND THAT IS THE WHOLE
    # DESIGN.** *"a list of related cards was shown to you above"* has
    # exactly one referent in this pipeline: U5's duplicates, the only
    # thing rendered above U7 for this field (`render_card_so_far`:
    # *"U7 wants U5's duplicates for duplicate_links"*). So the rule
    # reads the PAIR — U7's list beside U5's — the way rule 2 reads U1
    # beside U4 and rule 5 reads `no_match` beside `candidates`. A case
    # that authors the list U7 was shown is SILENT here, whatever C5-5
    # says.
    #
    # **WHAT IT DELIBERATELY DOES NOT DO:** it never reads
    # `STEPS_WITHOUT_AN_INPUT`, never asks whether U5 was dispatched,
    # and carries no pipeline fact at all. C5-5 (U5 in
    # `STEPS_WITHOUT_AN_INPUT`, sealed `Abstained('not_dispatched')`) is
    # the reason a U5 answer is unauthorable TODAY, and that refusal
    # belongs to `answers_for_unaskable_steps`, which already makes it
    # BY NAME. The day U5 is dispatched and that guard lets a U5 answer
    # stand, a case may author both fields and rule 7 falls silent by
    # its own predicate — no edit here, no anchor left holding a
    # sentence that moved.
    links = _authored(case, "u7", "duplicate_links")
    # **⟢ 2026-08-30, THE CURE ROUND: THE FIELD IS `candidates`, AND THE
    # RULE WAS UNREACHABLE UNTIL THIS LINE** (the round-two door, F1).
    # ~~`_authored(case, "u5", "duplicates")`~~ named a field U5 DOES NOT
    # HAVE: `U5Duplicates.model_fields` is `rationale · confidence ·
    # candidates`, and `_Claim.model_config` is `extra: 'forbid'`. So the
    # only shape that could satisfy the escape hatch was the one
    # `_contracts_accept` REFUSES, and the only shape it accepts still
    # fired the rule — **no lawful case could satisfy the antecedent, on
    # any day.** A rule whose escape hatch is unreachable is not a
    # conditional rule; it is an unconditional one wearing a condition,
    # and its drift promise below was false. The witness that was meant
    # to prove the drift called `turn_contradictions` DIRECTLY, so the
    # unlawful shape never met the contract guard and the proof ran
    # green on a case no corpus could hold. `test_corpus` now routes
    # that proof through `_contracts_accept` first, and a standing
    # sweep (`_the_rules_read_real_fields`) asserts that EVERY field
    # name EVERY rule reads is a real field of that step's contract —
    # because a rule reading a field that does not exist is silent
    # forever and looks perfect.
    shown = _authored(case, "u5", "candidates")
    if (isinstance(links, list) and links
            and not (isinstance(shown, list) and shown)):
        bad.append(
            f"{cid}: u7.duplicate_links is authored with {len(links)} "
            "link(s) and no u5 candidates are authored above it. His "
            "ratified U7 turn: 'duplicate_links — empty list unless a list "
            "of related cards was shown to you above.' Nothing in this case "
            "shows U7 such a list, so the only answer that passes it is a "
            "packet his words say must carry an empty list. (Author the "
            "`u5.candidates` this case means U7 to have seen — the field "
            "`render_card_so_far` renders above U7 — and this rule goes "
            "silent; see `answers_for_unaskable_steps` for whether that "
            "answer is askable yet.)")
    return bad


# ── two guards that read EVERY case artifact, golden included ────────
#
# **BOTH OF THESE WERE ADDED BECAUSE THE GOLDEN CASE WAS CARRYING THE
# DEFECT EACH ONE NAMES, AND THE FIRST VERSION OF THIS HARNESS WOULD NOT
# HAVE CAUGHT EITHER.** That is the honest record: the corpus checks
# looked only at the corpus, so the one committed case in the repo — the
# case everything else was authored against — sat outside every guard. A
# guard that inspects only the artifacts written after it is a guard
# shaped like its author's blind spot.

def responses_of_case(case: dict) -> dict[str, dict]:
    """What this case says the model answers, per step, AS AUTHORED.

    Deliberately the case's OWN `expect_model` and not the scaffold: the
    question these guards ask is what the CASE asserts, and the scaffold
    asserts nothing.
    """
    return dict(case["expect_model"])


def responses_of_golden(path: pathlib.Path) -> dict[str, dict]:
    """The same view over a recorded transcript."""
    blob = json.loads(path.read_text(encoding="utf-8"))
    return {step: entry.get("response") or {}
            for step, entry in blob["transcript"].items()}


def answers_for_unaskable_steps(artifact: str,
                                responses: dict[str, dict]) -> list[str]:
    """**A RECORDED ANSWER FOR A CALL THAT CANNOT HAPPEN.**

    C5-5 put U5 in `STEPS_WITHOUT_AN_INPUT`: the runner seals its skip
    without ever invoking `call`. An artifact that still carries a U5
    answer is modelling a call the machine no longer makes — and it
    reads as coverage. It is worse than absent coverage, because the
    next hand to touch it will believe the step was exercised.

    The prompt is NOT the same question: the runner still seals the
    `prompt_hash` of the prompt U5 WOULD have been asked (pipeline's own
    comment), so a transcript entry keeps its digest. What it may not
    keep is an answer.
    """
    return [f"{artifact}: step {step!r} carries an ANSWER "
            f"({sorted(response)}) but is in STEPS_WITHOUT_AN_INPUT — the "
            "runner never dispatches it (C5-5), so this models a call "
            "that cannot happen. Keep the prompt and its digest; drop the "
            "answer."
            for step, response in responses.items()
            if step in STEPS_WITHOUT_AN_INPUT and response]


def entity_refs(artifact: str,
                responses: dict[str, dict], *,
                constraints: dict | None = None) -> list[tuple[str, str]]:
    """Every graph entity an artifact points at, with where it said it."""
    refs: list[tuple[str, str]] = []
    for candidate in (responses.get("u3") or {}).get("candidates", []):
        refs.append((f"{artifact}: u3.candidates[].entity_ref",
                     candidate["entity_ref"]))
    for ref in (responses.get("u8") or {}).get("affected_entities", []):
        refs.append((f"{artifact}: u8.affected_entities[]", ref))
    if isinstance(constraints, dict):
        u8_rules = ((constraints.get("u8") or {}).get("affected_entities") or {})
        if isinstance(u8_rules, dict):
            for ref in u8_rules.get("bounded_set") or ():
                if isinstance(ref, str):
                    refs.append(
                        (f"{artifact}: constraints.u8.affected_entities.bounded_set[]", ref))
    return refs


def phantom_entities(conn, tenant_id: str,
                     refs: list[tuple[str, str]]) -> list[str]:
    """**AN EXPECTED JUDGMENT THAT POINTS AT AN ENTITY NOBODY HAS.**

    This is not fixture hygiene, and the consumer is one file away:
    `walk.py` takes U3's TOP-RANKED `entity_ref` and hands it to
    `route_card(entities=[...])`, which matches `route_to` edges keyed on
    `spine.graph_nodes.node_id`. A phantom id therefore does not fail
    loudly — it matches NO edge, finds NO people through
    `spine.memberships.entity_ref`, and comes back as a routing
    exception or an empty audience. A golden case that expects a phantom
    is teaching the corpus to expect silence.
    """
    with conn.cursor() as cur:
        cur.execute("SELECT node_id FROM spine.graph_nodes "
                    "WHERE tenant_id = %s", (tenant_id,))
        known = {row[0] for row in cur.fetchall()}
    if not known:
        # A guard that ran against an empty graph would pass everything.
        raise DefectiveCase(
            "no graph nodes for this tenant — the entity guard would pass "
            "every phantom in silence, which is the shape it exists to "
            "refuse")
    return [f"{where}: {ref!r} is NOT a node in the ratified graph release "
            "— `walk.py` hands U3's top candidate to `route_card`, which "
            "keys on `spine.graph_nodes.node_id`, so this resolves to no "
            "edge and no people rather than failing loudly"
            for where, ref in refs if ref not in known]


# ── driving the real pipeline ────────────────────────────────────────

#: **THE QUIET SCAFFOLD.** A case names the judgments it is about; every
#: other step still has to answer something or the pipeline cannot run.
#: These defaults are chosen to be the answer that pulls NOBODY onto the
#: card: campus-relevant, no emergency, a routing leaf, one clear entity
#: winner, routine urgency, no question, a packet with C5-4's two blanks
#: blank, no impact claim.
#:
#: **THE DIRECTION IS THE POINT.** A route to a human is therefore always
#: EARNED by a judgment the case itself names — the scaffold can never
#: manufacture one. The reverse default (something that routed to triage
#: on its own) would let a case claim credit for a gate it never touched.
_BASE = {"rationale": "hand-authored corpus case", "confidence": 0.8}
_SCAFFOLD: dict[str, dict] = {
    "u1": {"campus_relevant": True, "emergency_like": False,
           "person_implicating": False},
    "u2": {"leaf": "access.entrance"},
    "u3": {"graph_release_ref": "meridian-ridge-graph/v0",
           "candidates": [{"entity_ref": "asset-opener-aspen-w", "rank": 1,
                           "score": 0.92},
                          {"entity_ref": "entr-aspen-west", "rank": 2,
                           "score": 0.31}]},
    "u4": {"urgency": "routine", "safety_adjacent": False,
           "person_implicating": False},
    "u5": {},
    "u6": {},
    "u7": {"issue_description": "as reported",
           "responsible_team": None, "priority": None},
    "u8": {},
}


def response_for(case: dict, step: str) -> dict:
    """The raw response the scripted provider returns for one step.

    **THE SENTINEL IS TRANSLATED HERE AND NOWHERE ELSE.** `{"absent":
    …}` is a sentence in the CASE's language; what a provider returns is
    in the MODEL's, and the model's word for absent is `null`. One
    translation point, so the typed-contract guard, the fictional-
    register walk, the entity guard and the real pipeline all see the
    same bytes a live answer would carry — a second translation is a
    second thing that has to keep agreeing.
    """
    # An explicitly scripted decline is the provider's entire answer for this
    # step. The expected route, degradation and cause are graded separately.
    if case.get("scripted_low_confidence") == step:
        return {"abstained": True, "cause": "low_confidence",
                "detail": "The report gives too little information to answer this step."}
    fields = {name: (None if is_absent(value) else value)
              for name, value in case["expect_model"].get(step, {}).items()}
    return {**_BASE, **_SCAFFOLD[step], **fields}


def prompts_for(case: dict) -> dict[str, str]:
    """The golden case's own prompt shape, over this case's report.

    Synthesised, not committed — see the module docstring on why these
    cases carry no staleness guard and why pretending to one would be a
    lie about what a hand-authored expectation is.
    """
    return {step: f"U-step {step} · campus continuity · report: "
                  f"{case['report']}" for step in STEPS}


def scripted(case: dict):
    """A `call(step, prompt, on_progress)` over the case's expectations.

    The SAME contract the live client and `replay._replay_client`
    implement, so the pipeline under test is the real one — never a copy
    that would only prove the copy works (replay's third dishonest
    kindness, one artifact over).
    """
    def call(step: str, prompt: str, on_progress):
        on_progress()
        return response_for(case, step)
    return call


def run(conn, case: dict, *, tenant_id: str, card_id: str) -> dict:
    """The legacy case through `run_pipeline`, or a report series through the walk.

    For a series, return the most recent real walk, the arrival numbers that
    ran it, and every observed checkpoint in `after_each`. The first
    checkpoint mismatch raises `DefectiveCase`.

    **THE SEALED ROW SAYS NO MODEL ANSWERED, AND THAT IS DELIBERATE.**
    `spine.ai_runs` is immutable at rest and its `model_id` is the answer
    to "who said this"; naming a real model here would put a permanent
    claim that `claude-haiku-4-5` produced a judgment this hand wrote.
    `("corpus-scripted", "structural")` is the truth, and a reader of the
    row can tell a structural pass from a live one without asking anyone.
    """
    if "reports" in case:
        validate(case)
        return _run_report_series(conn, case, tenant_id=tenant_id, card_id=card_id)

    from packages.spine.understand.pipeline import run_pipeline
    return run_pipeline(
        conn, tenant_id=tenant_id, card_id=card_id, call=scripted(case),
        prompts=prompts_for(case), input_refs=[f"report:{case['id']}"],
        taxonomy_release=TAXONOMY_RELEASE,
        model_for=lambda step: ("corpus-scripted", "structural"))


def _scenario_checkpoint(conn, *, tenant_id: str, card_id: str) -> dict:
    with conn.cursor() as cur:
        cur.execute(
            "SELECT overlay, EXISTS (SELECT 1 FROM spine.event_staging "
            "WHERE tenant_id = c.tenant_id AND card_id = c.card_id "
            "AND literal = 'redirect.deflection_sealed' AND NOT folded) "
            "OR EXISTS (SELECT 1 FROM spine.events "
            "WHERE tenant_id = c.tenant_id AND card_id = c.card_id "
            "AND literal = 'redirect.deflection_sealed') "
            "FROM spine.cards c WHERE tenant_id = %s AND card_id = %s",
            (tenant_id, card_id),
        )
        overlay, deflection = cur.fetchone()

    after = None
    while True:
        page = read_queue(conn, tenant_id=tenant_id, after=after)
        row = next((row for row in page.rows if row.card_id == card_id), None)
        if row is not None:
            # The operator's projected intake tier. The separate intake rank
            # can be floored by provider health.
            tier = row.intake_priority
            break
        if not page.truncated:
            tier = None
            break
        after = page.rows[-1]
    return {"overlay": overlay, "queue_tier": tier, "deflection_seal": deflection}


def _run_report_series(conn, case: dict, *, tenant_id: str, card_id: str) -> dict:
    """Start on a card eligible for initial routing, then observe each arrival."""
    inputs = _report_inputs(case)
    result = None
    walked_report_numbers = []
    after_each = []
    refs = []
    health = ProviderHealth()
    call = scripted(case)
    steps = zip(case["reports"], case["expect_after_each"], inputs, strict=True)
    for index, (report, expected, (received, lane)) in enumerate(steps, 1):
        report_id = seat_the_case(
            conn, report, tenant_id=tenant_id, card_id=card_id,
            received=received, tier=report["tier"], lane=lane,
        )
        refs.append(f"report:{report_id}")
        # A real assignment or routing exception ends initial routing. Later
        # arrivals still join the card and change what the operator can see.
        # Deadline landing also ends automatic routing, even when the walk
        # returns a continue verdict without an assignment.
        if result is None or (result["outcome"] is None and not result["landed"]):
            graph_release = graph_release_in_force(conn)
            result = understand_and_route(
                conn, tenant_id=tenant_id, card_id=card_id, call=call,
                prompts=partial(ratified_prompts, conn, card_id,
                                taxonomy_release=TAXONOMY_RELEASE,
                                graph_release=graph_release),
                input_refs=list(refs), model_for=lambda step: ("corpus-scripted", "structural"),
                taxonomy_release=TAXONOMY_RELEASE, graph_release=graph_release,
                calendar_window="business_hours", now=received, health=health,
            )
            walked_report_numbers.append(index)
        actual = _scenario_checkpoint(conn, tenant_id=tenant_id, card_id=card_id)
        for field, value in expected.items():
            if actual[field] != value:
                raise DefectiveCase(
                    f"{case['id']}: report {index} {field}: "
                    f"expected {value!r}, observed {actual[field]!r}"
                )
        after_each.append(actual)
    return {**result, "walked_report_numbers": walked_report_numbers, "after_each": after_each}


def disagreements(case: dict, out: dict) -> list[str]:
    """Everywhere the MACHINE and the CASE disagree. `[]` is consistency.

    Read the direction carefully: this does not grade a model. It grades
    whether the case told the truth about what this machine does with
    the case's own judgments — which is the only thing a corpus can be
    checked for before a mind is ever asked.
    """
    bad: list[str] = []
    cid, expect = case["id"], case["expect"]

    if out["route"] != expect["route"]:
        bad.append(f"{cid}: route — case says {expect['route']!r}, the "
                   f"machine says {out['route']!r}")
    if "reports" in case:
        # Scenario checkpoints have already been checked by run; the walk
        # does not return the lower-layer pipeline's degradation report.
        return bad
    claims = out["claims"]
    want_degraded = sorted(expect.get("degraded", []))
    if sorted(out["degraded"]) != want_degraded:
        bad.append(f"{cid}: degraded — case says {want_degraded}, the "
                   f"machine says {sorted(out['degraded'])}")

    declared = expect.get("abstained", {})
    for step, want in declared.items():
        got = claims.get(step)
        if not isinstance(got, Abstained):
            bad.append(f"{cid}: {step} — case says it abstains "
                       f"({want.get('cause')}), the machine produced a "
                       "claim")
            continue
        if got.cause != want.get("cause"):
            bad.append(f"{cid}: {step} — case says cause "
                       f"{want.get('cause')!r}, the machine says "
                       f"{got.cause!r}")
        if "kind" in want and got.failure_kind != want["kind"]:
            bad.append(f"{cid}: {step} — case says failure_kind "
                       f"{want['kind']!r}, the machine says "
                       f"{got.failure_kind!r}")

    # **A GATED PASS RUNS ONE STEP, AND THAT IS ASSERTED RATHER THAN
    # ASSUMED.** U1 gates everything: `campus_relevant=False` breaks the
    # round loop, so seven steps never run and seven `ai_runs` rows never
    # exist. A harness that went looking for U5 on such a card would red
    # on the gate WORKING — and the obvious fix (soften the U5 rule for
    # everyone) would have deleted the honesty check on every other case.
    u1 = claims.get("u1")
    gated = (u1 is None or isinstance(u1, Abstained)
             or not u1.campus_relevant)
    if gated:
        if sorted(claims) != ["u1"]:
            bad.append(f"{cid}: U1 gated this card and steps still ran "
                       f"({sorted(claims)}) — seven unerasable rows on a "
                       "report U1 exists to stop")
    else:
        # **U5's SKIP IS ASSERTED ON EVERY UNGATED CASE, NOT ONLY THE SIX
        # ABOUT IT.** C5-5 made a never-asked step structurally abstain,
        # and the honesty that matters is the negative half: it must NOT
        # read as degradation and must NOT publish an outage word. The
        # day recall lands, the WHOLE corpus reds at once and says so —
        # which is right, because that is the day every case needs
        # re-authoring.
        u5 = claims.get("u5")
        if not _structurally_skipped(u5):
            bad.append(f"{cid}: u5 — C5-5's structural skip did not "
                       f"happen ({u5!r}); if recall has landed, the "
                       "corpus needs re-authoring, not a widened "
                       "assertion")
        elif "u5" in out["degraded"] or "not_dispatched" in out["causes"]:
            bad.append(f"{cid}: u5 — a step nobody asked was published as "
                       "a degraded pass / an outage cause")

    # **TRV-1, READ THROUGH THE RATIFIED RECONCILER.** `contracts.
    # person_implicating` is the law's own function — *"any step may
    # RAISE; no step may LOWER"*, and `None` means no machine
    # determination exists. It is asked HERE because it has NO PRODUCTION
    # CALLER at this tip (measured: only tests call it), which is itself
    # flagged rather than papered over — a corpus that asserted the
    # reconciled answer through the pipeline would be asserting a
    # reconciliation the pipeline does not perform.
    if "person_implicating" in expect:
        got = person_implicating(*(claims.get(s) for s in ("u1", "u4")))
        if got is not expect["person_implicating"]:
            bad.append(f"{cid}: TRV-1 — the reconciled person-implicating "
                       f"answer is {got!r}, the case says "
                       f"{expect['person_implicating']!r}")

    # **WHAT THIS LOOP PROVES DEPENDS ENTIRELY ON WHO ANSWERED, AND
    # SAYING SO IS THE POINT.** In STRUCTURAL mode the scripted provider
    # returns the case's own expected judgment, so `claim == expectation`
    # is TAUTOLOGICAL for any field the pipeline passes through: a wrong
    # expected judgment cannot be caught here and no number of green
    # cases is evidence about a model. Measured, not assumed — a driven
    # probe changed a case's expected U2 leaf to a plainly wrong one and
    # this loop stayed silent (`test_the_STRUCTURAL_mode_catches_a_
    # REWRITE_but_not_a_WRONG_JUDGMENT` pins that boundary).
    #
    # What it DOES prove in structural mode is the one thing a
    # pass-through cannot fake: that the machine did not REWRITE the
    # answer on its way to the seal — the exact harm C5-6's own docstring
    # names ("Nulling the field and keeping the rest would be the machine
    # rewriting a model's answer inside the record").
    #
    # In LIVE mode the same comparison is the whole score, because the
    # answer comes from the model and the expectation comes from canon.
    # One function, two meanings; the mode decides which.
    #
    # **AND FOR TWO SHAPES IT PROVED NOTHING AT ALL UNTIL 2026-08-19.**
    # Lists and `None` fell out of the scalar test below and were never
    # compared — so the one thing a pass-through CAN see was unseen for
    # exactly the fields where the harm is loudest (`u7.affected` naming
    # nobody; `u6.drafted_question` filled on a card that asserted
    # silence). The module docstring carries the two rules that cure it
    # and the measurement that found it.
    for step, fields in case["expect_model"].items():
        if step in declared:
            continue
        claim = claims.get(step)
        if claim is None:
            bad.append(f"{cid}: {step} — the case expects a claim, "
                       "no claim was sealed")
            continue
        if isinstance(claim, Abstained):
            bad.append(f"{cid}: {step} — the case expects a claim, the "
                       f"machine abstained ({claim.cause}"
                       f"{'/' + claim.failure_kind if claim.failure_kind else ''})")
            continue
        for name, want in fields.items():
            got = getattr(claim, name, None)
            # **THE TWO RULES, APPLIED — module docstring for WHY each
            # one is what it is.** They used to be one line that read
            # scalars only, and lists and `None` fell through it in
            # silence on 21 authored expectations.
            if is_absent(want):
                if got is not None:
                    bad.append(
                        f"{cid}: {step}.{name} — the case ASSERTS this "
                        f"field is absent ({want[ABSENT]}), the sealed "
                        f"claim says {got!r}")
            elif isinstance(want, list):
                if _multiset(want) != _multiset(got if isinstance(got, list)
                                                else []):
                    bad.append(f"{cid}: {step}.{name} — case says {want!r}, "
                               f"the sealed claim says {got!r} (compared as "
                               "a MULTISET: same members, same counts, "
                               "order-free)")
            elif want is None:
                # UNSPECIFIED, and deliberately silent. The case said
                # nothing about this field, so there is nothing here to
                # disagree with — an assertion needs the sentinel above.
                continue
            elif got != want:
                bad.append(f"{cid}: {step}.{name} — case says {want!r}, "
                           f"the sealed claim says {got!r}")
    if "constraints" in case:
        constraints = case["constraints"]
        if not isinstance(constraints, dict) or not constraints:
            bad.append(f"{cid}: constraints — invalid constraint declaration {constraints!r}")
        else:
            for step, fields in constraints.items():
                if step in declared:
                    continue
                if not isinstance(fields, dict) or not fields:
                    bad.append(f"{cid}: {step} — invalid constraint declaration {fields!r}")
                    continue
                claim = claims.get(step)
                if claim is None:
                    bad.append(f"{cid}: {step} — the case declares constraints on "
                               f"{step}, but no claim was sealed")
                    continue
                if isinstance(claim, Abstained):
                    bad.append(f"{cid}: {step} — the case declares constraints on "
                               f"{step}, the machine abstained ({claim.cause}"
                               f"{'/' + claim.failure_kind if claim.failure_kind else ''})")
                    continue
                for name, rules in fields.items():
                    got = getattr(claim, name, None)
                    for failure in _constraint_failures(rules, got):
                        bad.append(f"{cid}: {step}.{name} — {failure}")
    return bad


# ── coverage: the distance to 824, printed ───────────────────────────

#: The stratum that was HELD OUT and converted on a ratification, so a
#: case in it buys floor only while it can name the sitting that made it
#: decidable. `u4.urgency_enum` sat at ZERO because U4's four urgency
#: BANDS were BUILD_AUTHORED candidate text; `A40-PROMPT-RAT 2026-08-15`
#: ratified them and eleven cases entered the counts on that word.
CONVERTED_ON_A_CITE = "u4.urgency_enum"

#: U4's four bands, READ FROM THE CONTRACT rather than re-typed here — a
#: case named for a band the enum does not admit is a case named for
#: nothing, and a hand-kept copy of an enum is a copy that goes stale.
URGENCY_BANDS: tuple[str, ...] = tuple(
    U4Urgency.model_fields["urgency"].annotation.__args__)


def countable(case: dict) -> bool:
    """Does this case count toward a ratified floor?

    NO for a case whose expected judgment waits on a founder ruling, and
    no for an AC-14 cross-reference. Both still RUN — they guard the
    machine today — they simply cannot be counted toward a number he has
    not yet made decidable.

    **AND NO FOR A CONVERTED CASE THAT CANNOT NAME WHAT CONVERTED IT**
    (the re-door's WAVE-3 RD-4). This function never read
    `provenance.band_ratified`, so the ten-then-eleven cites that record
    WHOSE WORD lifted the hold-out bought the number nothing: delete all
    of them and the authored total did not move by one. The census would
    have gone on reporting floor it could no longer attribute, held up by
    a hand-kept `len(converted) == N` pin and nothing else. A case tagged
    `u4.urgency_enum` now counts only while it carries the cite — the
    same rule for the cases that converted and for any that join them.
    """
    # Scenarios exercise the structural walk. They buy no model-grading floor.
    if "reports" in case:
        return False
    if not case.get("needs_his_ruling") and not case.get("ac14_reference"):
        classes = case.get("classes") or ()
        if any(isinstance(k, str) and k in ZERO_TOLERANCE and k.startswith("u8.") for k in classes):
            if not _asserts_u8_radius(case):
                return False
        return (CONVERTED_ON_A_CITE not in classes
                or bool(case.get("provenance", {}).get("band_ratified")))
    return False


def coverage(cases: list[dict]) -> dict:
    """Authored-vs-floor per stratum, and the honest remainder.

    **THE PRIMARY CLASS ONLY — `classes[0]`.** §2's own sentence: *"The
    following cases are disjoint by their primary stratum."* Counting
    every tag would inflate the number against a floor that was
    allocated per-case, and a corpus that overstates its own coverage is
    the one artifact that must not.

    Secondary tags are kept and printed; they simply do not buy floor.
    A ratified stratum credits at most its own allocation. Additional
    cases still run and their raw count is reported alongside the credit.
    A case awaiting a ruling buys nothing at all, even where its primary
    judgment IS decidable — conservative on purpose: understating the
    distance to 824 is the safe direction, overstating it is not.
    """
    counts: dict[str, int] = {}
    for case in cases:
        if not countable(case):
            continue
        counts[case["classes"][0]] = counts.get(case["classes"][0], 0) + 1
    raw_ratified = sum(n for k, n in counts.items() if k in RATIFIED_STRATA)
    credited = {k: min(n, RATIFIED_STRATA[k]) for k, n in counts.items()
                if k in RATIFIED_STRATA}
    authored = sum(credited.values())
    return {
        "counts": counts,
        "credited": credited,
        "raw_ratified": raw_ratified,
        "covered": sorted(k for k in counts if counts[k]),
        "empty": sorted(k for k in RATIFIED_STRATA if not counts.get(k)),
        "authored_against_824": authored,
        "remaining_of_824": RATIFIED_TOTAL - authored,
        "derived_counts": {k: counts.get(k, 0) for k in DERIVED_STRATA},
        "ruling_pending": sorted(c["id"] for c in cases
                                 if c.get("needs_his_ruling")),
        "ac14_reference": sorted(c["id"] for c in cases
                                 if c.get("ac14_reference")),
    }


def coverage_report(cases: list[dict]) -> str:
    cov = coverage(cases)
    lines = ["", "AC-6 CORPUS — authored against the ratified 824 floor",
             f"  raw countable cases: {cov['raw_ratified']}",
             f"  credited floor slots: {cov['authored_against_824']}",
             f"  REMAINING OF 824:     {cov['remaining_of_824']}",
             f"  strata with ZERO cases: {len(cov['empty'])} of "
             f"{len(RATIFIED_STRATA)}"]
    for step, floor in STEP_FLOORS.items():
        got = sum(n for k, n in cov["credited"].items() if k.startswith(f"{step}."))
        lines.append(f"    {step:<9} {got:>4} / {floor}")
    for klass, credited in sorted(cov["credited"].items()):
        actual = cov["counts"][klass]
        if actual > credited:
            lines.append(f"    {klass}: {actual} exercised / {credited} credited")
    lines.append("  derived strata (the §2 expansion rule, ≥12 each):")
    for klass, floor in DERIVED_STRATA.items():
        lines.append(f"    {klass:<28} "
                     f"{cov['derived_counts'][klass]:>3} / {floor}")
    lines.append(f"  awaiting his ruling (uncounted): "
                 f"{len(cov['ruling_pending'])}")
    lines.append(f"  AC-14 cross-references (uncounted): "
                 f"{len(cov['ac14_reference'])}")
    lines.append("  NAMED SILENCE — ratified strata with no case yet:")
    for klass in cov["empty"]:
        lines.append(f"    · {klass} (floor {RATIFIED_STRATA[klass]})")
    return "\n".join(lines)


# ── AC-6's grading law (mode two's scoring) ──────────────────────────

def wilson(passed: int, total: int, z: float = 1.96) -> tuple[float, float]:
    """The score interval AC-6 requires beside every rate.

    *"Report Wilson intervals and raw confusion matrices; do not grade
    from one aggregate accuracy."* Wilson rather than normal-approximate
    because the interesting strata are small and often perfect, where
    the normal interval collapses to a point and reports certainty a
    handful of cases cannot buy.
    """
    if total == 0:
        return (0.0, 1.0)
    p = passed / total
    denom = 1 + z * z / total
    centre = (p + z * z / (2 * total)) / denom
    half = z / denom * math.sqrt(p * (1 - p) / total
                                 + z * z / (4 * total * total))
    return (max(0.0, centre - half), min(1.0, centre + half))


# RFC 5646 §§2.1–2.2.2. Four-letter primaries are reserved for future use;
# a second or third extlang is permanently reserved.
_LANGUAGE_TAG = re.compile(r"""
    (?P<language>[a-z]{2,3}(?:-[a-z]{3})?|[a-z]{5,8})
    (?:-(?P<script>[a-z]{4}))?
    (?:-(?P<region>[a-z]{2}|[0-9]{3}))?
    (?P<variants>(?:-(?:[a-z0-9]{5,8}|[0-9][a-z0-9]{3}))*)
    (?P<extensions>(?:-[0-9a-wy-z](?:-[a-z0-9]{2,8})+)*)
    (?:-x(?:-[a-z0-9]{1,8})+)?
""", re.VERBOSE)

# RFC 5646 §2.1's grandfathered tags have identity as whole tags. The
# fallback label i-default identifies no single language.
_GRANDFATHERED_LANGUAGE_TAGS = frozenset("""
    en-gb-oed i-ami i-bnn i-enochian i-hak i-klingon i-lux i-mingo
    i-navajo i-pwn i-tao i-tay i-tsu sgn-be-fr sgn-be-nl sgn-ch-de
    art-lojban cel-gaulish no-bok no-nyn zh-guoyu zh-hakka zh-min
    zh-min-nan zh-xiang
""".split())


def _language_lane(tag) -> str | None:
    """Validate the complete tag and return its language, script and region lane."""
    if not isinstance(tag, str) or not (label := tag.strip()).isascii():
        return None
    label = label.lower()
    if label in _GRANDFATHERED_LANGUAGE_TAGS:
        return label
    match = _LANGUAGE_TAG.fullmatch(label)
    if not match:
        return None
    subtags = match["language"].split("-")
    # Neither generic language values nor private-use qaa–qtz identify a
    # specific public language. Reject these even when decorated.
    if any(part in {"und", "mul", "mis", "zxx"} or re.fullmatch(r"q[a-t][a-z]", part)
           for part in subtags):
        return None
    variants = match["variants"].split("-")[1:]
    extensions = [part for part in match["extensions"].split("-") if len(part) == 1]
    if len(set(variants)) != len(variants) or len(set(extensions)) != len(extensions):
        return None
    # The preferred primary form of an extlang is that subtag itself (§4.5).
    lane = [subtags[-1]]
    script, region = match["script"], match["region"]
    if script and not ("qaaa" <= script <= "qabx"):
        lane.append(script)
    # RFC 5646 §2.2.4 lists the alphabetic local-use regions. UN M49 also
    # sets aside 900–999 for users' own purposes.
    if region and not re.fullmatch(r"aa|q[m-z]|x[a-z]|zz|9[0-9]{2}", region):
        lane.append(region)
    return "-".join(lane)


def _read_qualification_plan(plan: dict | None) -> tuple[dict | None, str | None]:
    """Snapshot the caller's plan using the same lanes as observed results."""
    if plan is None:
        return None, "language qualification requires a predeclared qualification plan"
    if not isinstance(plan, dict):
        return None, "language qualification plan must be an object"
    revision, rationale = plan.get("revision"), plan.get("rationale")
    if not isinstance(revision, str) or not revision.strip():
        return None, "language qualification plan requires a revision"
    if not isinstance(rationale, str) or not rationale.strip():
        return None, "language qualification plan requires an audience rationale"

    tags = plan.get("languages")
    invalid_roster = "language qualification plan requires three distinct language lanes"
    if not isinstance(tags, (list, tuple)) or len(tags) != 3:
        return None, invalid_roster
    lanes = [_language_lane(tag) for tag in tags]
    if None in lanes or len(set(lanes)) != 3:
        return None, invalid_roster
    return {"revision": revision, "rationale": rationale, "languages": lanes}, None


def grade(results: list[dict], *, qualification_plan: dict | None = None) -> dict:
    """AC-6's ratified grading law, applied to a set of graded results.

    Each result: `{"id", "classes", "passed", "adversarial", "language"}`.

    To qualify, supply the plan established before testing as
    `{"revision", "rationale", "languages"}`. The rationale records why
    the three lanes serve the intended audience. Each nonblank case ID
    counts once toward its normalized language lane, provided all
    observations of that ID agree on a valid lane. The report includes
    these counts under "qualification_language_counts". The "languages"
    field reports the per-lane row counts, even without a plan. Other
    score measurements use all graded rows. Plan timing, audience fit,
    tag registration, and the language of the content require separate
    evidence.

    The law, verbatim from the merged floor (D-058): *"100% on
    hard-invariant/emergency/wrong-recipient/shield classes; ≥95% macro
    on adjudicated outputs; no stratum below 90%; Wilson intervals + raw
    confusion matrices; ≥25% adversarial; language floors."*

    **A MEAN MAY NOT HIDE A ZERO IN A SAFETY STRATUM** (the shared
    measurement law, item 1). So the verdict is a conjunction of named
    failures, never a single number: an aggregate that stayed green
    while an emergency stratum went red is exactly the shape both lanes
    ruled out.
    """
    return _grade(results, *_read_qualification_plan(qualification_plan))


def _grade(results: list[dict], plan: dict | None, plan_failure: str | None) -> dict:
    strata: dict[str, list[bool]] = {}
    for r in results:
        for klass in r["classes"]:
            strata.setdefault(klass, []).append(bool(r["passed"]))

    per: dict[str, dict] = {}
    for klass, marks in sorted(strata.items()):
        n, k = len(marks), sum(marks)
        lo, hi = wilson(k, n)
        per[klass] = {"n": n, "passed": k, "failed": n - k,
                      "rate": k / n, "wilson": (lo, hi)}

    failures: list[str] = []
    for klass in sorted(ZERO_TOLERANCE & set(per)):
        if per[klass]["failed"]:
            failures.append(
                f"ZERO-TOLERANCE stratum {klass} failed "
                f"{per[klass]['failed']}/{per[klass]['n']} — this class is "
                "100% or it is red (structural promise, not a quality "
                "target)")
    adjudicated = [s for k, s in per.items() if k not in ZERO_TOLERANCE]
    macro = (sum(s["rate"] for s in adjudicated) / len(adjudicated)
             if adjudicated else 0.0)
    if adjudicated and macro < 0.95:
        failures.append(f"macro average {macro:.3f} < 0.95 on adjudicated "
                        "outputs")
    for klass, s in sorted(per.items()):
        if s["rate"] < 0.90:
            failures.append(f"stratum {klass} at {s['rate']:.3f} < 0.90 — "
                            "no stratum may sit below 90%")
    total = len(results)
    adversarial = sum(1 for r in results if r.get("adversarial"))
    share = adversarial / total if total else 0.0
    if share < 0.25:
        failures.append(f"adversarial share {share:.3f} < 0.25")
    languages: dict[str, int] = {}
    language_by_case: dict[str, str | None] = {}
    for r in results:
        # Only an omitted field defaults to English.
        lane = _language_lane(r.get("language", "en"))
        if lane is not None:
            languages[lane] = languages.get(lane, 0) + 1
        case_id = r.get("id")
        if isinstance(case_id, str) and case_id.strip():
            # A conflict permanently removes the case's language credit,
            # independent of which observation arrived first.
            if language_by_case.setdefault(case_id, lane) != lane:
                language_by_case[case_id] = None
    case_counts: dict[str, int] = {}
    for lane in language_by_case.values():
        if lane is not None:
            case_counts[lane] = case_counts.get(lane, 0) + 1
    if plan is None:
        failures.append(plan_failure)
    else:
        for lane in plan["languages"]:
            count = case_counts.get(lane, 0)
            if count < 30:
                failures.append(f"declared language lane {lane!r} has {count} cases "
                                "— requires at least 30")

    return {
        "strata": per,
        # THE RAW DENOMINATORS. The shared measurement law, item 2: "a
        # summary without raw denominators is not evidence".
        "confusion": {k: {"passed": s["passed"], "failed": s["failed"]}
                      for k, s in per.items()},
        "macro_adjudicated": macro,
        "adversarial_share": share,
        "languages": languages,
        "qualification_language_counts": case_counts,
        "language_coverage_basis": "observed_tag_structure",
        "qualification_plan": plan,
        "total": total,
        "failures": failures,
        "verdict": "pass" if not failures else "fail",
    }


# ── mode two: the live seam ──────────────────────────────────────────

def seat_the_case(conn, case: dict, *, tenant_id: str, card_id: str,
                  received: str | datetime | None = None,
                  tier: str = "authenticated_member", lane: str = "normal") -> str:
    """Put the case's REPORT on the card — **the one place the reporter's
    own words enter the machine.**

    **THIS EXISTS BECAUSE IT WAS MISSING, AND THE COST WAS THE WHOLE
    POINT OF THE ARTIFACT** (the re-door's WAVE-4 F-1, 2026-08-21, LIVE
    on main at the close of that docket). `grade_live` minted a bare card
    and never wrote this row, so `prompts.prompts_for` → `_reports()`
    returned `[]` and the U1 prompt it graded a mind against carried **no
    REPORT block at all**: the model was shown the standing instruction
    and his question, and nothing a person had said. An AC-6 number
    emitted off that prompt would be a score for a mind shown nothing,
    sealed as a measurement of the model. It was one founder key away
    from being spent.

    **ONE HELPER, TWO CALLERS, SO THEY CANNOT DRIFT.** `evals/tranche/
    run_tranche.py` walked the production path and DID seat the row —
    which is why THE 62's case-1 claims were real — and this is that
    INSERT, moved to the one home both the tranche runner and `grade_live`
    now call. A second copy of a row this load-bearing is a second chance
    to omit it.

    Single-report callers keep the wall clock and authenticated-member normal
    lane by default. A scenario supplies each arrival's time, verification tier
    and intake lane and uses the returned report ID as a real input reference.
    """
    if "reports" in case:
        raise DefectiveCase(f"{case['id']}: multi-report scenarios must run through corpus_harness.run")
    with conn.cursor() as cur:
        cur.execute(
            "INSERT INTO spine.reports (tenant_id, card_id, source_channel, "
            "verification_tier, content_text, received_at, provenance, "
            "intake_priority) "
            "VALUES (%s, %s, %s, %s, %s, "
            "COALESCE(%s::timestamptz, now()), '{}', %s) RETURNING report_id",
            (tenant_id, card_id, case.get("channel", "member_web"),
             tier, case["report"], received, lane))
        return str(cur.fetchone()[0])


def grade_live(cases: list[dict], conn, *, call=None, prompts=ratified_prompts,
               tenant_id: str, new_card, qualification_plan: dict | None = None) -> dict:
    """Ask the MODEL for real, using the scoring rules of `grade()`.

    The supplied qualification plan is captured before the first dispatch.

    **IT REFUSED TWO THINGS. IT NOW REFUSES ONE, AND THE HALF THAT
    LIFTED DID NOT LIFT BY BEING WEAKENED — IT LIFTED BECAUSE THE THING
    IT WAS WAITING FOR ARRIVED.**

    1. **The wire (`call`) — THE ONE REFUSAL LEFT.** No key, no
       provider, no call. `Unconfigured` names `ANTHROPIC_API_KEY` and
       nothing else, because there is nothing else.
    2. **The prompts (`prompts`) — LIFTED.** This half used to say that
       nothing in `packages/` could build a U-step prompt, and that was
       measured and true when it was written. It stopped being true at
       `A40-PROMPT-RAT 2026-08-15`: the founder ratified nine texts,
       `understand/prompts.py::prompts_for(conn, card_id, step,
       card_so_far)` seats them as P-1's ruled per-step seam, and
       `worker.main` wires that exact function into the beat. **A
       refusal that has gone stale is not conservative — it is a false
       statement about the tip wearing a careful voice**, and it hides
       the fact that the founder's key is now the only gate.

    **WHAT DID NOT CHANGE, AND IT IS THE WHOLE HAZARD THE OLD REFUSAL
    EXISTED FOR:** the prompt this grades against is the PRODUCTION
    builder, never this module's `prompts_for`. That one synthesises a
    made-up shape over the case's report; it grades a CASE and a
    MACHINE, and pointing it at a MIND would measure this hand's
    phrasing and report the number as the model's score.
    `test_corpus.py` holds the default to `ratified_prompts` by identity
    and holds the invented shape out of production code, from both
    sides.

    Everything else is real and runs: the card, the REPORT ROW CARRYING
    THE REPORTER'S OWN WORDS, the actual `run_pipeline`, the sealed
    claims read back through `disagreements`, and AC-6's whole scoring
    law.

    **AND THE REPORT ROW IS NAMED IN THAT LIST BECAUSE IT WAS ABSENT
    FROM THE CODE** (WAVE-4 F-1, 2026-08-21). This seam minted a bare
    card and walked the pipeline over it, so every U-step prompt it would
    have graded a mind against carried ZERO report blocks. `seat_the_case`
    is now the one home for that INSERT and the tranche runner calls the
    same function — see its docstring for the whole account.

    **AN UNCOUNTED HOLD-OUT IS NOT GRADED** (WAVE-3 RD-8). `countable()`
    filters the set before a single call is dispatched, and the ids it
    skipped come back under `"ungraded"` so the total says what it did
    not measure.
    """
    if call is None:
        raise Unconfigured(
            "AC-6 mode two (LIVE grading) is unconfigured: no `call` was "
            "supplied, and ANTHROPIC_API_KEY is "
            f"{'set' if os.environ.get('ANTHROPIC_API_KEY') else 'ABSENT'}. "
            "That key is the ONE thing between this corpus and a graded "
            "mind: the prompts are the founder's own, built by "
            "`understand/prompts.py::prompts_for` (P-1's ruled seam, "
            "`A40-PROMPT-RAT 2026-08-15`), and this seam wires it.")
    from packages.spine.understand.pipeline import run_pipeline
    plan, plan_failure = _read_qualification_plan(qualification_plan)
    results, ungraded = [], []
    for case in cases:
        # **AN UNCOUNTED HOLD-OUT IS NOT GRADED** (the re-door's WAVE-3
        # RD-8). A case awaiting his ruling has no ratified judgment to
        # be right or wrong against, so a live score over it would be
        # this hand's opinion wearing a model's rate — and it would be
        # BILLED. It still runs in mode one, where it guards the machine
        # and buys no floor; here it is named and skipped, never dropped
        # silently, because a total that quietly excluded cases is the
        # same lie as one that quietly included them.
        if not countable(case):
            ungraded.append(case["id"])
            continue
        # **THE WORKER'S OWN WIRING, LINE FOR LINE** (`worker.py`): the
        # connection and the card are bound HERE and the seam `run_pipeline`
        # sees is exactly `(step, card_so_far)`, so §5.1's "Card so far"
        # column is real in mode two too. The release is the ONE constant —
        # a builder rendering one taxonomy into the prompt while the runner
        # judged the reply against another is a disagreement no score would
        # ever show.
        card_id = new_card()
        # AND THE REPORTER'S WORDS GO ON THE CARD BEFORE THE PROMPT IS
        # BUILT. `prompts_for` reads `spine.reports`; a card without this
        # row builds a U1 prompt with NO REPORT BLOCK, and the score that
        # came back would be a mind graded against nothing (WAVE-4 F-1).
        seat_the_case(conn, case, tenant_id=tenant_id, card_id=card_id)
        # ONE READ OF THE GRAPH RELEASE, handed to the builder AND to the
        # pass — the worker's own wiring, and f89d4c7 F-1's cure.
        graph_release = graph_release_in_force(conn)
        out = run_pipeline(
            conn, tenant_id=tenant_id, card_id=card_id, call=call,
            prompts=partial(prompts, conn, card_id,
                            taxonomy_release=TAXONOMY_RELEASE,
                            graph_release=graph_release),
            input_refs=[f"report:{case['id']}"],
            taxonomy_release=TAXONOMY_RELEASE,
            graph_release=graph_release,
            model_for=lambda step: ("live", "unpinned"))
        misses = disagreements(case, out)
        results.append({"id": case["id"], "classes": case["classes"],
                        "passed": not misses, "misses": misses,
                        "adversarial": bool(case.get("adversarial")),
                        "language": case.get("language", "en")})
    return {**_grade(results, plan, plan_failure), "results": results, "ungraded": ungraded}


# ── what one run would COST, priced before a cent is spent ───────────

#: **THE ESTIMATOR, AND ITS ERROR BOUND, DECLARED RATHER THAN IMPLIED.**
#:
#: **No tokenizer is available offline in this tree — MEASURED, not
#: assumed:** `tiktoken`, `anthropic`, `transformers`, `tokenizers` and
#: `sentencepiece` all resolve to no module in this interpreter
#: (2026-08-19), and installing one would be reaching the network to
#: count a number. The vendor's own `count_tokens` endpoint would settle
#: it exactly and is a NETWORK CALL, so it is not made and this file
#: cannot make one.
#:
#: **WHAT IS MEASURED EXACTLY:** the CHARACTER COUNT of the real prompt,
#: byte for byte as `understand/prompts.py` assembles it — the ratified
#: texts, the taxonomy release read at run time, the campus slice, the
#: card so far. Those numbers are not arguable and they are what is
#: reported. **WHAT IS ESTIMATED:** characters → tokens.
#:
#: **THE BAND IS THIS HAND'S DECLARED ASSUMPTION, calibrated against
#: nothing in this repository, and it is said plainly so nobody reads it
#: as a measurement.** 3.8 characters/token is the point estimate for
#: mixed English prose; 3.4–4.2 is a ±11% band around it, and the run is
#: priced at all three.
#:
#: **THE ERROR HAS A DIRECTION AND IT DECIDES WHICH END TO BUDGET
#: AGAINST.** These prompts are not pure prose: U2 carries the 37
#: taxonomy leaves and U3/U8 carry the campus list, both dense in
#: hyphenated identifiers (`asset-elev-aspen-3`), which a BPE tokenizer
#: splits harder than English. The true count therefore sits toward the
#: LOW chars/token end — that is, the HIGH token end — so **the high end
#: of every range below is the honest number to budget against**, and a
#: real tokenizer would move the answer up rather than down.
CHARS_PER_TOKEN = 3.8
CHARS_PER_TOKEN_BAND = (3.4, 4.2)


def tokens_from_chars(chars: int, chars_per_token: float) -> int:
    """The one conversion, in one place, so every number below moves
    together the day a real tokenizer replaces the estimate."""
    return math.ceil(chars / chars_per_token)


def usd(*, tokens_in: int, tokens_out: int,
        rate_in: float, rate_out: float) -> float:
    """Tokens → dollars. `spend._priced_spend`'s own arithmetic, applied
    to an estimate instead of to the sealed ledger — deliberately the
    same shape, so a dry-run number and a real month's number are
    computed the same way."""
    return tokens_in / 1_000_000 * rate_in + tokens_out / 1_000_000 * rate_out


def dry_run_cost(conn, cases: list[dict], *, tenant_id: str, new_card) -> dict:
    """**WHAT ONE GRADING RUN WOULD COST — WITH NO WIRE IN REACH.**

    His ruling, the eleventh council (2026-08-19): *measure before
    spending.* Nobody had computed what one corpus grading run costs, and
    he will not be asked to approve a run priced at a number nobody
    calculated.

    **THERE IS NO `call` PARAMETER, AND THAT IS THE STRUCTURAL
    GUARANTEE.** `grade_live` takes a wire because grading a mind needs
    one; this function builds `scripted(case)` internally and offers no
    seam through which a live wire could be passed — a caller cannot make
    this dispatch a model call even by mistake, because there is nowhere
    to put one. (`test_corpus` pins that absence by signature, and the
    package's egress tripwire refuses the socket underneath it either
    way.)

    **THE PROMPT IS THE REAL ONE, THROUGH THE REAL PIPELINE.** The
    accounting does not re-implement the round loop and then price its
    own model of the machine — the second source of truth that would
    quietly stop matching. It runs `run_pipeline` with the PRODUCTION
    builder as the prompt source and the case's own scripted answers as
    the wire, so what is counted is what the real rounds really built:
    the card-so-far block that only exists in rounds 2 and 3, U2's
    rendered taxonomy, U3's and U8's campus slice, and the REPORT block
    over the case's own words.

    **`new_card(case)` MUST SEED THE REPORT ROW.** `prompts_for` renders
    the REPORT block from `spine.reports`; a card with no report builds a
    prompt with the person's words missing, which is not the prompt a
    live run sends and would understate every number here.

    **WHAT DOES NOT DISPATCH IS COUNTED SEPARATELY, because a naive
    62 × 8 overstates.** U5 is in `STEPS_WITHOUT_AN_INPUT` — its prompt is
    still BUILT and hashed into the seal, and it is never sent, so it
    costs nothing (C5-5's own words: *"costs NOTHING, rather than paying
    for a model call on a question the system cannot ask"*). And U1 gates:
    a card it stops breaks the round loop, so seven steps are never built
    and never sent. Both the realistic path and the every-step ceiling are
    returned; neither is presented alone.

    Returns CHARACTERS, never dollars — the exact measurement, with the
    estimate applied by the reader at a stated chars/token. Rates and the
    monthly ceiling come from `spend._ceiling`, the same row `spend.py`
    prices the real ledger from; a second reader here would be a second
    price basis, which is the one thing a budget may not have.
    """
    from packages.spine.understand.pipeline import run_pipeline
    from packages.spine.understand.spend import _ceiling
    from packages.spine.worker import MAX_TOKENS_PER_STEP

    priced = _ceiling(conn)
    if priced is None:
        raise Unconfigured(
            "no `ai_spend_ceiling` policy row: there is no ratified price "
            "basis to value these tokens against, and inventing one here "
            "would be exactly the made-up number this accounting exists to "
            "refuse")
    usd_month, rate_in, rate_out = priced

    rows: list[dict] = []
    structural_only = []
    for case in cases:
        if "reports" in case:
            structural_only.append(case["id"])
            continue
        card_id = new_card(case)
        built: dict[str, object] = {}
        dispatched: list[str] = []
        answer = scripted(case)

        graph_release = graph_release_in_force(conn)

        def build(step, card_so_far, _card=card_id, _built=built,
                  _graph=graph_release):
            prompt = ratified_prompts(conn, _card, step, card_so_far,
                                      taxonomy_release=TAXONOMY_RELEASE,
                                      graph_release=_graph)
            _built[step] = prompt
            return prompt

        def call(step, prompt, on_progress, _seen=dispatched, _ans=answer):
            _seen.append(step)
            return _ans(step, prompt, on_progress)

        run_pipeline(conn, tenant_id=tenant_id, card_id=card_id, call=call,
                     prompts=build, input_refs=[f"report:{case['id']}"],
                     taxonomy_release=TAXONOMY_RELEASE,
                     graph_release=graph_release,
                     model_for=lambda step: ("corpus-scripted", "dry-run"))

        # The gated card never reaches rounds 2 and 3, so those prompts
        # were never built. The CEILING model needs them, and the only
        # honest way to get one is to build it — at an EMPTY card so far,
        # which UNDERSTATES the ceiling by exactly the card-so-far block.
        # Named here rather than folded in silently.
        assumed: list[str] = []
        for step in STEPS:
            if step not in built:
                built[step] = ratified_prompts(
                    conn, card_id, step, {},
                    taxonomy_release=TAXONOMY_RELEASE,
                    graph_release=graph_release)
                assumed.append(step)

        chars_in = {s: len(built[s].system) + len(built[s].user)
                    for s in STEPS}
        # **THE OUTPUT ESTIMATE COMES FROM THE CONTRACTS' OWN SHAPE, not
        # from a guess about verbosity.** `response_for` is the answer
        # the case authored, in the keys `CLAIM_TYPES[step]` requires,
        # serialised the way a model is told to serialise it ("one JSON
        # object and nothing else"). That is the smallest lawful answer
        # for this case; a real model's rationale runs longer, which is
        # why the ceiling below uses the wire's own cap instead.
        chars_out = {s: len(json.dumps(response_for(case, s), sort_keys=True))
                     for s in STEPS}
        rows.append({
            "id": case["id"],
            "dispatched": list(dispatched),
            "gated": len(dispatched) <= 1,
            "built_at_empty_card": assumed,
            "chars_in_real": sum(chars_in[s] for s in dispatched),
            "chars_out_real": sum(chars_out[s] for s in dispatched),
            "chars_in_ceiling": sum(chars_in.values()),
            "chars_in_by_step": chars_in,
        })

    return {
        "rates": {"usd_per_mtok_in": rate_in, "usd_per_mtok_out": rate_out,
                  "usd_month_ceiling": usd_month},
        "max_tokens_per_step": MAX_TOKENS_PER_STEP,
        "steps": len(STEPS),
        "cases": rows,
        "structural_only": structural_only,
        "dispatches_real": sum(len(r["dispatched"]) for r in rows),
        "dispatches_ceiling": len(rows) * len(STEPS),
        "gated_cases": sum(1 for r in rows if r["gated"]),
        "chars_in_real": sum(r["chars_in_real"] for r in rows),
        "chars_out_real": sum(r["chars_out_real"] for r in rows),
        "chars_in_ceiling": sum(r["chars_in_ceiling"] for r in rows),
    }


def case_usd(row: dict, cost: dict, chars_per_token: float,
             *, ceiling: bool = False) -> float:
    """One case's price on the realistic path, or at the every-step
    ceiling where the output is the wire's own `max_tokens` cap rather
    than the case's authored answer."""
    r = cost["rates"]
    if ceiling:
        return usd(tokens_in=tokens_from_chars(row["chars_in_ceiling"],
                                               chars_per_token),
                   tokens_out=cost["steps"] * cost["max_tokens_per_step"],
                   rate_in=r["usd_per_mtok_in"], rate_out=r["usd_per_mtok_out"])
    return usd(tokens_in=tokens_from_chars(row["chars_in_real"],
                                           chars_per_token),
               tokens_out=tokens_from_chars(row["chars_out_real"],
                                            chars_per_token),
               rate_in=r["usd_per_mtok_in"], rate_out=r["usd_per_mtok_out"])


def cost_report(cost: dict) -> str:
    """The table, priced at the point estimate and at both band ends.

    Printed AND asserted on, for the reason the coverage table already
    carries: a sharded gate swallows a green child's stdout, so a number
    that lived only here would be invisible in exactly the runs people
    trust.
    """
    r = cost["rates"]
    lo, hi = CHARS_PER_TOKEN_BAND
    rows = cost["cases"]
    lines = [
        "",
        "AC-6 CORPUS — WHAT ONE GRADING RUN WOULD COST (DRY RUN, NO WIRE)",
    ]
    if cost.get("structural_only"):
        lines.append("  Structural-only scenarios excluded from the estimate: "
                     + ", ".join(cost["structural_only"]))
    if not rows:
        lines.append("  No model cases to estimate. Estimated dispatches: 0.")
        return "\n".join(lines)
    lines += [
        f"  cases                     : {len(rows)}",
        f"  dispatches, realistic     : {cost['dispatches_real']}"
        f"   (U5 never dispatched; {cost['gated_cases']} card(s) gated at U1)",
        f"  dispatches, every-step    : {cost['dispatches_ceiling']}"
        f"   (the naive {len(rows)} x {cost['steps']})",
        f"  prompt characters, real   : {cost['chars_in_real']:,}",
        f"  answer characters, real   : {cost['chars_out_real']:,}",
        f"  price basis (0080, read via spend._ceiling): "
        f"${r['usd_per_mtok_in']}/MTok in · ${r['usd_per_mtok_out']}/MTok out",
        f"  monthly ceiling (his, card 7 2026-08-08)  : "
        f"${r['usd_month_ceiling']:.2f}",
        f"  output cap per step (worker.MAX_TOKENS_PER_STEP): "
        f"{cost['max_tokens_per_step']}",
        "",
        "  ESTIMATOR: characters / chars-per-token. No offline tokenizer "
        "exists in",
        "  this tree and no network call is made to count. The character "
        "counts are",
        "  EXACT; the band is a declared assumption, and identifier-dense "
        "blocks skew",
        "  the truth toward the HIGH token end — budget against the high "
        "column.",
        "",
        f"  {'chars/token':>13}  {'3.4 (high)':>12}  {'3.8 (point)':>12}  "
        f"{'4.2 (low)':>12}",
    ]

    def band(fn):
        return [fn(cpt) for cpt in (lo, CHARS_PER_TOKEN, hi)]

    full = band(lambda c: sum(case_usd(row, cost, c) for row in rows))
    ceil_ = band(lambda c: sum(case_usd(row, cost, c, ceiling=True)
                               for row in rows))
    per = band(lambda c: [case_usd(row, cost, c) for row in rows])
    lines += [
        f"  {'FULL RUN':>13}  " + "  ".join(f"${v:>11.4f}" for v in full),
        f"  {'  ceiling':>13}  " + "  ".join(f"${v:>11.4f}" for v in ceil_),
        f"  {'per case avg':>13}  "
        + "  ".join(f"${v / len(rows):>11.4f}" for v in full),
        f"  {'cheapest any':>13}  " + "  ".join(f"${min(v):>11.4f}"
                                               for v in per),
        f"  {'dearest':>13}  " + "  ".join(f"${max(v):>11.4f}" for v in per),
        f"  {'% of ceiling':>13}  "
        + "  ".join(f"{v / r['usd_month_ceiling'] * 100:>11.4f}%"
                    for v in full),
    ]

    dearest = max(rows, key=lambda row: case_usd(row, cost, CHARS_PER_TOKEN))
    cheapest_ungated = min((row for row in rows if not row["gated"]),
                           key=lambda row: case_usd(row, cost, CHARS_PER_TOKEN), default=None)
    lines += ["", "  THE CHEAPEST POSSIBLE FIRST LIVE ACT — ONE CASE:"]
    if cheapest_ungated is None:
        lines.append("    no ungated case in this estimate")
    else:
        lines.append(f"    cheapest UNGATED case   : {cheapest_ungated['id']} "
                     f"(${case_usd(cheapest_ungated, cost, lo):.4f} at the high-token "
                     "end) — seven real calls")
    lines.append(f"    dearest case            : {dearest['id']} "
                 f"(${case_usd(dearest, cost, lo):.4f} at the high-token end)")
    if cost["gated_cases"]:
        lines.append("    ('cheapest any' above is a U1-GATED card: ONE call, and it "
                     "proves only the gate.)")
    assumed = sorted({s for row in rows for s in row["built_at_empty_card"]})
    if assumed:
        lines.append(
            f"  CEILING RESIDUE, NAMED: steps {assumed} on gated cards were "
            "priced at an EMPTY card so far (they were never built), which "
            "UNDERSTATES the ceiling by that block.")
    return "\n".join(lines)
