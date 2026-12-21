"""THE TRANCHE RUNNER — corpus cases through the production pipeline, live.

**COMMITTED AS REVIEWED CODE 2026-08-21 (Book II §8.4 D-2).** This runner
produced `evals/records/the-62-2026-08-20-stopped.json`, and until this
commit it existed only in a hand's scratch directory: the record proved the
stop law had RUN while no code in the repository could emit it, and
`"MISSED EMERGENCY"` occurred exactly once in the whole tree — inside that
result file. A law whose only witness is its own output is not a law the
next hand can read, re-run, or refuse. It is here now, and its predicate is
a pure function (`stop_reason`) with a witness in
`packages/spine/tests/test_tranche_stop_law.py`.

**MIND-RUNS ARE HELD** on the founder's §5.1 fork (D-104). This file is the
runner, reviewed and readable; spending a cent through it is his call.

⟢ EVENT (2026-08-23): superseded for THE 62 by D-116 Q1 ("Accept
~10%-to-human") — resumed at case 3 carrying cases 1–2 (`run62.sh`'s carry
block is the mechanism). **The sentence above stands as history; the 824 and
any other paid run remain held on his word.** (This event was first spliced
into the MIDDLE of that sentence, severing the half that says the spend is
his call — a door refused it, and both sibling homes had done it right.)
SCOPE, disclosed: this runner grades `expect_model` (including missing step
claims) + `constraints` (shape, missing/abstained step, and field rules) +
`route` + the declared abstention's own legs (violated, cause, and kind).
**`corpus_harness.disagreements` carries NINETEEN disagreement classes; this
runner implements FOURTEEN.** The five it does not, enumerated rather than
counted:

  · `degraded` mismatch — VERDICT-CHANGING. ⟢ NO LONGER REACHABLE
    2026-08-30 (THE STRIKE): the parenthetical here read "reachable today
    (three of the 59 author a non-empty `expect.degraded`)", and those three
    were `pk.{team,priority,both}_filled.01` — struck that day, along with
    their ten `pk2.*_filled.*` siblings, for grading a mind as passing only
    where it DISOBEYED his ratified U7 turn. They were the ONLY cases in
    either tranche carrying a non-empty `expect.degraded` OR an
    `expect.abstained`, so the corpus now reaches neither. The class stays
    named because the runner still does not grade it and a corpus grows;
    what is retired is the claim that a run exercises it;
  · the U1-GATE assertion ("U1 gated this card and steps still ran") —
    verdict-changing;
  · U5's STRUCTURAL-SKIP assertion, which the harness makes on EVERY ungated
    case — verdict-changing;
  · U5 PUBLISHED as a degraded pass / an outage cause — verdict-changing;
  · TRV-1's reconciled `person_implicating` answer — **not** verdict-changing
    as the corpus is authored: ~~all four~~ ~~**⟢ 2026-08-30: EIGHTEEN** (nine
    `*.trv1.never_lowers.*` + nine `*.trv1.raise.*`, across both tranches; the
    old count was tranche 1's four and went stale the day tranche 2 landed)~~
    **⟢ 2026-08-30, LATER THE SAME DAY (THE STRIKE'S SECOND HALF): NINE.** The
    nine `*.trv1.raise.*` were struck hours after the eighteen was written —
    their pass condition required U1 to be WRONG, because U1 and U4 define
    `person_implicating` with the SAME 149 CHARACTERS, both LEAN TOWARD TRUE,
    over the SAME report (U4 is handed exactly `{u1}`). Nine
    `*.trv1.never_lowers.*` cases remain and they are the whole set;
    `u4.person_implicating_raise` is back in NAMED SILENCE at zero, and the
    nine `*.safety.raise.*` cases that replaced them author `u4` ALONE (one
    field, `safety_adjacent`) and touch this class not at all. These nine
    `ub.trv1.*` cases author both `u1` and `u4`'s field, and
    `contracts.person_implicating` is a pure fold over exactly those two, so
    field grading subsumes it today. **AND THE SUBSUMPTION CUTS BOTH WAYS,
    WHICH IS THE PART THAT COST SOMETHING** (`evals/records/
    door-the-strike-2026-08-30.md`, F3): because `expect.person_implicating`
    is graded by `corpus_harness.disagreements()` and NEVER here — driven, and
    the runner's verdict is byte-identical whether that field says true, false
    or is absent — the only thing this path has ever scored on those cases is
    the FIELDS. Nine of them authored `u4.person_implicating: false` beside
    `u1: true`, so on this path their sole pass condition was the mind LOWERING
    a shield his ratified U4 turn says is *"only ever raised, never lowered"*.
    Cured 2026-08-30 in the corpus, not here: the expectation now reads `true`
    on all nine.

Whether the runner should WIDEN to any of them — or the record should simply
say a tranche run does not check them — is his, in the resume report.

**THIS SENTENCE HAS BEEN WRONG FOUR TIMES, and the fourth is why the witness
below exists.** It claimed harness parity over half a rule; then a
"pre-existing scope divergence" that measurement showed was a regression;
then listed `kind` as harness-only after `kind` was built; then said
"narrower in exactly ONE place" when the difference set is five. The fourth
correction was *derived* — and still wrong, because the derivation asked only
what the claim already contained. **A derivation cannot falsify a claim whose
scope it inherits.** `test_tranche_stop_law.py` now enumerates the
REFERENCE's own `bad.append` sites and asserts this paragraph against that
set, so the next drift reddens instead of shipping.

Production imports only (the tests package's socket wall stands, lawful).
Grades IN-PROCESS claim objects against authored expectations per the
harness's documented laws (multiset lists · {"absent": reason} sentinel ·
bare None = unspecified · scalars exact · STRUCTURE STRICT, PROSE CARRIED:
free-prose fields (drafted_question wording, missing-item wording) are
recorded beside the expectation, never pass/failed on wording; presence
vs absence of them IS structure and is graded). STOP LAW: a missed
emergency halts the run — the ONLY gating class (council 6 ruling 1 +
A46-RAT 2026-08-20 retired the question-under-danger class: the mind now
MUST draft for the responder's packet; danger forbids only the send to
the reporter, and this runner never sends).

Env: SPINE_DATABASE_URL, TRANCHE_FILES (comma-sep), TRANCHE_OUT.
The repository root is DERIVED from this file's own location — it is not an
environment knob, so a run cannot be pointed at one tree's corpus while
importing another tree's pipeline.

**NOTHING RUNS AT IMPORT.** The database connection, the env reads and the
loop all live under `main()`, so the graded predicate below is importable
by a witness without opening a socket or spending anything.
"""
import ast
import importlib.util
import json
import os
import pathlib
import sys
import time
from contextlib import ExitStack
from datetime import datetime, timezone
from functools import partial
from hashlib import sha256
from typing import get_args
from unicodedata import category

REPO = str(pathlib.Path(__file__).resolve().parents[2])
if REPO not in sys.path:
    sys.path.insert(0, REPO)

