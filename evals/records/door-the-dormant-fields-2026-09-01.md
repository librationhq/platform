# DOOR RECORD — THE DORMANT FIELDS AND THE RULE (2026-09-01)

**VERDICT: CONFIRM the refusal. REFUSE the rule as stated. NO FATAL IS OPEN.**

The maker built nothing and was right to. All three grounds hold, and two of
them hold *harder* than the record claims: I drove the species test with a
**source edit** rather than a monkeypatch and it reds **FIVE** tests, not four —
the AST scope witness bites too — and I found a **THIRD disclosure the record
does not name**, which is the only one of the three that is an *assertion*
rather than prose.

Two artefacts are headed for the founder's desk and **neither is safe as
written**:

1. **The `degraded` re-price is an UNDER-COUNT.** "One key added to three dict
   literals in `walk.py`" omits the grading code, the SCOPE docstring, and a
   **pinned test constant that reds the moment the change lands**. I measured
   the red. A hand who trusts the number lands a red gate. And the number is
   the smaller half of the story: the widening is not plumbing, it is a
   **grading-policy change that would convert every wire degradation into a
   case failure on paid runs**.
2. **The rule omits REACHABILITY** — the one property the maker's own
   investigation turned on everywhere it did real work — and its headline
   evidence, the census cure, is **mis-described**. As written it returns
   LAWFUL for `u7.source_and_timestamp`, a guard the same record proves can
   never fire.

Everything else in the record survives contact.

---

## HYGIENE

`docker info` answered **FIRST** — exit 0, server **29.7.2**, 13 containers,
4 running. **`SPINE_TEST_WORKER=127` on every drive, never unset, never another
number.** **I created NO container.** `spine-intake-test-pg-{118,120,122,123}`
were running and belong to other hands; `spine-intake-test-pg-{9,11,13,14,15,
16,31}`, `spine-first-thought` and **`spine-the62`** were read by
`docker ps -a --format` and **left alone — `spine-the62` was never touched**.
No DB suite was run, so no container was needed.

**`statespec_shards.run_shard()` was NEVER called.** No shard API was used at
all; suites were run by name with `python3 -B -m unittest`. `python3 -B` and
`PYTHONDONTWRITEBYTECODE=1` throughout. Every capture went to a scratch path
**outside the repo**. The real `.env`/`.envrc` were never opened; no key and no
matched value appears here.

**THE SOURCE EDITS WERE MADE OUTSIDE THE REPOSITORY.** The charge asked for a
source-edit species drive. Editing a tracked file in place — even briefly —
risks redding another hand's gate run while four of their containers are live.
So I `rsync`'d the tree (minus `.git` and `web/`, 15 MB) to a scratch mirror
outside the repo, verified the runner byte-identical (`f579da1e908892e4`, 29895 bytes,
in both), and made every edit there. **Zero tracked files in the repository
were modified at any point.**

**Exactly ONE new file was written by this hand: this record.** `git status
--porcelain` at open carried one entry — the maker's untracked record — and at
close carries two: the maker's and mine. **Zero tracked files modified.** Main
**`a801815`** at open and at close.

**§22 sealed paths, sha'd at OPEN and CLOSE, byte-identical. All twelve exist.**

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

**All thirteen match the maker's record and
`door-the-census-tooth-cure-fourteen-2026-09-01.md` digit for digit — including
the `sheets/` roll**, which the maker's record expected to differ on
concatenation order. Sorted-path concatenation reproduces it exactly, so that
roll is a comparable value across hands, not only a self-consistent one.

`fix_plan.md` **untouched** (`a3934045a2bfa894`, 1165793 bytes, both times) —
read only, never appended. `sheets/` read, never written; no ⌁/⚑ mark touched,
no blank filled. Landed door records read, **never edited** — what they owe is
named below.

**⟢ AND THE DIGEST FORMAT IS NOT COSMETIC — this record found that out on
itself.** My first close used decimal `cksum`, and
`test_fictional_register::test_every_telephone_number_is_in_the_fictional_
register` **RED** on this file: four of the thirteen values are ten-digit runs
starting 2-9, which is exactly `pii.PHONE`'s bare-NANP alternative
(`[2-9]\d{9}`), fail-safe by the founder's Q-39 ruling. `pii.py:50-54` says why
hex is correct — *"Hex boundaries take the digests and the UUID while keeping
every prose form"* — and the lookarounds are `(?<![0-9A-Fa-f])`. **A sealed
list published in decimal cannot pass this repo's own register; hex is not a
convention, it is the only format the guard admits.** Re-run after the switch:
**Ran 7 — OK**, exit 0.

**SUITES:**

| suite | result |
|---|---|
| `packages.spine.tests.test_tranche_stop_law` (real repo) | **Ran 42 — OK**, exit 0 (no DB) |
| `packages.spine.tests.test_tranche_stop_law` (mirror, baseline) | **Ran 42 — OK**, exit 0 |
| `packages.spine.tests.test_fictional_register` (on this record) | **Ran 7 — OK**, exit 0 (after the digest fix below) |

---

