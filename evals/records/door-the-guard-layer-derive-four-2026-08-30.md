# DOOR RECORD — THE GUARD-LAYER DERIVE ARC, ROUND FOUR (2026-08-30, REFUSE)

**The artifact:** six residues closed, answering `door-the-guard-layer-derive-three-2026-08-30.md`.
Three files at their claimed sha256 (`d44546e70788…` · `d89e9f9a42e7…` · `cb21b4acc955…`)
**after every drive**; `git status` byte-identical to session start; nothing written
to the repo; `SPINE_TEST_WORKER=28`, DB suites serial; `spine-the62` **Up 28 hours**.

---

## THE VERDICT

**REFUSE — ZERO FATAL, one HIGH, three MEDIUM, three LOW.** *"Not this round — but it is **one four-line cure away, and I have driven the cure.**"*

### HIGH-1 · THE SHARED-NAME COMPUTATION IS DEFEATED BY THE ORDINARY REFACTOR OF THE THING IT GUARDS

`_name_closure` follows **function bodies only.** It never follows a module-level assignment's right-hand side, **so two names bound to one object are invisible.** Three one-line DRY refactors — *the exact refactor a maintainer performs on a deliberate duplication* — each collapse witness onto subject while the computation reports `SHARED = []` and **all six legs go GREEN**:
```
A1  _BASE = …parents[3]; ROOT = _BASE; _WITNESS_ROOT = _BASE  + parents[2]
                          608 -> 217 files   miss=0 extra=0 shared=[]  GREEN
B1  _WITNESS_VENDOR = _VENDOR       + 3 trees   608 -> 471  (137 hidden) GREEN
C1  _WITNESS_SKIP  = _SKIP_SUFFIX   + .py/.md   608 -> 241  (367 hidden) GREEN
D   the same narrowing WITHOUT the alias (control)           -> RED  ✓ not inert
```
**The module's stated price — *"the change is made twice, deliberately, and it shows in the diff"* — is FALSE after any of the three.** The disclosed ceiling (*"two independent names holding the same wrong value"*) describes a **two-sided** edit; **these are one-sided, which is the whole class this arc convened to close.**
**The cure is four lines and the door drove it:** extend the closure to follow module-level `Assign` RHS (excluding imported module names) — GREEN on the shipped file, **RED on all three**, naming `_BASE` / `_VENDOR` / `_SKIP_SUFFIX`. ***Footnote: an `is not` assertion will NOT work — `_SKIP_SUFFIX is _WITNESS_SKIP` is already `True` today, because CPython interns identical constant tuples.***
Other defeat shapes on the charge's list are **caught**: lambda, default argument, comprehension → all RED. A module-level `ClassDef` attribute is invisible — same species, more contrived.

### MEDIUM
**M-1 · THE SIXTH ARMING ESCAPE IS `useMemo`, and it has five siblings.** E1–E5 all re-drive **RED** with both controls GREEN — including the real multi-line `&&` `Dispatch.tsx` shape. But six one-line shapes pass all four legs: `useMemo(() => gate || draft, deps)` · `Boolean(gate || draft)` · `(gate, true)` — **arms always** · `[gate, true][pick]` · an arrow indirection · **a single `|`, one character from `||`**. (`??`, destructuring, optional-call and ternary-cond-only all **fail closed** ✓.) One mechanism: `_parse`'s `atom()` skips everything above bracket depth 0. **Disclosed twice — but the disclosure's example is a fictitious `negate()`, while `useMemo` is the standard React idiom for exactly this gate. The disclosure needs its example changed, not a new cure.**
**M-2 · M-4's FIGURES ARE MEASURED AGAINST THE PATTERN THIS ROUND RETIRED.** The mirror gives **162 nodes / 267 rejected** against the shipped `_CODEY`; the comment's **153 / 276** reproduces **only with `$` still in `_CODEY`** — the pattern M-2 removed **in the same file, in the same round.** ***The file's own M-2 paragraph convicts it: "A per-character table measured against a pattern that is not the shipped one would have shipped that as a false zero."***
**M-3 · "ONE READS AS PROSE" IS SIX** — 18 instances / 6 distinct strings, all genuine operator copy today's scan misses (`The hold is the weight.` · `reason required · sealed` · `, in your words` · `waiting for a person`). None over 20 words, so no floor moves and the judgement stands — **but it is the half of the sentence that carries the judgement.**