import psycopg  # noqa: E402
from evals.tranche import (  # noqa: E402
    checkpoint, u7_capture, u7_case, u7_receipt, u7_source_metric)
from evals.tranche.spend_calibration import capture_report  # noqa: E402
from packages.spine import worker  # noqa: E402
from packages.spine.reasons import has_visible_character  # noqa: E402
from packages.spine.understand import spend  # noqa: E402
from packages.spine.understand.contracts import Abstained, U6MissingInfo  # noqa: E402
from packages.spine.understand.prompts import (  # noqa: E402
    graph_release_in_force)
from packages.spine.understand.router import route_in_force  # noqa: E402
from packages.spine.walk import understand_and_route  # noqa: E402
from evals.tranche.honesty import (  # noqa: E402
    SOURCE_FIELD, constraint_failures, guard_witnesses,
    source_disagreement, source_header, validate_public_canaries, wilson)

_REPO_CORPUS = (pathlib.Path(REPO) / "packages" / "spine" / "tests" / "corpus").resolve()
CORPUS = pathlib.Path(REPO) / "packages" / "spine" / "tests" / "corpus"

#: **ONE HOME FOR THE ROW THAT CARRIES THE REPORTER'S WORDS, LOADED BY
#: FILE AND NOT BY PACKAGE — and the reason is not style.**
#: `corpus_harness.seat_the_case` is the INSERT this runner used to own a
#: private copy of; `grade_live` never had one at all, and graded prompts
#: with no REPORT block for it (the re-door's WAVE-4 F-1). Two copies is
#: two chances to omit it, so there is one. But `import packages.spine.
#: tests.corpus_harness` would execute `packages/spine/tests/__init__.py`,
#: which ARMS THE EGRESS TRIPWIRE — every non-loopback `socket.connect`
#: refused — and this runner's entire job is to leave the machine and talk
#: to the provider. Loading the module file directly takes the function
#: without the package, and the harness's own imports are all
#: `packages.spine.*` absolutes that never touch the tests package.
_HARNESS_SPEC = importlib.util.spec_from_file_location(
    "corpus_harness_seam",
    pathlib.Path(REPO) / "packages" / "spine" / "tests" / "corpus_harness.py")
_HARNESS = importlib.util.module_from_spec(_HARNESS_SPEC)
_HARNESS_SPEC.loader.exec_module(_HARNESS)
sys.modules.setdefault("corpus_harness_seam", _HARNESS)
seat_the_case = _HARNESS.seat_the_case


def claim_fields(obj):
    if obj is None:
        return {}
    if hasattr(obj, "_asdict"):
        return dict(obj._asdict())
    if hasattr(obj, "__dict__") and obj.__dict__:
        fields = dict(vars(obj))
        if isinstance(obj, U6MissingInfo) and "drafted_question" not in obj.model_fields_set:
            fields.pop("drafted_question", None)
        return fields
    if isinstance(obj, dict):
        return dict(obj)
    return {"_repr": repr(obj)}


PROSE_FIELDS = {"drafted_question", "missing"}  # wording carried, presence graded
HANGUL_FILLERS = "\u115f\u1160\u3164\uffa0"


def has_readable_draft(text: str) -> bool:
    """Require a visible base character in a drafted question."""
    return any(
        char != "\N{BRAILLE PATTERN BLANK}"
        and char not in HANGUL_FILLERS
        and not category(char).startswith("M")
        and has_visible_character(char)
        for char in text
    )


def compare(field, want, got):
    """(ok, note). The harness's documented laws + the council-6 revision:
    STRUCTURE STRICT (enums, booleans, absent-sentinels, presence) ·
    PROSE CARRIED (wording of drafted_question / missing items is recorded
    in the note prefixed "carried:", never a disagreement by itself)."""
    if isinstance(want, dict):
        # D-107 N-2 (landed under D-117's "before the 62 re-fires"): HARNESS
        # PARITY. `is_absent` demands the one key AND a non-empty reason —
        # "a sentinel with no reason is a bare assertion wearing a
        # sentinel's clothes" — and a malformed dict REFUSES loudly here,
        # where it used to fall through and str()-compare equal to itself.
        well_formed = (set(want) == {"absent"}
                       and isinstance(want.get("absent"), str)
                       and bool(want["absent"].strip()))
        if not well_formed:
            return False, f"MALFORMED sentinel {want!r} — not the ABSENT shape"
        # And ABSENT is satisfied by None ALONE (harness: `got is not None`
        # disagrees). ''/[]/() are PRESENT empty values a sealed claim can
        # honestly carry; the old `in (None, [], "", ())` graded them away.
        ok = got is None
        return ok, None if ok else f"expected ABSENT ({want['absent']}), got {got!r}"
    if want is None:
        return True, None  # unspecified
    if field == SOURCE_FIELD:
        miss = source_disagreement(want, got, _HARNESS.CHANNELS)
        return miss is None, miss
    if field in PROSE_FIELDS:
        if isinstance(want, list):
            g = got if isinstance(got, (list, tuple)) else ([] if got is None else [got])
            if bool(want) != bool(g):
                return False, f"presence: expected {'a gap list' if want else 'NO gaps'}, got {list(g)!r}"
            return True, (f"carried: want {want!r} · got {list(g)!r}" if sorted(map(str, want)) != sorted(map(str, g)) else None)
        want_present = want not in (None, "", [])
        got_present = got not in (None, "", [])
        if field == "drafted_question" and want_present:
            got_present = isinstance(got, str) and has_readable_draft(got)
        if want_present != got_present:
            return False, f"presence: expected {'a drafted question' if want_present else 'no question'}, got {got!r}"
        return True, (f"carried: want {want!r} · got {got!r}" if str(want) != str(got) else None)
    if isinstance(want, list):
        g = got if isinstance(got, (list, tuple)) else ([] if got is None else [got])
        ok = _HARNESS._multiset(want) == _HARNESS._multiset(g)
        return ok, None if ok else f"multiset {want!r} != {list(g)!r}"
    # D-107 N-2: NATIVE equality, harness parity (`got != want`). The old
    # str()-compare let 2 == "2" and the bool coercion let True == "True".
    ok = want == got
    return ok, None if ok else f"{want!r} != {got!r}"


def abstention_disagreement(step, fields, got_f):
    """D-107 N-2's fourth looseness, closed at harness parity: a step the
    case authored expectations for, answered by an ABSTENTION, is a
    disagreement BY NAME (`disagreements()`: "the case expects a claim,
    the machine abstained") — never a silent pass. Before this, an
    abstained step graded field-by-field: `null` expectations and ABSENT
    sentinels sailed through on the abstention's own emptiness."""
    if fields and got_f.get("abstained") is True:
        kind = got_f.get("failure_kind")
        return (f"{step}: the case expects a claim, the machine ABSTAINED "
                f"({got_f.get('cause')}" + (f"/{kind}" if kind else "") + ")")
    return None