## CHARGE ONE · THE STRIKE, AND A DISCLOSURE THAT IS FOUR-LEGGED

### The attribution — CONFIRMED on content, three precision defects on form

**The load-bearing leg is exact.** Re-derived at the parent `ef5c919` by piping
`git show` into a parser (no checkout): **182 cases across 13 files, and exactly
13 carried a non-empty `expect.degraded` or any `expect.abstained` key** — a set
**identical** to the thirteen named, no more and no fewer. At `bd26d1c` the same
sweep returns **0**. All thirteen carried a **byte-identical** `expect` block:

```json
{"abstained": {"u7": {"cause": "invalid_output"}}, "degraded": ["u7"], "route": "triage_review"}
```

all classed `["u7.invalid_or_abstain"]`, each filling a struck U7 field
(`responsible_team: "facilities"`, `priority: "P1"`, `priority: "urgente"`…).
The founder's words appear **verbatim in five landed places**
(`sheets/TRANCHE_2_REVIEW_SHEET.md:60`, both corpus notes,
`evals/records/door-the-strike-2026-08-30.md:3`, `test_corpus.py:77`). Ten slots
re-pointed to `pk2.injected_order.01–.10` under `u7.redaction_injection`,
`adversarial: true`, all ten. **The charge's premise holds: the loop is not
broken; it is the instrument that found the bad cases.**

Three defects of form, all **MINOR**, none touching the conclusion:

- **D1 · `9670845` is a SQUASH commit, not a merge.** One parent (`ef5c919`),
  the same parent as `bd26d1c`, and an identical tree
  (`25bf6108326f0567a93b28bf7e2b7ce616e23a84` for both). **`bd26d1c` is NOT an
  ancestor of main** — it survives only on
  `remotes/origin/the-corpus-arc-lands-with-the-cure-for-the-constant-that-red`.
  Attribution by content is exact; the word "merge" is not.
