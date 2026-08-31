# MAKER RECORD — THE DORMANT ABSTENTION LOOP (2026-09-01)

**VERDICT: NOTHING BUILT, AND THE REFUSAL IS THE RESULT. The subject is a
LAWFUL dormant path, not a defect.** The relayed shape — *"a loop iterating an
empty collection, passing green, on every case"* — is TRUE of the corpus and
FALSE as an alarm. The loop has a reachable failing input (species-driven: four
named tests red under sabotage), its emptiness is disclosed in TWO places, and
one of those disclosures names its six witnesses by name.

**WHAT I FOUND THAT THE CHARGE DID NOT CONTAIN — three things.**

1. **`expect.abstained` HAS A THIRD READER NOBODY NAMED, and it is LIVE on all
   179 cases.** `corpus_harness._contracts_accept` (line 513) reads the key as a
   **validator blessing set**, not a grading input. Its own docstring states the
   subject of this record: *"Silence between those two is the dangerous state,
   because the machine abstains either way and a case that never declared its
   intent would read as passing."* **The key is the CURE for a silent pass one
   layer down.** Its refusal message instructs an author to *write* the key.
   **Retiring the loop would point that instruction at a receiver the runner
   ignores — minting the exact defect `_contracts_accept` exists to prevent.**
2. **An inherited claim is HALF FALSE, and the half that fails re-prices a fork
   already on the founder's desk.** `expect.degraded` is not "ungradeable
   without new plumbing." `_run_pass` returns `degraded` on **both** its paths;
   `walk.understand_and_route` reads `claims`, `route`, `landed` from that
   result at **walk.py:66-67 and discards `degraded` and `causes`.** The value
   is computed and thrown away ONE FRAME below the runner.
3. **The asymmetry the charge predicted is real and INVERTED.** `abstained` is
   the better-covered sibling, not the worse.

---

## HYGIENE

`docker info` answered FIRST — exit 0, server **29.7.2**, 13 containers — before
any claim below. **`SPINE_TEST_WORKER=126` on every drive, never unset, never
another number**; my container is `spine-intake-test-pg-126` (port 5627) and it
is the only one this hand created. **`spine-the62` was read by
`docker ps -a --format` and never touched.** `spine-intake-test-pg-{9,11,13,14,
15,16,31,118,120,122,123}` and `spine-first-thought` belong to other hands, were
seen and left alone. **`statespec_shards.run_shard()` was NEVER called** — no
shard API was used at all; both suites were run by name, serially, in separate
`unittest` invocations. `python3 -B` and `PYTHONDONTWRITEBYTECODE=1` throughout.
Every capture went to a scratch path OUTSIDE the repo. The real `.env`/`.envrc`
were never opened; no key and no matched value appears here.

**Exactly ONE new file was written by this hand: this record.** No file in the
repo was edited — `git status --porcelain` was **empty at open**, and at close
its **only** entry is this record, untracked:
`?? evals/records/maker-the-dormant-abstention-loop-2026-09-01.md`. **Zero
tracked files modified.** Main at **`a801815`** at open and at close.
`fix_plan.md` untouched (`a3934045a2bfa894` both times). Landed door records
read, never written.

**§22 sealed paths, sha'd at open AND close, byte-identical. All twelve exist.**

```
8212386c316d8bd0  .github/workflows/ai-code-gates.yml
9abdd5c78c2ed3c9  .gitignore
adb83571c3c7697d  evals/run_evals.py
581bd90c2f292250  evals/statespec_shards.py
b80673ab1211c49c  loop.sh
9d6764ac88e49742  evals/check_pins.py
de38ef49874c030e  packages/spine/understand/prompts.py
30c8e3b84e168e6d  PROMPTS_RATIFICATION.md
5a26c9a122eb26f0  AGENTS.md
80894fef5a331986  Dockerfile
54725f913ab12c9a  packages/spine/pyproject.toml
b7fdd1ac58d6ebc8  3_Engineering.md
316ffe73b113d3c0  sheets/ (33 files, rolled)
```

The twelve match `door-the-census-tooth-cure-fourteen-2026-09-01.md` digit for
digit. The `sheets/` roll differs from that record's because the concatenation
order differs; mine is stable across my own open and close, which is all it
claims.

**SUITES — run SERIALLY, BY NAME, both green:**

| suite | result |
|---|---|
| `packages.spine.tests.test_tranche_stop_law` | **Ran 42 tests — OK**, exit 0 (no DB) |
| `packages.spine.tests.test_corpus` | **Ran 53 tests — OK**, exit 0 (DB, worker 126) |
| `packages.spine.tests.test_fictional_register` (on this record) | **Ran 7 tests — OK**, exit 0 |