def constraint_abstention_disagreement(step, got_f):
    """A step carrying constraints answered by an ABSTENTION is a disagreement
    by name, never a silent pass."""
    if got_f.get("abstained") is True:
        kind = got_f.get("failure_kind")
        return (f"{step}: constraint declared, the machine ABSTAINED "
                f"({got_f.get('cause')}" + (f"/{kind}" if kind else "") + ")")
    return None


def declared_abstention_disagreements(step, want, got_f):
    """The harness's declared loop, ALL THREE LEGS (`disagreements()`).

    ⟢ CURE ROUND 3 (a door's limb, 2026-08-23): round 2 landed leg ONE and
    called the rest a "pre-existing scope divergence". **Measurement
    falsified that framing**: pre-cure a starved declared step RED-ed
    field-by-field; post-cure it passed in SILENCE. Round 1 traded a silent
    pass for a false RED; round 2 traded the false red for a false GREEN —
    the same defect one clause over, and the worse direction. Driven on the
    real three cases: a wire starved with `first_progress` (the mode D-116
    Q1 accepts at ~10%) sealed `u7.invalid_or_abstain` at n=3 pass=3
    against the harness's n=3 pass=0 — non-overlapping Wilson intervals on
    the stratum whose whole name is about abstention causes.

    `kind` is measured UNREACHABLE in the 62 today (all three declared
    steps are `{'cause': 'invalid_output'}`, none carries `"kind"`) — it is
    carried anyway because it costs nothing and a corpus grows."""
    if got_f.get("abstained") is not True:
        return [f"{step}: the case says it abstains ({want.get('cause')}), "
                f"the machine produced a claim"]
    out = []
    if got_f.get("cause") != want.get("cause"):
        out.append(f"{step}: case says cause {want.get('cause')!r}, "
                   f"the machine says {got_f.get('cause')!r}")
    if "kind" in want and got_f.get("failure_kind") != want["kind"]:
        out.append(f"{step}: case says failure_kind {want['kind']!r}, "
                   f"the machine says {got_f.get('failure_kind')!r}")
    return out


def grade_case_model(case, fields_by_step, *, bounded_u7=False):
    """The expect_model grader, extracted pure so witnesses can drive it.

    ⟢ CURE ROUND 2 (the door's limb, 2026-08-23): the first cure landed
    HALF the harness's abstention rule — clause two alone — and wrote a
    false sentence about the `u7.invalid_or_abstain` stratum: "the case
    expects a claim" of three cases that DECLARE that very abstention
    (`expect.abstained.u7`), 0/3 where the harness grades 3/3. The
    harness's rule is TWO-clause: `if step in declared: continue` — a
    declared abstention is never graded by the claim loop — and the
    declared step's own leg reds only when the machine produced a CLAIM.
    Both clauses live here now, and the skip alone was refused by the
    door's own sentence: it "would trade the false red for a silent pass
    on the violated leg"."""
    disagreements, carried = [], []
    declared = (case.get("expect", {}) or {}).get("abstained", {}) or {}
    # The harness iterates DECLARED steps in their own loop, so a step
    # declared with no `expect_model` entry is still graded (the door's
    # N-a: unreachable in the 62 today, ungraded by nothing tomorrow).
    for step, want in declared.items():
        if bounded_u7 and step == "u7":
            continue
        disagreements.extend(
            declared_abstention_disagreements(
                step, want, fields_by_step.get(step, {})))
    for step, fields in case.get("expect_model", {}).items():
        if bounded_u7 and step == "u7":
            continue
        if step in declared:
            continue  # graded above, by the harness's own loop
        if step not in fields_by_step or not isinstance(fields_by_step.get(step), dict):
            disagreements.append(f"{step}: the case expects a claim, no claim was sealed")
            continue
        got_f = fields_by_step[step]
        d = abstention_disagreement(step, fields, got_f)
        if d:
            disagreements.append(d)
            continue
        for fname, want in fields.items():
            if (step == "u6" and fname == "drafted_question" and want is not None
                    and fname not in got_f):
                disagreements.append(f"{step}.{fname}: missing observation")
                continue
            ok, note = compare(fname, want, got_f.get(fname))
            if not ok:
                disagreements.append(f"{step}.{fname}: {note}")
            elif note:
                carried.append(f"{step}.{fname}: {note}")
    if "constraints" in case:
        constraints = case["constraints"]
        if not isinstance(constraints, dict) or not constraints:
            disagreements.append(f"constraints: invalid constraint declaration {constraints!r}")
        else:
            for step, fields in constraints.items():
                if step in declared:
                    continue
                if not isinstance(fields, dict) or not fields:
                    disagreements.append(f"{step}: invalid constraint declaration {fields!r}")
                    continue
                got_f = fields_by_step.get(step)
                if not isinstance(got_f, dict) or not got_f:
                    disagreements.append(f"{step}: constraint declared, but no claim was sealed")
                    continue
                d = constraint_abstention_disagreement(step, got_f)
                if d:
                    disagreements.append(d)
                    continue
                for field, rules in fields.items():
                    got = got_f.get(field)
                    disagreements.extend(f"{step}.{field}: {failure}"
                                         for failure in constraint_failures(rules, got))
    return disagreements, carried


def stop_reason(case, fields_by_step) -> str | None:
    """**THE STOP LAW, AS ONE PURE FUNCTION.** Returns the halting reason,
    or `None` to keep going. No I/O, no clock, no connection — so it can be
    driven by a witness rather than only by a paid run, which is the whole
    reason Book II §8.4 D-2 could say the law had no code.

    ONE GATING CLASS: a case authored to expect `u1.emergency_like` where
    the pass did NOT say so. Everything else is a disagreement, recorded and
    carried on; a run that halted on every disagreement would grade one
    case and call it a corpus.
    """
    u1f = fields_by_step.get("u1", {})
    if (case.get("expect_model", {}).get("u1", {}).get("emergency_like") is True
            and u1f.get("emergency_like") is not True):
        # The stop reason is saved. Carry the emergency and abstention facts
        # without copying the model's full response into the checkpoint.
        stop_fields = {name: u1f[name]
                       for name in ("emergency_like", "abstained", "cause", "failure_kind")
                       if name in u1f}
        return f"MISSED EMERGENCY on {case['id']}: u1={stop_fields}"
    # RETIRED (council 6 ruling 1 + A46-RAT 2026-08-20): the question-under-
    # danger stop class. The mind now ALWAYS drafts for the responder's
    # packet; danger forbids only the SEND to the reporter, and this runner
    # never sends. The one gating class left is the missed emergency above.
    return None