- **D2 · the commit removed TWENTY-TWO case ids, not thirteen.** The other nine
  are `ub.trv1.raise.01–.02` + `ub2.trv1.raise.01–.07` — a **second strike**
  under a **different** founder ruling (*"Strike and re-author"*, no comma; the
  sheet's "second ruling the same night"), replaced by nine
  `ub*.safety.raise.*` under `u4.safety_adjacent_raise`. Corpus arithmetic:
  **182 → 179** (−22, +19). The maker's *"THIRTEEN cases removed, and they were
  the whole set"* is **true of the abstention/degraded carriers** — which is
  what it means — and **false of the commit**. Anyone re-deriving "the strike"
  from `bd26d1c` and getting 13 is counting one of two strikes.
- **D3 · the commit MESSAGE documents neither strike.** Its body is the
  `UNICODE_TABLE = "16.0.0"` pin cure; it contains zero hits for `strike`,
  `thirteen`, `abstain` or `degraded`, and `2026-08-30` only inside a filename.
  The date, the authority and the case list live **only in the diff**.

### The disclosure — REAL, LOAD-BEARING, and there are THREE, not two

**Disclosure 1** (`run_tranche.py:28-36`) — CONFIRMED verbatim: *"They were the
ONLY cases in either tranche carrying a non-empty `expect.degraded` OR an
`expect.abstained`, so the corpus now reaches neither."*

**Disclosure 2** (`t2_packet_blanks.json`, declaration (3)) — CONFIRMED: *"THE
CONSEQUENCE IS DISCLOSED, NOT HIDDEN"*, six witnessing tests named, and **all
six exist by name** in `packages/spine/tests/test_tranche_stop_law.py` (each
`grep -c "def …"` = 1).

**⟢ DISCLOSURE 3, WHICH THE MAKER'S RECORD DOES NOT NAME — AND IT IS THE ONLY
ONE THAT IS AN ASSERTION.** `packages/spine/tests/test_corpus.py:116` defines
`COVERED`, and its comment says in its own words: *"2026-08-30, THE STRIKE:
`u7.invalid_or_abstain` OUT — its thirteen cases are struck … unauthorable as a
live measurement."* That set is **PINNED by equality** at `test_corpus.py:1507-
1508` (`assertEqual(set(cov["covered"]) & set(H.RATIFIED_STRATA), COVERED)`),
and the complement is *"DERIVED and printed, never hand-maintained — a hand-kept
'empty' list is a list that goes stale in the flattering direction."*

**This matters by the maker's own rule.** Disclosures 1 and 2 are PROSE — they
can go stale silently. Disclosure 3 is an **asserted** census row that reports
the stratum as **NOT COVERED**, in the honest direction, and reds if that moves.
The record's strongest evidence was sitting in the file it did not open.

### The species test — DRIVEN WITH A SOURCE EDIT. **FIVE reds, not four.**

In the mirror, `declared_abstention_disagreements`'s **code** was gutted to
`return []` (13 body lines removed) with its **docstring left intact** — the
exact shape an earlier hand used to expose `_strip_docstrings`'s first defect.

```
Ran 42 tests   FAILED (failures=5)
FAIL: test_a_DECLARED_abstention_the_machine_ANSWERED_reds_by_name      AssertionError: 0 != 1 : []
FAIL: test_a_DECLARED_step_abstaining_for_the_WRONG_CAUSE_reds          AssertionError: 0 != 1 : []
FAIL: test_a_DECLARED_step_with_NO_expect_model_entry_is_still_graded   AssertionError: 0 != 1 : []
FAIL: test_a_DECLARED_kind_mismatch_reds_when_the_case_authors_one      AssertionError: 0 != 1 : []
FAIL: test_the_DIFFERENCE_SET_is_what_the_pin_says
      AssertionError: Items in the first set but not the second:
      'declared-violated'
      'declared-cause'
```

**The four named tests red exactly as the monkeypatch showed — and the AST
scope witness reds too.** The maker's stated confound is therefore resolved in
the favourable direction: the disclosure machinery covers this loop on **both**
axes it has, not one.

**⟢ AND A LIMIT OF THE AST WITNESS, MEASURED, WHICH NO RECORD CARRIES.** It
caught **two of the three legs, not three**. Marker `720: ("declared-kind",
"failure_kind")` stayed resolvable because the token `failure_kind` is **shared
with `abstention_disagreement`**, the *undeclared* sibling one function above.
Gut the declared function entirely and the AST witness still cannot see that the
`kind` leg is gone. **The `kind` leg is held by the behavioural test alone.**
Neither witness family is sufficient by itself; together they are. That is a
fact about the witness set worth carrying, and it argues *against* ever retiring
either family in favour of the other.

---

## CHARGE TWO · THE MEASUREMENT — ALL THREE LEGS DRIVEN. **THE RULING HOLDS.**

The byte-identity is real, driven through the real grader:

| drive | `(disagreements, carried)` |
|---|---|
| **A** — zero declared steps (today's 179) | `([], [])` |
| **B** — one declared step that PASSES | `([], [])` |
| **C** — same step, VIOLATED | `(['u7: the case says it abstains (invalid_output), the machine produced a claim'], [])` |

`A == B` is `True`. **And nothing downstream reads it as "checked."** Each leg
derived independently:

- **LEG 1 — the loop's only output channel is `disagreements`. CONFIRMED.**
  `declared_abstention_disagreements` returns a list of strings, `extend`ed into
  `disagreements` at `run_tranche.py:280-282`. It never touches `carried`, on
  any path. And the second clause seals it: a **declared** step's `expect_model`
  entry is `continue`d past (`if step in declared: continue`), so a declared
  step contributes to `carried` **never**.
- **LEG 2 — the result row counts no checks. CONFIRMED.** The row
  (`run_tranche.py:526-531`) carries ten fields: `id · classes · adversarial ·
  language · passed · disagreements · carried · route · secs ·
  spend_total_usd`. The final summary (`551-562`) adds `ran_at · files ·
  cases_run · passed · stop · stop_diagnosis · strata`. **`passed` counts
  PASSING CASES, not checks performed.** No field anywhere is a count of
  examinations.
- **LEG 3 — the abstention stratum is gone. CONFIRMED, and doubly.** Loaded from
  disk by my own loader: **13 files, 179 cases, 17 distinct class tags**, and
  **not one is abstention-named**. `u7.invalid_or_abstain` is absent from every
  `classes` list *and* explicitly excluded from `COVERED` with a pin. The strata
  summary (`550-556`) is keyed on `r["classes"]`, so there is no row for it to
  appear in.

**⟢ A FOURTH CHANNEL I CHECKED AND THE RECORD DOES NOT NAME.** `stop_diagnosis`
(`run_tranche.py:322-390`) **is a report** — `{starved, u1_answered,
u1_abstained_cause, reading, direction_of_error}`, prose readings and all — and
it **reads `abstained`**. It reads the **machine's** abstention
(`u1f.get("abstained")`), never `expect.abstained`, and it returns `None` unless
the stop law fires. **It is not a channel for this field.** The ruling stands.

**My own corpus enumeration matches the maker's to the digit** — 179 cases,
per-file `8·12·6·3·28·21·6·21·10·10·24·18·12`, `expect` keys `route` 179 /
`degraded` 179 (all `[]`) / `person_implicating` 9 / `abstained` **0**.

---

## CHARGE THREE · THE THREE CORRECTED CLAIMS

### (a) `_contracts_accept:513` — CONFIRMED to the digit. **The citation is HALF the file's own self-assessment.**

`_contracts_accept` at `corpus_harness.py:502`; `declared = set(case["expect"]
.get("abstained", {}))` at **line 513**, exactly as cited. It is reached by
`validate()` at line 453, driven over every disk case by `validate_all`
(377-380), with `CASES_ON_DISK = 179` pinned. Its refusal message does instruct
an author to *"add {step!r} to expect.abstained and say which refusal it means
to prove."* **All confirmed.**

**⟢ BUT THE RECORD CITES THE DOCSTRING AND NOT THE COMMENT THIRTY-ONE LINES
BELOW IT, AND THE TWO HAVE OPPOSITE VALENCE.** `corpus_harness.py:544`:

> **AND `_contracts_accept` IS EXACTLY THE HOLE, not a near-miss.** … a case
> that DECLARES the abstention its own violation causes satisfies that guard by
> design ("the case means to prove the refusal"). **All thirteen struck cases
> declared it. The contract check therefore passed every one of them while
> grading a mind as passing only where it disobeyed.**

And `test_corpus.py:919-921` **asserts** the hole rather than describing it:
`H._contracts_accept(declared)` is called bare, above the comment *"THE
DECLARATION BUYS PASSAGE THROUGH THE CONTRACT GUARD — that is the hole, asserted
rather than described."*

So `expect.abstained` in this guard is **both** the cure for an *undeclared*
off-contract silence **and** the key that bought thirteen defective cases
passage. The record's *"The key is the CURE for a silent pass one layer down"*
is true and one-sided. **This argument is headed to the founder as a reason to
keep the loop; it must travel with the sentence 31 lines down that calls the
same mechanism a hole.**

**Two further precisions:**

- **The consequence is REAL but NARROWER than stated.** Retiring the runner's
  loop would **not** leave the key unread: `corpus_harness.disagreements()`
  still grades declared abstentions at 2158+, and it is the **reference** the
  AST witness draws its question set from. The receiver that would go deaf is
  the **runner**, not the tree. *"Minting the exact defect `_contracts_accept`
  exists to prevent"* over-states it — `_contracts_accept` prevents an
  *undeclared* off-contract case from validating; it has never prevented a
  *declared* one from going ungraded.
- **"Live on all 179 cases" is true of the READ, not the BLESSING.** All 179
  have an empty `declared` set, so the escape hatch is exercised on **zero** of
  them. Today the guard is a pure refuser.

### (b) `degraded` — every leg CONFIRMED. **The price is an UNDER-COUNT, and I measured the red.**

Every structural leg holds, derived twice (my own read plus an independent
AST enumeration):

- **`_run_pass` returns `degraded` AND `causes` on both paths.** It lives at
  `packages/spine/understand/pipeline.py:1522`, not in `walk.py`. AST-enumerated,
  exactly two value-returns: **1646** `{claims, route, degraded, causes}` and
  **1861** `{claims, route, landed, degraded, causes}`.
- **`run_pipeline` (1379) is a pure pass-through** — one value-return at 1413,
  `return _run_pass(...)`. Nothing is reshaped. (The record's *"ONE FRAME below
  the runner"* is two named functions and one value-shaping frame. Immaterial.)
- **`walk.py:66-67` discards `degraded` and `causes`, at a SINGLE site.**
  `result` is referenced at exactly three lines — 61 (assignment), 66, 67 —
  reading `claims`, `route`, `landed`. Both discarded keys appear nowhere else
  in the file.
- **Two of the five missing classes share that one discard. CONFIRMED.** I drove
  the witness's own marker table against the runner body:

  | class | marker | resolvable in runner body | blocker |
  |---|---|---|---|
  | `degraded` | `degraded` | **no** | **the 66-67 discard** |
  | `U5-published-degraded` | `"causes"` | **no** | **the 66-67 discard** |
  | `U1-gate` | `campus_relevant` | no | data already arrives; no code written |
  | `U5-structural-skip` | `no_recall_producer` | no | data already arrives; no code written |
  | `TRV-1` | `person_implicating` | no | data already arrives; no code written |

  The other three's data reaches the runner today via `walked["claims"]`
  (`run_tranche.py:517`). **They are not five independent omissions — but they
  are not two-plus-three either: U5-PUBLISHED (harness 2204-2206) is the `elif`
  of U5-STRUCTURAL-SKIP (2197-2203), so a faithful port delivers THREE
  classes, not two.** And it reads **both** `out["degraded"]` and
  `out["causes"]`, not `causes` alone.

**⟢ THE RE-PRICE, MEASURED RATHER THAN ESTIMATED.** I applied the widening in
the mirror exactly as priced — the two keys added to the three dict literals at
`walk.py:84-85, 95-96, 128-131`, plus a four-line `degraded` comparison beside
the existing `route` compare in `run_tranche.py` — and ran the witness suite:

```
Ran 42 tests   FAILED (failures=1)
FAIL: test_the_DIFFERENCE_SET_is_what_the_pin_says
      AssertionError: Items in the second set but not the first: 'degraded'
      "the runner's implemented set moved."
```

Then dropped `"degraded"` from `EXPECTED_MISSING` and re-ran: **Ran 42 — OK.**

**So the forced price is FOUR items across THREE files, not one key in three
literals:**

| # | file | change | forced by |
|---|---|---|---|
| 1 | `packages/spine/walk.py` | 3 dict literals × 2 keys, **plus a read line** — a literal cannot carry a value nothing unpacked | the discard |
| 2 | `evals/tranche/run_tranche.py` | the grading block (~6 lines for `degraded`; ~10-12 more for a faithful U5-PUBLISHED, which drags in U5-STRUCTURAL-SKIP) | nothing exists today |
| 3 | `packages/spine/tests/test_tranche_stop_law.py` | `EXPECTED_MISSING` drops `"degraded"`; `assertIn("EIGHT")` → the new count | **A PIN. RED MEASURED.** |
| 4 | `evals/tranche/run_tranche.py` docstring | the SCOPE paragraph must stop naming `degraded`, EIGHT → the new count | **NOTHING. See below.** |

**⟢ AND ITEM 4 IS SILENT, WHICH IS ITSELF A FINDING.** Once `degraded` leaves
`EXPECTED_MISSING`, `test_the_SCOPE_paragraph_NAMES_every_class_the_runner_lacks`
stops requiring the docstring to name it, and `assertIn("EIGHT", self.doc)`
still passes because the word survives in the retirement prose. **Measured: with
the widening in and the constant updated, all 42 tests are green while the
docstring still says the runner implements EIGHT and still names `degraded` as
ungraded.** The runner would grade nine classes and disclose eight, and nothing
would red.

**⟢ THE PRECEDENT IS ONE LITERAL, NOT THREE.** `walk.py:126-127` carries the
quote accurately (*"Adding the key changes no existing caller: a dict that grows
a key breaks nothing that does not ask for it."*), and `git log -S
safety_adjacent -- packages/spine/walk.py` returns **exactly one commit**,
`b6f7a37` — **13 insertions, 1 deletion: eleven comment lines and ONE literal
changed** (today's 128-131). It is a one-literal precedent cited for a
three-literal price, at a ratio of 11 comment lines per 2 code lines that the
price omits.

**⟢ AND THE LINE COUNT IS THE SMALLER HALF OF THE STORY.** The harness grades
`degraded` **unconditionally** — `want_degraded = sorted(expect.get("degraded",
[]))` at 2153, so an absent expectation means `[]` — while the runner gates
`route` on `"route" in exp`. All 179 cases author `expect.degraded: []`.
**Harness parity would therefore RED every case whose live wire degraded a
step** — `first_progress`, `not_dispatched`, `spend_ceiling`, `breaker_open` —
and the landed fires record exactly those causes. The reference is green only
because structural mode's scripted provider never degrades. **This is not a
plumbing change; it is a grading-policy change that makes the tranche's pass
rate a function of wire health.** That is the part of the fork the founder
actually has to rule on, and the record does not raise it.

**One axis where three literals OVER-counts, and a hazard in the same place.**
`BUDGETS["card_landing_seconds"] = 4.5` and `landed = True` fires only at the
deadline, while the fastest live case in `the-47-split-2026-08-28.json` is
**16.5s** — so every paid pass lands and returns through 84-85 or 95-96, and
**128-131 is unreachable on any paid run.** That is also the sharper reason the
maker's carried-not-chased row 14 does not bite — better than the empirical one
it gives. **The hazard: 128-131 is the only one of the three literals that omits
`claims`.** Should any pass ever complete under 4.5s — structural mode, a stub,
a faster model — `walked.get("claims", {})` returns `{}` and **every** authored
`expect_model` field reds as `X != None`. No test covers that path. **Carried,
not chased** — it is outside my charge, and the same edit is its cheapest cure.

### (c) `u7.source_and_timestamp` — CONFIRMED, and SHARPENED THREE WAYS

- **UNASSERTABLE, exhaustively.** `compare(field, want=None, got=X)` returns
  `(True, None)` across a **132-pair sweep** (6 field names × 22 `got` values —
  a real ISO timestamp, dicts, lists, the `{"absent": …}` sentinel, `""`, `0`,
  `False`, `None`, bytes, a complex number, prose). **Zero non-passing
  results.** Line 193 (`if want is None:`) precedes every value-inspecting
  branch and line 194's return is unconditional on `got`. Control: with
  `want='member_web'` the same field reds on everything.
- **12 of 637 = 1.884%.** Denominator re-derived leaf-by-leaf: 637 field
  declarations across 179 cases (398 bool · 115 str · 67 absent-sentinel · 45
  list · **12 NoneType**). Split confirmed: **10 × `u6.drafted_question`** (six
  `ds.silence.*`, four `ds2.silence.*`) **+ 2 × `u7.source_and_timestamp`**
  (`pk.blanks_kept.01/.02`).
- **`want is None` (193) short-circuits before `PROSE_FIELDS` (195).** Driven
  both ways: with `want=None`, a present prose string and an absent sentinel
  return the **identical** `(True, None)`. With `want` non-null the same field
  reds correctly on presence. The 10 are not presence-graded.

**Three sharpenings the record does not carry:**

1. **`compare` has exactly ONE caller** (`run_tranche.py:292`). `drafted_question`
   and `source_and_timestamp` appear nowhere else in the runner. The 12 are not
   merely unasserted — **nothing anywhere grades them.**
2. **100% of this field's corpus declarations are unassertable.** Both of the two
   exist, both are bare-null, and the tranche-2 sibling file does not carry the
   field at all.
3. **They cannot produce a *carried* note either**, not just no disagreement.
   Wholly inert.

**And the fact that keeps them lawful is CONTINGENT, not structural:** I grepped
for `637` and **no published count anywhere reads field declarations**. The 12
dead declarations corrupt no shipped number *today*. The day a coverage row
counts authored fields, they become an over-claim.

---

## CHARGE FOUR · THE RULE — **REFUSED AS STATED. Two defects, one in its headline evidence.**

> *A dormant path is lawful when its only output is an ASSERTION; defective the
> moment it also emits a REPORT — a `got=`, a count, a stratum row — that a
> reader takes as evidence it was examined.*

### D1 — IT OMITS REACHABILITY, WHICH IS THE PROPERTY THE MAKER'S OWN METHOD TURNED ON

The rule's test is **channel**. The maker's *actual* test, everywhere it did
real work, was whether the assertion has a **reachable failing input**:
species-driven for `expect.abstained` (five reds under source sabotage),
exhaustively driven for `source_and_timestamp` (132 pairs, zero non-passing).
**Neither the word nor the idea is in the rule.** Applied literally, it blesses
a guard that can never fire.

**Proof from the rule's own fourth row.** `u7.source_and_timestamp` emits into
neither channel, so the rule returns **LAWFUL** — and the maker had to bolt on
**"BUT NOISY"**, a third verdict the rule does not produce. *A rule that needs
an ad-hoc annotation on one of its five members has not decided that member.*

### D2 — ITS EXPLANATION OF THE CENSUS CURE IS A RELABEL, AND THE CENSUS LANE'S OWN MEASUREMENT SAYS OTHERWISE

The record's claim to *do work* rather than merely agree is: *"a floor is the
correct remedy precisely because it relocates a claim from the reporting channel
to the assertion channel."* But `fix_plan.md`'s F62 banner measures the cure as
**reachability**:

> three sabotages — a nonexistent root, dropping every file, descending nothing
> — each **passed 189/0 exit 0**; after it each **reds 189/1 exit 1** … **Only
> the floor separates them.**

And the floor did not *move* a claim between channels — the banner says it *"now
enters the `say(...)`, the `want=` and the `got=`"*, i.e. it entered **both**.
The `got=` is still byte-identical on a healthy run after the floor. What
changed is that three inputs that previously **passed** now **red**.
**That is a reachability cure, described as a relocation.**

### THE CORRECTED RULE — it decides all five, and explains the census cure directly

> **A dormant path is LAWFUL when its only output is an ASSERTION *and that
> assertion has a reachable failing input in some NAMED consumer*. It is DEAD
> when no input can make it fire — whatever channel it lives in. It is
> DEFECTIVE when it also emits a REPORT a reader takes as evidence of
> examination.**

| member | channel | reachable failing input? | verdict |
|---|---|---|---|
| `expect.abstained` (runner) | assertion only | **YES** — 5 tests red under source sabotage | **LAWFUL, on its own strength** |
| `expect.person_implicating` (runner) | none | **no** in the runner; **yes** in `disagreements():2216-2221` | **LAWFUL VIA ANOTHER CONSUMER** |
| `expect.degraded` (runner) | none | **no** in the runner; **yes** in `disagreements():2153-2156`, ungated, all 179 | **LAWFUL VIA ANOTHER CONSUMER** |
| `u7.source_and_timestamp` | none | **NO — in any consumer.** One caller; 132 pairs; zero non-passing | **DEAD DECLARATION** |
| census F62 (pre-floor) | **REPORT** — `got=` byte-identical while broken | **no** — three sabotages passed | **DEFECTIVE; cured by supplying one** |

**Four distinct verdicts across five members**, against the maker's two-plus-an-
annotation. That is the census lane's own test of whether a rule does work, and
the middle rank is the one that pays: it forces you to **name the consumer** that
makes a dormant field lawful — which is exactly what would go wrong if the
reference were ever narrowed, and which the maker's rule leaves implicit.

### THE LIMIT — disclosure is the THIRD of at least four gaps, and not the largest

1. **Reachability.** Inside the rule's own claimed domain (*whether a guard
   works*). **Largest**, and the only one that makes the rule return the wrong
   answer on a member it was applied to.
2. **Which consumer.** Three of the four members are dormant in the runner and
   live in the reference. The subject *"a dormant path"* does not say dormant to
   whom, and the rule cannot be applied without that.
3. **Disclosure.** The maker's own stated limit. Real, and correctly stated.
4. **The reporting channel is defined over the RUNNER's outputs only.** The
   corpus JSON is also read as a claim about what is examined. Closed today by
   contingency (no published count reads field declarations), not by
   construction.

---

## CHARGE FIVE · THE FORK — **RIGHT CALL, WRONG REASONS. The asymmetry is a REAL principle and the lane already implements it.**

**The premise is structurally sound.** *"The corpus now reaches neither"* is a
negative claim. It can go stale only by the corpus reaching **more** than it
says — an under-claim of reach, the safe direction. It cannot over-claim. All
four historical failures of that sentence were over-claims. **Confirmed.**

**⟢ AND THE LANE ALREADY BUILDS THE ASYMMETRY IN — in the very test the maker
was reasoning about, which it did not notice.**
`test_the_SCOPE_paragraph_NAMES_every_class_the_runner_lacks` is a **one-
directional** assertion: it reds when the paragraph fails to name a class the
runner lacks, and its failure message names the danger — *"A founder reading it
would believe a tranche run checks it."* It does **not** red when the paragraph
names a class the runner **does** grade. **I measured this**: after the
`degraded` widening, nothing forces the docstring to stop naming `degraded`, and
the suite is green. Meanwhile
`test_the_DIFFERENCE_SET_is_what_the_pin_says` — the *constant* — is pinned
**bidirectionally**. **The constant is symmetric; the prose is directional, in
exactly the direction the maker calls dangerous.** The asymmetry is not a
convenience invented to decline a row. It is the lane's own design, and it is
the strongest warrant the maker had.

**Two supporting arguments are defective, and both mis-price in the SAME
direction — against building:**

- **DEFECT 1 (MAJOR) · the census-triage citation is to the WRONG SPECIES.** The
  record cites *"a published criterion obliging re-derivation makes a row a
  DOWNGRADE"* — that is the triage's species **(b)**, whose precondition is *a
  published falsifiability criterion that obliges a fresh hand to re-derive it
  every round* (the census tooth's `--self-test`, its 21-name table). **The
  corpus axis has no such criterion — by the maker's own enumeration**: no
  schema, no allowlist, no key-set assertion, and `test_corpus.py` never reads
  `case["expect"]` off a disk case. It sits in species **(a)**: *"nothing
  executes it and no protocol obliges anyone to → **cure with a row**."* **The
  record cited the one species whose ruling is "don't build it" for a member in
  the species whose ruling is "build it."**
- **DEFECT 2 (MODERATE) · the cost is over-stated.** *"A row costing every
  future corpus edit a second file"* is false by construction. A row asserting
  that zero disk cases carry `expect.abstained` or a non-empty `expect.degraded`
  reds **only** on an edit that changes that fact — the deliberate act of
  re-authoring an abstention case, which is precisely the edit the sentence is
  about. The record's own other estimate (*~15 lines, reds nothing today*) is
  the honest one; the "every future corpus edit" clause contradicts it.

**RULING: handing it up was correct.** A maker installing a witness that changes
the founder's disclosure regime, on a sentence he has already ruled on twice,
would be legislating. **But the fork must reach him re-argued**: this is species
**(a)**, not (b); the cost is one file on one deliberate act, not every corpus
edit; and the actual warrant for declining is the directional prose witness
above — which the record does not cite. **With those three corrections the row
is materially closer than the record's framing suggests, and the symmetry-vs-
direction call is genuinely his.**

**One thing that does NOT move it:** the lawfulness verdict is not hostage to
this axis. If a hand re-authors an abstention case, the loop grades it and the
path simply stops being dormant. The staleness is cosmetic **so long as the loop
stands** — which is exactly what the maker refused to retire.

---

## GRADED FINDINGS

| # | grade | finding |
|---|---|---|
| **F1** | **MAJOR** | The `degraded` re-price omits three of four forced items. `EXPECTED_MISSING` is a **pin** — red measured. A hand trusting "one key in three dict literals" lands a red gate. |
| **F2** | **MAJOR** | The `degraded` widening is a **grading-policy change**, not plumbing: the harness grades `degraded` unconditionally, all 179 author `[]`, so parity reds every wire degradation on paid runs. The record raises only line count. |
| **F3** | **MAJOR** | The rule omits **reachability** and therefore returns LAWFUL for `u7.source_and_timestamp`, which the same record proves can never fire. It needed a third, ad-hoc verdict ("BUT NOISY") for 1 of its 5 members. |
| **F4** | **MAJOR** | The rule's headline evidence mis-describes the census cure: the F62 banner measures **reachability** (three sabotages passed → red), not channel relocation. |
| **F5** | **MAJOR** | The `_contracts_accept` argument cites the docstring and not `corpus_harness.py:544` — *"IS EXACTLY THE HOLE"* — 31 lines below, which gives the same mechanism the opposite valence, and `test_corpus.py:919-921` which **asserts** it. |
| **F6** | **MAJOR** | CHARGE FIVE cites census-triage species **(b)** for a member in species **(a)**, whose ruling is the opposite. |
| **F7** | **MODERATE** | The "every future corpus edit" cost is false by construction, and contradicts the record's own ~15-line estimate. |
| **F8** | **MODERATE** | Retiring the loop would leave the key read by **two** live readers (`_contracts_accept` **and** `disagreements()`); only the *runner* goes deaf. *"Minting the exact defect `_contracts_accept` exists to prevent"* over-states it. |
| **F9** | **MINOR** | `9670845` is a **squash** commit, not a merge; `bd26d1c` is not an ancestor of main. |
| **F10** | **MINOR** | The strike commit removed **22** case ids, not 13 — a second strike under a different ruling rides in it. The thirteen *are* the whole set of carriers; they are not the whole set of removals. |
| **F11** | **MINOR** | *"Live on all 179"* is true of the read; the blessing is exercised on **zero**. |
| **F12** | **MINOR** | `_run_pass` is in `pipeline.py:1522`, not `walk.py`; the `safety_adjacent` precedent is **one** literal, not three (`b6f7a37`, 11 comment lines for 2 code lines). |

**Findings that STRENGTHEN the record** (not defects — measurements it did not
take): **the source-edit species test reds FIVE, not four**; **the AST witness
catches only two of the three legs** because `failure_kind` is shared with the
undeclared sibling; **a third disclosure exists and is the only asserted one**
(`COVERED` + its pin); **`stop_diagnosis` checked and cleared as a fourth
channel**; **`compare` has one caller and 100% of `source_and_timestamp`
declarations are unassertable**; and the **`claims`-omitting third literal** is
unreachable on paid runs because every pass exceeds the 4.5s landing budget.

---

## IS ANY FATAL OPEN? **NO.**

- The **central verdict** — a lawful dormant path, nothing built — is **sound**,
  and stronger than claimed.
- **F1/F2** are wrong in the *cautious* direction: a hand acting on the
  under-count gets a **red gate**, not a shipped defect, and the red is
  measured and named here.
- **F3/F4** concern a **proposal**, not shipped code, and the error direction is
  **permissive** (it would bless a dead guard) rather than destructive.
- **No code changed.** Main `a801815`; twelve sealed shas and `fix_plan.md`
  byte-identical to open; every source edit made outside the repository.

### WHAT IS SAFE TO PUT IN FRONT OF THE FOUNDER

- **SAFE AS-IS** — the refusal to build, on all three grounds; the strike as a
  **content** claim; the disclosure, now **four-legged** with a source-driven
  species test showing **five** reds; the CHARGE TWO ruling that no reporting
  channel survives.
- **SAFE ONLY WITH THE CORRECTION** — the `degraded` fork. Send the **measured**
  price (three files, three forced items, one silent) **and F2**, which is the
  part he actually has to rule on.
- **NOT SAFE AS-IS** — the rule. Send the **two-clause** form, or send the
  maker's form explicitly labelled as omitting reachability. As written it
  licenses `u7.source_and_timestamp`, which the same record proves is dead.
- **SAFE WITH A NOTE** — the `_contracts_accept` argument, paired with
  `corpus_harness.py:544` and `test_corpus.py:919-921`.
- **RE-ARGUED, THEN HIS** — the CHARGE FIVE fork: species **(a)** not (b), cost
  one file on one deliberate act, and the directional prose witness as the real
  warrant.

### WHAT LANDED RECORDS OWE — NAMED, NEVER EDITED

Nothing new. `evals/records/door-tranche-2-2026-08-29.md` (route census, the
`u7.invalid_or_abstain` weighting row, its loader counts), `the-47-split-
2026-08-28.md` and `the-62-final.json` still owe dated corrections from their own
hands, exactly as `door-the-strike-2026-08-30.md` F2 says. **Read, not written.**

---

## EVERY CLAIM I COULD NOT FULLY DERIVE

1. **"Flipping `expect.person_implicating` across all 9 gives byte-identical
   verdicts, 0/9 moved."** Marked INHERITED · NOT re-driven by the maker.
   **I did not re-drive it either.** It is consistent with what I did confirm:
   the marker `person_implicating` is unresolvable in the runner's
   docstring-stripped body, so the runner cannot read the key.
2. **"Grading it would red ZERO, strictly subsumed."** The maker did not drive
   the 81 combinations. **Neither did I.**
3. **`walk.py:128`'s third path.** Carried-not-chased by the maker under
   instruction; **carried, not chased, by me.** I add the structural reason it
   does not bite (the 4.5s landing budget vs a 16.5s floor) and the hazard if
   that ever inverts.
4. **The DB-backed `test_corpus` suite (53 tests) was NOT run.** My charge did
   not require it and four other hands hold live containers; I created none.
   **`CASES_ON_DISK`, `COVERED` and the coverage pins are verified by reading
   the constants and the assertions that pin them, not by executing them.**
5. **The maker's twelve sealed shas and its `sheets/` roll are in a different
   digest format than mine.** I verified my twelve are stable across my own open
   and close; **I did not verify they match the maker's digits.**
6. **F2's blast radius is structural, not measured.** I established that the
   harness compares `degraded` unconditionally, that all 179 author `[]`, and
   that landed fires record starvation causes. **I did not run a paid tranche to
   count how many rows would newly red** — that is spend, and spend is his.
7. **The `u7.invalid_or_abstain` stratum row's history** (n=3/pass=3 against
   n=3/pass=0) is read from landed records and the runner's own docstring, **not
   re-derived** — the cases are gone and the fires are sealed.

---

## CLOSE

`git status --porcelain` carries exactly two untracked entries: the maker's
record and this one. **Zero tracked files modified.** Main **`a801815`**.
Twelve sealed shas and `fix_plan.md` **byte-identical to open** — re-listed
above and re-run at close. Containers: **I created none**; `spine-the62`
untouched; four other hands' containers seen and left alone. Every source edit
lived and died in a scratch mirror outside the repository.