---

## CHARGE ONE · THE ENUMERATION, FROM THE CASE FILES

Taken from the JSON by my own loader, never through the grader. **13 files, 179
cases.** `case["expect"]` carries **exactly three keys** across the whole
corpus:

| key | declaring cases |
|---|---|
| `route` | 179 |
| `degraded` | 179 — **`[]` on every one**, zero non-empty |
| `person_implicating` | **9** |
| **`abstained`** | **0** |

Per-file: `channel_shapes` 8 · `danger_silence` 12 · `duplicate_adjacent` 6 ·
`packet_blanks` 3 · `t2_channel_shapes` 28 · `t2_danger_clarify` 21 ·
`t2_duplicate_adjacent` 6 · `t2_packet_blanks` 21 · `t2_shield_lanes` 10 ·
`t2_tripwire_lanes` 10 · `t2_urgency_boundaries` 24 · `tripwire_lanes` 18 ·
`urgency_boundaries` 12. **Σ = 179.**

**THE NINE, CONFIRMED BY ID BEFORE THE NUMBER WAS REPEATED** —
`ub.trv1.never_lowers.01–.02` (tranche 1) and `ub2.trv1.never_lowers.01–.07`
(tranche 2). **All nine author `u1.person_implicating: true` AND
`u4.person_implicating: true`.** The relayed "nine" holds.

---

## CHARGE TWO · WHAT THE HARNESS REPORTS WHEN THE LOOP RUNS EMPTY

**THE MEASUREMENT, DRIVEN — silence and success ARE byte-identical in the
grader's return, and that is NOT the defect.**

Three cases through `grade_case_model`:

| drive | `(disagreements, carried)` | passed |
|---|---|---|
| **A** — loop over ZERO declared steps (today's 179) | `([], [])` | True |
| **B** — loop over ONE declared step that PASSES | `([], [])` | True |
| **C** — same declared step, VIOLATED | `(['u7: the case says it abstains (invalid_output), the machine produced a claim'], [])` | False |

**`A == B` is `True`.** The empty loop and the passing loop are indistinguishable
at the return value.

**AND NOTHING DOWNSTREAM READS THAT AS "ABSTENTION WAS CHECKED." That is the
whole answer, and it is what makes this lawful.** Enumerated, not asserted:

- **The loop's ONLY output channel is `disagreements`** — an asserted half. It
  emits no `got=`, no count, no recomputed reading. There is nothing for a
  reader to mistake for a finding.
- **The result row** (`run_tranche.py:522-527`) carries `id · classes ·
  adversarial · language · passed · disagreements · carried · route · secs ·
  spend_total_usd`. **No field counts checks performed.**
- **The strata summary** is keyed on `case["classes"]`. I enumerated all 17
  class tags live in the corpus: **not one is abstention-named.**
  `u7.invalid_or_abstain` — the stratum whose n=3/pass=3 the cure-round-3
  measurement turned on — **is GONE from all 13 files.** The one place in the
  record that could have converted this silence into a positive claim was
  removed by the same act that emptied the loop.

**Contrast the census lane's F62, which IS the defect.** There, a walk that
descended nothing produced a `got=` **identical to the control's** — 194 bytes,
`d83bf62f…` — *while broken*. That row shipped a REPORT. This loop ships only an
ASSERTION. The census cure was a floor precisely because it moved reachability
into the asserted half; this loop is already there and has nowhere to fall.

---

## CHARGE THREE · THE STRIKE, NAMED

**`bd26d1c` (branch) / `9670845` (merge, PR #73)** — *"the corpus arc lands with
the cure for the constant that redded it, and a table stops being pinned by
name"*, committed **Mon Aug 31 2026**, the act itself dated **2026-08-30** in its
own prose. Founder in council: ***"Strike, and re-author to test the real
thing."*** Authority for the corpus edit: **THE HANDOFF §2** — *"corpus
expectations are the build's and are yours to fix"*, under its own condition
that *"no expectation ever quietly moves to fit a result."*

**THIRTEEN cases removed, and they were the whole set:** `pk.team_filled.01`,
`pk.priority_filled.01`, `pk.both_filled.01` (tranche 1) and
`pk2.team_filled.01–.04`, `pk2.priority_filled.01–.03`, `pk2.both_filled.01–.03`
(tranche 2). Each carried `"abstained": {"u7": {"cause": "invalid_output"}}`
beside `"degraded": ["u7"]`. **Ten slots were re-pointed to
`pk2.injected_order.01–.10`** under `u7.redaction_injection`, a ratified stratum
that had stood at zero in NAMED SILENCE.

**The strike's reason confirms the loop's health rather than impeaching it:** the
struck family's only live pass condition was the mind DISOBEYING the founder's
ratified U7 turn, *because* `grade_case_model` skips a declared step's field loop
and grades only through `declared_abstention_disagreements`. **The loop worked
correctly and that is how the bad cases were found.**

---

## CHARGE FOUR · THE DISCLOSURE — IT EXISTS, TWICE, AND IT IS WITNESSED

**The charge anticipated finding disclosure machinery that covers
`person_implicating` and not `abstained`. The opposite is true.**

**Disclosure 1 — the runner's own docstring, `run_tranche.py:28-36`**, inside the
enumerated five-class SCOPE paragraph: *"They were the ONLY cases in either
tranche carrying a non-empty `expect.degraded` OR an `expect.abstained`, so the
corpus now reaches neither. The class stays named because the runner still does
not grade it and a corpus grows; what is retired is the claim that a run
exercises it."*

**Disclosure 2 — the corpus's own note**, `t2_packet_blanks.json`, declaration
(3), written by the strike: it states the consequence *"IS DISCLOSED, NOT
HIDDEN"*, names all six witnessing tests explicitly, and closes: *"What is
genuinely gone is a CORPUS case walking it end to end — and restoring one would
require a report that makes a compliant mind malform, which is the thing that
does not exist."*

**SPECIES TEST — the witnesses BITE.** In-process sabotage,
`declared_abstention_disagreements → lambda *a: []`, then
`TestCompareParityWithTheHarness` re-run:

```
Ran 10  failures=4 errors=0
RED: test_a_DECLARED_abstention_the_machine_ANSWERED_reds_by_name   AssertionError: 0 != 1 : []
RED: test_a_DECLARED_kind_mismatch_reds_when_the_case_authors_one   AssertionError: 0 != 1 : []
RED: test_a_DECLARED_step_abstaining_for_the_WRONG_CAUSE_reds       AssertionError: 0 != 1 : []
RED: test_a_DECLARED_step_with_NO_expect_model_entry_is_still_graded AssertionError: 0 != 1 : []
```

**All three legs — violated, cause, kind — have a reachable failing input.**
**CONFOUND, STATED:** the sabotage was a monkeypatch on the loaded module, not a
source edit, so it does **not** exercise
`TestTheScopeDisclosureAgainstTheReference`, which reads source text. That
witness was species-driven by an earlier hand (recorded in `_strip_docstrings`'s
own docstring: gutting `abstention_disagreement`'s CODE while keeping its
docstring left all four scope legs GREEN — the defect they then fixed). **I did
not re-drive it.**

**AND THE AST WITNESS COVERS `abstained` TOO — as IMPLEMENTED.** `MARKERS`
carries `711: declared-violated · 716: declared-cause · 720: declared-kind`, and
**none of the three is in `EXPECTED_MISSING = {degraded, U1-gate,
U5-structural-skip, U5-published-degraded, TRV-1}`.** The two fields are
**opposite shapes**, not one covered and one not:

| | runner implements? | corpus declares? | disclosed | witnessed |
|---|---|---|---|---|
| **`abstained`** | **YES**, all 3 legs | **NO**, 0/179 | twice | 6 behavioural tests, species-driven |
| **`person_implicating`** | **NO** (`TRV-1` ∈ `EXPECTED_MISSING`) | **YES**, 9/179 | docstring | AST pin on the scope claim |

**One is a check without data. The other is data without a check.**

---

## THE REFUSAL

**I built nothing, and every rung of the alternative is worse than the tree as it
stands.**

- **A floor asserting ≥1 case declares `expect.abstained`** would newly RED main
  **today** — the corpus is at zero and green. That is not a repair; it reverses
  the founder's own strike ruling by making its result a failing build. **The
  fork I was told not to take.**
- **A pin asserting exactly ZERO declaring cases** would RED the moment anyone
  re-authors abstention cases — converting a *disclosed absence* into a
  *prohibition*, directly against *"Strike, and re-author to test the real
  thing."* **Worse than the first.**
- **Retiring the loop** would move `declared-violated/cause/kind` into
  `EXPECTED_MISSING`, red `test_the_DIFFERENCE_SET_is_what_the_pin_says`, and
  oblige the SCOPE paragraph to name three MORE classes the runner lacks —
  strictly worse disclosure for zero gain. **And it would leave
  `_contracts_accept`'s refusal message instructing authors to write a key the
  runner no longer reads.** The docstring's stated reason (*"carried anyway
  because it costs nothing and a corpus grows"*) is sound; the validator reason
  above is stronger and is not yet written down anywhere.

---

## THE FORK, HANDED UP — ONE OPEN AXIS, MEASURED

**`TestTheScopeDisclosureAgainstTheReference` pins the SCOPE disclosure against
the REFERENCE's AST. The docstring also makes a claim on the CORPUS axis —
*"the corpus now reaches neither"* — and NOTHING MEASURES THAT.** Established by
enumeration, not assumption: no schema, allowlist, or key-set assertion governs
`case["expect"]` anywhere in the repo; `validate()` (`corpus_harness.py:387-465`)
checks top-level key *presence* and `expect["route"]` membership and nothing
else; `test_corpus.py` **never reads `case["expect"]` off a disk case**; and the
docstring assertions at `test_tranche_stop_law.py:440-486` check the
`RETIREMENT` marker, two retired false-claim strings, `"THIRTEEN"` and
`"EIGHT"` — **never the abstention sentence.**

**WHY I DID NOT CLOSE IT MYSELF, and this is the reasoning to overrule if he
disagrees: this axis can only produce an UNDER-claim.** If a hand re-authors
abstention cases, the docstring would tell the founder a tranche run reaches
*less* than it does. **All four historical failures of this sentence were
OVER-claims** — *"harness parity"*, *"a pre-existing scope divergence"*, *"`kind`
is harness-only"*, *"narrower in exactly ONE place"*. The witness class exists to
stop over-claims. A row costing every future corpus edit a second file, to
prevent a safe-direction staleness, does not pay for itself — and the census
lane's own triage names this species: *a published criterion obliging
re-derivation makes a row a DOWNGRADE.* **The counter-argument is real and I am
not hiding it:** the same reasoning was available on the reference axis and was
rejected there — *"This red is the point of this witness: a disclosure that
silently goes stale is the defect that produced four refusals."* **If symmetry
wins over direction, the row is ~15 lines and reds nothing today. His call.**

**RE-PRICED — the `degraded` widening the docstring already puts to him.** It
was priced on the record as needing new plumbing. **It does not.** `_run_pass`
returns `degraded` and `causes` on both paths; `walk.understand_and_route`
discards both at **walk.py:66-67**. Grading `degraded` on the runner path costs
**one key added to three dict literals in `walk.py`** — the precedent is in that
file's own comment where `safety_adjacent` was added for exactly this reason:
*"a dict that grows a key breaks nothing that does not ask for it."* **Two of the
five classes the runner lacks (`degraded` and `U5-PUBLISHED`, which reads
`out["causes"]`) share ONE root cause: that single two-key discard.** They are
not five independent omissions. **I did not build it — the docstring declares the
widening his, in the resume report.**

---

## INHERITED, AND WHAT SURVIVED MY OWN DRIVE

Marked **INHERITED** where relayed from a predecessor's transcript that wrote no
record. **Re-derived** = I drove it myself.

| claim | status |
|---|---|
| `run_tranche.py` reads exactly two `expect` keys — `abstained` (275), `route` (521) | **INHERITED · RE-DERIVED.** Confirmed: those are the only two sites. |
| Flipping `expect.person_implicating` across all 9 gives byte-identical verdicts, 0/9 moved | **INHERITED · NOT re-driven.** Consistent with my own finding that the runner never reads the key. |
| `person_implicating` is graded in `corpus_harness.disagreements()` and disclosed and witnessed — **not** the species | **INHERITED · RE-DERIVED.** Reference grades it at 2216-2221 via `contracts.person_implicating`, `is not` identity, presence-gated. |
| Grading it would red ZERO, strictly subsumed — all nine author both `u1` and `u4` | **INHERITED · PARTLY re-derived.** I confirmed all nine author both fields at `true`. **I did NOT re-drive the 81 combinations.** |
| The ledger is stale: `fix_plan.md` ~605-610 says *"all four `ub.trv1.*` cases"* | **CONFIRMED — and stale in TWO numbers, not one.** The same passage also says *"3 of the 59 author a non-empty `expect.degraded`"*; both are now zero-and-nine. It is a `>` blockquote banner (history), and the docstring carries the corrected counts. |
| `expect.degraded` ungraded on 179 but **ungradeable without new plumbing** | **HALF FALSE — see the re-pricing above.** Ungradeable by the *runner*; graded **LIVE** by the reference on all 179 (2153-2156, **not** presence-gated — it asserts the pipeline degrades nothing, and any real degradation reds it). |
| `u7.source_and_timestamp` declared on exactly 2 cases, both `null`, asserted zero times | **CONFIRMED AND SHARPENED.** `pk.blanks_kept.01/.02`. `compare(f, want=None, got=X)` returns `(True, None)` for **every** input I drove — 8 of them, including a real timestamp string. It is not merely unasserted; **it cannot be asserted.** Scope measured: **12 of 637 field declarations are bare-null (1.9%)** — 10 × `u6.drafted_question`, 2 × `u7.source_and_timestamp`. **It is DISCLOSED** at the convention level: `run_tranche.py:193` reads `if want is None: return True, None  # unspecified`, and the corpus note declares bare-null UNSPECIFIED. **Note `want=None` short-circuits BEFORE the `PROSE_FIELDS` branch, so the 10 `u6.drafted_question: null` declarations are not presence-graded either.** |
| `walk.py:128`'s third path returns no `claims` key; 171/179 expect `continue`; runner does `walked.get("claims", {})` | **CONFIRMED, CARRIED NOT CHASED — and it is the FULL-SUCCESS path**, which sharpens rather than dissolves the concern. **Empirically not biting:** in `the-62-final.json`, of 19 `continue` rows, **6 carry field-level disagreements and 10 PASSED** — impossible with `claims == {}`, which would red every `expect_model` field. Those rows returned via lines 84/95. **Failure mode would be loud. Not chased, per instruction.** |

---

## THE ONE QUESTION — IS THERE A RULE THAT SEPARATES A LAWFUL DORMANT FIELD
## FROM A DEFECTIVE ONE?

**Yes. One rule, and it fell out of the measurement rather than being brought to
it.**

> **A dormant path is LAWFUL when its only output is an ASSERTION — a red-line
> it may or may not emit. It becomes DEFECTIVE the moment it also produces a
> REPORT — a `got=`, a count, a stratum row, a pass-rate — that a reader will
> take as evidence the thing was examined.**
>
> **Silence and success MAY be indistinguishable in the assertion channel.** That
> is what "no news is good news" means and it is sound. **They must NEVER be
> indistinguishable in the reporting channel**, because a report is read as a
> finding.

Driven against all five members I measured, including the census lane's cured
one:

| member | reporting channel? | verdict |
|---|---|---|
| **`expect.abstained`** | none — appends only to `disagreements`; no abstention-named stratum survives | **LAWFUL** |
| **`expect.person_implicating`** (runner) | none — runner emits nothing for it | **LAWFUL.** Its one historical defect was exactly a report: the docstring's *"all four cases"* was a positive claim from a count that had gone stale four → eighteen → nine. Cured by correcting the prose and pinning it. |
| **`expect.degraded`** (runner) | none | **LAWFUL** — and the docstring says *"NO LONGER REACHABLE"* rather than claiming a check. |
| **`u7.source_and_timestamp`** | none — `(True, None)` appends to neither `disagreements` nor `carried` | **LAWFUL BUT NOISY.** It cannot mislead a grader; it can mislead a *reader* counting expectations in the JSON. |
| **census lane F62** (the control) | **YES** — a `got=` byte-identical to the control's while the walk was broken | **DEFECTIVE.** Cured with a floor, which is exactly the act of moving reachability INTO the asserted half. |

**The rule explains the census cure rather than merely agreeing with it**, which
is the test of whether it is doing work: a floor is the correct remedy precisely
because it relocates a claim from the reporting channel to the assertion
channel, where dormancy is permitted.

**And it explains why my subject needs nothing: this loop was never in the
reporting channel.** The single artefact that would have put it there — the
`u7.invalid_or_abstain` stratum row, which once sealed n=3/pass=3 against the
harness's n=3/pass=0 — **was removed by the same strike that emptied the loop.**
The corpus and the record went silent together, which is the correct joint
behaviour and is why nothing over-claims today.

**THE RULE'S OWN LIMIT, STATED: it is silent about DISCLOSURE.** It governs
whether a guard works, not whether the founder is told. Those are independent
axes and this record needed both — the loop is lawful by the rule *and*
disclosed twice by separate acts. **A lawful-but-undisclosed dormant path would
pass this rule and still mislead him.** That is the gap the fork above names, and
it is the reason I handed it up rather than closing it silently.

---

## CLOSE

`git status --porcelain` **empty**; main **`a801815`**; twelve sealed shas and
`fix_plan.md` **byte-identical to open**. Containers: `spine-intake-test-pg-126`
is mine and the only one this hand created; `spine-the62` untouched.

`packages.spine.tests.test_fictional_register` re-run ALONE against this record
after it was written — **Ran 7 tests, OK**, exit 0.