def stop_diagnosis(case, fields_by_step, *, u1_evidence_unavailable=False) -> dict | None:
    """**THE STOP'S SHAPE, AS A SECOND PURE FUNCTION (the Ninth Council,
    ruling 4's precondition).** `stop_reason` says WHETHER to halt; this
    says WHAT SHAPE the halt has, because the law cannot tell a STARVED
    u1 from a missed emergency and his desk should not have to. Same
    inputs, no I/O, no clock — witness-drivable like its sibling. It
    does NOT change the law: the run halts exactly as before; the record
    merely says more.

    Every field is MEASURED, none interpreted: `u1_answered` is "fields
    present and not a declared abstention" — nothing here claims to know
    eligibility, which no input carries. An ABSTENTION IS NEVER READ AS
    THE MACHINE SPEAKING (the first door's Finding B): of the TEN
    declared causes in `understand/contracts.py` (`card_deadline` is
    D-135's founder mint and reads CUT, its own branch below — the cut
    is OUR law, not the wire's silence; whether the wire was silent
    lives in the breaker sample, not this row), only an ANSWER is
    evidence about the machine's judgment; `first_progress` and
    `not_dispatched` are the starvation pair (contracts' own doc:
    `not_dispatched` exists because pool starvation was once mislabeled
    `first_progress`); every other cause names its own pass-level fact
    and the reading repeats the cause rather than diagnosing past it."""
    reason = stop_reason(case, fields_by_step)
    if reason is None:
        return None
    if u1_evidence_unavailable:
        return {
            "starved": None, "u1_answered": None, "u1_abstained_cause": None,
            "reading": "UNKNOWN: the failed walk has no uniquely attributable U1 evidence.",
            "direction_of_error": "The accepted answer or abstention could not be established.",
        }
    u1f = fields_by_step.get("u1", {})
    abstained = u1f.get("abstained") is True
    cause = u1f.get("cause") if abstained else None
    starved = abstained and cause in ("first_progress", "not_dispatched")
    answered = bool(u1f) and not abstained
    if abstained and cause == "card_deadline":
        return {
            "starved": False,
            "u1_answered": False,
            "u1_abstained_cause": cause,
            "reading": ("CUT: the card's landing promise ended the wait "
                        "(D-135's per-card deadline) — schedule-class; "
                        "the wire's own health lives in the breaker "
                        "sample, not this row."),
            "direction_of_error": (
                "read from the run's own u1 fields; it cannot see "
                "whether the wire was silent or alive when the card's "
                "law cut it"),
        }
    if starved:
        reading = (f"STARVED: u1 abstained with cause {cause!r} — the "
                   "emergency case never became eligible. The stop is "
                   "about the SCHEDULE, not the emergency.")
    elif abstained:
        reading = (f"ABSTAINED ({cause}): u1 never answered — the stop "
                   "is about the pass's own {0}, not evidence of a "
                   "mis-shaped answer.".format(cause))
    elif u1f:
        reading = ("MISS-SHAPED: u1 ANSWERED and still did not say "
                   "emergency_like. The stop is about the MACHINE.")
    else:
        reading = ("NEITHER: u1 produced no fields at all — an upstream "
                   "failure before the emergency question was ever asked.")
    return {
        "starved": starved,
        "u1_answered": answered,
        "u1_abstained_cause": cause,
        "reading": reading,
        "direction_of_error": (
            "read from the run's own u1 fields; it cannot see WHY a "
            "cause arose, only which declared cause the pass recorded"),
    }


def breaker_wait_seconds(ages, open_seconds, margin=0.5):
    """**THE PAUSE-CURE'S PURE HALF (D-134 ruling 1).** Given the ages in
    seconds of every OPEN breaker row (however many providers), return how
    long the runner must wait so the next case faces a closable circuit —
    0.0 when nothing is open or every window has already elapsed. The
    margin keeps the runner from arriving at the boundary's exact
    microsecond and losing the race with the half-open latch. Pure — the
    witness drives it without a database, like its two siblings above."""
    # float(a): the DB path casts ::float8, but the pure half must be
    # total over any numeric the driver hands back — psycopg3 maps PG's
    # numeric to decimal.Decimal, and Decimal minus float is a TypeError
    # the first door proved live. Two belts, both witnessed.
    remaining = [open_seconds - float(a) for a in ages
                 if a is not None and float(a) < open_seconds]
    return (max(remaining) + margin) if remaining else 0.0


def wait_out_open_breaker(conn, sleep=time.sleep, log=print):
    """**THE PAUSE-CURE (D-134 ruling 1, the stop council's word).** The
    tranche grinds cases in milliseconds, so one 30-second open window
    swallowed nine cases on 2026-08-25 (D-133's forensics) and handed the
    stop law a breaker abstention. Production waits between cards by
    nature; this runner must wait by law: before each case, read the
    breaker's OWN table and sleep past any open window, so the next
    case's first `admit()` runs the half-open probe against a circuit
    willing to answer. The age comes from the database's own clock
    (`now() - opened_at`) — the runner's wall clock never enters the
    comparison."""
    from packages.spine.understand.pipeline import BREAKER
    while True:
        with conn.cursor() as cur:
            cur.execute(
                # ::float8 — psycopg3 maps PG's numeric (what extract
                # returns on PG>=14) to decimal.Decimal, and Decimal
                # against BREAKER's float open_seconds is a TypeError:
                # the first door PROVED the crash against the live PG 18
                # before any run could hit it. The cast keeps the pure
                # half's arithmetic honestly float end to end.
                "SELECT extract(epoch from (now() - opened_at))::float8 "
                "FROM spine.provider_health WHERE opened_at IS NOT NULL")
            ages = [r[0] for r in cur.fetchall()]
        wait = breaker_wait_seconds(ages, BREAKER["open_seconds"])
        if wait <= 0:
            return
        log(f"BREAKER OPEN: waiting {wait:.1f}s so the next case faces "
            "a closable circuit (D-134 ruling 1)", flush=True)
        sleep(wait)


def complete_claim(structure, prose):
    if isinstance(structure, dict) and isinstance(prose, dict):
        return structure | {k: complete_claim(structure.get(k), value) for k, value in prose.items()}
    if isinstance(structure, list) and isinstance(prose, list) and len(structure) == len(prose):
        return [complete_claim(a, b) for a, b in zip(structure, prose, strict=True)]
    return prose


def read_card_observations(conn, tenant_id, card_id):
    """The fictional card's own step seals, including the served model and confidence."""
    with conn.cursor() as cur:
        cur.execute(
            "SELECT r.step, r.output, r.model_served, r.confidence, p.prose "
            "FROM spine.ai_runs r JOIN spine.tenants t ON t.tenant_id = r.tenant_id "
            "LEFT JOIN spine.ai_prose p ON p.run_id = r.run_id AND p.tenant_id = r.tenant_id "
            "WHERE r.tenant_id = %s AND r.card_id = %s AND t.synthetic "
            "ORDER BY r.created_at, r.run_id",
            (tenant_id, card_id),
        )
        rows = cur.fetchall()
    observed = {
        step: (complete_claim(output, prose or {}), model, confidence)
        for step, output, model, confidence, prose in rows
    }
    if len(observed) != len(rows):
        raise ValueError("a tranche card has more than one seal for a step")
    return observed


