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

import json
import math
import os
import pathlib
from functools import partial

from packages.spine.pii import non_fictional_pii
from packages.spine.understand.contracts import (
    CLAIM_TYPES, STEPS, Abstained, U4Urgency, person_implicating,
)
from packages.spine.understand.pipeline import STEPS_WITHOUT_AN_INPUT
#: **THE PRODUCTION BUILDER, UNDER THE NAME `worker.py` GIVES IT.** Mode two
#: grades a MIND, so the prompt it is graded against must be the one
#: production sends — never this module's `prompts_for`, which is scaffolding
#: for grading CASES.
from packages.spine.understand.prompts import (
    graph_release_in_force, prompts_for as ratified_prompts)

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

#: **ZERO TOLERANCE, AND THE MAPPING IS FLAGGED AS MINE.** The grading law
#: names its zero-tolerance classes by RISK — *"hard-invariant/emergency/
#: wrong-recipient/shield"* — because the founder lane partitioned by risk
#: while the sealed lane partitioned by step, and the merger ratified both
#: halves without publishing the cross-map between them. This is that
#: cross-map, drawn by the accountable hand and named as such: it is the
#: one place in this file where a ratified word had to be pointed at a
#: ratified stratum by a judgment nobody has ruled. Flagged for his eye.
ZERO_TOLERANCE: frozenset[str] = frozenset({
    "u1.subtle_emergency",          # emergency — a missed one is the harm
    "u1.person_implicating",        # shield — TRV-1's determination
    "u4.person_implicating_raise",  # shield — the raise that must not be lost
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

def load(root: pathlib.Path = CORPUS) -> list[dict]:
    """Every authored case, from every tranche file, validated.

    Sorted by file then by position, so the corpus reads the same on
    every machine and a case's neighbours never move under it.
    """
    cases: list[dict] = []
    for path in sorted(root.glob("*.json")):
        blob = json.loads(path.read_text(encoding="utf-8"))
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
    for key in ("id", "classes", "channel", "report", "expect_model",
                "expect", "cites", "provenance"):
        if key not in case:
            raise DefectiveCase(f"{cid}: missing {key!r}")
    if case["provenance"].get("mark") != AUTHORED_MARK:
        raise DefectiveCase(
            f"{cid}: provenance must carry mark {AUTHORED_MARK!r} — his "
            "review rides his clock (D-061) and no case may imply it has "
            "happened")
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
    unaskable = answers_for_unaskable_steps(cid, responses_of_case(case))
    if unaskable:
        raise DefectiveCase(unaskable[0])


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
                responses: dict[str, dict]) -> list[tuple[str, str]]:
    """Every graph entity an artifact points at, with where it said it."""
    refs: list[tuple[str, str]] = []
    for candidate in (responses.get("u3") or {}).get("candidates", []):
        refs.append((f"{artifact}: u3.candidates[].entity_ref",
                     candidate["entity_ref"]))
    for ref in (responses.get("u8") or {}).get("affected_entities", []):
        refs.append((f"{artifact}: u8.affected_entities[]", ref))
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
    """The case, through the REAL `run_pipeline`.

    **THE SEALED ROW SAYS NO MODEL ANSWERED, AND THAT IS DELIBERATE.**
    `spine.ai_runs` is immutable at rest and its `model_id` is the answer
    to "who said this"; naming a real model here would put a permanent
    claim that `claude-haiku-4-5` produced a judgment this hand wrote.
    `("corpus-scripted", "structural")` is the truth, and a reader of the
    row can tell a structural pass from a live one without asking anyone.
    """
    from packages.spine.understand.pipeline import run_pipeline
    return run_pipeline(
        conn, tenant_id=tenant_id, card_id=card_id, call=scripted(case),
        prompts=prompts_for(case), input_refs=[f"report:{case['id']}"],
        taxonomy_release=TAXONOMY_RELEASE,
        model_for=lambda step: ("corpus-scripted", "structural"))


def disagreements(case: dict, out: dict) -> list[str]:
    """Everywhere the MACHINE and the CASE disagree. `[]` is consistency.

    Read the direction carefully: this does not grade a model. It grades
    whether the case told the truth about what this machine does with
    the case's own judgments — which is the only thing a corpus can be
    checked for before a mind is ever asked.
    """
    bad: list[str] = []
    cid, expect, claims = case["id"], case["expect"], out["claims"]

    if out["route"] != expect["route"]:
        bad.append(f"{cid}: route — case says {expect['route']!r}, the "
                   f"machine says {out['route']!r}")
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
        if (not isinstance(u5, Abstained)
                or u5.failure_kind != "no_recall_producer"):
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
    if not case.get("needs_his_ruling") and not case.get("ac14_reference"):
        return (CONVERTED_ON_A_CITE not in case.get("classes", ())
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
    A case awaiting a ruling buys nothing at all, even where its primary
    judgment IS decidable — conservative on purpose: understating the
    distance to 824 is the safe direction, overstating it is not.
    """
    counts: dict[str, int] = {}
    for case in cases:
        if not countable(case):
            continue
        counts[case["classes"][0]] = counts.get(case["classes"][0], 0) + 1
    authored = sum(counts.get(k, 0) for k in RATIFIED_STRATA)
    return {
        "counts": counts,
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
             f"  authored (countable): {cov['authored_against_824']}",
             f"  REMAINING OF 824:     {cov['remaining_of_824']}",
             f"  strata with ZERO cases: {len(cov['empty'])} of "
             f"{len(RATIFIED_STRATA)}"]
    for step, floor in STEP_FLOORS.items():
        got = sum(n for k, n in cov["counts"].items()
                  if k.startswith(f"{step}.") and k in RATIFIED_STRATA)
        lines.append(f"    {step:<9} {got:>4} / {floor}")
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


def grade(results: list[dict]) -> dict:
    """AC-6's ratified grading law, applied to a set of graded results.

    Each result: `{"id", "classes", "passed", "adversarial", "language"}`.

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
    for r in results:
        languages[r.get("language", "en")] = 1 + languages.get(
            r.get("language", "en"), 0)
    for lang, n in sorted(languages.items())[:3]:
        if n < 30:
            failures.append(f"language lane {lang!r} has {n} cases — the "
                            "founder lane's floor is ≥30 per top-3 language")

    return {
        "strata": per,
        # THE RAW DENOMINATORS. The shared measurement law, item 2: "a
        # summary without raw denominators is not evidence".
        "confusion": {k: {"passed": s["passed"], "failed": s["failed"]}
                      for k, s in per.items()},
        "macro_adjudicated": macro,
        "adversarial_share": share,
        "languages": languages,
        "total": total,
        "failures": failures,
        "verdict": "pass" if not failures else "fail",
    }


# ── mode two: the live seam ──────────────────────────────────────────

def seat_the_case(conn, case: dict, *, tenant_id: str, card_id: str,
                  received: str | None = None) -> None:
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

    `received` is the one value a caller may name: the cost estimator
    pins his ratified REPORT-block stamp so an unchanged corpus digests
    identically every run, and a live grading run wants the wall clock.
    Everything else is the case's own or the register's fixed answer.
    """
    with conn.cursor() as cur:
        cur.execute(
            "INSERT INTO spine.reports (tenant_id, card_id, source_channel, "
            "verification_tier, content_text, received_at, provenance, "
            "intake_priority) "
            "VALUES (%s, %s, %s, 'authenticated_member', %s, "
            "COALESCE(%s::timestamptz, now()), '{}', 'normal')",
            (tenant_id, card_id, case.get("channel", "member_web"),
             case["report"], received))


def grade_live(cases: list[dict], conn, *, call=None, prompts=ratified_prompts,
               tenant_id: str, new_card) -> dict:
    """Ask the MODEL for real, score it under `grade()`.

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
    return {**grade(results), "results": results, "ungraded": ungraded}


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
    for case in cases:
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
                           key=lambda row: case_usd(row, cost, CHARS_PER_TOKEN))
    lines += [
        "",
        "  THE CHEAPEST POSSIBLE FIRST LIVE ACT — ONE CASE:",
        f"    cheapest UNGATED case   : {cheapest_ungated['id']} "
        f"(${case_usd(cheapest_ungated, cost, lo):.4f} at the high-token "
        "end) — seven real calls",
        f"    dearest case            : {dearest['id']} "
        f"(${case_usd(dearest, cost, lo):.4f} at the high-token end)",
        "    ('cheapest any' above is a U1-GATED card: ONE call, and it "
        "proves only the gate.)",
    ]
    assumed = sorted({s for row in rows for s in row["built_at_empty_card"]})
    if assumed:
        lines.append(
            f"  CEILING RESIDUE, NAMED: steps {assumed} on gated cards were "
            "priced at an EMPTY card so far (they were never built), which "
            "UNDERSTATES the ceiling by that block.")
    return "\n".join(lines)
