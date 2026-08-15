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
    CLAIM_TYPES, STEPS, Abstained, person_implicating,
)
from packages.spine.understand.pipeline import STEPS_WITHOUT_AN_INPUT
#: **THE PRODUCTION BUILDER, UNDER THE NAME `worker.py` GIVES IT.** Mode two
#: grades a MIND, so the prompt it is graded against must be the one
#: production sends — never this module's `prompts_for`, which is scaffolding
#: for grading CASES.
from packages.spine.understand.prompts import prompts_for as ratified_prompts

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
    "u6.clarify_under_danger",      # hard invariant — C5-6, ruled + enforced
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
    """The raw response the scripted provider returns for one step."""
    return {**_BASE, **_SCAFFOLD[step], **case["expect_model"].get(step, {})}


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
            if isinstance(want, (str, bool, int, float)) and got != want:
                bad.append(f"{cid}: {step}.{name} — case says {want!r}, "
                           f"the sealed claim says {got!r}")
    return bad


# ── coverage: the distance to 824, printed ───────────────────────────

def countable(case: dict) -> bool:
    """Does this case count toward a ratified floor?

    NO for a case whose expected judgment waits on a founder ruling, and
    no for an AC-14 cross-reference. Both still RUN — they guard the
    machine today — they simply cannot be counted toward a number he has
    not yet made decidable.
    """
    return not case.get("needs_his_ruling") and not case.get("ac14_reference")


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

    Everything else is real and runs: the card, the actual
    `run_pipeline`, the sealed claims read back through `disagreements`,
    and AC-6's whole scoring law.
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
    results = []
    for case in cases:
        # **THE WORKER'S OWN WIRING, LINE FOR LINE** (`worker.py`): the
        # connection and the card are bound HERE and the seam `run_pipeline`
        # sees is exactly `(step, card_so_far)`, so §5.1's "Card so far"
        # column is real in mode two too. The release is the ONE constant —
        # a builder rendering one taxonomy into the prompt while the runner
        # judged the reply against another is a disagreement no score would
        # ever show.
        card_id = new_card()
        out = run_pipeline(
            conn, tenant_id=tenant_id, card_id=card_id, call=call,
            prompts=partial(prompts, conn, card_id,
                            taxonomy_release=TAXONOMY_RELEASE),
            input_refs=[f"report:{case['id']}"],
            taxonomy_release=TAXONOMY_RELEASE,
            model_for=lambda step: ("live", "unpinned"))
        misses = disagreements(case, out)
        results.append({"id": case["id"], "classes": case["classes"],
                        "passed": not misses, "misses": misses,
                        "adversarial": bool(case.get("adversarial")),
                        "language": case.get("language", "en")})
    return {**grade(results), "results": results}