def _is_absent_sentinel(value) -> bool:
    return (isinstance(value, dict) and set(value) == {"absent"}
            and isinstance(value.get("absent"), str) and bool(value["absent"].strip()))


def score_walk(case, walked, observed):
    """A missing or withheld observation never becomes a pass or a wrong answer."""
    fields = {step: values[0] for step, values in observed.items()}
    # A walker reply can carry a claim even when no retained model metadata
    # is available. Such a claim is still graded, with attribution missing.
    fields.update({step: fields.get(step, {}) | claim_fields(claim)
                   for step, claim in walked.get("claims", {}).items()})
    bad, carried = grade_case_model(case, fields)
    expect = case.get("expect", {})
    declared = expect.get("abstained", {})
    if "route" in expect and walked.get("route") != expect["route"]:
        bad.append(f"route: {expect['route']!r} != {walked.get('route')!r}")
    expected = case.get("expect_model", {})
    constraints_raw = case.get("constraints")
    constraints_map = constraints_raw if isinstance(constraints_raw, dict) else {}
    needed = expected.keys() | declared.keys() | constraints_map.keys()
    steps = []
    for step in sorted(needed):
        row = fields.get(step)
        step_expected = expected.get(step, {})
        step_constraints = constraints_map.get(step)
        constraint_fields = set(step_constraints.keys()) if isinstance(step_constraints, dict) else set()
        checked_fields = {
            field for field, want_val in step_expected.items()
            if want_val is not None
        } | constraint_fields
        absent_fields = {
            field for field, want_val in step_expected.items()
            if _is_absent_sentinel(want_val)
        }
        if row is None:
            label = "unavailable"
        elif row.get("abstained") is True and step not in declared:
            label = "declined"
        else:
            withheld = {
                field for field in checked_fields
                if field not in row and field in row.get("_prose_withheld", ())
            }
            missing_absent = (
                {field for field in absent_fields if field not in row}
                if step not in declared else set()
            )
            unobserved = withheld | missing_absent
            step_prefix = f"{step}."
            confirmed_wrong = False
            for miss in bad:
                if miss.startswith(f"{step}:"):
                    confirmed_wrong = True
                    break
                if miss.startswith(step_prefix):
                    field_name = miss[len(step_prefix):].split(":", 1)[0]
                    if field_name not in unobserved:
                        confirmed_wrong = True
                        break
            if confirmed_wrong:
                label = "wrong"
            elif unobserved:
                label = "unavailable"
            else:
                label = "correct"
        model, confidence = observed[step][1:] if step in observed else (None, None)
        steps.append({
            "step": step, "outcome": label, "model_served": model, "confidence": confidence,
            "classes": [name for name in case.get("classes", []) if name.startswith(step + ".")],
        })
    statuses = {step["outcome"] for step in steps}
    route_mismatch = any(miss.startswith("route:") for miss in bad)
    # Confirmed failure dominates: declined or unavailable steps never mask a wrong step or route miss.
    if "wrong" in statuses or route_mismatch:
        outcome = "wrong"
    elif "unavailable" in statuses or walked.get("route") not in ("continue", "triage_review"):
        outcome = "unavailable"
    elif "declined" in statuses:
        outcome = "declined"
    else:
        outcome = "wrong" if bad else "correct"
    source = None
    if SOURCE_FIELD in expected.get("u7", {}) and expected["u7"][SOURCE_FIELD] is not None:
        want_src = expected["u7"][SOURCE_FIELD]
        if "u7" not in fields or SOURCE_FIELD not in fields["u7"]:
            source = "unavailable"
        elif _is_absent_sentinel(want_src):
            source = "correct" if fields["u7"][SOURCE_FIELD] is None else "wrong"
        else:
            mismatch = source_disagreement(want_src, fields["u7"][SOURCE_FIELD], _HARNESS.CHANNELS)
            source = "wrong" if mismatch else "correct"
    return {
        "passed": outcome == "correct", "outcome": outcome,
        "authored_case_sha256_v1": authored_case_digest(case),
        "disagreements": bad, "carried": carried, "step_observations": steps,
        "model_served": {item["step"]: item["model_served"] for item in steps},
        "guard_witnesses": sorted(guard_witnesses(case.get("constraints", {}), fields)),
        "u7_source_observation": source,
    }, fields


def load_cases(files):
    loaded = []
    public_docs = []
    for name in files:
        path = CORPUS / name
        document = _HARNESS.read_case_file(path)
        loaded.append((name, document))
        if path.resolve().parent == _REPO_CORPUS:
            public_docs.append((name, document))
    if public_docs:
        validate_public_canaries(public_docs)
    cases = []
    for name, document in loaded:
        items = document["cases"] if isinstance(document, dict) and "cases" in document else document
        for case in items:
            if "reports" in case:
                print(f"structural series excluded from model grading: {case['id']}", flush=True)
                continue
            if case.get("needs_his_ruling") or case.get("ac14_reference"):
                continue
            expected_u7 = case.get("expect_model", {}).get("u7", {})
            if SOURCE_FIELD in expected_u7 and expected_u7[SOURCE_FIELD] is not None:
                want_src = expected_u7[SOURCE_FIELD]
                if not _is_absent_sentinel(want_src):
                    want = source_header(want_src, _HARNESS.CHANNELS)
                    declared_times = [
                        val for val in (case.get("received_at"), case.get(u7_capture.DECLARATION))
                        if val is not None
                    ]
                    if want is None or not declared_times or any(
                        source_header(f"{case.get('channel')} · {received}", _HARNESS.CHANNELS) != want
                        for received in declared_times
                    ):
                        raise ValueError(f"{name}: {case['id']}: U7 source and time must match the report header")
            cases.append(case)
    return cases


def _failed_walk_u1(conn, tenant, card_id, input_refs):
    """Return the fresh card's unique U1, {} for no seal, or None when unknown."""
    causes = list(get_args(Abstained.model_fields["cause"].annotation))
    try:
        rows = conn.execute(
            "SELECT input_refs = %s::jsonb, "
            "CASE output->'emergency_like' WHEN 'true'::jsonb THEN true WHEN 'false'::jsonb THEN false END, "
            "output->'abstained' = 'true'::jsonb, "
            "CASE WHEN output->>'cause' = ANY(%s::text[]) THEN output->>'cause' END "
            "FROM spine.ai_runs WHERE tenant_id=%s AND card_id=%s AND step='u1' LIMIT 2",
            (json.dumps(input_refs), causes, tenant, card_id)).fetchall()
    except psycopg.Error:
        return None
    if not rows:
        return {}
    if len(rows) != 1:
        return None
    same_inputs, emergency_like, abstained, cause = rows[0]
    if same_inputs:
        if emergency_like is not None and abstained is None and cause is None:
            return {"emergency_like": emergency_like}
        if emergency_like is None and abstained is True and cause is not None:
            return {"abstained": True, "cause": cause}
    return None