### LOW
The `test_BOTH_surfaces…` failure message still calls the **pooled** percentage *"AC-7's ratified floor"* — the value is ratified, its application to the pool is the struck reading · the 83/7 binding split reads **82/8** under the door's reconstruction, the eighth already disclosed elsewhere · **the founder-lane AC-7 paragraph opens *"On both member and operator surfaces:"*, unmentioned in an otherwise exhaustive reading** — it governs the axe/WCAG/16-completions legs, so the ruling survives.

---

## VERIFIED TRUE
**The `.pyc` hazard is real and reproduced** — same-second, same-length → stale bytecode — **and `importlib.invalidate_caches()` does NOT fix it; only `-B`/`dont_write_bytecode` does.** · `samefile` over **7269** files: **0 raises, exactly 1 self-match** (the claim said 7273; **the tree moves, as the record itself discloses**) · **`__file__` is read by both sides, absent from the set, and a module-level `__file__ = …` ENTERS `defined` AND REDS** — two-sided by construction, self-enforcing · the `;` cut changes **0** bindings · the duplicate rule affects **exactly 1** name, the one the docstring names · `any`→`all` disagrees on **0** acts · 20 widened, **none of the dropped bindings feeds a `disabled=`**.
**Clause 5 settled:** pre-cure `SELF` at `.env` — **witness leg alone GREEN, full class RED.** *"The prior door was EXACT about the witness leg and OVERSTATED as a claim about the class; the maker's narrowing is correct and preserves the finding."*
**The cures:** P1 → RED **naming every file by set difference alone** · P2 → RED with `missing == ['.env']` · P3 → `shared=['ROOT']` · E1–E5 RED, controls GREEN.
**HIGH-4 — the door read AC-7 itself and ruled the same way, and found what the maker did not cite.** `MERGED_FLOORS_PROPOSAL.md` carries **no "surface"** (grep exit 1, case-insensitive too) · sealed §7 item 6 scopes FK ≤8 and ≥95% to *"every outbound template"* verbatim · the founder-lane *"Both surfaces must complete"* sentence predicates **reflow, 200%, one-bar** · `GROUNDWORK`'s own parenthesis scopes E15.3 to *"(readability of outbound templates…)"* · items 4 and 5 distribute · **no `pooled`/`combined`/`aggregate` anywhere** — ***and sealed line 13 affirmatively forbids the shape: "No mean or aggregate may hide a zero in a safety stratum."*** The trace to `fix_plan.md` is exact. Struck sentence gone ✓ per-surface leg present ✓ `sheets/` untouched ✓ the routed §3 genuinely unruled ✓.
**Figures all exact:** pooled **121 / 97.5207% / FK 3.9457 / 32w / 13 files** · member **39 / 94.8718% / FK 4.2584 / 32w** · console **82 / 98.7805% / FK 3.7942 / 25w**. **The docket reds in BOTH directions, four ways** (third over-long · copy fixed · inflated · removed). M-2's per-character table exact against the shipped pattern, `$` earns 0, **`${` impossible by construction**, and **the disclosed deviation is exact: backtick +0 with `$`, +1 without.** 66 = eight terms ✓ · 24 join-era → **27** today ✓ · **68 words from ten constituents** ✓ · *"counting from zero"* ✓ · `_JS_COMMENT` live and unclaimed ✓.
**The binding defeat re-driven against the module AS CURED:** control lawful panel all four GREEN, defeat all four GREEN, `'​'.length > 0`. **Part (e) exact** — masking erases the token from a `//` comment **and from the lawful import.** Blast radius exact; the pair **verbatim at `4f4da5e`**.
**Hygiene:** suites **7 · 4 · 22 · 20 · 16 · 7 · 14**, every one GREEN at the claimed count · zero diff on `check_pins.py`, `AGENTS.md`, `3_Engineering.md`, `prompts.py`, `crucible/`, `db/migrations/`, `exchange/sealed-lane/`, `packages/spine/api/`, `sheets/WORDS_SHEET_Q9_Q16.md` · **75** landed records unchanged · `find -iname "*plant*"` empty · **the console-lane hashes all resolve, with the method named** · **`web/src/`'s only diff is `a11y.test.tsx` at mtime 11:19:53 — inside the console lane's earlier sitting and hours before this round's 13:45 cures: zero writes from this round.**

---