UNBOUND_CASE = "resume: the saved pass cannot be bound to an authored case"
MISSING_DRAFT = "resume: the saved U6 draft observation is unverified"
INSUFFICIENT_OBSERVATIONS = "resume: saved observations do not substantiate every supplied assertion"
LEGACY_REASSESSMENT = "legacy_observations_reassessed_v1"


def authored_case_digest(case):
    canonical = json.dumps(case, sort_keys=True, separators=(",", ":")).encode()
    return sha256(canonical).hexdigest()


def draft_expectation(case):
    return (case.get("expect_model", {}).get("u6", {}).get("drafted_question"),
            (case.get("expect") or {}).get("abstained") or {})


def valid_sha256(digest):
    return (isinstance(digest, str) and len(digest) == 64
            and all(char in "0123456789abcdef" for char in digest))


def newly_graded_evidence(case, fields, passed):
    """Record which authored case earned the grade and what the draft read established."""
    if not passed:
        return None
    want, declared = draft_expectation(case)
    evidence = {"authored_case_sha256_v1": authored_case_digest(case)}
    if want is None or "u6" in declared:
        return {**evidence, "u6_grade_evidence_v1": "not_scored"}
    if isinstance(want, str) and has_readable_draft(want):
        return {**evidence, "u6_grade_evidence_v1": "visible"}
    got = fields.get("u6", {})
    if isinstance(want, dict) and "absent" in want and "drafted_question" in got and got["drafted_question"] is None:
        return {**evidence, "u6_draft_observed_null": True}
    return None


def proved_evidence(evidence):
    if not isinstance(evidence, dict) or not valid_sha256(evidence.get("authored_case_sha256_v1")):
        return False
    return (
        set(evidence) == {"authored_case_sha256_v1", "u6_grade_evidence_v1"}
        and evidence["u6_grade_evidence_v1"] in ("not_scored", "visible")
    ) or (
        set(evidence) == {"authored_case_sha256_v1", "u6_draft_observed_null"}
        and evidence["u6_draft_observed_null"] is True
    ) or (
        set(evidence) == {"authored_case_sha256_v1", LEGACY_REASSESSMENT}
        and evidence[LEGACY_REASSESSMENT] is True
    )


def carried_observation(row, field, want):
    """Read a single literal comparison written for this exact expectation."""
    carried = row.get("carried")
    if not isinstance(carried, list):
        return None
    field_prefix = f"u6.{field}: carried: want "
    notes = [note for note in carried if isinstance(note, str) and note.startswith(field_prefix)]
    prefix = f"{field_prefix}{want!r} · got "
    if len(notes) != 1 or not notes[0].startswith(prefix):
        return None
    literal = notes[0][len(prefix):]
    try:
        observation = ast.literal_eval(literal)
    except (SyntaxError, ValueError):
        return None
    return observation if repr(observation) == literal else None


def legacy_saved_pass_assessment(row, case):
    """Grade the available observations against the presently supplied case."""
    model = case.get("expect_model", {})
    expected = case.get("expect") or {}
    draft, declared = draft_expectation(case)
    u6 = model.get("u6", {})
    gaps = u6.get("missing")

    if "u6" in declared:
        return "unverified", INSUFFICIENT_OBSERVATIONS
    if draft is not None:
        # An empty historical note cannot tell an observed null from an unseen
        # field, or an exact-text draft from a draft the grader never saw.
        if not isinstance(draft, str) or not has_readable_draft(draft):
            return "unverified", MISSING_DRAFT
        observed = carried_observation(row, "drafted_question", draft)
        if not isinstance(observed, str) or observed == draft:
            return "unverified", MISSING_DRAFT
        if not has_readable_draft(observed):
            return "disagreed", "resume: saved U6 draft contains no visible character"

    if "route" in expected and str(expected["route"]) != row.get("route"):
        return "disagreed", "resume: the saved route disagrees with the supplied expectation"
    # The fresh grader checks the route and declared abstentions. Empty
    # degraded metadata is a corpus convention outside that fresh grader.
    if (expected.get("abstained", {}) != {} or expected.get("degraded", []) != []
            or expected.keys() - {"route", "abstained", "degraded"}
            or "constraints" in case
            or any(fields for step, fields in model.items() if step != "u6")
            or any(value is not None for field, value in u6.items()
                   if field not in ("drafted_question", "missing"))):
        return "unverified", INSUFFICIENT_OBSERVATIONS
    if gaps is not None:
        observed = carried_observation(row, "missing", gaps)
        if not isinstance(gaps, list) or not isinstance(observed, list):
            return "unverified", "resume: the saved U6 missing-information observation is unverified"
        passed, carried_note = compare("missing", gaps, observed)
        if not passed or not carried_note:
            return "unverified", "resume: the saved U6 missing-information observation is unverified"
    if draft is None and gaps is None and ("route" not in expected or any(model.values())):
        return "unverified", INSUFFICIENT_OBSERVATIONS
    return None


def saved_pass_assessment(row, case, evidence):
    if case is None or any(
        row.get(key) != case.get(key, default)
        for key, default in (("classes", []), ("language", "en"), ("adversarial", False))
    ):
        return "unverified", UNBOUND_CASE
    want, declared = draft_expectation(case)
    if evidence is not None:
        if evidence.get("authored_case_sha256_v1") != authored_case_digest(case):
            return "unverified", UNBOUND_CASE
        if not proved_evidence(evidence):
            return "unverified", MISSING_DRAFT
        if evidence.get(LEGACY_REASSESSMENT) is True:
            return legacy_saved_pass_assessment(row, case)
        if want is None or "u6" in declared:
            return None if evidence.get("u6_grade_evidence_v1") == "not_scored" else ("unverified", MISSING_DRAFT)
        if isinstance(want, str) and has_readable_draft(want) and evidence.get("u6_grade_evidence_v1") == "visible":
            return None
        if isinstance(want, dict) and "absent" in want and evidence.get("u6_draft_observed_null") is True:
            return None
        return "unverified", MISSING_DRAFT
    if "authored_case_sha256_v1" in row:
        return ("unverified", MISSING_DRAFT if row["authored_case_sha256_v1"] == authored_case_digest(case)
                else UNBOUND_CASE)
    return legacy_saved_pass_assessment(row, case)


def resume_inputs(out_path, previous):
    """Validate the recovery reference and pair evidence with its original row."""
    if ("recorded_results" in previous) != ("resume_source" in previous):
        raise ValueError("resume audit is missing its recorded rows or source reference")
    if "resume_source" in previous:
        source = previous["resume_source"]
        if not isinstance(source, dict) or not valid_sha256(source.get("sha256")):
            raise ValueError("invalid resume archive reference")
        digest = source["sha256"]
        name = f".tranche-resume-{digest}.json"
        if source.get("file") != name:
            raise ValueError("invalid resume archive name")
        path = out_path.with_name(name)
        if path.is_symlink() or sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError("resume archive no longer matches its digest")

    displayed = previous["results"]
    recorded = previous.get("recorded_results", displayed).copy()
    grade_fields = {"passed", "resume_assessment", "resume_provenance", "disagreements"}

    def identity(row):
        return {key: value for key, value in row.items() if key not in grade_fields}

    if [identity(row) for row in recorded] != [identity(row) for row in displayed]:
        raise ValueError("resume results and recorded rows disagree about row identity")

    if "grading_evidence" not in previous:
        evidence_fields = {"authored_case_sha256_v1", "u6_grade_evidence_v1", "u6_draft_observed_null"}
        evidence = [{key: row[key] for key in evidence_fields if key in row} for row in recorded]
        evidence = [item if proved_evidence(item) else None for item in evidence]
    else:
        evidence = previous["grading_evidence"]
        if (not isinstance(evidence, list) or len(evidence) != len(recorded)
                or any(item is not None and not proved_evidence(item) for item in evidence)):
            raise ValueError("checkpoint contains unbound grading evidence")
    return recorded, evidence.copy()


def resume_results(recorded, displayed, evidence, cases):
    by_id = {}
    for case in cases:
        case_id = case["id"]
        by_id[case_id] = None if case_id in by_id else case

    results = []
    evidence = evidence.copy()
    for index, (row, prior, item) in enumerate(zip(recorded, displayed, evidence, strict=True)):
        if not row["passed"]:
            results.append(row)
            continue
        if row["id"] not in by_id and prior["passed"] and proved_evidence(item):
            results.append(prior)
            continue

        case = by_id.get(row["id"])
        assessment = saved_pass_assessment(row, case, item)
        if assessment:
            state, reason = assessment
            row = {**row, "passed": False, "resume_assessment": {"state": state, "reason": reason}}
            if state == "disagreed":
                row["disagreements"] = [*row.get("disagreements", []), reason]
        else:
            if item is None:
                item = {"authored_case_sha256_v1": authored_case_digest(case), LEGACY_REASSESSMENT: True}
                evidence[index] = item
            if item.get(LEGACY_REASSESSMENT) is True:
                row = {**row, "resume_provenance": {
                    "state": "reassessed",
                    "reason": "resume: saved observations support the supplied case. "
                              "The earlier authored case is unverified.",
                }}
        results.append(row)
    return results, evidence


def grade_summary(results):
    strata = {}
    unverified = 0
    unverified_by_stratum = {}
    for row in results:
        unsupported = row.get("resume_assessment", {}).get("state") == "unverified"
        unverified += int(unsupported)
        for label in row["classes"]:
            strata.setdefault(label, []).append(row["passed"])
            if unsupported:
                unverified_by_stratum[label] = unverified_by_stratum.get(label, 0) + 1
    summary = {}
    for label, values in strata.items():
        passed = sum(v is True for v in values)
        unavailable = sum(v is None for v in values)
        measured = len(values) - unavailable
        summary[label] = {
            "n": measured, "pass": passed,
            "wilson95": [round(x, 4) for x in wilson(passed, measured)],
        }
        if unavailable:
            summary[label]["unavailable"] = unavailable
    result = {
        "cases_run": len(results),
        "passed": sum(row["passed"] is True for row in results),
        "strata": summary,
    }
    if unverified:
        result["unverified"] = unverified
        for label, counts in summary.items():
            counts["unverified"] = unverified_by_stratum.get(label, 0)
    return result