## THE FOUR ANSWERS
**1 · The testimony is TRUE — and yes, the computation is defeatable.** All seven clauses hold, with two immaterial variances (7269 not 7273; 82/8 not 83/7). **It is defeated three ways, one line each, by the DRY refactor of a duplication the file deliberately created.**
**2 · The sixth escape is the disjunction hidden inside brackets** — `useMemo`, with `Boolean(…)`, the comma operator, an array index, an arrow indirection and a single `|` as siblings. **Mechanism disclosed; ordinariness understated.**
**3 · The four-strength account is RIGHT, and strength 4 survives the `_VENDOR` objection — BUT NOT FOR THE REASON GIVEN.** Strengths 1–3 are load-bearing and driven, and ***"fail-closed is the strongest of the four"*** — seven separate things red **because the guard refuses to answer**, not because it resolved anything. On strength 4: ***"`_VENDOR`/`_WITNESS_VENDOR` are TWO COPIES OF ONE MEMORY, not one fact derived twice — yet they are still a genuine witness today, because what makes a witness is independence of REFERENCE, not of derivation, and control D proves disagreement is visible. What the account gets wrong is the claim that the shared-name computation makes this STRUCTURAL: that computation is itself a NAME CENSUS, which is strength 2's own indictment applied one layer up."*** And the caution that reaches every remaining third-axis file: ***"'the import graph rather than a substring' is still a NAME GRAPH — the same axis one layer down, which is precisely this round's diagnosis of the last one."***
**4 · Not this round — one four-line cure away, and the door drove it.** *"Every prior HIGH re-drives CURED; the AC-7 ruling is correct and I reached it independently; every figure in all three files is exact bar M-4's two; every hygiene claim is true. But the landing signal is findings that stop changing the code, and **HIGH-1 changes the code**: the round's flagship cure is defeated by the most natural edit to the block it protects, hiding up to **391 of 608 files** with everything green. Land the assignment-graph extension, change the ceiling example from `negate()` to `useMemo`, re-measure M-4 against the shipped `_CODEY` with the honest prose count. **Then this arc lands, and it will have earned it.**"*

---

## DISPOSITION (the orchestrator's)

**Three edits and this arc is done, and none of them is a new idea:** the assignment-graph extension to `_name_closure` (four lines, driven by the door, with the `is not` trap named) · the ceiling example changed from a fictitious `negate()` to **`useMemo`, which is the idiom a React hand actually writes** · and M-4 re-measured against the **shipped** `_CODEY`, with *"one reads as prose"* corrected to **six**.

**HIGH-1 is the night's own species one layer up, and it is worth stating plainly: a computation is not automatically better than a list.** The round replaced a typed enumeration with a derivation and the derivation is *itself a name census* — which is the arc's own second strength turned on its own flagship cure. **The test that catches it is the same one that has caught everything tonight: does the guard's silence differ from its success?** `SHARED = []` reads identically whether the closure found nothing or looked in the wrong place.

**AND Q8 IS STRENGTHENED, NOT MERELY CONFIRMED.** A second independent reading of AC-7 reached the same ruling and found a sentence nobody had cited: ***"No mean or aggregate may hide a zero in a safety stratum."*** **The sealed text does not merely fail to support the pooled reading — it forbids the shape.** That goes to the founder with the question.

---

## DATED CORRECTION 2026-08-30 — THIS RECORD CARRIES A FALSE GREP, AND THE ARTIFACT DOES NOT

The VERIFIED TRUE block above states that `exchange/MERGED_FLOORS_PROPOSAL.md`
carries **~~"no 'surface' (grep exit 1, case-insensitive too)"~~**. **STRUCK.**
Measured by the next door: `grep -ic surface` returns **2** — AC-8's injection
cells and AC-16's registries. **The RULING IS UNAFFECTED and the SHIPPED FILE WAS
ALWAYS RIGHT:** `test_readability_floor.py` scopes the claim to *"the `AC-7 ★`
row — carries no 'surface' language at all"* and names both other hits by number.
**The record generalised where the code did not.** Struck rather than rewritten,
on the house law — and flagged by that door for the right reason: *"the record is
the citation chain."*

**AND A CORRECTION THE ORCHESTRATOR OWES, NOT THIS RECORD:** this hand reported
to the founder, and wrote into two live door briefs, that **`test_suite_integrity`
spawns subprocesses without `-B` and is a `.pyc` hazard for every lane.** **FALSE.**
Driven by the next door: that module imports `ast`, `pathlib` and `unittest` and
nothing else; `grep -E "subprocess|Popen|sys.executable|os.system|runpy|importlib"`
is **empty**; it collects in-process through `unittest.TestLoader`; and under `-B`
it runs **6 tests, OK, zero `.pyc` written.** The hazard underneath is real and
**generic** — any run without `-B` — with four live writes in the tree today,
including all three artifact files stamped **forty-two seconds BEFORE** the source
edit they describe. *"Correctly diagnosed as a class and wrongly pinned on a file."*
**This is the sixth time tonight this hand has relayed a mechanism it did not
derive.** The rule it keeps failing is its own: *checkability is a property of
whether anyone derived it.*