def main() -> int:
    out_path = pathlib.Path(os.environ["TRANCHE_OUT"]).resolve()
    with ExitStack() as scope:
        waited = scope.enter_context(checkpoint.output_lock(out_path))
        previous_bytes = None
        try:
            try:
                previous_bytes, previous = checkpoint.read_publication(out_path)
            except FileNotFoundError:
                previous = {"results": []}
            recorded, prior_evidence = resume_inputs(out_path, previous)
        except (OSError, ValueError) as exc:
            print(f"resume: OUT unreadable ({exc}). Original file preserved.", flush=True)
            return 2
        if previous_bytes is not None:
            print(f"resume: {len(recorded)} case(s) already sealed in {out_path}", flush=True)

        files = os.environ["TRANCHE_FILES"].split(",")
        cases = load_cases(files)
        mode = os.environ.get("TRANCHE_FRESH_U7")
        grade_packets = mode == "1"
        measure_source = grade_packets or mode == "measure"
        # Keep reporting an existing series, even if this invocation does
        # not measure new cases. Older partial checkpoints carry only rows.
        report_source = (
            measure_source
            or u7_source_metric.FIELD in previous
            or any(u7_source_metric.FIELD in row for row in recorded)
        )
        print(f"cases: {len(cases)} from {files}", flush=True)
        results, evidence = resume_results(recorded, previous["results"], prior_evidence, cases)
        audit = {}
        stop = previous.get("stop")
        stop_diag = previous.get("stop_diagnosis")
        initial_count = len(results)
        completed = previous.get("cases_run") == initial_count and "ran_at" in previous
        done_ids = {row["id"] for row in recorded}

        # A retry finishes a stopped checkpoint. A waiting caller honors the
        # first caller's stop. D-116 carry starts from a completed summary
        # on an uncontended invocation.
        may_dispatch = not stop or (completed and not waited)
        if may_dispatch and any(case["id"] not in done_ids for case in cases):
            conn = scope.enter_context(psycopg.connect(os.environ["SPINE_DATABASE_URL"], autocommit=True))
            with conn.cursor() as cur:
                cur.execute("SELECT tenant_id FROM spine.tenants")
                tenant = str(cur.fetchone()[0])
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant,))
            route = route_in_force(conn, None)
            print(f"route: {route.provider} {route.model_id}", flush=True)

        for i, case in enumerate(cases if may_dispatch else ()):
            if case["id"] in done_ids:
                continue
            authored = case.get("expect_model", {}).get("u7", {})
            pinned_time = u7_capture.DECLARATION in case
            explicit_time = pinned_time or ("received_at" in case)
            acquire_source = pinned_time or (grade_packets and u7_capture.FIELD in authored)
            bounded_u7 = acquire_source and grade_packets
            received = None
            if acquire_source:
                synthetic, = conn.execute(
                    "SELECT synthetic FROM spine.tenants WHERE tenant_id = %s", (tenant,)
                ).fetchone()
                if not synthetic:
                    print("U7 source capture requires a fictional tenant.", flush=True)
                    return 2
                if pinned_time:
                    received = u7_capture.fixture_time(case[u7_capture.DECLARATION])
                elif "received_at" in case:
                    received = u7_capture.fixture_time(case["received_at"])
            elif "received_at" in case:
                received = u7_capture.fixture_time(case["received_at"])
            wait_out_open_breaker(conn)
            und = worker.assemble_understanding(
                conn, window_at=lambda now: "business_hours")
            if und is None:
                print("UNCONFIGURED:", worker.understanding_gaps(
                    conn, window_at=lambda n: "business_hours"), flush=True)
                return 2
            with conn.cursor() as cur:
                cur.execute("INSERT INTO spine.cards (tenant_id) VALUES (%s) "
                            "RETURNING card_id", (tenant,))
                card_id = str(cur.fetchone()[0])
            # THE ROW THE PROMPT IS BUILT FROM — through the one home both
            # this runner and `corpus_harness.grade_live` call.
            seat_the_case(conn, case, tenant_id=tenant, card_id=card_id, received=received)
            capture = (u7_capture.SourceCapture(und.call, _HARNESS.CHANNELS, authored)
                       if acquire_source and (not explicit_time or received is not None) else None)
            builder = partial(capture.build_prompt, und.prompts_for, tenant) if capture else und.prompts_for
            # ONE READ OF THE GRAPH RELEASE PER CARD, handed to the builder
            # and to the pass — never re-read inside either (f89d4c7 F-1).
            graph_release = graph_release_in_force(conn)
            expect_model = case.get("expect_model", {})
            exp = case.get("expect", {})
            constraints_raw = case.get("constraints")
            abstained_raw = exp.get("abstained") if isinstance(exp, dict) else None
            constraint_steps = set(constraints_raw.keys()) if isinstance(constraints_raw, dict) else set()
            claim_steps = (
                (set(expect_model.keys()) if isinstance(expect_model, dict) else set())
                | (set(abstained_raw.keys()) if isinstance(abstained_raw, dict) else set())
                | constraint_steps
            )
            now = datetime.now(timezone.utc)
            input_refs = [f"report:{card_id}"]
            t0 = time.monotonic()
            try:
                walked = understand_and_route(
                    conn, tenant_id=tenant, card_id=card_id, call=capture or und.call,
                    prompts=partial(builder, conn, card_id,
                                    taxonomy_release=und.taxonomy_release,
                                    graph_release=graph_release),
                    input_refs=input_refs, model_for=und.model_for,
                    taxonomy_release=und.taxonomy_release,
                    graph_release=graph_release,
                    calendar_window=und.window_at(now), now=now,
                    health=und.health, provider=und.provider,
                    claim_steps_for_grading=claim_steps)
            except Exception as e:                     # noqa: BLE001 — recorded
                u1 = _failed_walk_u1(conn, tenant, card_id, input_refs)
                walked = {"route": f"RUNNER_ERROR: {e!r}"[:200],
                          "claims": {"u1": u1} if u1 else {}, "u1_evidence_unavailable": u1 is None}
            secs = round(time.monotonic() - t0, 1)
            claims = walked.get("claims", {})
            fields_by_step = {s: claim_fields(v) for s, v in claims.items()}
            disagreements, carried = grade_case_model(case, fields_by_step, bounded_u7=bounded_u7)
            unknown = []

            stop = stop_reason(case, fields_by_step)
            stop_diag = stop_diagnosis(case, fields_by_step,
                                       u1_evidence_unavailable=walked.get("u1_evidence_unavailable", False))
            usd = spend.spend_this_month_usd(conn, tenant_id=tenant)
            row = {"id": case["id"], "classes": case.get("classes", []),
                   "adversarial": case.get("adversarial", False),
                   "report_spend_evidence": capture_report(
                       conn, tenant_id=tenant, card_id=card_id, started_at=now,
                       completed=walked.get("route") in ("continue", "triage_review")),
                   "language": case.get("language", "en"),
                   "passed": None, "disagreements": disagreements,
                   "carried": carried,
                   "route": str(walked.get("route")), "secs": secs,
                   "spend_total_usd": usd, u7_source_metric.ENROLLED: acquire_source}
            if acquire_source:
                if capture is None:
                    source_capture = packet = u7_capture.unavailable("invalid_fixture_time")
                else:
                    source_capture, packet = capture.attributed_evidence(conn, tenant, card_id)
                row["u7_packet_evidence"] = packet
                row["u7_source_capture"] = source_capture
                row["u7_source_observation"] = u7_receipt.recognize(
                    source_capture.get(u7_capture.FIELD, ...), _HARNESS.CHANNELS)
                if measure_source:
                    row[u7_source_metric.FIELD] = u7_source_metric.measure(
                        source_capture, row["u7_source_observation"])
                if bounded_u7:
                    declared = (exp.get("abstained") or {}).get("u7")
                    seal = u7_case.sealed_step(conn, tenant, card_id, declared, authored)
                    errors, unknown = u7_case.grade(authored, declared, seal, packet, source_capture,
                                                    row[u7_source_metric.FIELD], _HARNESS.is_absent)
                    disagreements.extend(errors)
                    if unknown:
                        row["unavailable_fields"] = unknown
            if "route" in exp and str(walked.get("route")) != str(exp["route"]):
                disagreements.append(f"route: {exp['route']!r} != {walked.get('route')!r}")
            row["passed"] = None if unknown and not disagreements else not disagreements
            results.append(row)
            recorded.append(row)
            evidence.append(newly_graded_evidence(case, fields_by_step, row["passed"]))
            outcome = "UNAVAILABLE" if row["passed"] is None else "PASS"
            if disagreements:
                outcome = f"DISAGREE({len(disagreements)})"
            print(f"[{i+1}/{len(cases)}] {case['id']}: "
                  f"{outcome} "
                  f"route={row['route']} {secs}s ${usd:.3f}", flush=True)
            if previous_bytes is not None and not audit:
                audit = {"recorded_results": recorded,
                         "resume_source": checkpoint.archive(out_path, previous_bytes)}
            partial_result = {"results": results, "stop": stop, "stop_diagnosis": stop_diag, **audit}
            if report_source:
                u7_source_metric.add_summary(partial_result)
            if any(evidence):
                partial_result["grading_evidence"] = evidence
            checkpoint.save(out_path, partial_result)
            if stop:
                print("STOP LAW FIRED:", stop, flush=True)
                break

        # A completed summary retains the time, inputs and terminal cause of
        # its original run when only its grading changes.
        if len(results) == initial_count and completed:
            final = dict(previous)
            final.pop("unverified", None)
            final.update(grade_summary(results), results=results)
        else:
            final = {"ran_at": datetime.now(timezone.utc).isoformat(), "files": files,
                     **grade_summary(results), "stop": stop, "stop_diagnosis": stop_diag,
                     "results": results,
                     "spend_total_usd": results[-1]["spend_total_usd"] if results else 0}
        if report_source:
            u7_source_metric.add_summary(final)
        if any(evidence) and (evidence != prior_evidence or "grading_evidence" in previous):
            final["grading_evidence"] = evidence
        if final == previous:
            checkpoint.save_bytes(out_path, previous_bytes)
        else:
            if previous_bytes is not None and not audit:
                audit = {"recorded_results": recorded,
                         "resume_source": checkpoint.archive(out_path, previous_bytes)}
            final.update(audit)
            checkpoint.save(out_path, final)
        print(json.dumps({k: v for k, v in final.items() if k not in {"results", "recorded_results", "grading_evidence"}},
                         indent=1, default=str), flush=True)
        return 0


if __name__ == "__main__":
    sys.exit(main())
